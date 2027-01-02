/* Админ-панель. Загружается только по нажатию кнопки; права проверяет сервер. */
window.Admin = (() => {
  let tab = 'dashboard', data = {}, q = '', current;
  const TABS = [['dashboard', 'Сводка'], ['news', 'Новости'], ['products', 'Товары'], ['categories', 'Разделы'], ['orders', 'Заказы'], ['users', 'Клиенты'],
    ['payments', 'Платежи'], ['promos', 'Промокоды'], ['threads', 'Чаты'], ['reviews', 'Отзывы'], ['log', 'Журнал'], ['broadcast', 'Рассылка'], ['settings', 'Настройки']];
  const KINDS = { code: 'Коды со склада', link: 'Ссылка или текст', file: 'Файл', manual: 'Выполняю вручную' };
  const call = (action, body) => request('admin/' + action, body);
  const rub = n => n.toLocaleString('ru-RU') + ' ₽';
  const btn = (action, text, extra = '', cls = '') => `<button class="btn ${cls}" data-admin="${action}" ${extra}>${text}</button>`;
  const line = (action, id, title, sub, right = '') => `<button class="item" data-admin="${action}" data-id="${id}"><span class="grow">${title}<small>${sub}</small></span><b>${right}</b></button>`;
  const field = (id, label, value = '', attr = '') => `<label for="${id}">${label}</label><input class="field" id="${id}" value="${esc(value)}" ${attr}>`;
  const area = (id, label, value = '') => `<label for="${id}">${label}</label><textarea class="field" id="${id}">${esc(value)}</textarea>`;
  const check = (id, label, on) => `<label class="check"><input type="checkbox" id="${id}" ${on ? 'checked' : ''}>${label}</label>`;
  const val = id => $('#' + id).value;
  const on = id => $('#' + id).checked;
  const search = hint => `<input class="field" id="aq" placeholder="${hint}" value="${esc(q)}">${btn('search', 'Найти', '', 'ghost')}`;

  const ICON_NAMES = { box: 'Коробка', game: 'Геймпад', ai: 'Чип', spark: 'Искра', coin: 'Монета', gift: 'Подарок', code: 'Код', star: 'Звезда', card: 'Карта', shield: 'Щит', play: 'Плей', tool: 'Ключ', service: 'Сервис', chat: 'Чат', controller: 'Контроллер' };
  const select = (id, label, options, value) => `<label for="${id}">${label}</label><select class="field" id="${id}">${options.map(([v, t]) => `<option value="${v}" ${String(v) === String(value) ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select>`;
  const picture = (id, color) => `<label>Обложка</label><div class="cover upload" id="preview" style="--c:${color}">${id ? img(id) : icon('box')}</div>
    <input type="hidden" id="image_id" value="${id || 0}"><input class="field" type="file" id="picture" accept="image/*" aria-label="Загрузить обложку">${id ? btn('noPicture', 'Убрать обложку', '', 'ghost') : ''}<div class="mt"></div>`;
  const treeRow = c => `<div class="tree ${c.parent_id ? 'child' : ''}"><button class="item" data-admin="editCat" data-id="${c.id}">${sq(c)}<span class="grow"><b>${esc(lang()==='en' && c.name_en ? c.name_en : c.name)}</b><small>Товаров: ${c.n}</small></span></button>
    <button class="mini" data-admin="moveCat" data-id="${c.id}" data-dir="-1" aria-label="Выше">↑</button><button class="mini" data-admin="moveCat" data-id="${c.id}" data-dir="1" aria-label="Ниже">↓</button>
    ${c.parent_id ? '' : `<button class="mini" data-admin="editCat" data-id="0" data-parent="${c.id}" aria-label="Добавить подраздел">＋</button>`}</div>`;
  let cats = [];
  // «Раздел → подраздел» одним списком
  const catOptions = () => cats.filter(c => !c.parent_id).flatMap(c => [[c.id, lang()==='en' && c.name_en ? c.name_en : c.name], ...cats.filter(s => s.parent_id === c.id).map(s => [s.id, '— ' + (lang()==='en' && s.name_en ? s.name_en : s.name)])]);

  const views = {
    dashboard() {
      const max = Math.max(1, ...data.days.map(d => d.sum));
      return `<div class="stats">${[['Выручка', rub(data.revenue)], ['Заказы', data.orders], ['Клиенты', data.users], ['На балансах', rub(data.balances)]]
        .map(([k, v]) => `<div class="card"><span class="mute">${k}</span><b>${v}</b></div>`).join('')}</div>
        <h2>Продажи за 7 дней</h2><div class="card bars">${data.days.map(d => `<div>${d.sum || ''}<i style="height:${d.sum / max * 80}%"></i>${new Date(d.t * 1000).getUTCDate()}</div>`).join('')}</div>
        ${data.pending ? btn('tab', `Выполнить заказы: ${data.pending}`, 'data-id="orders"') : ''}
        ${data.unanswered ? btn('tab', `Ждут ответа: ${data.unanswered}`, 'data-id="threads"') : ''}
        ${data.low.length ? '<h2>Заканчиваются</h2>' + data.low.map(p => line('stockOpen', p.id, esc(p.title), esc(p.subtitle), `${p.stock} шт.`)).join('') : ''}`;
    },
    news: () => btn('newNews', '＋ Создать новость') + (data.items.map(n => line('editNews', n.id, `<b>${esc(n.title)}</b>`, `${esc(n.body).slice(0,90)}${n.active ? '' : ' · скрыта'}`, n.active ? '●' : '○')).join('') || '<p class="mute">Новостей пока нет</p>'),
    products: () => btn('edit', '＋ Новый товар', 'data-id="0"') + data.items.map(p => line('edit', p.id,
      `${p.pinned ? '📌 ' : ''}<b>${esc(lang()==='en' && p.title_en ? p.title_en : p.title)}</b>`, `${esc(lang()==='en' && cats.find(c=>c.id===p.category_id)?.name_en ? cats.find(c=>c.id===p.category_id).name_en : p.category)} · ${p.kind === 'code' ? 'склад ' + p.stock : KINDS[p.kind]}${p.active ? '' : ' · скрыт'}`, rub(p.price))).join(''),
    orders: () => search('№ заказа или ID клиента') + data.items.map(o => line('order', o.id, `№${o.id} ${esc(lang()==='en' && o.title_en ? o.title_en : o.title)}`,
      `${esc(o.name)} · ${date(o.created)}${o.refunded ? ' · возврат' : o.status === 'pending' ? ' · 🕐 ждёт выполнения' : ''}`, rub(o.price))).join(''),
    users: () => search('Имя или ID') + data.items.map(u => line('user', u.id, esc(u.name || 'Без имени'),
      `${u.id}${u.username ? ' · @' + esc(u.username) : ''}${u.banned ? ' · 🚫 заблокирован' : ''}`, rub(u.balance))).join(''),
    payments: () => data.items.map(p => line('payment', p.id, `№${p.id} · ${esc(p.method)}`, `${p.user_id} · ${date(p.created)} · ${{ new: 'ожидает', paid: 'оплачен', failed: 'ошибка', refunded: 'возвращён' }[p.status]}`, p.method === 'stars' ? p.total + ' ⭐' : rub(p.total))).join('') || '<p class="mute">Платежей пока нет</p>',
    threads: () => data.items.map(t => line('thread', t.user_id, `${t.from_admin ? '' : '🔴 '}${esc(t.name || t.user_id)}`, esc(t.text.slice(0, 60)))).join('') || '<p class="mute">Обращений пока нет</p>',
    promos: () => btn('newPromo', '＋ Новый промокод') + (data.items.map(p => line('promo', esc(p.code), `<b>${esc(p.code)}</b>`,
      `${p.kind === 'bonus' ? 'бонус ' + rub(p.value) : 'скидка ' + p.value + '%'} · использован ${p.used}/${p.max_uses}${p.expires ? ' · до ' + date(p.expires) : ''}`,
      p.active ? '✅' : '⏸')).join('') || '<p class="mute">Промокодов пока нет</p>'),
    reviews: () => data.items.map(r => line('review', r.order_id, `${'★'.repeat(r.stars)} ${esc(r.title)}`, esc(r.text || 'без текста'))).join('') || '<p class="mute">Отзывов нет</p>',
    log: () => data.items.map(l => `<div class="item"><span class="grow">${esc(l.reason || 'без причины')}<small>клиент ${l.user_id} · админ ${l.admin_id} · ${date(l.created)}</small></span><b>${rub(l.amount)}</b></div>`).join('') || '<p class="mute">Изменений баланса не было</p>',
    categories: () => btn('editCat', '＋ Новый раздел', 'data-id="0" data-parent="0"') + '<div class="mt"></div>' + (data.items.filter(c => !c.parent_id).map(c =>
      treeRow(c) + data.items.filter(s => s.parent_id === c.id).map(treeRow).join('')).join('') || '<p class="mute">Разделов пока нет</p>'),
    broadcast: () => `${area('text', 'Сообщение всем клиентам')}${btn('broadcast', 'Отправить всем')}`,
    settings: () => `<h2>Бот</h2>${field('shop_name', 'Название магазина', data.shop_name)}${area('welcome', 'Приветствие под баннером (RU)', data.welcome)}${area('welcome_en', 'Bot welcome text (EN)', data.welcome_en || '')}
      ${field('btn_app', 'Кнопка приложения', data.btn_app)}<div class="two"><div>${field('btn_about', 'Кнопка «О нас»', data.btn_about)}</div><div>${field('btn_support', 'Кнопка поддержки', data.btn_support)}</div></div>
      ${field('channel_url', 'Ссылка на канал (кнопка в меню)', data.channel_url, 'placeholder="https://t.me/..."')}
      <label for="banner">Баннер ${data.banner_id ? '(свой)' : '(стандартный)'}</label><input class="field" id="banner" type="file" accept="image/*">
      ${data.banner_id ? btn('resetBanner', 'Вернуть стандартный баннер', '', 'ghost') : ''}
      <h2>Приложение</h2>${field('accent', 'Основной цвет', data.accent, 'type="color"')}
      <h2>Уведомления</h2>${check('notify_sales', 'О каждой продаже', data.notify_sales)}${check('notify_payments', 'О пополнениях', data.notify_payments)}
      ${field('low_stock', 'Предупреждать, когда на складе осталось', data.low_stock, 'inputmode="numeric"')}
      <h2>Резервная копия</h2><p class="mute">Приходит в Telegram каждые 12 часов. Чтобы восстановить, отправьте файл боту с подписью /restore.</p>${btn('backup', 'Отправить копию сейчас', '', 'ghost mt')}
      <h2>Тексты и деньги</h2>${field('stars_rate', 'Сколько ₽ стоит 1 Star', data.stars_rate, 'inputmode="decimal"')}${area('announce', 'Объявление на главной (RU, пусто = скрыто)', data.announce)}${area('announce_en', 'Home announcement (EN)', data.announce_en || '')}${area('about', 'Текст «О нас» (RU)', data.about)}${area('about_en', 'About text (EN)', data.about_en || '')}
      ${field('support_username', 'Юзернейм оператора без @', data.support_username)}
      <h2>Социальные сети в профиле</h2>${field('social_tiktok', 'Ссылка TikTok', data.social_tiktok || '', 'placeholder=\"https://www.tiktok.com/@...\"')}${field('social_instagram', 'Ссылка Instagram', data.social_instagram || '', 'placeholder=\"https://instagram.com/...\"')}${field('social_telegram', 'Ссылка Telegram', data.social_telegram || '', 'placeholder=\"https://t.me/...\"')}${field('social_whatsapp', 'Ссылка WhatsApp', data.social_whatsapp || '', 'placeholder=\"https://wa.me/...\"')}
      <div>${field('usd_rate', 'Курс $, ₽', data.usd_rate, 'inputmode=\"decimal\"')}</div>
      ${check('maintenance', 'Технические работы (покупки закрыты)', data.maintenance)}
      <h2>Способы оплаты</h2>${data.methods.map(m => `<div class="card">${check('on_' + m.id, `<b>${esc(m.name)}</b> <span class="badge">${m.ready ? 'работает' : !m.enabled ? 'выключен' : 'нет ключей API'}</span>`, m.enabled)}
        <div class="two"><div>${field('fee_' + m.id, 'Комиссия, %', m.fee, 'inputmode="decimal"')}</div><div>${field('min_' + m.id, 'Минимум, ₽', m.min, 'inputmode="numeric"')}</div></div></div>`).join('')}
      ${btn('saveSettings', 'Сохранить')}`,
  };

  function render() {
    $('#view').innerHTML = (`<div class="set"><h1>Админ-панель</h1><button class="pill" data-go="profile">Выйти</button></div>
      <div class="chips">${TABS.map(([k, t]) => `<button class="chip ${k === tab ? 'on' : ''}" data-admin="tab" data-id="${k}">${t}</button>`).join('')}</div>
      <div class="mt">${views[tab]()}</div>`);
    $('.chips .on')?.scrollIntoView({ block: 'nearest', inline: 'center' });
  }
  async function open(name = tab) {
    if (name !== tab) q = '';
    const next = name === 'broadcast' ? {} : await call(name, { q });
    tab = name; data = next;
    if (page === 'admin') render();
  }

  function productForm(p) {
    const icons = Object.keys(ICON_NAMES);
    openSheet(p.id ? 'Товар №' + p.id : 'Новый товар', `${field('title', 'Название (RU)', p.title)}${field('title_en', 'Product name (EN)', p.title_en || '')}${field('subtitle', 'Подзаголовок (RU)', p.subtitle)}${field('subtitle_en', 'Subtitle (EN)', p.subtitle_en || '')}
      ${cats.length ? select('category_id', 'Раздел', catOptions(), p.category_id) : '<p class="notice">Сначала создайте раздел на вкладке «Разделы».</p><input type="hidden" id="category_id" value="0">'}
      ${picture(p.image_id, p.color)}
      <div class="two"><div>${field('price', 'Цена, ₽', p.price, 'inputmode="numeric"')}</div><div>${field('old_price', 'Старая цена (скидка)', p.old_price || '', 'inputmode="numeric"')}</div></div>
      <label for="kind">Тип товара</label><select class="field" id="kind">${Object.entries(KINDS).map(([k, t]) => `<option value="${k}" ${k === p.kind ? 'selected' : ''}>${t}</option>`).join('')}</select>
      ${p.kind === 'file' ? `<p class="notice">${p.content ? '✅ Файл прикреплён. Чтобы заменить,' : 'Файла пока нет. Просто'} отправьте файл боту и выберите этот товар.</p><input type="hidden" id="content" value="${esc(p.content)}">`
        : area('content', 'Ссылка или текст (для типа «Ссылка или текст»)', p.content)}
      ${field('ask', 'Что спросить у клиента (RU, для ручных)', p.ask, 'placeholder="Например: ID игрока"')}${field('ask_en', 'Customer prompt (EN)', p.ask_en || '')}
      ${area('description', 'Описание (RU)', p.description)}${area('description_en', 'Description (EN)', p.description_en || '')}${field('warranty', 'Гарантия (RU)', p.warranty)}${field('warranty_en', 'Warranty (EN)', p.warranty_en || '')}
      <div class="two"><div><label for="icon">Значок</label><select class="field" id="icon">${icons.map(i => `<option value="${i}" ${i === p.icon ? 'selected' : ''}>${ICON_NAMES[i]}</option>`).join('')}</select></div>
      <div>${field('color', 'Цвет', p.color, 'type="color"')}</div></div>
      ${check('active', 'Показывать в магазине', p.active)}${check('pinned', 'Закрепить наверху («Хит»)', p.pinned)}
      ${btn('save', 'Сохранить', `data-id="${p.id}"`)}
      ${p.id && p.kind === 'code' ? btn('stockOpen', `Склад: ${p.stock} шт.`, `data-id="${p.id}"`, 'ghost mt') : ''}${p.id ? btn('remove', 'Удалить товар', `data-id="${p.id}"`, 'danger mt') : ''}`);
  }
  async function stockSheet(id) {
    const { items } = await call('stock', { id });
    openSheet('Склад', `${area('codes', 'Новые коды, по одному в строке')}${btn('addStock', 'Загрузить', `data-id="${id}"`)}
      <h2>В наличии: ${items.length}${items.length === 200 ? '+' : ''}</h2>${items.map(s => `<div class="item"><span class="grow">${esc(s.content)}</span><button data-admin="delStock" data-id="${s.id}" data-product-id="${id}" aria-label="Удалить">${icon('close')}</button></div>`).join('')}`);
  }
  async function chat(id) {
    const { items } = await call('thread', { id });
    openSheet('Чат с ' + id, `${items.map(m => `<div class="msg ${m.from_admin ? 'me' : ''}">${esc(m.text)}</div>`).join('')}
      <textarea class="field mt" id="answer" placeholder="Ответ"></textarea>${btn('reply', 'Отправить', `data-id="${id}"`)}`);
  }
  const done = async text => { close_(); await open(); toast(text); };

  // сжимаем картинку прямо на телефоне перед отправкой
  async function shrink(file, width) {
    const bmp = await createImageBitmap(file), k = Math.min(1, width / bmp.width);
    const c = document.createElement('canvas');
    c.width = Math.round(bmp.width * k); c.height = Math.round(bmp.height * k);
    const x = c.getContext('2d');
    x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height);
    x.drawImage(bmp, 0, 0, c.width, c.height);
    let quality = .85, url = c.toDataURL('image/jpeg', quality);
    while (url.length > 180000 && quality > .25) url = c.toDataURL('image/jpeg', quality -= .1);
    return url.split(',')[1];
  }
  document.addEventListener('change', async e => {
    const { id, files } = e.target;
    if (!['banner', 'picture', 'news_file'].includes(id) || !files[0]) return;
    try {
      if (id === 'news_file') {
        const r = await call('upload_image', { image: await shrink(files[0], 900) });
        $('#news_image').value = '/img/' + r.id; toast('Картинка загружена, нажмите «Сохранить»');
      } else if (id === 'banner') { await call('banner', { image: await shrink(files[0], 1000) }); await open(); toast('Баннер обновлён'); }
      else {
        const r = await call('upload_image', { image: await shrink(files[0], 720) });
        $('#image_id').value = r.id; $('#preview').innerHTML = img(r.id); toast('Обложка загружена, нажмите «Сохранить»');
      }
    } catch (err) { toast(err.message || 'Не получилось открыть картинку'); }
  });

  const newsTools = target => `<div class="chips">${[['**', 'Жирный'], ['__', 'Курсив'], ['link', 'Ссылка'], ['list', 'Список']].map(([m, t]) => `<button class="chip" data-admin="format" data-mark="${m}" data-target="${target}">${t}</button>`).join('')}</div>`;
  const newsExtra = () => `<label for="news_file">Или загрузить картинку с телефона</label><input class="field" type="file" id="news_file" accept="image/*">`;

  const actions = {
    format(d) {
      const el = $('#' + d.target), a = el.selectionStart, b = el.selectionEnd, sel = el.value.slice(a, b) || 'text';
      const put = d.mark === 'link' ? `[${sel}](https://)` : d.mark === 'list' ? sel.split('\n').map(x => '- ' + x).join('\n') : d.mark + sel + d.mark;
      el.setRangeText(put, a, b, 'end'); el.focus();
    },
    newNews() {
      openSheet('Новая новость', `${field('news_title', 'Заголовок (RU)', '')}${area('news_body', 'Текст новости (RU)')}${newsTools('news_body')}${field('news_title_en', 'Title (EN)', '')}${area('news_body_en', 'News text (EN)')}${newsTools('news_body_en')}${field('news_image', 'URL изображения (https://)', '')}${newsExtra()}${field('news_link', 'Ссылка кнопки (HTTPS)', '')}${field('news_cta', 'Текст кнопки (RU)', 'Подробнее')}${field('news_cta_en', 'Button text (EN)', 'Learn more')}${field('news_sort', 'Позиция в ленте (больше = выше)', '0', 'type=\"number\"')}${check('news_active', 'Показывать на главной', true)}${check('news_notify', 'Отправить всем в бот', false)}${btn('saveNews', 'Опубликовать')}`);
    },
    editNews(d) {
      const n = data.items.find(x => x.id === +d.id);
      openSheet('Редактировать новость', `${field('news_title', 'Заголовок (RU)', n.title)}${area('news_body', 'Текст новости (RU)', n.body)}${newsTools('news_body')}${field('news_title_en', 'Title (EN)', n.title_en)}${area('news_body_en', 'News text (EN)', n.body_en)}${newsTools('news_body_en')}${field('news_image', 'URL изображения (https://)', n.image_url)}${newsExtra()}${field('news_link', 'Ссылка кнопки (HTTPS)', n.link_url)}${field('news_cta', 'Текст кнопки (RU)', n.cta_text || 'Подробнее')}${field('news_cta_en', 'Button text (EN)', n.cta_text_en || 'Learn more')}${field('news_sort', 'Позиция в ленте (больше = выше)', n.sort || 0, 'type=\"number\"')}${check('news_active', 'Показывать на главной', !!n.active)}${check('news_notify', 'Отправить всем в бот', false)}${btn('saveNews', 'Сохранить', `data-id="${n.id}"`)}${btn('deleteNews', 'Удалить новость', `data-id="${n.id}"`, 'danger mt')}`);
    },
    async saveNews(d) {
      await call('save_news', { id: +d.id || null, title: val('news_title'), body: val('news_body'), title_en: val('news_title_en'), body_en: val('news_body_en'), image_url: val('news_image'), link_url: val('news_link'), cta_text: val('news_cta'), cta_text_en: val('news_cta_en'), sort: +val('news_sort'), active: on('news_active'), notify: on('news_notify') });
      await api('state'); await done('Новость сохранена');
    },
    async deleteNews(d) {
      if (confirm('Удалить новость?')) { await call('delete_news', { id: +d.id }); await api('state'); await done('Новость удалена'); }
    },
    async resetBanner() { await call('banner', {}); await open(); toast('Стандартный баннер'); },
    async backup() { await call('backup_now'); toast('Копия отправлена в чат с ботом'); },
    editCat(d) {
      const c = data.items.find(x => x.id === +d.id) || { id: 0, name: '', parent_id: +d.parent || 0, icon: 'box', color: '#5b8def', image_id: 0 };
      openSheet(c.id ? 'Раздел «' + esc(c.name) + '»' : c.parent_id ? 'Новый подраздел' : 'Новый раздел', `${field('cat_name', 'Название (RU)', c.name)}${field('cat_name_en', 'Category name (EN)', c.name_en || '')}
        ${select('parent_id', 'Где находится', [[0, 'Основной раздел'], ...data.items.filter(x => !x.parent_id && x.id !== c.id).map(x => [x.id, 'Внутри «' + x.name + '»'])], c.parent_id)}
        ${picture(c.image_id, c.color)}<div class="two"><div>${select('icon', 'Значок без обложки', Object.entries(ICON_NAMES), c.icon)}</div><div>${field('color', 'Цвет', c.color, 'type="color"')}</div></div>
        ${btn('saveCat', 'Сохранить', `data-id="${c.id}"`)}${c.id ? btn('deleteCat', 'Удалить раздел', `data-id="${c.id}"`, 'danger mt') : ''}`);
    },
    async saveCat(d) {
      await call('save_category', { id: +d.id, name: val('cat_name'), name_en: val('cat_name_en'), parent_id: +val('parent_id'), icon: val('icon'), color: val('color'), image_id: +val('image_id') });
      await api('state'); await done('Сохранено');
    },
    async deleteCat(d) { if (confirm('Удалить раздел?')) { await call('delete_category', { id: +d.id }); await api('state'); await done('Удалено'); } },
    async moveCat(d) { await call('move_category', { id: +d.id, dir: +d.dir }); await api('state'); await open(); },
    noPicture() { $('#image_id').value = 0; $('#preview').innerHTML = icon('box'); },
    newPromo() {
      openSheet('Новый промокод', `${field('code', 'Код', '', 'placeholder="NEWYEAR"')}<label for="kind">Тип</label><select class="field" id="kind"><option value="percent">Скидка в %</option><option value="bonus">Бонус на баланс, ₽</option></select>
        ${field('value', 'Размер', '', 'inputmode="numeric"')}${field('max_uses', 'Сколько клиентов могут использовать', 100, 'inputmode="numeric"')}${field('days', 'Срок в днях (0 — без срока)', 0, 'inputmode="numeric"')}${btn('savePromo', 'Создать')}`);
    },
    async savePromo() {
      await call('save_promo', { code: val('code'), kind: val('kind'), value: val('value'), max_uses: val('max_uses'), days: val('days') });
      await done('Промокод создан');
    },
    async promo(d) { if (confirm('Включить / выключить промокод?')) { await call('toggle_promo', { code: d.id }); await open(); } },
    async review(d) { if (confirm('Удалить отзыв?')) { await call('delete_review', { id: +d.id }); await open(); } },
    async refundStars(d) { if (confirm('Вернуть Stars клиенту?')) { await call('refund_stars', { id: +d.id }); await done('Stars возвращены'); } },
    tab: d => open(d.id),
    search: () => { q = val('aq'); return open(); },
    async edit(d) {
      if (tab !== 'products') await open('products');
      cats = (await call('categories')).items;
      productForm(data.items.find(p => p.id === +d.id) || { id: 0, kind: 'code', content: '', ask: '', color: '#7b5cff', icon: 'box', active: 1, warranty: 'Гарантия 24 часа', category_id: cats[0]?.id, image_id: 0 });
    },
    async save(d) {
      const body = { id: +d.id || null, icon: val('icon'), active: on('active'), pinned: on('pinned') };
      for (const k of ['title', 'title_en', 'subtitle', 'subtitle_en', 'category_id', 'image_id', 'price', 'old_price', 'description', 'description_en', 'warranty', 'warranty_en', 'ask_en', 'color', 'kind', 'content', 'ask']) body[k] = val(k);
      const { id } = await call('save_product', body);
      await done('Сохранено');
      if (!+d.id && body.kind === 'code') await stockSheet(id);
      if (!+d.id && body.kind === 'file') productForm(data.items.find(p => p.id === id));
    },
    async remove(d) { if (confirm('Удалить товар и непроданные коды?')) { await call('delete_product', { id: +d.id }); await done('Удалено'); } },
    stockOpen: d => stockSheet(+d.id),
    async addStock(d) {
      const { added } = await call('add_stock', { id: +d.id, codes: val('codes') });
      await open(); await stockSheet(+d.id); toast('Добавлено: ' + added);
    },
    async delStock(d) { await call('delete_stock', { id: +d.id }); await open(); await stockSheet(+d.productId); },
    order(d) {
      const o = data.items.find(x => x.id === +d.id);
      openSheet('Заказ №' + o.id, `<p>${esc(lang()==='en' && o.title_en ? o.title_en : o.title)} · ${rub(o.price)}<br><span class="mute">${esc(o.name)} · ${o.user_id}</span></p>${o.info ? `<p class="notice">Данные клиента: ${esc(o.info)}</p>` : ''}
        ${o.status === 'pending' && !o.refunded ? area('result', 'Сообщение клиенту о выполнении') + btn('complete', 'Выполнено', `data-id="${o.id}"`) : `<pre>${esc(o.kind === 'file' ? 'Файл' : o.content)}</pre>`}
        ${o.refunded ? '<p class="mute">Деньги возвращены</p>' : btn('refund', 'Вернуть деньги на баланс', `data-id="${o.id}"`, 'danger mt')}`);
    },
    async complete(d) { await call('complete_order', { id: +d.id, text: val('result') }); await done('Заказ выполнен'); },
    async refund(d) { if (confirm('Вернуть деньги клиенту?')) { await call('refund', { id: +d.id }); await done('Возвращено'); } },
    user(d) {
      current = data.items.find(x => x.id === +d.id);
      const u = current;
      openSheet(esc(u.name || u.id), `<p class="mute">ID ${u.id}${u.username ? ' · @' + esc(u.username) : ''}</p><h1>${rub(u.balance)}</h1>
        ${field('delta', 'Изменить баланс (минус — списать)', '', 'type="number"')}${field('reason', 'Причина')}${btn('balance', 'Применить')}
        ${btn('thread', 'Написать клиенту', `data-id="${u.id}"`, 'ghost mt')}
        ${btn('ban', u.banned ? 'Разблокировать' : 'Заблокировать', '', u.banned ? 'ghost mt' : 'danger mt')}`);
    },
    async balance() {
      const amount = +val('delta');
      if (!confirm(`Изменить баланс на ${amount} ₽?`)) return;
      await call('balance', { id: current.id, amount, reason: val('reason') }); await done('Баланс изменён');
    },
    async ban() { await call('ban', { id: current.id, banned: !current.banned }); await done('Готово'); },
    payment(d) {
      const p = data.items.find(x => x.id === +d.id);
      openSheet('Платёж №' + p.id, `<p>К оплате ${rub(p.total)}, зачислить ${rub(p.amount)}<br><span class="mute">Клиент ${p.user_id} · ${esc(p.external_id || '')}</span></p>
        ${p.status === 'refunded' ? '<p class="mute">Возвращён</p>' : p.status === 'paid' ? (p.method === 'stars' ? btn('refundStars', 'Вернуть Stars', `data-id="${p.id}"`, 'danger mt') : '<p class="mute">Уже зачислен</p>') : '<p class="mute">Зачисляйте только после проверки, что деньги пришли.</p>' + btn('confirm', 'Зачислить вручную', `data-id="${p.id}"`, 'mt')}`);
    },
    async confirm(d) { if (confirm('Деньги точно пришли?')) { await call('confirm', { id: +d.id }); await done('Зачислено'); } },
    thread: d => chat(+d.id),
    async reply(d) { await call('reply', { id: +d.id, text: val('answer') }); await chat(+d.id); if (tab === 'threads') await open(); },
    async broadcast() {
      if (!confirm('Отправить сообщение всем клиентам?')) return;
      const { count } = await call('broadcast', { text: val('text') });
      $('#text').value = ''; toast('Получателей: ' + count);
    },
    async saveSettings() {
      const body = { maintenance: on('maintenance'), notify_sales: on('notify_sales'), notify_payments: on('notify_payments'), methods: {} };
      for (const k of ['announce', 'announce_en', 'about', 'support_username', 'usd_rate', 'stars_rate', 'low_stock', 'shop_name', 'welcome', 'welcome_en', 'about_en', 'btn_app', 'btn_about', 'btn_support', 'channel_url', 'accent', 'social_tiktok', 'social_instagram', 'social_telegram', 'social_whatsapp']) body[k] = val(k);
      for (const m of data.methods) body.methods[m.id] = { enabled: on('on_' + m.id), fee: val('fee_' + m.id), min: val('min_' + m.id) };
      await call('save_settings', body); await api('state'); await open(); toast('Сохранено');
    },
  };
  return { open, render, click: d => actions[d.admin](d) };
})();
