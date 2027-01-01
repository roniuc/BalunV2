"""Чат-часть бота: три кнопки в меню, всё остальное в приложении."""
import logging
import time
from concurrent.futures import ThreadPoolExecutor

import backup
import config
import db
import shop
import tg

waiting = {}       # user_id -> "support" | "review:<order>"
bot_username = ""
banner_id = None
files = {}         # админ -> присланный файл, который ждёт привязки


def menu_kb():
    app = {"text": shop.setting("btn_app"), "style": "primary"}
    if config.WEBAPP_URL:
        app["web_app"] = {"url": config.WEBAPP_URL + "/"}
    else:
        app["callback_data"] = "nourl"
    kb = [[app], [{"text": shop.setting("btn_about"), "callback_data": "about"},
                  {"text": shop.setting("btn_support"), "callback_data": "support"}]]
    if shop.setting("channel_url"):
        kb.append([{"text": "📣 Наш канал", "url": shop.setting("channel_url")}])
    return kb


BACK = [[{"text": "‹ Назад", "callback_data": "home"}]]


def home(uid, msg=None):
    global banner_id
    if msg:
        tg.call("deleteMessage", chat_id=uid, message_id=msg["message_id"])
    caption = f"{shop.setting('shop_name')}\n{shop.setting('welcome')}"
    params = dict(chat_id=uid, caption=caption, reply_markup={"inline_keyboard": menu_kb()})
    photo = shop.setting("banner_id") or banner_id
    if photo:
        res = tg.call("sendPhoto", photo=photo, **params)
    else:
        data = (config.ROOT / "assets" / "banner.png").read_bytes()
        res = tg.call("sendPhoto", _files={"photo": ("banner.png", data)}, **params)
        if res and res.get("photo"):
            banner_id = res["photo"][-1]["file_id"]
    if not res:
        tg.send(uid, caption, menu_kb())


def screen(uid, msg, text, kb):
    if msg and "photo" in msg:
        if tg.call("editMessageCaption", chat_id=uid, message_id=msg["message_id"], caption=text[:1024],
                   reply_markup={"inline_keyboard": kb}):
            return
    tg.send(uid, text, kb)


def on_callback(cq):
    uid = cq["from"]["id"]
    shop.ensure_user(uid, cq["from"].get("first_name", ""))
    msg, data = cq.get("message"), cq.get("data", "")
    waiting.pop(uid, None)
    note = None
    if data == "about":
        screen(uid, msg, shop.setting("about"), BACK)
    elif data == "support":
        waiting[uid] = "support"
        name = shop.setting("support_username")
        kb = ([[{"text": "Написать оператору", "url": f"https://t.me/{name}"}]] if name else []) + BACK
        screen(uid, msg, "💬 Поддержка\n\nНапишите вопрос одним сообщением, ответим прямо здесь.\n"
                         "Пароли и коды не присылайте.", kb)
    elif data.startswith("rate:"):
        try:
            _, order, stars = data.split(":")
            shop.add_review(uid, int(order), int(stars))
            waiting[uid] = f"review:{order}"
            note = "Спасибо! Отзыв можно написать сообщением"
        except (ValueError, shop.ShopError):
            note = "Заказ не найден"
    elif data.startswith(("fput:", "fnew", "fcat:")):
        if uid in config.ADMIN_IDS:
            file_action(uid, data)
    elif data == "nourl":
        note = "Приложение не настроено: укажите WEBAPP_URL"
    else:
        home(uid, msg)     # «Назад» и кнопки из старых сообщений
    tg.call("answerCallbackQuery", callback_query_id=cq["id"], text=note, show_alert=bool(note))


def restore(uid, document):
    data = tg.download(document["file_id"])
    try:
        backup.restore(data)
        tg.send(uid, "✅ База восстановлена из копии")
    except shop.ShopError as e:
        tg.send(uid, str(e))


def offer_file(uid, document):
    files[uid] = {"file_id": document["file_id"], "name": document.get("file_name", "файл")}
    rows = [[{"text": f"{p['title']}{' ✅' if p['content'] else ''}", "callback_data": f"fput:{p['id']}"}]
            for p in db.q("SELECT * FROM products WHERE kind='file' AND active>=0 ORDER BY id DESC LIMIT 20")]
    rows.append([{"text": "➕ Новый товар из этого файла", "callback_data": "fnew"}])
    tg.send(uid, f"📎 {files[uid]['name']}\nК какому товару прикрепить?", rows)


def file_action(uid, data):
    """Кнопки после отправки файла. Только для администратора."""
    item = files.get(uid)
    if not item:
        return tg.send(uid, "Пришлите файл ещё раз")
    cmd, _, arg = data.partition(":")
    if cmd == "fput":
        p = db.one("SELECT * FROM products WHERE id=? AND kind='file' AND active>=0", int(arg))
        if p:
            db.run("UPDATE products SET content=? WHERE id=?", item["file_id"], p["id"])
            files.pop(uid)
            tg.send(uid, f"✅ Файл прикреплён к «{p['title']}»")
    elif cmd == "fnew":
        waiting[uid] = "fnew"
        tg.send(uid, "Напишите название и цену через черту, например:\nГайд по нейросетям | 199")
    elif cmd == "fcat" and "title" in item:
        cat = db.one("SELECT * FROM categories WHERE id=?", int(arg))
        if cat:
            db.run("""INSERT INTO products(category,category_id,title,subtitle,description,price,color,icon,warranty,
                      kind,content) VALUES(?,?,?,'Файл','',?,?,'code','','file',?)""",
                   cat["name"], cat["id"], item["title"], item["price"], cat["color"], item["file_id"])
            files.pop(uid)
            tg.send(uid, f"✅ Товар «{item['title']}» за {item['price']} ₽ уже в магазине")


def name_file_product(uid, text):
    title, _, price = text.partition("|")
    title, price = title.strip()[:60], price.strip()
    if uid not in files or not title or not price.isdecimal() or not 0 < int(price) <= 1_000_000:
        waiting[uid] = "fnew"
        return tg.send(uid, "Нужно так: Название | цена")
    files[uid].update(title=title, price=int(price))
    rows = [[{"text": c["name"], "callback_data": f"fcat:{c['id']}"}] for c in shop.categories()[:40]]
    if not rows:
        db.run("INSERT INTO categories(name,icon,color) VALUES('Файлы','code','#93a832')")
        rows = [[{"text": "Файлы", "callback_data": f"fcat:{shop.categories()[0]['id']}"}]]
    tg.send(uid, "В какой раздел?", rows)


def on_pre_checkout(pq):
    payload = pq.get("invoice_payload", "")
    p = db.one("SELECT * FROM payments WHERE id=?", int(payload)) if payload.isdigit() else None
    ok = bool(p and p["method"] == "stars" and p["status"] == "new" and p["user_id"] == pq["from"]["id"]
              and pq["currency"] == "XTR" and p["total"] == pq["total_amount"])
    tg.call("answerPreCheckoutQuery", pre_checkout_query_id=pq["id"], ok=ok,
            error_message=None if ok else "Счёт устарел, создайте новый")


def on_message(m):
    if m.get("chat", {}).get("type") != "private":
        return
    uid, text = m["from"]["id"], m.get("text", "")
    if "successful_payment" in m:
        sp = m["successful_payment"]
        shop.complete_payment(int(sp["invoice_payload"]), sp["telegram_payment_charge_id"])
        return
    if uid in config.ADMIN_IDS:
        if "document" in m and m.get("caption", "").strip() == "/restore":
            restore(uid, m["document"])
            return
        caption = m.get("caption", "").split()
        if "document" in m and len(caption) == 2 and caption[0] == "/file" and caption[1].isdigit():
            p = db.one("SELECT title FROM products WHERE id=? AND kind='file' AND active>=0", int(caption[1]))
            if p:
                db.run("UPDATE products SET content=? WHERE id=?", m["document"]["file_id"], int(caption[1]))
            tg.send(uid, f"Файл прикреплён к товару «{p['title']}»" if p else "Нет товара-файла с таким номером")
            return
        if "document" in m:
            offer_file(uid, m["document"])
            return
        if text == "/backup":
            backup.send([uid])
            return
    cmd, _, args = text.partition(" ")
    if cmd == "/start":
        ref = args[4:] if args.startswith("ref_") else ""
        shop.ensure_user(uid, m["from"].get("first_name", ""), int(ref) if ref.isdigit() else None)
        waiting.pop(uid, None)
        home(uid)
        return
    shop.ensure_user(uid, m["from"].get("first_name", ""))
    if cmd == "/paysupport":
        waiting[uid] = "support"
        tg.send(uid, "Опишите проблему с платежом одним сообщением.", BACK)
        return
    if cmd == "/reply" and uid in config.ADMIN_IDS:
        to, _, answer = args.partition(" ")
        if to.isdigit() and answer:
            db.run("INSERT INTO support(user_id,from_admin,text,created) VALUES(?,1,?,?)", int(to), answer, db.now())
            tg.send(int(to), f"💬 Поддержка:\n{answer}")
        return
    state = waiting.pop(uid, "")
    if state == "fnew" and uid in config.ADMIN_IDS and text:
        name_file_product(uid, text)
    elif state == "support" and text:
        try:
            shop.support_message(uid, text)
            tg.send(uid, "Отправлено, ответим здесь.", BACK)
        except shop.ShopError as e:
            tg.send(uid, str(e), BACK)
    elif state.startswith("review:") and text:
        db.run("UPDATE reviews SET text=? WHERE order_id=? AND user_id=?", text[:500], int(state[7:]), uid)
        tg.send(uid, "Отзыв сохранён", BACK)
    else:
        home(uid)


def on_update(u):
    if "callback_query" in u:
        on_callback(u["callback_query"])
    elif "pre_checkout_query" in u:
        on_pre_checkout(u["pre_checkout_query"])
    elif "message" in u:
        on_message(u["message"])


# 8 очередей: разные пользователи обслуживаются параллельно, сообщения одного — по порядку
workers = [ThreadPoolExecutor(1) for _ in range(8)]


def safe_update(u):
    try:
        on_update(u)
    except Exception:
        logging.exception("Ошибка обработки апдейта")


def dispatch(u):
    obj = u.get("callback_query") or u.get("message") or u.get("pre_checkout_query") or {}
    workers[obj.get("from", {}).get("id", 0) % len(workers)].submit(safe_update, u)


def poll():
    global bot_username
    me = tg.call("getMe")
    if not me:
        raise SystemExit("Не удалось подключиться: проверьте BOT_TOKEN и сеть")
    bot_username = me["username"]
    if config.WEBAPP_URL:
        tg.call("setChatMenuButton", menu_button={"type": "web_app", "text": "Магазин",
                                                   "web_app": {"url": config.WEBAPP_URL + "/"}})
    offset = 0
    while True:
        updates = tg.call("getUpdates", offset=offset, timeout=30, _timeout=40)
        if updates is None:
            time.sleep(3)
            continue
        for u in updates:
            offset = u["update_id"] + 1
            dispatch(u)
