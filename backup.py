"""Резервные копии базы: отправка администраторам и восстановление."""
import logging
import sqlite3
import tempfile
import time
from pathlib import Path

import config
import db
import shop
import tg

PERIOD = 12 * 3600
_retry_after = 0


def dump():
    """Согласованный снимок базы, даже если в этот момент идут покупки."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "copy.db"
        target = sqlite3.connect(path)
        with db._lock:
            db._conn.backup(target)
        target.execute("PRAGMA journal_mode=DELETE")
        target.close()
        return path.read_bytes()


def send(admins=None):
    data, name = dump(), time.strftime("backup-%Y-%m-%d-%H%M.db", time.gmtime())
    ok = False
    for uid in admins or config.ADMIN_IDS:
        res = tg.call("sendDocument", _files={"document": (name, data)}, _timeout=60, chat_id=uid,
                      caption="💾 Резервная копия. Восстановить: отправьте файл боту с подписью /restore")
        ok = ok or bool(res)
    return ok


def tick():
    """Вызывается из фонового цикла."""
    global _retry_after
    now = db.now()
    last = shop.setting("last_backup")
    if not last:                                        # первая копия через 10 минут после запуска
        return shop.set_setting("last_backup", now - PERIOD + 600)
    if now - last < PERIOD or now < _retry_after:
        return
    if send():
        shop.set_setting("last_backup", now)
    else:
        _retry_after = now + 1800
        logging.warning("Копия не отправлена, повтор через 30 минут")


def restore(data):
    if not data or not data.startswith(b"SQLite format 3\x00"):
        raise shop.ShopError("Это не файл резервной копии")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "restore.db"
        path.write_bytes(data)
        source = sqlite3.connect(path)
        try:
            tables = {r[0] for r in source.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if not {"users", "products", "orders", "stock"} <= tables or \
                    source.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise shop.ShopError("Файл повреждён или это чужая база")
            with db._lock:
                source.backup(db._conn)
                db.migrate()
        except sqlite3.DatabaseError:
            raise shop.ShopError("Файл повреждён")
        finally:
            source.close()
