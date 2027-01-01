"""Минимальный клиент Telegram Bot API (только стандартная библиотека)."""
import http.client
import json
import logging
import threading
import time
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

import config

_local = threading.local()
_queue = ThreadPoolExecutor(1)


def call(method, _files=None, _timeout=20, **params):
    params = {k: v for k, v in params.items() if v is not None}
    url = f"{config.API_BASE}/bot{config.BOT_TOKEN}/{method}"
    if _files:
        boundary = uuid.uuid4().hex
        body = b""
        for k, v in params.items():
            v = v if isinstance(v, str) else json.dumps(v)
            body += f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        for k, (name, data) in _files.items():
            body += (f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{name}"\r\n'
                     "Content-Type: application/octet-stream\r\n\r\n").encode() + data + b"\r\n"
        body += f"--{boundary}--\r\n".encode()
        ctype = f"multipart/form-data; boundary={boundary}"
    else:
        body, ctype = json.dumps(params).encode(), "application/json"
    status, data = _post(url, body, ctype, _timeout, method)
    if status == 200:
        return data.get("result")
    if status:
        logging.warning("%s: %s", method, data.get("description"))
    return None


def _post(url, body, ctype, timeout, method):
    u = urlsplit(url)
    for attempt in (1, 2):
        conn = getattr(_local, "conn", None)
        reused = conn is not None
        if not reused:
            cls = http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection
            conn = _local.conn = cls(u.netloc, timeout=timeout)
        try:
            conn.timeout = timeout
            if conn.sock:
                conn.sock.settimeout(timeout)
            conn.request("POST", u.path, body, {"Content-Type": ctype})
            r = conn.getresponse()
            return r.status, json.loads(r.read())
        except (OSError, ValueError, http.client.HTTPException) as e:
            conn.close()
            _local.conn = None
            # повтор, только если сервер успел закрыть простаивавшее соединение
            if not (reused and isinstance(e, (http.client.RemoteDisconnected, BrokenPipeError))):
                logging.warning("%s: %s", method, type(e).__name__)
                break
    return 0, {}


def later(method, **params):
    _queue.submit(lambda: (call(method, **params), time.sleep(0.04)))


def send_later(chat_id, text, kb=None):
    """Уведомления в фоне, не чаще ~25 в секунду (лимит Telegram)."""
    _queue.submit(lambda: (send(chat_id, text, kb), time.sleep(0.04)))


def send(chat_id, text, kb=None):
    return call("sendMessage", chat_id=chat_id, text=text,
                reply_markup={"inline_keyboard": kb} if kb else None)


def download(file_id, limit=20_000_000):
    f = call("getFile", file_id=file_id)
    if not f or f.get("file_size", 0) > limit:
        return None
    try:
        with urllib.request.urlopen(f"{config.API_BASE}/file/bot{config.BOT_TOKEN}/{f['file_path']}", timeout=60) as r:
            return r.read(limit)
    except OSError as e:
        logging.warning("download: %s", type(e).__name__)  # без URL: в нём токен
        return None
