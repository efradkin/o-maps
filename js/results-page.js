/*
 * Просмотр протоколов события: results.html?id=EVENT_ID[&doc=split-2][&format=sfr].
 *
 * Данные - data/results/<год>/<id>.json (tools/convert_results.py): секции split и res,
 * в каждой - список стартов (дни, забеги). Календари страница не загружает: название
 * и даты есть в самом JSON. doc - что показано: секция и номер старта в ней (с 1).
 *
 * Протокол строит js/results-formats.js: готовый HTML-документ показывается во фрейме
 * и он же скачивается. Ссылки на страницу ставит buildResultsPageLink() (js/utils.js).
 */
(function () {
    'use strict';

    const FORMAT_KEY = 'omapsResultsFormat';
    const AUTH_KEY = 'omapsResultsAuth';    // вход в data/results: {value, time}
    const AUTH_DAYS = 30;
    const SECTIONS = [['split', 'Сплиты'], ['res', 'Результаты']];
    const el = id => document.getElementById(id);
    const params = new URLSearchParams(location.search);
    const id = params.get('id') ?? '';

    let data = null;
    let docs = [];          // [{key: 'split-1', section, start}]
    let doc = null;         // показанный протокол
    let format = 'sfr2';
    let html = '';          // его HTML-документ
    let frameUrl = null;

    function message(text) {
        el('results_message').innerHTML = text;
        el('results_message').hidden = false;
        el('results_frame').hidden = true;
    }

    /* Папка data/results закрыта паролем (Basic Auth, .htaccess на сервере). Логин и пароль
       страница спрашивает сама и помнит в localStorage: окошко браузера их не сохраняет. */
    function readAuth() {
        try {
            const auth = JSON.parse(localStorage.getItem(AUTH_KEY));
            return auth && dateDiff(auth.time, Date.now()) <= AUTH_DAYS ? auth.value : null;
        } catch (e) { return null; }
    }

    function saveAuth(value) {
        try {
            if (value) localStorage.setItem(AUTH_KEY, JSON.stringify({value: value, time: Date.now()}));
            else localStorage.removeItem(AUTH_KEY);
        } catch (e) { /* приватный режим */ }
    }

    // credentials: 'omit' - при ответе 401 браузер не показывает своё окошко входа. Только на
    // сайте: локальному серверу (например, встроенному в IDE) для выдачи файлов может быть нужна cookie.
    // no-cache: браузер сверяет файл с сервером, исправленный протокол виден сразу.
    const fetchProtocol = (url, auth) => fetch(url, {
        cache: 'no-cache', credentials: location.hostname === 'o-maps.spb.ru' ? 'omit' : 'same-origin',
        headers: auth ? {Authorization: 'Basic ' + auth} : {}
    });

    // Форма входа вместо сообщения; возвращает ответ сервера, когда пароль подошёл (или ошибка не 401).
    function askPassword(url, eventLink) {
        message(`<form id="results_login" class="d-flex flex-wrap align-items-center gap-2">
            <span class="w-100">Чтобы открыть протокол, нужны логин и пароль. ${eventLink}</span>
            <input name="username" class="form-control form-control-sm w-auto" placeholder="Логин" aria-label="Логин" autocomplete="username" autocapitalize="none" required>
            <input name="password" type="password" class="form-control form-control-sm w-auto" placeholder="Пароль" aria-label="Пароль" autocomplete="current-password" required>
            <label><input name="remember" type="checkbox" checked> Запомнить на ${AUTH_DAYS} дней</label>
            <button class="btn btn-sm btn-primary">Войти</button>
            <span id="results_login_error" class="text-danger" role="alert"></span>
        </form>`);
        const form = el('results_login');
        const button = form.querySelector('button');
        const error = el('results_login_error');
        form.elements.username.focus();
        return new Promise((resolve, reject) => form.addEventListener('submit', async e => {
            e.preventDefault();
            button.disabled = true;
            error.textContent = '';
            const text = form.elements.username.value.trim() + ':' + form.elements.password.value;
            const auth = btoa(String.fromCharCode(...new TextEncoder().encode(text)));
            try {
                const response = await fetchProtocol(url, auth);
                if (response.status !== 401) {
                    if (response.ok && form.elements.remember.checked) saveAuth(auth);
                    resolve(response);
                    return;
                }
                error.textContent = 'Логин или пароль не подходит.';
            } catch (err) {
                reject(err);
            }
            button.disabled = false;
        }));
    }

    function readFormat() {
        let f = params.get('format');
        try { f = f ?? localStorage.getItem(FORMAT_KEY); } catch (e) { /* приватный режим */ }
        return Object.hasOwn(RESULTS_FORMATS, f ?? '') ? f : 'sfr2';
    }

    const ruDate = iso => iso ? iso.split('-').reverse().join('.') : '';
    const eventName = () => stripTags(data.name ?? id);

    // Файл протокола: последняя часть local (хранилище sync_results.py).
    const fileName = start => String(start.local ?? '').split('/').pop();

    // Подпись старта в списке: «1 августа, Пролог»; одинаковые подписи различает имя файла.
    function startLabel(d) {
        const label = s => [participantsKeyLabel(s.date ?? '?'), s.race].filter(Boolean).join(', ');
        const same = docs.filter(x => x.section === d.section && label(x.start) === label(d.start));
        return label(d.start) + (same.length > 1 ? ' (' + fileName(d.start) + ')' : '');
    }

    /* Откуда протокол: ссылка {href, label, title} или null.
       У orgeo файла с адресом нет (данные трансляции): local = orgeo.ru/<событие>/<день>_<дата>.json -
       ссылка на трансляцию этого дня. У файла, присланного вручную, адреса может не быть. */
    function sourceLink(start) {
        const orgeo = /^orgeo\.ru\/(\d+)\/(\d+)_/.exec(start.local ?? '');
        if (start.source) {
            const d = describeLinkItem(start.source, doc.section);
            const inner = /\.(zip|rar|7z)$/i.test(start.source) ? ', в архиве: ' + fileName(start) : '';
            return {...d, label: 'Исходный файл', title: decodeUrl(start.source) + inner};
        }
        if (orgeo) {
            return {href: `https://orgeo.ru/live/#/${orgeo[1]}/${orgeo[2]}`, label: 'Источник: Orgeo Live', img: 'images/orgeo.webp',
                title: 'Протокол получен из онлайн-результатов Orgeo'};
        }
        return null;
    }

    function decodeUrl(url) {
        try { return decodeURI(url); } catch (e) { return url; }
    }

    function sourceText(start) {
        const orgeo = /^(orgeo\.ru\/\d+)\//.exec(start.local ?? '');
        return start.source ? decodeUrl(start.source) : orgeo ? orgeo[1] : fileName(start);
    }

    // --- фрейм ------------------------------------------------------------------

    // Открытая группа: в SFR-2 - активная кнопка, в старом SFR - последний заголовок
    // группы выше верха окна.
    function currentGroup() {
        const d = el('results_frame').contentDocument;
        const button = d?.querySelector('nav button.active');
        if (button) return button.dataset.group;
        const passed = [...(d?.querySelectorAll('.section:not([hidden]) h2[data-group]') ?? [])].filter(h => h.getBoundingClientRect().top < 80);
        return passed.pop()?.dataset.group;
    }

    function openGroup(name) {
        const d = el('results_frame').contentDocument;
        const target = [...(d?.querySelectorAll('[data-group]') ?? [])].find(x => x.dataset.group === name);
        if (!target || target.closest('[hidden]')) return; // группу скрыл фильтр
        if (target.tagName === 'BUTTON') {
            target.click();
            target.scrollIntoView({block: 'nearest', inline: 'nearest'});
        } else {
            target.scrollIntoView();
        }
    }

    function render() {
        const group = currentGroup();
        const start = doc.start;
        html = RESULTS_FORMATS[format].build({
            name: eventName(), date: ruDate(start.date ?? data.date), race: start.race,
            isSplit: doc.section === 'split', classes: start.classes ?? [], source: sourceText(start)
        });
        // Новый фрейм, а не смена src: иначе кнопка «Назад» перебирала бы протоколы.
        const old = el('results_frame');
        const frame = old.cloneNode(false);
        if (frameUrl) URL.revokeObjectURL(frameUrl);
        frameUrl = URL.createObjectURL(new Blob([html], {type: 'text/html;charset=utf-8'}));
        frame.src = frameUrl;
        frame.hidden = false;
        frame.addEventListener('load', () => {
            if (el('results_filter').value.trim()) applyFilter();
            if (group) openGroup(group);
        });
        old.replaceWith(frame);
        el('results_message').hidden = true;
        renderToolbar();
        const query = new URLSearchParams({id: id, doc: doc.key, format: format});
        history.replaceState(null, '', '?' + query);
    }

    // Фильтр по имени и команде: остаётся при смене протокола и формата.
    function applyFilter() {
        const words = resultsFilterWords(el('results_filter').value);
        const win = el('results_frame').contentWindow;
        const found = RESULTS_FORMATS[format].filter(win, words);
        win.scrollTo(0, 0);
        el('results_found').textContent = !words.length ? '' : !found.rows ? 'не найдено'
            : `${found.rows} ${pluralRu(found.rows, 'строка', 'строки', 'строк')}, ${found.groups} ${pluralRu(found.groups, 'группа', 'группы', 'групп')}`;
    }

    // --- панель -------------------------------------------------------------------

    function renderToolbar() {
        const sections = SECTIONS.filter(([s]) => docs.some(d => d.section === s));
        el('results_sections').innerHTML = sections.map(([s, label]) => sections.length > 1
            ? `<button type="button" class="btn btn-sm ${s === doc.section ? 'btn-success' : 'btn-outline-secondary'}" data-section="${s}" aria-pressed="${s === doc.section}">${label}</button>`
            : `<b>${label}</b>`).join('');

        const list = docs.filter(d => d.section === doc.section);
        const select = el('results_start');
        select.hidden = list.length < 2;
        select.innerHTML = list.map(d =>
            `<option value="${d.key}"${d === doc ? ' selected' : ''}>${htmlEscape(startLabel(d))}</option>`).join('');

        const src = sourceLink(doc.start);
        el('results_source').innerHTML = src ? linkChipHtml(src)
            : `<span class="text-muted" title="У этого файла нет адреса в интернете">Исходный файл: ${htmlEscape(fileName(doc.start))}</span>`;
    }

    // Та же дата и забег в другой секции; нет такого - первый старт секции.
    function switchSection(section) {
        const list = docs.filter(d => d.section === section);
        const {date, race} = doc.start;
        doc = list.find(d => d.start.date === date && d.start.race === race) ??
            list.find(d => d.start.date === date) ?? list[0];
        render();
    }

    function download() {
        const link = document.createElement('a');
        link.href = URL.createObjectURL(new Blob([html], {type: 'text/html;charset=utf-8'}));
        const count = docs.filter(d => d.section === doc.section).length;
        link.download = [id, count > 1 ? doc.key.replace('-', '_') : doc.section, format, 'omaps'].join('_') + '.html';
        document.body.appendChild(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(link.href), 60000);
    }

    function bind() {
        el('results_sections').addEventListener('click', e => {
            const section = e.target.closest('[data-section]')?.dataset.section;
            if (section && section !== doc.section) switchSection(section);
        });
        el('results_start').addEventListener('change', e => {
            doc = docs.find(d => d.key === e.target.value);
            render();
        });
        const select = el('results_format');
        select.innerHTML = Object.entries(RESULTS_FORMATS).map(([key, f]) =>
            `<option value="${key}"${key === format ? ' selected' : ''}>${htmlEscape(f.label)}</option>`).join('');
        select.addEventListener('change', () => {
            format = select.value;
            try { localStorage.setItem(FORMAT_KEY, format); } catch (e) { /* приватный режим */ }
            render();
        });
        let timer = null;
        el('results_filter').addEventListener('input', () => {
            clearTimeout(timer);
            timer = setTimeout(applyFilter, 100); // большой протокол не перерисовывать на каждую букву
        });
        el('results_download').addEventListener('click', download);
        el('results_print').addEventListener('click', () => el('results_frame').contentWindow.print());
    }

    async function start() {
        const year = /_(\d{4})\d{4}(?:_|$)/.exec(id)?.[1];
        if (!/^[\w-]+$/.test(id) || !year) {
            message('В адресе не указан код события: страница открывается как <code>results.html?id=КОД_СОБЫТИЯ</code>.');
            return;
        }
        const eventLink = `<a href="${eventPageUrl(id)}">Страница события</a>`;
        // в протоколах персональные данные: просмотр только в режиме PRTNR, как и ссылки на него
        if (!isPrtnrMode()) {
            message('Просмотр протоколов на O-Maps закрыт. Ссылки на результаты и сплиты есть на странице события. ' + eventLink);
            return;
        }
        try {
            const url = `data/results/${year}/${id}.json`;
            const auth = readAuth();
            let response = await fetchProtocol(url, auth);
            if (response.status === 401) {
                if (auth) saveAuth(null); // пароль на сервере сменили
                response = await askPassword(url, eventLink);
                message('Загрузка…');
            }
            if (response.status === 404) {
                message('Для этого события протоколов на O-Maps пока нет. ' + eventLink);
                return;
            }
            if (!response.ok) throw new Error('HTTP ' + response.status);
            data = await response.json();
        } catch (e) {
            console.error('results.html:', e);
            message('Не удалось загрузить протокол. Попробуйте обновить страницу. ' + eventLink);
            return;
        }
        docs = SECTIONS.flatMap(([section]) => (data[section] ?? []).map((s, i) =>
            ({key: section + '-' + (i + 1), section: section, start: s})));
        if (!docs.length) {
            message('Для этого события протоколов на O-Maps пока нет. ' + eventLink);
            return;
        }
        const dates = [data.date, data.endDate].filter(Boolean).map(ruDate).join(' – ');
        el('results_title').innerHTML =
            `<a href="${eventPageUrl(id)}" title="Страница события">${htmlEscape(eventName())}</a> <small class="text-muted">${dates}</small>`;
        document.title = eventName() + ', ' + dates + ' — сплиты и результаты — O-Maps';
        doc = docs.find(d => d.key === params.get('doc')) ?? docs[0];
        format = readFormat();
        bind();
        el('results_toolbar').hidden = false;
        render();
    }

    start();
})();
