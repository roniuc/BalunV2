const tg = window.Telegram?.WebApp;
tg?.ready(); tg?.expand();
const $ = s => document.querySelector(s);
const P = {
  shield: 'M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6zM9 12l2 2 4-4', play: 'M4 5h16v14H4zM10 9l5 3-5 3z',
  tool: 'M14 7a4 4 0 0 0 5 5l-8 8a2 2 0 0 1-3-3l8-8M14 7a4 4 0 0 1 5-4l-3 3 2 2 3-3',
  heart: 'M12 20s-8-5-8-11a4.5 4.5 0 0 1 8-3 4.5 4.5 0 0 1 8 3c0 6-8 11-8 11z',
  home: 'M3 11 12 4l9 7M5 10v10h5v-6h4v6h5V10', catalog: 'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z',
  orders: 'M3 7h18v3a2 2 0 0 0 0 4v3H3v-3a2 2 0 0 0 0-4zM14 7v2m0 3v1m0 3v1',
  cart: 'M3 4h2l2.5 11h10L20 7H6M9 20h.01M17 20h.01', search: 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM16 16l4 4',
  wallet: 'M4 7h15a1 1 0 0 1 1 1v11H4a1 1 0 0 1-1-1V6a2 2 0 0 1 2-2h11v3M16 13h.01',
  game: 'M7 8h10a5 5 0 0 1 4 8c-1 2-3 2-5-1H8c-2 3-4 3-5 1a5 5 0 0 1 4-8zM8 10v4M6 12h4M16 11h.01M18 13h.01',
  ai: 'M7 7h10v10H7zM10 3v4m4-4v4m-4 10v4m4-4v4M3 10h4m-4 4h4m10-4h4m-4 4h4M10 14l2-4 2 4',
  spark: 'M12 3l2 7 7 2-7 2-2 7-2-7-7-2 7-2zM19 3v4m2-2h-4', coin: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v10m3-8h-4a2 2 0 0 0 0 4h2a2 2 0 0 1 0 4H9',
  gift: 'M4 11h16v9H4zM3 7h18v4H3zM12 7v13M12 7C9 2 4 5 8 7m4 0c3-5 8-2 4 0', code: 'M8 7l-5 5 5 5m8-10 5 5-5 5M14 4l-4 16',
  box: 'M12 3l8 4v10l-8 4-8-4V7zM4 7l8 4 8-4M12 11v10', chat: 'M4 5h16v12H9l-5 4zM8 10h8M8 13h5',
  star: 'M12 3l2.7 5.8 6.3.8-4.6 4.3 1.2 6.1L12 17l-5.6 3 1.2-6.1L3 9.6 9.3 8.8z',
  user: 'M12 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM4 21c0-4 4-6 8-6s8 2 8 6', info: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 11v6M12 7.5h.01',
  gear: 'M4 7h10m4 0h2M4 17h2m4 0h10M16 5v4M8 15v4', copy: 'M9 9h11v11H9zM15 5H4v11', close: 'M6 6l12 12M18 6 6 18', arrow: 'M5 12h14m-5-5 5 5-5 5', card: 'M3 5h18v14H3zM3 10h18M7 15h4',
};
const icon = n => `<svg class="i" viewBox="0 0 24 24"><path d="${P[n] || P.box}"/></svg>`;
const catIcon = c => ({ 'Игры': 'game', 'Нейросети': 'ai', 'Игровая валюта': 'coin', 'Подарочные карты': 'gift',
  'Софт': 'shield', 'Подписки': 'play', 'Гайды и файлы': 'code', 'Услуги': 'tool' })[c] || 'box';
const haptic = t => tg?.HapticFeedback?.impactOccurred(t || 'light');
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const color = c => /^#[0-9a-f]{6}$/i.test(c) ? c : '#5b8def';
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
};
const lang = () => store.get('lang', 'ru');
const EN = [
 ['Главная','Home'],['Разделы','Categories'],['Покупки','Orders'],['Корзина','Cart'],['Личный кабинет','My account'],
 ['Что сегодня','What will make'],['поднимет настроение?','your day better?'],['Что ищем?','Search products'],['Взлетают вверх','Trending now'],
 ['Избранное','Favorites'],['Товаров:','Products:'],['Мои покупки','My orders'],['Покупок пока нет','No purchases yet'],
 ['Купленное всегда будет здесь','Your purchases will appear here'],['За покупками','Browse products'],['Очистить','Clear'],['Корзина пуста','Your cart is empty'],
 ['Нажмите «+» на товаре, чтобы положить его сюда','Tap “+” on a product to add it here'],['Оплатить с баланса','Pay with balance'],
 ['Пополнить баланс','Top up balance'],['Скоро будет','Coming soon'],['Перейти к оплате','Continue to payment'],['Настройки','Settings'],
 ['Светлая','Light'],['Тёмная','Dark'],['Звук покупки','Purchase sound'],['Есть','On'],['Нет','Off'],['Отзывы покупателей','Customer reviews'],
 ['Поддержка','Support'],['Пригласить друга','Invite a friend'],['О нас','About'],['Отправить отзыв','Submit review'],
 ['Спасибо за отзыв!','Thank you for your review!'],['В наличии','In stock'],['Популярные','Popular'],['Дешёвые','Lowest price'],['Дорогие','Highest price'],
 ['Количество','Quantity'],['Купить снова','Buy again'],['Оцените покупку','Rate your purchase'],['Отзыв (необязательно)','Review (optional)'],
 ['Отправить','Send'],['Баланс','Balance'],['Скопировано','Copied'],['Скопировать','Copy'],['Ожидает','Pending'],['Выдан','Delivered'],
 ['В работе','Processing'],['Возврат','Refunded'],['Мои данные','My details'],['Язык','Language'],['Русский','Russian'],['Английский','English'],
 ['Аккаунт','Account'],['О магазине','About the store'],['Реферальная программа','Referral program'],['Валюта, тема, звук','Currency, theme and sound'],['Промокод','Promo code'],['Убрать','Remove'],['Пополнить на','Top up'],['Скидка','Discount'],['Скопировать ссылку','Copy link'],['Написать оператору','Contact an operator'],['Ваш баланс','Your balance'],['Вы смотрели','Recently viewed'],['Отзывы','Reviews'],['Оцените покупку','Rate your purchase'],['Задать вопрос','Ask a question'],['Ваши данные:','Your details:'],['Деньги возвращены на баланс.','The funds were returned to your balance.'],['Заказ в работе. Напишем в чат, когда будет готово.','Your order is being processed. We will message you when it is ready.'],['Сообщить о поступлении','Notify me when available'],['⚡ Выдача сразу','⚡ Instant delivery'],['В корзину','Add to cart'],['Купить за','Buy for'],['Пополнить','Top up'],['Нет соединения, попробуйте ещё раз','Connection error. Please try again.'],['Сервер перезапускается','Server is restarting'],['Наличие','Availability'],['Скидочные промокоды вводятся в корзине.','Discount codes are entered in the cart.'],
 ['Админ-панель','Admin panel'],['Сводка','Overview'],['Товары','Products'],['Заказы','Orders'],['Клиенты','Customers'],['Платежи','Payments'],['Промокоды','Promo codes'],['Чаты','Chats'],['Журнал','Activity log'],['Рассылка','Broadcast'],['Выручка','Revenue'],['Продажи за 7 дней','Sales over 7 days'],['Новый товар','New product'],['Новый раздел','New category'],['Найти','Search'],['Сохранить','Save'],['Склад','Stock'],['Категории','Categories'],['Пользователи','Users'],['Ожидает','Pending'],['оплачен','Paid'],['ошибка','Failed'],['возвращён','Refunded'],['Обложка','Cover image'],['Убрать обложку','Remove cover'],['Сообщение всем клиентам','Message all customers'],['Отправить всем','Send to everyone'],['Способы оплаты','Payment methods'],['работает','Active'],['выключен','Disabled'],['нет ключей API','Missing API keys'],['Основной цвет','Accent color'],['Резервная копия','Backup'],['Тексты и деньги','Text and currency'],['Технические работы','Maintenance'],['О каждой продаже','On each sale'],['О пополнениях','On top-ups'],
 ['Новости магазина','Store news'],['БУДЬ В КУРСЕ','STAY UPDATED'],['Листайте →','Swipe →'],['Создать новость','Create news'],
 ['Новая новость','New announcement'],['Редактировать новость','Edit announcement'],['Заголовок (RU)','Title (RU)'],
 ['Текст новости (RU)','News text (RU)'],['Показывать на главной','Show on Home'],['Опубликовать','Publish'],
 ['Сохранено','Saved'],['Новость сохранена','Announcement saved'],['Удалить новость','Delete announcement'],
 ['Новость удалена','Announcement deleted'],['Состав покупки','Purchase details'],['Покупка нескольких товаров','Multi-item purchase'],
 ['Вы уже оставили отзыв','You already reviewed this purchase'],['Спасибо, что поделились впечатлением.','Thanks for sharing your feedback.'],
 ['Расскажите о покупке (необязательно)','Tell us about your purchase (optional)'],['Отправляем…','Submitting…'],
 ['Открыть подробнее','Read more'],['Доступный баланс','Available balance'],['МОЙ КОШЕЛЁК','MY WALLET']
];
function localize(html) { if (lang() !== 'en') return html; for (const [a,b] of EN) html = html.split(a).join(b); return html; }
let S, page = 'home', cat = 'Все', query = '', sort = 'pop', busy = false, shown, balance, rating = 5;
let cart = store.get('cart', []), top_ = { amount: 500, method: 'sbp' }, promo = null, qty = 1, onlyStock = false, sub_ = 0;

const money = r => S.currency === 'USD' ? '$' + (r / S.usd_rate).toFixed(2) : r.toLocaleString('ru-RU') + ' ₽';
const date = t => new Date(t * 1000).toLocaleDateString(lang()==='en' ? 'en-US' : 'ru-RU', { day: 'numeric', month: 'long' });
const stars = n => '★'.repeat(Math.round(n));
const prod = id => S.products.find(p => p.id === id);
const catBy = id => S.categories.find(c => c.id === id);
const children = id => S.categories.filter(c => c.parent_id === id);
const inCat = (p, id) => p.category_id === id || catBy(p.category_id)?.parent_id === id;
const img = id => id ? `<img src="/img/${+id}" alt="" loading="lazy" decoding="async">` : '';
const cover = p => `<span class="cover" style="--c:${color(p.color)}">${p.image_id ? img(p.image_id) : icon(p.icon)}</span>`;
const sq = p => `<span class="sq" style="--c:${color(p.color)}">${p.image_id ? img(p.image_id) : icon(p.icon)}</span>`;
const row = (attr, ic, title, sub = '') => `<button class="item" ${attr}>${icon(ic)}<span class="grow">${title}<small>${sub}</small></span>${icon('arrow')}</button>`;
const empty = (title, text, extra = '') => `<div class="center empty"><img src="logo.svg" alt="" width="96" height="96"><h2>${title}</h2><p class="mute">${text}</p><br>${extra}</div>`;

async function request(path, body = {}) {
  let r;
  try {
    r = await fetch('/api/' + path, { method: 'POST', body: JSON.stringify(body), headers: { 'X-Init-Data': tg?.initData || '' } });
  } catch { throw Error('Нет соединения, попробуйте ещё раз'); }
  const d = await r.json().catch(() => ({ error: 'Сервер перезапускается' }));
  if (!r.ok) throw Error(d.error);
  return d;
}
const api = async (path, body) => (S = await request(path, body));
function toast(t) {
  $('#toast').textContent = t; $('#toast').classList.add('show');
  clearTimeout(toast.t); toast.t = setTimeout(() => $('#toast').classList.remove('show'), 3000);
}
function tearSound() {
  if (!store.get('sound', true)) return;
  try {
    const a = new AudioContext(), n = a.sampleRate * .25, buf = a.createBuffer(1, n, a.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n) * .3;
    const s = a.createBufferSource(); s.buffer = buf; s.connect(a.destination); s.start();
  } catch {}
}


const SORTS = { pop: 'Популярные', cheap: 'Дешёвые', rich: 'Дорогие' };
const FAV = 'fav';
const cost = p => promo ? Math.max(1, Math.floor(p.price * (100 - promo.percent) / 100)) : p.price;
const off = p => p.old_price > p.price ? Math.round(100 - p.price / p.old_price * 100) : 0;
const card = p => `<div class="prod ${p.stock ? '' : 'out'}" role="button" tabindex="0" data-product="${p.id}">
  <span class="cover" style="--c:${color(p.color)}">${p.image_id ? img(p.image_id) : icon(p.icon)}${off(p) ? `<span class="tag">−${off(p)}%</span>` : p.pinned ? '<span class="tag">Хит</span>' : ''}</span>
  <b class="title">${esc(p.title)}</b><small>${esc(p.subtitle)}${p.kind === 'code' && p.stock && p.stock < 5 ? ` · осталось ${p.stock}` : ''}</small>
  <span class="price"><span>${off(p) ? `<s>${money(p.old_price)}</s>` : ''}${money(p.price)}</span>
  ${p.stock && p.kind !== 'manual' ? `<button class="add" data-add="${p.id}" aria-label="В корзину">+</button>` : p.stock ? '' : '<span class="badge">Нет</span>'}</span></div>`;
const grid = l => `<div class="grid">${l.map(card).join('')}</div>`;
const balloon = c => `<button class="balloon" data-cat="${c.id}" style="--c:${color(c.color)}"><b ${c.image_id ? `style="background-image:url(/img/${+c.image_id})"` : ''}>${c.image_id ? '' : icon(c.icon)}</b><em></em>${esc(c.name)}</button>`;
const catCard = (c, banner) => `<${banner ? 'div' : 'button'} class="cat ${banner ? 'banner' : ''}" style="--c:${color(c.color)}" ${banner ? '' : `data-cat="${c.id}"`}>
  ${c.image_id ? img(c.image_id) : icon(c.icon)}<span>${esc(c.name)}<small>Товаров: ${S.products.filter(p => inCat(p, c.id)).length}</small></span></${banner ? 'div' : 'button'}>`;

function list() {
  const q = query.toLowerCase().trim();
  let l = S.products.filter(p => (cat === 'Все' || (cat === FAV ? S.favorites.includes(p.id) : inCat(p, sub_ || cat)))
    && (!onlyStock || p.stock) && `${p.title} ${p.subtitle} ${p.category}`.toLowerCase().includes(q));
  if (sort !== 'pop') l = [...l].sort((a, b) => (a.price - b.price) * (sort === 'cheap' ? 1 : -1));
  return l.length ? grid(l) : empty('Здесь пока пусто', 'Измените запрос или загляните в другой раздел');
}
const filters = () => `<div class="set"><button class="chip ${onlyStock ? 'on' : ''}" data-act="stock">В наличии</button><button class="chip" data-act="sort">⇅ ${SORTS[sort]}</button></div>`;
const reviewCard = r => `<div class="card"><span class="stars">${stars(r.stars)}</span> <span class="mute">${date(r.created)}</span>
  <p>${esc(r.text) || '<span class="mute">Без текста</span>'}</p><small class="mute">${esc(r.title)}</small></div>`;
const search = () => `<div class="searchbox">${icon('search')}<input class="field" id="q" type="search" placeholder="Что ищем?" value="${esc(query)}" aria-label="Поиск"></div>`;

const views = {
  home() {
    const top = children(0).filter(c => S.products.some(p => inCat(p, c.id)));
    const hot = S.products.filter(p => p.stock).slice(0, 6);
    const seen = store.get('seen', []).map(prod).filter(Boolean);
    return `<section class="home-intro"><div class="eyebrow">BALUN MARKET · ${lang()==='en'?'DISCOVER':'ОТКРЫВАЙ'} </div><h1>${lang()==='en'?'Find something':'Что сегодня'}<br>${lang()==='en'?'you will love':'поднимет настроение?'}</h1>${search()}</section>
      <div id="found">${query ? list() : ''}</div>
      <div id="homebody" ${query ? 'hidden' : ''}>
      ${S.maintenance ? '<div class="notice">🛠 Идут технические работы, покупки скоро откроются.</div>' : ''}
      ${S.news?.length ? `<section class="news-section"><div class="section-head"><div><span class="eyebrow">${lang()==='en'?'LATEST UPDATES':'БУДЬ В КУРСЕ'}</span><h2>${lang()==='en'?'News & updates':'Новости магазина'}</h2></div><span class="news-hint">${lang()==='en'?'Swipe →':'Листайте →'}</span></div><div class="news-rail">${S.news.map(n => `<button class="news-card" data-news="${n.id}" ${n.image_url ? `style="--news-image:url('${esc(n.image_url)}')"` : ''}><span class="news-shade"></span><span class="news-copy"><b>${esc(lang()==='en' && n.title_en ? n.title_en : n.title)}</b><small>${esc(lang()==='en' && n.body_en ? n.body_en : n.body)}</small><em>${lang()==='en'?'Read more':'Подробнее'} ↗</em></span></button>`).join('')}</div></section>` : ''}
      ${S.announce ? `<div class="notice">${esc(S.announce)}</div>` : ''}
      <div class="balloons">${top.map(balloon).join('')}</div>
      <h2>Взлетают вверх</h2><div class="hot">${hot.map(p => `<button class="poster" data-product="${p.id}">${cover(p)}<span class="line"><span><b>${esc(p.title)}</b><small>${esc(p.subtitle)}</small></span><span class="cost">${money(p.price)}</span></span></button>`).join('')}</div>
      ${top.map(c => { const l = S.products.filter(p => inCat(p, c.id)); return `<h2>${esc(c.name)}<button data-cat="${c.id}">Все ${l.length} →</button></h2>${grid(l.slice(0, 4))}`; }).join('')}
      ${seen.length ? `<h2>Вы смотрели</h2><div class="row">${seen.map(card).join('')}</div>` : ''}
      ${S.stats.reviews ? `<h2>Отзывы <span><span class="stars">★</span> ${S.stats.rating}</span></h2><div class="row">${S.reviews.slice(0, 8).map(reviewCard).join('')}</div>` : ''}
      <div class="mt">${row('data-sheet="support"', 'chat', 'Поддержка', 'Ответим и поможем с активацией')}
      ${row('data-sheet="ref"', 'gift', 'Пригласить друга', 'Личная ссылка и начисления')}</div></div>`;
  },
  profile() {
    return `<h1>${lang()==='en'?'My account':'Личный кабинет'}</h1>
      <section class="wallet-hero"><div class="wallet-top"><span class="avatar">${icon('user')}</span><div class="grow"><b>${esc(S.user_name || S.shop_user || (lang()==='en'?'Customer':'Покупатель'))}</b><small>ID: ${S.uid}</small></div><span class="wallet-chip">${lang()==='en'?'WALLET':'МОЙ КОШЕЛЁК'}</span></div><div class="wallet-label">${lang()==='en'?'Available balance':'Доступный баланс'}</div><div class="wallet-amount">${money(S.balance)}</div><button class="wallet-add" data-sheet="topup">＋ ${lang()==='en'?'Add funds':'Пополнить баланс'}</button><div class="wallet-glow"></div></section>
      <div class="profile-grid">
        <button class="profile-tile" data-go="orders">${icon('orders')}<b>${lang()==='en'?'Orders':'Мои покупки'}</b><small>${S.orders.length}</small></button>
        <button class="profile-tile" data-go="cart">${icon('cart')}<b>${lang()==='en'?'Cart':'Корзина'}</b><small>${cart.length}</small></button>
        <button class="profile-tile" data-act="favorites">${icon('heart')}<b>${lang()==='en'?'Favorites':'Избранное'}</b><small>${S.favorites.length}</small></button>
        <button class="profile-tile" data-sheet="balance">${icon('wallet')}<b>${lang()==='en'?'Wallet':'Баланс'}</b><small>${money(S.balance)}</small></button>
      </div>
      <h2>${lang()==='en'?'Account':'Аккаунт'}</h2>
      ${row('data-sheet="support"','chat',lang()==='en'?'Support':'Поддержка')}
      ${row('data-sheet="ref"','gift',lang()==='en'?'Referral program':'Реферальная программа')}
      ${row('data-sheet="reviews"','star',lang()==='en'?'Customer reviews':'Отзывы покупателей')}
      ${row('data-sheet="settings"','gear',lang()==='en'?'Settings':'Настройки',lang()==='en'?'Language, theme and sound':'Язык, тема и звук')}
      ${row('data-sheet="about"','info',lang()==='en'?'About the store':'О магазине')}
      ${S.admin ? `<button class="btn mt" data-act="admin">${icon('gear')} ${lang()==='en'?'Admin panel':'Админ-панель'}</button>` : ''}`;
  },
  catalog() {
    const c = typeof cat === 'number' ? catBy(cat) : null;
    if (cat === 'Все') return `<h1>Разделы</h1>${S.favorites.length ? row(`data-cat="${FAV}"`, 'heart', 'Избранное', `Товаров: ${S.favorites.length}`) : ''}
      <div class="shelf">${children(0).map(x => catCard(x)).join('') || empty('Разделов пока нет', '')}</div>`;
    const subs = c ? children(c.id) : [];
    return `<div class="set"><button class="pill" data-cat="Все">← Разделы</button></div>
      ${c ? catCard(c, true) : '<h1>Избранное</h1>'}
      ${subs.length ? `<div class="chips"><button class="chip ${sub_ ? '' : 'on'}" data-sub="0">Все</button>${subs.map(s => `<button class="chip ${sub_ === s.id ? 'on' : ''}" data-sub="${s.id}">${s.image_id ? '' : icon(s.icon)}${esc(s.name)}</button>`).join('')}</div>` : ''}
      ${filters()}<div id="list">${list()}</div>`;
  },
  cart() {
    const items = cart.map(prod).filter(Boolean);
    if (!items.length) return empty('Корзина пуста', 'Нажмите «+» на товаре, чтобы положить его сюда', '<button class="btn" data-go="home">За покупками</button>');
    const full = items.reduce((s, p) => s + p.price, 0), sum = items.reduce((s, p) => s + cost(p), 0), lack = sum - S.balance;
    return `<div class="set"><h1>Корзина</h1><button class="mute" data-act="clear">Очистить</button></div>`
      + items.map((p, i) => `<div class="item">${sq(p)}<span class="grow"><b>${esc(p.title)}</b><small>${esc(p.subtitle)}</small></span><b>${money(cost(p))}</b><button data-remove="${i}" aria-label="Убрать">${icon('close')}</button></div>`).join('')
      + promoBox()
      + `<div class="set"><span>Итого ${sum < full ? `<s class="mute">${money(full)}</s>` : ''}</span><h1>${money(sum)}</h1></div>` + (lack > 0
        ? `<button class="btn" data-topup="${lack}">Пополнить на ${money(lack)}</button>`
        : `<button class="btn" data-act="checkout">Оплатить с баланса</button>`);
  },
  orders() {
    const groups = [];
    for (const o of S.orders) {
      const key = o.batch_id || `legacy-${o.created}`;
      let g = groups.find(x => x.key === key);
      if (!g) groups.push(g = { key, created:o.created, items:[], price:0, refunded:true, status:o.status });
      g.items.push(o); g.price += o.price; g.refunded = g.refunded && !!o.refunded;
    }
    return `<h1>Мои покупки</h1>` + (groups.map(g => `<p class="mute mt">${date(g.created)} · ${g.items.length} поз.</p>
      <button class="item order-group" data-order="${g.items[0].id}">${sq(prod(g.items[0].product_id) || {color:'#6257e8',icon:'box'})}<span class="grow"><b>${g.items.length>1 ? (lang()==='en'?'Combined purchase':'Покупка нескольких товаров') : esc(g.items[0].title)}</b>
      <small>${g.refunded ? '↩️ Возврат' : g.status === 'pending' ? '🕐 В работе' : '✓ Выдан'} · ${g.items.length} ${lang()==='en'?'items':'тов.'}</small></span><b>${money(g.price)}</b></button>`).join('')
      || empty('Покупок пока нет', 'Купленное всегда будет здесь', '<button class="btn" data-go="home">За покупками</button>'));
  },
};
const promoBox = () => promo
  ? `<div class="set"><span class="badge">🎟 ${esc(promo.code)} · −${promo.percent}%</span><button class="mute" data-act="nopromo">Убрать</button></div>`
  : `<div class="promo"><input class="field" id="code" placeholder="Промокод на скидку" aria-label="Промокод на скидку"><button class="btn ghost" data-act="discount">ОК</button></div>`;

const seg = (key, opts, cur) => `<span class="seg">${opts.map(([v, t]) => `<button class="${v === cur ? 'on' : ''}" data-set="${key}" data-val="${v}">${t}</button>`).join('')}</span>`;
const total = m => {
  const t = Math.ceil(top_.amount * (100 + m.fee) / 100 - 1e-9);
  return m.id === 'stars' ? Math.ceil(t / S.stars_rate - 1e-9) + ' Stars' : t + ' ₽';
};
const sheets = {
  news: id => {
    const n = S.news.find(x => x.id === id);
    if (!n) return [lang()==='en'?'News':'Новость', '<p class="mute">Новость недоступна.</p>'];
    return [esc(lang()==='en' && n.title_en ? n.title_en : n.title), `${n.image_url ? `<img class="news-detail-image" src="${esc(n.image_url)}" alt="">` : ''}<p class="pre">${esc(lang()==='en' && n.body_en ? n.body_en : n.body)}</p>${n.link_url ? `<button class="btn mt" data-news-link="${esc(n.link_url)}">${lang()==='en'?'Open details':'Открыть подробнее'} ↗</button>` : ''}`];
  },
  product: id => {
    const p = prod(id), n = p.kind === 'code' ? Math.min(qty, p.stock || 1, 20) : 1, sum = cost(p) * n, lack = sum - S.balance;
    const manual = p.kind === 'manual';
    const main = !p.stock ? `<button class="btn" data-wait="${p.id}" ${S.waitlist.includes(p.id) ? 'disabled' : ''}>${S.waitlist.includes(p.id) ? '✓ Сообщим о поступлении' : 'Сообщить о поступлении'}</button>`
      : `${promoBox()}${manual ? `<label for="info">${esc(p.ask || 'Данные для заказа')}</label><input class="field" id="info" maxlength="500"><p class="mute">Пароли и коды из SMS не вводите.</p><br>` : ''}
        ${p.kind === 'code' && p.stock > 1 ? `<div class="set"><span>Количество</span><span class="seg"><button data-qty="-1" data-id="${p.id}" aria-label="Меньше">−</button><button>${n}</button><button data-qty="1" data-id="${p.id}" aria-label="Больше">+</button></span></div>` : ''}
        ${lack > 0 ? `<button class="btn" data-topup="${lack}">Пополнить на ${money(lack)}</button>` : `<button class="btn" data-buy="${p.id}">Купить за ${money(sum)}</button>`}
        ${manual ? '' : `<button class="btn ghost mt" data-add="${p.id}">В корзину</button>`}`;
    return [esc(p.title), `${cover(p)}
      <div class="set"><h1>${money(cost(p))} ${promo ? `<s class="mute">${money(p.price)}</s>` : ''}</h1><button class="pill ${S.favorites.includes(p.id) ? 'liked' : ''}" data-fav="${p.id}" aria-label="Избранное">${icon('heart')}</button></div>
      <p><b>${esc(p.subtitle)}</b></p><p class="mute pre">${esc(p.description)}</p>
      <p class="mute mt">${manual ? '🛠 Выполняем вручную после оплаты' : '⚡ Выдача сразу'}${p.kind === 'code' ? ` · в наличии ${p.stock}` : ''}${p.warranty ? ` · ${esc(p.warranty)}` : ''}</p><br>${main}`];
  },
  topup: () => {
    const m = S.methods.find(x => x.id === top_.method) || S.methods[0];
    if (!m) return ['Пополнить баланс', '<p class="mute">Пополнение временно отключено</p>'];
    top_.method = m.id;
    return ['Пополнить баланс', `<label for="amount">Сумма, ₽</label><input class="field" id="amount" inputmode="numeric" value="${top_.amount || ''}">
      <div class="chips">${[200, 500, 1000, 2000].map(v => `<button class="chip ${v === top_.amount ? 'on' : ''}" data-amount="${v}">${v} ₽</button>`).join('')}</div>
      ${S.methods.map(x => `<button class="item" data-method="${x.id}">${icon(x.id === 'sbp' ? 'card' : x.id === 'stars' ? 'star' : 'coin')}<span class="grow"><b>${esc(x.name)}</b><small>Комиссия ${x.fee}% · от ${x.min} ₽</small></span>${x.ready ? '' : '<span class="badge">Скоро</span>'}<b>${x.id === m.id ? '✓' : ''}</b></button>`).join('')}
      <div class="set"><span class="mute">К оплате</span><b id="total">${total(m)}</b></div>
      <button class="btn" data-act="pay">${m.ready ? 'Перейти к оплате' : 'Скоро будет'}</button>`];
  },
  order: id => {
    const o = S.orders.find(x => x.id === id);
    const siblings = S.orders.filter(x => (o.batch_id && x.batch_id === o.batch_id) || (!o.batch_id && x.created === o.created));
    const quantities = Object.values(siblings.reduce((acc,x) => { const k=String(x.product_id); if(!acc[k]) acc[k]={title:x.title,qty:0,total:0}; acc[k].qty++; acc[k].total+=x.price; return acc; },{}));
    const head = `${siblings.length > 1 ? `<div class="card order-composition"><b>${lang()==='en'?'Purchase details':'Состав покупки'}</b>${quantities.map(x=>`<div class="set"><span>${esc(x.title)} <small class="qty-pill">× ${x.qty}</small></span><b>${money(x.total)}</b></div>`).join('')}<div class="set order-total"><b>${lang()==='en'?'Total':'Итого'}</b><b>${money(siblings.reduce((n,x)=>n+x.price,0))}</b></div></div>` : ''}<p><b>${esc(o.title)}</b> · ${money(o.price)}</p>${o.info ? `<p class="mute">Ваши данные: ${esc(o.info)}</p>` : ''}`;
    if (o.refunded) return [`Заказ №${id}`, head + '<p class="notice">Деньги возвращены на баланс.</p>'];
    if (o.status === 'pending') return [`Заказ №${id}`, head + '<p class="notice">🕐 Заказ в работе. Напишем в чат, когда будет готово.</p>' + row('data-sheet="support"', 'chat', 'Задать вопрос')];
    return [`Заказ №${id}`, `${head}${o.kind === 'file' ? '<p class="notice">📎 Файл отправлен в чат с ботом.</p>'
      : `<pre>${esc(o.content)}</pre><button class="btn mt" data-copy="${id}">${icon('copy')} Скопировать</button>`}
      <button class="btn ghost mt" data-resend="${id}">Прислать в чат ещё раз</button>
      ${prod(o.product_id)?.stock ? `<button class="btn ghost mt" data-product="${o.product_id}">Купить снова</button>` : ''}
      ${o.reviewed ? `<div class="review-done"><span>✓</span><b>${lang()==='en'?'Review submitted':'Вы уже оставили отзыв'}</b><small>${lang()==='en'?'Thank you for your feedback!':'Спасибо, что поделились впечатлением.'}</small></div>` : `<div class="review-box"><h2 class="center">${lang()==='en'?'Rate your purchase':'Оцените покупку'}</h2><div class="rate">${[1, 2, 3, 4, 5].map(n => `<button class="${n <= rating ? 'on' : ''}" data-star="${n}" aria-label="${n} из 5">★</button>`).join('')}</div>
      <textarea class="field" id="review" maxlength="500" placeholder="${lang()==='en'?'Write a review (optional)':'Расскажите о покупке (необязательно)'}"></textarea><button class="btn" data-review="${id}">${lang()==='en'?'Submit review':'Отправить отзыв'}</button></div>`}`];
  },
  promo: () => ['Промокод', `<input class="field" id="bonus" placeholder="Введите промокод" aria-label="Промокод"><button class="btn" data-act="redeem">Активировать</button><p class="mute mt">Скидочные промокоды вводятся в корзине.</p>`],
  balance: () => ['Меню', `<div class="balance">Ваш баланс<b>${money(S.balance)}</b><button data-sheet="topup">＋ Пополнить</button></div>
    ${row('data-act="favorites"', 'heart', 'Избранное', `Товаров: ${S.favorites.length}`)}
    ${row('data-sheet="promo"', 'gift', 'Промокод', 'Бонус на баланс')}
    ${row('data-sheet="ref"', 'user', 'Пригласить друга', `${S.ref.percent}% с его покупок`)}
    ${row('data-sheet="support"', 'chat', 'Поддержка')}
    ${row('data-sheet="reviews"', 'star', 'Отзывы покупателей')}
    ${row('data-sheet="settings"', 'gear', 'Настройки', 'Валюта, тема, звук')}
    ${row('data-sheet="about"', 'info', 'О нас')}
    ${S.admin ? `<button class="btn mt" data-act="admin">${icon('gear')} Админ-панель</button>` : ''}
    <p class="mute center mt">Ваш ID: ${S.uid}</p>`],
  settings: () => ['Настройки', `<div class="set">Цены ${seg('currency', [['RUB', '₽'], ['USD', '$']], S.currency)}</div>
    <div class="set">Тема ${seg('look', [['light', 'Светлая'], ['dark', 'Тёмная']], store.get('look', 'light'))}</div>
    <div class="set">Язык ${seg('lang', [['ru', 'Русский'], ['en', 'English']], lang())}</div>
    <div class="set">Звук покупки ${seg('sound', [['1', 'Есть'], ['0', 'Нет']], store.get('sound', true) ? '1' : '0')}</div>
    ${row('data-act="apikey"', 'code', 'API для реселлеров', 'Показать ключ')}<div id="key"></div>`],
  about: () => ['О нас', `<p class="pre">${esc(S.about)}</p>`],
  reviews: () => ['Отзывы покупателей', S.reviews.map(reviewCard).join('') || '<p class="mute">Отзывов пока нет</p>'],
  support: () => ['Поддержка', `<p class="mute">Ответ появится здесь и придёт в чат с ботом. Пароли и коды не присылайте.</p>
    ${S.support.map(m => `<div class="msg ${m.from_admin ? '' : 'me'}">${esc(m.text)}</div>`).join('')}
    <textarea class="field mt" id="msg" placeholder="Сообщение"></textarea><button class="btn" data-act="send">Отправить</button>
    ${S.support_username ? '<button class="btn ghost mt" data-act="operator">Написать оператору</button>' : ''}`],
  ref: () => ['Пригласить друга', `<p><b>${S.ref.percent}% с покупок друзей</b></p><p class="mute">Начисления приходят на баланс через ${S.ref.hold} минут после покупки.</p>
    <pre>${esc(S.ref.link)}</pre><button class="btn mt" data-act="share">Отправить в Telegram</button><button class="btn ghost mt" data-act="copylink">Скопировать ссылку</button>
    <div class="set"><span>Друзей<br><b>${S.ref.friends}</b></span><span>Начислено<br><b>${money(S.ref.paid)}</b></span><span>Ожидает<br><b>${money(S.ref.pending)}</b></span></div>`],
};

function countTo(to) {
  const from = balance ?? to, start = performance.now();
  balance = to;
  const step = t => {
    const k = Math.min(1, (t - start) / 600);
    $('#bal').textContent = money(k < 1 ? Math.round(from + (to - from) * k) : to);
    if (k < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
function badge() {
  const n = cart.filter(prod).length;
  $('#count').hidden = !n; $('#count').textContent = n;
}
function tabs() {
  const all = [...document.querySelectorAll('nav button')];
  all.forEach(b => { b.classList.toggle('on', b.dataset.go === page); const label = b.querySelector('span'); if (label) label.textContent = lang()==='en' ? ({home:'Home',catalog:'Browse',orders:'Orders',profile:'Account'}[b.dataset.go] || label.textContent) : ({home:'Главная',catalog:'Разделы',orders:'Покупки',profile:'Профиль'}[b.dataset.go] || label.textContent); });
  const i = all.findIndex(b => b.dataset.go === page);
  $('#ind').style.transform = `translateX(${Math.max(i, 0) * 100}%)`;
  $('#ind').style.opacity = i < 0 ? 0 : 1;
}
function render() {
  $('#name').textContent = S.shop; document.title = S.shop;
  document.documentElement.style.setProperty('--accent', color(S.accent));
  if (typeof cat === 'number' && !catBy(cat)) cat = 'Все';
  countTo(S.balance); badge();
  if (page === 'admin') return window.Admin.render();
  const view = $('#view');
  view.classList.toggle('enter', shown !== page);
  shown = page;
  view.innerHTML = localize(views[page]());
  tabs();
}
let shownSheet = null;
function openSheet(title, html) {
  $('#sheet').innerHTML = localize(`<div class="head">${title}<button data-act="close" aria-label="Закрыть">${icon('close')}</button></div>${html}`);
  $('#shade').classList.add('open'); tg?.BackButton?.show();
}
const open_ = (name, id) => { openSheet(...sheets[name](id)); shownSheet = name === 'product' ? id : null; };
function close_() { $('#shade').classList.remove('open'); tg?.BackButton?.hide(); }
tg?.BackButton?.onClick(close_);
function go(p) {
  if (p === 'home') query = '';
  if (p === 'catalog') { cat = 'Все'; sub_ = 0; query = ''; }
  close_(); page = p; render(); scrollTo(0, 0);
}
// Celebration: the purchased balloon bursts into colorful confetti.
function tear() {
  const colors = ['#ff6b57', '#ffcf4d', '#4fc3a1', '#5b8def', '#b07cf0'];
  const party = $('#party');
  party.innerHTML = `<div class="burst-core"></div>` + Array.from({length:42},(_,i)=> {
    const a = Math.PI * 2 * i / 42, d = 55 + Math.random()*150;
    return `<i class="confetti" style="--c:${colors[i%5]};--dx:${Math.cos(a)*d}px;--dy:${Math.sin(a)*d}px;--rot:${Math.random()*720-360}deg;--delay:${Math.random()*.16}s"></i>`;
  }).join('');
  party.classList.remove('burst'); void party.offsetWidth; party.classList.add('burst');
  setTimeout(() => { party.classList.remove('burst'); party.innerHTML=''; }, 1400);
}
async function purchase(ids, info = '') {
  const sum = ids.reduce((s, i) => s + cost(prod(i)), 0);
  if (!confirm(`Списать ${money(sum)} с баланса?`)) return false;
  const r = await api('buy', { ids, info, promo: promo?.code });
  promo = null;
  tearSound(); tear(); tg?.HapticFeedback?.notificationOccurred('success');
  return r.bought;
}
const copy = async text => { await navigator.clipboard.writeText(text); toast('Скопировано'); };
const loadAdmin = () => window.Admin || new Promise((ok, fail) => {
  const s = document.createElement('script');
  s.src = 'admin.js'; s.onload = ok; s.onerror = () => fail(Error('Не удалось загрузить панель'));
  document.head.append(s);
});

document.addEventListener('click', async e => {
  if (e.target.id === 'shade') return close_();
  const el = e.target.closest('button,[data-product]'); if (!el || !S || busy) return;
  const d = el.dataset;
  busy = true; haptic();
  try {
    if (d.admin) await window.Admin.click(d, el);
    else if (d.go) go(d.go);
    else if (d.sheet) open_(d.sheet);
    else if (d.news) open_('news', +d.news);
    else if (d.newsLink) { if (d.newsLink.startsWith('https://')) tg?.openLink(d.newsLink); }
    else if (d.qty) { qty = Math.max(1, Math.min(qty + +d.qty, prod(+d.id).stock, 20)); open_('product', +d.id); }
    else if (d.resend) { await api('resend', { id: +d.resend }); toast('Отправили в чат'); }
    else if (d.act === 'stock') { onlyStock = !onlyStock; render(); }
    else if (d.act === 'clear') { if (confirm('Очистить корзину?')) { cart = []; store.set('cart', cart); render(); } }
    else if (d.fav) { await api('favorite', { id: +d.fav }); render(); open_('product', +d.fav); }
    else if (d.act === 'favorites') {
      if (!S.favorites.length) toast('Добавьте товар в избранное');
      else { close_(); cat = FAV; sub_ = 0; page = 'catalog'; render(); scrollTo(0, 0); }
    }
    else if (d.act === 'discount') {
      const code = el.parentNode.querySelector('input').value.trim().toUpperCase();
      const r = await api('discount', { code }); promo = { code, percent: r.percent };
      toast(`Скидка ${r.percent}% применена`); render();
      if ($('#shade').classList.contains('open') && shownSheet) open_('product', shownSheet);
    }
    else if (d.act === 'nopromo') {
      promo = null; render(); if ($('#shade').classList.contains('open') && shownSheet) open_('product', shownSheet);
    }
    else if (d.act === 'redeem') { const r = await api('promo', { code: $('#bonus').value }); close_(); render(); toast(`Начислено ${money(r.bonus)}`); }
    else if (d.add) { cart.push(+d.add); store.set('cart', cart); close_(); badge(); toast('Добавлено в корзину'); }
    else if (d.product) {
      qty = 1; open_('product', +d.product);
      store.set('seen', [+d.product, ...store.get('seen', []).filter(i => i !== +d.product)].slice(0, 8));
    }
    else if (d.order) { rating = 5; open_('order', +d.order); }
    else if (d.cat) {
      close_(); cat = /^\d+$/.test(d.cat) ? +d.cat : d.cat; sub_ = 0; query = ''; page = 'catalog'; shown = null; render(); scrollTo(0, 0);
    }
    else if (d.sub) { sub_ = +d.sub; render(); }
    else if (d.remove) { cart = cart.filter(prod); cart.splice(+d.remove, 1); store.set('cart', cart); render(); }
    else if (d.topup) { top_.amount = Math.max(+d.topup, 50); open_('topup'); }
    else if (d.buy) {
      const p = prod(+d.buy), info = $('#info')?.value.trim() || '';
      if (p.kind === 'manual' && !info) throw Error('Заполните: ' + (p.ask || 'данные для заказа'));
      const b = await purchase(Array(p.kind === 'code' ? Math.min(qty, p.stock) : 1).fill(p.id), info); if (b) { go('orders'); open_('order', b[0].id); } }
    else if (d.wait) { await api('wait', { id: +d.wait }); open_('product', +d.wait); }
    else if (d.amount) { top_.amount = +d.amount; open_('topup'); }
    else if (d.method) { top_.method = d.method; open_('topup'); }
    else if (d.copy) await copy(S.orders.find(o => o.id === +d.copy).content);
    else if (d.star) { rating = +d.star; el.parentNode.querySelectorAll('button').forEach((b, i) => b.classList.toggle('on', i < rating)); }
    else if (d.review) {
      const reviewButton = el; reviewButton.disabled = true; reviewButton.textContent = lang()==='en'?'Sending…':'Отправляем…';
      await api('review', { order: +d.review, stars: rating, text: $('#review')?.value || '' });
      await api('state'); close_(); render(); toast(lang()==='en'?'Thanks for your review!':'Спасибо за отзыв!');
    }
    else if (d.set) {
      if (d.set === 'currency') await api('currency', { currency: d.val });
      else store.set(d.set, d.set === 'look' || d.set === 'lang' ? d.val : d.val === '1');
      document.documentElement.dataset.theme = store.get('look', 'light');
      document.documentElement.lang = lang();
      render(); open_('settings');
    }
    else if (d.act === 'close') close_();
    else if (d.act === 'sort') { sort = { pop: 'cheap', cheap: 'rich', rich: 'pop' }[sort]; render(); }
    else if (d.act === 'checkout') { if (await purchase(cart.filter(prod))) { cart = []; store.set('cart', cart); go('orders'); } }
    else if (d.act === 'pay') {
      if (!S.methods.find(m => m.id === top_.method).ready) toast('Этот способ оплаты скоро будет 🚧');
      else {
        const { url, stars } = (await api('topup', top_)).payment;
        close_(); render();
        if (stars) tg?.openInvoice(url, s => { if (s === 'paid') { toast('Оплачено, зачисляем…'); setTimeout(() => api('state').then(render), 2000); } });
        else if (url.startsWith('https://t.me/')) tg?.openTelegramLink(url); else tg?.openLink(url);
      }
    }
    else if (d.act === 'send') { await api('support', { text: $('#msg').value }); open_('support'); }
    else if (d.act === 'operator') tg?.openTelegramLink('https://t.me/' + S.support_username);
    else if (d.act === 'copylink') await copy(S.ref.link);
    else if (d.act === 'share') tg?.openTelegramLink('https://t.me/share/url?url=' + encodeURIComponent(S.ref.link));
    else if (d.act === 'apikey') { const r = await api('apikey'); $('#key').innerHTML = `<pre>${esc(r.api_key)}</pre><p class="mute">Никому не передавайте ключ.</p>`; }
    else if (d.act === 'admin') { await loadAdmin(); close_(); page = 'admin'; shown = null; tabs(); await window.Admin.open(); }
  } catch (err) { toast(err.message); }
  finally { busy = false; }
});
document.addEventListener('input', e => {
  if (e.target.id === 'q') {
    query = e.target.value; clearTimeout(go.t);
    go.t = setTimeout(() => {
      if (page !== 'home') return;
      cat = 'Все'; $('#found').innerHTML = query ? list() : ''; $('#homebody').hidden = !!query;
    }, 120);
  }
  if (e.target.id === 'amount') {
    top_.amount = parseInt(e.target.value) || 0;
    $('#total').textContent = total(S.methods.find(x => x.id === top_.method));
  }
});
// после оплаты пользователь возвращается в приложение: обновляем баланс
document.addEventListener('visibilitychange', () => {
  if (!document.hidden && S && page !== 'admin') api('state').then(render).catch(() => {});
});

document.documentElement.dataset.theme = store.get('look', 'light');
document.documentElement.lang = lang();
document.querySelectorAll('nav button').forEach(b => b.insertAdjacentHTML('afterbegin', icon(b.dataset.go)));
$('#wallet').innerHTML = icon('wallet');
// шторку можно закрыть свайпом вниз за заголовок
let startY = null;
$('#sheet').addEventListener('touchstart', e => { startY = e.target.closest('.head') ? e.touches[0].clientY : null; }, { passive: true });
$('#sheet').addEventListener('touchend', e => { if (startY !== null && e.changedTouches[0].clientY - startY > 70) close_(); }, { passive: true });

api('state').then(render)
  .catch(e => $('#view').innerHTML = empty('Не получилось открыть', esc(e.message)));
