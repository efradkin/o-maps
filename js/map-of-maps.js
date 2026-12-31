/*
 * «Карта карт» (map-of-maps.html): карты O-Maps и карты, трансляции из других источников.
 *
 * Страница построена на общей основе карт сайта (map-build.js + main.js), как all.html:
 *   - карты all.html (oMaps страницы) показываются полноценно — картинками, штатно (слой omaps);
 *   - карты стартов (momStartMaps страницы: maps-starts-*.js со starts.html, которых нет на
 *     all.html) — маркерами starts, карточка — обычная карточка карты (buildMapPopup);
 *   - ostuff — карты O-Stuff (maps.o-stuff.net) из js/map-of-maps-ostuff.js (oStuffMaps, его
 *     обновляет tools/update_ostuff.py); карта без привязки — в месте старта календаря с её
 *     номером в поле o_stuff;
 *   - ogps, rg, livelox — старты календаря страницы (oEvents) с O-GPS-Center, RouteGadget, Livelox;
 *     в ogps ещё и все остальные трансляции O-GPS-Center из js/map-of-maps-ogps.js (oGpsBroadcasts,
 *     его обновляет tools/update_ogps.py): кроме указанных в o_gps стартов и карт O-Maps (и трансляций
 *     с той же картой в тот же день), тестов, копий и моделей; трансляции одного дня с одной картой —
 *     один маркер.
 *   Все маркеры строятся в браузере при загрузке: новые карты и старты видны сразу.
 *
 * Файл подключается ДО map-build.js: объявляет pageContextmenuItems (меню по правой кнопке:
 * без пунктов годов, полноразмеров и редактирования; «Показать все источники» / «Очистить
 * источники» вместо пунктов ориентов), pageOverlayContents (слои маркеров в штатном
 * переключателе слоёв, вместо десятилетий — их заменяет слайдер) и pageMapFilter (годы и текст
 * для карт-картинок, см. isMapAcceptable в map-build.js). initMapOfMaps() вызывается ПОСЛЕ
 * main.js, когда есть map и layerControl. pageSearchItems — записи маркеров в штатном поиске.
 *
 * Фильтры:
 *   слайдер годов — как на starts.html (rSlider); галочка «Диапазон» — своя у этой страницы
 *     (localStorage REGION_KEY + '.single', не зависит от starts.html); значение слайдера хранится в localStorage
 *     (REGION_KEY + '.years', для одного года — '.years.single'), по умолчанию 2010 — текущий год. Записи и карты без года видны,
 *     только когда левый край слайдера — самый ранний год;
 *   фильтр по тексту — по всем картам и маркерам: все поля описания и имена авторов,
 *     стартов (серий), владельцев, начальников дистанций («чегар» — все карты Чегаровских).
 *   галочки «Ориент»/«Рогейн» — первые слои переключателя (localStorage REGION_KEY + '.kinds',
 *     рогейн по умолчанию выключен). Группы карт сайта (город, лес, …) в переключатель не попадают.
 *   включённые источники хранятся в localStorage (REGION_KEY + '.sources'), как и «Ориент»/«Рогейн».
 * Параметры адреса: q (текст фильтра);
 *   type=ORIENT,ROGAINE — какие из галочек «Ориент»/«Рогейн» включены;
 *   source=omaps,starts,ostuff,ogps,rg,livelox — какие источники включены.
 *   type и source задают галочки слоёв, но в браузере не сохраняются: пока параметр есть в адресе,
 *   клики по этим галочкам меняют параметр в адресе, а не localStorage.
 */
let pageOverlayContents;
let pageMapFilter;
let pageSearchItems;
let pageContextmenuItems;
let initMapOfMaps;
let momTimelineSwitch;

(function () {
    'use strict';

    // maps — карты-картинки O-Maps (oMaps страницы), остальные — маркеры.
    // header и logo — для карточки в стиле карточки карты O-Maps.
    const SOURCES = [
        {key: 'omaps', title: 'Карты O-Maps', color: '#2e7d32', icon: 'favicon.png', hint: 'карты O-Maps (как на all.html)'},
        {key: 'starts', title: 'Карты стартов', color: '#2e7d32', icon: 'favicon.png', hint: 'карты стартов O-Maps (как на starts.html)'},
        {key: 'ostuff', title: 'O-Stuff', color: '#ef6c00', icon: 'images/o-stuff.webp', hint: 'архив карт maps.o-stuff.net',
            header: 'O-STUFF', logo: 'logo/o-stuff.webp'},   // logo — по умолчанию, если у старта/организатора нет своего
        {key: 'ogps', title: 'O-GPS-Center', color: '#1565c0', icon: 'images/o-gps.gif', hint: 'GPS-трансляции O-GPS-Center (и старты календаря O-Maps с ними)',
            header: 'O-GPS-CENTER', logo: 'logo/o-gps-ad.gif'},
        {key: 'rg', title: 'RouteGadget', color: '#8e24aa', icon: 'images/rg2.webp', hint: 'события календаря O-Maps с RouteGadget',
            header: 'ROUTEGADGET', logo: 'logo/rg2.gif'},
        {key: 'livelox', title: 'Livelox', color: '#c62828', icon: 'images/livelox.webp', hint: 'события календаря O-Maps с Livelox',
            header: 'LIVELOX', logo: 'logo/livelox.webp'},
    ];
    const SRC = Object.fromEntries(SOURCES.map(s => [s.key, s]));
    const MARKER_SOURCES = SOURCES.filter(s => s.key !== 'omaps');

    const OSTUFF_MAP_URL = 'https://maps.o-stuff.net/ru/show_map.php?map=';
    const OGPS_MEMBERS_URL = 'https://o-gps-center.ru/manage2/events/view/';
    // адрес картинки из oGpsBroadcasts: имя файла в /newmaps/ или путь от корня сайта ('/…')
    const ogpsImage = f => 'https://viewer.o-gps-center.ru' + (f.startsWith('/') ? '' : '/newmaps/') + f;
    const DEFAULT_VIEW = {center: [57.5, 38], zoom: 5};
    const DEFAULT_FROM = 2010;
    const THIS_YEAR = new Date().getFullYear();
    const STORE_KEY = (typeof REGION_KEY !== 'undefined' ? REGION_KEY : 'map-of-maps') + '.years';
    // было ли сохранённое положение карты (main.js хранит его в localStorage под REGION_KEY)
    const MOM_SAVED_STATE = typeof REGION_KEY !== 'undefined' && !!localStorage.getItem(REGION_KEY + '.mapState');

    // --- записи маркеров ------------------------------------------------------------

    const yearOf = d => {
        const m = /^(\d{4})/.exec(String(d ?? ''));
        return m ? Number(m[1]) : 0;
    };
    const lower = s => String(s ?? '').toLocaleLowerCase('ru').replaceAll('ё', 'е');

    // Записи маркеров строит initMapOfMaps (нужны карты и календарь страницы):
    //   {src, lat, lon, year, date, rog, text, map | os | evt}
    //   map — карта старта, os — строка oStuffMaps, evt — старт календаря.
    const records = [];

    // Границы слайдера: initMapOfMaps расширяет их по маркерам и картам.
    let MIN_YEAR = THIS_YEAR;
    let MAX_YEAR = THIS_YEAR;

    // --- карточка ----------------------------------------------------------------

    const esc = htmlEscape;
    const ddmmyyyy = d => {
        const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(d ?? ''));
        return m ? `${m[3]}.${m[2]}.${m[1]}` : String(d ?? '');
    };
    const ext = (url, text) => `<a href="${esc(url)}" target="_blank" rel="noopener">${esc(text)}</a>`;
    const eventUrl = id => `event.html?id=${encodeURIComponent(id)}`;
    const infoLink = (url, title) => ` <a class="map-info-link" href="${esc(url)}" title="${esc(title)}">🔗</a>`;

    // Карточка маркера — как карточка карты O-Maps (buildMapPopup в main.js): шапка с именем
    // сервиса и видом, логотип сервиса, название, черта, описание.
    // logos — свои логотипы (старта календаря, организатора); нет своих — логотип сервиса.
    // Несколько — карусель, как у карточки карты O-Maps.
    function serviceCard(rec, title, info, logos = []) {
        const s = SRC[rec.src];
        let html = `<div class="popup-header popup-left-header">O-MAPS, ${esc(s.header)}</div>`;
        html += `<div class="popup-header popup-right-header">${rec.rog ? 'РОГЕЙН' : 'ОРИЕНТ'}</div>`;
        // свои логотипы и логотипы по названию; нет ни тех, ни других — логотип сервиса
        const own = [...new Set([...logos, ...nameLogos(rec)])];
        const all = own.length ? own : [s.logo];
        html += buildPopupLogo(all, all.length > 1 && !isMobile);
        html += isMobile ? '<br /><div class="mobile-popup-text">' : '<div class="popup-text">';
        html += `<b>${title}</b><hr />${info}</div>`;
        return html;
    }

    // Логотипы по названию (решение Triton): добавляются к уже выбранным, для любого источника.
    // Правило: re — регулярное выражение для названия; owner — владелец из owners.js или start — старт
    // (серия) из starts.js: логотипы — как у записи с таким owner/start (logoList: логотип старта, его
    // региона, владельца); rog — только для рогейна (true), только для ориента (false) или для всех (нет).
    // слова — с начала слова; «чип» — целым словом (ЧиП), «России» — целым словом (не «Российский азимут»)
    const COMP = '(?<![\\p{L}])(?:чемпионат|кубок|первенств|чип(?![\\p{L}]))';
    const RUS = 'россии(?![\\p{L}])';
    const SPB = '(?:(?<![\\p{L}])спб(?![\\p{L}])|петербург)';
    // «Кубок мира», «Чемпионат Европы» — подряд (не «Кубок Яркого Мира»)
    const WORLD_RE = /(?<![\p{L}])(?:чемпионат|кубок|первенств)\p{L}*\s+(?:мира|европы)(?![\p{L}])|(?<![\p{L}])(?:woc|eoc|wrc|erc|jwoc|ejoc|wmtboc|emtboc|world\s+cup|world\s+championships?|european\s+championships?)(?![\p{L}])/iu;
    const NAME_LOGO_RULES = [
        {re: new RegExp(`${COMP}[^|]*?${RUS}|${RUS}[^|]*?${COMP}`, 'iu'), owner: 'FSOR', rog: false},
        {re: new RegExp(`${COMP}[^|]*?${SPB}|${SPB}[^|]*?${COMP}`, 'iu'), owner: 'SFSO_SPB'},
        {re: new RegExp(`${COMP}[^|]*?ленинградск|ленинградск[^|]*?${COMP}`, 'iu'), owner: 'SFSO_LO'},
        {re: new RegExp(`${COMP}[^|]*?москв|москв[^|]*?${COMP}`, 'iu'), owner: 'FSO_MSK'},
        // рогейн: чемпионат/кубок России — Федерация рогейна России (старт RRC)
        {re: new RegExp(`${COMP}[^|]*?${RUS}|${RUS}[^|]*?${COMP}`, 'iu'), start: 'RRC', rog: true},
        // чемпионаты и кубки мира и Европы: ориент — IOF, рогейн — IRF
        {re: WORLD_RE, owner: 'IOF', rog: false},
        {re: WORLD_RE, owner: 'IRF', rog: true},
    ];
    // названия записи маркера: O-Stuff, трансляции O-GPS, старт календаря или карта; через « | »,
    // правила ищут слова в пределах одного названия ([^|])
    const recNames = rec => [rec.os?.[4], ...(rec.og ?? []).map(b => b[4]), ...(rec.extraOg ?? []).map(b => b[4]),
        rec.evt ? stripTags(String(rec.evt.name ?? '')) : ''].filter(Boolean).join(' | ');
    // Серии из starts.js с логотипом (решение Triton): название серии (name без ссылок и скобок или
    // short, от 4 букв) целым словом в названии записи — логотип серии, если маркер в регионе серии.
    // Серия без region — в СПб/ЛО. Регион по координатам маркера: SERIES_BOXES; ALWAYS — всегда;
    // у остальных регионов — маркер вне СПб/ЛО и Москвы/МО.
    const SERIES_BOXES = {
        SPB: [58.3, 61.8, 27.5, 35.8],     // СПб и Ленинградская обл.: широта от–до, долгота от–до
        MSK: [54.2, 57.0, 35.1, 40.3],     // Москва и Московская обл.
        PSKOV: [55.7, 58.3, 27.3, 31.6],   // Псковская обл. (без пересечения с ЛО)
    };
    const SERIES_ALWAYS = new Set(['KARELIA']);   // ККК — всегда (решение Triton)
    const inBox = (b, lat, lon) => lat >= b[0] && lat <= b[1] && lon >= b[2] && lon <= b[3];
    function inSeriesRegion(region, lat, lon) {
        if (SERIES_ALWAYS.has(region)) return true;
        if (SERIES_BOXES[region]) return inBox(SERIES_BOXES[region], lat, lon);
        return !inBox(SERIES_BOXES.SPB, lat, lon) && !inBox(SERIES_BOXES.MSK, lat, lon);
    }
    let seriesRules = null;
    function buildSeriesRules() {
        const rules = [];
        const escRe = t => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        for (const [key, st] of Object.entries(typeof starts !== 'undefined' ? starts : {})) {
            if (!st?.logo) continue;
            const names = [...new Set([st.name, st.short].map(n => stripTags(String(n ?? '')).replace(/\s*\([^)]*\)/g, '').trim())
                .filter(n => n.length >= 4))];
            if (!names.length) continue;
            rules.push({key, region: st.region || 'SPB',
                re: new RegExp(`(?<![\\p{L}\\d])(?:${names.map(escRe).join('|')})(?![\\p{L}])`, 'iu')});
        }
        return rules;
    }
    function nameLogos(rec) {
        const names = recNames(rec);
        const out = [];
        seriesRules ??= buildSeriesRules();
        for (const r of seriesRules) {
            if (r.re.test(names) && inSeriesRegion(r.region, rec.lat, rec.lon)) out.push(...logoList({start: r.key}).map(l => 'logo/' + l));
        }
        for (const r of NAME_LOGO_RULES) {
            if (r.rog !== undefined && r.rog !== !!rec.rog) continue;
            if (!r.re.test(names)) continue;
            const like = r.start ? {start: r.start} : {owner: r.owner};
            if (r.start ? typeof starts === 'undefined' || !starts[r.start] : typeof owners === 'undefined' || !owners[r.owner]) continue;
            out.push(...logoList(like).map(l => 'logo/' + l));
        }
        return out;
    }

    // Карточки всех сервисов — как карточка карты O-Maps (buildMapPopup): заголовок
    // «место (год) 🔗», под чертой первой строкой «дата, название» (как старты у карты O-Maps),
    // дальше поля по строке («Метка: значение»), последней строкой — ссылка на страницу записи.
    const cardTitle = (place, year, link) => esc(place) + (year ? `&nbsp;(${year})` : '') + link;
    const dateLine = (date, nameHtml) => {
        const d = /^\d{4}-\d{2}-\d{2}/.test(date ?? '') ? buildEventDate({date: date.slice(0, 10)}, true, true) : (date ?? '');
        return d || nameHtml ? [d && `<b>${d}</b>`, nameHtml].filter(Boolean).join(', ') + '<br />' : '';
    };
    const eventDateText = e => e.date ? buildEventDate(e, true, true) : String(e.year ?? '');
    const line = (label, value) => value ? `${label}: ${value}.<br />` : '';

    function cardHtml(rec) {
        if (rec.map) {
            // карта старта — обычная карточка O-Maps
            const m = rec.map;
            if (!m.area && m.bounds?.length >= 3) m.area = getMapArea(m.bounds.slice(0, 3).map(b => L.latLng(b)));
            // «Скрыть эту карту» прячет картинку, а у карты старта её нет
            return buildMapPopup(m).replace(/(<br \/>)?<div class="hide-map-link">[\s\S]*?<\/div>/, '');
        }
        let info = '';
        const evt = rec.evt;
        if (rec.src === 'ostuff') {
            const [id, , , , title, user, kind, country, area, discipline, distance, org, results] = rec.os;
            const mapUrl = OSTUFF_MAP_URL + id;
            const name = title || 'Карта ' + id;
            const head = cardTitle([area, country].filter(Boolean).join(', ') || name, rec.year,
                ` <a class="map-info-link" href="${esc(mapUrl)}" target="_blank" rel="noopener" title="Карта на O-Stuff">🔗</a>`);
            info += dateLine(rec.date, `<b>${esc(name)}</b>`);
            info += line('Организатор', esc(org));
            // вид («Соревнования», «Тренировка») — не начало предложения, с маленькой буквы
            const kindText = kind ? kind.charAt(0).toLowerCase() + kind.slice(1) : '';
            info += line('Дистанция', [discipline, distance, kindText].filter(Boolean).map(esc).join(', '));
            if (results) {
                info += /^https?:\/\//i.test(results) ? `Результаты - ${ext(results, 'тут')}.<br />` : line('Результаты', esc(results));
            }
            info += line('Загрузил', esc(user));
            if (rec.fromCalendar) info += 'Место — по старту в календаре O-Maps.<br />';
            if (evt) info += `Старт на O-Maps - <a href="${eventUrl(evt.id)}">тут</a>.<br />`;
            info += `Карта на O-Stuff - ${ext(mapUrl, 'тут')}.`;
            // логотип: старта календаря (как у карт O-Maps), иначе — организатора, иначе — O-Stuff
            const logos = evt ? logoList(evt).map(l => 'logo/' + l) : [];
            const own = organizerLogo(org);
            if (own && !logos.length) logos.push(own);
            return serviceCard(rec, head, info, logos);
        }
        if (rec.og) {
            // трансляции O-GPS-Center без старта в календаре: одна или несколько (один день, одна карта)
            const og = rec.og;
            const url = id => O_GPS_CENTER_PREFIX + id + '/';
            const head = cardTitle(og[0][4] || 'Трансляция ' + og[0][0], rec.year,
                ` <a class="map-info-link" href="${esc(url(og[0][0]))}" target="_blank" rel="noopener" title="Трансляция на O-GPS-Center">🔗</a>`);
            info += dateLine(rec.date, '');   // время начала трансляции не показываем (решение Triton)
            const items = og.map(b => ({id: b[0], label: og.length > 1 ? b[4] || String(b[0]) : 'тут'}));
            info += ogpsLines(items, `${esc(SRC.ogps.title)} - ${items.map(it => ext(url(it.id), it.label)).join(', ')}.<br />`);
            info = info.replace(/<br \/>$/, '');
            return serviceCard(rec, head, info);
        }
        // трансляция старта календаря или карты O-Maps (rec.isMap)
        // 🔗 в заголовке карты — её страница (map.html), нижняя строка — карта на общей карте (all.html)
        const pageUrl = rec.isMap ? `map.html?map=${encodeURIComponent(getMapName(evt))}` : eventUrl(evt.id);
        const bottomUrl = rec.isMap ? `all.html?map=${encodeURIComponent(getMapName(evt))}` : pageUrl;
        const pageName = rec.isMap ? 'Карта на O-Maps' : 'Старт на O-Maps';
        let head;
        if (rec.isMap) {
            // карта O-Maps: заголовок — как у неё самой (название (год)), строка — дата и описание
            head = cardTitle(stripTags(String(evt.name ?? getMapName(evt))), rec.year, infoLink(pageUrl, pageName));
            info += dateLine(/^\d{4}$/.test(rec.date) ? '' : rec.date, evt.info ? esc(stripTags(String(evt.info))) : '');
        } else {
            // старт календаря: заголовок — место (год), строка — дата и название старта (ссылка)
            const name = stripTags(String(evt.name ?? ''));
            head = cardTitle(stripTags(String(evt.place ?? '')) || name, rec.year, infoLink(pageUrl, pageName));
            info += dateLine(eventDateText(evt), buildEventPageTitle(evt));
        }
        // ссылки без подписи — «тут» (или 1, 2, …), с подписями (дни, группы) — подписями
        const links = SOURCE_LINKS[rec.src](evt);
        // у трансляций O-GPS без подписи (массив номеров) подпись — название трансляции из oGpsBroadcasts
        const extra = rec.src === 'ogps' ? rec.extraOg ?? [] : [];
        const plainLabel = (url, i, a) => a.length === 1 && !extra.length ? 'тут' :
            (rec.src === 'ogps' && ogpsBroadcast(ogpsId(url))?.[4]) || String(i + 1);
        const plain = links.filter(([label]) => !label).map(([, url], i, a) => ext(url, plainLabel(url, i, a)));
        const labelled = links.filter(([label]) => label).map(([label, url]) => ext(url, label));
        const all = [...plain, ...labelled];
        if (rec.src === 'ogps') {
            // карты, дистанции и участники — по oGpsBroadcasts, с теми же подписями, что у ссылок
            const items = [...links.filter(([label]) => !label).map(([, u], i, a) => [plainLabel(u, i, a), u]),
                ...links.filter(([label]) => label)]
                .map(([label, u]) => ({label, id: ogpsId(u)}))
                .filter(it => it.id);
            // трансляции того же дня в том же месте, которых нет в o_gps, — с их названиями
            const more = extra.map(b => ({id: b[0], label: b[4] || String(b[0])}));
            all.push(...more.map(it => ext(O_GPS_CENTER_PREFIX + it.id + '/', it.label)));
            info += ogpsLines([...items, ...more], all.length ? `${esc(SRC.ogps.title)} - ${all.join(', ')}.<br />` : '');
        } else if (all.length) info += `${esc(SRC[rec.src].title)} - ${all.join(', ')}.<br />`;
        // у карты O-Maps нижняя строка ведёт на all.html (🔗 — на map.html); у старта календаря её нет:
        // на event.html ведут и 🔗, и название старта (решение Triton)
        if (rec.isMap) info += `${pageName} - <a href="${bottomUrl}">тут</a>.`;
        else info = info.replace(/<br \/>$/, '');
        // логотип: старта календаря или карты (как у O-Maps), иначе — сервиса
        return serviceCard(rec, head, info, logoList(evt).map(l => 'logo/' + l));
    }

    // Строки карточки O-GPS по oGpsBroadcasts: «O-GPS-Center», «Участники», «Карта» (картинка карты; у одной трансляции — и
    // «с дистанцией»), «Карты» (если у трансляций разные карты), «Дистанции», «Участники».
    // items — [{id, label}]: номер трансляции и подпись ссылки ('тут' у единственной).
    let ogById = null;
    const ogpsBroadcast = id => {
        ogById ??= new Map((typeof oGpsBroadcasts !== 'undefined' ? oGpsBroadcasts : []).map(b => [b[0], b]));
        return ogById.get(id);
    };
    // центр карты первой трансляции из значения o_gps, у которой в oGpsBroadcasts есть углы
    function ogpsPoint(v) {
        const ids = new Set();
        ogpsIds(v, ids);
        for (const id of ids) {
            const b = ogpsBroadcast(id)?.[1];
            if (Array.isArray(b) && b.length >= 3) return [(b[1][0] + b[2][0]) / 2, (b[1][1] + b[2][1]) / 2];
        }
        return null;
    }
    // номер трансляции из адреса …/viewer/event/N/ или из самого номера
    const ogpsId = u => Number((/\/event\/(\d+)/.exec(u) || /^\s*(\d+)\s*$/.exec(u) || [])[1]) || 0;
    // Порядок строк (решение Triton): O-GPS-Center (head — готовая строка ссылок), Участники, Карта, Дистанции.
    function ogpsLines(items, head = '') {
        if (!items.length) return head;
        const one = items.length === 1;
        const rows = items.map(it => ({...it, b: ogpsBroadcast(it.id)}));
        let html = head;
        html += `Участники - ${rows.map(r => ext(OGPS_MEMBERS_URL + r.id, r.label)).join(', ')}.<br />`;
        const withMap = rows.filter(r => r.b?.[5]);
        const maps = [...new Set(withMap.map(r => r.b[5]))];
        if (maps.length === 1) {
            const links = [ext(ogpsImage(maps[0]), 'тут')];
            if (one && rows[0].b?.[6]) links.push(ext(ogpsImage(rows[0].b[6]), 'с дистанцией'));
            html += `Карта - ${links.join(', ')}.<br />`;
        } else if (maps.length > 1) {
            html += `Карты - ${withMap.map(r => ext(ogpsImage(r.b[5]), r.label)).join(', ')}.<br />`;
        }
        const courses = rows.filter(r => r.b?.[6]);
        if (!one && courses.length) html += `Дистанции - ${courses.map(r => ext(ogpsImage(r.b[6]), r.label)).join(', ')}.<br />`;
        return html;
    }

    // Логотип организатора карты O-Stuff (поле «Организатор» на O-Stuff — свободный текст).
    // Сначала — таблица ORGANIZER_LOGOS (её пополнять: 'название в нижнем регистре': 'файл в logo/'),
    // затем — владельцы карт O-Maps с логотипом (owners.js), чьё название совпало с организатором.
    const ORGANIZER_LOGOS = {
    };
    const organizerNorm = t => lower(stripTags(String(t ?? ''))).replace(/["«»„“”']/g, '').replace(/\s+/g, ' ').trim();
    let ownerLogos = null;
    const organizerLogoCache = new Map();
    function organizerLogo(org) {
        const o = organizerNorm(org);
        if (o.length < 3) return '';
        if (organizerLogoCache.has(o)) return organizerLogoCache.get(o);
        let logo = ORGANIZER_LOGOS[o] ? 'logo/' + ORGANIZER_LOGOS[o] : '';
        if (!logo && typeof owners !== 'undefined') {
            ownerLogos ??= Object.values(owners).filter(w => w.logo).map(w => ({
                logo: 'logo/' + (Array.isArray(w.logo) ? w.logo[0] : w.logo),
                names: [w.title, w.short, String(w.name ?? '').split(/,\s*<a|\s+-\s+<a|\s*\[/)[0]]
                    .map(organizerNorm).filter(n => n.length >= 3),
            }));
            const hit = ownerLogos.find(w => w.names.some(n => n === o || (n.length >= 5 && o.includes(n)) || (o.length >= 5 && n.includes(o))));
            logo = hit ? hit.logo : '';
        }
        organizerLogoCache.set(o, logo);
        return logo;
    }

    // ссылки трансляций старта: [[подпись или '', адрес], …] (функции utils.js)
    const linkPairs = obj => typeof obj === 'string' ? [['', obj]] :
        Object.entries(obj ?? {}).map(([k, v]) => [k.replace(/\u200b/g, ''), String(v)]);
    const noSourceLabel = ([label, url]) => [/^(Livelox|RouteGadget)$/.test(label) ? '' : label, url];
    const SOURCE_LINKS = {
        ogps: e => {
            const v = e.o_gps;
            const url = id => /^https?:\/\//i.test(String(id)) ? String(id) : O_GPS_CENTER_PREFIX + id;
            if (Array.isArray(v)) {
                const ids = v.filter(x => x !== '' && x != null);
                // подпись — название трансляции из oGpsBroadcasts, если она там есть
                return ids.map((id, i) => [ids.length > 1 ? ogpsBroadcast(ogpsId(String(id)))?.[4] || `O-GPS ${i + 1}` : '', url(id)]);
            }
            if (v && typeof v === 'object') return Object.entries(v).filter(([, id]) => id !== '' && id != null).map(([k, id]) => [k, url(id)]);
            return [['', url(v)]];
        },
        rg: e => linkPairs(getRouteGadgetLinks(e)).map(noSourceLabel),
        livelox: e => linkPairs(getLiveloxLinks(e)).map(noSourceLabel),
    };
    const SOURCE_FIELDS = {ogps: 'o_gps', rg: 'rg', livelox: 'livelox'};

    // --- состояние фильтров ---------------------------------------------------------------

    const params = new URLSearchParams(location.search);
    // «Диапазон» снят — один год. Хранится отдельно от общего 'timeline' (starts.html).
    const SINGLE_KEY = (typeof REGION_KEY !== 'undefined' ? REGION_KEY : 'map-of-maps') + '.single';
    const single = () => localStorage.getItem(SINGLE_KEY) === 'true';
    momTimelineSwitch = function () {
        localStorage.setItem(SINGLE_KEY, String(!single()));
        location.reload();
    };

    // Диапазон и один год (режим без «Диапазона») хранятся отдельно: переключение режима
    // не портит сохранённый диапазон.
    const storeKey = () => single() ? STORE_KEY + '.single' : STORE_KEY;
    function initialYears() {
        const fromP = Number(params.get('from')), toP = Number(params.get('to'));
        if (fromP || toP) return [fromP || toP, toP || fromP];
        const saved = (localStorage.getItem(storeKey()) || '').split(',').map(Number);
        if (saved[0] && saved[1]) return saved;
        return single() ? [THIS_YEAR, THIS_YEAR] : [DEFAULT_FROM, THIS_YEAR];
    }
    const [from0, to0] = initialYears();
    // галочки «Ориент» и «Рогейн»: localStorage REGION_KEY + '.kinds' ('orient,rogaine')
    const KINDS_KEY = (typeof REGION_KEY !== 'undefined' ? REGION_KEY : 'map-of-maps') + '.kinds';
    const savedKinds = localStorage.getItem(KINDS_KEY);
    // включённые источники: localStorage REGION_KEY + '.sources' ('omaps,starts,ostuff,…');
    // старый ключ '.src' (с прежними именами maps/omaps) не читается
    const SRC_KEY = (typeof REGION_KEY !== 'undefined' ? REGION_KEY : 'map-of-maps') + '.sources';
    const savedSrc = localStorage.getItem(SRC_KEY);
    // параметры адреса type и source (см. шапку): пустой или нераспознанный — как будто его нет
    const listParam = name => (params.get(name) || '').split(',').map(v => v.trim().toLowerCase()).filter(Boolean);
    const SOURCE_ALIASES = {'o-maps': 'omaps', 'o-stuff': 'ostuff', 'o-gps': 'ogps', 'o-gps-center': 'ogps', 'routegadget': 'rg'};
    const urlKinds = listParam('type').filter(v => v === 'orient' || v === 'rogaine');
    const urlSrc = listParam('source').map(v => SOURCE_ALIASES[v] ?? v).filter(k => SRC[k]);
    // NONE / none — все галочки группы выключены (так пишет адрес, если выключить всё)
    const kindsFromUrl = urlKinds.length > 0 || listParam('type').includes('none');
    const srcFromUrl = urlSrc.length > 0 || listParam('source').includes('none');
    const state = {
        src: new Set(srcFromUrl ? urlSrc : savedSrc != null ? savedSrc.split(',').filter(k => SRC[k]) : SOURCES.map(s => s.key)),
        from: Math.min(from0, to0),
        to: Math.max(from0, to0),
        q: params.get('q') ?? '',
        orient: kindsFromUrl ? urlKinds.includes('orient') : savedKinds == null || savedKinds.split(',').includes('orient'),
        // по умолчанию выключен
        rogaine: kindsFromUrl ? urlKinds.includes('rogaine') : savedKinds != null && savedKinds.split(',').includes('rogaine'),
    };
    const kindPasses = rog => rog ? state.rogaine : state.orient;

    function writeState() {
        localStorage.setItem(storeKey(), `${state.from},${state.to}`);
        const kinds = [state.orient && 'orient', state.rogaine && 'rogaine'].filter(Boolean);
        const srcList = SOURCES.map(s => s.key).filter(k => state.src.has(k));
        const p = new URLSearchParams(location.search);
        for (const k of ['src', 'from', 'to', 'q', 'view', 'kind']) p.delete(k);
        if (state.q.trim()) p.set('q', state.q.trim());
        // заданное адресом (type, source) остаётся в адресе и в браузере не запоминается
        if (kindsFromUrl) p.set('type', kinds.join(',').toUpperCase() || 'NONE');
        else localStorage.setItem(KINDS_KEY, kinds.join(','));
        if (srcFromUrl) p.set('source', srcList.join(',') || 'none');
        else localStorage.setItem(SRC_KEY, srcList.join(','));
        const s = p.toString().replaceAll('%2C', ',');
        history.replaceState(null, '', location.pathname + (s ? '?' + s : '') + location.hash);
    }

    const queryWords = () => lower(state.q).split(/\s+/).filter(Boolean);

    function yearPasses(y) {
        if (!y) return state.from <= MIN_YEAR;   // год неизвестен — только когда слайдер с самого начала
        return y >= state.from && y <= state.to;
    }

    // ignoreSrc — без учёта выбранных слоёв (для чисел у слоёв)
    function passes(rec, ignoreSrc, words = queryWords()) {
        if (!ignoreSrc && !state.src.has(rec.src)) return false;
        if (!yearPasses(rec.year) || !kindPasses(rec.rog)) return false;
        return words.every(w => rec.text.includes(w));
    }

    // --- карты-картинки (oMaps): годы и текст ------------------------------------------------

    const personName = rec => stripTags(String(rec?.name ?? '').split(/,\s*<a|\s+-\s+<a/)[0]).replace(/[,\s-]+$/, '');
    const SKIP_KEYS = new Set(['bounds', 'url', 'link', 'local_link', 'zindex', 'layer', 'outline', 'groups',
        'ageGroups', 'ageFreeGroups', 'loaded', 'docs', 'reskeep', 'livelox', '_momText', '_momRog']);
    const asList = v => v == null ? [] : (Array.isArray(v) ? v : [v]);

    // у старта календаря пропускаем ещё адреса трансляций, протоколов, фото и т. п.
    const EVENT_SKIP_KEYS = new Set([...SKIP_KEYS, 'coord', 'iconSize', 'image', 'logo', 'foto', 'me', 'strava',
        'orgeo', 'o_reg', 'o_gps', 'rg', 'gps', 'res', 'reg', 'bulletin', 'photo', 'video', 'publish', 'maps', 'track']);

    function collect(value, out, key, skip = SKIP_KEYS) {
        if (value == null || skip.has(key)) return;
        if (typeof value === 'string' || typeof value === 'number') {
            const v = String(value);
            if (!/^(https?:|\.{0,2}\/|mailto:)/i.test(v)) out.push(v);
        } else if (Array.isArray(value)) {
            value.forEach(v => collect(v, out, undefined, skip));
        } else if (typeof value === 'object' && !(value instanceof L.Layer)) {
            for (const [k, v] of Object.entries(value)) collect(v, out, k, skip);
        }
    }

    function mapText(m, skip = SKIP_KEYS) {
        if (m._momText === undefined) {
            const out = [];
            collect(m, out, undefined, skip);
            for (const c of asList(m.author)) if (typeof authors !== 'undefined' && authors[c]) out.push(personName(authors[c]));
            for (const c of asList(m.planner)) if (typeof planners !== 'undefined' && planners[c]) out.push(personName(planners[c]));
            for (const c of asList(m.start)) if (typeof starts !== 'undefined' && starts[c]) out.push(starts[c].name ?? '', starts[c].short ?? '');
            for (const c of asList(m.owner)) if (typeof owners !== 'undefined' && owners[c]) out.push(owners[c].title ?? owners[c].name ?? '', owners[c].short ?? '');
            out.push(getMapName(m) ?? '');
            m._momText = lower(out.join(' ').replace(/<[^>]*>/g, ' '));
        }
        return m._momText;
    }

    const mapYear = m => {
        const y = Number(m.correct || year(m)) || 0;
        return y >= 1900 ? y : 0;
    };

    // карта O-Maps — рогейн по type или по старту/владельцу с rogaine: true
    // (как в tools/build_map_of_maps.js)
    function mapIsRogaine(m) {
        if (m._momRog === undefined) {
            m._momRog = asList(m.type).includes('ROGAINE') ||
                asList(m.start).some(c => typeof starts !== 'undefined' && starts[c]?.rogaine) ||
                asList(m.owner).some(c => typeof owners !== 'undefined' && owners[c]?.rogaine);
        }
        return m._momRog;
    }

    function mapPasses(m, words = queryWords()) {
        if (!yearPasses(mapYear(m)) || !kindPasses(mapIsRogaine(m))) return false;
        return !words.length || words.every(w => mapText(m).includes(w));
    }

    pageMapFilter = m => state.src.has('omaps') && mapPasses(m);

    // --- контекстное меню карты (правая кнопка) ---------------------------------------------

    // все источники включить или выключить: галочки слоёв — разом, apply() — один раз
    let batchLayers = false;
    function setAllSources(on) {
        if (typeof map === 'undefined' || !map) return;
        batchLayers = true;
        try {
            for (const s of SOURCES) {
                const layer = sourceLayers[s.key];
                if (!layer) continue;
                if (on && !map.hasLayer(layer)) map.addLayer(layer);
                if (!on && map.hasLayer(layer)) map.removeLayer(layer);
            }
        } finally {
            batchLayers = false;
        }
        state.src = new Set(on ? SOURCES.map(s => s.key) : []);
        apply();
    }

    // пункты общего меню (map-build.js) — по именам их функций из main.js
    const MENU_DROP = new Set(['showAllAges', 'clearAges', 'fullSizeSwitch', 'editModeSwitch']);
    const MENU_REPLACE = {
        showAllOrients: {text: 'Показать все источники', callback: () => setAllSources(true)},
        hideOrients: {text: 'Очистить источники', callback: () => setAllSources(false)},
    };
    pageContextmenuItems = function (items) {
        const out = [];
        for (const it of items) {
            const name = it === '-' ? '' : it.callback?.name;
            if (MENU_DROP.has(name)) continue;
            out.push(MENU_REPLACE[name] ? {...it, ...MENU_REPLACE[name]} : it);
        }
        // разделители: без двух подряд и без разделителя в конце
        return out.filter((it, i) => it !== '-' || (i < out.length - 1 && out[i + 1] !== '-'));
    };

    // --- слои маркеров в переключателе слоёв ------------------------------------------------
    // Слой источника пустой: он только хранит галочку. Маркеры всех источников - в одном
    // кластере (общие кластеры, цвет кластера по долям источников).

    const sourceLayers = {};
    const kindLayers = {};
    pageOverlayContents = function () {
        // Группы карт (город, парки, лес, специальные, необычные, рогейн), десятилетия, ООПТ
        // в переключатель не попадают: карты фильтруют галочки «Ориент»/«Рогейн», слайдер годов
        // и слой «Карты O-Maps». Сами группы всегда включены.
        for (const g of [cityGroup, parkGroup, forestGroup, specialGroup, funGroup, rogaineGroup,
            group2020th, group2010th, group2000th, group90th, groupRetro, groupUnknownYear]) {
            if (!activeLayers.includes(g)) activeLayers.push(g);
        }
        const c = {};
        for (const [key, title] of [['orient', 'Ориент'], ['rogaine', 'Рогейн']]) {
            const layer = L.layerGroup([]);
            layer.momKind = key;
            kindLayers[key] = layer;
            c[`<b>${title}</b>`] = layer;
        }
        SOURCES.forEach((s, i) => {
            const layer = L.layerGroup([]);
            layer.momSrc = s.key;
            sourceLayers[s.key] = layer;
            const label = `<span class="mom-src-label${i === 0 ? ' layer-separator' : ''}" title="${esc(s.hint)}">` +
                `<span class="mom-dot" style="--mom-c:${s.color}"><img src="${s.icon}" alt=""></span>${esc(s.title)} ` +
                `<small data-mom-count="${s.key}"></small></span>`;
            c[label] = layer;
        });
        return c;
    };

    // --- маркеры и кластеры ------------------------------------------------------------

    let cluster;

    function clusterIcon(c) {
        const counts = {};
        for (const m of c.getAllChildMarkers()) counts[m.options.src] = (counts[m.options.src] ?? 0) + 1;
        const total = c.getChildCount();
        let acc = 0;
        const stops = SOURCES.filter(s => counts[s.key]).map(s => {
            const a = acc;
            acc += counts[s.key] / total * 360;
            return `${s.color} ${a.toFixed(1)}deg ${acc.toFixed(1)}deg`;
        });
        const size = total < 10 ? 30 : total < 100 ? 36 : total < 1000 ? 42 : 48;
        return L.divIcon({
            html: `<div class="mom-cluster" style="background:conic-gradient(${stops.join(',')})"><span>${total}</span></div>`,
            className: 'mom-cluster-icon', iconSize: [size, size]
        });
    }

    // числа у слоёв; переключатель слоёв перерисовывает подписи при каждом включении слоя,
    // поэтому initMapOfMaps ставит их заново и после его перерисовки (_update)
    let counts = {};
    let shownMarkers = new Set();   // маркеры, которые сейчас в кластере
    function paintCounts() {
        for (const s of SOURCES) {
            document.querySelectorAll(`[data-mom-count="${s.key}"]`).forEach(el => { el.textContent = counts[s.key] ?? 0; });
        }
    }

    // Применить фильтры: маркеры и карты-картинки (loadMaps/syncMaps из main.js).
    function apply() {
        const words = queryWords();
        const bySrc = {};
        const shown = [];
        for (const r of records) {
            if (!passes(r, true, words)) continue;
            bySrc[r.src] = (bySrc[r.src] ?? 0) + 1;
            if (state.src.has(r.src)) shown.push(r);
        }
        bySrc.omaps = typeof oMaps !== 'undefined' ? oMaps.filter(m => mapPasses(m, words)).length : 0;
        if (cluster) {
            // только разница: убрать ставшие скрытыми и добавить ставшие видимыми,
            // остальные маркеры остаются на карте (без мигания всего слоя)
            const next = new Set(shown.map(r => r.marker));
            const remove = [...shownMarkers].filter(mk => !next.has(mk));
            const add = [...next].filter(mk => !shownMarkers.has(mk));
            if (remove.length) cluster.removeLayers(remove);
            if (add.length) cluster.addLayers(add);
            shownMarkers = next;
        }
        counts = bySrc;
        paintCounts();
        if (typeof loadMaps === 'function') loadMaps();
        if (typeof syncMaps === 'function') syncMaps();
        const shownMaps = typeof oMaps !== 'undefined' ? oMaps.filter(m => isMapAcceptable(m)).length : 0;
        const counter = document.getElementById('mom_counter');
        if (counter) counter.textContent = `Карт O-Maps: ${shownMaps}, маркеров: ${shown.length}`;
        writeState();
    }

    // --- фильтр по тексту: в переключателе слоёв, под слоями ---------------------------------

    function filtersHtml() {
        return `
            <div class="leaflet-control-layers-separator"></div>
            <div class="mom-h">Фильтр по тексту</div>
            <input type="search" id="mom_q" placeholder="название, место, автор, старт…" value="${esc(state.q)}">
            <div class="mom-counter" id="mom_counter"></div>`;
    }

    function bindFilters(el) {
        let timer = 0;
        el.querySelector('#mom_q').addEventListener('input', e => {
            clearTimeout(timer);
            timer = setTimeout(() => { state.q = e.target.value; apply(); }, 300);
        });
    }

    // --- слайдер годов: как на starts.html (rSlider) ----------------------------------------

    let yearSlider = null;

    function initYearSlider() {
        const el = document.getElementById('mom_year_slider');
        if (!el || typeof rSlider === 'undefined') return;
        el.parentElement.style.display = 'block';
        const years = [];
        for (let y = MIN_YEAR; y <= MAX_YEAR; y++) years.push(String(y));
        const clamp = y => Math.min(MAX_YEAR, Math.max(MIN_YEAR, y));
        state.from = clamp(state.from);
        state.to = clamp(state.to);
        if (single()) state.from = state.to;
        yearSlider = new rSlider({
            target: '#mom_year_slider',
            values: years,
            range: !single(),
            set: single() ? [String(state.to)] : [String(state.from), String(state.to)],
            labels: false,
            tooltip: true,
            onChange: vals => {
                const v = String(vals).split(',').map(Number);
                state.from = v[0];
                state.to = single() ? v[0] : v[1];
                if (cluster) apply();
            }
        });
    }

    // --- штатный поиск (searchBox в main.js) -----------------------------------------------
    // Ищет по всем маркерам, а не только по видимым: если найденный скрыт фильтрами,
    // фильтры сбрасываются (весь диапазон лет, без текста), иначе маркер не показать.

    function resetFilters() {
        state.q = '';
        const q = document.getElementById('mom_q');
        if (q) q.value = '';
        state.orient = state.rogaine = true;
        for (const k of ['orient', 'rogaine']) {
            if (kindLayers[k] && !map.hasLayer(kindLayers[k])) map.addLayer(kindLayers[k]);
        }
        state.from = MIN_YEAR;
        state.to = MAX_YEAR;
        if (yearSlider) {
            if (single()) yearSlider.setValues(String(MAX_YEAR));
            else yearSlider.setValues(String(MIN_YEAR), String(MAX_YEAR));
        }
    }

    function locate(rec) {
        if (!state.src.has(rec.src)) map.addLayer(sourceLayers[rec.src]);   // overlayadd -> apply()
        if (!passes(rec)) {
            resetFilters();
            if (!passes(rec)) { state.from = rec.year || MIN_YEAR; state.to = rec.year || MAX_YEAR; }
            apply();
        }
        cluster.zoomToShowLayer(rec.marker, () => rec.marker.openPopup());
    }

    pageSearchItems = function (value) {
        const words = lower(value).split(/\s+/).filter(Boolean);
        if (!words.length) return [];
        const found = [];
        for (const rec of records) {
            if (words.every(w => rec.text.includes(w))) {
                found.push(rec);
                if (found.length >= 10) break;
            }
        }
        return found.map(rec => {
            const title = rec.map ? stripTags(String(rec.map.name ?? getMapName(rec.map))) :
                rec.os ? rec.os[4] || ('Карта ' + rec.os[0]) :
                rec.og ? rec.og[0][4] || ('Трансляция ' + rec.og[0][0]) : stripTags(String(rec.evt.name ?? getMapName(rec.evt)));
            const when = rec.map ? (rec.year || '') : ddmmyyyy(rec.date);
            return {
                html: `<img src="${SRC[rec.src].icon}" alt="" class="mom-src-img"> ${esc(title)}` +
                    (when ? ` <small>${esc(when)}</small>` : ''),
                locate: () => locate(rec),
            };
        });
    };

    // --- маркеры O-Stuff и трансляций: календарь страницы (oEvents) и oStuffMaps -----------

    const ROGAINE_WORD_RE = /рогейн|rogain/i;
    const eventDate = e => e.date ? String(e.date).slice(0, 10) : (e.year ? String(e.year) : '');

    function buildSourceRecords() {
        // карты по имени — для точки старта без coord (центр его первой карты, как на event.html)
        const mapByName = new Map();
        for (const m of [...(typeof oMaps !== 'undefined' ? oMaps : []), ...(typeof momStartMaps !== 'undefined' ? momStartMaps : [])]) {
            const name = m && getMapName(m);
            if (name && !mapByName.has(name)) mapByName.set(name, m);
        }
        const center = b => Array.isArray(b) && b.length >= 3 ? [(b[0][0] + b[2][0]) / 2, (b[0][1] + b[1][1]) / 2] : null;
        const eventPoint = (e, own) => {
            if (Array.isArray(e.coord) && e.coord.length >= 2 && (Number(e.coord[0]) || Number(e.coord[1]))) {
                return [Number(e.coord[0]), Number(e.coord[1])];
            }
            for (const name of asList(e.map)) {
                const p = center(mapByName.get(name)?.bounds);
                if (p) return p;
            }
            // запись дня без своих координат — место общей записи (parent)
            const parent = !own && e.parent ? events.get(e.parent) : null;
            return parent ? eventPoint(parent, true) : null;
        };
        const evtRog = e => mapIsRogaine(e) || ROGAINE_WORD_RE.test(stripTags(String(e.name ?? '')));
        const evtText = e => mapText(e, EVENT_SKIP_KEYS);

        // старты календаря с трансляциями; заодно — какой старт у карты O-Stuff (поле o_stuff)
        const events = new Map();
        // oEvents (loadAllCalendars) + календари, которых в нём нет (общий, «другие»)
        const extra = ['commonEvents', 'otherEvents2026', 'mskEventsOther'].flatMap(name => {
            const v = new Function(`return typeof ${name} !== 'undefined' ? ${name} : null`)();
            return Array.isArray(v) ? v : [];
        });
        for (const e of [...(typeof oEvents !== 'undefined' ? oEvents : []), ...extra]) {
            if (e && typeof e === 'object' && e.id && !events.has(e.id)) events.set(e.id, e);
        }
        const ostuffEvent = new Map();
        for (const e of events.values()) {
            for (const n of asList(e.o_stuff)) {
                const id = Number(n);
                if (id && !ostuffEvent.has(id)) ostuffEvent.set(id, e);
            }
            let p;
            for (const [src, field] of Object.entries(SOURCE_FIELDS)) {
                if (!hasGpsValue(e[field])) continue;
                if (p === undefined) p = eventPoint(e);
                // O-GPS — в центре карты трансляции (место старта бывает далеко от карты), иначе — точка старта
                const q = src === 'ogps' ? ogpsPoint(e.o_gps) || p : p;
                if (!q) continue;
                const date = eventDate(e);
                records.push({src, lat: q[0], lon: q[1], year: yearOf(date), date, rog: evtRog(e), text: evtText(e), evt: e});
            }
        }

        // трансляции, указанные у самих карт O-Maps (o_gps, rg, livelox), — если у стартов
        // календаря такой же ссылки нет; точка — центр карты
        const covered = new Set(records.filter(r => r.evt).map(r => r.src + '|' + JSON.stringify(r.evt[SOURCE_FIELDS[r.src]])));
        for (const m of mapByName.values()) {
            for (const [src, field] of Object.entries(SOURCE_FIELDS)) {
                if (!hasGpsValue(m[field])) continue;
                const key = src + '|' + JSON.stringify(m[field]);
                const p = (src === 'ogps' && ogpsPoint(m.o_gps)) || center(m.bounds);
                if (covered.has(key) || !p) continue;
                covered.add(key);
                const year = mapYear(m);
                const d = Array.isArray(m.date) ? m.date[0] : m.date;   // полная дата карты, иначе год
                const date = d ? String(d).slice(0, 10) : (year ? String(year) : '');
                records.push({src, lat: p[0], lon: p[1], year, date, rog: mapIsRogaine(m), text: mapText(m), evt: m, isMap: true});
            }
        }

        // карты O-Stuff: точка — своя, иначе старта календаря
        const rows = typeof oStuffMaps !== 'undefined' ? oStuffMaps : [];
        const known = new Set();
        const addOstuff = (row, evt) => {
            let p = typeof row[1] === 'number' ? [row[1], row[2]] : null;   // null/false — координат нет
            const fromCalendar = !p && !!evt;
            if (!p && evt) p = eventPoint(evt);
            if (!p) return;
            const date = row[3] || (evt ? eventDate(evt) : '');
            const rog = evt ? evtRog(evt) : ROGAINE_WORD_RE.test([row[4], row[6], row[9]].join(' '));
            const text = lower([row[0], ...row.slice(4).filter(v => v != null && !/^https?:/i.test(v)), evt ? stripTags(String(evt.name ?? '')) : ''].join(' '));
            records.push({src: 'ostuff', lat: p[0], lon: p[1], year: yearOf(date), date, rog, text, os: row, evt, fromCalendar});
        };
        for (const row of rows) {
            known.add(row[0]);
            addOstuff(row, ostuffEvent.get(row[0]));
        }
        // карта есть в календаре, но ещё не в oStuffMaps — по старту
        for (const [id, evt] of ostuffEvent) {
            if (!known.has(id)) addOstuff([id, null, null, '', stripTags(String(evt.name ?? '')), '', '', '', stripTags(String(evt.place ?? '')), '', ''], evt);
        }

        // трансляции O-GPS-Center (oGpsBroadcasts), которых нет в o_gps стартов и карт O-Maps.
        // Трансляции одного дня с картами в одном месте (центры ближе OGPS_SAME_KM) — один старт
        // (у каждой группы или дня обычно своя копия картинки карты, поэтому по файлу не сравнить):
        // если хоть одна из них уже у старта (или карты) O-Maps, остальные добавляются в его
        // карточку (rec.extraOg), иначе — один общий маркер.
        const used = new Set();
        for (const v of [...events.values(), ...mapByName.values()].map(x => x.o_gps)) ogpsIds(v, used);
        const owner = new Map();   // номер трансляции -> маркер O-GPS старта или карты O-Maps
        for (const r of records) {
            if (r.src !== 'ogps' || !r.evt) continue;
            const ids = new Set();
            ogpsIds(r.evt.o_gps, ids);
            for (const id of ids) if (!owner.has(id)) owner.set(id, r);
        }
        const ogRows = typeof oGpsBroadcasts !== 'undefined' ? oGpsBroadcasts : [];
        const km = (p, q) => Math.hypot((p[0] - q[0]) * 111.2, (p[1] - q[1]) * 111.2 * Math.cos(p[0] * Math.PI / 180));
        const byDate = new Map();
        for (const b of ogRows) {
            const c = center(b[1]);
            if (!c) continue;
            if (!byDate.has(b[2])) byDate.set(b[2], []);
            byDate.get(b[2]).push({b, c});
        }
        for (const day of byDate.values()) {
            const clusters = [];
            for (const x of day) {
                const cl = clusters.find(cl => km(cl[0].c, x.c) <= OGPS_SAME_KM);
                cl ? cl.push(x) : clusters.push([x]);
            }
            for (const cl of clusters) {
                const og = cl.map(x => x.b).filter(b => !used.has(b[0]) && !OGPS_SKIP_RE.test(b[4]))
                    .sort((a, b) => (a[3] || '').localeCompare(b[3] || '') || a[0] - b[0]);
                if (!og.length) continue;
                const usedIn = cl.find(x => used.has(x.b[0]));
                if (usedIn) {
                    const rec = owner.get(usedIn.b[0]);
                    if (rec) {
                        rec.extraOg = [...(rec.extraOg ?? []), ...og];
                        rec.text += ' ' + lower(og.map(b => b[0] + ' ' + b[4]).join(' '));
                    }
                    continue;
                }
                const date = og[0][2] || '';
                const names = og.map(b => b[4]).join(' ');
                const [lat, lon] = center(og[0][1]);   // углы — как bounds карт O-Maps
                records.push({src: 'ogps', lat, lon, year: yearOf(date), date,
                    rog: ROGAINE_WORD_RE.test(names), text: lower([...og.map(b => b[0]), names].join(' ')), og});
            }
        }
    }

    // центры карт трансляций одного дня ближе этого (км) — один старт
    const OGPS_SAME_KM = 1.5;
    // не показывать: тесты, копии, модели; спортивная радиопеленгация («Охота на лис», частоты)
    const OGPS_SKIP_RE = /тест|копия|модел|\b(test|copy|model)|охот\S* на лис|радиопеленг|\d\s*мгц/i;

    // номера трансляций в значении o_gps (число, строка, адрес …/event/N/, массив, объект) -> в set
    function ogpsIds(v, set) {
        if (v == null || v === '') return;
        if (Array.isArray(v)) v.forEach(x => ogpsIds(x, set));
        else if (typeof v === 'object') Object.values(v).forEach(x => ogpsIds(x, set));
        else {
            const s = String(v);
            const m = /\/event\/(\d+)/.exec(s) || /^\s*(\d+)\s*$/.exec(s);
            if (m) set.add(Number(m[1]));
        }
    }

    // --- рамки карт трансляций O-GPS (решение Triton) --------------------------------------
    // Пока открыта карточка маркера O-GPS, на карте — четырёхугольники карт его трансляций по углам
    // из oGpsBroadcasts (четвёртый угол — по трём, как у L.imageOverlay.rotated).
    const OGPS_FRAME_STYLE = {color: SRC.ogps.color, weight: 4, opacity: 0.9, fillColor: SRC.ogps.color, fillOpacity: 0.15, interactive: false};
    let ogpsFrames = null;
    function ogpsRecIds(rec) {
        if (rec.og) return rec.og.map(b => b[0]);
        const ids = new Set();
        ogpsIds(rec.evt?.o_gps, ids);
        for (const b of rec.extraOg ?? []) ids.add(b[0]);
        return [...ids];
    }
    function showOgpsFrames(rec) {
        hideOgpsFrames();
        const seen = new Set();
        const polys = [];
        for (const id of ogpsRecIds(rec)) {
            const c = ogpsBroadcast(id)?.[1];
            if (!Array.isArray(c) || c.length < 3) continue;
            const [tl, tr, bl] = c;
            const key = JSON.stringify(c);
            if (seen.has(key)) continue;
            seen.add(key);
            const br = [tr[0] + bl[0] - tl[0], tr[1] + bl[1] - tl[1]];
            // заливка — только у первой: у группы рамки почти совпадают, и заливки складывались бы в сплошную
            polys.push(L.polygon([tl, tr, br, bl], polys.length ? {...OGPS_FRAME_STYLE, fill: false} : OGPS_FRAME_STYLE));
        }
        if (polys.length) ogpsFrames = L.layerGroup(polys).addTo(map);
    }
    function hideOgpsFrames() {
        if (ogpsFrames) {
            ogpsFrames.remove();
            ogpsFrames = null;
        }
    }

    // --- запуск: после main.js -----------------------------------------------------------

    initMapOfMaps = function () {
        if (typeof map === 'undefined' || !map) return;

        // main.js ставит галочку по общему 'timeline' — ставим свою
        const tlBox = document.getElementById('timeline');
        if (tlBox) tlBox.checked = !single();

        // карты стартов — маркерами; карточка — обычная карточка карты O-Maps
        const seen = new Set(typeof oMaps !== 'undefined' ? oMaps.map(getMapName) : []);
        for (const m of typeof momStartMaps !== 'undefined' ? momStartMaps : []) {
            const name = m && getMapName(m);
            if (!name || seen.has(name) || !Array.isArray(m.bounds) || m.bounds.length < 3) continue;
            seen.add(name);
            const b = m.bounds;
            records.push({src: 'starts', lat: (b[0][0] + b[2][0]) / 2, lon: (b[0][1] + b[1][1]) / 2,
                year: mapYear(m), text: mapText(m), rog: mapIsRogaine(m), map: m});
        }

        buildSourceRecords();

        // границы слайдера — по маркерам и картам-картинкам
        const allYears = [...records.map(r => r.year),
            ...(typeof oMaps !== 'undefined' ? oMaps.map(mapYear) : [])].filter(Boolean);
        for (const y of allYears) {
            if (y < MIN_YEAR) MIN_YEAR = y;
            if (y > MAX_YEAR) MAX_YEAR = y;
        }

        // первый визит без x/y/zoom: вся Европейская Россия, а не центр Петербурга
        if (!params.get('x') && !params.get('zoom') && !MOM_SAVED_STATE) map.setView(DEFAULT_VIEW.center, DEFAULT_VIEW.zoom);

        // маркер — значок источника в кружке цвета источника; иконки — одна на источник
        const icons = Object.fromEntries(MARKER_SOURCES.map(s => [s.key, L.divIcon({
            html: `<div class="mom-pin" style="--mom-c:${s.color}"><img src="${s.icon}" alt=""></div>`,
            className: 'mom-pin-icon', iconSize: [30, 30], iconAnchor: [15, 15], popupAnchor: [0, -14]
        })]));
        for (const rec of records) {
            rec.marker = L.marker([rec.lat, rec.lon], {icon: icons[rec.src], src: rec.src, title: SRC[rec.src].title});
            rec.marker.bindPopup(() => cardHtml(rec), {maxWidth: typeof popupWidth !== 'undefined' ? popupWidth : 400, className: 'mom-popup'});
            if (rec.src === 'ogps') {
                rec.marker.on('popupopen', () => showOgpsFrames(rec));
                rec.marker.on('popupclose', hideOgpsFrames);
            }
        }
        cluster = L.markerClusterGroup({
            chunkedLoading: true,
            showCoverageOnHover: false,
            spiderfyOnMaxZoom: true,
            maxClusterRadius: 50,
            iconCreateFunction: clusterIcon,
        });
        map.addLayer(cluster);

        // галочки слоёв маркеров — из адреса
        for (const s of SOURCES) {
            if (state.src.has(s.key)) map.addLayer(sourceLayers[s.key]);
        }
        for (const k of ['orient', 'rogaine']) {
            if (state[k]) map.addLayer(kindLayers[k]);
        }
        map.on('overlayadd overlayremove', e => {
            const on = e.type === 'overlayadd';
            if (batchLayers) return;   // setAllSources: состояние и apply() — сами
            if (e.layer?.momKind) {
                state[e.layer.momKind] = on;
            } else if (e.layer?.momSrc) {
                on ? state.src.add(e.layer.momSrc) : state.src.delete(e.layer.momSrc);
            } else {
                return;
            }
            apply();
        });

        if (typeof layerControl !== 'undefined' && layerControl?._update) {
            const update = layerControl._update;
            layerControl._update = function () {
                const res = update.apply(this, arguments);
                paintCounts();
                return res;
            };
        }

        // фильтр по тексту — в тот же переключатель слоёв
        const list = typeof layerControl !== 'undefined' && layerControl?.getContainer()?.querySelector('.leaflet-control-layers-list');
        const box = L.DomUtil.create('div', 'mom-filters');
        box.innerHTML = filtersHtml();
        if (list) {
            list.appendChild(box);
        } else {
            const ctl = L.control({position: 'topright'});
            ctl.onAdd = () => box;
            ctl.addTo(map);
        }
        L.DomEvent.disableClickPropagation(box);
        L.DomEvent.disableScrollPropagation(box);
        bindFilters(box);
        initYearSlider();
        apply();
    };
})();
