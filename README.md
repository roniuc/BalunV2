# Balun Market

Python 3.10+, без сторонних библиотек. Запуск: `cp .env.example .env`, затем `python3 main.py`.
Демо-товары: `DEMO=1`. Всё управление — в приложении: Профиль → Админ-панель (для `ADMIN_IDS`).

## Типы товаров (Админ-панель → Товары)
- **Коды со склада** — ключи, подарочные карты, лицензии.
- **Ссылка или текст** — один и тот же материал каждому покупателю.
- **Файл** — просто отправьте файл боту: прикрепите к товару или создайте новый прямо в чате.
- **Выполняю вручную** — пополнения по ID, услуги: клиент вводит данные, вы выполняете в разделе «Заказы».

## Разделы и промокоды
- Админ-панель → Разделы: новые разделы и подразделы (＋), обложки, порядок ↑↓.
- Админ-панель → Промокоды: скидка в процентах или бонус на баланс. Скидочный код вводится в корзине, бонусный — в окне пополнения баланса.

## CardLink (СБП)
1. Когда одобрят API, добавьте переменные `CARDLINK_TOKEN` и `CARDLINK_SHOP_ID`.
2. В настройках магазина CardLink укажите (вместо example — ваш адрес):
   - Result URL: `https://example.onrender.com/pay/cardlink/result`
   - Success URL: `https://example.onrender.com/pay/success`
   - Fail URL: `https://example.onrender.com/pay/fail`
3. Сделайте тестовый платёж на минимальную сумму и проверьте зачисление.

Документация: https://cardlink.link/reference/api

## Остальные способы
Telegram Stars работают сразу. Crypto Bot: `CRYPTOBOT_TOKEN`. xRocket: `XROCKET_TOKEN`
(бот @xrocket → ваше приложение → API Token; счета в USDT по курсу из админки). «Другая криптовалюта» — заглушка.

## Копии и восстановление
Каждые 12 часов файл базы приходит администраторам (внутри коды товаров и данные клиентов — не пересылайте).
`/backup` — копия сейчас. Восстановить: отправить файл боту с подписью `/restore`.

## Проверка
`python3 test.py`

## Render
Build: `pip install -r requirements.txt` · Start: `python main.py`
Переменные: `BOT_TOKEN`, `ADMIN_IDS`, `DEMO=1`. Адрес и порт определяются сами.
На бесплатном тарифе база стирается при перезапуске и засыпании. Для работы с деньгами нужен
платный тариф с диском: Mount Path `/var/data`, `DB_PATH=/var/data/shop.db`.


## Обновление интерфейса (дизайн и новости)

В этой версии:
- В профиле добавлена большая карточка кошелька с балансом и быстрым пополнением.
- На главной появилась горизонтальная лента новостей с прокруткой свайпом.
- Новости создаются администратором во вкладке «Новости» административной панели.
- Для каждой новости можно указать заголовок и текст на русском и английском, HTTPS-изображение и ссылку.
- История заказов группирует покупки по дню; в v10 каждая позиция отображается отдельной строкой без объединения товаров.
- После отправки отзыва форма закрывается, а повторная форма не показывается.
- Улучшены мобильная прокрутка модальных окон, безопасные зоны и фокус клавиатуры.

### Публикация новости
Откройте приложение → Личный кабинет → Админ-панель → Новости → Создать новость.
Заполните русскую версию, при необходимости английскую, добавьте HTTPS-ссылку на изображение и ссылку на подробности. Снимите флажок показа, если новость нужно сохранить как черновик.

## v10 — account, English and support refresh

- English and Russian UI settings are stored per Telegram user. The Telegram bot menu button follows the selected language (`Open` in English).
- Product and category forms now include English title, subtitle, description, prompt, warranty and category-name fields. Existing catalogue content must be filled in by an administrator to avoid showing Russian product copy to English-speaking customers.
- The profile shows the Telegram display name and `@username`, a prominent balance card, purchase/cart/favorites shortcuts, transaction history and configurable social links.
- The old Orders bottom tab is now a dedicated support chat. Purchase history remains available from the profile and is grouped by calendar day; each purchased item stays a separate row.
- Bonus promo codes are in the top-up flow. The referral programme is no longer shown and new purchases no longer accrue referral rewards. Legacy referral data remains in the database for backward compatibility.
- Admins can manage news text in both languages, image URL, destination URL, CTA label in both languages, display order and visibility.
- Database migrations add the new translation/profile/news columns without deleting existing customers, products or orders.

### English content checklist

After deploying, open Admin → Products and add English fields for existing products. Do the same for category names and news. The UI labels and system messages are translated, but user-authored catalogue text is not machine-translated automatically.

### Social links

Admin → Settings → Social links on profile. Use HTTPS URLs for TikTok, Instagram, Telegram and WhatsApp. Empty fields stay hidden from customers.
