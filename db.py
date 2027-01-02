"""SQLite. Деньги хранятся в целых рублях."""
import sqlite3
import threading
import time
from contextlib import contextmanager

import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT, username TEXT NOT NULL DEFAULT '', lang TEXT NOT NULL DEFAULT 'ru', balance INTEGER NOT NULL DEFAULT 0,
  currency TEXT NOT NULL DEFAULT 'RUB', ref_by INTEGER, api_key TEXT UNIQUE, created INTEGER);
CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, category TEXT, title TEXT, title_en TEXT NOT NULL DEFAULT '', subtitle TEXT, subtitle_en TEXT NOT NULL DEFAULT '',
  description TEXT, description_en TEXT NOT NULL DEFAULT '', price INTEGER NOT NULL CHECK(price>0), color TEXT, icon TEXT,
  warranty TEXT, warranty_en TEXT NOT NULL DEFAULT '', ask_en TEXT NOT NULL DEFAULT '', active INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS stock(id INTEGER PRIMARY KEY, product_id INTEGER, content TEXT, order_id INTEGER);
CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, user_id INTEGER, product_id INTEGER,
  price INTEGER, content TEXT, created INTEGER);
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, user_id INTEGER, method TEXT, amount INTEGER,
  total INTEGER, status TEXT NOT NULL DEFAULT 'new', external_id TEXT UNIQUE, created INTEGER);
CREATE TABLE IF NOT EXISTS reviews(order_id INTEGER PRIMARY KEY, user_id INTEGER, product_id INTEGER,
  stars INTEGER, text TEXT, created INTEGER);
CREATE TABLE IF NOT EXISTS waitlist(user_id INTEGER, product_id INTEGER, PRIMARY KEY(user_id, product_id));
CREATE TABLE IF NOT EXISTS support(id INTEGER PRIMARY KEY, user_id INTEGER, from_admin INTEGER,
  text TEXT, created INTEGER);
CREATE TABLE IF NOT EXISTS ref_rewards(id INTEGER PRIMARY KEY, referrer INTEGER, order_id INTEGER UNIQUE,
  amount INTEGER, due INTEGER, paid INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS balance_log(id INTEGER PRIMARY KEY, user_id INTEGER, amount INTEGER,
  reason TEXT, admin_id INTEGER, created INTEGER);
CREATE TABLE IF NOT EXISTS promos(code TEXT PRIMARY KEY, kind TEXT, value INTEGER, max_uses INTEGER,
  used INTEGER NOT NULL DEFAULT 0, expires INTEGER NOT NULL DEFAULT 0, active INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS promo_uses(code TEXT, user_id INTEGER, PRIMARY KEY(code, user_id));
CREATE TABLE IF NOT EXISTS favorites(user_id INTEGER, product_id INTEGER, PRIMARY KEY(user_id, product_id));
CREATE TABLE IF NOT EXISTS categories(id INTEGER PRIMARY KEY, name TEXT NOT NULL, name_en TEXT NOT NULL DEFAULT '', parent_id INTEGER NOT NULL DEFAULT 0,
  image_id INTEGER NOT NULL DEFAULT 0, icon TEXT NOT NULL DEFAULT 'box', color TEXT NOT NULL DEFAULT '#5b8def',
  sort INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS images(id INTEGER PRIMARY KEY AUTOINCREMENT, data BLOB, created INTEGER);
CREATE TABLE IF NOT EXISTS announcements(
  id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, body TEXT NOT NULL DEFAULT '',
  title_en TEXT NOT NULL DEFAULT '', body_en TEXT NOT NULL DEFAULT '', image_url TEXT NOT NULL DEFAULT '', link_url TEXT NOT NULL DEFAULT '',
  active INTEGER NOT NULL DEFAULT 1, sort INTEGER NOT NULL DEFAULT 0, created INTEGER NOT NULL,
  cta_text TEXT NOT NULL DEFAULT '', cta_text_en TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS ix_stock ON stock(product_id, order_id);
CREATE INDEX IF NOT EXISTS ix_orders_user ON orders(user_id);
CREATE INDEX IF NOT EXISTS ix_orders_product ON orders(product_id);
CREATE INDEX IF NOT EXISTS ix_reviews_product ON reviews(product_id);
CREATE INDEX IF NOT EXISTS ix_reviews_date ON reviews(created);
CREATE INDEX IF NOT EXISTS ix_users_ref ON users(ref_by);
CREATE INDEX IF NOT EXISTS ix_support ON support(user_id);
CREATE INDEX IF NOT EXISTS ix_pay ON payments(status, created);
"""

_lock = threading.RLock()
_conn = None


def init(path=None):
    global _conn
    _conn = sqlite3.connect(path or config.DB_PATH, check_same_thread=False, isolation_level=None)
    _conn.row_factory = sqlite3.Row
    migrate()


def migrate():
    """Создаёт недостающие таблицы и колонки."""
    _conn.executescript("PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;" + SCHEMA)
    for table, column in (("products", "old_price INTEGER NOT NULL DEFAULT 0"),
                          ("products", "title_en TEXT NOT NULL DEFAULT ''"),
                          ("products", "subtitle_en TEXT NOT NULL DEFAULT ''"),
                          ("products", "description_en TEXT NOT NULL DEFAULT ''"),
                          ("products", "ask_en TEXT NOT NULL DEFAULT ''"),
                          ("products", "warranty_en TEXT NOT NULL DEFAULT ''"),
                          ("categories", "name_en TEXT NOT NULL DEFAULT ''"),
                          ("products", "pinned INTEGER NOT NULL DEFAULT 0"),
                          ("users", "banned INTEGER NOT NULL DEFAULT 0"),
                          ("users", "username TEXT NOT NULL DEFAULT ''"),
                          ("users", "lang TEXT NOT NULL DEFAULT 'ru'"),
                          ("users", "support_seen INTEGER NOT NULL DEFAULT 0"),
                          ("orders", "refunded INTEGER NOT NULL DEFAULT 0"),
                          ("products", "kind TEXT NOT NULL DEFAULT 'code'"),
                          ("products", "content TEXT NOT NULL DEFAULT ''"),
                          ("products", "ask TEXT NOT NULL DEFAULT ''"),
                          ("orders", "status TEXT NOT NULL DEFAULT 'done'"),
                          ("orders", "info TEXT NOT NULL DEFAULT ''"),
                          ("orders", "batch_id TEXT NOT NULL DEFAULT ''"),
                          ("products", "category_id INTEGER NOT NULL DEFAULT 0"),
                          ("products", "image_id INTEGER NOT NULL DEFAULT 0")):
        try:
            _conn.execute(f"ALTER TABLE {table} ADD COLUMN {column}")  # обновление старой базы
        except sqlite3.OperationalError:
            pass
    for column in ("title_en TEXT NOT NULL DEFAULT ''", "body_en TEXT NOT NULL DEFAULT ''", "cta_text TEXT NOT NULL DEFAULT ''", "cta_text_en TEXT NOT NULL DEFAULT ''"):
        try:
            _conn.execute(f"ALTER TABLE announcements ADD COLUMN {column}")
        except sqlite3.OperationalError:
            pass
    link_categories()
    if not one("SELECT 1 x FROM settings WHERE key='catalog_seeded'"):
        # если разделы из этого набора уже есть, ваши правки не трогаем
        if not one("SELECT 1 x FROM categories WHERE name IN ('PUBG Mobile','ChatGPT','Steam Global')"):
            seed_market_categories()
        run("INSERT INTO settings VALUES('catalog_seeded','true')")



def seed_market_categories():
    # Create the starter catalogue tree without adding fake products or stock.
    roots = [
        ("Игры", "Games", "game", "#5b7cfa", 10),
        ("Нейросети", "AI tools", "ai", "#8067e8", 20),
        ("Сервисы", "Services", "service", "#16a6a1", 30),
        ("Подарочные карты", "Gift cards", "gift", "#e79a36", 40),
    ]
    root_ids = {}
    for name, name_en, icon, color, sort in roots:
        row = one("SELECT id FROM categories WHERE name=? AND parent_id=0 ORDER BY id LIMIT 1", name)
        if row:
            cid = row["id"]
            run("UPDATE categories SET name_en=?,icon=?,color=?,sort=? WHERE id=?", name_en, icon, color, sort, cid)
        else:
            cid = run("INSERT INTO categories(name,name_en,parent_id,icon,color,sort) VALUES(?,?,0,?,?,?)",
                      name, name_en, icon, color, sort)
        root_ids[name] = cid
    for legacy, parent in {"Игровая валюта":"Игры", "Софт":"Сервисы", "Подписки":"Сервисы",
                           "Гайды и файлы":"Сервисы", "Услуги":"Сервисы"}.items():
        row = one("SELECT id FROM categories WHERE name=? ORDER BY id LIMIT 1", legacy)
        if row:
            run("UPDATE categories SET parent_id=? WHERE id=?", root_ids[parent], row["id"])
    children = {
        "Игры": [("PUBG Mobile","PUBG Mobile","game","#f0a23b"),("Arena Breakout","Arena Breakout","shield","#6c8c72"),
                 ("Genshin Impact","Genshin Impact","spark","#6b9de7"),("Mobile Legends","Mobile Legends","game","#a47be5"),
                 ("Roblox","Roblox","play","#566477")],
        "Нейросети": [("ChatGPT","ChatGPT","ai","#17a889"),("Claude","Claude","ai","#bd7959"),("Gemini","Gemini","spark","#527bd5")],
        "Сервисы": [("Telegram","Telegram","chat","#299bd6"),("Discord","Discord","chat","#6975d5")],
        "Подарочные карты": [("iTunes","Apple Gift Cards","gift","#a36acb"),
                             ("PlayStation Network","PlayStation Network","play","#477bd2"),
                             ("Steam Global","Steam Global","game","#52616d")]
    }
    for parent, items in children.items():
        for offset, (name, name_en, icon, color) in enumerate(items, 1):
            row = one("SELECT id FROM categories WHERE name=? AND parent_id=? ORDER BY id LIMIT 1", name, root_ids[parent])
            if row:
                run("UPDATE categories SET name_en=?,icon=?,color=?,sort=? WHERE id=?", name_en, icon, color, offset, row["id"])
            else:
                run("INSERT INTO categories(name,name_en,parent_id,icon,color,sort) VALUES(?,?,?,?,?,?)",
                    name, name_en, root_ids[parent], icon, color, offset)


STYLE = {"Игры": ("game", "#2fb38a"), "Нейросети": ("ai", "#8a6cf0"), "Игровая валюта": ("coin", "#f59f30"),
         "Подарочные карты": ("gift", "#4a90e2"), "Софт": ("shield", "#22a6b8"), "Подписки": ("play", "#ee5d6c"),
         "Гайды и файлы": ("code", "#93a832"), "Услуги": ("tool", "#7a84a6")}


def link_categories():
    """Link legacy product categories and seed English labels for built-in categories."""
    category_en = {"Игры": "Games", "Нейросети": "AI tools", "Игровая валюта": "Game currency",
                   "Подарочные карты": "Gift cards", "Софт": "Software", "Подписки": "Subscriptions",
                   "Гайды и файлы": "Guides and files", "Услуги": "Services", "Разное": "Other"}
    for ru, en in category_en.items():
        _conn.execute("UPDATE categories SET name_en=? WHERE name=? AND (name_en='' OR name_en IS NULL)", (en, ru))
    for row in q("SELECT DISTINCT category FROM products WHERE category_id=0 AND active>=0"):
        name = row["category"] or "Разное"
        found = one("SELECT id FROM categories WHERE name=? AND parent_id=0", name)
        cid = found["id"] if found else run("INSERT INTO categories(name,icon,color) VALUES(?,?,?)",
                                            name, *STYLE.get(name, ("box", "#5b8def")))
        run("UPDATE products SET category_id=? WHERE category=? AND category_id=0", cid, row["category"])


@contextmanager
def tx():
    """Атомарная транзакция: либо всё, либо ничего."""
    with _lock:
        _conn.execute("BEGIN IMMEDIATE")
        try:
            yield _conn
            _conn.execute("COMMIT")
        except BaseException:
            _conn.execute("ROLLBACK")
            raise


def q(sql, *args):
    with _lock:
        return [dict(r) for r in _conn.execute(sql, args).fetchall()]


def one(sql, *args):
    rows = q(sql, *args)
    return rows[0] if rows else None


def run(sql, *args):
    with _lock:
        return _conn.execute(sql, args).lastrowid


def now():
    return int(time.time())
