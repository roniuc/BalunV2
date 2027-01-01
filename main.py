import logging
import os
import threading
import time
import urllib.request

import backup
import bot
import config
import db
import demo
import shop
import web


def background():
    while True:
        try:
            shop.pay_referrals()
            shop.check_crypto()
            shop.check_cardlink()
            shop.check_xrocket()
            backup.tick()
        except Exception:
            logging.exception("Фоновая задача")
        time.sleep(15)


def keep_awake():
    """Каждые 5 минут обращаемся к своему внешнему адресу, чтобы Render не усыплял сервис."""
    while True:
        time.sleep(300)
        try:
            with urllib.request.urlopen(f"{config.WEBAPP_URL}/health", timeout=30) as r:
                r.read()
        except OSError as e:
            logging.warning("keep-alive: %s", type(e).__name__)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if not config.BOT_TOKEN:
        raise SystemExit("Заполните BOT_TOKEN в файле .env")
    db.init()
    if os.getenv("DEMO") == "1":
        demo.seed()
    server = web.serve()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    threading.Thread(target=background, daemon=True).start()
    if config.WEBAPP_URL.startswith("https://"):
        threading.Thread(target=keep_awake, daemon=True).start()
    if not db.one("SELECT 1 x FROM users"):
        shop.notify_admins("ℹ️ Бот запущен с пустой базой. Чтобы вернуть данные, отправьте сюда "
                           "последний файл копии с подписью /restore")
    bot.poll()
