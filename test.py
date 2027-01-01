"""python test.py — проверка логики с поддельными Telegram и CardLink."""
import hashlib, hmac, json, threading, time, urllib.error, urllib.parse, urllib.request
import config
config.BOT_TOKEN, config.ADMIN_IDS, config.PORT, config.WEBAPP_URL = "1:test", {99}, 0, "https://x.test"
config.CARDLINK_TOKEN = config.CARDLINK_SHOP_ID = config.CRYPTOBOT_TOKEN = config.XROCKET_TOKEN = ""
import tg
sent = []
tg.call = lambda method, _files=None, _timeout=0, **p: sent.append((method, p)) or {"message_id": 1, "photo": [{"file_id": "f"}]}
import admin, backup, bot, db, demo, shop, web
db.init(":memory:")
demo.seed()

def msg(uid, text, name="Тест"):
    bot.on_update({"message": {"chat": {"type": "private"}, "from": {"id": uid, "first_name": name}, "text": text}})
def press(uid, data):
    bot.on_update({"callback_query": {"id": "1", "from": {"id": uid}, "data": data, "message": {"message_id": 1, "photo": []}}})
def bal(uid):
    return db.one("SELECT balance FROM users WHERE id=?", uid)["balance"]
def fails(fn):
    try:
        fn()
    except shop.ShopError:
        return True
    return False

# меню из трёх кнопок
msg(99, "/start", "Админ"); msg(1, "/start"); msg(2, "/start ref_1", "Анна")
assert sum(len(r) for r in bot.menu_kb()) == 3
for d in ["about", "support", "home", "cat", "nourl"]:
    press(2, d)
press(2, "support"); msg(2, "Где мой заказ?")

# без ключей все способы — заглушки
assert fails(lambda: shop.create_payment(2, "sbp", 500))
assert [m["id"] for m in shop.methods() if m["ready"]] == ["stars"]

# CardLink: ключи вписали — заработало
config.CARDLINK_TOKEN, config.CARDLINK_SHOP_ID = "secret", "shop1"
calls, status = [], {"status": "NEW"}
def fake(method, params, post=False):
    calls.append((method, params))
    if method == "bill/create":
        return {"success": "true", "bill_id": "B1", "link_page_url": "https://cardlink.link/transfer/B1"}
    return {"success": True, "order_id": "1", "amount": 1045, **status}
shop.cardlink_api = fake
assert shop.create_payment(2, "sbp", 1000, "b")["url"].endswith("B1")
assert calls[0][1]["amount"] == "1045.00" and calls[0][1]["payment_method"] == "SBP" and calls[0][1]["shop_id"] == "shop1"

srv = web.serve(); threading.Thread(target=srv.serve_forever, daemon=True).start()
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def send(path, body, headers={}):
    req = urllib.request.Request(f"http://127.0.0.1:{srv.server_port}{path}", body, headers)
    try:
        with opener.open(req) as r: return r.status, r.read()
    except urllib.error.HTTPError as e: return e.code, e.read()
def postback(state, token="secret"):
    sign = hashlib.md5(f"1045.00:1:{token}".encode()).hexdigest().upper()
    form = {"OutSum": "1045.00", "InvId": "1", "Status": state, "SignatureValue": sign}
    return send("/pay/cardlink/result", urllib.parse.urlencode(form).encode())[0]
assert postback("SUCCESS", "wrong") == 403 and bal(2) == 0
assert postback("FAIL") == 200 and bal(2) == 0
assert postback("SUCCESS") == 503 and bal(2) == 0          # CardLink ещё не подтверждает оплату
status["status"] = "SUCCESS"
assert postback("SUCCESS") == 200 and postback("SUCCESS") == 200 and bal(2) == 1000   # ровно один раз
assert send("/pay/success", b"")[0] == 200

def auth(uid):
    d = {"auth_date": str(int(time.time())), "user": json.dumps({"id": uid})}
    secret = hmac.new(b"WebAppData", b"1:test", hashlib.sha256).digest()
    d["hash"] = hmac.new(secret, "\n".join(f"{k}={v}" for k, v in sorted(d.items())).encode(), hashlib.sha256).hexdigest()
    return urllib.parse.urlencode(d)
def post(path, uid, **body):
    code, data = send(path, json.dumps(body).encode(), {"X-Init-Data": auth(uid)})
    return code, json.loads(data)

assert send("/api/state", b"{}", {"X-Init-Data": "hash=bad"})[0] == 401
assert post("/api/admin/dashboard", 2)[0] == 403
A = lambda action, **b: post("/api/admin/" + action, 99, **b)
for action in ["dashboard", "products", "orders", "users", "payments", "threads", "settings"]:
    assert A(action)[0] == 200, action
form = dict(title="Тест", category_id=db.one("SELECT id FROM categories")["id"], price=100, old_price=200, color="#112233", icon="game", active=True)
pid = A("save_product", **form)[1]["id"]
assert A("save_product", **{**form, "price": -1})[0] == 400
assert A("add_stock", id=pid, codes="A\nB\n")[1]["added"] == 2
assert post("/api/buy", 2, ids=[pid])[0] == 200 and bal(2) == 900
order = db.one("SELECT id FROM orders")["id"]
assert post("/api/review", 2, order=order, stars=4, text="норм")[0] == 200
assert A("refund", id=order)[0] == 200 and A("refund", id=order)[0] == 400 and bal(2) == 1000
assert A("balance", id=2, amount=-5000)[0] == 400 and A("balance", id=2, amount=50)[0] == 200 and bal(2) == 1050
assert A("ban", id=2, banned=True)[0] == 200 and post("/api/buy", 2, ids=[pid])[0] == 400
A("ban", id=2, banned=False)
s = A("settings")[1]
s["methods"] = {m["id"]: m for m in s["methods"]}
s["methods"]["sbp"]["fee"] = 10; s["announce"] = "Скидки!"
assert A("save_settings", **s)[0] == 200
st = post("/api/state", 2)[1]
assert st["announce"] == "Скидки!" and st["methods"][0]["fee"] == 10 and st["shop"] == "Balun Market" and not st["admin"]
assert A("reply", id=2, text="Привет")[0] == 200 and A("thread", id=2)[1]["items"][-1]["from_admin"] == 1
assert A("delete_product", id=pid)[0] == 200 and A("broadcast", text="hi")[1]["count"] == 3
# промокоды: бонус один раз, скидка в корзине
assert A("save_promo", code="gift100", kind="bonus", value=100, max_uses=5)[0] == 200
assert A("save_promo", code="SALE50", kind="percent", value=50, max_uses=1)[0] == 200
before = bal(2)
assert post("/api/promo", 2, code="Gift100")[0] == 200 and post("/api/promo", 2, code="GIFT100")[0] == 400
assert bal(2) == before + 100
assert post("/api/discount", 2, code="SALE50")[1]["percent"] == 50
before = bal(2)
assert post("/api/buy", 2, ids=[2], promo="SALE50")[0] == 200 and bal(2) == before - 249
assert post("/api/buy", 2, ids=[2], promo="SALE50")[0] == 400 and bal(2) == before - 249
assert post("/api/favorite", 2, id=2)[1]["favorites"] == [2]
# Stars: проверка счёта, зачисление один раз, возврат
before = bal(2)
assert shop.create_payment(2, "stars", 500)["stars"]
pid = db.one("SELECT MAX(id) n FROM payments")["n"]
sent.clear()
bot.on_update({"pre_checkout_query": {"id": "q", "from": {"id": 2}, "currency": "XTR", "total_amount": 500, "invoice_payload": str(pid)}})
assert sent[-1][1]["ok"]
paid = {"message": {"chat": {"type": "private"}, "from": {"id": 2}, "successful_payment": {"invoice_payload": str(pid), "telegram_payment_charge_id": "ch1"}}}
bot.on_update(paid); bot.on_update(paid)
assert bal(2) == before + 500 and A("refund_stars", id=pid)[0] == 200 and bal(2) == before
assert A("refund_stars", id=pid)[0] == 400
# xRocket
config.XROCKET_TOKEN = "x"
box = {}
def xr(method, params=None, body=None):
    if body:
        box.update(body); return {"id": "inv1", "links": {"telegramBotLink": "https://t.me/xrocket?start=inv1"}}
    return {"status": "paid", "clientInvoiceId": box["clientInvoiceId"]}
shop.xrocket_api = xr
before = bal(2)
shop.create_payment(2, "xrocket", 800)
assert box["priceAmount"] == "10.40" and box["priceCurrency"] == "USDT"
shop.check_xrocket(); shop.check_xrocket()
assert bal(2) == before + 800
# копия и восстановление
saved, before = backup.dump(), bal(2)
db.run("UPDATE users SET balance=0 WHERE id=2")
backup.restore(saved)
assert bal(2) == before and fails(lambda: backup.restore(b"junk"))
assert send("/health", None)[0] == 200
assert A("banner", image="aGVsbG8=")[0] == 400
for action in ["promos", "reviews", "log", "backup_now"]:
    assert A(action)[0] == 200, action
# новые типы: ручной заказ, ссылка, файл
m = db.one("SELECT id FROM products WHERE title='Игровая валюта'")["id"]
link = db.one("SELECT id FROM products WHERE kind='link'")["id"]
A("balance", id=2, amount=5000)
before = bal(2)
assert post("/api/buy", 2, ids=[m])[0] == 400 and bal(2) == before
assert post("/api/buy", 2, ids=[m], info="ID 555")[0] == 200
o = db.one("SELECT * FROM orders ORDER BY id DESC")
assert o["status"] == "pending" and A("dashboard")[1]["pending"] == 1
assert A("complete_order", id=o["id"], text="Готово")[0] == 200 and A("complete_order", id=o["id"])[0] == 400
assert post("/api/buy", 2, ids=[link])[1]["bought"][0]["content"] == "https://example.com/guide"
assert all("content" not in p for p in post("/api/state", 2)[1]["products"])
fid = A("save_product", **{**form, "kind": "file"})[1]["id"]
assert post("/api/buy", 2, ids=[fid])[0] == 400
bot.on_update({"message": {"chat": {"type": "private"}, "from": {"id": 99}, "document": {"file_id": "F1"}, "caption": f"/file {fid}"}})
assert post("/api/buy", 2, ids=[fid])[1]["bought"][0]["content"] == ""
assert post("/api/resend", 2, id=o["id"])[0] == 200 and post("/api/resend", 1, id=o["id"])[0] == 400
# разделы, подразделы, обложки
import base64
pic = base64.b64encode(b"\xff\xd8picture").decode()
iid = A("upload_image", image=pic)[1]["id"]
cat = dict(name="Новый", parent_id=0, icon="game", color="#112233", image_id=iid)
top = A("save_category", **cat)[1]["id"]
child = A("save_category", **{**cat, "name": "Под", "parent_id": top, "image_id": 0})[1]["id"]
assert A("save_category", **{**cat, "name": "Глубже", "parent_id": child})[0] == 400
assert A("delete_category", id=top)[0] == 400 and A("delete_category", id=child)[0] == 200
assert A("move_category", id=top, dir=-1)[0] == 200
assert send(f"/img/{iid}", None) == (200, b"\xff\xd8picture")
assert any(c["id"] == top for c in post("/api/state", 2)[1]["categories"])
assert A("upload_image", image="aGk=")[0] == 400
# файл прямо в боте
def doc(uid):
    bot.on_update({"message": {"chat": {"type": "private"}, "from": {"id": uid}, "document": {"file_id": "F9", "file_name": "a.zip"}}})
doc(99); press(99, "fnew"); msg(99, "Архив | 77"); press(99, f"fcat:{top}")
p = db.one("SELECT * FROM products WHERE title='Архив'")
assert p["content"] == "F9" and p["price"] == 77 and p["category_id"] == top
doc(99); press(2, f"fput:{p['id']}"); doc(2); press(2, "fnew")
assert 2 not in bot.files
# bilingual profile/catalogue, support tab data, news CTA and configurable social links
shop.ensure_user(2, "Анна", username="anna_market")
assert post("/api/language", 2, lang="en")[1]["username"] == "anna_market"
assert post("/api/state", 2)[1]["lang"] == "en"
cat_en = A("save_category", name="Игры EN", name_en="Games", parent_id=0, icon="game", color="#123456", image_id=0)[1]["id"]
prod_en = A("save_product", **{**form, "category_id": cat_en, "title": "Тестовый товар", "title_en": "Test product",
                                  "subtitle": "Подзаголовок", "subtitle_en": "Subtitle", "description": "Описание",
                                  "description_en": "Description", "ask_en": "Player ID", "warranty_en": "24-hour warranty"})[1]["id"]
state_en = post("/api/state", 2)[1]
assert next(p for p in state_en["products"] if p["id"] == prod_en)["title_en"] == "Test product"
assert next(c for c in state_en["categories"] if c["id"] == cat_en)["name_en"] == "Games"
news_id = A("save_news", title="Новость", body="Текст", title_en="News", body_en="Text", image_url="https://example.com/a.jpg",
            link_url="https://example.com/details", cta_text="Подробнее", cta_text_en="Read more", sort=12, active=True)[1]["id"]
news_row = db.one("SELECT * FROM announcements WHERE id=?", news_id)
assert news_row["cta_text_en"] == "Read more" and news_row["sort"] == 12
s = A("settings")[1]
s["methods"] = {m["id"]: m for m in s["methods"]}
s["social_tiktok"] = "https://www.tiktok.com/@balun"
s["social_instagram"] = "https://instagram.com/balun"
s["social_telegram"] = "https://t.me/balun"
s["social_whatsapp"] = "https://wa.me/123456789"
s["about_en"] = "About Balun Market"
s["announce_en"] = "Welcome"
assert A("save_settings", **s)[0] == 200
state_en = post("/api/state", 2)[1]
assert state_en["socials"]["social_tiktok"] == "https://www.tiktok.com/@balun"
assert state_en["about_en"] == "About Balun Market" and state_en["announce_en"] == "Welcome"
assert isinstance(state_en["transactions"], list) and isinstance(state_en["support"], list)
srv.shutdown()

if __name__ == "__main__":
    print("Все проверки пройдены")
