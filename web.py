"""HTTP-сервер: статика мини-приложения, его API и API реселлеров."""
import gzip
import hashlib
import hmac
import json
import logging
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl

import admin
import bot
import config
import db
import shop

def load_static():
    """Файлы читаются и сжимаются один раз при старте."""
    files = {}
    types = {"index.html": "text/html", "style.css": "text/css", "app.js": "text/javascript", "admin.js": "text/javascript", "logo.svg": "image/svg+xml"}
    for name, ctype in types.items():
        raw = (config.ROOT / "webapp" / name).read_bytes()
        files["/" + name] = (raw, gzip.compress(raw, 9), f'"{hashlib.sha1(raw).hexdigest()[:16]}"', ctype)
    files["/"] = files["/index.html"]
    return files


STATIC = load_static()


def check_init_data(raw):
    """Проверка подписи Telegram: без неё любой мог бы выдать себя за другого."""
    data = dict(parse_qsl(raw, keep_blank_values=True))
    got = data.pop("hash", "")
    check = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    secret = hmac.new(b"WebAppData", config.BOT_TOKEN.encode(), hashlib.sha256).digest()
    good = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    if not config.BOT_TOKEN or not hmac.compare_digest(good.encode(), got.encode()):
        return None
    try:
        auth_date = int(data.get("auth_date", 0))
    except (TypeError, ValueError):
        return None
    now = int(time.time())
    if auth_date <= 0 or auth_date > now + 60 or now - auth_date > 86400:
        return None
    return json.loads(data.get("user", "null"))


def state(uid):
    user = shop.ensure_user(uid)
    stats = db.one("SELECT COUNT(*) reviews, ROUND(AVG(stars),1) rating FROM reviews")
    return {
        "shop": shop.setting("shop_name"), "accent": shop.setting("accent"), "stars_rate": shop.setting("stars_rate"),
        "favorites": [r["product_id"] for r in db.q("SELECT product_id FROM favorites WHERE user_id=?", uid)], "uid": uid, "user_name": user.get("name") or "", "username": user.get("username") or "", "lang": user.get("lang", "ru"), "balance": user["balance"], "currency": user["currency"],
        "admin": uid in config.ADMIN_IDS, "usd_rate": shop.setting("usd_rate"),
        "announce": shop.setting("announce"), "announce_en": shop.setting("announce_en"), "about": shop.setting("about"), "about_en": shop.setting("about_en"),
        "news": db.q("SELECT id,title,body,title_en,body_en,image_url,link_url,cta_text,cta_text_en,created FROM announcements WHERE active=1 ORDER BY sort DESC,id DESC LIMIT 12"),
        "socials": {k: shop.setting(k) for k in ("social_tiktok", "social_instagram", "social_telegram", "social_whatsapp")},
        "support_username": shop.setting("support_username"), "maintenance": shop.setting("maintenance"),
        "products": shop.products(), "categories": shop.categories(), "stats": stats,
        "methods": [{k: m[k] for k in ("id", "name", "fee", "min", "ready")} for m in shop.methods() if m["enabled"]],
        "orders": db.q("""SELECT o.id,o.price,CASE WHEN p.kind='file' THEN '' ELSE o.content END content,
                          o.created,o.refunded,o.status,o.info,o.batch_id,p.kind,
                          CASE WHEN ?='en' AND p.title_en<>'' THEN p.title_en ELSE p.title END title,
                          CASE WHEN ?='en' AND p.subtitle_en<>'' THEN p.subtitle_en ELSE p.subtitle END subtitle,
                          p.color,p.icon,o.product_id,
                          EXISTS(SELECT 1 FROM reviews r WHERE r.order_id=o.id) reviewed
                          FROM orders o JOIN products p ON p.id=o.product_id WHERE user_id=?
                          ORDER BY o.id DESC LIMIT 50""", user.get("lang", "ru"), user.get("lang", "ru"), uid),
        "transactions": db.q("""SELECT kind,amount,reason,created,ref FROM (
          SELECT 'topup' kind, amount, CASE WHEN ?='en' THEN 'Balance top-up' ELSE 'Пополнение баланса' END reason, created, id ref
            FROM payments WHERE user_id=? AND status='paid'
          UNION ALL SELECT 'purchase' kind, -o.price amount,
            CASE WHEN ?='en' THEN 'Purchase: ' ELSE 'Покупка: ' END ||
            CASE WHEN ?='en' AND p.title_en<>'' THEN p.title_en ELSE p.title END reason, o.created, o.id ref
            FROM orders o JOIN products p ON p.id=o.product_id WHERE o.user_id=?
          UNION ALL SELECT 'adjustment' kind, amount, COALESCE(reason,CASE WHEN ?='en' THEN 'Balance adjustment' ELSE 'Корректировка баланса' END) reason, created, id ref
            FROM balance_log WHERE user_id=?
        ) ORDER BY created DESC LIMIT 100""", user.get("lang", "ru"), uid, user.get("lang", "ru"), user.get("lang", "ru"), uid, user.get("lang", "ru"), uid),
        "reviews": db.q("""SELECT r.stars,r.text,r.created,
                           CASE WHEN ?='en' AND p.title_en<>'' THEN p.title_en ELSE p.title END title
                           FROM reviews r JOIN products p ON p.id=r.product_id ORDER BY r.created DESC LIMIT 20""", user.get("lang", "ru")),
        "waitlist": [r["product_id"] for r in db.q("SELECT product_id FROM waitlist WHERE user_id=?", uid)],
        "support": db.q("SELECT from_admin,text FROM support WHERE user_id=? ORDER BY id DESC LIMIT 30", uid)[::-1],

    }


PAY_PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<body style="font:18px system-ui;text-align:center;padding:20vh 20px;background:#0c0a1d;color:#fff">
<h2>{title}</h2><p>{text}</p><p><a style="color:#a893ff" href="https://t.me/{bot}">Вернуться в бот</a>"""


class Handler(BaseHTTPRequestHandler):
    timeout = 20
    protocol_version = "HTTP/1.1"

    def reply(self, code, body, ctype="application/json", packed=None, etag=None):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode()
        use_gzip = "gzip" in self.headers.get("Accept-Encoding", "") and len(body) > 1000
        if use_gzip:
            body = packed or gzip.compress(body, 5)
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache" if etag else "no-store")
        if etag:
            self.send_header("ETag", etag)
        if use_gzip:
            self.send_header("Content-Encoding", "gzip")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def reseller(self):
        key = self.headers.get("X-Api-Key")
        return db.one("SELECT id FROM users WHERE api_key=?", key) if key else None

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/health":
            return self.reply(200, {"ok": True})
        if path in ("/pay/success", "/pay/fail"):
            return self.pay_page(path)
        if path.startswith("/img/") and path[5:].isdigit():
            return self.image(int(path[5:]))
        if path in STATIC:
            raw, packed, etag, ctype = STATIC[path]
            if self.headers.get("If-None-Match") == etag:
                self.send_response(304)
                self.send_header("ETag", etag)
                self.end_headers()
                return
            return self.reply(200, raw, ctype, packed, etag)
        if path == "/reseller/products":
            if not self.reseller():
                return self.reply(401, {"error": "Неверный ключ"})
            keys = ("id", "category", "title", "title_en", "subtitle", "subtitle_en", "price", "stock")
            return self.reply(200, [{k: p[k] for k in keys} for p in shop.products()])
        self.reply(404, {"error": "not found"})

    do_HEAD = do_GET

    def image(self, image_id):
        row = db.one("SELECT data FROM images WHERE id=?", image_id)
        if not row:
            return self.reply(404, {"error": "not found"})
        self.send_response(200)
        self.send_header("Content-Type", "image/jpeg")
        self.send_header("Content-Length", str(len(row["data"])))
        self.send_header("Cache-Control", "public, max-age=31536000, immutable")  # номер не переиспользуется
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(row["data"])

    def pay_page(self, path):
        ok = path == "/pay/success"
        page = PAY_PAGE.format(title="Спасибо за оплату" if ok else "Оплата не прошла", bot=bot.bot_username,
                               text="Баланс пополнится после подтверждения платежа." if ok
                               else "Деньги не списаны или вернутся. Попробуйте ещё раз.")
        self.reply(200, page.encode(), "text/html")

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 <= n <= 200_000:
                self.close_connection = True
                return self.reply(413, {"error": "Слишком большой запрос"})
            raw = self.rfile.read(n)
            path = self.path.split("?")[0]
            if path == "/pay/cardlink/result":
                form = dict(parse_qsl(raw.decode(errors="replace"), keep_blank_values=True))
                code = shop.cardlink_postback(form)
                return self.reply(code, {"ok": code == 200})
            if path in ("/pay/success", "/pay/fail"):
                return self.pay_page(path)
            body = json.loads(raw or b"{}")
            if path == "/reseller/order":
                user = self.reseller()
                if not user:
                    return self.reply(401, {"error": "Неверный ключ"})
                return self.reply(200, shop.buy(user["id"], [int(body["product_id"])])[0])
            tg_user = check_init_data(self.headers.get("X-Init-Data", ""))
            if not tg_user:
                return self.reply(401, {"error": "Откройте магазин из Telegram"})
            uid = tg_user["id"]
            existing_user = db.one("SELECT id FROM users WHERE id=?", uid)
            shop.ensure_user(uid, tg_user.get("first_name", ""), username=tg_user.get("username"),
                             language=None if existing_user else tg_user.get("language_code", "ru"))
            if path.startswith("/api/admin/"):
                if uid not in config.ADMIN_IDS:
                    return self.reply(403, {"error": "Нет доступа"})
                return self.reply(200, admin.handle(uid, path[11:], body))
            extra = {}
            if path == "/api/buy":
                extra["bought"] = shop.buy(uid, [int(x) for x in body["ids"]], str(body.get("promo") or "")[:32], str(body.get("info") or ""))
            elif path == "/api/resend":
                o = db.one("SELECT o.*, p.title, p.kind FROM orders o JOIN products p ON p.id=o.product_id "
                           "WHERE o.id=? AND user_id=? AND refunded=0 AND status='done'", int(body["id"]), uid)
                if not o:
                    raise shop.ShopError("Заказ не найден")
                shop.deliver(uid, o["id"], o["title"], o["kind"], o["content"])
            elif path == "/api/favorite":
                shop.toggle_favorite(uid, int(body["id"]))
            elif path == "/api/promo":
                extra["bonus"] = shop.redeem_bonus(uid, str(body["code"])[:32])
            elif path == "/api/discount":
                extra["percent"] = shop.discount(uid, str(body["code"])[:32])
            elif path == "/api/topup":
                extra["payment"] = shop.create_payment(uid, body["method"], body["amount"], bot.bot_username)
            elif path == "/api/wait":
                db.run("INSERT OR IGNORE INTO waitlist VALUES(?,?)", uid, int(body["id"]))
            elif path == "/api/currency" and body["currency"] in ("RUB", "USD"):
                db.run("UPDATE users SET currency=? WHERE id=?", body["currency"], uid)
            elif path == "/api/language" and body.get("lang") in ("ru", "en"):
                db.run("UPDATE users SET lang=? WHERE id=?", body["lang"], uid)
                bot.update_menu(uid)
            elif path == "/api/support":
                shop.support_message(uid, str(body["text"]))
            elif path == "/api/review":
                shop.add_review(uid, int(body["order"]), int(body["stars"]), str(body.get("text", ""))[:500])
            elif path == "/api/apikey":
                extra["api_key"] = shop.api_key(uid)
            elif path != "/api/state":
                return self.reply(404, {"error": "not found"})
            self.reply(200, {**state(uid), **extra})
        except shop.ShopError as e:
            self.reply(400, {"error": str(e)})
        except (ValueError, KeyError, TypeError, OverflowError):
            self.reply(400, {"error": "Неверный запрос"})

    def log_message(self, fmt, *args):
        logging.info(fmt, *args)


def serve():
    return ThreadingHTTPServer((config.HOST, config.PORT), Handler)
