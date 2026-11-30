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
const skiTrackMapVariantStates = new WeakMap();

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
        '" role="img" aria-label="Высотный профиль. Наведите курсор или нажмите на график, чтобы показать место на карте">' +
        grid +
        '<path d="' + area + '" class="ski-track-profile__area" />' +
        '<path d="' + line + '" class="ski-track-profile__line" />' +
        '<line class="ski-track-profile__cursor-line" x1="' + left + '" y1="' + top +
        '" x2="' + left + '" y2="' + (top + plotHeight) + '" visibility="hidden" />' +
        '<circle class="ski-track-profile__cursor-point" cx="' + left + '" cy="' + top +
        '" r="4" visibility="hidden" />' +
        '<text x="' + left + '" y="' + (height - 5) +
        '" class="ski-track-profile__axis-label">0 км</text>' +
        '<text x="' + (width - right) + '" y="' + (height - 5) +
        '" text-anchor="end" class="ski-track-profile__axis-label">' +
        formatSkiProfileNumber(maxDistance / 1000, 1) + ' км</text></svg>';
}

function clearSkiProfileMapMarker(container) {
    const marker = container && container._skiProfileMapMarker;
    if (marker && typeof map !== 'undefined' && map && map.hasLayer(marker)) {
        map.removeLayer(marker);
    }
    if (container) container._skiProfileMapMarker = null;
}

function updateSkiProfileMapMarker(container, point) {
    if (!point || !Number.isFinite(Number(point.lat)) || !Number.isFinite(Number(point.lon)) ||
        typeof map === 'undefined' || !map || typeof L === 'undefined' || !L.circleMarker) {
        clearSkiProfileMapMarker(container);
        return;
    }

    const latLng = [Number(point.lat), Number(point.lon)];
    if (!container._skiProfileMapMarker) {
        container._skiProfileMapMarker = L.circleMarker(latLng, {
            pane: 'markerPane',
            radius: 7,
            color: '#ffffff',
            weight: 2,
            opacity: 1,
            fillColor: '#e53935',
            fillOpacity: 1,
            interactive: false,
            bubblingMouseEvents: false
        });
    } else {
        container._skiProfileMapMarker.setLatLng(latLng);
    }
    if (!map.hasLayer(container._skiProfileMapMarker)) {
        container._skiProfileMapMarker.addTo(map);
    }
}

function attachSkiProfileChartInteraction(container, points) {
    const body = container.querySelector('.ski-track-profile__body');
    const svg = body && body.querySelector('.ski-track-profile__chart');
    if (!svg) return;

    const valid = points.filter(point =>
        Number.isFinite(Number(point.distance_m)) && Number.isFinite(Number(point.elevation_m))
    );
    if (valid.length < 2) return;

    const width = 480;
    const left = 38;
    const right = 9;
    const top = 10;
    const bottom = 25;
    const plotWidth = width - left - right;
    const plotHeight = 154 - top - bottom;
    const maxDistance = Math.max(1, Number(valid[valid.length - 1].distance_m));
    let minElevation = Math.min(...valid.map(point => Number(point.elevation_m)));
    let maxElevation = Math.max(...valid.map(point => Number(point.elevation_m)));
    if (maxElevation - minElevation < 1) {
        minElevation -= 0.5;
        maxElevation += 0.5;
    }

    const cursorLine = svg.querySelector('.ski-track-profile__cursor-line');
    const cursorPoint = svg.querySelector('.ski-track-profile__cursor-point');
    const readout = body.querySelector('.ski-track-profile__cursor-readout');
    let lockedPoint = null;

    function nearestPoint(clientX) {
        const rect = svg.getBoundingClientRect();
        if (!rect.width) return valid[0];
        const svgX = (clientX - rect.left) / rect.width * width;
        const targetDistance = Math.max(0, Math.min(1, (svgX - left) / plotWidth)) * maxDistance;
        let low = 0;
        let high = valid.length - 1;
        while (low < high) {
            const middle = Math.floor((low + high) / 2);
            if (Number(valid[middle].distance_m) < targetDistance) low = middle + 1;
            else high = middle;
        }
        if (low > 0 && Math.abs(Number(valid[low - 1].distance_m) - targetDistance) <=
            Math.abs(Number(valid[low].distance_m) - targetDistance)) {
            low--;
        }
        return valid[low];
    }

    function showPoint(point) {
        const x = left + Number(point.distance_m) / maxDistance * plotWidth;
        const y = top + (maxElevation - Number(point.elevation_m)) /
            (maxElevation - minElevation) * plotHeight;
        cursorLine.setAttribute('x1', x.toFixed(1));
        cursorLine.setAttribute('x2', x.toFixed(1));
        cursorLine.setAttribute('visibility', 'visible');
        cursorPoint.setAttribute('cx', x.toFixed(1));
        cursorPoint.setAttribute('cy', y.toFixed(1));
        cursorPoint.setAttribute('visibility', 'visible');
        if (readout) {
            readout.textContent = formatSkiProfileNumber(Number(point.distance_m) / 1000, 2) +
                ' км · ' + formatSkiProfileNumber(point.elevation_m, 0) + ' м';
        }
        updateSkiProfileMapMarker(container, point);
    }

    function hidePoint() {
        cursorLine.setAttribute('visibility', 'hidden');
        cursorPoint.setAttribute('visibility', 'hidden');
        if (readout) readout.textContent = 'Наведите курсор или нажмите на график, чтобы отметить место на карте.';
        clearSkiProfileMapMarker(container);
    }

    container._skiProfileResetCursor = function () {
        lockedPoint = null;
        hidePoint();
    };

    svg.addEventListener('pointermove', event => {
        if (event.pointerType === 'touch') return;
        showPoint(nearestPoint(event.clientX));
    });
    svg.addEventListener('pointerleave', () => {
        if (lockedPoint) showPoint(lockedPoint);
        else hidePoint();
    });
    svg.addEventListener('click', event => {
        event.stopPropagation();
        lockedPoint = nearestPoint(event.clientX);
        showPoint(lockedPoint);
    });
    svg.addEventListener('pointerdown', event => event.stopPropagation());
    if (typeof L !== 'undefined' && L.DomEvent && L.DomEvent.disableClickPropagation) {
        L.DomEvent.disableClickPropagation(svg);
    }
}

function renderSkiTrackProfile(profile) {
    const summary = profile.summary || {};
    const points = Array.isArray(profile.points) ? profile.points : [];
    const fullProfile = profile.full_profile_available === true && points.length >= 2;
    const stats = buildSkiProfileStats(summary, fullProfile);
    const chart = fullProfile ? buildSkiElevationSvg(points) : '';
    const unavailableNote = chart ? '' :
        '<div class="ski-track-profile__note">Для этого набора линий доступна только сводная информация о рельефе.</div>';
    const cursorReadout = chart
        ? '<div class="ski-track-profile__cursor-readout">Наведите курсор или нажмите на график, чтобы отметить место на карте.</div>'
        : '';
    const disclaimer = '<div class="ski-track-profile__disclaimer">Данные рассчитаны автоматически по цифровой модели рельефа и могут отличаться от фактических высот и уклонов на местности.</div>';

    return stats + (chart || unavailableNote) + cursorReadout + disclaimer;
}

function getSkiTrackMapVariantState(track, sources, originalLayer) {
    let state = skiTrackMapVariantStates.get(track);
    if (!state) {
        state = {
            layers: new Map(),
            requests: new Map(),
            activeIndex: 0
        };
        skiTrackMapVariantStates.set(track, state);
    }
    if (sources.length && originalLayer && !state.layers.has(sources[0].path)) {
        state.layers.set(sources[0].path, originalLayer);
    }
    return state;
}

function setSkiTrackMapLayerVisibility(layer, visible) {
    if (!layer) return;
    layer._skiProfileVariantHidden = !visible;
    if (typeof layer.eachLayer === 'function') {
        layer.eachLayer(child => {
            child._skiProfileVariantHidden = !visible;
        });
    }
    if (typeof layer.setStyle === 'function') {
        layer.setStyle({
            opacity: visible ? 0.7 : 0,
            weight: visible ? 3 : 0
        });
    }
}

function activateSkiTrackMapVariant(state, path) {
    for (const [layerPath, layer] of state.layers.entries()) {
        setSkiTrackMapLayerVisibility(layer, layerPath === path);
    }
}

function bindSkiTrackVariantLayerEvents(layer) {
    layer.on('mouseover', function (event) {
        if (event.target && !event.target._skiProfileVariantHidden && event.target.setStyle) {
            event.target.setStyle({weight: 6, opacity: 1});
        }
    });
    layer.on('mouseout', function (event) {
        if (event.target && !event.target._skiProfileVariantHidden && event.target.setStyle) {
            event.target.setStyle({weight: 3, opacity: 0.7});
        }
    });
    layer.on('click', function (event) {
        const target = event.originalEvent && event.originalEvent.target;
        if (!target || !target.getAttribute) return;
        document.querySelectorAll('path.leaflet-interactive').forEach(pathElement => {
            if (pathElement !== target && pathElement.getAttribute('stroke-width') === '7') {
                pathElement.setAttribute('stroke-width', 3);
            }
        });
        const width = target.getAttribute('stroke-width');
        target.setAttribute('stroke-width', width === '6' || width === '3' ? 7 : 6);
    });
}

function loadSkiTrackMapVariant(track, sources, index, originalLayer, container) {
    const source = sources[index];
    if (!source || index < 0 || index >= sources.length) return Promise.resolve(null);
    const state = getSkiTrackMapVariantState(track, sources, originalLayer);
    state.activeIndex = index;

    if (state.layers.has(source.path)) {
        activateSkiTrackMapVariant(state, source.path);
        return Promise.resolve(state.layers.get(source.path));
    }
    if (state.requests.has(source.path)) return state.requests.get(source.path);

    if (typeof L === 'undefined' || !L.GPX) return Promise.resolve(null);
    const skiKindColors = {
        SKATE_ROUTE: '#0004ff',
        CLASSIC_ROUTE: '#1797ff',
        FICKLE_ROUTE: '#6244ad',
        FURROW: '#2e8c9d',
        WALKWAY: '#205050'
    };
    const trackColor = track && track.ski_kind
        ? (skiKindColors[track.ski_kind] || '#2454d3')
        : '#2454d3';

    let resolveRequest;
    let rejectRequest;
    const request = new Promise((resolve, reject) => {
        resolveRequest = resolve;
        rejectRequest = reject;
    });
    state.requests.set(source.path, request);

    let settled = false;
    let timeout = null;
    const finish = (error, gpxLayer) => {
        if (settled) return;
        settled = true;
        clearTimeout(timeout);
        state.requests.delete(source.path);
        if (error) rejectRequest(error);
        else resolveRequest(gpxLayer);
    };

    try {
        const gpxLayer = new L.GPX(source.path, {
            async: true,
            display_wpt: false,
            color: trackColor,
            pane: 'skiTracksPane',
            opacity: 0.7,
            weight: 3
        });
        gpxLayer.on('loaded', function () {
            if (typeof skiGroup !== 'undefined' && skiGroup && skiGroup.addLayer) {
                skiGroup.addLayer(gpxLayer);
            } else if (typeof map !== 'undefined' && map) {
                gpxLayer.addTo(map);
            }
            state.layers.set(source.path, gpxLayer);
            if (typeof buildTrackPopup === 'function') {
                gpxLayer.bindPopup(buildTrackPopup(track, gpxLayer), {maxWidth: popupWidth});
            }
            attachSkiTrackProfilePopup(track, gpxLayer);
            bindSkiTrackVariantLayerEvents(gpxLayer);

            if (Number(container.dataset.activeIndex) === index) {
                activateSkiTrackMapVariant(state, source.path);
            } else {
                setSkiTrackMapLayerVisibility(gpxLayer, false);
            }
            finish(null, gpxLayer);
        });
        gpxLayer.on('error', function (event) {
            finish(new Error('Не удалось загрузить GPX: ' + source.path));
        });
        timeout = setTimeout(() => {
            finish(new Error('Тайм-аут загрузки GPX: ' + source.path));
        }, 30000);
    } catch (error) {
        finish(error);
    }

    return request;
}

function loadSkiTrackProfileTab(container, sources, index, track, originalLayer) {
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
    if (container._skiProfileResetCursor) container._skiProfileResetCursor();
    else clearSkiProfileMapMarker(container);
    if (container.dataset.mapVariantError === String(index)) {
        delete container.dataset.mapVariantError;
    }
    body.innerHTML = '<div class="ski-track-profile__note">Загрузка данных…</div>';

    loadSkiTrackMapVariant(track, sources, index, originalLayer, container).catch(error => {
        console.warn('[Ski profile] Не удалось переключить линию на карте:', source.path, error);
        if (container.dataset.requestId === requestId) {
            container.dataset.mapVariantError = String(index);
        }
    });

    fetchSkiTrackProfile(url)
        .then(profile => {
            if (container.dataset.requestId !== requestId ||
                Number(container.dataset.activeIndex) !== index) return;
            body.innerHTML = renderSkiTrackProfile(profile);
            attachSkiProfileChartInteraction(container, Array.isArray(profile.points) ? profile.points : []);
            if (container.dataset.mapVariantError === String(index)) {
                const note = document.createElement('div');
                note.className = 'ski-track-profile__note';
                note.textContent = 'Не удалось переключить соответствующую линию на карте.';
                body.insertBefore(note, body.firstChild);
            }
        })
        .catch(error => {
            if (container.dataset.requestId !== requestId ||
                Number(container.dataset.activeIndex) !== index) return;
            body.innerHTML = '<div class="ski-track-profile__note">Не удалось загрузить данные о рельефе.</div>' +
                '<div class="ski-track-profile__disclaimer">Проверьте доступность файла профиля.</div>';
            console.warn('[Ski profile] Не удалось загрузить профиль:', url, error);
        });
}

function initializeSkiTrackProfile(container, track, originalLayer) {
    const sources = getSkiTrackProfileSources(track);
    if (!sources.length) {
        container.innerHTML = '<div class="ski-track-profile__heading">Рельеф</div>' +
            '<div class="ski-track-profile__note">Данные о рельефе недоступны.</div>';
        return;
    }

    const state = getSkiTrackMapVariantState(track, sources, originalLayer);
    const initialIndex = Math.max(0, Math.min(sources.length - 1, Number(state.activeIndex) || 0));
    const tabs = sources.length > 1
        ? '<div class="ski-track-profile__tabs" role="tablist" aria-label="Варианты GPX">' +
            sources.map((source, index) =>
                '<button type="button" class="ski-track-profile__tab' + (index === initialIndex ? ' is-active' : '') +
                '" data-profile-index="' + index + '" role="tab" aria-selected="' +
                (index === initialIndex ? 'true' : 'false') + '" aria-pressed="' +
                (index === initialIndex ? 'true' : 'false') + '">' +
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
                loadSkiTrackProfileTab(container, sources, index, track, originalLayer);
            }
        });
    }

    loadSkiTrackProfileTab(container, sources, initialIndex, track, originalLayer);
}

function attachSkiTrackProfilePopup(track, layer) {
    if (!layer || typeof layer.on !== 'function') return;
    const sources = getSkiTrackProfileSources(track);
    if (!sources.length) return;
    getSkiTrackMapVariantState(track, sources, layer);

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
        initializeSkiTrackProfile(container, track, layer);
    });

    layer.on('popupclose', event => {
        const popup = event.popup;
        const popupElement = popup && (typeof popup.getElement === 'function' ? popup.getElement() : popup._container);
        const popupContent = popupElement && popupElement.querySelector('.leaflet-popup-content');
        const container = popupContent && popupContent.querySelector('.ski-track-profile');
        if (container) {
            if (container._skiProfileResetCursor) container._skiProfileResetCursor();
            else clearSkiProfileMapMarker(container);
        }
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
