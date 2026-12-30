/*
 * build_search_index.js — поисковый индекс каталога O-Maps для search.html.
 *
 *   node tools/build_search_index.js [--repo DIR] [--out FILE] [-n] [--report FILE]
 *
 *   --repo DIR      корень сайта (по умолчанию — каталог над tools/)
 *   --out FILE      куда писать индекс (по умолчанию js/search-index.json в корне сайта)
 *                   рядом пишется js/search-text-index.json — слова со страниц журналов и газет
 *   -n, --dry-run   только собрать и показать статистику, файл не писать
 *   --report FILE   записать в файл отчёт о подозрительных данных (по умолчанию — в консоль)
 *   -h, --help      эта справка
 *
 * Читает все данные сайта: js/calendar-*.js (кроме calendar-mobile.js), js/maps-*.js,
 * starts.js, owners.js, authors.js, planners.js, poi.js, history-docs.js, rules.js,
 * books.js, tracks-run.js, tracks-ski.js и tracks.js, а также оглавления журнала «Азимут»
 * и газеты «Ориентир» (azimut/azimut-index.json, orientir/orientir-index.json). Логику берёт из самого сайта:
 * utils-common.js и utils.js загружаются в Node с заглушками браузера, так что год карты
 * (year), логотип события (logoList), закрытые карты (mapImageUrl), имя карты для
 * map.html (getMapName), словари dic и regions — те же, что на страницах.
 *
 * Индекс — JSON, по массиву на вид записей; запись — массив полей по порядку:
 *   e (события)  [id, дата, дата окончания, название, место, логотип, виды, флаги, родитель, текст, поля для иконок календаря]
 *                дата — 'YYYY-MM-DD' или 'YYYY' (запись с year вместо date); флаги: c — отменено,
 *                m — главный старт (поле major); родитель — id многодневки (поле parent) или '';
 *                у этапа без своего места и логотипа — место и логотип родителя, как на сайте
 *   m (карты)    [имя для map.html, название, годы, картинка, регион, виды, текст]
 *                годы — массив (year карты и годы всех её дат); картинка — подложка карты,
 *                у закрытой правообладателем — заглушка (mapImageUrl)
 *   s (серии)    [код, название, кратко, логотип, текст]
 *   o (клубы)    [код, название, логотип, текст]
 *   a (авторы)   [код, имя, логотип, текст]
 *   p (начальники дистанций) [код, имя, текст]
 *   i (POI)      [id, название, картинка, место, текст]
 *   d (документы и правила) [название, годы, дата, ссылки, описание, источник, текст]
 *   b (книги и статьи) [название, годы, дата, ссылки, описание, источник, текст]
 *   n (номера журналов и газет) [ссылка на страницу номера, название, годы, период или год, названия статей]
 *   t (маршруты) [id для onlytrack, название, виды]
 * «Текст» — всё остальное, по чему ищем, уже нормализованное (строчные, ё = е, без тегов):
 * все строковые поля записи, кроме ссылок, путей, адресов почты и личных пометок
 * (me, strava), плюс названия связанных серий, клубов, авторов, начальников дистанций,
 * регионов, видов (по-русски, как в dic) и дата вида ДД.ММ.ГГГГ. Название, место, id события
 * и имя карты в «текст» не входят — страница добавляет их сама.
 *
 * Второй файл, search-text-index.json, — полный текст «Азимута» и «Ориентира» для поиска: какие
 * слова есть на каких страницах (сам текст в 5 раз больше). Он собран из годовых файлов
 * *-fulltext-*.json; search.js загружает его отдельно, когда основные результаты уже показаны.
 *   n (номера)   [ссылка как в n основного индекса, адрес PDF, страницы: [страница PDF, номер страницы]]
 *   w (слова)    'слово a b c' — страницы, где оно есть: сквозные номера страниц (с 0, по порядку n)
 *                в 36-ричной записи, каждый — разность с предыдущим
 *
 * Файл пишется, только если его содержимое изменилось (повторный запуск ничего не меняет).
 * Данные не исправляются: дубли id, дубли имён карт, ссылки на несуществующие серии, клубы,
 * авторов и родителей выводятся в отчёт для ручной правки.
 */
'use strict';

const fs = require('fs');
const path = require('path');
const vm = require('vm');

// ------------------------------------------------------------- параметры --

const args = process.argv.slice(2);
if (args.includes('-h') || args.includes('--help')) {
    console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0].replace(/^\/\*|^ \*/gm, ''));
    process.exit(0);
}
const opt = name => {
    const i = args.indexOf(name);
    return i >= 0 ? args[i + 1] : null;
};
const REPO = path.resolve(opt('--repo') || path.join(__dirname, '..'));
const OUT = path.resolve(opt('--out') || path.join(REPO, 'js', 'search-index.json'));
const DRY = args.includes('-n') || args.includes('--dry-run');
const REPORT = opt('--report');

// ------------------------------------------------------- загрузка сайта --

// Заглушки браузера: utils.js при загрузке читает адрес, userAgent, localStorage
// и ставит таймер виджета. Ничего из этого индексу не нужно.
const sandbox = {
    location: {search: '', pathname: '/search.html', origin: '', href: ''},
    navigator: {userAgent: 'node', maxTouchPoints: 0},
    localStorage: {getItem: () => null, setItem: () => {}},
    document: {
        addEventListener: () => {}, querySelector: () => null, querySelectorAll: () => [],
        getElementById: () => null, readyState: 'complete'
    },
    matchMedia: () => ({matches: false}),
    setTimeout: () => 0, clearTimeout: () => {}, setInterval: () => 0,
    URLSearchParams, console
};
sandbox.window = sandbox;
const ctx = vm.createContext(sandbox);
const run = file => vm.runInContext(fs.readFileSync(path.join(REPO, 'js', file), 'utf8'), ctx, {filename: file});
const get = expr => vm.runInContext(expr, ctx);

// Справочники — до utils.js не обязательно, но им пользуются его функции.
for (const f of ['starts.js', 'owners.js', 'authors.js', 'planners.js', 'poi.js']) run(f);
run('utils-common.js');
run('utils.js');

// Файлы данных: имена массивов берём из объявлений `let имя = [`.
function loadArrays(re) {
    const out = [];
    const files = fs.readdirSync(path.join(REPO, 'js')).filter(f => re.test(f)).sort();
    for (const f of files) {
        run(f);
        const src = fs.readFileSync(path.join(REPO, 'js', f), 'utf8');
        for (const m of src.matchAll(/^(?:let|const|var)\s+(\w+)\s*=\s*\[/mg)) {
            out.push({file: f, name: m[1], items: get(m[1])});
        }
    }
    return out;
}
const calendars = loadArrays(/^calendar-.+\.js$/).filter(c => c.file !== 'calendar-mobile.js');
const mapFiles = loadArrays(/^maps-.+\.js$/);

const starts = get('starts'), owners = get('owners'), authors = get('authors'), planners = get('planners');
const poi = get('poi'), dic = get('dic'), regions = get('regions');
const fn = name => get(name);
const logoList = fn('logoList'), year = fn('year'), mapImageUrl = fn('mapImageUrl'), getMapName = fn('getMapName');

// Дополнительные каталоги. Загружаем исходные массивы, чтобы индекс всегда
// соответствовал данным сайта, а не отдельной копии этих данных.
for (const f of ['history-docs.js', 'rules.js', 'books.js', 'tracks-run.js', 'tracks-ski.js', 'tracks.js']) run(f);
const historyDocs = fn('historyDocs'), rules = fn('rules'), books = fn('oBooks');
const allTracks = [...fn('runTracks'), ...fn('skiTracks'), ...fn('tracks')];

// ------------------------------------------------------------- текст --

const ENTITIES = {nbsp: ' ', amp: '&', quot: '"', laquo: '«', raquo: '»', mdash: '—', ndash: '–', lt: '<', gt: '>', apos: "'", hellip: '…'};

function plain(html) {
    return String(html ?? '')
        .replace(/<[^>]*>/g, ' ')
        .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n))
        .replace(/&([a-z]+);/gi, (s, n) => ENTITIES[n.toLowerCase()] ?? s)
        .replace(/\s+/g, ' ')
        .trim();
}

// Как unifyString() в utils.js: строчные, ё = е.
function norm(s) {
    return plain(s).toLocaleLowerCase('ru').replaceAll('ё', 'е');
}

// Имя файла из ссылки или относительного пути. Учитываем имя целиком и без расширения:
// так можно искать как `map_1987`, так и `map_1987.pdf` или отдельные части имени.
const FILE_EXT = /\.(?:pdf|jpe?g|png|gif|webp|bmp|tiff?|ocd|omap|gpx|zip|rar|7z|docx?|xlsx?|pptx?|txt|csv|kml|kmz|xml|htm|html|php|cgi|aspx?|mp3|mp4|mov|avi)(?:[?#].*)?$/i;
const FILE_NAME_SKIP_KEYS = new Set(['source', 'logo', 'icon', 'shadowUrl', 'siteImg']);

function fileNameText(value) {
    if (typeof value !== 'string') return '';
    const raw = value.trim().replace(/\\/g, '/');
    if (!FILE_EXT.test(raw)) return '';
    let name = raw.split(/[?#]/)[0].split('/').pop();
    try { name = decodeURIComponent(name); } catch (e) { /* имя уже декодировано */ }
    return name;
}

// Ищем имена файлов во вложенных ссылках и массивах, но не в логотипах и иконках.
function collectFileNames(value, out, key) {
    if (value == null || FILE_NAME_SKIP_KEYS.has(key)) return;
    if (typeof value === 'string') {
        const name = fileNameText(value);
        if (name) out.push(name);
    } else if (Array.isArray(value)) {
        value.forEach(v => collectFileNames(v, out));
    } else if (typeof value === 'object') {
        for (const [k, v] of Object.entries(value)) collectFileNames(v, out, k);
    }
}

// Не текст для поиска: название и место (их добавляет страница), личные пометки, геометрия,
// ссылки, даты (год ищется отдельно, дата — в виде ДД.ММ.ГГГГ), id и коды папок o-site.
const SKIP_KEYS = new Set(['name', 'place', 'me', 'strava', 'bounds', 'coord', 'url', 'link', 'local_link',
    'zindex', 'iconSize', 'image', 'logo', 'foto', 'about', 'id', 'date', 'endDate', 'endReg', 'parent',
    'map', 'o_site', 'o_stuff', 'docs', 'source', 'prizers']);
const isAddress = s => /^(https?:|\.{0,2}\/|mailto:|www\.)/i.test(s) || /^[\w.+-]+@[\w-]+\.[\w.]+$/.test(s);

// Все строковые значения записи (вглубь массивов и объектов), кроме ссылок и служебных полей.
// Ключи объектов (подписи трансляций o_gps и т.п.) — тоже текст.
function collect(value, out, key) {
    if (value == null || SKIP_KEYS.has(key)) return;
    if (typeof value === 'string') {
        if (!isAddress(value.trim())) {
            const t = plain(value).replace(/\S+@\S+\.\S+/g, ' ');
            if (t) out.push(t);
        }
    } else if (Array.isArray(value)) {
        value.forEach(v => collect(v, out));
    } else if (typeof value === 'object') {
        for (const [k, v] of Object.entries(value)) {
            if (k !== key && !SKIP_KEYS.has(k)) {
                if (key !== undefined && !/^\d+$/.test(k)) out.push(k);   // подписи во вложенных объектах
                collect(v, out, k);
            }
        }
    }
}

const asList = v => v == null ? [] : (Array.isArray(v) ? v : [v]);

// Имя человека из authors.js / planners.js: «Егор Алексеев, <a href="mailto:…">…</a>» -> «Егор Алексеев»
function personName(rec) {
    // plain() removes a wrapping anchor but preserves its visible text.
    return plain(String(rec?.name ?? '').split(/,\s*<a|\s+-\s+<a/)[0]).replace(/[,\s-]+$/, '');
}
const ownerName = o => plain(o.title || o.name);

const problems = [];
const problem = msg => problems.push(msg);

function refText(out, codes, table, label, toName, where) {
    for (const c of asList(codes)) {
        if (typeof c !== 'string') continue;
        // «?» в planner означает, что имя неизвестно, а не ссылку на код справочника.
        if (label === 'начальник дистанции' && c === '?') continue;
        out.push(c);
        const r = table[c];
        if (r) out.push(toName(r));
        else problem(`${where}: ${label} ${c} не найден`);
    }
}

function typeText(out, types) {
    for (const t of asList(types)) {
        out.push(t);
        if (dic[t]) out.push(dic[t]);
    }
}

function regionText(out, code) {
    if (code && regions[code]) out.push(regions[code].name);
}

function ddmmyyyy(d) {
    const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(d));
    return m ? `${m[3]}.${m[2]}.${m[1]}` : '';
}

// Текст поиска без повторов слов: индекс меньше, а для поиска подстроки порядок не важен.
function haystack(parts, exclude) {
    const skip = new Set(norm(exclude).split(' '));
    const seen = new Set();
    const words = [];
    for (const w of norm(parts.join(' ')).split(' ')) {
        if (w && !skip.has(w) && !seen.has(w)) {
            seen.add(w);
            words.push(w);
        }
    }
    return words.join(' ');
}

// ------------------------------------------------------------- события --

const eventsById = new Map();
for (const c of calendars) {
    for (const e of c.items) {
        if (!e || typeof e !== 'object') continue;
        if (!e.id) { problem(`${c.file}: запись без id: ${plain(e.name)} ${e.date ?? e.year ?? ''}`); continue; }
        if (eventsById.has(e.id)) {
            const prev = eventsById.get(e.id);
            if (prev.e !== e) problem(`${c.file}: повтор id ${e.id} (первая запись — в ${prev.file})`);
            continue;
        }
        eventsById.set(e.id, {e, file: c.file});
    }
}

const mapsByName = new Map();      // имя для map.html -> карта
for (const f of mapFiles) {
    for (const m of f.items) {
        if (!m || typeof m !== 'object' || !m.url) continue;
        const key = getMapName(m);
        if (!key) { problem(`${f.file}: у карты «${plain(m.name)}» не определяется имя файла (url ${m.url})`); continue; }
        if (mapsByName.has(key)) {
            if (mapsByName.get(key).m !== m) problem(`${f.file}: повтор имени карты ${key} (первая — в ${mapsByName.get(key).file})`);
            continue;
        }
        mapsByName.set(key, {m, file: f.file});
    }
}

const E = [];
for (const [id, {e, file}] of eventsById) {
    const where = `${file} ${id}`;
    const parts = [];
    collect(e, parts);
    collectFileNames(e, parts);
    // Призёры — отдельно, чтобы в текст поиска не попали ключи M, W, fmt; источники (source) не ищем.
    for (const p of asList(e.prizers)) collect([p.fmt, p.M, p.W, p.MW, p.note], parts);
    refText(parts, e.start, starts, 'старт', s => `${plain(s.name)} ${plain(s.short)}`, where);
    refText(parts, e.owner, owners, 'владелец', ownerName, where);
    refText(parts, e.planner, planners, 'начальник дистанции', personName, where);
    for (const s of asList(e.start)) regionText(parts, starts[s]?.region);
    regionText(parts, e.region);
    typeText(parts, e.type);
    for (const mk of asList(e.map)) {
        const mm = mapsByName.get(mk);
        if (mm) parts.push(plain(mm.m.name));
    }
    parts.push(ddmmyyyy(e.date), ddmmyyyy(e.endDate));
    if (e.cancelled) parts.push('отменено');
    if (e.parent && !eventsById.has(e.parent)) problem(`${where}: parent ${e.parent} не найден`);

    const date = String(e.date ?? e.year ?? '');
    if (!date) problem(`${where}: нет ни date, ни year`);
    // Этап многодневки без своего места и логотипа — как на сайте (getEventPlace в utils.js):
    // место и логотип родителя.
    const parent = e.parent ? eventsById.get(e.parent)?.e : null;
    const place = e.place ?? parent?.place;
    const logo = logoList(e)[0] || (parent ? logoList(parent)[0] : '') || '';
    const flags = (e.cancelled ? 'c' : '') + (e.major ? 'm' : '');

    // Минимальный набор полей для иконок календаря. HTML и ссылки формируются
    // в браузере существующими функциями utils.js.
    const eventMeta = {};
    for (const key of [
        'o_site', 'link', 'orgeo', 'o_reg', 'reg', 'endReg', 'bulletin', 'maps', 'o_stuff',
        'res', 'split', 'starters', 'o_time', 'orgeo_live', 'reskeep', 'gps', 'o_gps', 'livelox', 'rg',
        'photo', 'video', 'strava', 'publish', 'coord', 'track', 'map',
        'me', 'russialoppet'
    ]) {
        if (e[key] !== undefined && e[key] !== null && e[key] !== '') {
            eventMeta[key] = e[key];
        }
    }
    // Если у события нет собственного сайта, календарь показывает сайт его старта.
    if (!eventMeta.o_site && !eventMeta.link) {
        const startCode = asList(e.start)[0];
        if (startCode && starts[startCode]?.link) eventMeta.link = starts[startCode].link;
    }

    // Страницы карт для поля map: повторяем разрешение page карты / page её старта
    // из buildEventPlaceOMaps(), но храним только короткие имена страниц.
    let mapPage = 'spb';
    const mapPages = [];
    for (const mapName of asList(e.map)) {
        const mapRec = mapsByName.get(mapName)?.m;
        if (mapRec && (mapRec.page || (mapRec.start && starts[mapRec.start]?.page))) {
            mapPage = mapRec.page ?? starts[mapRec.start].page;
        }
        mapPages.push(mapPage);
    }
    if (mapPages.length) eventMeta.mapPages = mapPages;

    E.push([id, date, String(e.endDate ?? ''), plain(e.name), plain(place), logo,
        asList(e.type).join(','), flags, e.parent || '', haystack(parts, `${e.name} ${place ?? ''}`), eventMeta]);
}
E.sort((a, b) => b[1].localeCompare(a[1]) || a[0].localeCompare(b[0]));

// --------------------------------------------------------------- карты --

// Регион карты: поле region, иначе — файл, явно названный по региону; остальные — СПб и ЛО.
const FILE_REGION = {
    'maps-moscow.js': 'MSK', 'maps-bash.js': 'BASH', 'maps-pskov.js': 'PSKOV', 'maps-ryazan.js': 'RYAZAN',
    'maps-samara.js': 'SAMARA', 'maps-serbia.js': 'SERBIA', 'maps-nn.js': 'N_NOVGOROD', 'maps-unknown.js': ''
};

const M = [];
for (const [key, {m, file}] of mapsByName) {
    const where = `${file} ${key}`;
    const parts = [];
    collect(m, parts);
    collectFileNames(m, parts);
    refText(parts, m.author, authors, 'автор', personName, where);
    refText(parts, m.editor, authors, 'редактор', personName, where);
    refText(parts, m.owner, owners, 'владелец', ownerName, where);
    refText(parts, m.planner, planners, 'начальник дистанции', personName, where);
    refText(parts, m.start, starts, 'старт', s => `${plain(s.name)} ${plain(s.short)}`, where);
    typeText(parts, m.type);
    const region = m.region ?? (file in FILE_REGION ? FILE_REGION[file] : 'SPB');
    regionText(parts, region);
    if (region && !regions[region]) problem(`${where}: регион ${region} не найден в regions`);

    const years = new Set();
    const y = year(m);
    if (y) years.add(Number(y));
    for (const d of asList(m.date)) {
        const dy = parseInt(String(d), 10);
        if (dy) years.add(dy);
        parts.push(ddmmyyyy(d));
    }
    M.push([key, plain(m.name), [...years].sort(), mapImageUrl(m), region || '', asList(m.type).join(','),
        haystack(parts, m.name)]);
}
M.sort((a, b) => (b[2][0] ?? 0) - (a[2][0] ?? 0) || a[0].localeCompare(b[0]));

// ------------------------------------------------- серии, клубы, люди, места --

const byName = (a, b) => a[1].localeCompare(b[1], 'ru');

const S = Object.entries(starts).map(([code, s]) => {
    const parts = [code];
    collect(s, parts);
    refText(parts, s.owner, owners, 'владелец', ownerName, `starts.js ${code}`);
    regionText(parts, s.region);
    return [code, plain(s.name || s.short), plain(s.short), s.logo || '', haystack(parts, `${s.name ?? ''} ${s.short ?? ''}`)];
}).sort(byName);

const A = Object.entries(authors).map(([code, a]) => [code, personName(a), a.logo || '', haystack([code, plain(a.info)], personName(a))])
    .sort(byName);

const P = Object.entries(planners).map(([code, p]) => [code, personName(p), haystack([code], personName(p))])
    .sort(byName);

const I = poi.map(p => {
    const parts = [p.id];
    collect(p, parts);
    refText(parts, p.start, starts, 'старт', s => plain(s.name), `poi.js ${p.id}`);
    refText(parts, p.owner, owners, 'владелец', ownerName, `poi.js ${p.id}`);
    typeText(parts, p.type);
    return [p.id, plain(p.name), p.logo ? './logo/' + p.logo : (p.image || ''), plain(p.place), haystack(parts, `${p.name} ${p.place ?? ''}`)];
}).sort(byName);

// Ссылки, которые страницы-каталоги показывают в колонке «Файлы».
function resourceLinks(rec, fallback) {
    if (rec.link) return asList(rec.link).filter(v => typeof v === 'string' && v.trim());
    if (rec.links) {
        const [folder, count, ext = 'jpg'] = rec.links;
        return Array.from({length: Number(count) || 0}, (_, i) =>
            `./docs/${folder}/doc_${i + 1}_omaps.${ext}`);
    }
    return fallback ? [fallback] : [];
}

function recordYears(rec) {
    const y = Number(rec.year);
    if (Number.isInteger(y) && y >= 1800 && y <= 2100) return [y];
    const m = /^(\d{4})/.exec(String(rec.date ?? ''));
    return m && +m[1] >= 1800 && +m[1] <= 2100 ? [+m[1]] : [];
}

function resourceText(rec, source, where) {
    const parts = [];
    collect(rec, parts);
    const fallback = source === 'rules' ? rec.url : (source === 'books' ? rec.about : null);
    resourceLinks(rec, fallback).forEach(link => {
        const name = fileNameText(link);
        if (name) parts.push(name);
    });
    if (source === 'history') {
        refText(parts, rec.start, starts, 'старт', s => `${plain(s.name)} ${plain(s.short)}`, where);
        refText(parts, rec.planner, planners, 'начальник дистанции', personName, where);
    } else {
        refText(parts, rec.author, authors, 'автор', personName, where);
        refText(parts, rec.owner, owners, 'владелец', ownerName, where);
    }
    parts.push(ddmmyyyy(rec.date));
    return parts;
}

// Исторические документы и правила/спецификации — единая категория поиска.
// Для rules.js приоритет у локального файла из link; url используется, если
// отдельной ссылки на скачивание нет (в том числе внешние PDF).
const D = [
    ...historyDocs.map((rec, i) => {
        const where = `history-docs.js #${i + 1}`;
        const links = resourceLinks(rec);
        const years = recordYears(rec);
        const displayDate = rec.date ? ddmmyyyy(rec.date) : (years[0] ? String(years[0]) : '');
        return [plain(rec.name), years, displayDate, links, plain(rec.info), 'Исторический документ',
            haystack(resourceText(rec, 'history', where), rec.name)];
    }),
    ...rules.map((rec, i) => {
        const where = `rules.js #${i + 1}`;
        const links = resourceLinks(rec, rec.url);
        const years = recordYears(rec);
        return [plain(rec.name), years, years[0] ? String(years[0]) : '', links, '', 'Правила и спецификации',
            haystack(resourceText(rec, 'rules', where), rec.name)];
    })
].filter(r => r[3].length);
D.sort((a, b) => (b[1][0] ?? 0) - (a[1][0] ?? 0) || a[0].localeCompare(b[0], 'ru'));

const B = books.map((rec, i) => {
    const where = `books.js #${i + 1}`;
    const links = resourceLinks(rec, rec.about);
    const years = recordYears(rec);
    return [plain(rec.name), years, years[0] ? String(years[0]) : '', links, plain(rec.info),
        'Книга или статья', haystack(resourceText(rec, 'books', where), rec.name)];
}).filter(r => r[3].length)
    .sort((a, b) => (b[1][0] ?? 0) - (a[1][0] ?? 0) || a[0].localeCompare(b[0], 'ru'));

// Номера журнала «Азимут» и газеты «Ориентир» — из тех же оглавлений, что и их страницы.
const PERIODICALS = [
    {dir: 'azimut', page: 'azimut.html', name: 'Журнал «Азимут»'},
    {dir: 'orientir', page: 'orientir.html', name: 'Газета «Ориентир»'}
];

// Как plausibleArticleTitle() в azimut.js: обрывки распознанного оглавления — не названия.
function isArticleTitle(title) {
    return Boolean(title) && title.length <= 110 && title.split(' ').length <= 16 &&
        !/\.{4,}|\d{5,}/.test(title);
}

const N = [];
const textIssues = [];            // номера с текстом: {link, url, year, order, pages}
for (const {dir, page, name} of PERIODICALS) {
    const readJson = file => JSON.parse(fs.readFileSync(path.join(REPO, dir, file), 'utf8'));
    const {issues} = readJson(`${dir}-index.json`);
    const pagesById = new Map();
    for (const f of fs.readdirSync(path.join(REPO, dir)).filter(f => /-fulltext-\d{4}\.json$/.test(f)).sort()) {
        for (const issue of readJson(f).issues) pagesById.set(issue.id, issue.pages || []);
    }
    const publicId = issue => `${issue.year}-${issue.number}`;
    const list = issues.map(issue => {
        // Адрес номера — год-номер, как в azimut.js; если он не единственный, то id номера.
        const unique = issues.filter(x => publicId(x) === publicId(issue)).length === 1;
        const titles = (issue.articles || []).map(a => plain(a.title)).filter(isArticleTitle);
        const link = `${page}?issue=${encodeURIComponent(unique ? publicId(issue) : issue.id)}`;
        const order = issue.order ?? (parseFloat(issue.number) || 0);
        const pages = pagesById.get(issue.id);
        if (pages) textIssues.push({link, url: issue.source_url, year: issue.year, order, pages});
        else problem(`${dir}: у номера ${issue.id} нет полного текста`);
        return {
            order,
            row: [link,
                `${name}, № ${issue.number_label || issue.number}`, [issue.year],
                issue.period || String(issue.year), [...new Set(titles)]]
        };
    });
    list.sort((a, b) => b.row[2][0] - a.row[2][0] || b.order - a.order);
    N.push(...list.map(x => x.row));
}

// Слова со страниц. Номера идут от старых к новым: новый номер добавляет страницы в конец.
textIssues.sort((a, b) => a.year - b.year || a.link.split('?')[0].localeCompare(b.link.split('?')[0]) || a.order - b.order);
const wordPages = new Map();
let pageCount = 0;
const textN = textIssues.map(({link, url, pages}) => [link, url, pages.map(p => {
    const words = String(p.text || '').toLocaleLowerCase('ru').replaceAll('ё', 'е').match(/[\p{L}\p{N}]+/gu) || [];
    for (const w of new Set(words)) {
        // Короткие слова и числа не ищутся.
        if (w.length < 3 || /^\d+$/.test(w)) continue;
        if (!wordPages.has(w)) wordPages.set(w, []);
        wordPages.get(w).push(pageCount);
    }
    pageCount++;
    return [p.pdf_page, p.page || p.pdf_page];
})]);
const textW = [...wordPages.keys()].sort().map(w =>
    w + ' ' + wordPages.get(w).map((n, i, all) => (i ? n - all[i - 1] : n).toString(36)).join(' '));

// ID маршрута совпадает с параметром onlytrack: имя GPX-файла без расширения
// и суффикса _omaps. Для маршрутов с несколькими GPX используется первый,
// как и в getFirstTrack() на странице tracks.html.
function trackId(track) {
    const gpx = track.gpx;
    const first = Array.isArray(gpx) ? gpx[0] :
        (gpx && typeof gpx === 'object' ? Object.values(gpx)[0] : gpx);
    if (typeof first !== 'string' || !first) return '';
    const file = first.split(/[?#]/)[0].split('/').pop();
    return file.replace(/\.[^.]+$/, '').replace(/_omaps$/, '');
}
const trackIds = new Set();
const T = [];
for (const track of allTracks) {
    const id = trackId(track);
    if (!id) { problem(`tracks.js: у маршрута «${plain(track.name)}» не определяется ID`); continue; }
    if (trackIds.has(id)) {
        problem(`tracks: повтор ID маршрута ${id} (${plain(track.name)})`);
        continue;
    }
    trackIds.add(id);
    const fileParts = [id];
    collectFileNames(track.gpx, fileParts);
    T.push([id, plain(track.name), asList(track.type).join(','), haystack(fileParts, track.name)]);
}
T.sort((a, b) => a[1].localeCompare(b[1], 'ru'));

// -------------------------------------------------------------- запись --

const index = {e: E, m: M, s: S, a: A, p: P, i: I, d: D, b: B, n: N, t: T};
// По записи на строку: diff в git остаётся читаемым, а размер почти тот же.
const toJson = obj => '{\n' + Object.entries(obj).map(([k, rows]) =>
    `"${k}": [\n` + rows.map(r => JSON.stringify(r)).join(',\n') + '\n]').join(',\n') + '\n}\n';
const json = toJson(index);

const zlib = require('zlib');
const kb = n => (n / 1024).toFixed(0) + ' КБ';
console.log(`событий ${E.length}, карт ${M.length}, серий ${S.length}, ` +
    `картографов ${A.length}, начальников дистанций ${P.length}, мест ${I.length}, ` +
    `документов и правил ${D.length}, книг и статей ${B.length}, ` +
    `номеров журналов и газет ${N.length}, маршрутов ${T.length}; ` +
    `в тексте журналов и газет страниц ${pageCount}, слов ${textW.length}`);
function writeIndex(file, json) {
    const name = path.relative(REPO, file);
    console.log(`${name}: размер ${kb(Buffer.byteLength(json))}, gzip ${kb(zlib.gzipSync(json).length)}`);
    const old = fs.existsSync(file) ? fs.readFileSync(file, 'utf8') : null;
    if (old === json) console.log(`${name}: изменений нет`);
    else if (DRY) console.log(`${name}: будет записан (пробный запуск)`);
    else {
        fs.writeFileSync(file, json, 'utf8');
        console.log(`${name}: записан`);
    }
}
writeIndex(OUT, json);
writeIndex(path.join(path.dirname(OUT), 'search-text-index.json'), toJson({n: textN, w: textW}));

const report = problems.length ? `подозрительные данные (${problems.length}):\n` + problems.map(p => '  ' + p).join('\n') + '\n' : '';
if (REPORT) {
    fs.writeFileSync(REPORT, report || 'подозрительных данных нет\n', 'utf8');
    if (problems.length) console.log(`подозрительные данные: ${problems.length}, список — в ${REPORT}`);
} else if (report) {
    console.log(report);
}
