/* Английский интерфейс. Переводятся целые строки и шаблоны, а не куски слов.
   Тексты клиентов (чат, отзывы, коды) не трогаются. */
(() => {
  const EN = {
    'Игры': 'Games', 'Нейросети': 'AI tools', 'Игровая валюта': 'Game currency', 'Подарочные карты': 'Gift cards', 'Софт': 'Software', 'Подписки': 'Subscriptions', 'Гайды и файлы': 'Guides and files', 'Услуги': 'Services', 'Сервисы': 'Services', 'Разное': 'Other', 'Файлы': 'Files',
    'Гарантия 24 часа': '24-hour warranty', 'ID игрока и сервер': 'Player ID and server', 'ID игрока': 'Player ID', 'Что нужно настроить': 'What needs to be set up', 'Данные для заказа': 'Order details',
    'Нет соединения, попробуйте ещё раз': 'Connection error. Please try again.', 'Сервер перезапускается': 'Server is restarting', 'Не получилось открыть': 'Could not open the store',
    'Все': 'All', 'Популярные': 'Popular', 'Дешёвые': 'Lowest price', 'Дорогие': 'Highest price', '⇅ Популярные': '⇅ Popular', '⇅ Дешёвые': '⇅ Lowest price', '⇅ Дорогие': '⇅ Highest price',
    'Хит': 'Hit', 'В корзину': 'Add to cart', 'Нет': 'Off', 'Есть': 'On', 'Здесь пока пусто': 'Nothing here yet', 'Измените запрос или загляните в другой раздел': 'Try another search or category',
    'В наличии': 'In stock', 'Без текста': 'No text', 'Что ищем?': 'Search products', 'Поиск': 'Search', '🛠 Идут технические работы, покупки скоро откроются.': '🛠 Maintenance in progress. Purchases will be back soon.',
    'Разделы': 'Categories', '← Разделы': '← Categories', 'Избранное': 'Favorites', 'Разделов пока нет': 'No categories yet', 'Корзина': 'Cart', 'Корзина пуста': 'Your cart is empty',
    'Нажмите «+» на товаре, чтобы положить его сюда': 'Tap “+” on a product to add it here', 'За покупками': 'Browse products', 'Очистить': 'Clear', 'Очистить корзину?': 'Clear your cart?', 'Убрать': 'Remove', 'Итого': 'Total',
    'Оплатить с баланса': 'Pay with balance', 'Промокод на скидку': 'Discount code', 'ОК': 'OK', '✓ Сообщим о поступлении': '✓ We will notify you', 'Сообщить о поступлении': 'Notify me when available', 'Меньше': 'Less', 'Больше': 'More',
    'Пополнить баланс': 'Top up balance', 'Пополнение баланса': 'Balance top-up', 'Пополнение временно отключено': 'Top-ups are temporarily unavailable', 'Пополнение': 'Top-up', 'Списание': 'Charge', 'Покупка': 'Purchase', 'Корректировка': 'Adjustment', 'Корректировка баланса': 'Balance adjustment',
    'Настройки': 'Settings', 'Цены': 'Prices', 'Тема': 'Theme', 'Светлая': 'Light', 'Тёмная': 'Dark', 'Язык': 'Language', 'Русский': 'Russian', 'Звук покупки': 'Purchase sound',
    'Отзывы покупателей': 'Customer reviews', 'Отзывов пока нет': 'No reviews yet', 'Поддержка': 'Support', 'Написать оператору': 'Contact an agent', 'Профиль': 'Account', 'Закрыть': 'Close', 'Баланс и пополнение': 'Balance and top-up',
    'Скопировано': 'Copied', 'Не удалось загрузить панель': 'Could not load the panel', 'Отправили в чат': 'Sent to the chat', 'Добавьте товар в избранное': 'Add a product to favorites first', 'Добавлено в корзину': 'Added to cart', 'Этот способ оплаты скоро будет 🚧': 'This payment method is coming soon 🚧',
    // админ-панель
    'Админ-панель': 'Admin panel', 'Выйти': 'Exit', 'Сводка': 'Overview', 'Новости': 'News', 'Товары': 'Products', 'Заказы': 'Orders', 'Клиенты': 'Customers', 'Платежи': 'Payments', 'Промокоды': 'Promo codes', 'Чаты': 'Chats', 'Отзывы': 'Reviews', 'Журнал': 'Log', 'Рассылка': 'Broadcast',
    'Коды со склада': 'Codes from stock', 'Ссылка или текст': 'Link or text', 'Файл': 'File', 'Выполняю вручную': 'Manual fulfilment', 'Найти': 'Search',
    'Коробка': 'Box', 'Геймпад': 'Gamepad', 'Чип': 'Chip', 'Искра': 'Spark', 'Монета': 'Coin', 'Подарок': 'Gift', 'Код': 'Code', 'Звезда': 'Star', 'Карта': 'Card', 'Щит': 'Shield', 'Плей': 'Play', 'Ключ': 'Tool', 'Сервис': 'Service', 'Чат': 'Chat', 'Контроллер': 'Controller',
    'Обложка': 'Cover image', 'Загрузить обложку': 'Upload cover', 'Убрать обложку': 'Remove cover', 'Выше': 'Move up', 'Ниже': 'Move down', 'Добавить подраздел': 'Add subcategory',
    'Выручка': 'Revenue', 'На балансах': 'On balances', 'Продажи за 7 дней': 'Sales over 7 days', 'Заканчиваются': 'Running low', '＋ Создать новость': '＋ Create news', 'Новостей пока нет': 'No news yet', 'скрыта': 'hidden', '＋ Новый товар': '＋ New product', 'Новый товар': 'New product', 'скрыт': 'hidden',
    '№ заказа или ID клиента': 'Order number or customer ID', 'возврат': 'refunded', '🕐 ждёт выполнения': '🕐 waiting', 'Имя или ID': 'Name or ID', 'Без имени': 'No name', '🚫 заблокирован': '🚫 blocked',
    'ожидает': 'pending', 'оплачен': 'paid', 'ошибка': 'failed', 'возвращён': 'refunded', 'Платежей пока нет': 'No payments yet', 'Обращений пока нет': 'No messages yet', '＋ Новый промокод': '＋ New promo code', 'Новый промокод': 'New promo code', 'Промокодов пока нет': 'No promo codes yet',
    'без текста': 'no text', 'Отзывов нет': 'No reviews', 'без причины': 'no reason', 'Изменений баланса не было': 'No balance changes', '＋ Новый раздел': '＋ New category', 'Сообщение всем клиентам': 'Message to all customers', 'Отправить всем': 'Send to everyone',
    'Бот': 'Bot', 'Название магазина': 'Store name', 'Приветствие под баннером (RU)': 'Welcome text under the banner (RU)', 'Кнопка приложения': 'App button (RU)', 'Кнопка «О нас»': '“About” button (RU)', 'Кнопка поддержки': 'Support button (RU)', 'Ссылка на канал (кнопка в меню)': 'Channel link (menu button)',
    'Баннер (свой)': 'Banner (custom)', 'Баннер (стандартный)': 'Banner (default)', 'Вернуть стандартный баннер': 'Restore the default banner', 'Приложение': 'App', 'Основной цвет': 'Accent color', 'Уведомления': 'Notifications', 'О каждой продаже': 'On each sale', 'О пополнениях': 'On top-ups',
    'Предупреждать, когда на складе осталось': 'Warn me when stock falls to', 'Резервная копия': 'Backup', 'Приходит в Telegram каждые 12 часов. Чтобы восстановить, отправьте файл боту с подписью /restore.': 'Sent to Telegram every 12 hours. To restore, send the file to the bot with the caption /restore.', 'Отправить копию сейчас': 'Send a backup now',
    'Тексты и деньги': 'Texts and money', 'Сколько ₽ стоит 1 Star': 'Price of 1 Star in ₽', 'Объявление на главной (RU, пусто = скрыто)': 'Home announcement (RU, empty = hidden)', 'Текст «О нас» (RU)': 'About text (RU)', 'Юзернейм оператора без @': 'Agent username without @',
    'Социальные сети в профиле': 'Social links in the profile', 'Ссылка TikTok': 'TikTok link or @username', 'Ссылка Instagram': 'Instagram link or @username', 'Ссылка Telegram': 'Telegram link or @username', 'Ссылка WhatsApp': 'WhatsApp link or phone number', 'Курс $, ₽': '$ rate in ₽', 'Технические работы (покупки закрыты)': 'Maintenance (purchases closed)',
    'Способы оплаты': 'Payment methods', 'работает': 'active', 'выключен': 'disabled', 'нет ключей API': 'no API keys', 'Комиссия, %': 'Fee, %', 'Минимум, ₽': 'Minimum, ₽', 'СБП': 'SBP (bank transfer)', 'Скоро': 'Soon', 'Другая криптовалюта': 'Other cryptocurrency', 'Сохранить': 'Save',
    'Название (RU)': 'Name (RU)', 'Подзаголовок (RU)': 'Subtitle (RU)', 'Раздел': 'Category', 'Сначала создайте раздел на вкладке «Разделы».': 'Create a category on the Categories tab first.', 'Цена, ₽': 'Price, ₽', 'Старая цена (скидка)': 'Old price (discount)', 'Тип товара': 'Product type',
    '✅ Файл прикреплён. Чтобы заменить, отправьте файл боту и выберите этот товар.': '✅ A file is attached. To replace it, send a file to the bot and choose this product.', 'Файла пока нет. Просто отправьте файл боту и выберите этот товар.': 'No file yet. Send a file to the bot and choose this product.',
    'Ссылка или текст (для типа «Ссылка или текст»)': 'Link or text (for the “Link or text” type)', 'Что спросить у клиента (RU, для ручных)': 'Customer prompt (RU, manual products)', 'Например: ID игрока': 'Example: Player ID', 'Описание (RU)': 'Description (RU)', 'Гарантия (RU)': 'Warranty (RU)', 'Значок': 'Icon', 'Цвет': 'Color', 'Показывать в магазине': 'Show in the store', 'Закрепить наверху («Хит»)': 'Pin to top (“Hit”)',
    'Склад': 'Stock', 'Новые коды, по одному в строке': 'New codes, one per line', 'Загрузить': 'Upload', 'Удалить': 'Delete', 'Удалить товар': 'Delete product', 'Ответ': 'Reply', 'Отправить': 'Send',
    'Баннер обновлён': 'Banner updated', 'Обложка загружена, нажмите «Сохранить»': 'Cover uploaded. Tap “Save”.', 'Картинка загружена, нажмите «Сохранить»': 'Image uploaded. Tap “Save”.', 'Не получилось открыть картинку': 'Could not open the image',
    'Новая новость': 'New post', 'Редактировать новость': 'Edit post', 'Заголовок (RU)': 'Title (RU)', 'Текст новости (RU)': 'Text (RU)', 'URL изображения (https://)': 'Image URL (https://)', 'Или загрузить картинку с телефона': 'Or upload an image from your phone', 'Ссылка кнопки (HTTPS)': 'Button link (HTTPS)', 'Текст кнопки (RU)': 'Button text (RU)', 'Подробнее': 'Learn more',
    'Позиция в ленте (больше = выше)': 'Position (higher shows first)', 'Показывать на главной': 'Show on Home', 'Отправить всем в бот': 'Also send to everyone in the bot', 'Опубликовать': 'Publish', 'Удалить новость': 'Delete post', 'Новость сохранена': 'Post saved', 'Удалить новость?': 'Delete this post?', 'Новость удалена': 'Post deleted',
    'Жирный': 'Bold', 'Курсив': 'Italic', 'Ссылка': 'Link', 'Список': 'List',
    'Стандартный баннер': 'Default banner restored', 'Копия отправлена в чат с ботом': 'Backup sent to your bot chat', 'Новый подраздел': 'New subcategory', 'Новый раздел': 'New category', 'Где находится': 'Location', 'Основной раздел': 'Main category', 'Значок без обложки': 'Icon without a cover', 'Удалить раздел': 'Delete category', 'Удалить раздел?': 'Delete this category?', 'Сохранено': 'Saved', 'Удалено': 'Deleted',
    'Тип': 'Type', 'Скидка в %': 'Discount, %', 'Бонус на баланс, ₽': 'Balance bonus, ₽', 'Размер': 'Value', 'Сколько клиентов могут использовать': 'How many customers can use it', 'Срок в днях (0 — без срока)': 'Valid for days (0 = no limit)', 'Создать': 'Create', 'Промокод создан': 'Promo code created', 'Включить / выключить промокод?': 'Enable / disable this promo code?',
    'Удалить отзыв?': 'Delete this review?', 'Вернуть Stars клиенту?': 'Refund Stars to the customer?', 'Stars возвращены': 'Stars refunded', 'Удалить товар и непроданные коды?': 'Delete the product and its unsold codes?',
    'Сообщение клиенту о выполнении': 'Message to the customer', 'Выполнено': 'Mark as done', 'Деньги возвращены': 'Refunded', 'Вернуть деньги на баланс': 'Refund to balance', 'Заказ выполнен': 'Order completed', 'Вернуть деньги клиенту?': 'Refund this customer?', 'Возвращено': 'Refunded',
    'Изменить баланс (минус — списать)': 'Change balance (minus to charge)', 'Причина': 'Reason', 'Применить': 'Apply', 'Написать клиенту': 'Message the customer', 'Разблокировать': 'Unblock', 'Заблокировать': 'Block', 'Баланс изменён': 'Balance changed', 'Готово': 'Done',
    'Возвращён': 'Refunded', 'Вернуть Stars': 'Refund Stars', 'Уже зачислен': 'Already credited', 'Зачисляйте только после проверки, что деньги пришли.': 'Credit only after you have checked that the money arrived.', 'Зачислить вручную': 'Credit manually', 'Деньги точно пришли?': 'Has the money really arrived?', 'Зачислено': 'Credited', 'Отправить сообщение всем клиентам?': 'Send this message to all customers?',
  };
  const PATTERNS = [
    [/^Товаров: (\d+)$/, 'Products: $1'], [/^осталось (\d+)$/, '$1 left'], [/^Все (\d+) →$/, 'All $1 →'], [/^склад (\d+)$/, 'stock $1'], [/^(\d+) шт\.$/, '$1 pcs'],
    [/^Пополнить на (.+)$/, 'Top up $1'], [/^Купить за (.+)$/, 'Buy for $1'], [/^Заполните: (.+)$/, (m, a) => 'Please fill in: ' + tr(a)],
    [/^Выполнить заказы: (\d+)$/, 'Orders to fulfil: $1'], [/^Ждут ответа: (\d+)$/, 'Waiting for a reply: $1'], [/^Товар №(\d+)$/, 'Product #$1'], [/^Заказ №(\d+)$/, 'Order #$1'], [/^Платёж №(\d+)$/, 'Payment #$1'], [/^№(\d+)$/, '#$1'], [/^№(\d+) (.+)$/, (m, n, t) => `#${n} ${tr(t)}`],
    [/^Чат с (\d+)$/, 'Chat with $1'], [/^Склад: (\d+) шт\.$/, 'Stock: $1 pcs'], [/^В наличии: (\d+\+?)$/, 'In stock: $1'], [/^Добавлено: (\d+)$/, 'Added: $1'], [/^Получателей: (\d+)$/, 'Recipients: $1'],
    [/^Раздел «(.*)»$/, (m, a) => `Category “${tr(a)}”`], [/^Внутри «(.*)»$/, (m, a) => `Inside “${tr(a)}”`], [/^— (.+)$/, (m, a) => '— ' + tr(a)],
    [/^бонус (.+)$/, 'bonus $1'], [/^скидка (.+)$/, 'discount $1'], [/^использован (.+)$/, 'used $1'], [/^до (.+)$/, 'until $1'], [/^клиент (\d+)$/, 'customer $1'], [/^Клиент (\d+)$/, 'Customer $1'], [/^админ (\d+)$/, 'admin $1'],
    [/^Данные клиента: (.*)$/, 'Customer details: $1'], [/^Изменить баланс на (-?\d+) ₽\?$/, 'Change the balance by $1 ₽?'], [/^К оплате (.+), зачислить (.+)$/, 'To pay $1, to credit $2'],
    [/^Возврат заказа №(\d+)$/, 'Refund for order #$1'], [/^Возврат Stars$/, 'Stars refund'], [/^Промокод (\S+)$/, 'Promo code $1'],
    [/^📌 (.+)$/, (m, a) => '📌 ' + tr(a)],
  ];
  // чужой текст: сообщения, отзывы, коды, имена
  const SKIP = '.support-message p, .msg, pre, textarea, [data-raw], script, style';
  const on = () => document.documentElement.lang === 'en';

  function tr(s) {
    const t = s.trim();
    if (!t) return s;
    let out = EN[t];
    if (out === undefined) for (const [re, to] of PATTERNS) if (re.test(t)) { out = t.replace(re, to); break; }
    if (out === undefined && t.includes(' · ')) out = t.split(' · ').map(tr).join(' · ');
    return out === undefined ? s : s.replace(t, () => out);
  }
  function walk(node) {
    if (node.nodeType === 3) {
      if (/[а-яё]/i.test(node.data) && !node.parentElement?.closest(SKIP)) { const v = tr(node.data); if (v !== node.data) node.data = v; }
      return;
    }
    if (node.nodeType !== 1) return;
    for (const a of ['placeholder', 'aria-label']) {
      const v = node.getAttribute(a);
      if (v && /[а-яё]/i.test(v)) { const next = tr(v); if (next !== v) node.setAttribute(a, next); }
    }
    node.childNodes.forEach(walk);
  }
  new MutationObserver(list => {
    if (!on()) return;
    for (const m of list) m.type === 'characterData' ? walk(m.target) : m.addedNodes.forEach(walk);
  }).observe(document.documentElement, { childList: true, characterData: true, subtree: true });
  new MutationObserver(() => on() && walk(document.body)).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });

  const ask = window.confirm.bind(window);
  window.confirm = text => ask(on() ? tr(text) : text);
})();
