"""Настройки из переменных окружения или файла .env"""
import os
from pathlib import Path

ROOT = Path(__file__).parent
if (ROOT / ".env").exists():
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
API_BASE = os.getenv("API_BASE", "https://api.telegram.org")
ADMIN_IDS = {int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()}
SHOP_NAME = os.getenv("SHOP_NAME", "Balun Market")
WEBAPP_URL = (os.getenv("WEBAPP_URL") or os.getenv("RENDER_EXTERNAL_URL", "")).rstrip("/")   # https://ваш-домен
HOST = os.getenv("HOST", "0.0.0.0" if os.getenv("RENDER") else "127.0.0.1")
PORT = int(os.getenv("PORT", "8080"))
DB_PATH = os.getenv("DB_PATH", str(ROOT / "shop.db"))
CRYPTOBOT_TOKEN = os.getenv("CRYPTOBOT_TOKEN", "")
CRYPTOBOT_API = os.getenv("CRYPTOBOT_API", "https://pay.crypt.bot/api")
USD_RATE = float(os.getenv("USD_RATE", "80"))          # курс для показа цен в $
REF_PERCENT = float(os.getenv("REF_PERCENT", "1.5"))
REF_HOLD_MIN = int(os.getenv("REF_HOLD_MIN", "30"))
# CardLink: впишите оба значения, когда одобрят API, и СБП заработает само
CARDLINK_TOKEN = os.getenv("CARDLINK_TOKEN", "").strip()
CARDLINK_SHOP_ID = os.getenv("CARDLINK_SHOP_ID", "").strip()
CARDLINK_API = os.getenv("CARDLINK_API", "https://cardlink.link/api/v1")
XROCKET_TOKEN = os.getenv("XROCKET_TOKEN", "").strip()
XROCKET_API = os.getenv("XROCKET_API", "https://pay.api.xrocket.exchange")
SOON = "Этот способ оплаты скоро будет 🚧"
MIN_TOPUP, MAX_TOPUP = 10, 100_000

# id: (название, комиссия %, минимум ₽, провайдер). Комиссию и минимум можно менять в админ-панели.
METHODS = {
    "sbp":       ("СБП", 4.5, 50, "cardlink"),
    "cryptobot": ("Crypto Bot", 4.0, 50, "cryptobot"),
    "xrocket":   ("xRocket", 4.0, 100, "xrocket"),
    "cryptoway": ("Другая криптовалюта", 4.0, 200, None),  # заглушка
    "stars":     ("Telegram Stars", 0.0, 50, "stars"),
}


def provider_ready(provider):
    return bool({"cardlink": CARDLINK_TOKEN and CARDLINK_SHOP_ID, "cryptobot": CRYPTOBOT_TOKEN,
                 "xrocket": XROCKET_TOKEN, "stars": True}.get(provider))
