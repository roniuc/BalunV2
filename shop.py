"""Бизнес-логика: общая для бота, мини-приложения и API."""
import json
import logging
import hashlib
import hmac
import math
import secrets
import urllib.error
import urllib.parse
import urllib.request

import config
import db
import tg


class ShopError(Exception):
    pass


DEFAULTS = {"announce": "", "support_username": "", "maintenance": False, "ref_percent": config.REF_PERCENT,
            "usd_rate": config.USD_RATE, "methods": {},
            "shop_name": config.SHOP_NAME, "welcome": "Игровые товары и подписки на нейросети 🎈",
            "welcome_en": "Games, digital goods and subscriptions 🎈", "announce_en": "", "about_en": "Balun Market — digital goods, game items and subscriptions. Instant delivery after payment.",
            "social_tiktok": "", "social_instagram": "", "social_telegram": "", "social_whatsapp": "",
            "btn_app": "✨️ Открыть приложение", "btn_about": "О нас", "btn_support": "Поддержка",
            "channel_url": "", "banner_id": "", "accent": "#ff6b57", "stars_rate": 1.0,
            "low_stock": 3, "notify_sales": True, "notify_payments": True, "last_backup": 0,
            "about": "Balun Market — магазин игровых товаров и подписок на нейросети.\n"
                     "Товар выдаётся сразу после оплаты с баланса."}


def setting(key):
    row = db.one("SELECT value FROM settings WHERE key=?", key)
    return json.loads(row["value"]) if row else DEFAULTS[key]


def set_setting(key, value):
    db.run("INSERT INTO settings VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
           key, json.dumps(value, ensure_ascii=False))


def notify_admins(text, en=None):
    for admin_id in config.ADMIN_IDS:
        row = db.one("SELECT lang FROM users WHERE id=?", admin_id)
        tg.send_later(admin_id, en if en and row and row["lang"] == "en" else text)


def check_promo(c, uid, code, kind):
    p = c.execute("SELECT * FROM promos WHERE code=? AND active=1", (code.strip().upper(),)).fetchone()
    if not p or p["kind"] != kind or (p["expires"] and p["expires"] < db.now()):
        hint = "Это скидочный промокод, введите его в корзине" if p and p["kind"] == "percent" else \
            "Это бонусный промокод, введите его в профиле" if p and p["kind"] == "bonus" else "Промокод не найден"
        raise ShopError(hint)
    if p["used"] >= p["max_uses"]:
        raise ShopError("Промокод закончился")
    if c.execute("SELECT 1 FROM promo_uses WHERE code=? AND user_id=?", (p["code"], uid)).fetchone():
        raise ShopError("Вы уже использовали этот промокод")
    return p


def use_promo(c, uid, code):
    c.execute("INSERT INTO promo_uses VALUES(?,?)", (code, uid))
    c.execute("UPDATE promos SET used=used+1 WHERE code=?", (code,))


def redeem_bonus(uid, code):
    check_banned(uid)
    with db.tx() as c:
        p = check_promo(c, uid, code, "bonus")
        use_promo(c, uid, p["code"])
        c.execute("UPDATE users SET balance=balance+? WHERE id=?", (p["value"], uid))
        c.execute("INSERT INTO balance_log(user_id,amount,reason,admin_id,created) VALUES(?,?,?,0,?)",
                  (uid, p["value"], f"Промокод {p['code']}", db.now()))
    return p["value"]


def discount(uid, code):
    with db.tx() as c:
        return check_promo(c, uid, code, "percent")["value"]


def categories():
    return db.q("SELECT id,name,name_en,parent_id,image_id,icon,color FROM categories ORDER BY sort, id")


def toggle_favorite(uid, pid):
    if db.one("SELECT 1 x FROM favorites WHERE user_id=? AND product_id=?", uid, pid):
        db.run("DELETE FROM favorites WHERE user_id=? AND product_id=?", uid, pid)
    else:
        db.run("INSERT INTO favorites VALUES(?,?)", uid, pid)


def methods():
    saved, result = setting("methods"), []
    for key, (name, fee, minimum, provider) in config.METHODS.items():
        o = saved.get(key, {})
        enabled = o.get("enabled", True)
        result.append({"id": key, "name": name, "fee": o.get("fee", fee), "min": o.get("min", minimum),
                       "provider": provider, "enabled": enabled,
                       "ready": enabled and config.provider_ready(provider)})
    return result


def check_banned(uid):
    u = db.one("SELECT banned FROM users WHERE id=?", uid)
    if u and u["banned"]:
        raise ShopError("Доступ ограничен. Напишите в поддержку.")


def ensure_user(uid, name="", ref=None, username=None, language=None):
    """Create/update Telegram profile metadata without changing balances or referral attribution."""
    language = ("en" if str(language).lower().startswith("en") else "ru") if language is not None else None
    existing = db.one("SELECT id FROM users WHERE id=?", uid)
    if not existing:
        if ref == uid or not db.one("SELECT 1 x FROM users WHERE id=?", ref or 0):
            ref = None
        db.run("INSERT OR IGNORE INTO users(id,name,username,lang,ref_by,created) VALUES(?,?,?,?,?,?)",
               uid, name or "", username or "", language or "ru", ref, db.now())
    else:
        if name or username is not None:
            db.run("UPDATE users SET name=CASE WHEN ?<>'' THEN ? ELSE name END, username=COALESCE(?,username) WHERE id=?",
                   name or "", name or "", username, uid)
    return db.one("SELECT * FROM users WHERE id=?", uid)


def money(rub, currency="RUB"):
    if currency == "USD":
        return f"${rub / setting('usd_rate'):.2f}"
    return f"{rub:,}".replace(",", " ") + " ₽"


def products():
    return db.q("""
      WITH s AS (SELECT product_id, COUNT(*) n FROM stock WHERE order_id IS NULL GROUP BY product_id),
           o AS (SELECT product_id, COUNT(*) n FROM orders WHERE refunded=0 GROUP BY product_id),
           r AS (SELECT product_id, COUNT(*) n, ROUND(AVG(stars),1) a FROM reviews GROUP BY product_id)
      SELECT p.id, p.category, p.title, p.title_en, p.subtitle, p.subtitle_en, p.description, p.description_en, p.price, p.old_price, p.color, p.icon,
        p.warranty, p.warranty_en, p.ask, p.ask_en, p.active, p.pinned, p.kind, p.category_id, p.image_id,   -- content покупателю не отдаём
        CASE WHEN p.kind='code' THEN COALESCE(s.n,0) WHEN p.kind='manual' OR p.content<>'' THEN 999 ELSE 0 END stock, COALESCE(o.n,0) sold, COALESCE(r.n,0) reviews, r.a rating
      FROM products p LEFT JOIN s ON s.product_id=p.id LEFT JOIN o ON o.product_id=p.id
      LEFT JOIN r ON r.product_id=p.id WHERE p.active=1 ORDER BY p.pinned DESC, sold DESC, p.id""")


def deliver(uid, order_id, title, kind, content):
    """Deliver a purchased item with customer-facing text in their selected language."""
    user = db.one("SELECT lang FROM users WHERE id=?", uid) or {}
    en = user.get("lang") == "en"
    product = db.one("SELECT title_en FROM products WHERE id=(SELECT product_id FROM orders WHERE id=?)", order_id)
    if en and product and product.get("title_en"):
        title = product["title_en"]
    rate = [[{"text": f"{n}★", "callback_data": f"rate:{order_id}:{n}"} for n in range(1, 6)]]
    if kind == "manual":
        message = f"🕐 Order #{order_id}: {title}\nYour order is being processed. We will message you when it is ready." if en else f"🕐 Заказ №{order_id}: {title}\nПринят в работу, напишем, когда будет готово."
        tg.send_later(uid, message)
    elif kind == "file":
        caption = f"✅ Order #{order_id}: {title}" if en else f"✅ Заказ №{order_id}: {title}"
        tg.later("sendDocument", chat_id=uid, document=content, caption=caption, reply_markup={"inline_keyboard": rate})
    else:
        message = f"✅ Order #{order_id}: {title}\n\n{content}" if en else f"✅ Заказ №{order_id}: {title}\n\n{content}"
        tg.send_later(uid, message, rate)


def buy(uid, product_ids, promo=None, info=""):
    """Покупка одного или нескольких товаров одной транзакцией."""
    if not product_ids or len(product_ids) > 20:
        raise ShopError("От 1 до 20 товаров за раз")
    check_banned(uid)
    if setting("maintenance") and uid not in config.ADMIN_IDS:
        raise ShopError("Идут технические работы, покупки скоро откроются")
    result = []
    batch_id = secrets.token_hex(8)
    with db.tx() as c:
        code = check_promo(c, uid, promo, "percent") if promo else None
        if code:
            use_promo(c, uid, code["code"])
        for pid in product_ids:
            p = c.execute("SELECT * FROM products WHERE id=? AND active=1", (pid,)).fetchone()
            if not p:
                raise ShopError("Товар не найден")
            kind, item, content, status = p["kind"], None, p["content"], "done"
            if kind == "code":
                item = c.execute("SELECT * FROM stock WHERE product_id=? AND order_id IS NULL LIMIT 1", (pid,)).fetchone()
                content = item["content"] if item else ""
            elif kind == "manual":
                content, status = "", "pending"
                if not info.strip():
                    raise ShopError(f"{p['title']}: заполните «{p['ask'] or 'Данные для заказа'}»")
            if not content and kind != "manual":
                raise ShopError(f"{p['title']}: нет в наличии")
            price = max(1, p["price"] * (100 - code["value"]) // 100) if code else p["price"]
            paid = c.execute("UPDATE users SET balance=balance-? WHERE id=? AND balance>=?",
                             (price, uid, price)).rowcount
            if not paid:
                raise ShopError("Недостаточно средств, пополните баланс")
            oid = c.execute("INSERT INTO orders(user_id,product_id,price,content,created,status,info,batch_id) "
                            "VALUES(?,?,?,?,?,?,?,?)", (uid, pid, price, content, db.now(), status,
                                                      info.strip()[:500] if kind == "manual" else "", batch_id)).lastrowid
            if item:
                c.execute("UPDATE stock SET order_id=? WHERE id=?", (oid, item["id"]))
            result.append({"id": oid, "title": p["title"], "content": content, "price": price, "pid": pid, "kind": kind})
    for o in result:
        deliver(uid, o["id"], o["title"], o["kind"], o["content"])
        if o["kind"] == "manual":
            notify_admins(f"🛠 Нужно выполнить заказ №{o['id']}: {o['title']}, клиент {uid}\n"
                          f"Данные: {info.strip()[:500]}\nАдмин-панель → Заказы",
                          f"🛠 Order #{o['id']} needs fulfilment: {o['title']}, customer {uid}\nDetails: {info.strip()[:500]}\nAdmin panel → Orders")
    if setting("notify_sales"):
        for o in result:
            notify_admins(f"🛒 Продажа №{o['id']}: {o['title']} за {money(o['price'])}, клиент {uid}",
                          f"🛒 Sale #{o['id']}: {o['title']} for {money(o['price'])}, customer {uid}")
    for pid in set(product_ids):
        row = db.one("SELECT p.title, p.kind, (SELECT COUNT(*) FROM stock s WHERE s.product_id=p.id AND s.order_id IS NULL) n "
                     "FROM products p WHERE p.id=?", pid)
        if row["kind"] == "code" and row["n"] <= setting("low_stock"):
            notify_admins(f"⚠️ Заканчивается склад: {row['title']} (№{pid}), осталось {row['n']}",
                          f"⚠️ Low stock: {row['title']} (#{pid}), {row['n']} left")
    return [{"id": o["id"], "title": o["title"], "content": "" if o["kind"] == "file" else o["content"]}
            for o in result]


def pay_referrals():
    with db.tx() as c:
        for r in c.execute("SELECT * FROM ref_rewards WHERE paid=0 AND due<=?", (db.now(),)).fetchall():
            c.execute("UPDATE users SET balance=balance+? WHERE id=?", (r["amount"], r["referrer"]))
            c.execute("UPDATE ref_rewards SET paid=1 WHERE id=?", (r["id"],))


def add_review(uid, order_id, stars, text=None):
    o = db.one("SELECT * FROM orders WHERE id=? AND user_id=?", order_id, uid)
    if not o or not 1 <= stars <= 5:
        raise ShopError("Заказ не найден")
    db.run("""INSERT INTO reviews VALUES(?,?,?,?,?,?) ON CONFLICT(order_id) DO UPDATE SET stars=excluded.stars,
              text=CASE WHEN excluded.text='' THEN text ELSE excluded.text END""",
           order_id, uid, o["product_id"], stars, text or "", db.now())


def crypto_api(method, params):
    req = urllib.request.Request(f"{config.CRYPTOBOT_API}/{method}", json.dumps(params).encode(),
                                 {"Content-Type": "application/json",
                                  "Crypto-Pay-API-Token": config.CRYPTOBOT_TOKEN,
                                  "User-Agent": "shopbot"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.load(r)
        return data["result"] if data.get("ok") else None
    except (OSError, ValueError, KeyError) as e:
        logging.warning("CryptoBot: %s", type(e).__name__)
        return None


def cardlink_api(method, params, post=False):
    query = urllib.parse.urlencode(params)
    url = f"{config.CARDLINK_API}/{method}" + ("" if post else f"?{query}")
    req = urllib.request.Request(url, query.encode() if post else None,
                                 {"Authorization": f"Bearer {config.CARDLINK_TOKEN}", "Accept": "application/json",
                                  "User-Agent": "BalunMarket"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.load(r)
    except (OSError, ValueError) as e:
        logging.warning("CardLink %s: %s", method, type(e).__name__)
        return None
    # в примерах документации success бывает и true, и "true"
    if str(data.get("success")).lower() != "true":
        logging.warning("CardLink %s: отказ %s", method, data.get("message", ""))
        return None
    return data


def cardlink_bill(pid, total, bot_username):
    back = f"https://t.me/{bot_username}"
    return cardlink_api("bill/create", {
        "shop_id": config.CARDLINK_SHOP_ID, "amount": f"{total:.2f}", "currency_in": "RUB",
        "order_id": str(pid), "custom": str(pid), "type": "normal", "ttl": 3600, "locale": "ru",
        "name": "Пополнение баланса", "description": f"Пополнение баланса №{pid}",
        "payment_method": "SBP", "payer_pays_commission": 0,  # комиссия уже включена в сумму
        "success_url": f"{config.WEBAPP_URL}/pay/success", "fail_url": f"{config.WEBAPP_URL}/pay/fail",
        "return_url": back}, post=True)


def cardlink_verify(payment):
    """Статус берём у самого CardLink: уведомлению на слово не верим."""
    bill = payment["external_id"][3:]
    st = cardlink_api("bill/status", {"id": bill})
    if (st and st.get("status") in ("SUCCESS", "OVERPAID") and str(st.get("order_id")) == str(payment["id"])
            and float(st.get("amount", 0)) >= payment["total"]):
        complete_payment(payment["id"])
        return True
    return False


def cardlink_postback(form):
    """Result URL. Возвращает HTTP-код: не 200 — CardLink повторит уведомление."""
    out, inv = form.get("OutSum", ""), form.get("InvId", "")
    sign = hashlib.md5(f"{out}:{inv}:{config.CARDLINK_TOKEN}".encode()).hexdigest().upper()
    if not config.CARDLINK_TOKEN or not hmac.compare_digest(sign.encode(), form.get("SignatureValue", "").encode()):
        return 403
    if form.get("Status") not in ("SUCCESS", "OVERPAID") or not inv.isdigit():
        return 200
    p = db.one("SELECT * FROM payments WHERE id=? AND external_id LIKE 'cl:%'", int(inv))
    if not p or p["status"] in ("paid", "refunded"):
        return 200
    return 200 if cardlink_verify(p) else 503


def xrocket_api(method, params=None, body=None):
    url = f"{config.XROCKET_API}/api/v1/{method}" + (f"?{urllib.parse.urlencode(params)}" if params else "")
    req = urllib.request.Request(url, json.dumps(body).encode() if body else None,
                                 {"Authorization": f"Bearer {config.XROCKET_TOKEN}", "Accept": "application/json",
                                  "Content-Type": "application/json", "User-Agent": "BalunMarket"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.load(r)
        data = data.get("data", data)
        return data if isinstance(data, dict) else None
    except urllib.error.HTTPError as e:
        logging.warning("xRocket %s: HTTP %s %s", method, e.code, e.read(300).decode(errors="replace"))
    except (OSError, ValueError, AttributeError) as e:
        logging.warning("xRocket %s: %s", method, type(e).__name__)
    return None


def check_xrocket():
    if not config.XROCKET_TOKEN:
        return
    for p in db.q("SELECT * FROM payments WHERE status='new' AND external_id LIKE 'xr:%' AND created>? "
                  "ORDER BY id DESC LIMIT 30", db.now() - 7200):
        inv = xrocket_api("invoice", {"invoiceId": p["external_id"][3:]})
        if inv and inv.get("status") == "paid" and str(inv.get("clientInvoiceId")) == f"bm-{p['id']}-{p['created']}":
            complete_payment(p["id"])


def refund_stars(pid):
    p = db.one("SELECT * FROM payments WHERE id=? AND method='stars' AND status='paid'", pid)
    if not p or not p["external_id"]:
        raise ShopError("Возврат возможен только для оплаченного платежа Stars")
    with db.tx() as c:
        if not c.execute("UPDATE users SET balance=balance-? WHERE id=? AND balance>=?",
                         (p["amount"], p["user_id"], p["amount"])).rowcount:
            raise ShopError("Клиент уже потратил эти деньги")
        c.execute("UPDATE payments SET status='refunded' WHERE id=?", (pid,))
    if not tg.call("refundStarPayment", user_id=p["user_id"], telegram_payment_charge_id=p["external_id"]):
        with db.tx() as c:
            c.execute("UPDATE users SET balance=balance+? WHERE id=?", (p["amount"], p["user_id"]))
            c.execute("UPDATE payments SET status='paid' WHERE id=?", (pid,))
        raise ShopError("Telegram не принял возврат")


def create_payment(uid, method, amount, bot_username=""):
    """Возвращает {'message': str, 'url': str}."""
    m = next((x for x in methods() if x["id"] == method), None)
    if not m:
        raise ShopError("Неизвестный способ оплаты")
    check_banned(uid)
    if not m["ready"]:
        raise ShopError(config.SOON)
    low = max(m["min"], config.MIN_TOPUP)
    if not isinstance(amount, int) or not low <= amount <= config.MAX_TOPUP:
        raise ShopError(f"Сумма от {low} до {config.MAX_TOPUP} ₽")
    total = math.ceil(amount * (100 + m["fee"]) / 100 - 1e-9)
    stars = m["provider"] == "stars"
    if stars:
        total = math.ceil(total / setting("stars_rate") - 1e-9)
    created = db.now()
    pid = db.run("INSERT INTO payments(user_id,method,amount,total,created) VALUES(?,?,?,?,?)",
                 uid, method, amount, total, created)
    url = external = None
    if m["provider"] == "cardlink":
        bill = cardlink_bill(pid, total, bot_username)
        if bill:
            url, external = bill.get("link_page_url"), f"cl:{bill.get('bill_id')}"
    elif stars:
        url = tg.call("createInvoiceLink", title="Пополнение баланса", description=f"+{amount} ₽ на баланс",
                      payload=str(pid), currency="XTR", prices=[{"label": "Баланс", "amount": total}])
    elif m["provider"] == "xrocket":
        inv = xrocket_api("invoices", body={
            "priceCurrency": "USDT", "priceAmount": f"{total / setting('usd_rate'):.2f}",
            "clientInvoiceId": f"bm-{pid}-{created}", "expiresIn": 3600_000})
        link = ((inv or {}).get("links") or {}).get("telegramBotLink")
        if link and inv.get("id"):
            url, external = link, f"xr:{inv['id']}"
    else:
        inv = crypto_api("createInvoice", {"currency_type": "fiat", "fiat": "RUB",
                                           "amount": str(total), "payload": str(pid)})
        if inv:
            url, external = inv["bot_invoice_url"], f"cb:{inv['invoice_id']}"
    if not url:
        db.run("UPDATE payments SET status='failed' WHERE id=?", pid)
        raise ShopError("Платёжный сервис не отвечает, попробуйте позже")
    if stars:
        return {"message": "Счёт создан", "url": url, "stars": True}
    db.run("UPDATE payments SET external_id=? WHERE id=?", external, pid)
    tg.send_later(uid, f"Счёт №{pid} на {total} ₽. На баланс поступит {amount} ₽.",
                  [[{"text": "Оплатить", "url": url}]])
    return {"message": "Счёт создан", "url": url}


def check_cardlink():
    if not config.provider_ready("cardlink"):
        return
    for p in db.q("SELECT * FROM payments WHERE status='new' AND external_id LIKE 'cl:%' AND created>? "
                  "ORDER BY id DESC LIMIT 30", db.now() - 7200):
        cardlink_verify(p)


def complete_payment(pid, external_id=None):
    """Зачисляет платёж ровно один раз."""
    with db.tx() as c:
        p = c.execute("SELECT * FROM payments WHERE id=?", (pid,)).fetchone()
        if not p or p["status"] in ("paid", "refunded"):
            return False
        c.execute("UPDATE payments SET status='paid', external_id=COALESCE(?,external_id) WHERE id=?",
                  (external_id, pid))
        c.execute("UPDATE users SET balance=balance+? WHERE id=?", (p["amount"], p["user_id"]))
    u = db.one("SELECT lang FROM users WHERE id=?", p["user_id"]) or {}
    message = f"✅ Balance topped up by {money(p['amount'])}" if u.get("lang") == "en" else f"✅ Баланс пополнен на {money(p['amount'])}"
    tg.send(p["user_id"], message)
    if setting("notify_payments"):
        notify_admins(f"💳 Пополнение №{pid}: {money(p['amount'])}, клиент {p['user_id']}",
                      f"💳 Top-up #{pid}: {money(p['amount'])}, customer {p['user_id']}")
    return True


def check_crypto():
    if not config.CRYPTOBOT_TOKEN:
        return
    pending = db.q("SELECT id, external_id FROM payments WHERE status='new' AND external_id LIKE 'cb:%' "
                   "AND created>? ORDER BY id DESC LIMIT 100", db.now() - 86400)
    if not pending:
        return
    res = crypto_api("getInvoices", {"invoice_ids": ",".join(p["external_id"][3:] for p in pending)})
    paid = {f"cb:{i['invoice_id']}" for i in (res or {}).get("items", []) if i["status"] == "paid"}
    for p in pending:
        if p["external_id"] in paid:
            complete_payment(p["id"])


def support_message(uid, text):
    check_banned(uid)
    text = (text or "").strip()[:2000]
    if not text:
        raise ShopError("Пустое сообщение")
    db.run("INSERT INTO support(user_id,from_admin,text,created) VALUES(?,0,?,?)", uid, text, db.now())
    for admin in config.ADMIN_IDS:
        tg.send_later(admin, f"💬 Вопрос от {uid}:\n{text}\n\nОтветить: админ-панель или /reply {uid} текст")
