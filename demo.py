"""Демо-товары. Замените на свои (или добавляйте через /add в боте)."""
import db

# категория, название, подзаголовок, цена, цвет, значок, штук на складе, тип, содержимое, что спросить
ITEMS = [
    ("Нейросети", "AI Chat Plus", "Подписка на 1 месяц", 599, "#7b5cff", "ai", 8),
    ("Игры", "Game Key", "Ключ активации", 499, "#0fae8a", "game", 6),
    ("Нейросети", "AI Art Pro", "1000 генераций", 349, "#e0568f", "spark", 5),
    ("Игровая валюта", "Игровая валюта", "1000 монет на ваш ID", 199, "#f0923a", "coin", 0, "manual", "", "ID игрока и сервер"),
    ("Подарочные карты", "Gift Card", "Номинал 1000 ₽", 1050, "#3b82f6", "gift", 3),
    ("Софт", "Антивирус", "Лицензия на 1 год", 890, "#2fa7c9", "shield", 4),
    ("Подписки", "Медиа-подписка", "Код на 3 месяца", 690, "#d9485f", "play", 4),
    ("Гайды и файлы", "Гайд по промптам", "Ссылка на материал", 149, "#8a9a2b", "code", 0, "link", "https://example.com/guide", ""),
    ("Услуги", "Настройка нейросети", "Помощь специалиста", 500, "#6d7690", "tool", 0, "manual", "", "Что нужно настроить"),
]


def seed():
    """Добавляет демо-товары, только если база пустая."""
    if db.one("SELECT 1 x FROM products"):
        return False
    for cat, title, sub, price, color, icon, n, *extra in ITEMS:
        kind, content, ask = extra or ("code", "", "")
        pid = db.run("""INSERT INTO products(category,title,subtitle,description,price,color,icon,warranty,kind,content,ask)
                        VALUES(?,?,?,?,?,?,?,?,?,?,?)""", cat, title, sub, "Демонстрационный товар.", price,
                     color, icon, "Гарантия 24 часа", kind, content, ask)
        for i in range(n):
            db.run("INSERT INTO stock(product_id,content) VALUES(?,?)", pid, f"DEMO-{pid}-{i + 1}")
    db.link_categories()
    return True


if __name__ == "__main__":
    db.init()
    print("Готово" if seed() else "В базе уже есть товары")
