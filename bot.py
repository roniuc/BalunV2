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
banner_ids = {}
files = {}         # админ -> присланный файл, который ждёт привязки


def user_lang(uid):
    row = db.one("SELECT lang FROM users WHERE id=?", uid)
    return row.get("lang", "ru") if row else "ru"


def tr(uid, ru, en):
    return en if user_lang(uid) == "en" else ru


def update_menu(uid):
    if config.WEBAPP_URL:
        return tg.call("setChatMenuButton", chat_id=uid, menu_button={"type": "web_app", "text": "Open",
                                                                         "web_app": {"url": config.WEBAPP_URL + "/"}})
    return None


def menu_kb(uid=None):
    app = {"text": tr(uid, shop.setting("btn_app"), "✨️ Open") if uid else "✨️ Open", "style": "primary"}
    if config.WEBAPP_URL:
        app["web_app"] = {"url": config.WEBAPP_URL + "/"}
    else:
        app["callback_data"] = "nourl"
    kb = [[app], [{"text": tr(uid, shop.setting("btn_about"), "About") if uid else "About", "callback_data": "about"},
                  {"text": tr(uid, shop.setting("btn_support"), "Support") if uid else "Support", "callback_data": "support"}]]
    if shop.setting("channel_url"):
        kb.append([{"text": tr(uid, "📣 Наш канал", "📣 Our channel") if uid else "📣 Our channel", "url": shop.setting("channel_url")}])
    return kb


def back_kb(uid):
    return [[{"text": tr(uid, "‹ Назад", "‹ Back"), "callback_data": "home"}]]


def home(uid, msg=None):
    lang = user_lang(uid)
    if msg:
        tg.call("deleteMessage", chat_id=uid, message_id=msg["message_id"])
    caption = f"{shop.setting('shop_name')}\n{shop.setting('welcome_en') if user_lang(uid) == 'en' else shop.setting('welcome')}"
    # Telegram menu button is configured per chat so its label follows the user's language.
    if config.WEBAPP_URL:
        tg.call("setChatMenuButton", chat_id=uid, menu_button={"type": "web_app", "text": "Open",
                                                                 "web_app": {"url": config.WEBAPP_URL + "/"}})
    params = dict(chat_id=uid, caption=caption, reply_markup={"inline_keyboard": menu_kb(uid)})
    photo = shop.setting("banner_id") or banner_ids.get(lang)
    if photo:
        res = tg.call("sendPhoto", photo=photo, **params)
    else:
        data = (config.ROOT / "assets" / ("banner_en.png" if lang == "en" else "banner.png")).read_bytes()
        res = tg.call("sendPhoto", _files={"photo": ("banner.png", data)}, **params)
        if res and res.get("photo"):
            banner_ids[lang] = res["photo"][-1]["file_id"]
    if not res:
        tg.send(uid, caption, menu_kb(uid))


def screen(uid, msg, text, kb):
    if msg and "photo" in msg:
        if tg.call("editMessageCaption", chat_id=uid, message_id=msg["message_id"], caption=text[:1024],
                   reply_markup={"inline_keyboard": kb}):
            return
    tg.send(uid, text, kb)


def on_callback(cq):
    uid = cq["from"]["id"]
    shop.ensure_user(uid, cq["from"].get("first_name", ""), username=cq["from"].get("username"), language=cq["from"].get("language_code", "ru"))
    msg, data = cq.get("message"), cq.get("data", "")
    waiting.pop(uid, None)
    note = None
    if data == "about":
        screen(uid, msg, shop.setting("about_en") if user_lang(uid) == "en" else shop.setting("about"), back_kb(uid))
    elif data == "support":
        waiting[uid] = "support"
        name = shop.setting("support_username")
        kb = ([[{"text": tr(uid, "Написать оператору", "Contact an agent"), "url": f"https://t.me/{name}"}]] if name else []) + back_kb(uid)
        message = ("💬 Support\n\nSend your question in one message. We will reply here.\nNever send passwords or verification codes." if user_lang(uid) == "en"
                   else "💬 Поддержка\n\nНапишите вопрос одним сообщением, ответим прямо здесь.\nПароли и коды не присылайте.")
        screen(uid, msg, message, kb)
    elif data.startswith("rate:"):
        try:
            _, order, stars = data.split(":")
            shop.add_review(uid, int(order), int(stars))
            waiting[uid] = f"review:{order}"
            note = tr(uid, "Спасибо! Отзыв можно написать сообщением", "Thanks! You can add a written review in a message")
        except (ValueError, shop.ShopError):
            note = tr(uid, "Заказ не найден", "Purchase not found")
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
        shop.ensure_user(uid, m["from"].get("first_name", ""), None, m["from"].get("username"), m["from"].get("language_code", "ru"))
        waiting.pop(uid, None)
        home(uid)
        return
    shop.ensure_user(uid, m["from"].get("first_name", ""), username=m["from"].get("username"), language=m["from"].get("language_code", "ru"))
    if cmd == "/paysupport":
        waiting[uid] = "support"
        tg.send(uid, tr(uid, "Опишите проблему с платежом одним сообщением.", "Describe your payment issue in one message."), back_kb(uid))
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
            tg.send(uid, tr(uid, "Отправлено, ответим здесь.", "Message sent. We will reply here."), back_kb(uid))
        except shop.ShopError as e:
            tg.send(uid, str(e), back_kb(uid))
    elif state.startswith("review:") and text:
        db.run("UPDATE reviews SET text=? WHERE order_id=? AND user_id=?", text[:500], int(state[7:]), uid)
        tg.send(uid, tr(uid, "Отзыв сохранён", "Review saved"), back_kb(uid))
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
        tg.call("setChatMenuButton", menu_button={"type": "web_app", "text": "Open", "web_app": {"url": config.WEBAPP_URL + "/"}})
    offset = 0
    while True:
        updates = tg.call("getUpdates", offset=offset, timeout=30, _timeout=40)
        if updates is None:
            time.sleep(3)
            continue
        for u in updates:
            offset = u["update_id"] + 1
            dispatch(u)
