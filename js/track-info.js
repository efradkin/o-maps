/*
 * track-info.js — страница одного маршрута: track.html?track=<ID>.
 *
 * ID маршрута — имя первого GPX-файла без папки и суффикса _omaps
 * (tracks/ski/ohtapark_ski_omaps.gpx -> ohtapark_ski), как параметр track
 * на ski-tracks.html и tracks.html и поле track в календаре. Подходит ID
 * любого GPX маршрута (isTrackForParam).
 *
 * С параметром events-table (track.html?track=<ID>&events-table) вместо страницы - простая
 * таблица стартов: № п/п, дата, название (renderEventsTable в utils.js).
 *
 * track.html?sneg=<значение> — то же по полю sneg (трасса на sneg.today).
 * Значение не уникально: если трасс с ним несколько, страница показывает их
 * список со ссылками на страницы трасс.
 *
 * Показывает: название, виды, картинку, описание и сведения маршрута,
 * ссылки на GPX, рельеф (track-profile.js, если есть профиль) и все старты календаря на маршруте (поле track), от новых
 * к старым, — в том же виде, что старты на map.html.
 */

const trackParam = TRACK_NAME_PARAM;
const snegParam = trackParam ? null : urlParams.get('sneg');
const snegTracks = getTracksForSneg(snegParam);
const track = snegParam ? (snegTracks.length === 1 ? snegTracks[0] : null) : getTrackForId(trackParam);

if (track) {
    renderTrackInfo(track);
} else if (snegTracks.length > 1) {
    renderSnegTracks(snegParam, snegTracks);
} else {
    const what = snegParam
        ? `Маршрута с sneg.today <b>${htmlEscape(snegParam)}</b>`
        : `Маршрута <b>${htmlEscape(trackParam ?? '')}</b>`;
    document.getElementById('track_name').innerText = 'Маршрут не найден';
    document.getElementById('track_info').innerHTML =
        what + ' на O-Maps нет. Посмотрите <a href="sheet-tracks.html">таблицу маршрутов</a>.';
    document.querySelector('#track_logo .col-md-3').style.display = 'none';
}

// Несколько трасс с одним sneg: список со ссылками на их страницы.
function renderSnegTracks(sneg, list) {
    const title = `Трассы ${sneg}`;
    document.getElementById('track_name').innerText = title;
    document.getElementById('track_title').href = `https://sneg.today/tracks/${encodeURIComponent(sneg)}`;
    document.title = title + ' — маршруты на O-Maps';
    document.querySelector('#track_logo img').src = trackPicture(list[0]);
    const items = list.map(t => {
        const id = getTrackId(t);
        const types = getTypesList(t, true);
        const info = t.info ? ` <span class="search-meta">${t.info}</span>` : '';
        return `<li><b><a href="${trackInfoUrl(id)}" target="_self">${t.name}</a></b>` +
            (types ? ' ' + types : '') + info + '</li>';
    }).join('');
    document.getElementById('track_info').innerHTML =
        `Состояние трасс на <a href="https://sneg.today/tracks/${encodeURIComponent(sneg)}"><b>❄️ sneg.today</b></a>. ` +
        `На O-Maps ${list.length} ${list.length < 5 ? 'трассы' : 'трасс'} с этой страницей sneg.today:<ol>${items}</ol>`;
}

function renderTrackInfo(t) {
    const id = getTrackId(t);
    const events = findEventsForTrack(t);

    // карта: лыжные трассы - на своей странице, остальное - на tracks.html
    const isSki = typeof skiTracks !== 'undefined' && skiTracks.includes(t);
    const mapUrl = (isSki ? 'ski-tracks.html' : 'tracks.html') + '?onlytrack=' + encodeURIComponent(id);
    document.getElementById('track_map_link').href = mapUrl;

    // заголовок
    let name = t.name;
    if (t.region && regions[t.region]) {
        name = regions[t.region].name + ', ' + name;
    }
    const title = document.getElementById('track_title');
    title.href = mapUrl;
    title.title = 'Маршрут на карте';
    document.getElementById('track_name').innerHTML = name;
    let typesList = getTypesList(t, true);
    if (typesList) {
        document.getElementById('types_list').innerHTML = typesList;
    }
    const plainName = name.replace(/<[^>]*>/g, '');
    document.title = plainName + ' — маршрут на O-Maps';
    const description = plainName + ': описание маршрута' + (events.length ? ` и ${events.length} ${startsWord(events.length)} на нём` : '') + '.';
    document.querySelector('meta[name="description"]')?.setAttribute('content', description);
    document.querySelector('meta[property="og:title"]')?.setAttribute('content', document.title);
    document.querySelector('meta[property="og:description"]')?.setAttribute('content', description);

    // картинка
    document.querySelector('#track_logo img').src = trackPicture(t);

    document.getElementById('track_info').innerHTML = buildTrackPageInfo(t, id, mapUrl);

    // старты; с параметром events-table - вместо страницы простая таблица стартов
    if (HAS_EVENTS_TABLE_PARAM) {
        renderEventsTable(events);
        return;
    }

    // рельеф - если для GPX маршрута есть файл профиля
    showTrackPageProfile(t);

    // владельцы
    if (t.owner) {
        putTrackValue('#track_owner', buildOwners(t));
    }

    // старты
    if (events.length) {
        putTrackValue('#track_starts', events.map(e => buildEventDescription(e, true)).join('<br />'));
    } else {
        document.getElementById('track_no_starts').style.display = 'block';
    }

    // картинки
    if (t.pics) {
        let pics = '';
        for (let p = 1; p <= t.pics[1]; p++) {
            const url = `tracks/${t.pics[0]}/pic_${p}.webp`;
            pics += `<a href="${url}" target="_blank" class="map_preview"><img src="${url}" alt="Картинка ${p}" /></a><br /><br />`;
        }
        document.getElementById('track_pics').innerHTML = pics;
        document.getElementById('pics_tab_item').style.display = '';
    }
}

// Сведения о маршруте: как в его попапе на карте (buildTrackPopup) и в таблице.
function buildTrackPageInfo(t, id, mapUrl) {
    let info = '';
    if (t.markir) {
        info += '<img src="./images/favorite.png" title="Маркированный маршрут" alt="Маркир" /> Маркированный маршрут.<br />';
    }
    if (t.ski_kind && typeof skiTrackKind !== 'undefined' && skiTrackKind[t.ski_kind]) {
        const kind = skiTrackKind[t.ski_kind];
        info += `<b>${kind.name}</b>: ${kind.description}.<br />`;
    }
    const length = trackPageLength(t);
    if (length) {
        info += `Длина: <b>${length}</b>.<br />`;
    }
    if (t.sneg) {
        info += `Состояние трассы на <a href="https://sneg.today/tracks/${t.sneg}"><b>❄️ sneg.today</b></a>.<br />`;
    }
    if (year(t)) {
        info += `<b>${t.date ? formatDate(t, true, false) : t.year}</b>. `;
    }
    if (t.start) {
        info += `<b>${getMapStarts(t)}</b> `;
    }
    if (t.info) {
        info += t.info;
    }
    if (t.link) {
        info += ` <a href="${t.link}">Сайт</a>.`;
    }
    if (t.results) {
        info += ` <a href="${t.results}">Результаты</a>.`;
    }
    if (t.video) {
        if (isObject(t.video)) {
            info += '<br />Видео:<ol>';
            for (const v in t.video) {
                info += `<li><a href="${t.video[v]}">${v}</a></li>`;
            }
            info += '</ol>';
        } else {
            info += ` <a href="${t.video}">Видео</a>.`;
        }
    }
    if (t.source) {
        info += builSources(t) + '.';
    }
    info += '<br />Скачать GPX: ' + buildTrackDownloadLinks(t);
    info += `<br />Посмотреть <a href="${mapUrl}" target="_self">на карте</a>.`;
    const pageUrl = location.origin + location.pathname + '?track=' + encodeURIComponent(id);
    info += `<br />Поделиться <a href="${pageUrl}">ссылкой</a> на маршрут: <a href="#" onclick="copyToClipboard(${jsArg(pageUrl)}); return false;"><img src="./images/copy.png" alt="Copy" title="Copy" style="margin-bottom: -3px;" /></a>`;
    return info;
}

// Блок «Рельеф» (track-profile.js), как в попапе трассы на карте лыжных трасс.
// Показывается, только если профиль первого GPX загрузился.
function showTrackPageProfile(t) {
    if (typeof initTrackProfile !== 'function') return;
    const sources = getTrackProfileSources(t);
    const url = sources.length && getTrackProfileUrl(sources[0].path);
    if (!url) return;
    fetchTrackProfile(url)
        .then(() => {
            const container = document.getElementById('track_profile');
            container.style.display = 'block';
            initTrackProfile(container, t);
        })
        .catch(() => {}); // профиля нет - блока нет
}

// Длина: из поля length (км) или по первому GPX.
function trackPageLength(t) {
    if (t.length) {
        return String(t.length).replace('.', ',') + ' км';
    }
    try {
        const len = calculateTrackLength(t);
        return '0м' === len ? '' : len;
    } catch (e) {
        return '';
    }
}

function startsWord(n) {
    const n10 = n % 10, n100 = n % 100;
    if (n10 === 1 && n100 !== 11) return 'старт';
    if (n10 >= 2 && n10 <= 4 && (n100 < 12 || n100 > 14)) return 'старта';
    return 'стартов';
}

function putTrackValue(el, value) {
    if (value) {
        const span = document.querySelector(el + ' span');
        if (span) {
            span.innerHTML = value;
            document.querySelector(el).style.display = 'inline-block';
        }
    }
}
