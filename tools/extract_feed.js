/*
 * extract_feed.js — превращает js/calendar-*.js в плоский JSON для Android-приложения.
 *
 * Запускается из build_app_feed.py:  node extract_feed.js <js-dir> <site-url>
 * Результат — JSON в stdout.
 *
 * Логика классификации и подписей повторяет js/utils.js (buildEventType,
 * isMajor, isEventLikeRogaine, isEventOther, buildEventReg, buildEventResults,
 * buildEventReports, buildEventSiteIcons, buildEventPlace, getEventPlace,
 * getGPS, logoList) и renderMapsTable() из js/calendar.js. При изменении этих
 * функций на сайте правьте и здесь — иначе приложение начнёт расходиться с сайтом.
 *
 * Какие файлы календаря и карт читать, берётся из calendar.html (он лежит
 * уровнем выше каталога js/): те же <script src="js/calendar-*.js"> и
 * <script src="js/maps-*.js">, что подключает страница, и тот же список
 * `let oMaps = [...]`. Новый год календаря или новый файл карт добавляются
 * в calendar.html — сюда ничего дописывать не нужно.
 *
 * Предупреждения о подозрительных данных (например, parent, указывающий
 * на несуществующую запись) пишутся в stderr; выгрузка при этом собирается.
 */
'use strict';

const fs = require('fs');
const path = require('path');
const vm = require('vm');

const JS_DIR = process.argv[2] || '.';
const SITE = (process.argv[3] || 'https://o-maps.spb.ru/').replace(/\/?$/, '/');

const O_SITE_PREFIX = 'https://o-site.spb.ru/race.php?id=';
const O_GPS_PREFIX = 'https://viewer.o-gps-center.ru/viewer/event/';
const LIVELOX_PREFIX = 'https://www.livelox.com/Events/Show/';
const RESKEEP_PREFIX = 'https://reskeep.ru/event/get?id=';
const O_STUFF_MAP_PAGE = 'https://maps.o-stuff.net/ru/show_map.php?map=';

const warnings = [];
const warn = msg => warnings.push(msg);

// Поля `me` и `strava` в календаре — личные пометки владельца сайта,
// в выгрузку для приложения они намеренно не попадают.

// ---------------------------------------------------------------- загрузка --

function read(file) {
    return fs.readFileSync(path.join(JS_DIR, file), 'utf8');
}

// `regions` объявлена внутри utils.js, а весь utils.js в Node не загрузить:
// он трогает document/navigator. Вырезаем один литерал по балансу скобок.
function extractLiteral(source, declaration, open = '{', close = '}') {
    const start = source.indexOf(declaration);
    if (start < 0) throw new Error('не найдено объявление: ' + declaration);
    let depth = 0;
    let i = source.indexOf(open, start);
    for (; i < source.length; i++) {
        if (source[i] === open) depth++;
        else if (source[i] === close) {
            depth--;
            if (depth === 0) { i++; break; }
        }
    }
    return source.slice(start, i);
}

/**
 * Текст «О проекте» — тот же, что показывает жёлтая кнопка на сайте.
 * Забираем его из js/welcome.js, а не переписываем в приложение: иначе
 *две копии разойдутся при первой же правке.
 */
function extractWelcome() {
    if (!fs.existsSync(path.join(JS_DIR, 'welcome.js'))) return null;
    const source = read('welcome.js');
    const marker = 'const welcomeDialogContent = `';
    const start = source.indexOf(marker);
    if (start < 0) return null;
    const from = start + marker.length;
    const to = source.indexOf('`', from);
    if (to < 0) return null;
    return source.slice(from, to).trim();
}

// ------------------------------------------------- что подключает calendar.html --

const CALENDAR_HTML = path.join(JS_DIR, '..', 'calendar.html');
if (!fs.existsSync(CALENDAR_HTML)) {
    throw new Error('не найден ' + CALENDAR_HTML + ' — списки файлов календаря и карт берутся из него');
}
const calendarHtml = fs.readFileSync(CALENDAR_HTML, 'utf8');
const pageScripts = [...calendarHtml.matchAll(/<script\s+src="js\/([^"?]+)/g)].map(m => m[1]);

// Файлы календаря — calendar-*.js с массивом событий (calendar-mobile.js и
// прочий код массивов не объявляет). Имя массива берётся из самого файла.
const EVENTS_DECL = /^(?:let|const|var)\s+(\w*[Ee]vents\w*)\s*=\s*\[/m;
const CALENDAR_FILES = [];
const BUCKET_VARS = [];
for (const f of pageScripts.filter(f => /^calendar-.+\.js$/.test(f))) {
    const decl = EVENTS_DECL.exec(read(f));
    if (!decl) continue;
    CALENDAR_FILES.push(f);
    BUCKET_VARS.push(decl[1]);
}
if (!CALENDAR_FILES.length) throw new Error('в calendar.html не нашлось файлов календаря');

const MAP_FILES = pageScripts.filter(f => /^maps-.+\.js$/.test(f));
const oMapsMatch = /let oMaps = \[([\s\S]*?)\];/.exec(calendarHtml);
if (!oMapsMatch) throw new Error('в calendar.html не найден список let oMaps = [...]');

// «местные» старты (галочка «местные» в calendar.js): region записи совпадает
// с REGION_KEY страницы или запись взята из файлов регионального календаря —
// набор LOCAL_EVENTS, который страница собирает из своих массивов (для СПб —
// allYearsEvents и otherEvents). Оба выражения берутся из calendar.html как есть.
const regionKeyMatch = /const REGION_KEY = '([^']+)'/.exec(calendarHtml);
const localEventsMatch = /const LOCAL_EVENTS = (new Set\([\s\S]*?\));/.exec(calendarHtml);
if (!regionKeyMatch || !localEventsMatch) {
    throw new Error('в calendar.html не найдены REGION_KEY и LOCAL_EVENTS — по ним считаются «местные» старты');
}
const allYearsDecl = calendarHtml.includes('const allYearsEvents = [')
    ? extractLiteral(calendarHtml, 'const allYearsEvents = [', '[', ']') + ';\n'
    : '';

let source = extractLiteral(read('utils.js'), 'const regions = {') + ';\n';
source += extractLiteral(read('utils.js'), 'const SERVICES = [', '[', ']') + ';\n';
source += extractLiteral(read('utils.js'), 'function assignPage(') + '\n';
source += extractLiteral(read('utils-common.js'), 'function asList(') + '\n';
source += extractLiteral(read('utils-common.js'), 'function capitalize(') + '\n';
source += extractLiteral(read('utils.js'), 'function buildPrizersText(') + '\n';
source += extractLiteral(read('utils.js'), 'function getEventInfoText(') + '\n';
// Число участников (поля starters / finishers) — подписи и суммы как на сайте.
source += extractLiteral(read('utils-common.js'), 'function isObject(') + '\n';
source += extractLiteral(read('utils.js'), 'const PARTICIPANTS_MONTHS = [', '[', ']') + ';\n';
for (const name of ['participantsKeyLabel', 'hasEventParticipants', 'eventParticipantsRows',
    'sumParticipants', 'describeParticipants']) {
    source += extractLiteral(read('utils.js'), `function ${name}(`) + '\n';
}
source += extractLiteral(read('global-menu.js'), 'const GLOBAL_MENU_ITEMS = [', '[', ']') + ';\n';
for (const f of ['starts.js', 'owners.js', 'planners.js', ...MAP_FILES, ...CALENDAR_FILES]) {
    source += read(f) + '\n;\n';
}
source += allYearsDecl;
source += `;({ getEventInfoText, participantsKeyLabel, eventParticipantsRows, sumParticipants,
    describeParticipants, regions, SERVICES, starts, owners, planners, menu: GLOBAL_MENU_ITEMS,
    oMaps: [${oMapsMatch[1]}],
    localEvents: ${localEventsMatch[1]},
    buckets: {${BUCKET_VARS.join(', ')}} });`;

const loaded = vm.runInContext(source, vm.createContext({}), { filename: 'omaps-data.js' });
const { regions, SERVICES, starts, owners, planners, menu, oMaps, localEvents, buckets } = loaded;
const REGION_KEY = regionKeyMatch[1];

// Все события по id — для parent (место дочерней записи берётся у родителя).
const eventsById = new Map();
for (const list of Object.values(buckets)) {
    for (const evt of list) if (evt && evt.id && !eventsById.has(evt.id)) eventsById.set(evt.id, evt);
}

/**
 * Локальный старт — как isLocal() в js/calendar.js: region совпадает с REGION_KEY
 * страницы, запись из файлов регионального календаря (localEvents) или локален
 * её родитель (parent).
 */
const localCache = new Map();
function isLocal(evt) {
    if (localCache.has(evt)) return localCache.get(evt);
    localCache.set(evt, false);   // защита от зацикленных parent
    let local = evt.region === REGION_KEY || localEvents.has(evt);
    if (!local && evt.parent && evt.parent !== evt.id && eventsById.has(evt.parent)) {
        local = isLocal(eventsById.get(evt.parent));
    }
    localCache.set(evt, local);
    return local;
}

// ------------------------------------------------------------ вспомогалки --

const asArray = v => (v == null ? [] : Array.isArray(v) ? v : [v]);
const isObject = v => v !== null && typeof v === 'object' && !Array.isArray(v);

/**
 * Трансляции события — повторяет getGPS(): gps, а если его нет — o_gps;
 * к ним добавляются Livelox (livelox) и RouteGadget (rg).
 * gps, o_gps и rg — значение или объект { 'подпись': значение }; livelox —
 * номер события или массив номеров. Возвращает пары [подпись, адрес].
 *
 * Собирается тем же объектом, что и на сайте, чтобы порядок совпадал:
 * у объекта JS ключи-числа (rg по дням — '24', '25') идут первыми.
 * Одинаковые подписи сайт различает невидимым символом — здесь он убирается.
 */
function gpsEntries(evt) {
    // Пустые значения отбрасываются, как normalizeGpsValue(); o_gps — номер, адрес,
    // объект { 'подпись': номер } или массив номеров (с октября 2026).
    const hasItem = v => v !== null && v !== undefined && v !== '';
    const normalize = value => {
        if (Array.isArray(value)) {
            const items = value.filter(hasItem);
            return items.length ? items : null;
        }
        if (isObject(value)) {
            const entries = Object.entries(value).filter(([, v]) => hasItem(v));
            return entries.length ? Object.fromEntries(entries) : null;
        }
        return hasItem(value) ? value : null;
    };
    const toOGps = id => (/^https?:\/\//i.test(String(id)) ? String(id) : O_GPS_PREFIX + id);
    let gps = normalize(evt.gps);
    const label = gps !== null ? 'GPS' : 'O-GPS';
    if (gps === null) {
        const oGps = normalize(evt.o_gps);
        if (oGps !== null) {
            gps = isObject(oGps) ? Object.fromEntries(Object.entries(oGps).map(([k, v]) => [k, toOGps(v)]))
                : Array.isArray(oGps) ? oGps.map(toOGps) : toOGps(oGps);
        }
    }
    // Массив — подписи «GPS 1», «GPS 2»… (getGPS() делает так же, когда есть Livelox или rg).
    if (Array.isArray(gps)) {
        gps = gps.length === 1 ? gps[0]
            : Object.fromEntries(gps.map((url, i) => [label + ' ' + (i + 1), url]));
    }

    const extra = {};
    if (evt.livelox != null) {
        const ids = asArray(evt.livelox).filter(hasItem);
        ids.forEach((id, i) => { extra['Livelox' + (ids.length > 1 ? ' ' + (i + 1) : '')] = LIVELOX_PREFIX + id; });
    }
    const rg = evt.rg ? (isObject(evt.rg) ? evt.rg : { 'RouteGadget': evt.rg }) : {};

    if (!Object.keys(extra).length && !Object.keys(rg).length) {
        if (gps === null) return [];
        return isObject(gps) ? Object.entries(gps) : [[label, gps]];
    }
    const result = gps === null ? {} : isObject(gps) ? { ...gps } : { [label]: gps };
    for (const [k, v] of [...Object.entries(extra), ...Object.entries(rg)]) {
        let key = k;
        while (key in result) key += '\u200B';
        result[key] = v;
    }
    return Object.entries(result).map(([k, v]) => [k.replace(/\u200B/g, ''), v]);
}

/** Значок трансляции — повторяет gpsIcon(url, 'o-gps.gif'). */
function gpsIcon(url) {
    if (/livelox\.com/i.test(String(url))) return 'livelox.webp';
    if (/\/rg2\.php|\/rg2\/(index\.php)?#|\/reitti\.cgi/i.test(String(url))) return 'rg2.webp';
    return 'o-gps.gif';
}

/** Сервис ссылки из SERVICES (js/utils.js) — первое совпадение по адресу. */
function findLinkService(url) {
    const u = String(url == null ? '' : url);
    return SERVICES.find(s => s.re.test(u));
}

/** Иконка ссылки на обычную страницу сервиса — повторяет linkSiteImg(); путь от корня сайта. */
function linkSiteImg(url, fallback) {
    const service = findLinkService(url);
    if (service && service.siteImg) return service.siteImg;
    return service && service.img && !service.imgOnlyFor ? service.img : fallback;
}

const typesOf = evt => asArray(evt.type).length ? asArray(evt.type) : ['ORIENT'];
const has = (evt, t) => typesOf(evt).includes(t);

function isRogaine(evt) { return has(evt, 'ROGAINE'); }
function isEventLikeRogaine(evt) { return isRogaine(evt) || has(evt, 'MULTI') || evt.start === 'MB'; }
function isEventOther(evt) {
    return !has(evt, 'ORIENT') && !has(evt, 'VELO') && !has(evt, 'INDOOR') &&
        !has(evt, 'SKI') && !isRogaine(evt);
}

function isMajor(evt) {
    if (evt.major || evt.russialoppet) return true;
    for (const s of asArray(evt.start)) {
        if (starts[s] && starts[s].major) return true;
    }
    return false;
}

/** Ключи фильтра «вид соревнований» из шапки календаря. */
function filterKeys(evt) {
    const keys = [];
    if (has(evt, 'ORIENT') || has(evt, 'INDOOR')) keys.push('ORIENT');
    if (isEventLikeRogaine(evt)) keys.push('ROGAINE');
    if (has(evt, 'SKI')) keys.push('SKI');
    if (has(evt, 'VELO')) keys.push('VELO');
    if (isEventOther(evt)) keys.push('OTHER');
    return keys;
}

/**
 * Раскраска карточки — повторяет классы строки в renderMapsTable():
 * лыжное ориентирование и лыжные гонки получают SKI, лыжный рогейн
 * остаётся рогейном.
 */
function colorClass(evt) {
    if (has(evt, 'ORIENT') || has(evt, 'INDOOR')) return 'ORIENT';
    if (has(evt, 'WATER')) return 'WATER';
    if (isRogaine(evt)) return 'ROGAINE';
    if (has(evt, 'SKI') || has(evt, 'SK_RACE')) return 'SKI';
    return 'OTHER';
}

/** Значок вида спорта рядом с номером — повторяет buildNumber(). */
function badge(evt) {
    if (has(evt, 'SK_RACE')) return '⛷';
    if (has(evt, 'RUN')) return '🏃';
    if (has(evt, 'SKI')) return '❄';
    if (has(evt, 'VELO')) return '🚲';
    if (has(evt, 'WATER')) return '🚣';
    if (has(evt, 'INDOOR')) return '🏠';
    return null;
}

/** Подпись вида соревнований — повторяет buildEventType(). */
function typeLabel(evt) {
    const raw = evt.type;
    if (typeof raw === 'string') {
        switch (raw) {
            case 'RUN': return 'Бег';
            case 'SK_RACE': return 'Лыжная гонка';
            case 'ORIENT': return 'Ориент';
            case 'VELO': return 'Вело';
            case 'ROGAINE': return 'Рогейн';
            case 'MULTI': return 'Мульти';
            case 'TOURISM': return 'Кросс-поход';
            case 'FUN': return 'Интерактив';
            case 'INDOOR': return 'В помещении';
            case 'SPECIAL': return 'Другой';
            case 'TRAIL_O': return 'Трейл-О';
        }
    }
    if (!raw) return 'Ориент';
    if (has(evt, 'CLUB')) return 'Клуб';
    if (has(evt, 'WATER')) return 'Водный рогейн';
    if (has(evt, 'SKI')) return isRogaine(evt) ? 'Лыжный рогейн' : 'Ski-O';
    if (has(evt, 'VELO')) return 'Рогейн';
    if (has(evt, 'SPECIAL')) return 'Другой';
    if (has(evt, 'INDOOR')) return 'В помещении';
    return 'Рогейн, Ориент';
}

/** Первый логотип — повторяет logoList()/logoOne(). */
function logoFile(evt) {
    const out = [];
    const push = l => { if (l && !out.includes(l)) out.push(l); };
    if (evt.russialoppet) push('russialoppet.gif');
    push(evt.logo);
    for (const s of asArray(evt.start)) {
        const st = starts[s];
        if (!st) continue;
        push(st.logo);
        if (st.region && regions[st.region]) push(regions[st.region].logo);
    }
    for (const o of asArray(evt.owner)) {
        if (owners[o]) push(owners[o].logo);
    }
    if (evt.region && regions[evt.region]) push(regions[evt.region].logo);
    return out.length ? out[0] : null;
}

// ---------------------------------------------------------------- ссылки ---

// Иконки берём те же, что на сайте: images/*. Приложение показывает их
// вместо подписей — так в карточку помещается вдвое больше ссылок, а
// несколько ссылок одного вида (частый случай: сплиты, видео, карты)
// перестают выглядеть как повторяющийся текст.
const IMAGES = SITE + 'images/';

// Значки файлов, которые есть в images/ (<ext>-file.png) — FILE_ICON_EXTS в utils.js.
const FILE_ICON_EXTS = ['doc', 'gif', 'jpg', 'ocd', 'pdf', 'png', 'url', 'webp'];

/**
 * Значок файла вида `pdf-file.png` — повторяет downloadIconExt() и
 * extractFileExt(): расширение берётся из последней части адреса без
 * параметров; без точки в ней, как и для расширения без своего значка, — url.
 */
function fileIcon(url) {
    let u = String(url);
    if (u.includes('?')) u = u.replace(/[?&]+([^=&]+)=([^&]*)/gi, '').replace(/\/+$/, '');
    const last = u.slice(u.lastIndexOf('/') + 1);
    const dot = last.lastIndexOf('.');
    let ext = dot < 0 ? 'url' : last.slice(dot + 1);
    ext = ext.substring(0, ext.search(/$|[?#]/)).toLowerCase();
    const icon = { docx: 'doc', jpeg: 'jpg', omap: 'ocd' }[ext] || ext;
    return (FILE_ICON_EXTS.includes(icon) ? icon : 'url') + '-file.png';
}

/** Иконка сервиса регистрации. */
function regIcon(url) {
    if (url.includes('orgeo')) return 'orgeo.webp';
    if (url.includes('o-reg')) return 'oreg.webp';
    if (url.includes('vk.com') || url.includes('vk.ru')) return 'vk.webp';
    if (url.includes('o-time')) return 'otime.webp';
    if (url.includes('multsport')) return 'multsport.webp';
    if (url.includes('sportident')) return 'si.webp';
    if (url.includes('t.me')) return 'telegram.webp';
    return 'url-file.png';
}

/**
 * Иконка сервиса результатов. У O-Site для результатов — значок с «R»
 * (o-site-r.gif, как в SERVICES), обычный o-site.gif — для страниц сайта.
 */
function resIcon(url, split) {
    if (url.includes('orgeo')) return 'orgeo.webp';
    if (split && url.includes('o-site')) return 'o-site-s.gif';
    if (url.includes('o-site')) return 'o-site-r.gif';
    if (url.includes('o-time')) return 'otime.webp';
    if (url.includes('multsport')) return 'multsport.webp';
    if (url.includes('sportident')) return 'si.webp';
    if (url.includes('vk.com') || url.includes('vk.ru')) return 'vk.webp';
    if (url.includes('reskeep')) return 'r-k.gif';
    if (url.includes('t.me')) return 'telegram.webp';
    return fileIcon(url);
}

/** Иконка видеосервиса — повторяет getVideoImg(). */
function videoIcon(url) {
    if (url.includes('vkvideo') || url.includes('vk.com') || url.includes('vk.ru')) return 'vkvideo.gif';
    if (url.includes('rutube')) return 'rutube.webp';
    if (url.includes('youtu')) return 'youtube.webp';
    if (url.includes('yandex')) return 'ya_video.webp';
    return 'video-camera.png';
}

/** Подпись кнопки регистрации — повторяет buildOneEventReg(). */
// Событие orgeo (поле orgeo: номер, псевдоним или массив) — как в js/utils.js.
const ORGEO_EVENT_URL = 'https://orgeo.ru/event/';
const ORGEO_NOT_EVENT = new Set(['organizer', 'index', 'archive', 'create', 'info', 'registration', 'participants']);

function orgeoEventRef(url) {
    const m = String(url ?? '').match(/orgeo\.ru\/event\/(?:info\/|registration\/|participants\/)?([\w-]+)\/?(?:[#?].*)?$/i);
    return m && !ORGEO_NOT_EVENT.has(m[1].toLowerCase()) ? m[1] : null;
}

// Регистрация o-reg (поле o_reg: номер дня или массив) — как в js/utils.js.
const OREG_DAY_URL = 'https://o-reg.spb.ru/?filter[day_id]=';

function oRegDayRef(url) {
    const m = String(url ?? '').match(/(?:^|[/.])o-reg\.spb\.ru\/+(?:entry-list\/?)?\?(?:[^#]*?&)?(?:filter(?:\[|%5B)day_id(?:\]|%5D)|id)=(\d+)(?!\d)/i);
    return m ? m[1] : null;
}

/** Live-трансляции orgeo (поле orgeo_live: true — события из orgeo, число/массив — номера) — повторяет
 *  getEventOrgeoLiveLinks(): без тех, на которые уже ссылаются res или split. */
const ORGEO_LIVE_URL = 'https://orgeo.ru/live/#/';
function orgeoLiveUrls(evt) {
    const v = evt.orgeo_live;
    if (!v) return [];
    const nums = (v === true ? asArray(evt.orgeo) : asArray(v)).map(x => String(x ?? '').trim())
        .filter(x => /^[\w-]+$/.test(x));
    const shown = new Set([...asArray(evt.res), ...asArray(evt.split)]
        .map(u => (String(u ?? '').match(/orgeo\.ru\/live\/#\/([\w-]+)/i) || [])[1]).filter(Boolean));
    return [...new Set(nums)].filter(n => !shown.has(n)).map(n => ORGEO_LIVE_URL + n);
}

/** O-Time (поле o_time — номер) — повторяет eventHasPassed() и getEventOTimeLinks() из js/utils.js.
 *  Будущий и текущий старт — ссылка в регистрации, прошедший — в результатах. Решается
 *  в день сборки выгрузки: старт, прошедший после неё, переедет в результаты со следующей сборкой. */
const O_TIME_RACE_URL = 'https://reg.o-time.ru/race/';
const isOTimeRaceUrl = url => /o-time\.ru\/race\/\d+/i.test(String(url ?? ''));

function eventHasPassed(evt) {
    let date = evt.endDate || evt.date;
    if (Array.isArray(date)) date = date[date.length - 1];
    if (date) {
        const value = String(date).substring(0, 10);
        if (/^\d{4}-\d{2}-\d{2}$/.test(value)) {
            const now = new Date();
            const today = [now.getFullYear(), String(now.getMonth() + 1).padStart(2, '0'),
                String(now.getDate()).padStart(2, '0')].join('-');
            return value < today;
        }
    }
    return !!evt.year && Number(evt.year) < new Date().getFullYear();
}

function oTimeUrls(evt) {
    const links = [];
    if (evt.o_time !== undefined && evt.o_time !== null && evt.o_time !== '') {
        links.push(O_TIME_RACE_URL + encodeURIComponent(String(evt.o_time)));
    }
    for (const url of [...asArray(evt.reg), ...asArray(evt.res)]) {
        if (isOTimeRaceUrl(url)) links.push(url);
    }
    const seen = new Set();
    return links.filter(url => {
        const id = (String(url).match(/o-time\.ru\/race\/(\d+)/i) || [])[1];
        if (!id || seen.has(id)) return false;
        seen.add(id);
        return true;
    });
}

/** Результаты события: res без ссылок O-Time и O-Time прошедшего старта — повторяет getEventResultLinks(). */
function eventResultUrls(evt) {
    const links = asArray(evt.res).filter(Boolean).filter(url => !isOTimeRaceUrl(url));
    if (eventHasPassed(evt)) links.push(...oTimeUrls(evt));
    return [...new Set(links)];
}

/** Ссылки регистрации события: o_reg, reg, страницы событий orgeo и O-Time — повторяет getEventRegLinks(). */
function eventRegUrls(evt) {
    const refs = v => [...new Set(asArray(v).map(x => String(x ?? '').trim()).filter(Boolean))];
    const orgeo = refs(evt.orgeo);
    const oreg = refs(evt.o_reg);
    const links = oreg.map(ref => OREG_DAY_URL + encodeURIComponent(ref));
    links.push(...asArray(evt.reg).filter(Boolean).filter(u => !isOTimeRaceUrl(u))
        .filter(u => !orgeo.includes(orgeoEventRef(u)) && !oreg.includes(oRegDayRef(u))));
    links.push(...orgeo.map(ref => ORGEO_EVENT_URL + encodeURIComponent(ref)));
    if (!eventHasPassed(evt)) links.push(...oTimeUrls(evt));
    return [...new Set(links)];
}

function regLabel(url) {
    const table = [
        ['orgeo', 'Orgeo'], ['o-reg', 'O-Reg'], ['vk.com', 'VK'], ['vk.ru', 'VK'],
        ['o-time', 'O-Time'], ['multsport', 'Multsport'], ['sportident', 'Sportident'],
        ['russialoppet', 'Russialoppet'], ['gosuslugi', 'ГУ'], ['russiarunning', 'RR'],
        ['t.me', 'Telegram']
    ];
    for (const [needle, label] of table) if (url.includes(needle)) return label;
    return 'Регистрация';
}

/** Подпись кнопки результатов — повторяет buildEventResults(). */
function resLabel(url) {
    const table = [
        ['orgeo', 'Orgeo'], ['o-site', 'O-Site'], ['o-time', 'O-Time'],
        ['multsport', 'Multsport'], ['sportident', 'Sportident'], ['vk.com', 'VK'],
        ['vk.ru', 'VK'], ['reskeep', 'Reskeep'], ['t.me', 'Telegram'], ['hard', 'HARD']
    ];
    for (const [needle, label] of table) if (url.includes(needle)) return label;
    return 'Результаты';
}

function videoLabel(url) {
    if (url.includes('vkvideo') || url.includes('vk.com') || url.includes('vk.ru')) return 'VK Видео';
    if (url.includes('rutube')) return 'RuTube';
    if (url.includes('youtu')) return 'YouTube';
    if (url.includes('yandex')) return 'Яндекс';
    return 'Видео';
}

function absolute(url) {
    if (!url) return null;
    if (/^https?:\/\//i.test(url)) return url;
    return SITE + String(url).replace(/^\.?\//, '');
}

/**
 * Кнопки карточки.
 *
 * kind  — семантика: reg | res | split | reskeep | site | bulletin | gps |
 *         photo | video | map | place | publish | doc
 * icon  — полный адрес картинки на сайте; приложение рисует её вместо подписи
 * glyph — эмодзи вместо картинки (для ссылок рядом с местом, как на сайте)
 * slot  — куда ставить: title (сразу за названием), place (сразу за местом),
 *         row (общий ряд в раскрытой карточке)
 *
 * label остаётся всегда: он идёт в описание для чтения с экрана и во
 * всплывающую подсказку при долгом нажатии.
 */

/**
 * Адрес, на который ведёт название старта: страница события event.html?id=...,
 * как buildEventStart(evt, …, withEventPage) на сайте. Сайты события стоят
 * значками рядом с названием, см. siteIcons().
 */
function nameUrl(evt) {
    if (!evt.id) return null;
    return SITE + 'event.html?id=' + encodeURIComponent(evt.id);
}

/** Сайт старта, к которому относится событие (первый из start), — eventStartLink(). */
function eventStartLink(evt) {
    const st = asArray(evt.start)[0];
    return st && starts[st] && starts[st].link ? starts[st].link : null;
}

/**
 * Значки сайтов события у названия — повторяет buildEventSiteIcons():
 * сначала страница на O-Site, затем все ссылки из link. Если нет ни того,
 * ни другого — сайт старта. Ссылка известного сервиса (SERVICES) получает
 * его значок и подпись (Википедия, ЖЖ, ВКонтакте…), остальные — o-site.gif.
 * Возвращает [{ url, label, iconPath }], iconPath — от корня сайта.
 */
function siteIcons(evt) {
    const urls = [];
    for (const o of asArray(evt.o_site)) urls.push(O_SITE_PREFIX + o);
    for (const l of asArray(evt.link)) if (l) urls.push(l);
    let defaultTitle = 'Страница сайта события';
    if (!urls.length) {
        const startLink = eventStartLink(evt);
        if (startLink) urls.push(startLink);
        defaultTitle = 'Сайт старта';
    }
    return urls.map(url => {
        const service = findLinkService(url);
        return {
            url,
            label: service ? service.label : defaultTitle,
            iconPath: linkSiteImg(url, 'images/o-site.gif'),
        };
    });
}

/** Место события; у дочерней записи без своего места — место родителя (getEventPlace()). */
function eventPlace(evt) {
    let place = evt.place;
    if (!place && evt.parent) {
        const parent = eventsById.get(evt.parent);
        if (!parent) warn(`${evt.id}: parent ${evt.parent} — такой записи нет`);
        else if (parent.place) place = parent.place;
    }
    return place ? String(place).trim() : null;
}

/** Карта O-Maps по имени файла — повторяет getMapForName(). */
const mapByName = new Map();
function getMapForName(name) {
    if (!name) return null;
    if (mapByName.has(name)) return mapByName.get(name);
    let found = null;
    for (const m of oMaps) {
        if (m.url && String(m.url).includes(name)) { found = m; break; }
        const link = asArray(m.link)[0];
        if (link && String(link).includes(name)) { found = m; break; }
    }
    mapByName.set(name, found);
    return found;
}

/**
 * Имя внешнего файла карты для подписи — externalMapFileName(): последняя
 * часть адреса, а если в ней нет расширения — вместе с предыдущей.
 */
function externalMapFileName(url) {
    const parts = String(url).split(/[?#]/)[0].split('/').filter(Boolean);
    let name = parts.pop() || '';
    if (!name.includes('.') && parts.length > 1) name = parts.pop() + '/' + name;
    try { return decodeURIComponent(name); } catch (e) { return name; }
}

/** Подпись ссылки на сплиты: «Сплиты», с сервисом, если он известен. */
function splitLabel(url) {
    const label = resLabel(String(url));
    return label === 'Результаты' ? 'Сплиты' : 'Сплиты (' + label + ')';
}

function buildLinks(evt) {
    const links = [];
    // icon — файл из images/, iconPath — путь от корня сайта (logo/…, images/…).
    const add = ({ kind, label, url, icon, iconPath, glyph, slot }) => {
        const u = absolute(url);
        if (!u || links.some(l => l.url === u)) return;
        const link = { kind, label, url: u, slot: slot || 'row' };
        if (icon) link.icon = IMAGES + icon;
        else if (iconPath) link.icon = SITE + iconPath;
        if (glyph) link.glyph = glyph;
        links.push(link);
    };

    // Порядок значков у названия повторяет строку календаря на сайте:
    // сайты события, регистрация, информационный бюллетень.
    for (const s of siteIcons(evt)) {
        add({ kind: 'site', label: s.label, url: s.url, iconPath: s.iconPath, slot: 'title' });
    }

    // Регистрация — как getEventRegLinks() в js/utils.js: o-reg из поля o_reg, ссылки reg,
    // страницы событий orgeo из поля orgeo (номер или псевдоним) и O-Time будущего старта.
    for (const r of eventRegUrls(evt)) {
        add({ kind: 'reg', label: regLabel(r), url: r, icon: regIcon(r), slot: 'title' });
    }

    // Информационный бюллетень — поле bulletin, ссылка или массив ссылок.
    //
    // Картинку с сайта не передаём намеренно: images/info.png — тёмный
    // растр, в тёмной теме он сливается с фоном. Приложение рисует
    // для этого вида векторный значок, красящийся цветом темы.
    for (const b of asArray(evt.bulletin)) {
        add({ kind: 'bulletin', label: 'Информационный бюллетень', url: b, slot: 'title' });
    }

    // Карта, точка и трек — сразу за местом, теми же эмодзи, что и на сайте
    // (buildEventPlaceOMaps): 🗺️ карта, 🌐 координаты, 🚸 трек. Карта
    // открывается на своей странице (поле page карты или page её старта),
    // остальные — на spb.html; выбранная страница действует и для следующих
    // ссылок, как на сайте. 🌐 — один раз, после всех карт (с ноября 2026).
    // Трек — всегда, если есть поле track (с декабря 2026); лыжная гонка
    // открывается на ski-tracks.html (getEventTrackUrl в js/utils.js).
    let mapPage = 'spb.html';
    const hasCoord = Array.isArray(evt.coord) && evt.coord.length === 2;
    const coordLink = () => add({
        kind: 'place', label: 'Место на O-Maps', glyph: '🌐', slot: 'place',
        url: `${SITE}${mapPage}?x=${evt.coord[0]}&y=${evt.coord[1]}&calendar`,
    });
    const mapNames = asArray(evt.map);
    if (mapNames.length) {
        for (const m of mapNames) {
            const mp = getMapForName(m);
            const page = mp && (mp.page || (mp.start && starts[mp.start] && starts[mp.start].page));
            if (page) mapPage = page + '.html';
            add({
                kind: 'map', label: 'Карта на O-Maps', glyph: '🗺️', slot: 'place',
                url: `${SITE}${mapPage}?calendar&map=${m}`,
            });
        }
        if (hasCoord) coordLink();
    } else if (hasCoord) {
        coordLink();
    }
    if (evt.track) {
        const trackPage = asArray(evt.type).includes('SK_RACE') ? 'ski-tracks.html' : 'tracks.html';
        add({
            kind: 'place', label: 'Трек на O-Maps', glyph: '🚸', slot: 'place',
            url: `${SITE}${trackPage}?track=${encodeURIComponent(evt.track)}&calendar`,
        });
    }

    // Внешние карты (buildEventExternalMaps): 🗺️ на файлы карт из поля maps
    // (адреса в интернете или файлы на самом сайте), значок O-Stuff — на карты
    // архива maps.o-stuff.net из поля o_stuff (номера карт).
    for (const url of asArray(evt.maps)) {
        add({
            kind: 'map', label: 'Карта (файл) ' + externalMapFileName(url), glyph: '🗺️', slot: 'place', url,
        });
    }
    for (const n of asArray(evt.o_stuff)) {
        add({
            kind: 'map', label: 'O-Stuff, карта ' + n, icon: 'o-stuff.webp', slot: 'place',
            url: O_STUFF_MAP_PAGE + n,
        });
    }

    // Результаты — как getEventResultLinks(): res и O-Time прошедшего старта.
    for (const r of eventResultUrls(evt)) {
        add({ kind: 'res', label: resLabel(r), url: r, icon: resIcon(r) });
    }
    // Сплиты — любые сервисы и файлы; значок — как у результатов.
    for (const sp of asArray(evt.split)) {
        add({ kind: 'split', label: splitLabel(sp), url: sp, icon: resIcon(String(sp), true) });
    }
    // Live-трансляция orgeo (поле orgeo_live) — как getEventOrgeoLiveLinks() в js/utils.js.
    for (const url of orgeoLiveUrls(evt)) {
        add({ kind: 'res', label: 'Orgeo Live', url, icon: 'orgeo_live.webp' });
    }
    for (const r of asArray(evt.reskeep)) {
        add({ kind: 'reskeep', label: 'Reskeep', url: RESKEEP_PREFIX + r, icon: 'r-k.gif' });
    }
    for (const [label, url] of gpsEntries(evt)) {
        add({ kind: 'gps', label, url, icon: gpsIcon(url) });
    }
    // Свои фото старта (поле foto = число фото в foto/calendar/<id>/): ссылка на
    // страницу события, которая с #foto сразу открывает слайдшоу (js/event.js).
    if (evt.id && Number.isInteger(evt.foto) && evt.foto > 0) {
        add({
            kind: 'photo', label: 'Фото O-Maps',
            url: nameUrl(evt) + '#foto', icon: 'foto.png',
        });
    }
    for (const ph of asArray(evt.photo)) {
        add({
            kind: 'photo', label: 'Фото', url: ph,
            icon: String(ph).includes('sport-images.ru') ? 'sportimages.webp' : 'photo-camera.png',
        });
    }
    for (const v of asArray(evt.video)) {
        const url = typeof v === 'object' && v !== null ? Object.values(v)[0] : v;
        add({ kind: 'video', label: videoLabel(String(url)), url, icon: videoIcon(String(url)) });
    }
    for (const pb of asArray(evt.publish)) {
        add({ kind: 'publish', label: 'Карты опубликованы', url: pb, icon: 'maps.png' });
    }
    for (const d of asArray(evt.docs)) {
        add({ kind: 'doc', label: 'Документы', url: d, icon: fileIcon(d) });
    }

    return links;
}

// --------------------------------------------------------------- сборка ----

function plannersText(evt) {
    const names = asArray(evt.planner)
        .map(p => (planners[p] && (planners[p].name || planners[p].short)) || p)
        .map(n => String(n).replace(/<[^>]+>/g, '').trim())
        .filter(Boolean);
    return names.length ? names.join(', ') : null;
}

function ownerText(evt) {
    const names = asArray(evt.owner)
        .map(o => owners[o] && owners[o].short)
        .filter(Boolean);
    return names.length ? names.join(', ') : null;
}

/**
 * Ссылки внутри примечаний бывают относительными («./docs/1974_leningrad.pdf»):
 * в браузере на сайте они разрешаются сами, а приложению нужен полный адрес,
 * иначе Intent.ACTION_VIEW не найдёт обработчика. Разворачиваем при сборке.
 */
function absolutizeHtml(html) {
    return String(html).replace(
        /(href\s*=\s*["'])([^"']+)(["'])/gi,
        (full, head, url, tail) =>
            /^(https?:|mailto:|tel:|#|\/\/)/i.test(url) ? full : head + absolute(url) + tail,
    );
}

function stripHtml(html) {
    return String(html || '')
        .replace(/<br\s*\/?>/gi, ' ')
        .replace(/<[^>]+>/g, '')
        .replace(/&nbsp;/g, ' ')
        .replace(/&amp;/g, '&')
        .replace(/\s+/g, ' ')
        .trim();
}

/**
 * Число участников (поля starters / finishers) — повторяет buildEventParticipants()
 * и buildEventParticipantsDetails(): starters и finishers — суммы по стартам записи,
 * lines — строки по стартам многодневки: «2 июля, Пролог — стартовало 120, с результатом 60»
 * (у записи с одним стартом их нет).
 */
function participants(evt) {
    const rows = loaded.eventParticipantsRows(evt);
    if (!rows.length) return null;
    const total = loaded.sumParticipants(rows);
    const single = rows.length === 1 && rows[0].key === null;
    return {
        starters: total.starters,
        finishers: total.finishers,
        lines: single ? [] : rows.map(r =>
            `${loaded.participantsKeyLabel(r.key)} — ${loaded.describeParticipants(r)}`),
    };
}

const seen = new Set();
const events = [];

for (const key of Object.keys(buckets)) {
    for (const evt of buckets[key]) {
        if (!evt) continue;
        // Запись только с годом (year без date, с ноября 2026) — как eventSortDate() на сайте:
        // дата для сортировки — 1 января этого года, а признак yearOnly говорит приложению
        // показывать только год.
        const yearOnly = !evt.date && /^\d{4}$/.test(String(evt.year ?? ''));
        const date = evt.date || (yearOnly ? String(evt.year) + '-01-01' : null);
        if (!date) continue;
        const id = evt.id || `${key}_${date}_${evt.name}`;
        if (seen.has(id)) {
            warn(`${id}: идентификатор повторяется (${key}) — в выгрузку попала только первая запись`);
            continue;
        }
        seen.add(id);

        const fmt = evt.fmt ? stripHtml(evt.fmt) : null;
        // info и призёры (prizers): дисциплина и каждая группа с новой строки (<br>),
        // как в таблице календаря.
        const infoText = loaded.getEventInfoText(evt, true);
        const info = infoText ? absolutizeHtml(infoText) : null;
        const place = eventPlace(evt);

        events.push({
            id,
            date,
            endDate: evt.endDate || null,
            yearOnly,
            name: String(evt.name || '').trim(),
            place,
            types: typesOf(evt),
            typeLabel: typeLabel(evt),
            fmt,
            filters: filterKeys(evt),
            color: colorClass(evt),
            badge: badge(evt),
            major: isMajor(evt),
            // «местный» старт региона календаря — галочка «местные» на сайте.
            local: isLocal(evt),
            cancelled: Boolean(evt.cancelled),
            closed: evt.price === -1,
            paid: evt.price === 1,
            logo: logoFile(evt) ? SITE + 'logo/' + logoFile(evt) : null,
            owner: ownerText(evt),
            planner: plannersText(evt),
            infoHtml: info,
            participants: participants(evt),
            nameUrl: nameUrl(evt),
            // Окончание приёма заявок кладётся сырой строкой: подпись вроде
            // «осталось 5 ч» устаревает ежеминутно, её считает приложение
            // при отрисовке. Время московское, как на orgeo и o-reg.
            endReg: evt.endReg || null,
            links: buildLinks(evt),
            // Строка для поиска — заранее в нижнем регистре, чтобы приложение
            // не занималось этим на каждом нажатии клавиши.
            search: [evt.name, place, fmt, stripHtml(info), ownerText(evt), plannersText(evt)]
                .filter(Boolean).join(' ').toLowerCase().replace(/ё/g, 'е')
        });
    }
}

// При равной дате запись только с годом (1 января) — раньше записей с датой, как yearOnlyFirst() на сайте.
events.sort((a, b) => a.date.localeCompare(b.date)
    || (a.yearOnly ? 0 : 1) - (b.yearOnly ? 0 : 1)
    || a.id.localeCompare(b.id));

/**
 * Меню сайта — как есть, только `page` разворачивается в абсолютный адрес.
 * Всё это приложение открывает в браузере.
 */
function convertMenu(items) {
    const out = [];
    for (const item of items || []) {
        if (!item || !item.title) continue;
        const node = { title: item.title };
        if (item.page) {
            node.url = SITE + (item.page.includes('.') ? item.page : item.page + '.html');
        } else if (item.link) {
            node.url = absolute(item.link);
        }
        if (item.menuItems) {
            node.children = convertMenu(item.menuItems);
            if (!node.children.length) continue;
        }
        if (!node.url && !node.children) continue;
        out.push(node);
    }
    return out;
}

/** Выкидываем пустые поля: экономит около трети объёма выгрузки. */
function compact(value) {
    if (Array.isArray(value)) return value.length ? value.map(compact) : undefined;
    if (value && typeof value === 'object') {
        const out = {};
        for (const [k, v] of Object.entries(value)) {
            const c = compact(v);
            if (c !== undefined) out[k] = c;
        }
        return Object.keys(out).length ? out : undefined;
    }
    if (value === null || value === false || value === '') return undefined;
    return value;
}

process.stdout.write(JSON.stringify({
    schema: 1,
    site: SITE,
    generated: new Date().toISOString(),
    menu: convertMenu(menu),
    about: (() => {
        const html = extractWelcome();
        return html ? absolutizeHtml(html) : undefined;
    })(),
    events: events.map(compact)
}));

for (const w of warnings) process.stderr.write('предупреждение: ' + w + '\n');
