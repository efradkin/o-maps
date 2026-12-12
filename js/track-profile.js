/*
 * track-profile.js — профиль рельефа маршрута: сводка (длина, набор, сброс,
 * уклоны, высоты) и график высот с курсором.
 *
 * Данные: data/track-profiles/<путь GPX без .gpx>.json (схема
 * o-maps-track-profile-public-v1), по файлу на каждый GPX маршрута. У маршрута
 * с несколькими GPX - вкладка на каждый вариант.
 *
 * Используется:
 *   - в попапе трека на ski-tracks.html и tracks.html (main.js, setupTrackLayer:
 *     attachTrackProfilePopup); вкладки вариантов переключают и линию на карте;
 *   - на странице маршрута track.html (track-info.js: initTrackProfile).
 * Если на странице есть карта Leaflet (глобальная map), точка под курсором
 * графика отмечается на ней.
 *
 * Оформление - css/track-profile.css.
 */

// Публичные профили загружаются только когда нужны (открыт попап, страница маршрута).
const trackProfileRequests = new Map();

// Есть ли на странице карта, где отмечать точку под курсором графика.
function hasTrackProfileMap() {
    return typeof map !== 'undefined' && !!map && typeof L !== 'undefined' && !!L.circleMarker;
}

function trackProfileHint() {
    return hasTrackProfileMap()
        ? 'Наведите курсор или нажмите на график, чтобы отметить место на карте.'
        : 'Наведите курсор или нажмите на график, чтобы увидеть расстояние и высоту.';
}

function getTrackProfileSources(track) {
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

function getTrackProfileUrl(gpxPath) {
    if (typeof gpxPath !== 'string' || !/^tracks\/.+\.gpx$/i.test(gpxPath)) return null;
    return 'data/track-profiles/' + gpxPath.replace(/\.gpx$/i, '.json');
}

function fetchTrackProfile(url) {
    if (!trackProfileRequests.has(url)) {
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
                trackProfileRequests.delete(url);
                throw error;
            });
        trackProfileRequests.set(url, request);
    }
    return trackProfileRequests.get(url);
}

function escapeTrackProfileHtml(value) {
    return String(value ?? '').replace(/[&<>"']/g, ch => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
    })[ch]);
}

function formatTrackProfileNumber(value, digits = 0) {
    const number = Number(value);
    if (!Number.isFinite(number)) return null;
    return number.toLocaleString('ru-RU', {
        minimumFractionDigits: 0,
        maximumFractionDigits: digits
    });
}

function buildTrackProfileStats(summary, fullProfile) {
    const stats = [];
    const add = (label, value) => {
        if (value !== null && value !== undefined && value !== '') {
            stats.push('<div class="track-profile__stat"><span>' + label +
                '</span><b>' + value + '</b></div>');
        }
    };

    if (fullProfile) {
        const length = formatTrackProfileNumber(summary.length_km, 1);
        const ascent = formatTrackProfileNumber(summary.ascent_m, 0);
        const descent = formatTrackProfileNumber(summary.descent_m, 0);
        if (length !== null) add('Длина', length + ' км');
        if (ascent !== null) add('Набор', '+' + ascent + ' м');
        if (descent !== null) add('Сброс', '−' + descent + ' м');
    } else {
        const range = formatTrackProfileNumber(summary.elevation_range_m, 0);
        if (range !== null) add('Перепад высот', range + ' м');
    }

    const gradeHelp = '<abbr class="track-profile__help" tabindex="0" title="Максимальный уклон на протяжённом участке около 100 м. Короткие локальные перепады не учитываются." aria-label="Пояснение: максимальный уклон на протяжённом участке около 100 м. Короткие локальные перепады не учитываются.">ⓘ</abbr>';
    if (summary.max_uphill_grade_100m_pct != null && Number.isFinite(Number(summary.max_uphill_grade_100m_pct))) {
        add('Уклон вверх ' + gradeHelp, formatTrackProfileNumber(summary.max_uphill_grade_100m_pct, 1) + '%');
    }
    if (summary.max_downhill_grade_100m_pct != null && Number.isFinite(Number(summary.max_downhill_grade_100m_pct))) {
        add('Уклон вниз ' + gradeHelp, formatTrackProfileNumber(Math.abs(summary.max_downhill_grade_100m_pct), 1) + '%');
    }

    const min = formatTrackProfileNumber(summary.elevation_min_m, 0);
    const max = formatTrackProfileNumber(summary.elevation_max_m, 0);
    if (min !== null && max !== null) add('Высоты', min + '–' + max + ' м');
    return '<div class="track-profile__stats">' + stats.join('') + '</div>';
}

function buildTrackElevationSvg(points) {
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
            (width - right) + '" y2="' + y.toFixed(1) + '" class="track-profile__grid" />' +
            '<text x="' + (left - 6) + '" y="' + (y + 3).toFixed(1) +
            '" text-anchor="end" class="track-profile__axis-label">' +
            formatTrackProfileNumber(value, 0) + ' м</text>';
    }).join('');

    return '<svg class="track-profile__chart" viewBox="0 0 ' + width + ' ' + height +
        '" role="img" aria-label="Высотный профиль. ' + trackProfileHint() + '">' +
        grid +
        '<path d="' + area + '" class="track-profile__area" />' +
        '<path d="' + line + '" class="track-profile__line" />' +
        '<line class="track-profile__cursor-line" x1="' + left + '" y1="' + top +
        '" x2="' + left + '" y2="' + (top + plotHeight) + '" visibility="hidden" />' +
        '<circle class="track-profile__cursor-point" cx="' + left + '" cy="' + top +
        '" r="4" visibility="hidden" />' +
        '<text x="' + left + '" y="' + (height - 5) +
        '" class="track-profile__axis-label">0 км</text>' +
        '<text x="' + (width - right) + '" y="' + (height - 5) +
        '" text-anchor="end" class="track-profile__axis-label">' +
        formatTrackProfileNumber(maxDistance / 1000, 1) + ' км</text></svg>';
}

function clearTrackProfileMapMarker(container) {
    const marker = container && container._trackProfileMapMarker;
    if (marker && typeof map !== 'undefined' && map && map.hasLayer(marker)) {
        map.removeLayer(marker);
    }
    if (container) container._trackProfileMapMarker = null;
}

function updateTrackProfileMapMarker(container, point) {
    if (!point || !Number.isFinite(Number(point.lat)) || !Number.isFinite(Number(point.lon)) ||
        typeof map === 'undefined' || !map || typeof L === 'undefined' || !L.circleMarker) {
        clearTrackProfileMapMarker(container);
        return;
    }

    const latLng = [Number(point.lat), Number(point.lon)];
    if (!container._trackProfileMapMarker) {
        container._trackProfileMapMarker = L.circleMarker(latLng, {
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
        container._trackProfileMapMarker.setLatLng(latLng);
    }
    if (!map.hasLayer(container._trackProfileMapMarker)) {
        container._trackProfileMapMarker.addTo(map);
    }
}

function attachTrackProfileChartInteraction(container, points) {
    const body = container.querySelector('.track-profile__body');
    const svg = body && body.querySelector('.track-profile__chart');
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

    const cursorLine = svg.querySelector('.track-profile__cursor-line');
    const cursorPoint = svg.querySelector('.track-profile__cursor-point');
    const readout = body.querySelector('.track-profile__cursor-readout');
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
            readout.textContent = formatTrackProfileNumber(Number(point.distance_m) / 1000, 2) +
                ' км · ' + formatTrackProfileNumber(point.elevation_m, 0) + ' м';
        }
        updateTrackProfileMapMarker(container, point);
    }

    function hidePoint() {
        cursorLine.setAttribute('visibility', 'hidden');
        cursorPoint.setAttribute('visibility', 'hidden');
        if (readout) readout.textContent = trackProfileHint();
        clearTrackProfileMapMarker(container);
    }

    container._trackProfileResetCursor = function () {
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

function renderTrackProfile(profile) {
    const summary = profile.summary || {};
    const points = Array.isArray(profile.points) ? profile.points : [];
    const fullProfile = profile.full_profile_available === true && points.length >= 2;
    const stats = buildTrackProfileStats(summary, fullProfile);
    const chart = fullProfile ? buildTrackElevationSvg(points) : '';
    const unavailableNote = chart ? '' :
        '<div class="track-profile__note">Для этого набора линий доступна только сводная информация о рельефе.</div>';
    const cursorReadout = chart
        ? '<div class="track-profile__cursor-readout">' + trackProfileHint() + '</div>'
        : '';
    const disclaimer = '<div class="track-profile__disclaimer">Данные рассчитаны автоматически по цифровой модели рельефа и могут отличаться от фактических высот и уклонов на местности.</div>';

    return stats + (chart || unavailableNote) + cursorReadout + disclaimer;
}

// Загрузка и показ профиля варианта index в контейнере. options.onSelect(index,
// sources, container) - что ещё сделать при выборе варианта (в попапе на карте -
// показать его линию); может вернуть Promise, ошибка которого покажется заметкой.
function loadTrackProfileTab(container, sources, index, options = {}) {
    const source = sources[index];
    const url = source && getTrackProfileUrl(source.path);
    const body = container.querySelector('.track-profile__body');
    if (!url || !body) return;

    container.dataset.activeIndex = String(index);
    const requestId = String(Number(container.dataset.requestId || 0) + 1);
    container.dataset.requestId = requestId;

    container.querySelectorAll('.track-profile__tab').forEach(button => {
        const active = Number(button.dataset.profileIndex) === index;
        button.classList.toggle('is-active', active);
        button.setAttribute('aria-selected', active ? 'true' : 'false');
        button.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
    if (container._trackProfileResetCursor) container._trackProfileResetCursor();
    else clearTrackProfileMapMarker(container);
    if (container.dataset.variantError === String(index)) {
        delete container.dataset.variantError;
    }
    body.innerHTML = '<div class="track-profile__note">Загрузка данных…</div>';

    if (typeof options.onSelect === 'function') {
        Promise.resolve()
            .then(() => options.onSelect(index, sources, container))
            .catch(error => {
                console.warn('[Track profile] Не удалось переключить линию на карте:', source.path, error);
                if (container.dataset.requestId === requestId) {
                    container.dataset.variantError = String(index);
                }
            });
    }

    fetchTrackProfile(url)
        .then(profile => {
            if (container.dataset.requestId !== requestId ||
                Number(container.dataset.activeIndex) !== index) return;
            body.innerHTML = renderTrackProfile(profile);
            attachTrackProfileChartInteraction(container, Array.isArray(profile.points) ? profile.points : []);
            if (container.dataset.variantError === String(index)) {
                const note = document.createElement('div');
                note.className = 'track-profile__note';
                note.textContent = 'Не удалось переключить соответствующую линию на карте.';
                body.insertBefore(note, body.firstChild);
            }
        })
        .catch(error => {
            if (container.dataset.requestId !== requestId ||
                Number(container.dataset.activeIndex) !== index) return;
            body.innerHTML = '<div class="track-profile__note">Не удалось загрузить данные о рельефе.</div>' +
                '<div class="track-profile__disclaimer">Проверьте доступность файла профиля.</div>';
            console.warn('[Track profile] Не удалось загрузить профиль:', url, error);
        });
}

// Строит блок «Рельеф» в container: заголовок, вкладки вариантов (если GPX
// несколько), профиль. options: initialIndex - вариант при открытии, onSelect -
// см. loadTrackProfileTab.
function initTrackProfile(container, track, options = {}) {
    const sources = getTrackProfileSources(track);
    if (!sources.length) {
        container.innerHTML = '<div class="track-profile__heading">Рельеф</div>' +
            '<div class="track-profile__note">Данные о рельефе недоступны.</div>';
        return;
    }

    const initialIndex = Math.max(0, Math.min(sources.length - 1, Number(options.initialIndex) || 0));
    const tabs = sources.length > 1
        ? '<div class="track-profile__tabs" role="tablist" aria-label="Варианты GPX">' +
            sources.map((source, index) =>
                '<button type="button" class="track-profile__tab' + (index === initialIndex ? ' is-active' : '') +
                '" data-profile-index="' + index + '" role="tab" aria-selected="' +
                (index === initialIndex ? 'true' : 'false') + '" aria-pressed="' +
                (index === initialIndex ? 'true' : 'false') + '">' +
                escapeTrackProfileHtml(source.label || ('Вариант ' + (index + 1))) + '</button>'
            ).join('') + '</div>'
        : '';

    container.innerHTML = '<div class="track-profile__heading">Рельеф</div>' +
        tabs + '<div class="track-profile__body"></div>';

    if (sources.length > 1) {
        container.addEventListener('click', event => {
            const button = event.target.closest('.track-profile__tab');
            if (!button || !container.contains(button)) return;
            const index = Number(button.dataset.profileIndex);
            if (Number.isInteger(index) && index >= 0 && index < sources.length &&
                index !== Number(container.dataset.activeIndex)) {
                loadTrackProfileTab(container, sources, index, options);
            }
        });
    }

    loadTrackProfileTab(container, sources, initialIndex, options);
}

// --- Варианты маршрута на карте ---
// У маршрута с несколькими GPX карта рисует первый (getFirstTrack). Вкладка
// профиля показывает на карте линию своего варианта, остальные скрываются.
// Слой варианта грузится при первом выборе; его параметры, попап и группы -
// как у основного трека (getTrackLayerOptions, setupTrackLayer в main.js,
// addTrackVariantLayer в map-build-tracks.js).
const trackVariantStates = new WeakMap();

function getTrackVariantState(track, sources, originalLayer) {
    let state = trackVariantStates.get(track);
    if (!state) {
        state = {
            layers: new Map(),
            requests: new Map(),
            activeIndex: 0
        };
        trackVariantStates.set(track, state);
    }
    if (sources.length && originalLayer && !state.layers.has(sources[0].path)) {
        state.layers.set(sources[0].path, originalLayer);
    }
    return state;
}

function setTrackVariantLayerVisibility(layer, visible) {
    if (!layer) return;
    layer._trackVariantHidden = !visible;
    if (typeof layer.eachLayer === 'function') {
        layer.eachLayer(child => {
            child._trackVariantHidden = !visible;
        });
    }
    if (typeof layer.setStyle === 'function') {
        layer.setStyle({
            opacity: visible ? 0.7 : 0,
            weight: visible ? 3 : 0
        });
    }
}

function activateTrackVariant(state, path) {
    for (const [layerPath, layer] of state.layers.entries()) {
        setTrackVariantLayerVisibility(layer, layerPath === path);
    }
}

// Показывает на карте вариант index маршрута (загружает его GPX при первом
// выборе). Promise со слоем варианта или null, если карты нет.
function loadTrackVariantLayer(track, sources, index, originalLayer, container) {
    const source = sources[index];
    if (!source || index < 0 || index >= sources.length) return Promise.resolve(null);
    const state = getTrackVariantState(track, sources, originalLayer);
    state.activeIndex = index;

    if (state.layers.has(source.path)) {
        activateTrackVariant(state, source.path);
        return Promise.resolve(state.layers.get(source.path));
    }
    if (state.requests.has(source.path)) return state.requests.get(source.path);
    if (!hasTrackProfileMap() || !L.GPX) return Promise.resolve(null);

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
        const layerOptions = typeof getTrackLayerOptions === 'function'
            ? getTrackLayerOptions(track)
            : {async: true, display_wpt: false, opacity: 0.7, weight: 3};
        const gpxLayer = new L.GPX(source.path, layerOptions);
        gpxLayer.on('loaded', function () {
            if (typeof addTrackVariantLayer === 'function') {
                addTrackVariantLayer(track, gpxLayer);
            } else {
                gpxLayer.addTo(map);
            }
            state.layers.set(source.path, gpxLayer);
            if (typeof setupTrackLayer === 'function') {
                setupTrackLayer(track, gpxLayer);
            } else {
                attachTrackProfilePopup(track, gpxLayer);
            }

            if (Number(container.dataset.activeIndex) === index) {
                activateTrackVariant(state, source.path);
            } else {
                setTrackVariantLayerVisibility(gpxLayer, false);
            }
            finish(null, gpxLayer);
        });
        gpxLayer.on('error', function () {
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

// Блок «Рельеф» в попапе слоя трека: строится при первом открытии попапа.
// Вкладки вариантов переключают и линию на карте (loadTrackVariantLayer).
function attachTrackProfilePopup(track, layer) {
    if (!layer || typeof layer.on !== 'function') return;
    const sources = getTrackProfileSources(track);
    if (!sources.length) return;
    getTrackVariantState(track, sources, layer);

    const popupContentOf = event => {
        const popup = event.popup;
        const popupElement = popup && (typeof popup.getElement === 'function' ? popup.getElement() : popup._container);
        return popupElement && popupElement.querySelector('.leaflet-popup-content');
    };

    layer.on('popupopen', event => {
        const popupContent = popupContentOf(event);
        if (!popupContent) return;

        popupContent.classList.add('track-profile-popup');
        let container = popupContent.querySelector('.track-profile');
        if (!container) {
            container = document.createElement('div');
            container.className = 'track-profile';
            popupContent.appendChild(container);
        }
        if (container.dataset.initialized === 'true') return;
        container.dataset.initialized = 'true';
        const state = getTrackVariantState(track, sources, layer);
        initTrackProfile(container, track, {
            initialIndex: state.activeIndex,
            onSelect: (index, profileSources, profileContainer) =>
                loadTrackVariantLayer(track, profileSources, index, layer, profileContainer)
        });
    });

    layer.on('popupclose', event => {
        const popupContent = popupContentOf(event);
        const container = popupContent && popupContent.querySelector('.track-profile');
        if (container) {
            if (container._trackProfileResetCursor) container._trackProfileResetCursor();
            else clearTrackProfileMapMarker(container);
        }
    });
}
