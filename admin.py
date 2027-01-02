"""API админ-панели. Доступ проверяется в web.py по подписи Telegram и ADMIN_IDS."""
import base64
import re
import time
from concurrent.futures import ThreadPoolExecutor

import backup
import config
import db
import shop
import tg

ICONS = ("game", "ai", "spark", "coin", "gift", "code", "box", "star", "card", "shield", "play", "tool", "service", "chat", "controller")
KINDS = ("code", "link", "file", "manual")
_broadcast = ThreadPoolExecutor(1)  # отдельно, чтобы рассылка не задерживала выдачу заказов


def need(condition, message="Проверьте поля"):
    if not condition:
        raise shop.ShopError(message)


def number(value, low, high):
    value = float(value)
    need(low <= value <= high, f"Число от {low} до {high}")
    return value


def dashboard(_, __):
    day = int(time.time()) // 86400
    sales = {r["d"]: r for r in db.q("SELECT created/86400 d, COUNT(*) n, SUM(price) s FROM orders "
                                     "WHERE refunded=0 AND created>=? GROUP BY d", (day - 6) * 86400)}
    total = db.one("SELECT COUNT(*) n, COALESCE(SUM(price),0) s FROM orders WHERE refunded=0")
    return {
        "users": db.one("SELECT COUNT(*) n FROM users")["n"], "orders": total["n"], "revenue": total["s"],
        "balances": db.one("SELECT COALESCE(SUM(balance),0) n FROM users")["n"],
        "days": [{"t": d * 86400, "sum": sales.get(d, {}).get("s", 0), "n": sales.get(d, {}).get("n", 0)}
                 for d in range(day - 6, day + 1)],
        "pending": db.one("SELECT COUNT(*) n FROM orders WHERE status='pending' AND refunded=0")["n"],
        "unanswered": sum(not t["from_admin"] for t in threads(_, {})["items"]),
        "low": [p for p in products(_, {})["items"] if p["active"] and p["kind"] == "code" and p["stock"] < 3],
    }


def products(_, __):
    return {"items": db.q("""SELECT p.*,
        (SELECT COUNT(*) FROM stock s WHERE s.product_id=p.id AND s.order_id IS NULL) stock
        FROM products p WHERE p.active>=0 ORDER BY p.pinned DESC, p.id DESC""")}


def save_product(_, b):
    text = lambda k, n: str(b.get(k, "")).strip()[:n]
    title = text("title", 60)
    title_en, subtitle_en, description_en = text("title_en", 60), text("subtitle_en", 80), text("description_en", 1000)
    ask_en, warranty_en = text("ask_en", 80), text("warranty_en", 60)
    cat = db.one("SELECT * FROM categories WHERE id=?", int(b.get("category_id") or 0))
    need(title and cat, "Нужны название и раздел")
    category, image_id = cat["name"], int(b.get("image_id") or 0)
    price = int(number(b["price"], 1, 1_000_000))
    old = int(number(b.get("old_price") or 0, 0, 1_000_000))
    color = text("color", 7)
    need(re.fullmatch(r"#[0-9a-fA-F]{6}", color), "Цвет вида #7b5cff")
    icon = b.get("icon") if b.get("icon") in ICONS else "box"
    values = (category, title, title_en, text("subtitle", 80), subtitle_en, text("description", 1000), description_en,
              price, old, color, icon, text("warranty", 60), warranty_en, ask_en, int(bool(b.get("active"))), int(bool(b.get("pinned"))),
              b.get("kind") if b.get("kind") in KINDS else "code", text("content", 2000), text("ask", 80), cat["id"], image_id)
    columns = "category,title,title_en,subtitle,subtitle_en,description,description_en,price,old_price,color,icon,warranty,warranty_en,ask_en,active,pinned,kind,content,ask,category_id,image_id"
    if b.get("id"):
        db.run(f"UPDATE products SET {','.join(c + '=?' for c in columns.split(','))} WHERE id=? AND active>=0",
               *values, int(b["id"]))
        return {"id": int(b["id"])}
    return {"id": db.run(f"INSERT INTO products({columns}) VALUES({','.join('?' * len(values))})", *values)}


def delete_product(_, b):
    pid = int(b["id"])
    db.run("UPDATE products SET active=-1 WHERE id=?", pid)  # история заказов сохраняется
    db.run("DELETE FROM stock WHERE product_id=? AND order_id IS NULL", pid)
    db.run("DELETE FROM waitlist WHERE product_id=?", pid)
    return {}


def stock(_, b):
    return {"items": db.q("SELECT id,content FROM stock WHERE product_id=? AND order_id IS NULL ORDER BY id "
                          "LIMIT 200", int(b["id"]))}


def add_stock(_, b):
    p = db.one("SELECT * FROM products WHERE id=? AND active>=0", int(b["id"]))
    codes = [c.strip() for c in str(b["codes"]).split("\n") if c.strip()]
    need(p and codes, "Введите коды, по одному в строке")
    with db.tx() as c:
        c.executemany("INSERT INTO stock(product_id,content) VALUES(?,?)", [(p["id"], x[:1000]) for x in codes])
    if p["active"]:
        for w in db.q("SELECT user_id FROM waitlist WHERE product_id=?", p["id"]):
            u = db.one("SELECT lang FROM users WHERE id=?", w["user_id"]) or {}
            message = f"🔔 {p['title']} is back in stock. Open the app with /start" if u.get("lang") == "en" else f"🔔 {p['title']} снова в наличии. Откройте приложение через /start"
            tg.send_later(w["user_id"], message)
        db.run("DELETE FROM waitlist WHERE product_id=?", p["id"])
    return {"added": len(codes)}


def delete_stock(_, b):
    db.run("DELETE FROM stock WHERE id=? AND order_id IS NULL", int(b["id"]))
    return {}


def orders(_, b):
    q = str(b.get("q", "")).strip()
    return {"items": db.q("""SELECT o.*, p.title, p.title_en, p.kind, u.name FROM orders o JOIN products p ON p.id=o.product_id
        JOIN users u ON u.id=o.user_id WHERE ?='' OR CAST(o.id AS TEXT)=? OR CAST(o.user_id AS TEXT)=?
        ORDER BY (o.status='pending' AND o.refunded=0) DESC, o.id DESC LIMIT 50""", q, q, q)}


def complete_order(_, b):
    text = str(b.get("text", "")).strip()[:2000] or "Заказ выполнен ✅"
    with db.tx() as c:
        o = c.execute("SELECT * FROM orders WHERE id=? AND status='pending' AND refunded=0", (int(b["id"]),)).fetchone()
        need(o, "Заказ уже обработан")
        c.execute("UPDATE orders SET status='done', content=? WHERE id=?", (text, o["id"]))
        c.execute("UPDATE ref_rewards SET due=? WHERE order_id=?", (db.now() + config.REF_HOLD_MIN * 60, o["id"]))
    title = db.one("SELECT title FROM products WHERE id=?", o["product_id"])["title"]
    shop.deliver(o["user_id"], o["id"], title, "code", text)
    return {}


def refund(admin_id, b):
    with db.tx() as c:
        o = c.execute("SELECT * FROM orders WHERE id=? AND refunded=0", (int(b["id"]),)).fetchone()
        need(o, "Заказ не найден или уже возвращён")
        c.execute("UPDATE orders SET refunded=1 WHERE id=?", (o["id"],))
        c.execute("UPDATE users SET balance=balance+? WHERE id=?", (o["price"], o["user_id"]))
        c.execute("DELETE FROM ref_rewards WHERE order_id=? AND paid=0", (o["id"],))
        c.execute("INSERT INTO balance_log(user_id,amount,reason,admin_id,created) VALUES(?,?,?,?,?)",
                  (o["user_id"], o["price"], f"Возврат заказа №{o['id']}", admin_id, db.now()))
    u = db.one("SELECT lang FROM users WHERE id=?", o["user_id"]) or {}
    message = f"↩️ Refund for order #{o['id']}: {shop.money(o['price'])} has been added to your balance." if u.get("lang") == "en" else f"↩️ Возврат за заказ №{o['id']}: {shop.money(o['price'])} на баланс"
    tg.send_later(o["user_id"], message)
    return {}


def users(_, b):
    q = str(b.get("q", "")).strip().lower()
    rows = db.q("SELECT id,name,username,balance,banned,created FROM users ORDER BY created DESC")
    return {"items": [u for u in rows if q in str(u["id"]) or q in (u["name"] or "").lower() or q in (u["username"] or "").lower()][:50]}


def balance(admin_id, b):
    uid, amount = int(b["id"]), int(number(b["amount"], -1_000_000, 1_000_000))
    need(amount, "Сумма не может быть нулём")
    with db.tx() as c:
        changed = c.execute("UPDATE users SET balance=balance+? WHERE id=? AND balance+?>=0",
                            (amount, uid, amount)).rowcount
        need(changed, "Баланс не может стать отрицательным")
        c.execute("INSERT INTO balance_log(user_id,amount,reason,admin_id,created) VALUES(?,?,?,?,?)",
                  (uid, amount, str(b.get("reason", ""))[:100], admin_id, db.now()))
    u = db.one("SELECT lang FROM users WHERE id=?", uid) or {}
    message = f"💰 Balance updated: {'+' if amount > 0 else '−'}{shop.money(abs(amount))}" if u.get("lang") == "en" else f"💰 Баланс изменён: {'+' if amount > 0 else '−'}{shop.money(abs(amount))}"
    tg.send_later(uid, message)
    return {}


def ban(_, b):
    uid = int(b["id"])
    need(uid not in config.ADMIN_IDS, "Нельзя заблокировать администратора")
    db.run("UPDATE users SET banned=? WHERE id=?", int(bool(b["banned"])), uid)
    return {}


def payments(_, __):
    return {"items": db.q("SELECT * FROM payments ORDER BY id DESC LIMIT 50")}


def confirm(_, b):
    need(shop.complete_payment(int(b["id"])), "Не найден или уже оплачен")
    return {}


def threads(_, __):
    return {"items": db.q("""SELECT s.user_id, s.text, s.from_admin, s.created, u.name FROM support s
        JOIN users u ON u.id=s.user_id WHERE s.id IN (SELECT MAX(id) FROM support GROUP BY user_id)
        ORDER BY s.from_admin, s.id DESC LIMIT 100""")}


def thread(_, b):
    return {"items": db.q("SELECT from_admin,text FROM support WHERE user_id=? ORDER BY id DESC LIMIT 50",
                          int(b["id"]))[::-1]}


def reply(_, b):
    uid, text = int(b["id"]), str(b["text"]).strip()[:2000]
    need(text and db.one("SELECT 1 x FROM users WHERE id=?", uid), "Пустое сообщение")
    db.run("INSERT INTO support(user_id,from_admin,text,created) VALUES(?,1,?,?)", uid, text, db.now())
    u = db.one("SELECT lang FROM users WHERE id=?", uid) or {}
    tg.send_later(uid, (f"💬 Support:\n{text}" if u.get("lang") == "en" else f"💬 Поддержка:\n{text}"))
    return {}


def broadcast(_, b):
    text = str(b.get("text", "")).strip()[:3500]
    need(text, "Пустое сообщение")
    ids = [r["id"] for r in db.q("SELECT id FROM users WHERE banned=0")]
    for uid in ids:
        _broadcast.submit(lambda u=uid: (tg.send(u, text), time.sleep(0.06)))
    return {"count": len(ids)}


def promos(_, __):
    return {"items": db.q("SELECT * FROM promos ORDER BY active DESC, rowid DESC")}


def save_promo(_, b):
    code = str(b.get("code", "")).strip().upper()
    need(re.fullmatch(r"[A-ZА-Я0-9_-]{3,32}", code), "Код: 3–32 буквы или цифры")
    kind = b.get("kind")
    need(kind in ("bonus", "percent"), "Выберите тип")
    value = int(number(b["value"], 1, 90 if kind == "percent" else 100_000))
    uses = int(number(b["max_uses"], 1, 1_000_000))
    days = int(number(b.get("days") or 0, 0, 3650))
    need(not db.one("SELECT 1 x FROM promos WHERE code=?", code), "Такой код уже есть")
    db.run("INSERT INTO promos(code,kind,value,max_uses,expires) VALUES(?,?,?,?,?)",
           code, kind, value, uses, db.now() + days * 86400 if days else 0)
    return {}


def toggle_promo(_, b):
    db.run("UPDATE promos SET active=1-active WHERE code=?", str(b["code"]))
    return {}


def reviews(_, __):
    return {"items": db.q("""SELECT r.order_id, r.user_id, r.stars, r.text, p.title FROM reviews r
        JOIN products p ON p.id=r.product_id ORDER BY r.created DESC LIMIT 100""")}


def delete_review(_, b):
    db.run("DELETE FROM reviews WHERE order_id=?", int(b["id"]))
    return {}


def log(_, __):
    return {"items": db.q("SELECT * FROM balance_log ORDER BY id DESC LIMIT 100")}


def categories(_, __):
    return {"items": db.q("""SELECT c.*, (SELECT COUNT(*) FROM products p WHERE p.category_id=c.id AND p.active>=0) n
                             FROM categories c ORDER BY c.sort, c.id""")}


def save_category(_, b):
    name = str(b.get("name", "")).strip()[:30]
    name_en = str(b.get("name_en", "")).strip()[:30]
    need(name, "Введите название раздела")
    cid, parent = int(b.get("id") or 0), int(b.get("parent_id") or 0)
    if parent:  # только два уровня: раздел и подраздел
        need(parent != cid and db.one("SELECT 1 x FROM categories WHERE id=? AND parent_id=0", parent),
             "Подраздел можно вложить только в основной раздел")
        need(not cid or not db.one("SELECT 1 x FROM categories WHERE parent_id=?", cid), "Сначала перенесите подразделы")
    color = str(b.get("color", ""))
    need(re.fullmatch(r"#[0-9a-fA-F]{6}", color), "Неверный цвет")
    icon = b.get("icon") if b.get("icon") in ICONS else "box"
    values = (name, name_en, parent, int(b.get("image_id") or 0), icon, color)
    if cid:
        db.run("UPDATE categories SET name=?,name_en=?,parent_id=?,image_id=?,icon=?,color=? WHERE id=?", *values, cid)
        db.run("UPDATE products SET category=? WHERE category_id=?", name, cid)
    else:
        top = db.one("SELECT COALESCE(MAX(sort),0) n FROM categories")["n"]
        cid = db.run("INSERT INTO categories(name,name_en,parent_id,image_id,icon,color,sort) VALUES(?,?,?,?,?,?,?)",
                     *values, top + 1)
    clean_images()
    return {"id": cid}


def move_category(_, b):
    cat = db.one("SELECT * FROM categories WHERE id=?", int(b["id"]))
    need(cat, "Раздел не найден")
    ids = [r["id"] for r in db.q("SELECT id FROM categories WHERE parent_id=? ORDER BY sort,id", cat["parent_id"])]
    i = ids.index(cat["id"])
    j = max(0, min(len(ids) - 1, i + (1 if int(b["dir"]) > 0 else -1)))
    ids[i], ids[j] = ids[j], ids[i]
    for n, cid in enumerate(ids):
        db.run("UPDATE categories SET sort=? WHERE id=?", n, cid)
    return {}


def delete_category(_, b):
    cid = int(b["id"])
    need(not db.one("SELECT 1 x FROM products WHERE category_id=? AND active>=0", cid)
         and not db.one("SELECT 1 x FROM categories WHERE parent_id=?", cid),
         "Сначала перенесите товары и подразделы")
    db.run("DELETE FROM categories WHERE id=?", cid)
    clean_images()
    return {}


def jpeg(value):
    try:
        data = base64.b64decode(str(value), validate=True)
    except ValueError:
        data = b""
    need(data[:2] == b"\xff\xd8", "Не получилось прочитать картинку")
    return data


def upload_image(_, b):
    return {"id": db.run("INSERT INTO images(data,created) VALUES(?,?)", jpeg(b["image"]), db.now())}


def clean_images():
    db.run("""DELETE FROM images WHERE created<? AND id NOT IN (SELECT image_id FROM categories)
              AND id NOT IN (SELECT image_id FROM products WHERE active>=0)
              AND '/img/' || id NOT IN (SELECT image_url FROM announcements)""", db.now() - 3600)


def refund_stars(_, b):
    shop.refund_stars(int(b["id"]))
    return {}


def backup_now(admin_id, _):
    need(backup.send([admin_id]), "Не удалось отправить копию")
    return {}


def banner(admin_id, b):
    if not b.get("image"):
        shop.set_setting("banner_id", "")
        return {}
    data = jpeg(b["image"])
    res = tg.call("sendPhoto", _files={"photo": ("banner.jpg", data)}, chat_id=admin_id, caption="Новый баннер")
    need(res and res.get("photo"), "Telegram не принял картинку. Сначала напишите боту /start")
    shop.set_setting("banner_id", res["photo"][-1]["file_id"])
    return {}


TEXTS = {"shop_name": 40, "welcome": 300, "welcome_en": 300, "btn_app": 40, "btn_about": 30, "btn_support": 30}


def settings(_, __):
    keys = ("announce", "announce_en", "about", "about_en", "support_username", "maintenance", "usd_rate", "channel_url",
            "accent", "stars_rate", "low_stock", "notify_sales", "notify_payments", "banner_id",
            "social_tiktok", "social_instagram", "social_telegram", "social_whatsapp", *TEXTS)
    return {**{k: shop.setting(k) for k in keys}, "methods": shop.methods()}


def social(kind, value):
    """Ссылка, @ник или (для WhatsApp) номер телефона."""
    value = str(value or "").strip()[:200]
    base = {"tiktok": "https://www.tiktok.com/@", "instagram": "https://www.instagram.com/", "telegram": "https://t.me/"}
    if kind in base and re.fullmatch(r"@[A-Za-z0-9_.]{2,40}", value):
        return base[kind] + value[1:]
    if kind == "whatsapp" and re.fullmatch(r"\+?[\d ()-]{7,20}", value):
        return "https://wa.me/" + re.sub(r"\D", "", value)
    return value


def save_settings(_, b):
    clean = {
        "announce": str(b["announce"]).strip()[:200], "announce_en": str(b.get("announce_en", "")).strip()[:200], "about": str(b["about"]).strip()[:1500],
        "about_en": str(b.get("about_en", "")).strip()[:1500],
        "support_username": str(b["support_username"]).strip().lstrip("@"), "maintenance": bool(b["maintenance"]),
        "usd_rate": number(b["usd_rate"], 1, 10000),
        "stars_rate": number(b["stars_rate"], 0.1, 100), "low_stock": int(number(b["low_stock"], 0, 1000)),
        "notify_sales": bool(b["notify_sales"]), "notify_payments": bool(b["notify_payments"]),
        "channel_url": str(b["channel_url"]).strip()[:200], "accent": str(b["accent"]),
        "social_tiktok": social("tiktok", b.get("social_tiktok")),
        "social_instagram": social("instagram", b.get("social_instagram")),
        "social_telegram": social("telegram", b.get("social_telegram")),
        "social_whatsapp": social("whatsapp", b.get("social_whatsapp")),
        **{k: str(b[k]).strip()[:n] for k, n in TEXTS.items()},
        "methods": {k: {"enabled": bool(v["enabled"]), "fee": number(v["fee"], 0, 50),
                        "min": int(number(v["min"], 10, 100_000))}
                    for k, v in b["methods"].items() if k in config.METHODS},
    }
    need(re.fullmatch(r"[A-Za-z0-9_]{0,32}", clean["support_username"]), "Юзернейм: только латиница, цифры и _")
    need(all(clean[k] for k in TEXTS), "Название, приветствие и кнопки не могут быть пустыми")
    need(re.fullmatch(r"#[0-9a-fA-F]{6}", clean["accent"]), "Неверный цвет")
    need(not clean["channel_url"] or re.fullmatch(r"https://t\.me/[\w+/-]+", clean["channel_url"]),
         "Ссылка на канал вида https://t.me/name")
    for key in ("social_tiktok", "social_instagram", "social_telegram", "social_whatsapp"):
        need(not clean[key] or re.fullmatch(r"https://[^\s\"'<>]+", clean[key]), "Ссылки на соцсети должны начинаться с https://")
    for key, value in clean.items():
        shop.set_setting(key, value)
    return {}



def news(_, __):
    return {"items": db.q("SELECT * FROM announcements ORDER BY sort DESC,id DESC")}


def save_news(_, b):
    title = str(b.get("title", "")).strip()[:80]
    body = str(b.get("body", "")).strip()[:500]
    title_en = str(b.get("title_en", "")).strip()[:80]
    body_en = str(b.get("body_en", "")).strip()[:500]
    image_url = str(b.get("image_url", "")).strip()[:500]
    link_url = str(b.get("link_url", "")).strip()[:500]
    need(title, "Введите заголовок новости")
    own = re.fullmatch(r"/img/\d+", image_url)
    for value, label in ((image_url, "изображения"), (link_url, "ссылки")):
        need(not value or (own and value == image_url) or (len(value) <= 500 and re.fullmatch(r"https://[^\s\"'<>;()]+", value)),
             f"URL {label} должен быть безопасной HTTPS-ссылкой")
    cta_text = str(b.get("cta_text", "")).strip()[:40]
    cta_text_en = str(b.get("cta_text_en", "")).strip()[:40]
    sort = int(number(b.get("sort", 0), -10000, 10000))
    active = int(bool(b.get("active", True)))
    if b.get("notify") and active:
        send_news(title, body, title_en, body_en)
    if b.get("id"):
        db.run("UPDATE announcements SET title=?,body=?,title_en=?,body_en=?,image_url=?,link_url=?,active=?,cta_text=?,cta_text_en=?,sort=? WHERE id=?",
               title, body, title_en, body_en, image_url, link_url, active, cta_text, cta_text_en, sort, int(b["id"]))
        return {"id": int(b["id"])}
    sort = sort or db.one("SELECT COALESCE(MAX(sort),0)+1 n FROM announcements")["n"]
    return {"id": db.run("INSERT INTO announcements(title,body,title_en,body_en,image_url,link_url,active,sort,created,cta_text,cta_text_en) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                         title, body, title_en, body_en, image_url, link_url, active, sort, db.now(), cta_text, cta_text_en)}


def send_news(title, body, title_en, body_en):
    plain = lambda t: re.sub(r"\*\*|__", "", re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)", r"\1: \2", t))
    for u in db.q("SELECT id,lang FROM users WHERE banned=0"):
        en = u["lang"] == "en"
        text = f"📰 {(en and title_en) or title}\n\n{plain((en and body_en) or body)}"
        _broadcast.submit(lambda i=u["id"], m=text[:3900]: (tg.send(i, m), time.sleep(0.06)))


def delete_news(_, b):
    db.run("DELETE FROM announcements WHERE id=?", int(b["id"]))
    return {}

ACTIONS = {f.__name__: f for f in (
    dashboard, news, save_news, delete_news, products, save_product, delete_product, stock, add_stock, delete_stock, orders, complete_order, refund,
    users, balance, ban, payments, confirm, threads, thread, reply, broadcast, settings, save_settings,
    promos, save_promo, toggle_promo, reviews, delete_review, log, categories, save_category, move_category, delete_category, upload_image, refund_stars, backup_now, banner)}


def handle(admin_id, action, body):
    need(action in ACTIONS, "Неизвестное действие")
    return ACTIONS[action](admin_id, body)
