// Дополнительные слои специализированной страницы ski-tracks.html.
// Загрузка GPX и основная логика карты повторно используют общие скрипты O-Maps.

const SKI_TRACK_COLORS = {
    SKATE_ROUTE: '#2454d3',
    CLASSIC_ROUTE: '#e58a00',
    FICKLE_ROUTE: '#8e44ad',
    WALKWAY: '#777777',
    FURROW: '#159447'
};

function getSkiTrackStyle(track) {
    const kind = track && track.ski_kind;
    return {
        color: SKI_TRACK_COLORS[kind] || '#2454d3',
        dashArray: kind === 'FICKLE_ROUTE' || kind === 'WALKWAY' || kind === 'FURROW' ? '7 5' : null
    };
}

// Публичные профили загружаются только при открытии popup выбранного трека.
// Для записей с несколькими GPX каждый профиль доступен на отдельной вкладке.
const skiTrackProfileRequests = new Map();

function getSkiTrackProfileSources(track) {
    const gpx = track && track.gpx;
    let sources = [];

    if (typeof gpx === 'string') {
        sources = [{label: 'Основной', path: gpx}];
    } else if (Array.isArray(gpx)) {
        sources = gpx.map((path, index) => ({
            label: 'Вариант ' + (index + 1),
            path: path
        }));
    } else if (gpx && typeof gpx === 'object') {
        sources = Object.entries(gpx).map(([label, path]) => ({
            label: label,
            path: path
        }));
    }

    return sources.filter(source =>
        typeof source.path === 'string' && /^tracks\/.+\.gpx$/i.test(source.path)
    );
}

function getSkiTrackProfileUrl(gpxPath) {
    if (typeof gpxPath !== 'string' || !/^tracks\/.+\.gpx$/i.test(gpxPath)) return null;
    return 'data/track-profiles/' + gpxPath.replace(/\.gpx$/i, '.json');
}

function fetchSkiTrackProfile(url) {
    if (!skiTrackProfileRequests.has(url)) {
        const request = fetch(url, {cache: 'no-cache'})
            .then(response => {
                if (!response.ok) throw new Error('HTTP ' + response.status);
                return response.json();
            })
            .then(data => {
                if (!data || data.schema !== 'o-maps-track-profile-public-v1' ||
                    !data.summary || typeof data.summary !== 'object') {
                    throw new Error('Некорректный формат данных профиля');
                }
                return data;
            })
            .catch(error => {
                skiTrackProfileRequests.delete(url);
                throw error;
            });
        skiTrackProfileRequests.set(url, request);
    }
    return skiTrackProfileRequests.get(url);
}

function escapeSkiProfileHtml(value) {
    return String(value ?? '').replace(/[&<>"']/g, ch => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
    })[ch]);
}

function formatSkiProfileNumber(value, digits = 0) {
    const number = Number(value);
    if (!Number.isFinite(number)) return null;
    return number.toLocaleString('ru-RU', {
        minimumFractionDigits: 0,
        maximumFractionDigits: digits
    });
}

function buildSkiProfileStats(summary, fullProfile) {
    const stats = [];
    const add = (label, value) => {
        if (value !== null && value !== undefined && value !== '') {
            stats.push('<div class="ski-track-profile__stat"><span>' + label +
                '</span><b>' + value + '</b></div>');
        }
    };

    if (fullProfile) {
        const length = formatSkiProfileNumber(summary.length_km, 1);
        const ascent = formatSkiProfileNumber(summary.ascent_m, 0);
        const descent = formatSkiProfileNumber(summary.descent_m, 0);
        if (length !== null) add('Длина', length + ' км');
        if (ascent !== null) add('Набор', '+' + ascent + ' м');
        if (descent !== null) add('Сброс', '−' + descent + ' м');
    } else {
        const range = formatSkiProfileNumber(summary.elevation_range_m, 0);
        if (range !== null) add('Перепад высот', range + ' м');
    }

    const gradeHelp = '<abbr class="ski-track-profile__help" tabindex="0" title="Максимальный уклон на протяжённом участке около 100 м. Короткие локальные перепады не учитываются." aria-label="Пояснение: максимальный уклон на протяжённом участке около 100 м. Короткие локальные перепады не учитываются.">ⓘ</abbr>';
    if (summary.max_uphill_grade_100m_pct != null && Number.isFinite(Number(summary.max_uphill_grade_100m_pct))) {
        add('Уклон вверх ' + gradeHelp, formatSkiProfileNumber(summary.max_uphill_grade_100m_pct, 1) + '%');
    }
    if (summary.max_downhill_grade_100m_pct != null && Number.isFinite(Number(summary.max_downhill_grade_100m_pct))) {
        add('Уклон вниз ' + gradeHelp, formatSkiProfileNumber(Math.abs(summary.max_downhill_grade_100m_pct), 1) + '%');
    }

    const min = formatSkiProfileNumber(summary.elevation_min_m, 0);
    const max = formatSkiProfileNumber(summary.elevation_max_m, 0);
    if (min !== null && max !== null) add('Высоты', min + '–' + max + ' м');
    return '<div class="ski-track-profile__stats">' + stats.join('') + '</div>';
}

function buildSkiElevationSvg(points) {
    const valid = points.filter(point =>
        Number.isFinite(Number(point.distance_m)) && Number.isFinite(Number(point.elevation_m))
    );
    if (valid.length < 2) return '';

    const width = 480;
    const height = 154;
    const left = 38;
    const right = 9;
    const top = 10;
    const bottom = 25;
    const plotWidth = width - left - right;
    const plotHeight = height - top - bottom;
    const maxDistance = Math.max(1, Number(valid[valid.length - 1].distance_m));
    const elevations = valid.map(point => Number(point.elevation_m));
    let minElevation = Math.min(...elevations);
    let maxElevation = Math.max(...elevations);
    if (maxElevation - minElevation < 1) {
        minElevation -= 0.5;
        maxElevation += 0.5;
    }
    const elevationRange = maxElevation - minElevation;
    const coords = valid.map(point => ({
        x: left + Number(point.distance_m) / maxDistance * plotWidth,
        y: top + (maxElevation - Number(point.elevation_m)) / elevationRange * plotHeight
    }));
    const line = coords.map((point, index) =>
        (index ? 'L' : 'M') + point.x.toFixed(1) + ' ' + point.y.toFixed(1)
    ).join(' ');
    const area = line + ' L ' + coords[coords.length - 1].x.toFixed(1) + ' ' +
        (top + plotHeight).toFixed(1) + ' L ' + left + ' ' + (top + plotHeight).toFixed(1) + ' Z';
    const labels = [maxElevation, (minElevation + maxElevation) / 2, minElevation];
    const grid = labels.map((value, index) => {
        const y = top + index * plotHeight / 2;
        return '<line x1="' + left + '" y1="' + y.toFixed(1) + '" x2="' +
            (width - right) + '" y2="' + y.toFixed(1) + '" class="ski-track-profile__grid" />' +
            '<text x="' + (left - 6) + '" y="' + (y + 3).toFixed(1) +
            '" text-anchor="end" class="ski-track-profile__axis-label">' +
            formatSkiProfileNumber(value, 0) + ' м</text>';
    }).join('');

    return '<svg class="ski-track-profile__chart" viewBox="0 0 ' + width + ' ' + height +
        '" role="img" aria-label="Высотный профиль маршрута">' +
        grid +
        '<path d="' + area + '" class="ski-track-profile__area" />' +
        '<path d="' + line + '" class="ski-track-profile__line" />' +
        '<text x="' + left + '" y="' + (height - 5) +
        '" class="ski-track-profile__axis-label">0 км</text>' +
        '<text x="' + (width - right) + '" y="' + (height - 5) +
        '" text-anchor="end" class="ski-track-profile__axis-label">' +
        formatSkiProfileNumber(maxDistance / 1000, 1) + ' км</text></svg>';
}

function renderSkiTrackProfile(profile) {
    const summary = profile.summary || {};
    const points = Array.isArray(profile.points) ? profile.points : [];
    const fullProfile = profile.full_profile_available === true && points.length >= 2;
    const stats = buildSkiProfileStats(summary, fullProfile);
    const chart = fullProfile ? buildSkiElevationSvg(points) : '';
    const unavailableNote = chart ? '' :
        '<div class="ski-track-profile__note">Для этого набора линий доступна только сводная информация о рельефе.</div>';
    const disclaimer = '<div class="ski-track-profile__disclaimer">Данные рассчитаны автоматически по цифровой модели рельефа и могут отличаться от фактических высот и уклонов на местности.</div>';

    return stats + (chart || unavailableNote) + disclaimer;
}

function loadSkiTrackProfileTab(container, sources, index) {
    const source = sources[index];
    const url = source && getSkiTrackProfileUrl(source.path);
    const body = container.querySelector('.ski-track-profile__body');
    if (!url || !body) return;

    container.dataset.activeIndex = String(index);
    const requestId = String(Number(container.dataset.requestId || 0) + 1);
    container.dataset.requestId = requestId;

    container.querySelectorAll('.ski-track-profile__tab').forEach(button => {
        const active = Number(button.dataset.profileIndex) === index;
        button.classList.toggle('is-active', active);
        button.setAttribute('aria-selected', active ? 'true' : 'false');
        button.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
    body.innerHTML = '<div class="ski-track-profile__note">Загрузка данных…</div>';

    fetchSkiTrackProfile(url)
        .then(profile => {
            if (container.dataset.requestId !== requestId ||
                Number(container.dataset.activeIndex) !== index) return;
            body.innerHTML = renderSkiTrackProfile(profile);
        })
        .catch(error => {
            if (container.dataset.requestId !== requestId ||
                Number(container.dataset.activeIndex) !== index) return;
            body.innerHTML = '<div class="ski-track-profile__note">Не удалось загрузить данные о рельефе.</div>' +
                '<div class="ski-track-profile__disclaimer">Проверьте доступность файла профиля.</div>';
            console.warn('[Ski profile] Не удалось загрузить профиль:', url, error);
        });
}

function initializeSkiTrackProfile(container, track) {
    const sources = getSkiTrackProfileSources(track);
    if (!sources.length) {
        container.innerHTML = '<div class="ski-track-profile__heading">Рельеф</div>' +
            '<div class="ski-track-profile__note">Данные о рельефе недоступны.</div>';
        return;
    }

    const tabs = sources.length > 1
        ? '<div class="ski-track-profile__tabs" role="tablist" aria-label="Варианты GPX">' +
            sources.map((source, index) =>
                '<button type="button" class="ski-track-profile__tab' + (index === 0 ? ' is-active' : '') +
                '" data-profile-index="' + index + '" role="tab" aria-selected="' +
                (index === 0 ? 'true' : 'false') + '" aria-pressed="' +
                (index === 0 ? 'true' : 'false') + '">' +
                escapeSkiProfileHtml(source.label || ('Вариант ' + (index + 1))) + '</button>'
            ).join('') + '</div>'
        : '';

    container.innerHTML = '<div class="ski-track-profile__heading">Рельеф</div>' +
        tabs + '<div class="ski-track-profile__body"></div>';

    if (sources.length > 1) {
        container.addEventListener('click', event => {
            const button = event.target.closest('.ski-track-profile__tab');
            if (!button || !container.contains(button)) return;
            const index = Number(button.dataset.profileIndex);
            if (Number.isInteger(index) && index >= 0 && index < sources.length &&
                index !== Number(container.dataset.activeIndex)) {
                loadSkiTrackProfileTab(container, sources, index);
            }
        });
    }

    loadSkiTrackProfileTab(container, sources, 0);
}

function attachSkiTrackProfilePopup(track, layer) {
    if (!layer || typeof layer.on !== 'function') return;

    layer.on('popupopen', event => {
        const popup = event.popup;
        const popupElement = popup && (typeof popup.getElement === 'function' ? popup.getElement() : popup._container);
        const popupContent = popupElement && popupElement.querySelector('.leaflet-popup-content');
        if (!popupContent) return;

        popupContent.classList.add('ski-track-profile-popup');
        let container = popupContent.querySelector('.ski-track-profile');
        if (!container) {
            container = document.createElement('div');
            container.className = 'ski-track-profile';
            popupContent.appendChild(container);
        }
        if (container.dataset.initialized === 'true') return;
        container.dataset.initialized = 'true';
        initializeSkiTrackProfile(container, track);
    });
}



// POI заранее собираются Python-скриптом из OSM в data/ski-poi.geojson.
// Браузер больше не обращается к Overpass: он только показывает объекты в окне карты.
function initSkiPOI(map) {
    if (!map || typeof skiPoiLayer === 'undefined' || map._skiPoiInitialized) return;

    // POI должны быть выключены при открытии страницы.
    // Данные загружаются только после включения слоя галочкой.
    if (map.hasLayer(skiPoiLayer)) map.removeLayer(skiPoiLayer);
    map._skiPoiInitialized = true;

    const dataUrl = 'data/ski-poi.geojson';
    const minZoom = 10;
    const markersById = new Map();
    let features = null;
    let loading = false;
    let refreshTimer;

    function escapeHtml(value) {
        return String(value ?? '').replace(/[&<>"']/g, ch => ({
            '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
        })[ch]);
    }

    function getCategory(properties) {
        switch (properties.category) {
            case 'ski_shop': return ['🎿', 'Лыжный магазин'];
            case 'ski_rental': return ['🎿', 'Прокат лыж'];
            case 'ski_school': return ['🎓', 'Лыжная школа'];
            case 'biathlon': return ['🎯', 'Объект биатлона'];
            case 'cross_country_skiing': return ['🎿', 'Лыжный объект'];
            case 'ski_centre': return ['⛷', 'Лыжный центр'];
            case 'ski_club': return ['⛷', 'Лыжный клуб'];
            case 'ski_information': return ['ℹ️', 'Информационный центр'];
            case 'ski_map': return ['🗺️', 'Карта лыжных трасс'];
            case 'ski_ticket_office': return ['🎟️', 'Касса лыжного центра'];
            case 'ski_first_aid': return ['🩹', 'Пункт первой помощи'];
            case 'ski_parking': return ['🅿️', 'Парковка у лыжного объекта'];
            case 'ski_toilet': return ['🚻', 'Туалет у лыжного объекта'];
            case 'mountain_rescue': return ['🚨', 'Горная спасательная служба'];
            case 'avalanche_transceiver': return ['📡', 'Пункт проверки лавинного датчика'];
            default: return ['🎿', 'Лыжная инфраструктура'];
        }
    }

    function makeIcon(symbol, title) {
        return L.divIcon({
            className: 'ski-poi-icon',
            html: '<span title="' + escapeHtml(title) + '">' + symbol + '</span>',
            iconSize: [22, 22],
            iconAnchor: [11, 11]
        });
    }

    function makeMarker(feature) {
        const properties = feature.properties || {};
        const coordinates = feature.geometry && feature.geometry.coordinates;
        if (!coordinates || coordinates.length < 2) return null;
        const [symbol, category] = getCategory(properties);
        const marker = L.marker([coordinates[1], coordinates[0]], {
            icon: makeIcon(symbol, category)
        });
        const tags = properties.tags || {};
        const website = tags.website || tags['contact:website'];
        const osmUrl = ['node', 'way', 'relation'].includes(properties.osm_type) &&
            /^\d+$/.test(String(properties.osm_id))
            ? 'https://www.openstreetmap.org/' + properties.osm_type + '/' + properties.osm_id
            : '';
        const details = [
            '<b>' + escapeHtml(properties.name || category) + '</b>',
            escapeHtml(category),
            properties.ski_repair ? 'Ремонт лыж' : '',
            properties.parking_distance_m != null
                ? 'В ' + escapeHtml(properties.parking_distance_m) + ' м от ' +
                    escapeHtml(properties.parking_anchor_name || 'лыжного объекта') : '',
            properties.toilet_distance_m != null
                ? 'В ' + escapeHtml(properties.toilet_distance_m) + ' м от ' +
                    escapeHtml(properties.toilet_anchor_name || 'лыжного объекта') : '',
            tags.description ? escapeHtml(tags.description) : '',
            website && /^https?:\/\//i.test(website)
                ? '<a href="' + escapeHtml(website) + '" target="_blank" rel="noopener">Сайт</a>' : '',
            osmUrl
                ? '<a href="' + escapeHtml(osmUrl) + '" target="_blank" rel="noopener">Объект в OpenStreetMap</a>' : ''
        ].filter(Boolean).join('<br>');
        marker.bindPopup(details);
        return marker;
    }

    async function loadData() {
        if (features || loading) return;
        loading = true;
        notificationControl.info('POI', 'Загрузка данных POI');
        try {
            const response = await fetch(dataUrl, {cache: 'no-cache'});
            if (!response.ok) throw new Error('HTTP ' + response.status + ' при загрузке ' + dataUrl);
            const data = await response.json();
            if (!data || data.type !== 'FeatureCollection' || !Array.isArray(data.features)) {
                throw new Error('Некорректный GeoJSON: ожидался FeatureCollection');
            }
            features = data.features;
            console.info('[Ski POI] Локальная база загружена:', features.length, 'объектов');
            refreshVisibleMarkers();
        } catch (error) {
            console.error('[Ski POI] Не удалось загрузить локальную базу:', error);
        } finally {
            loading = false;
        }
    }

    function refreshVisibleMarkers() {
        if (!features || !map.hasLayer(skiPoiLayer)) return;
        if (map.getZoom() < minZoom) {
            skiPoiLayer.clearLayers();
            return;
        }
        const bounds = map.getBounds();
        skiPoiLayer.clearLayers();
        for (const feature of features) {
            const coordinates = feature.geometry && feature.geometry.coordinates;
            if (!coordinates || !bounds.contains([coordinates[1], coordinates[0]])) continue;
            const id = feature.id || (feature.properties.osm_type + '/' + feature.properties.osm_id);
            let marker = markersById.get(id);
            if (!marker) {
                marker = makeMarker(feature);
                if (!marker) continue;
                markersById.set(id, marker);
            }
            skiPoiLayer.addLayer(marker);
        }
    }

    function scheduleRefresh() {
        clearTimeout(refreshTimer);
        refreshTimer = setTimeout(() => {
            if (features) refreshVisibleMarkers();
            else if (map.hasLayer(skiPoiLayer)) loadData();
        }, 180);
    }

    map.on('moveend', scheduleRefresh);
    map.on('overlayadd', event => {
        if (event.layer === skiPoiLayer) {
            scheduleRefresh();
        }
    });
    map.on('overlayremove', event => {
        if (event.layer === skiPoiLayer) {
            skiPoiLayer.clearLayers();
        }
    });
}
