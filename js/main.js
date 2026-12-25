
const MIN_ZOOM = 5; // одинаково для всех регионов (как было на all.html)
const MAX_ZOOM = 17;
const EMPTY_MAPS_ZOOM_LEVEL = 9;
const DEFAULT_ZOOM_LEVEL = 13;

const ZERO_LATLNG = new L.LatLng(0, 0);

let map;
let lastUserLocation = null;
let userLocationRequestPending = false;
let userNavigationActive = false;
let userLocationButton = null;
let userLocationMarker = null;
let userLocationAccuracy = null;
let userNavigationTrailLayer = null;
let userNavigationTrailPoints = [];
let userNavigationHeading = 0;
let userNavigationHeadingOrigin = null;

const USER_NAVIGATION_TRAIL_DURATION = 5 * 60 * 1000;
const USER_NAVIGATION_TRAIL_MAX_DISTANCE = 1000;
let layerControl;
let opacitySlider;
let notificationControl;
let overlayMapsContents;
let marker1, marker2, marker3;

let loaded = false;
let needToSync = false;
let tracksLoaded = false;
const TRACK_LOAD_CONCURRENCY = 4;
const TRACK_VIEW_PAD = 0.2;
const trackLoadQueue = [];
const trackQueuedPaths = new Set();
const trackLoadingPaths = new Set();
const trackLoadedPaths = new Set();
const trackFailedPaths = new Set();
const trackLocatePaths = new Set();
let activeTrackLoads = 0;
let trackUrlLocated = false;

let maxZindex = 1;
let enablePopup = false;

let popupWidth = isMobile ? "auto" : 500;

let editMode = false;
let mapOpacity = 1;
let imagesLoadCounter = 0;
let selectedOverlay, selectedMap;
let visibleMaps = 0;

let showMapsOnSmallZoom = false;
/*
let smosz = localStorage.getItem('showMapsOnSmallZoom');
if (smosz != null) {
    showMapsOnSmallZoom = (smosz === 'true');
}
*/
let enableFullSize = false;
let efs = localStorage.getItem('enableFullSize');
if (efs != null) {
    enableFullSize = (efs === 'true');
}
let hiddenButtonsMode = false;
let hbm = localStorage.getItem('hiddenButtonsMode');
if (HAS_NO_BUTTONS_PARAM || hbm != null) {
    hiddenButtonsMode = HAS_NO_BUTTONS_PARAM || (hbm === 'true');
}
loadTracksRequired = (typeof loadTracksRequired !== 'undefined') && loadTracksRequired;
if (loadTracksRequired) {
    hiddenButtonsMode = true;
}
let timeline = false;
let tl = localStorage.getItem('timeline');
if (tl != null) {
    timeline = (tl === 'true');
}

let mapOverlays = []; // all overlays to set their opacity

// Мелкий масштаб (зум <= EMPTY_MAPS_ZOOM_LEVEL): вместо картинок-подложек
// все карты рисуются одноцветными полигонами на одном общем <canvas>.
// Ничего не качается, в DOM один элемент вместо сотен, а переход через
// порог — это смена слоя, без перезагрузки src у картинок.
const OUTLINE_PANE = 'mapsOutlinePane';
const OUTLINE_FILL = '#636b2f';           // цвет maps/olive.png
let outlineRenderer = null;               // L.canvas, создаётся вместе с картой
let outlineGroup = L.layerGroup([]);      // полигоны показываемых карт
let revealedMaps = new Set();             // карты, открытые кликом на мелком масштабе
let lastOliveBand = null;

let oTracks = [];
if (typeof tracks !== 'undefined') {
    oTracks = [
        ...runTracks,
        ...skiTracks,
        ...tracks,
    ];
}

// Prepare the structures and overlay the maps
// Firstly load the specified map
if (MAP_NAME_PARAM) {
    let m = getMapForName(MAP_NAME_PARAM);
    if (m) {
        loadMap(m);
    }
}

function loadMaps() {
    if (ONLY_MAP_NAME_PARAM || ONLY_TRACK_NAME_PARAM) {
        return; // do nothing in this case
    }

    // Границы экрана берём один раз; попадание — по пересечению габаритов.
    // Без запаса VIEW_PAD: качаем только то, что реально видно.
    const viewBounds = map ? map.getBounds() : null;
    for (const m of oMaps) {
        if (m.loaded || !isMapAcceptable(m)) {
            continue;
        }
        if (viewBounds) {
            const b = mapLatLngBounds(m);
            if (!b || !viewBounds.intersects(b)) {
                continue;
            }
        }
        // у страницы со своим фильтром (pageMapFilter, «Карта карт») type значит своё - там и проверяется
        if (!TYPE_PARAM || typeof pageMapFilter === 'function' ||
            (m.type && m.type.includes(TYPE_PARAM)) || (TYPE_PARAM === 'FOREST' && !m.type)) {
            loadMap(m);
        }
    }
}

function isTrackLayerActive(t) {
    if (!map || !Array.isArray(t.type)) {
        return false;
    }
    const groups = {
        RUN: runGroup,
        WALK: walkGroup,
        SKI: skiGroup,
        VELO: veloGroup,
        WATER: waterGroup
    };
    return t.type.some(type => groups[type] && map.hasLayer(groups[type]));
}

function isTrackAcceptable(t) {
    if (START_NAME_PARAM && START_NAME_PARAM !== t.start) {
        return false;
    }
    const requiredTrackType = TRACK_TYPE_PARAM || (typeof SKI_TRACKS_PAGE !== 'undefined' && SKI_TRACKS_PAGE ? 'SKI' : null);
    if (requiredTrackType && (!t.type || !t.type.includes(requiredTrackType))) {
        return false;
    }
    if (TRACK_MONTH_PARAM && TRACK_MONTH_PARAM !== '0' && (!t.date || t.date.substring(5, 7) !== TRACK_MONTH_PARAM)) {
        return false;
    }
    const firstTrack = getFirstTrack(t);
    if (!firstTrack) {
        return false;
    }
    if (ONLY_TRACK_NAME_PARAM && !isTrackForParam(t, ONLY_TRACK_NAME_PARAM)) {
        return false;
    }
    return true;
}

function loadTracks() {
    if (!map || !loadTracksRequired) {
        return;
    }

    const viewBounds = map.getBounds().pad(TRACK_VIEW_PAD);
    for (let i = trackLoadQueue.length - 1; i >= 0; i--) {
        const item = trackLoadQueue[i];
        const bounds = TRACK_BOUNDS_INDEX[item.path];
        const isUrlTarget = isTrackForParam(item.track, TRACK_NAME_PARAM);
        if (!item.force && (!isTrackAcceptable(item.track) || !isTrackLayerActive(item.track) ||
            (!isUrlTarget && (!bounds || !viewBounds.intersects(L.latLngBounds([[bounds[0], bounds[1]], [bounds[2], bounds[3]]])))))) {
            trackQueuedPaths.delete(item.path);
            trackLoadQueue.splice(i, 1);
        }
    }

    for (const t of oTracks) {
        if (!isTrackAcceptable(t) || !isTrackLayerActive(t)) {
            continue;
        }

        const path = getFirstTrack(t);
        const bounds = TRACK_BOUNDS_INDEX[path];
        const isUrlTarget = isTrackForParam(t, TRACK_NAME_PARAM);
        if (!isUrlTarget && (!bounds || !viewBounds.intersects(L.latLngBounds([[bounds[0], bounds[1]], [bounds[2], bounds[3]]])))) {
            continue;
        }
        if (trackLoadedPaths.has(path) || trackQueuedPaths.has(path) || trackLoadingPaths.has(path) || trackFailedPaths.has(path)) {
            continue;
        }
        trackLoadQueue.push({track: t, path: path});
        trackQueuedPaths.add(path);
    }

    if (trackLoadQueue.length || activeTrackLoads) {
        if (!tracksLoaded) {
            showSpinner();
        }
        processTrackLoadQueue();
    } else if (!tracksLoaded) {
        finishTracksLoad();
    }
}

function processTrackLoadQueue() {
    while (activeTrackLoads < TRACK_LOAD_CONCURRENCY && trackLoadQueue.length) {
        const item = trackLoadQueue.shift();
        trackQueuedPaths.delete(item.path);
        trackLoadingPaths.add(item.path);
        activeTrackLoads++;
        loadTrack(item.track, item.path);
    }

    if (!activeTrackLoads && !trackLoadQueue.length) {
        finishTracksLoad();
    }
}

// Выделить трек так же, как щелчок по нему: жирная линия (stroke-width 7) без
// прозрачности. Прежний выделенный трек возвращается к обычной толщине, как в
// обработчике click. Наведение и уход мыши выделение не снимают (см. mouseout).
function selectTrackLayer(layer) {
    if (!layer || typeof layer.setStyle !== 'function') {
        return;
    }
    document.querySelectorAll('path.leaflet-interactive').forEach(function (pathElement) {
        if (pathElement.getAttribute('stroke-width') === '7') {
            pathElement.setAttribute('stroke-width', 3);
        }
    });
    layer.setStyle({weight: 7, opacity: 1});
    if (typeof layer.bringToFront === 'function') {
        layer.bringToFront();
    }
}

function locateTrack(t) {
    const path = getFirstTrack(t);
    if (!path) {
        return;
    }
    if (t.layer) {
        map.fitBounds(t.layer.getBounds());
        selectTrackLayer(t.layer);
        return;
    }

    trackLocatePaths.add(path);
    if (trackLoadedPaths.has(path)) {
        trackLocatePaths.delete(path);
        return;
    }
    if (!trackQueuedPaths.has(path) && !trackLoadingPaths.has(path)) {
        trackFailedPaths.delete(path);
        trackLoadQueue.push({track: t, path: path, force: true});
        trackQueuedPaths.add(path);
    } else {
        const queued = trackLoadQueue.find(item => item.path === path);
        if (queued) queued.force = true;
    }
    processTrackLoadQueue();
}

// Параметры слоя GPX маршрута: цвет по виду (на карте лыжных трасс - по
// ski_kind), своя панель на карте лыжных трасс. Общие для основного трека
// и вариантов, которые показывает профиль рельефа (track-profile.js).
function getTrackLayerOptions(t) {
    const skiPage = typeof SKI_TRACKS_PAGE !== 'undefined' && SKI_TRACKS_PAGE;
    const skiKindColors = {
        SKATE_ROUTE: '#0004ff',
        CLASSIC_ROUTE: '#1797ff',
        FICKLE_ROUTE: '#6244ad',
        FURROW: '#2e8c9d',
        WALKWAY: '#205050'
    };
    const typeColor = t.type ? color[t.type[0]] : 'brown';
    return {
        async: true,
        display_wpt: false,
        color: (skiPage && t.ski_kind) ? (skiKindColors[t.ski_kind] || typeColor) : typeColor,
        pane: skiPage ? 'skiTracksPane' : 'overlayPane',
        opacity: .7,
        weight: 3
    };
}

// Попап, рельеф и подсветка загруженного слоя трека t - и основного, и
// варианта из вкладки профиля рельефа (track-profile.js).
function setupTrackLayer(t, gpxLayer) {
    gpxLayer.bindPopup(buildTrackPopup(t, gpxLayer), {maxWidth: popupWidth});
    if (typeof attachTrackProfilePopup === 'function') {
        attachTrackProfilePopup(t, gpxLayer);
    }

    gpxLayer.on('mouseover', function (e) {
        if (e.target._trackVariantHidden) return;
        let target = e.originalEvent.target;
        let width = target.getAttribute('stroke-width');
        if (width !== '7') {
            e.target.setStyle({weight: 6, opacity: 1});
        }
    });
    gpxLayer.on('mouseout', function (e) {
        if (e.target._trackVariantHidden) return;
        let target = e.originalEvent.target;
        let width = target.getAttribute('stroke-width');
        if (width !== '7') {
            e.target.setStyle({weight: 3, opacity: .7});
        }
    });
    gpxLayer.on('click', function (e) {
        let target = e.originalEvent.target;
        document.querySelectorAll("path.leaflet-interactive").forEach(function (pathElement) {
            if (pathElement !== target && pathElement.getAttribute('stroke-width') === '7') {
                pathElement.setAttribute('stroke-width', 3);
            }
        });
        let width = target.getAttribute('stroke-width');
        target.setAttribute('stroke-width', width === '6' || width === '3' ? 7 : 6);
    });
}

function loadTrack(t, path) {
    let requestFinished = false;
    let layerAdded = false;
    let timeout = null;
    const finishRequest = function () {
        if (requestFinished) {
            return;
        }
        requestFinished = true;
        clearTimeout(timeout);
        trackLoadingPaths.delete(path);
        activeTrackLoads--;
        processTrackLoadQueue();
    };

    try {
        const gpxLayer = new L.GPX(path, getTrackLayerOptions(t));

        gpxLayer.on('loaded', function () {
            if (!layerAdded) {
                layerAdded = true;
                trackLoadedPaths.add(path);
                setupTrackLayer(t, gpxLayer);
                allocateMap(t, gpxLayer);
                if (trackLocatePaths.has(path)) {
                    trackLocatePaths.delete(path);
                    map.fitBounds(gpxLayer.getBounds());
                    selectTrackLayer(gpxLayer);
                }

                // трек из адреса (?track=, ?onlytrack= — и переход из поиска): показать и выделить
                if (!trackUrlLocated && isTrackForParam(t, TRACK_NAME_PARAM)) {
                    trackUrlLocated = true;
                    map.fitBounds(gpxLayer.getBounds());
                    selectTrackLayer(gpxLayer);
                }
            }
            finishRequest();
        });

        timeout = setTimeout(function () {
            if (!layerAdded) {
                trackFailedPaths.add(path);
                console.warn('Track loading timeout:', path);
            }
            finishRequest();
        }, 30000);
    } catch (e) {
        trackFailedPaths.add(path);
        console.log('Error loading track', t, e);
        finishRequest();
    }
}

// Собирает характеристики загруженного пользователем GPX/KML.
// Отдельные LineString считаются независимо: разрывы маршрута не соединяем.
function getUploadedTrackStats(layer) {
    const stats = {
        distanceKm: 0, pointCount: 0,
        elevationMin: Infinity, elevationMax: -Infinity,
        elevationCount: 0, ascent: 0, descent: 0,
        startTime: null, endTime: null, durationSec: null,
        avgPaceSecKm: null, avgSpeedKmh: null, maxSpeedKmh: null,
        avgHeartRate: null, maxHeartRate: null
    };

    const lines = [];
    const timeArrays = [];
    const heartRateArrays = [];
    const seenFeatures = new Set();

    function flattenValues(value, target) {
        if (!Array.isArray(value)) return;
        value.forEach(item => Array.isArray(item) ? flattenValues(item, target) : target.push(item));
    }

    function visit(current) {
        if (!current) return;
        if (current.feature && current.feature.properties && !seenFeatures.has(current.feature)) {
            seenFeatures.add(current.feature);
            const props = current.feature.properties;
            if (props.coordTimes) timeArrays.push(props.coordTimes);
            if (props.heartRates) heartRateArrays.push(props.heartRates);
        }
        if (current instanceof L.Polyline && !(current instanceof L.Polygon)) {
            const latlngs = current.getLatLngs();
            collectLines(latlngs);
        }
        if (current.eachLayer) current.eachLayer(visit);
    }

    function collectLines(latlngs) {
        if (!Array.isArray(latlngs) || !latlngs.length) return;
        if (latlngs[0] && Number.isFinite(latlngs[0].lat) && Number.isFinite(latlngs[0].lng)) {
            lines.push(latlngs);
        } else {
            latlngs.forEach(collectLines);
        }
    }

    visit(layer);

    const times = [];
    timeArrays.forEach(a => flattenValues(a, times));
    const heartRates = [];
    heartRateArrays.forEach(a => flattenValues(a, heartRates));

    let timeIndex = 0;
    const speedIntervals = [];
    const validTimes = [];

    // Расстояние от точки до отрезка между соседними точками.
    // Локальная проекция достаточна для коротких GPS-интервалов.
    function distanceToSegment(point, start, end) {
        const latScale = 111320;
        const lngScale = latScale * Math.cos(point.lat * Math.PI / 180);
        const ax = (start.lng - point.lng) * lngScale;
        const ay = (start.lat - point.lat) * latScale;
        const bx = (end.lng - point.lng) * lngScale;
        const by = (end.lat - point.lat) * latScale;
        const dx = bx - ax;
        const dy = by - ay;
        const lengthSquared = dx * dx + dy * dy;
        if (!lengthSquared) return Math.hypot(ax, ay);
        const projection = Math.max(0, Math.min(1, -(ax * dx + ay * dy) / lengthSquared));
        return Math.hypot(ax + projection * dx, ay + projection * dy);
    }

    // Удаляем только одиночную точку, которая резко уходит в сторону
    // и возвращается к соседней траектории. Абсолютного ограничения скорости нет.
    function isIsolatedGpsSpike(previous, current, next) {
        if (![previous.timestamp, current.timestamp, next.timestamp].every(Number.isFinite)) return false;
        if (current.timestamp <= previous.timestamp || next.timestamp <= current.timestamp) return false;

        const firstLeg = previous.point.distanceTo(current.point);
        const secondLeg = current.point.distanceTo(next.point);
        const directDistance = previous.point.distanceTo(next.point);
        const detourDistance = firstLeg + secondLeg;
        if (detourDistance < 60) return false;

        const returnsNearTrack = directDistance <= Math.max(25, detourDistance * 0.15);
        const largeDetour = detourDistance - directDistance >= 50;
        const farFromNeighbourLine = distanceToSegment(current.point, previous.point, next.point) >= 30;
        return returnsNearTrack && largeDetour && farFromNeighbourLine;
    }

    lines.forEach(line => {
        stats.pointCount += line.length;
        const samples = [];
        for (let i = 0; i < line.length; i++) {
            const point = line[i];
            if (i > 0) {
                const distanceKm = line[i - 1].distanceTo(point) / 1000;
                stats.distanceKm += distanceKm;
                if (Number.isFinite(point.alt) && Number.isFinite(line[i - 1].alt)) {
                    const delta = point.alt - line[i - 1].alt;
                    if (delta > 0) stats.ascent += delta;
                    else stats.descent -= delta;
                }
            }
            if (Number.isFinite(point.alt)) {
                stats.elevationMin = Math.min(stats.elevationMin, point.alt);
                stats.elevationMax = Math.max(stats.elevationMax, point.alt);
                stats.elevationCount++;
            }
            const rawTime = times[timeIndex++];
            const timestamp = rawTime ? Date.parse(rawTime) : NaN;
            if (Number.isFinite(timestamp)) validTimes.push(timestamp);
            samples.push({ point, timestamp });
        }

        // Сначала исключаем одиночные геометрические выбросы.
        // Сам трек, его длина и высотные характеристики остаются нетронутыми.
        const cleanSamples = samples.filter((sample, index) => {
            if (index === 0 || index === samples.length - 1) return true;
            return !isIsolatedGpsSpike(samples[index - 1], sample, samples[index + 1]);
        });

        const intervals = [];
        for (let i = 1; i < cleanSamples.length; i++) {
            const previous = cleanSamples[i - 1];
            const current = cleanSamples[i];
            const seconds = (current.timestamp - previous.timestamp) / 1000;
            const km = previous.point.distanceTo(current.point) / 1000;
            intervals.push({
                speed: Number.isFinite(seconds) && seconds > 0 && km > 0
                    ? km / (seconds / 3600) : 0,
                seconds
            });
        }

        // Настройки фильтра GPS-выбросов.
        // Очень быстрые, но кратковременные скачки отсекаются отдельно от
        // адаптивного фильтра. Это не ограничение скорости: длинные серии
        // быстрых интервалов сохраняются независимо от значения скорости.
        const extremeJumpSpeedKmh = 180; // Порог экстремального скачка
        const extremeJumpMaxDurationSec = 10; // Максимальная длительность такого скачка
        const spikeMinSpeedKmh = 20; // Минимальная скорость для поиска коротких всплесков
        const spikeMultiplier = 2.5; // Во сколько раз всплеск должен превышать обычную скорость
        const spikeMaxDurationSec = 60; // Максимальная длительность всплеска
        const baselineWindow = 3; // Количество соседних интервалов для оценки обычной скорости
/*
        Как менять чувствительность:
        - Более чувствительный фильтр: уменьшать spikeMultiplier (например, с 2.5 до 2).
        - Менее чувствительный: увеличивать его до 3–4.
        - Для более продолжительных выбросов увеличивать spikeMaxDurationSec.
*/

        function median(values) {
            if (!values.length) return 0;
            const sorted = values.slice().sort((a, b) => a - b);
            const middle = Math.floor(sorted.length / 2);
            return sorted.length % 2
                ? sorted[middle]
                : (sorted[middle - 1] + sorted[middle]) / 2;
        }

        // Фильтр кратковременных экстремальных скачков.
        // Например, перемещение на километры за секунду или короткий кластер
        // GPS-прыжков. Обязательно требуем нормальные интервалы с обеих сторон:
        // устойчивое быстрое движение не отбрасывается.
        for (let i = 0; i < intervals.length;) {
            if (intervals[i].speed <= extremeJumpSpeedKmh) {
                i++;
                continue;
            }

            const runStart = i;
            let runDuration = 0;
            while (i < intervals.length && intervals[i].speed > extremeJumpSpeedKmh) {
                runDuration += intervals[i].seconds > 0 ? intervals[i].seconds : 0;
                i++;
            }
            const runEnd = i - 1;
            const hasNormalBefore = runStart > 0 &&
                intervals[runStart - 1].speed <= extremeJumpSpeedKmh;
            const hasNormalAfter = runEnd < intervals.length - 1 &&
                intervals[runEnd + 1].speed <= extremeJumpSpeedKmh;

            if (runDuration > 0 && runDuration <= extremeJumpMaxDurationSec &&
                hasNormalBefore && hasNormalAfter) {
                for (let j = runStart; j <= runEnd; j++) {
                    intervals[j].ignoreForMaxSpeed = true;
                }
            }
        }

        // Находим короткие последовательности быстрых интервалов,
        // резко выделяющиеся на фоне движения до и после них.
        for (let i = 0; i < intervals.length;) {
            if (intervals[i].speed <= spikeMinSpeedKmh) {
                i++;
                continue;
            }

            const runStart = i;
            let runDuration = 0;
            while (i < intervals.length && intervals[i].speed > spikeMinSpeedKmh) {
                runDuration += intervals[i].seconds > 0 ? intervals[i].seconds : 0;
                i++;
            }
            const runEnd = i - 1;

            if (runDuration <= 0 || runDuration > spikeMaxDurationSec ||
                runStart === 0 || runEnd === intervals.length - 1) {
                continue;
            }

            const before = intervals
                .slice(Math.max(0, runStart - baselineWindow), runStart)
                .map(item => item.speed)
                .filter(speed => speed > 0 && speed <= spikeMinSpeedKmh);
            const after = intervals
                .slice(runEnd + 1, Math.min(intervals.length, runEnd + 1 + baselineWindow))
                .map(item => item.speed)
                .filter(speed => speed > 0 && speed <= spikeMinSpeedKmh);

            // Нужен обычный участок с обеих сторон: без него нельзя уверенно
            // отличить GPS-всплеск от действительно продолжительного движения.
            if (!before.length || !after.length) continue;

            const baselineSpeed = median(before.concat(after));
            const threshold = Math.max(spikeMinSpeedKmh, baselineSpeed * spikeMultiplier);
            const isSpikeBurst = baselineSpeed > 0 &&
                intervals.slice(runStart, runEnd + 1)
                    .every(item => item.speed > threshold);

            if (isSpikeBurst) {
                for (let j = runStart; j <= runEnd; j++) {
                    intervals[j].ignoreForMaxSpeed = true;
                }
            }
        }

        intervals.forEach(interval => {
            if (!interval.ignoreForMaxSpeed && interval.speed > 0) {
                speedIntervals.push(interval.speed);
            }
        });
    });

    stats.distanceKm = Number(stats.distanceKm.toFixed(3));
    stats.ascent = Math.round(stats.ascent);
    stats.descent = Math.round(stats.descent);
    stats.elevationMin = stats.elevationCount ? Math.round(stats.elevationMin) : null;
    stats.elevationMax = stats.elevationCount ? Math.round(stats.elevationMax) : null;

    if (validTimes.length >= 2) {
        stats.startTime = Math.min(...validTimes);
        stats.endTime = Math.max(...validTimes);
        stats.durationSec = Math.round((stats.endTime - stats.startTime) / 1000);
        if (stats.durationSec > 0 && stats.distanceKm > 0) {
            stats.avgSpeedKmh = stats.distanceKm / (stats.durationSec / 3600);
            stats.avgPaceSecKm = stats.durationSec / stats.distanceKm;
        }
    }
    const validSpeeds = speedIntervals.filter(v => Number.isFinite(v) && v > 0);
    if (validSpeeds.length) stats.maxSpeedKmh = Math.max(...validSpeeds);

    const validHeartRates = heartRates.map(Number).filter(v => Number.isFinite(v) && v > 0 && v < 260);
    if (validHeartRates.length) {
        stats.avgHeartRate = Math.round(validHeartRates.reduce((a, b) => a + b, 0) / validHeartRates.length);
        stats.maxHeartRate = Math.max(...validHeartRates);
    }
    return stats;
}

function formatUploadedDuration(seconds) {
    if (!Number.isFinite(seconds) || seconds <= 0) return '';
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    return hours ? `${hours}:${String(minutes).padStart(2, '0')}:${String(secs).padStart(2, '0')}` : `${minutes}:${String(secs).padStart(2, '0')}`;
}

function formatUploadedPace(secondsPerKm) {
    if (!Number.isFinite(secondsPerKm) || secondsPerKm <= 0) return '';
    const total = Math.round(secondsPerKm);
    return `${Math.floor(total / 60)}:${String(total % 60).padStart(2, '0')} мин/км`;
}

function buildUploadedTrackPopup(filename, format, stats) {
    const safeName = htmlEscape(filename || 'Загруженный трек');
    const safeFormat = htmlEscape(String(format || 'gpx').toUpperCase());
    let result = '<div class="popup-header popup-left-header">O-MAPS</div>';
    result += '<div class="popup-header popup-right-header">' + safeFormat + ' · МАРШРУТ</div>';
    result += '<img src="./logo/o-maps.webp" alt="O-Maps" class="popup-logo" />';
    result += '<div class="popup-text"><b>' + safeName + '</b><hr />';

    if (stats.startTime !== null) {
        const start = new Date(stats.startTime);
        const end = new Date(stats.endTime);
        const dateText = start.toLocaleDateString('ru-RU');
        const timeText = start.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });
        result += '<b>Дата:</b> ' + dateText + '<br />';
        result += '<b>Начало:</b> ' + timeText;
        const endText = end.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });
        result += ' — ' + endText + '<br />';
    }
    if (stats.distanceKm > 0) result += '<b>Длина:</b> ' + stats.distanceKm.toFixed(2) + ' км.<br />';
    if (stats.durationSec !== null) result += '<b>Продолжительность:</b> ' + formatUploadedDuration(stats.durationSec) + '.<br />';
    if (stats.avgPaceSecKm !== null) result += '<b>Средний темп:</b> ' + formatUploadedPace(stats.avgPaceSecKm) + '.<br />';
    if (stats.avgSpeedKmh !== null) result += '<b>Средняя скорость:</b> ' + stats.avgSpeedKmh.toFixed(1).replace('.', ',') + ' км/ч.<br />';
    if (stats.maxSpeedKmh !== null) result += '<b>Максимальная скорость:</b> ' + stats.maxSpeedKmh.toFixed(1).replace('.', ',') + ' км/ч.<br />';
    if (stats.pointCount > 0) result += '<b>Точек:</b> ' + stats.pointCount.toLocaleString('ru-RU') + '.<br />';
    if (stats.elevationMin !== null && stats.elevationMax !== null) {
        result += '<b>Высота:</b> ' + stats.elevationMin + '–' + stats.elevationMax + ' м.';
        result += ' (набор ' + stats.ascent + ' м, сброс ' + stats.descent + ' м)<br />';
    }
    if (stats.avgHeartRate !== null) {
        result += '<b>Пульс:</b> ' + stats.avgHeartRate + ' уд./мин в среднем';
        result += ', максимум ' + stats.maxHeartRate + ' уд./мин.<br />';
    }
    result += '</div>';
    return result;
}

function finishTracksLoad() {
    tracksLoaded = true;
    hideSpinner();
    visibleMaps = recalculateLayers();
}

function buildTrackPopup(t, gpxLayer) {
    let firstTrack = getFirstTrack(t);
    let result = '<div class="popup-header popup-left-header">O-MAPS</div>';
    let markir = '';
    if (t.markir) {
        markir += '<img src="./images/favorite.png" title="Маркированный маршрут" alt="Маркир" /> &nbsp;';
    }
    let typesList = getTypesList(t, true);
    if (!typesList.length) {
        typesList = 'МАРШРУТ';
    }
    result += '<div class="popup-header popup-right-header">' + markir + typesList + '</div>';

    // картинка
    result += '<img src="' + trackPicture(t) + '" alt="Лого" class="popup-logo" /><div class="popup-text">';

    // имя, ссылка, год и длина трека
    result += '<b>';
    if (t.link) {
        result += '<a href="' + t.link + '">' + t.name + '</a>';
    } else {
        result += t.name;
    }
    if (gpxLayer.len > 0) {
        let len = gpxLayer._humanLen(gpxLayer.len);
        result += ' (' + len + ')';
    }
    // ссылка на страничку маршрута
    const trackId = getTrackId(t);
    result += buildTrackInfo(trackId);
    result += '</b> ';
    result += buildTrackDownloadLinks(t);
    result += '<hr />';

    // инфа о маршруте
    let info = '';
    if (t.sneg) {
        info += `Состояние трассы на <a href="https://sneg.today/tracks/${t.sneg}"><b>❄️ sneg.today</b></a>.<br />`;
    }
    let y = year(t);
    if (y) {
        const date = t.date ? formatDate(t, true, false) : t.year;
        info += `<b>${date}</b>. `;
    }
    if (t.start) {
        info += `<b>${getMapStarts(t)}</b> `;
    }
    if (t.info) {
        info += t.info;
    }
    if (t.results) {
        info += ' <a href="' + t.results + '">Результаты</a>.';
    }
    // Картинки
    if (t.pics) {
        info += ' <a href="#" onClick="openModal(' + picCounter + '); return false;">Картинки</a>.';
        for (let p = 1; p <= t.pics[1]; p++) {
            let url = 'tracks/' + t.pics[0] + '/pic_' + p + '.webp';
            images.push(url);
            picCounter++;
        }
    }
    if (t.video) {
        if (isObject(t.video)) {
            info += '<br/>Видео:<br/><ol>'
            for (const name in t.video) {
                info += `<li><a href="${t.video[name]}">${name}</a></li>`;
            }
            info += '</ol>'

        } else {
            info += ' <a href="' + t.video + '"> Видео</a>.';
        }
    }

    if (t.source) {
        info += builSources(t) + '.';
    }

    if (info) {
        result += info;
    }

    // последние гонки на маршруте (поле track в календаре)
    result += buildTrackEventsDescription(trackId, findEventsForTrack(t), info);

    let trackLinkUrl = trackLink(firstTrack, false);
    let copyCick = 'onclick="copyToClipboard(\'' + trackLinkUrl + '\'); return false;"';
    result += '<br />Поделиться <a href="' + trackLinkUrl + '">ссылкой</a> на маршрут: <a href="#" ' + copyCick + '><img src="./images/copy.png" alt="Copy" title="Copy" style="margin-bottom: -3px;" /></a>';

    // скрыть трек
    let hideCick = 'onclick="hideTrack(map, \'' + firstTrack + '\'); return false;"';
    result += '<br /><div class="hide-map-link"><a href="#" ' + hideCick + '>Скрыть этот трек</a></div>';

    result += '</div>';

    return result;
}

// Галочки переключателя слоёв запоминаются в браузере, как место и масштаб карты:
// localStorage REGION_KEY + '.layers' = {название слоя: true|false}. Пишутся только слои,
// которые переключал пользователь, остальные открываются как задано на странице.
// У tracks.html тот же REGION_KEY, что у spb.html, но слои другие - поэтому свой ключ.
const LAYERS_KEY = (typeof REGION_KEY !== 'undefined' ? REGION_KEY : 'map') + (loadTracksRequired ? '.tracks' : '') + '.layers';

// Если адрес сам задаёт, что показать (конкретная карта, старт, автор, слой и т.п.), страница
// открывается со слоями по умолчанию, и галочки не запоминаются.
const LAYERS_URL_PARAMS = ['map', 'onlymap', 'track', 'onlytrack', 'tracks', 'track-type', 'track-month',
    'type', 'start', 'startYear', 'year', 'all-years', 'retro', 'author', 'owner', 'planner', 'region',
    'wo-author', 'only-wo-author', 'only-wo-full', 'restricted', 'ocad', 'orders', 'me', 'only-me', 'major',
    'calendar', 'event-type', 'poi', 'oopt', 'embedded'];

function isLayersStateUsed() {
    // у «Карты карт» (pageOverlayContents) своё запоминание - в map-of-maps.js
    return typeof pageOverlayContents !== 'function' && !LAYERS_URL_PARAMS.some(p => urlParams.has(p));
}

function layerStateName(label) {
    return label.replace(/<[^>]*>/g, '').trim();
}

function loadLayersState() {
    try {
        return JSON.parse(localStorage.getItem(LAYERS_KEY)) || {};
    } catch (e) {
        return {};
    }
}

function saveLayerState(label, on) {
    if (isLayersStateUsed()) {
        const state = loadLayersState();
        state[layerStateName(label)] = on;
        localStorage.setItem(LAYERS_KEY, JSON.stringify(state));
    }
}

// Включить/выключить слои по сохранённым галочкам. Вызывается до создания переключателя
// (он сам берёт состояние галочек с карты) и после createPane() для слоёв со своими pane.
function restoreLayersState(contents) {
    if (!isLayersStateUsed()) {
        return;
    }
    const state = loadLayersState();
    for (const label in contents) {
        const layer = contents[label];
        const on = state[layerStateName(label)];
        if (!layer || typeof on !== 'boolean') {
            continue;
        }
        if (on) {
            activateLayer(layer);
            map.addLayer(layer);
        } else {
            removeFromArray(activeLayers, layer);
            map.removeLayer(layer);
        }
    }
}

// Слайдер годов (starts.html) тоже запоминается: REGION_KEY + '.years' = 'начало,конец',
// для одного года (без «Диапазона») - отдельно, '.years.single' = 'год'. Крайнее положение
// хранится пустым: появится новый год - слайдер по-прежнему дойдёт до конца.
function yearsKey() {
    return (typeof REGION_KEY !== 'undefined' ? REGION_KEY : 'map') + (timeline ? '.years.single' : '.years');
}

// начальное положение слайдера: [год] или [начало, конец]; years - все годы по порядку
function initialSliderYears(years) {
    const first = years[0];
    const last = years[years.length - 1];
    const saved = isLayersStateUsed() ? (localStorage.getItem(yearsKey()) || '').split(',') : [];
    const pick = (year, def) => years.includes(year) ? year : def;
    if (timeline) {
        return [YEAR_PARAM ?? pick(saved[0], last)];
    }
    const start = pick(saved[0], first);
    const end = pick(saved[1], last);
    return Number(start) <= Number(end) ? [start, end] : [first, last];
}

function saveSliderYears(years, vals) {
    if (!isLayersStateUsed()) {
        return;
    }
    const last = years[years.length - 1];
    const [start, end] = vals.split(',');
    const value = timeline
        ? (start === last ? '' : start)
        : (start === years[0] ? '' : start) + ',' + (end === last ? '' : end);
    if (value === '' || value === ',') {
        localStorage.removeItem(yearsKey());
    } else {
        localStorage.setItem(yearsKey(), value);
    }
}

let searchBox;
if (mapElement) {

    let savedState;
    if (!MAP_NAME_PARAM) {
        savedState = loadMapState(REGION_KEY);
    }
    if (MAP_NAME_PARAM) {
        let m = getMapForName(MAP_NAME_PARAM);
        if (m) {
            // включить слои, без которых syncMaps() эту карту не покажет.
            // На лыжных трассах в «Картах» и зимние (isMapAcceptable), а в oMaps
            // других карт там нет - слой «Карты» включаем всегда.
            const skiPage = typeof SKI_TRACKS_PAGE !== 'undefined' && SKI_TRACKS_PAGE;
            if (isRogaine(m) || skiPage) {
                if (typeof rogaineGroup !== 'undefined') {
                    activateLayer(rogaineGroup);
                }
            } else {
                if (isFun(m)) {
                    if (typeof funGroup !== 'undefined') {
                        activateLayer(funGroup);
                    }
                }
                if (isSpecialMap(m)) {
                    if (typeof specialGroup !== 'undefined') {
                        activateLayer(specialGroup);
                    }
                }
                let y = year(m);
                if (y && y < 2000) {
                    if (typeof groupRetro !== 'undefined') {
                        activateLayer(groupRetro);
                    }
                    if (typeof group90th !== 'undefined') {
                        activateLayer(group90th);
                    }
                }
            }
        }
    } else if (START_NAME_PARAM === 'major' && !isNull(groupRetro)) {
        activeLayers.push(groupRetro, group90th);
    }
    if (!loadTracksRequired && (TRACK_NAME_PARAM || HAS_TRACKS_PARAM)) {
        activeLayers.push(tracksGroup);
    }
    let x = centerX;
    let y = centerY;
    if (savedState) {
        x = savedState.lat;
        y = savedState.lng;
    }
    if (X_PARAM) x = X_PARAM;
    if (Y_PARAM) y = Y_PARAM;
    let zoom = DEFAULT_ZOOM_LEVEL;
    if (savedState) zoom = savedState.zoom;
    if (ZOOM_PARAM) zoom = ZOOM_PARAM;
    map = L.map('map', {
        attributionControl: false,
        zoomControl: false,
        minZoom: MIN_ZOOM,
        maxZoom: MAX_ZOOM,
        center: [x, y],
        zoom: zoom,
        layers: activeLayers,
        contextmenu: true,
        contextmenuWidth: 190,
        contextmenuItems: buildContextmenuItems()
    });
    const initialBaseLayer = activeLayers.find(layer =>
        [osmLayer, openTopoLayer, yandexLayer, yandexSatelliteLayer].includes(layer));
    monitorBaseLayerAvailability(map, {
        osm: osmLayer,
        yandex: yandexLayer,
        satellite: yandexSatelliteLayer
    }, initialBaseLayer);

    // Специализированный порядок слоёв лыжной страницы:
    // карты (overlayPane 400) → OpenSnowMap (420) →
    // Strava Winter Heatmap (430) → лыжные GPX (440) → POI (markerPane 600).
    if (typeof SKI_TRACKS_PAGE !== 'undefined' && SKI_TRACKS_PAGE) {
        map.createPane('stravaWinterPane');
        map.getPane('stravaWinterPane').style.zIndex = 410;
        map.createPane('skiOsmPane');
        map.getPane('skiOsmPane').style.zIndex = 420;
        map.createPane('skiTracksPane');
        map.getPane('skiTracksPane').style.zIndex = 440;
        // Оба слоя можно переключать на любом масштабе.
        // Ниже z9 скрываем их panes, не меняя opacity и состояние checkbox.
        // При возвращении в рабочий масштаб обновляем Strava-тайлы,
        // чтобы не показывать растянутые изображения предыдущего масштаба.
        const updateSkiOverlayZoom = function () {
            const showOverlays = map.getZoom() >= 9;
            const skiPane = map.getPane('skiOsmPane');
            const stravaPane = map.getPane('stravaWinterPane');
            if (skiPane) {
                skiPane.style.display = showOverlays ? '' : 'none';
            }
            if (stravaPane) {
                stravaPane.style.display = showOverlays ? '' : 'none';
            }
            if (showOverlays && stravaWinterLayer && map.hasLayer(stravaWinterLayer)) {
                stravaWinterLayer.redraw();
            }
        };
        map.on('zoomend', updateSkiOverlayZoom);
        updateSkiOverlayZoom();
    }

    // Полигоны мелкого масштаба — под картинками (overlayPane = 400), чтобы
    // открытая кликом карта ложилась поверх
    map.createPane(OUTLINE_PANE);
    map.getPane(OUTLINE_PANE).style.zIndex = 399;
    outlineRenderer = L.canvas({pane: OUTLINE_PANE, padding: VIEW_PAD});

    if (ooptLayer) {
        map.createPane(OOPT_TOP_PANE);
        map.getPane(OOPT_TOP_PANE).style.zIndex = 500;
        if (HAS_OOPT_PARAM) {
            ooptLayer.addTo(map);
        }
    }

    // --- notifications (https://gitlab.com/manuel.richter95/leaflet.notifications)
    notificationControl = L.control
        .notifications({
            timeout: 10000,
            className: 'modern',
            position: 'bottomleft',
            closable: true,
            dismissable: true,
        }).addTo(map);

    map.on('click', onMapClick);
    // После zoomend Leaflet всегда шлёт moveend, так что одного обработчика
    // хватает и на сдвиг, и на зум: догрузить карты у экрана и пересобрать DOM.
    map.on('moveend resize', function () {
        loadMaps();
        if (loadTracksRequired) {
            loadTracks();
        }
        syncMaps();
    });
    map.on('overlayadd overlayremove', function () {
        visibleMaps = recalculateLayers();
    });
    // Все слои-группы карт (включая «Рогейн» и «Необычные») работают одинаково:
    // чекбокс/пункт меню меняет activeLayers, а показ пересчитывает syncMaps()
    map.on('overlayadd', function (e) {
        activateLayer(overlayMapsContents[e.name]);
        saveLayerState(e.name, true);
        syncMaps();
        if (loadTracksRequired && allOrientGroups.includes(e.layer)) {
            loadTracks();
        }
    });

    map.on('overlayremove', function (e) {
        removeFromArray(activeLayers, overlayMapsContents[e.name]);
        saveLayerState(e.name, false);
        syncMaps();
    });

    // Save the map state whenever the map is moved or zoomed
    map.on('moveend', () => saveMapState(map, REGION_KEY));
    map.on('zoomend', () => saveMapState(map, REGION_KEY));

    map.on('baselayerchange', function (e) {
        switch (e.layer) {
            case osmLayer:
                background = BACKGROUND_OSM;
                break
            case openTopoLayer:
                background = BACKGROUND_TOPO;
                break
            case yandexSatelliteLayer:
                background = BACKGROUND_SATELLITE;
                break
            default:
                background = BACKGROUND_YANDEX;
        }
        localStorage.setItem('background', background);
    });

    L.control.scale().addTo(map);

    // Home
    if (!HAS_EMBEDDED_PARAM) {
        L.easyButton('button-icon home-icon', function (btn, map) {
            selectMapRegion('index');
        }, 'Начальная страница').addTo(map);

        // --- global menu ---
        buildGlobalMenu();
    }

    // Кнопка «Моё местоположение»: первое нажатие центрирует карту,
    // повторное включает/выключает GPS-навигацию.
    const zoomBarControl = new L.Control.ZoomBar({position: 'topleft'}).addTo(map);
    // GPS-навигация доступна только на мобильных устройствах.
    // На десктопе ZoomBar сохраняет штатное поведение без перехвата клика.
    if (isMobile) {
        bindUserLocationControl(zoomBarControl);
    }

    let attributionControl = L.control.attribution().addTo(map);
    attributionControl.setPrefix('');

    // --- layers control ---
    let baseMaps = {
        "Open Street Map": osmLayer,
        "Open Topo Map": openTopoLayer,
        "Яндекс Схема": yandexLayer,
        "Яндекс Спутник": yandexSatelliteLayer
    };

    let layerControlCollapsed = false;
    if (isMobile) {
        layerControlCollapsed = true;
    }
    overlayMapsContents = buildOverlayMapsContents();
    restoreLayersState(overlayMapsContents);

    if (!HAS_EMBEDDED_PARAM) {
        layerControl = L.control.layers(
            baseMaps, overlayMapsContents,
            {collapsed: layerControlCollapsed, autoZIndex: false}).addTo(map);
        if (typeof funsRequired === 'undefined') {
            let checkbox = document.getElementById("funs-group-check");
            if (checkbox) {
                checkbox.closest('label').style.display = 'none';
            }
        }
        if (typeof tracks === 'undefined') {
            let checkbox = document.getElementById("tracks-group-check");
            if (checkbox) {
                checkbox.closest('label').style.display = 'none';
            }
        }
        if (typeof oEvents === 'undefined') {
            let checkbox = document.getElementById("calendar-group-check");
            if (checkbox) {
                checkbox.closest('label').style.display = 'none';
                document.getElementById("calendar-past-group-check").closest('label').style.display = 'none';
            }
        }
        if (typeof poi === 'undefined') {
            let checkbox = document.getElementById("poi-group-check");
            if (checkbox) {
                checkbox.closest('label').style.display = 'none';
            }
        }
    }

    // --- search control ---
    if (!HAS_EMBEDDED_PARAM) {
        searchBox = L.control.searchbox({
            position: 'topright',
            expand: 'left',
            // scrollbar: true,
            clearButton: true,
            // maxHeight: '40vh',
            autocompleteFeatures: ['setValueOnClick', 'arrowKeyNavigation'],
            title: 'Поиск карты или места (Ctrl-Shift-F)',
        }).addTo(map);

        // элементы выпадающего списка, параллельно searchBox._items:
        // {kind: 'map', m} | {kind: 'place', p}
        let searchItems = [];
        let pickedIdx = null;   // индекс элемента, по которому кликнули мышью

        // Клик по элементу списка: плагин в своём bubble-обработчике сам жмёт кнопку
        // (→ search()), поэтому индекс запоминаем раньше, в фазе захвата
        searchBox._autocomplete.addEventListener('click', function (e) {
            let li = e.target.closest('li');
            let idx = li ? searchBox._items.indexOf(li) : -1;
            pickedIdx = idx >= 0 ? idx : null;
        }, true);

        searchBox.onInput("keyup", function (e) {
            if (e.keyCode == 13) {
                search();
            }
        });

        // Список перестраиваем по событию input: оно приходит только от правки текста,
        // а не от стрелок/Shift и не от подстановки значения при навигации по списку
        searchBox.onInput("input", function () {
            let value = searchBox.getValue();
            if (value != "") {
                let results = searchMaps(value).slice(0, 10);
                // свои записи страницы (map-of-maps.html): pageSearchItems(value) -> [{html, locate}]
                let pageItems = typeof pageSearchItems === 'function' ? pageSearchItems(value).slice(0, 10) : [];
                searchItems = results.map(m => ({kind: 'map', m: m}))
                    .concat(pageItems.map(it => ({kind: 'page', it: it})));
                searchBox.setItems(results.map(m =>
                    '<span class="om-search-dot om-search-dot-map"></span>' + mapTitle(m, false, true))
                    .concat(pageItems.map(it => it.html)));
                fitSearchList();
                geoSuggest(value, appendPlaces);
            } else {
                clearSearchList();
            }
        });

        L.DomEvent.on(searchBox._clearbutton, 'click', clearSearchList);

        function clearSearchList() {
            searchItems = [];
            searchBox.clearItems();
            geoCancel();
        }

        // места приходят асинхронно — дописываем их в конец списка
        // (addItems не сбрасывает подсветку стрелками, в отличие от setItems)
        function appendPlaces(value, places) {
            if (searchBox.isCollapsed() || searchBox.getValue() !== value || !places.length) {
                return;
            }
            let first = searchBox._items.length;
            searchItems = searchItems.concat(places.map(p => ({kind: 'place', p: p})));
            searchBox.addItems(places.map(placeItemHtml));
            for (let i = first; i < searchBox._items.length; i++) {
                searchBox._items[i].classList.add('om-search-place');
            }
            searchBox._items[first].classList.add('om-search-place-first');
            fitSearchList();
        }

        // Места идут после десятка карт и без прокрутки уходят за низ экрана:
        // ограничиваем список до края окна и даём ему прокручиваться
        function fitSearchList() {
            let ul = searchBox._autocomplete;
            let top = ul.getBoundingClientRect().top;
            ul.style.maxHeight = Math.max(120, window.innerHeight - top - 8) + 'px';
            ul.style.overflowY = 'auto';
        }

        // при навигации стрелками подсвеченный элемент держим в видимой части списка
        searchBox._container.addEventListener('keydown', function (e) {
            if (e.keyCode == 38 || e.keyCode == 40) {
                setTimeout(function () {
                    let li = searchBox._autocomplete.querySelector('.leaflet-searchbox-highlight-item');
                    if (li) {
                        li.scrollIntoView({block: 'nearest'});
                    }
                }, 0);
            }
        }, true);

        searchBox.onButton("click", search);

        function search() {
            let value = searchBox.getValue();
            let idx = pickedIdx !== null ? pickedIdx
                : (typeof searchBox._dd_index === 'number' ? searchBox._dd_index : null);
            let item = idx !== null ? searchItems[idx] : null;
            pickedIdx = null;

            if (item && item.kind === 'place') {
                locatePlace(item.p);
            } else if (item && item.kind === 'page') {
                item.it.locate();
            } else if (item) {
                locateMap(item.m);
            } else if (value) {
                // Enter без выбора из списка: координаты или карта, как раньше;
                // если карт не нашлось — первое найденное место
                let m = searchMap(value);
                let pageItem = searchItems.find(it => it.kind === 'page');
                if (m) {
                    locateMap(m);
                } else if (pageItem) {
                    pageItem.it.locate();
                } else if (!parseCoordinates(unifyString(value))) {
                    let place = searchItems.find(it => it.kind === 'place');
                    if (place) {
                        locatePlace(place.p);
                    }
                }
            }

            geoCancel();
            setTimeout(function () {
                searchBox.hide();
                searchBox.clear();
                searchItems = [];
            }, 600);
        }

        document.onkeydown = function (e) {
            e = e || window.event;
            let key = e.which || e.keyCode;
            if (key === 70) { // Ctrl-Shift-F
                searchBox.show();
                document.querySelector(".leaflet-searchbox").focus();
            }
        }
    }

    // Compass
    if (!hiddenButtonsMode) {
        var compass = new L.Control.Compass({
            autoActive: true,
            showDigit: true,
            callErr: function () {
                compass.deactivate();
            }
        });
        map.addControl(compass);
    }

    // Set bounds for the overlay
    //map.fitBounds(oMap.getBounds());

    marker1 = L.marker(ZERO_LATLNG, {draggable: true}).addTo(map);
    marker2 = L.marker(ZERO_LATLNG, {draggable: true}).addTo(map);
    marker3 = L.marker(ZERO_LATLNG, {draggable: true}).addTo(map);
    marker1.on('drag', onDrag);
    marker2.on('drag', onDrag);
    marker3.on('drag', onDrag);
    marker1.on('dragend', onDragEnd);
    marker2.on('dragend', onDragEnd);
    marker3.on('dragend', onDragEnd);

    // --- welcome dialog ---
    L.easyButton('button-icon welcome-icon tbank', function (btn, map) {
        openWelcome();
    }, 'О проекте').addTo(map)
    openWelcomeIfRequired();

    // --- help ---
    if (!hiddenButtonsMode || (loadTracksRequired && !HAS_NO_BUTTONS_PARAM && !HAS_EMBEDDED_PARAM)) {
        L.easyButton('button-icon help-icon', function (btn, map) {
            location.href = './help/help.html';
        }, 'Справка').addTo(map)
    }

    // --- settings ---
    L.easyButton('button-icon settings-icon', function (btn, map) {
        contextMenu();
    }, 'Контекстное меню настроек').addTo(map)

    // --- statistics ---
    if (!hiddenButtonsMode || (loadTracksRequired && !HAS_NO_BUTTONS_PARAM && !HAS_EMBEDDED_PARAM)) {
        L.easyButton('button-icon statistics-icon', function (btn, map) {
            openStats();
        }, 'Немного статистики').addTo(map)
    }

    // --- sheet ---
    if (!HAS_EMBEDDED_PARAM) {
        L.easyButton('button-icon papers-icon', function (btn, map) {
            downloadSheet();
        }, 'Сводная таблица ' + (loadTracksRequired ? 'маршрутов' : 'карт')).addTo(map)
    }

    // --- Leaflet.QgsMeasure (https://github.com/gabriel-russo/Leaflet.QgsMeasure)
    if (!hiddenButtonsMode) {
        let qgsmeasureOptions = {
            position: 'topleft',
            shapeOptions: {
                color: "red",
                stroke: true,
                weight: 4,
                opacity: 0.8,
            },
            logo: new L.DivIcon({
                iconSize: new L.Point(9, 9),
                className: 'leaflet-div-icon leaflet-editing-icon',
            }),
            text: {
                title: 'Измерение расстояний и выгрузка в GPX', // Plugin Button Text
                segments_title: 'Перегоны (м)', // Segments box title
                segments_from: "", // Segment start label
                segments_to: " - ", // Segment end label
                segments_total: 'Всего: ', // Total distance label
                segments_meters: "м", // Meters label
            },
        };
        let measureControl = L.Control.qgsmeasure(qgsmeasureOptions).addTo(map);

        // Кнопка «Скачать GPX» в окошке «Перегоны (м)».
        // Окошко создаётся плагином в обработчике measurestart
        // (_createSegmentContainer), зарегистрированном в onAdd — то есть
        // раньше нашего. Значит, к нашему вызову контейнер уже есть.
        map.on('qgsmeasure:measurestart', function () {
            addMeasureCloseButton(measureControl);
            addMeasureGpxButton(measureControl);
            setMeasureGpxEnabled(measureControl, false);
        });

        // На тач-устройствах вершины ставит L.Draw.Polyline._onTouch по событию
        // карты touchstart, а перегоны плагин считает в своём _onClick по
        // событию click — до него дело не доходит, и окошко «Перегоны» остаётся
        // пустым, хотя линия рисуется и длина в подсказке растёт.
        //
        // Поэтому считаем перегоны по draw:drawvertex: его L.Draw шлёт из
        // _vertexChanged на каждую поставленную вершину, независимо от того,
        // мышь это или палец. Штатный _onClick при этом никуда не девается —
        // от двойного добавления защищает обёртка над _addSegment ниже.
        //
        // Флаг _drawing здесь сознательно не проверяется. На тач-устройствах
        // вершина появляется по touchstart, то есть маркер оказывается прямо
        // под пальцем, и последующий браузерный click приходит уже в него,
        // а не в карту. А начиная со второй вершины на последнем маркере висит
        // _finishShape (L.Draw.Polyline._updateFinishHandler) — линия «завершается»
        // тем же касанием, которым её продолжают. Точки при этом добавляться
        // не перестают (addVertex про _drawing ничего не знает), так что
        // считаем перегоны по вершинам, а не по состоянию рисования.
        map.on('draw:drawvertex', function () {
            const handler = measureControl._handler;
            if (!handler || !handler._markers) return;
            handler._addSegment();
            handler._updateSegmentsTooltipNumber();
        });

        // Идемпотентность: перегонов всегда на один меньше, чем вершин.
        // Второй вызов на ту же вершину (наш из draw:drawvertex и плагинный
        // из _onClick на десктопе) становится пустышкой.
        const addSegment = measureControl._handler._addSegment;
        measureControl._handler._addSegment = function () {
            if (this._markers.length < 2) return;
            if (this._segments.length >= this._markers.length - 1) return;
            return addSegment.call(this);
        };

        // Появился перегон — есть что выгружать. Заодно прокручиваем список:
        // в theme.css скроллится он, а не всё окошко (иначе кнопка уезжает
        // за нижний край), поэтому штатная прокрутка плагина не срабатывает.
        map.on('qgsmeasure:newsegment', function () {
            const list = measureControl._segments_measures_container;
            if (list) list.scrollTop = list.scrollHeight;
            setMeasureGpxEnabled(measureControl, true);
        });

        // Клик после завершённой ломаной стирает её и начинает новую
        map.on('qgsmeasure:newmeasure', function () {
            setMeasureGpxEnabled(measureControl, false);
        });

        // Завершение ломаной — это двойной клик: первый клик ставит узел,
        // второй попадает по только что поставленному маркеру, на котором
        // L.Draw.Polyline._updateFinishHandler() держит обработчик
        // _finishShape(). Но браузерный dblclick доходит и до карты, и штатный
        // L.Map.DoubleClickZoom её приближает. Поэтому на время работы
        // измерителя гасим зум по двойному клику и возвращаем как было.
        //
        // Ловим выключение инструмента по measurestop (кнопкой) и draw:canceled
        // (Esc). Завершение ломаной сюда не относится: qgsmeasure после него
        // handler не отключает — следующий клик начинает новую линию, и зум
        // должен оставаться выключенным.
        let dblClickZoomWasEnabled = null;
        map.on('qgsmeasure:measurestart', function () {
            if (dblClickZoomWasEnabled === null) {
                dblClickZoomWasEnabled = map.doubleClickZoom.enabled();
            }
            map.doubleClickZoom.disable();
        });
        map.on('qgsmeasure:measurestop draw:canceled', function () {
            if (dblClickZoomWasEnabled) map.doubleClickZoom.enable();
            dblClickZoomWasEnabled = null;
        });
    }

    // Крестик в углу окошка перегонов — везде, не только на телефоне.
    // На телефоне он единственный способ выйти: Esc нет, а кнопка инструмента
    // спрятана в раскрывашке рейки. На десктопе он просто ближе к рукам, чем
    // Esc или повторный заход в раскрывашку, — оба продолжают работать.
    // Выключаем через toggle() контрола, а не disable() обработчика: toggle
    // шлёт qgsmeasure:measurestop, по которому рейка гасит подсветку
    // активного инструмента, а main.js возвращает зум по двойному клику.
    function addMeasureCloseButton(control) {
        const box = control._segments_container;
        if (!box || control._omCloseButton) return;

        const button = L.DomUtil.create('button', 'om-measure-close', box);
        button.type = 'button';
        button.innerHTML = '&times;';
        button.title = 'Закрыть измеритель (Esc)';
        button.setAttribute('aria-label', 'Закрыть измеритель');

        L.DomEvent.disableClickPropagation(button);
        L.DomEvent.on(button, 'click', function (e) {
            L.DomEvent.stop(e);
            if (control.enabled()) control.toggle();
        });

        control._omCloseButton = button;
    }

    // Кнопка выгрузки нарисованной ломаной в GPX — добавляется в окошко
    // перегонов. Окошко плагин создаёт один раз и переиспользует, поэтому
    // ссылку на кнопку держим на самом контроле.
    function addMeasureGpxButton(control) {
        const box = control._segments_container;
        if (!box || control._omGpxButton) return;

        const row = L.DomUtil.create('div', 'om-gpx-row', box);
        const button = L.DomUtil.create('button', 'om-gpx-button', row);
        button.type = 'button';
        button.textContent = 'Скачать GPX';
        button.title = 'Сохранить нарисованную ломаную в GPX';

        // Окошко лежит внутри контейнера карты. Без этого клик дойдёт до карты,
        // и qgsmeasure сотрёт линию, начав новую (_onClick → _removeShape).
        L.DomEvent.disableClickPropagation(row);

        L.DomEvent.on(button, 'click', function (e) {
            L.DomEvent.stop(e);
            downloadMeasureGpx(control);
        });

        control._omGpxButton = button;
    }

    function setMeasureGpxEnabled(control, enabled) {
        if (control._omGpxButton) {
            control._omGpxButton.disabled = !enabled;
        }
    }

    function downloadMeasureGpx(control) {
        // Вершины берём из маркеров L.Draw.Polyline — они переживают
        // завершение ломаной и удаляются только при выключении инструмента
        const markers = control._handler && control._handler._markers;
        if (!markers || markers.length < 2) return;

        const latLngs = markers.map(function (m) { return m.getLatLng(); });
        const total = control.getSegments().reduce(function (sum, segment) {
            return sum + segment.distance;
        }, 0);

        downloadText(
            buildGpx(latLngs, {
                name: 'o-maps: измерение',
                desc: 'Длина ' + total.toFixed(1) + ' м, точек ' + latLngs.length,
                waypoints: true
            }),
            timestampFileName('o-maps-line', 'gpx'),
            'application/gpx+xml'
        );
    }

    // --- lasso ---
    if (!hiddenButtonsMode) {
        let lassoOptions = {
            position: 'topleft',
            title: 'Измерение площади'
        };
        L.control.lasso(lassoOptions).addTo(map);
        map.on('lasso.finished', event => {
            let latLngs = event.latLngs;
            if (!latLngs || latLngs.length < 2) return;
            let area = getArea(latLngs);
            // Длина — именно нарисованной линии, без замыкающего отрезка
            // от конца обратно к началу. LassoPolygon.getLatLngs() отдаёт
            // кольцо L.Polygon, а оно первую точку в конце не повторяет,
            // то есть массив — ровно ход руки; getDistance() считает по
            // разомкнутой ломаной, что здесь и нужно.
            alert('Площадь: ' + area.toFixed(2) + ' км²\n' +
                  'Длина: ' + getDistance(latLngs) + ' км');
        });
    }

    // --- GPX/KML viewer (https://github.com/makinacorpus/Leaflet.FileLayer)
    // Сам контрол и его drag-and-drop обработчик нужны также на страницах,
    // где панель инструментов скрыта (например, ski-tracks.html).
    {
        const style = {
            color: '#e53935',
            opacity: 1.0,
            fillOpacity: 1.0,
            weight: 4,
            interactive: true
        };
        L.Control.FileLayerLoad.LABEL = '<img class="icon" src="./images/gpx-file-format-symbol-24.png" alt="Просмотр GPX/KML" style="margin-top: 3px;"/>';
        const gpxViewerControl = L.Control.fileLayerLoad({
            fitBounds: true,
            fileSizeLimit: 10240,
            layerOptions: {
                style: style,
                pointToLayer: function (data, latlng) {
                    return L.circleMarker(latlng, {
                        radius: 5,
                        color: style.color,
                        fillColor: '#fff',
                        fillOpacity: 1,
                        weight: 2,
                        interactive: true
                    });
                }
            }
        });
        gpxViewerControl.addTo(map);

        // В режиме скрытых кнопок оставляем drag-and-drop активным,
        // но не показываем отдельную кнопку загрузки.
        if (hiddenButtonsMode && gpxViewerControl.getContainer()) {
            gpxViewerControl.getContainer().style.display = 'none';
        }

        gpxViewerControl.loader.on('data:loaded', function (e) {
            const stats = getUploadedTrackStats(e.layer);
            const popup = buildUploadedTrackPopup(e.filename, e.format, stats);

            // В GeoJSON из GPX линии могут быть разбиты на несколько
            // независимых LineString. Каждой линии назначаем один попап.
            e.layer.eachLayer(function attachPopup(layer) {
                if (layer instanceof L.Polyline && !(layer instanceof L.Polygon)) {
                    layer.bindPopup(popup, {maxWidth: popupWidth});
                } else if (layer.eachLayer) {
                    layer.eachLayer(attachPopup);
                }
            });

            if (stats.distanceKm > 0) {
                notificationControl.info(
                    'Трек',
                    'Длина трека <b>' + htmlEscape(e.filename) + '</b> — ' + stats.distanceKm.toFixed(2) + ' км.'
                );
            }
        });
        gpxViewerControl.loader.on('data:error', function (e) {
            notificationControl.alert('Трек', 'Ошибка загрузки трека: ' + e.error);
        });
    }

    // if (Math.random() < 0.3) {
    setTimeout(function () {
        notificationControl.success(tips[Math.floor(Math.random() * tips.length)]);
    }, 5000);
    // }

    // --- opacity slider (https://github.com/Eclipse1979/leaflet-slider) ---
    if (!hiddenButtonsMode) {
        let sliderOptions = {
            id: 'opacitySlider',
            orientation: 'horizontal',
            title: 'Прозрачность карт',
            min: 0,
            max: 1,
            step: .1,
            size: '150px',
            position: 'topright',
            value: mapOpacity,
            logo: '',
            collapsed: false,
            showValue: false,
            syncSlider: true
        };
        opacitySlider = L.control.slider(function (value) {
            setOverlayOpacity(value);
        }, sliderOptions).addTo(map);
    }

    map.whenReady(function (e) {
        // go to the specified map
        if (MAP_NAME_PARAM) {
            let m = getMapForName(MAP_NAME_PARAM);
            if (m) {
                m.zindex = 777;
                map.fitBounds(m.bounds);
            }
        }

        loadMaps();

        if (loadTracksRequired) {
            setTimeout(loadTracks, 1000);
        }

        setInterval(checkMapsLoad, 1000);

        loadCalendar();

        loadPOI();

        // Подключаем обработчики слоя лыжных POI. Сам слой включается галочкой (или сохранённой галочкой).
        if (typeof SKI_TRACKS_PAGE !== 'undefined' && SKI_TRACKS_PAGE &&
            typeof initSkiPOI === 'function') {
            initSkiPOI(map);
        }
    });

    let timelineEl = document.getElementById("timeline");
    if (timelineEl) {
        timelineEl.checked = !timeline;
    }

    // --- call center
    if (!hiddenButtonsMode) {
        L.easyButton({
            position: 'bottomright',
            leafletClasses: false,
            states: [{
                stateName: 'call-icon',
                icon: 'call-icon',
                title: 'Группа поддержки',
                onClick: callCenter
            }]
        }).addTo(map);
    }

    // --- собрать все контролы в единую рейку (js/map-rail.js) ---
    if (typeof buildMapRail === 'function') {
        buildMapRail(map);
    }
} else {
    loadMaps();
}

async function loadPOI() {
    if (typeof poi != 'undefined' && typeof poiLayer != 'undefined') {
        for (const p of poi) {
            // Маленькие лыжные точки (с category) - только для ski-tracks.html.
            if (p.category) continue;
            const marker = buildPoiMarker(p);
            if (marker) marker.addTo(poiLayer);
        }
    }
}

// Маркер точки из poi.js (логотип + попап как у события).
// Используется слоем POI (loadPOI) и лыжным слоем POI на ski-tracks.html
// (записи с type: 'POI_SKI', см. initSkiPOI в tracks-ski-page.js).
function buildPoiMarker(p) {
    if (!p || !p.coord) return null;
    p.poi = true;
    if (!p.image && p.logo) {
        p.image = `./logo/${p.logo}`;
    }
    const iconProps = {
        iconUrl: p.image, //shadowUrl: './images/event_cp.webp',
        //iconSize: [38, 95], // size of the icon
        //shadowSize: [50, 64], // size of the shadow
        iconAnchor: [40, 40], // point of the icon which corresponds to marker's location
        //shadowAnchor: [4, 62], // the same for the shadow
        popupAnchor: [0, -40] // point from which the popup should open relative to the iconAnchor
    };
    if (!iconProps.iconUrl) {
        iconProps.iconUrl = './logo/o-maps.webp';
        iconProps.iconSize = [50, 50];
    }
    Object.assign(iconProps, p);
    // Точка привязки - центр логотипа, попап - над его верхним краем.
    if (Array.isArray(iconProps.iconSize) && !p.iconAnchor) {
        const [w, h] = iconProps.iconSize;
        iconProps.iconAnchor = [Math.round(w / 2), Math.round(h / 2)];
        if (!p.popupAnchor) iconProps.popupAnchor = [0, -Math.round(h / 2)];
    }
    const icon = L.icon(iconProps);
    const m = getMapForName(p.map);
    const popup = buildEventPopup(p, m);
    const marker = L.marker([p.coord[0], p.coord[1]], {icon: icon});
    marker.bindPopup(popup, {maxWidth: popupWidth});
    return marker;
}

async function loadCalendar() {
    if (typeof oEvents !== 'undefined' && typeof calendarGroup !== 'undefined') {
        filterEvents(oEvents, false).reverse().forEach(evt => {
            if (validateEvent(evt)) {
                createEventMarkers(evt)
            }
        });
    }
}

function createEventMarkers(evt) {
    if (evt.coord) {
        createEventMarker(evt, null);
    } else {
        let evtMaps = evt.map;
        if (evtMaps) {
            if (!Array.isArray(evtMaps)) {
                evtMaps = [evtMaps];
            }
            for (const evtMap of evtMaps) {
                createEventMarker(evt, evtMap);
            }
        }
    }
}

function createEventMarker(evt, evtMap) {
    if (IS_MAJOR_PARAM && !isMajor(evt)) {
        return;
    }

    const currentDate = new Date(eventSortDate(evt));
    let now = new Date();

    let evtCPimage = './images/event_marker';
    if (isActual(currentDate)) {
        evtCPimage += '_now';
    } else if (currentDate < now) {
        evtCPimage += '_old';
    }
    if (evt.type && evt.type.includes('WATER')) {
        evtCPimage += '_water';
    } else
    if (evt.type && (evt.type.includes('ROGAINE') || evt.type.includes('MULTI') || evt.type.includes('TOURISM'))) {
        evtCPimage += '_rogaine';
    } else
    if (evt.type && (evt.type.includes('SKI')|| evt.type.includes('SK_RACE'))) {
        evtCPimage += '_ski';
    } else
    if (evt.type && evt.type.includes('VELO')) {
        evtCPimage += '_velo';
    }

    evtCPimage += '.png';
    var cpIcon = L.icon({
        iconUrl: evtCPimage,
        //shadowUrl: './images/event_cp.webp',
        //iconSize: [38, 95], // size of the icon
        //shadowSize: [50, 64], // size of the shadow
        iconAnchor: [20, 60], // point of the icon which corresponds to marker's location
        //shadowAnchor: [4, 62], // the same for the shadow
        popupAnchor: [-6, -62] // point from which the popup should open relative to the iconAnchor
    });

    let mapCoords;
    const m = getMapForName(evtMap);
    if (evt.coord) {
        mapCoords = evt.coord;
    } else {
        if (!m || m.bounds.length < 2) {
            return;
        }
        const x = (m.bounds[0][0] + m.bounds[2][0])/2;
        const y = (m.bounds[0][1] + m.bounds[1][1])/2;
        mapCoords = [x, y];
    }
    const popup = buildEventPopup(evt, m);
    createMarker(mapCoords, cpIcon, popup, currentDate < now ? calendarPastGroup : calendarGroup);
}

function createMarker(coords, icon, popup, layer) {
    if (coords) {
        const marker = L.marker([coords[0],
                                 coords[1]], {icon: icon});
        marker.bindPopup(popup, {maxWidth: popupWidth});
        marker.addTo(layer);
    }
}

async function processYearSlider(years, vals) {
    let values = vals.split(',');
    let start = Number(values[0]);
    let end = Number(values[1]);
    if (timeline) {
        end = start;
    }
    for (let y of years) {
        let year = Number(y);
        if (year < start || year > end) {
            removeFromArray(activeLayers, ageGroups[y]);
        } else {
            if (!activeLayers.includes(ageGroups[y])) {
                activeLayers.push(ageGroups[y]);
            }
        }
    }
    syncMaps();
}

function checkMapsLoad() {
    if (needToSync) {
        syncMaps();
        needToSync = false;
    }

    if (imagesLoadCounter <= 0) {
        hideSpinner();

        if (!loaded) {
            loaded = true;

            // --- year slider (https://github.com/slawomir-zaziablo/range-slider) ---
            let yearSliderEl = document.getElementById("year_slider");
            if (yearSliderEl) {
                yearSliderEl.parentElement.style.display = 'block';
                let years = Object.keys(ageGroups);
                let wideScreen = false; //window.innerWidth > 1000;
                let yearSlider = new rSlider({
                    target: '#year_slider',
                    values: years,
                    range: !timeline,
                    set: initialSliderYears(years),
                    labels: wideScreen,
                    tooltip: !wideScreen,
                    onChange: function (vals) {
                        processYearSlider(years, vals);
                        saveSliderYears(years, vals);
                    }
                });
            }

            for (const m of oMaps) {
                applyMapStyles(m);
            }

            // go to the specified map
            if (MAP_NAME_PARAM) {
                locateForUrl(MAP_NAME_PARAM);
            }
        }
    } else {
        showSpinner();
    }
}

tuneContextMenu();

//buildMapsCSV(oMaps); //, 'VYBORG'

// --- functions ---

function skipMapLoad(m, forse) {

    if (HAS_ONLY_WO_AUTHOR_PARAM && m.author) {
        return true;
    }

    if (HAS_ONLY_WO_FULL_PARAM && m.link) {
        return true;
    }

    if (HAS_RESTRICTED_PARAM && !m.restricted) {
        return true;
    }

    if (HAS_OCAD_PARAM && !hasOCAD(m)) {
        return true;
    }

    if (HAS_ORDERS_PARAM && !m.order) {
        return true;
    }

    let y = year(m);
    if (HAS_RETRO_PARAM && (y === null || y >= 1990)) {
        return true;
    }

    if (!forse) { // the specified start maps filtering
        if (START_NAME_PARAM) {
            if (START_NAME_PARAM === 'major') {
                if (!isMajor(m)) {
                    return true;
                }
            } else if (!isStartMap(START_NAME_PARAM, m)) { // включая карты из событий старта
                return true;
            }
        }
        if (REGION_NAME_PARAM && REGION_NAME_PARAM !== m.region) {
            return true;
        }
    }

    // the specified author maps filtering
    if (AUTHOR_PARAM) {
        if (Array.isArray(m.author)) {
            let own = false;
            for (const a of m.author) {
                if (AUTHOR_PARAM === a) {
                    own = true;
                    break;
                }
            }
            if (!own) return true;
        } else {
            if (AUTHOR_PARAM !== m.author) return true;
        }
    }

    // the specified owner maps filtering
    if (OWNER_PARAM) {
        if (Array.isArray(m.owner)) {
            let own = false;
            for (const o of m.owner) {
                if (OWNER_PARAM === o) {
                    own = true;
                    break;
                }
            }
            if (!own) return true;
        } else {
            if (OWNER_PARAM !== m.owner) return true;
        }
    }

    // the specified planner maps filtering
    if (PLANNER_PARAM) {
        if (Array.isArray(m.planner)) {
            let own = false;
            for (const o of m.planner) {
                if (PLANNER_PARAM === o) {
                    own = true;
                    break;
                }
            }
            if (!own) return true;
        } else {
            if (PLANNER_PARAM !== m.planner) return true;
        }
    }

    if (HAS_ONLY_ME_PARAM && !m.me) {
        return true;
    }

    return false;
}

function loadMap(m, forse) {
    m.loaded = true;

    if (skipMapLoad(m, forse)) {
        return;
    }

    // На мелком масштабе карта всё равно показывается оливом, поэтому
    // настоящую картинку не качаем: слой строится сразу, а syncMaps()
    // поставит ему olive до первого добавления на карту.
    const smallZoom = map && !showMapsOnSmallZoom && map.getZoom() <= EMPTY_MAPS_ZOOM_LEVEL;
    if (loadImagesRequired && !smallZoom) {
        loadMapImage(m);
    } else {
        buildMap(m);
        needToSync = true;
    }
}

function loadMapImage(m) {
    imagesLoadCounter++;
    m.img = new Image();
    m.img.src = mapImageUrl(m);
    m.img.onerror = function () {
        notificationControl.warning('Ошибка загрузки карты "' + m.name + '". Попробуйте обновить страницу.');
    }
    m.img.onload = function () {
        buildMap(m);
        imagesLoadCounter--;
        needToSync = true;
    }
}

function buildMap(m) {
    if (!m.bounds) {
        return;
    }

    let bounds = m.bounds;
    if (bounds.length === 1) {
        bounds.push([bounds[0][0],[bounds[0][1] + 0.02]]);
        bounds.push([bounds[0][0] - 0.01,bounds[0][1]]);
        m.bounds = bounds;
    }
    let latLngs = [
        L.latLng(bounds[0]),
        L.latLng(bounds[1]),
        L.latLng(bounds[2])
    ];
    let imgLayer = L.imageOverlay.rotated(
        mapImageUrl(m), latLngs[0], latLngs[1], latLngs[2],
        {
            opacity: 1,
            interactive: true,
            alt: m.name
        });
    m.layer = imgLayer;
    imgLayer.map = m;
    m._llb = undefined; // габарит теперь считается по углам слоя

    if (!m.area && latLngs && latLngs[1]) {
        m.area = getMapArea(latLngs);
    }

    // map popup: строится при первом открытии, а не сразу. Попап ищет старты
    // карты (findEventsForMap), и для всех карт разом это секунды загрузки -
    // особенно на страницах без карты (map.html, event.html, таблицы), где
    // loadMaps() строит все карты сразу.
    let popupHtml = null;
    imgLayer.mapPopupHtml = () => popupHtml ?? (popupHtml = buildMapPopup(m));
    imgLayer.bindPopup(() => imgLayer.mapPopupHtml(), {maxWidth: popupWidth});
    imgLayer.on('mouseover', function (e) {
        if (!editMode && enablePopup) {
            this.openPopup();
        }
        if (!editMode) {
            e.originalEvent.target.classList.add('highlighted');
        }
    });
    imgLayer.on('mouseout', function (e) {
        if (!editMode) {
            e.originalEvent.target.classList.remove('highlighted');
        }
    });

    imgLayer.on('click', function (e) {
        onMapSelect(imgLayer, m);
    });

    allocateMap(m, imgLayer);

    mapOverlays.push(imgLayer);
}

function resyncMaps() {
    let visibleMapsNow = recalculateLayers();
    if (visibleMapsNow !== visibleMaps) {
        visibleMaps = visibleMapsNow;
        syncMaps();
    }
}

// добавить слой в список включённых без дублей (иначе removeFromArray
// при снятии галки уберёт лишь одну копию и слой останется «включённым»)
function activateLayer(layer) {
    if (layer && !activeLayers.includes(layer)) {
        activeLayers.push(layer);
    }
}

// show/hide maps according to the selected layers.
// Карты всех типов обрабатываются одинаково, правило видимости —
// isMapInActiveLayers() в utils.js (рогейн и необычные — без учёта годов)
function syncMaps() {
    const activeLayerIds = new Set();
    for (const layer of activeLayers) {
        if (layer && layer._leaflet_id) {
            activeLayerIds.add(layer._leaflet_id.toString());
        }
    }

    let shownMaps = [];
    let hiddenMaps = [];
    // со своим фильтром страницы (pageMapFilter) уже показанная карта может перестать
    // подходить - её надо снять, а не пропустить
    const pageFilter = typeof pageMapFilter === 'function';
    for (const m of oMaps) {
        const acceptable = m.groups && m.layer && isMapAcceptable(m);
        if (pageFilter && m.groups && m.layer && !acceptable) {
            hiddenMaps.push(m);
        } else if (acceptable) {
            if (isMapInActiveLayers(m, activeLayerIds)) {
                shownMaps.push(m);
            } else {
                hiddenMaps.push(m);
            }
        }
    }

    if (map) {
        for (const m of hiddenMaps) {
            map.removeLayer(m.layer);
            if (m.outline) {
                outlineGroup.removeLayer(m.outline);
            }
        }
        const oliveBand = !showMapsOnSmallZoom && map.getZoom() <= EMPTY_MAPS_ZOOM_LEVEL;
        if (oliveBand !== lastOliveBand) {
            revealedMaps.clear(); // открытые кликом карты живут до перехода через порог
            lastOliveBand = oliveBand;
        }
        // В DOM держим только карты у экрана (с запасом VIEW_PAD), остальные
        // снимаем: каждый слой на карте пересчитывается на каждом кадре зума.
        const viewBounds = map.getBounds().pad(VIEW_PAD);
        let culled = 0;
        for (const m of shownMaps) {
            if (m.layer.hiddenMap) {
                // спрятана вручную через hideMap()
                if (m.outline) {
                    outlineGroup.removeLayer(m.outline);
                }
                continue;
            }
            if (oliveBand) {
                if (!revealedMaps.has(m)) {
                    outlineGroup.addLayer(ensureOutline(m));
                    map.removeLayer(m.layer);
                    continue;
                }
                // открытая кликом карта показывается картинкой, а её полигон
                // убран (см. revealMap), чтобы он не проступал под картинкой
            }
            const b = mapLatLngBounds(m);
            if (!b || !viewBounds.intersects(b)) {
                map.removeLayer(m.layer);
                culled++;
                continue;
            }
            if (!map.hasLayer(m.layer)) {
                map.addLayer(m.layer);
            }
            applyMapStyles(m);
        }
        culledMapsCount = culled;

        if (oliveBand) {
            if (!map.hasLayer(outlineGroup)) {
                map.addLayer(outlineGroup);
            }
        } else if (map.hasLayer(outlineGroup)) {
            map.removeLayer(outlineGroup);
        }

        recalculateLayers();
    }
}

// Обводка полигона мелкого масштаба — те же пометки, что applyMapStyles()
// ставит картинкам CSS-классами (.restricted, .full-size, .wo-author...)
function outlineStroke(m) {
    let s = {stroke: false, color: 'darkolivegreen', weight: 3, dashArray: null};
    if (m.restricted) {
        s = {stroke: true, color: 'deeppink', weight: 3, dashArray: null};
    } else if (enableFullSize && m.link) {
        s = {stroke: true, color: 'mediumpurple', weight: 2, dashArray: '6 4'};
    }
    if ((HAS_ONLY_WO_AUTHOR_PARAM || HAS_WO_AUTHOR_PARAM) && !m.author) {
        s = m.link
            ? {stroke: true, color: 'purple', weight: 4, dashArray: '1 6'}
            : {stroke: true, color: 'hotpink', weight: 3, dashArray: '1 5'};
    }
    return s;
}

function outlineCorners(m) {
    const tl = m.layer.getTopLeft(), tr = m.layer.getTopRight(), bl = m.layer.getBottomLeft();
    return [tl, tr, L.latLng(tr.lat + bl.lat - tl.lat, tr.lng + bl.lng - tl.lng), bl];
}

// Полигон карты для мелкого масштаба; строится лениво, один раз на карту
function ensureOutline(m) {
    if (!m.outline) {
        const pg = L.polygon(outlineCorners(m), Object.assign({
            renderer: outlineRenderer,
            fillColor: OUTLINE_FILL,
            fillOpacity: mapOpacity,
            opacity: 1,
            interactive: true
        }, outlineStroke(m)));
        pg._omOutline = true;
        pg.map = m; // обратная ссылка, как у картинки (см. buildMap)
        pg.on('click', function (e) {
            revealMap(m, e.latlng);
        });
        pg.on('mouseover', function () {
            if (!editMode) {
                pg.setStyle({stroke: true, color: 'darkolivegreen', weight: 4, dashArray: null});
            }
        });
        pg.on('mouseout', function () {
            pg.setStyle(outlineStroke(m));
        });
        m.outline = pg;
    }
    return m.outline;
}

// Клик по полигону на мелком масштабе: показать настоящую картинку этой
// карты поверх полигонов и открыть её всплывашку — как раньше клик по оливке
function revealMap(m, latlng) {
    revealedMaps.add(m);
    if (!map.hasLayer(m.layer)) {
        map.addLayer(m.layer);
    }
    applyMapStyles(m);
    onMapSelect(m.layer, m);
    m.layer.openPopup(latlng);

    // Картинка заменяет полигон, а не ложится поверх него. Полигон убираем,
    // когда картинка уже нарисована, чтобы на месте карты не мигала пустота.
    const img = m.layer._rawImage;
    if (img && img.complete && img.naturalWidth) {
        hideOutline(m);
    } else {
        m.layer.once('load error', function () {
            hideOutline(m);
        });
    }
}

function hideOutline(m) {
    if (m.outline && revealedMaps.has(m)) {
        m.outline.setStyle(outlineStroke(m)); // сбросить подсветку наведения
        outlineGroup.removeLayer(m.outline);
    }
}

// set required styles for the map elements
function applyMapStyles(m) {
    if (m.layer) {
        let el = m.layer.getElement();
        if (el) {
            if (m.zindex) {
                el.style.zIndex = m.zindex;
            } else if (typeof pageMapZIndex === 'function') {
                // свой порядок карт страницы (map-build-tracks.js); ставим один раз
                // на элемент, чтобы не сбросить подъём карты кликом (upZindex)
                if (!el.dataset.pageZ) {
                    el.dataset.pageZ = '1';
                    el.style.zIndex = pageMapZIndex(m);
                }
            } else if (isRogaine(m) && el.style.zIndex === '') {
                // рогейн-подложки — под ориент-картами (как раньше делал
                // allocateMap), пока их не подняли кликом или списком карт
                el.style.zIndex = 0;
            }
/*
            if (m.in_work) {
                el.classList.add('in-work');
            }
*/
            if (m.restricted) {
                el.classList.add('restricted');
            } else if (enableFullSize && m.link) {
                el.classList.add('full-size');
            }

            if ((HAS_ONLY_WO_AUTHOR_PARAM || HAS_WO_AUTHOR_PARAM) && !m.author) {
                if (m.link) {
                    el.classList.add('wo-author-w-full');
                } else {
                    el.classList.add('wo-author');
                }
            }
        }
    }
}

function tuneContextMenu() {
    let menuIcons = document.querySelectorAll('.leaflet-contextmenu-icon');
    menuIcons.forEach(
        (element, index, array) => {
            tuneContextMenuItem(element, 'info.png', enablePopup);
            tuneContextMenuItem(element, 'hide.png', !showMapsOnSmallZoom);
            tuneContextMenuItem(element, 'expand.png', enableFullSize);
        }
    );
}

function tuneContextMenuItem(element, icon, flag) {
    if (element.src.includes(icon)) {
        if (flag) {
            element.classList.add('selected-menu-item');
        } else {
            element.classList.remove('selected-menu-item');
        }
    }
}

function mapTitle(m, forStart, colored, events) {
    let result = '';
    if (m.gpx) { // трек
        result += '<span class="' + m.type[0] + '">';
    }
    if (m.about && !forStart) {
        result += `<a href="${m.about}">`;
    }
    result += m.name ?? 'Нечто';
    if (m.about && !forStart) {
        result += '</a>';
    }
    let y = year(m);
    if (y) {
        let year = y > 1 ? y : 'ретро';
        let sy = startYear(m, events);
        if (forStart && sy) {
            year = sy;
        }
        if (m.correct) {
            year += ', корректировка ' + m.correct;
        }
        result += '&nbsp;(' + year + ')';
    }
    if (HAS_ME_PARAM && m.me) {
        result += ` <sup class="my-race">${m.me}</sup>`;
    }
    if (m.gpx) {
        result += '</span>';
    }
    if (forStart && 'REPORT' === m.start) {
        result += '. Отчёт'
    }
    return result;
}

function buildMapPopup(m) {

    const events = findEventsForMap(m, true); // все эвенты для карты

    let result = '<div class="popup-header popup-left-header">O-MAPS</div>';
    let typesList = getTypesList(m);
    if (typesList) {
        result += '<div class="popup-header popup-right-header">' + typesList + '</div>';
    }

    // иконка
    let logo = logoList(m);
    logo.forEach((value, idx, arr) => {
        arr[idx] = 'logo/' + arr[idx];
    });
    if (m.photo) {
        logo.push(m.photo);
    }
    if (!logo.length) {
        logo.push('logo/o-maps.webp');
    }
    result += buildPopupLogo(logo, !isMobile);
    if (isMobile) {
        result += '<br />';
        result += '<div class="mobile-popup-text">';
    } else {
        result += '<div class="popup-text">';
    }

    // имя
    result += '<b>' + mapTitle(m, false, false, events);

    // площадь
    let area = m.area ? m.area.toFixed(2) : '';
    result += '&nbsp;-&nbsp;' + area + '&nbsp;км<sup>2</sup>';

    // ссылка на страничку инфа
    const url = getMapUrl(m);
    result += buildMapInfo(url);

    result += '</b><hr />';

    // инфа о карте
    let info = '';

    if (m.type && m.type.includes('FOTO')) {
        info += '<b>Фото-ориентирование.</b> ';
    }

    let dates = getMapDates(m);
    if (dates) {
        info += `<b>${dates}.</b> `;
    }
    if (m.start) {
        info += '<b>' + getMapStarts(m) + '</b> ';
    }
    if (m.info) {
        info += m.info;
    }
    if (info) {
        info += '<br />';
    }

    info += buildMapEventsDescription(m, events);

    // ссылки на результаты
    const mapResults = [];
    if (m.results) {
        if (m.results.length > 0) {
            info += ` ${buildLinksWithLabel(m.results, 'Результаты')} <br />`;
        } else {
            info += `Результаты: ${buildEventResults(m)} <br />`;
        }
    }

    // ссылки на информацию на o-Site
    //info += buildOSiteInfo(events);

    // ссылки на публикацию карт
    let publish = buildPublish(m);
    if (publish) {
        publish += '.<br />';
    }
    info += publish;
    if (info) {
        result += info;
    }

    // авторы-составители
    if (m.author) {
        if (Array.isArray(m.author)) {
            result += 'Авторы-составители карты:';
        } else {
            result += 'Автор-составитель карты: ';
        }
        result += buildAuthors(m);
    }

    // редакторы
    if (m.editor) {
        result += 'Редактирование карты: ';
        result += buildEditors(m);
    }

    // владелец
    const owner = getOwners(m);
    if (owner.length > 0) {
        result += owner.length > 1 ? 'Владельцы:' : '<b>©️</b> ';
        result += buildOwners(m);
    } else {
        result += 'Владелец карты не указан.<br />';
    }

    // закрытый район
    if (m.restricted) {
        result += getRestrictedText(m) + '<br />';
    }

    // GPS-трансляция
    const gpsLinks = buildGpsLinks(m, 'o-gps.gif');
    if (gpsLinks) {
        result += `<span class="gps-info"> GPS-трансляция: ${gpsLinks}</span><br />`;
    }

    // запрос на редактуру
    result += buildOrderPanel(m);

    // OCAD
    if (hasOCAD(m)) {
        result += `<div class="popup-order-section">⚠️ Если Вы скачали тут файл с картой и откорректировали его, то пожалуйста <a href="help/contacts.html">пришлите</a> его обратно. Мы опубликуем, чтобы и другие могли воспользоваться Вашей правкой.</div><br />`;
    }

    // ссылки на просмотр и скачивание
    let link = m.link;
    if (!m.in_work || m.link) {
        if (link && !isMapHidden(m)) {
            if (!Array.isArray(link) && link.startsWith('http')) {
                result += 'Скачать можно <a href="' + link + '">тут</a>.';
            } else {
                result += 'Скачать можно тут: ' + buildDownloadLinks(link) + '.';
            }
        } else {
            if (isMapHidden(m)) {
                result += 'Просмотр карты не разрешён правообладателем или не уместен.';
            } else {
                result += 'Предпросмотр карты - <a href="' + url + '">тут</a>.';
            }
        }
    }
    const mapLinkUrl = mapLink(url);
    const onclick1 = 'onclick="copyToClipboard(\'' + mapLinkUrl + '\'); return false;"';
    result += '<br />Поделиться <a href="' + mapLinkUrl + '">ссылкой</a> на карту: <a href="#" ' + onclick1 + '><img src="./images/copy.png" alt="Copy" title="Copy" style="margin-bottom: -3px;" /></a>';

    // Есть в наличии
    if (m.qtty) {
        result += '<br />Есть в наличии бумажные копии: ' + m.qtty + 'шт.';
    }

    // скрыть карту
    const onclick2 = 'onclick="hideMap(map, ' + jsArg(url) + ', ' + isMapHidden(m) + ', ' + jsArg(m.name) + ', ' + jsArg(year(m)) + '); return false;"';
    result += '<br /><div class="hide-map-link"><a href="#" ' + onclick2 + '>Скрыть эту карту</a></div>';

    if (logo) {
        result += '</div>';
    }

    return result;
}

function buildMapEventsDescription(m, events) {
    let result = '';
    if (events) {
        let idx = 1;
        for (const e of events) {
            if (e !== m) {
                if (idx++ > 3) break;
                result += buildEventDescription(e) + '<br />';
            }
        }
        if (idx > 4) {
            const mapInfoLink = './map.html?map=' + extractFileName(m.url);
            result += `...${buildOneLink(mapInfoLink, "полный список стартов.")} <br />`;
        }
    }
    return result;
}

// Последние 3 старта маршрута для его попапа, как у карты (buildMapEventsDescription).
function buildTrackEventsDescription(trackId, events, before) {
    if (!events || !events.length) {
        return '';
    }
    let result = before ? '<br />' : '';
    result += '<b>Старты на маршруте:</b><br />';
    const lines = events.slice(0, 3).map(e => buildEventDescription(e));
    if (events.length > 3) {
        lines.push('...' + buildOneLink(trackInfoUrl(trackId), 'полный список стартов.'));
    }
    return result + lines.join('<br />');
}

function buildEventDescription(e, withPlanner) {
    let info = '';
    let dates = buildEventDate(e, true, true);
    if (dates) {
        info += `<b>${dates}</b>, `;
    }

    const logo = logoList(e);
    if (logo.length > 0) {
        info += `<img src="./logo/${logo[0]}" alt="Лого" class="sheet-icon" /> `;
    }

    info += buildEventPageTitle(e);
/*
    if (e.start) {
        info += '<b>' + getMapStarts(e) + '</b> ';
    }
    if (e.info) {
        info += e.info;
    }
*/
    if (e.link) {
        info += ' ' + buildOSiteInfo(e);
    }
    info += ' ' + buildEventResults(e);
    info += ' ' + buildGpsLinks(e, 'o-gps.gif', null, true);
    info += ' ' + buildPublish(e, '🗺️');
    info += buildEventExternalMaps(e); // внешние файлы карт (поле maps)

    // начдист
    if (withPlanner && typeof planners !== 'undefined') {
        const plannersInfo = buildPlanners(e, null, true);
        if (plannersInfo) {
            info += ', начдист: ' + plannersInfo;
        }
    }
    info += buildEventParticipants(e); // число участников «👥 212» (стартовало) - всегда последним

    return info;
}

function buildEventPopup(evt, m) {

    let result = '<div class="popup-header popup-left-header">O-MAPS</div>';
    result += '<div class="popup-header popup-right-header">' + buildEventType(evt, false) + '</div>';

    // логотип
    const logo = logoList(evt);
    logo.forEach((value, idx, arr) => {
        arr[idx] = 'logo/' + arr[idx];
    });
    if (!logo.length) {
        logo.push('logo/o-maps.webp');
    }
    result += buildPopupLogo(logo);
    if (isMobile) {
        result += '<br />';
        result += '<div class="mobile-popup-text">';
    } else {
        result += '<div class="popup-text">';
    }

    // имя: для POI - собственная страница точки, для соревнований - страница события.
    const titleLink = evt.poi && evt.id
        ? buildLink(`poi.html?poi=${encodeURIComponent(evt.id)}`, evt.name, 'Страница точки')
        : buildEventStart(evt, true);
    result += '<b>' + titleLink;

    result += '</b><hr />';

    // дата
    let info = '';
    let d = buildEventDate(evt);   // у записи только с годом - пусто, остаётся год
    let sy = startYear(evt);
    if (sy) {
        info += `<b>${d ? d + ' ' : ''}${sy}</b>. `;
    }

    // место
    if (evt.place) {
        let place = `${evt.place}. `;
        if (evt.poi) {
            place = `<b>${place}</b><br />`
        }
        info += place;
    }
    if (evt.contacts) {
        info += 'Контакты: ' + evt.contacts + '<br />';
    }

    // формат
    if (evt.fmt) {
        info += (getEventType(evt).includes('ROGAINE') ? 'Рогейн ' : '') + capitalize(evt.fmt) + '. ';
    }
    if (evt.info) {
        info += evt.info;
    }
    if (evt.couches) {
        info += '<br />Тренеры:' + buildCouches(evt);;
    }

    // Дополнение точки POI (poi.js, поле additional) - в конце описания.
    if (evt.additional) {
        info += (info ? '<br />' : '') + evt.additional;
    }
    if (info) {
        result += info + '<br />';
    }

    // Результаты
    const res = buildEventResults(evt);
    if (res) {
        result += 'Результаты: ' + res + '<br/>';
    }

    // GPS-трансляция
    if (getGPS(evt)) {
        result += '<span class="gps-info"><img src="./images/o-gps.gif" alt="GPS" /> ';
        result += 'GPS-трансляция: ' + buildGpsLinks(evt);
        result += '.</span><br />';
    }

    // Отчёты
    const reports = buildEventReports(evt, false);
    if(reports) {
        result += 'Отчёты: ' + reports + '<br/>';
    }

    // автор-составитель
    if (m && m.author) {
        if (Array.isArray(m.author)) {
            result += 'Авторы-составители карты:';
        } else {
            result += 'Автор-составитель карты: ';
        }
        result += buildAuthors(m);
    }

    if (logo) {
        result += '</div>';
    }

    return result;
}

function getRestrictedText(m) {
    return `<span class="restricted-text">Район закрыт ${m.restricted} ${!m.restricted.endsWith('!') ? '.' : ''}</span>`;
}

function buildAuthors(m, withIcon, forOrder) {
    let result = '';
    const author = forOrder ? (m.order ? m.order.author : null) : m.author;
    if (author) {
        if (Array.isArray(author)) {
            result += '<ol>'
            for (const a of author) {
                if (authors[a]) {
                    result += '<li>';
                    if (withIcon && authors[a].logo) {
                        result += '<img src="./logo/' + authors[a].logo + '" alt="Лого" class="sheet-icon" /> ';
                    }
                    result += authorLabel(authors[a]);
                    if (m.areas) {
                        let idx = author.indexOf(a);
                        result += ' (' + m.areas[idx] + '%)';
                    }
                    result += '</li>';
                }
            }
            result += '</ol>'
        } else {
            if (authors[author]) {
                if (withIcon && authors[author].logo) {
                    result += '<img src="./logo/' + authors[author].logo + '" alt="Лого" class="sheet-icon" /> ';
                }
                result += authorLabel(authors[author]) + '<br />';
            }
        }
    }
    return result;
}

function buildEditors(m, withIcon) {
    let result = '';
    if (Array.isArray(m.editor)) {
        result += '<ol>'
        for (const a of m.editor) {
            if (authors[a]) {
                result += '<li>';
                if (withIcon && authors[a].logo) {
                    result += '<img src="./logo/' + authors[a].logo + '" alt="Лого" class="sheet-icon" /> ';
                }
                result += authorLabel(authors[a]);
                if (m.areas) {
                    let idx = m.editor.indexOf(a);
                    result += ' (' + m.areas[idx] + '%)';
                }
                result += '</li>';
                //populateeditor(m, a);
            }
        }
        result += '</ol>'
    } else {
        if (authors[m.editor]) {
            if (withIcon && authors[m.editor].logo) {
                result += '<img src="./logo/' + authors[m.editor].logo + '" alt="Лого" class="sheet-icon" /> ';
            }
            result += authorLabel(authors[m.editor]) + '<br />';
            //populateeditor(m, m.editor);
        }
    }
    return result;
}

function buildOwners(m, withIcon) {
    let result = '';
    let owner = getOwners(m);
    if (!owner && m.start && starts[m.start]) { // TODO добавить обработку массивов
        owner = starts[m.start].owner;
    }
    if (owner.length > 0) {
        if (owner.length > 1) {
            result += '<ol>'
            for (const o of owner) {
                if (owners[o]) {
                    result += '<li>' + owners[o].name + '</li>';
                }
            }
            result += '</ol>'
        } else {
            if (owners[owner[0]]) {
                if (withIcon && owners[owner].logo) {
                    result += '<img src="./logo/' + owners[owner].logo + '" alt="Лого" class="sheet-icon" /> ';
                }
                result += owners[owner].name + '<br />';
            }
        }
    }
    return result;
}

function buildDownloadLinks(link, links) {
    let result = '';
    if (link || links) {
        let linksList = [];
        if (links) {
            for (let d = 1; d <= links[1]; d++) {
                let ext = links.length > 2 ? links[2] : 'jpg';
                let url = 'docs/' + links[0] + '/doc_' + d + '_omaps.' + ext;
                linksList.push(url);
            }
        } else {
            linksList = link;
            if (!Array.isArray(link)) {
                linksList = [link];
            }
        }
        linksList.forEach(function (value, index, array) {
            if (index > 0) {
                result += ', ';
            }
            result += '<a href="' + value + '" class="ext-link" title="Скачать" target="_blank"><img src="./images/' + downloadIconExt(value) + '-file.png" alt="Скачать" /></a>';
        })
    }
    return result;
}

function onMapSelect(ovrl, m) {
    selectedOverlay = ovrl;
    selectedMap = m;

    ovrl.setUrl(mapImageUrl(m));
    upZindex(ovrl);

    if (editMode) {
        marker1.setLatLng(ovrl.getTopLeft());
        marker2.setLatLng(ovrl.getTopRight());
        marker3.setLatLng(ovrl.getBottomLeft());
    }
}

// --- поиск мест (топонимов, адресов) --------------------------------------
// Геокодер Photon (photon.komoot.io, данные OSM): рассчитан на подсказки по мере
// ввода, в отличие от Nominatim, чьи правила автодополнение запрещают.
// Результаты смещаются к текущему центру карты, поэтому работают на всех регионах.

const GEO_URL = 'https://photon.komoot.io/api/';
const GEO_MIN_CHARS = 3;
const GEO_DELAY = 350;  // мс паузы в наборе перед запросом
const GEO_LIMIT = 6;

let geoTimer = null;
let geoAbort = null;
let geoSeq = 0;
let geoCache = new Map();
let placeMarker = null;

// callback(value, places) вызывается только для последнего запроса
function geoSuggest(value, callback) {
    geoCancel();
    let q = value.trim();
    // число — это поиск карт по году, координаты разбирает searchMap()
    if (q.length < GEO_MIN_CHARS || /^\d+$/.test(q) || parseCoordinates(q)) {
        return;
    }
    let c = map.getCenter();
    let key = q.toLocaleLowerCase() + '|' + c.lat.toFixed(1) + '|' + c.lng.toFixed(1);
    if (geoCache.has(key)) {
        callback(value, geoCache.get(key));
        return;
    }
    let seq = geoSeq;
    geoTimer = setTimeout(function () {
        geoTimer = null;
        let params = new URLSearchParams({
            q: q,
            limit: GEO_LIMIT,
            lang: 'default',                 // местные названия (по-русски в России)
            lat: c.lat.toFixed(4),
            lon: c.lng.toFixed(4),
            zoom: Math.min(map.getZoom(), 14),
            location_bias_scale: 0.1,         // меньше — сильнее тянет к центру карты
        });
        geoAbort = new AbortController();
        fetch(GEO_URL + '?' + params, {signal: geoAbort.signal})
            .then(r => r.ok ? r.json() : Promise.reject(r.status))
            .then(data => {
                let places = geoPlaces(data);
                geoCache.set(key, places);
                if (seq === geoSeq) {
                    callback(value, places);
                }
            })
            .catch(err => {
                if (err && err.name !== 'AbortError') {
                    console.warn('Геокодер недоступен:', err);
                }
            });
    }, GEO_DELAY);
}

function geoCancel() {
    geoSeq++;
    if (geoTimer) {
        clearTimeout(geoTimer);
        geoTimer = null;
    }
    if (geoAbort) {
        geoAbort.abort();
        geoAbort = null;
    }
}

const GEO_KINDS = {
    city: 'город', town: 'город', village: 'нас. пункт', hamlet: 'нас. пункт',
    isolated_dwelling: 'нас. пункт', locality: 'урочище',
    suburb: 'район', quarter: 'район', neighbourhood: 'район',
    station: 'станция', halt: 'платформа', stop: 'платформа',
    lake: 'водоём', reservoir: 'водоём', pond: 'водоём',
    river: 'река', stream: 'ручей', canal: 'канал',
    peak: 'вершина', hill: 'холм', island: 'остров', islet: 'остров',
    wood: 'лес', forest: 'лес', park: 'парк', nature_reserve: 'заказник',
    wetland: 'болото', bay: 'залив', cape: 'мыс',
};
const GEO_TYPES = {street: 'улица', district: 'район', county: 'район'};

// GeoJSON Photon → [{name, context, kind, lat, lng, bounds}], без повторов
function geoPlaces(data) {
    let result = [];
    let seen = new Set();
    for (const f of (data && data.features) || []) {
        let p = f.properties || {};
        let [lng, lat] = f.geometry.coordinates;
        let addr = [p.street, p.housenumber].filter(Boolean).join(', ');
        let name = p.name || addr || p.city;
        if (!name) {
            continue;
        }
        let context = [];
        for (const s of [p.name ? addr : '', p.city || p.county, p.state]) {
            if (s && s !== name && !context.includes(s)) {
                context.push(s);
            }
        }
        let kind = GEO_KINDS[p.osm_value]
            || (p.type === 'house' ? (p.name ? '' : 'адрес') : GEO_TYPES[p.type]) || '';
        let sig = name + '|' + context.join('|') + '|' + kind;
        if (seen.has(sig)) {
            continue;
        }
        seen.add(sig);
        let e = p.extent; // [minLon, maxLat, maxLon, minLat]
        result.push({
            name: name,
            context: context.join(', '),
            kind: kind,
            lat: lat,
            lng: lng,
            bounds: e ? L.latLngBounds([e[3], e[0]], [e[1], e[2]]) : null,
        });
    }
    return result;
}

function placeItemHtml(p) {
    let html = '<span class="om-search-dot om-search-dot-place"></span>' + escapeXml(p.name);
    if (p.kind) {
        html += ' <span class="om-search-kind">' + escapeXml(p.kind) + '</span>';
    }
    if (p.context) {
        html += ' <span class="om-search-ctx">' + escapeXml(p.context) + '</span>';
    }
    return html;
}

function locatePlace(p) {
    let latLng = L.latLng(p.lat, p.lng);
    let b = p.bounds;
    // у точечных объектов и зданий extent крошечный — берём фиксированный масштаб
    if (b && map.getBoundsZoom(b) < 16) {
        map.fitBounds(b);
    } else {
        map.setView(latLng, 16);
    }

    if (placeMarker) {
        placeMarker.remove();
    }
    placeMarker = L.circleMarker(latLng, {
        radius: 9,
        color: '#c62828',
        weight: 3,
        fillColor: '#ffffff',
        fillOpacity: 0.6,
        interactive: true,
        bubblingMouseEvents: false,
    }).bindTooltip(escapeXml(p.name), {direction: 'top', offset: [0, -8]})
      .addTo(map);
    placeMarker.openTooltip();
    placeMarker.on('click', function () { // клик по кружку убирает его
        placeMarker.remove();
        placeMarker = null;
    });
}

function onMapClick(e) {
    let coordinate = fixCoord(e.latlng.lat) + ", " + fixCoord(e.latlng.lng);
    copyToClipboard(coordinate);
    searchBox.hide();
}

function repositionImage(doLog) {
    let point1 = marker1.getLatLng();
    let point2 = marker2.getLatLng();
    let point3 = marker3.getLatLng();
    if (doLog) {
        let coordinates = `[[${fixCoord(point1.lat)}, ${fixCoord(point1.lng)}], [${fixCoord(point2.lat)}, ${fixCoord(point2.lng)}], [${fixCoord(point3.lat)}, ${fixCoord(point3.lng)}]],`;
        copyToClipboard(coordinates);
    }
    if (selectedOverlay) {
        selectedOverlay.reposition(point1, point2, point3);
        if (selectedOverlay.map) {
            selectedOverlay.map._llb = undefined; // углы сдвинулись — пересчитать габарит
            if (selectedOverlay.map.outline) {
                selectedOverlay.map.outline.setLatLngs(outlineCorners(selectedOverlay.map));
            }
        }
    }
}

function onDrag() {
    repositionImage(false);
}

function onDragEnd() {
    repositionImage(true);
}

// --- context menu functions ---

function showCoordinates(e) {
    copyToClipboard(coordLink(e.latlng));
    alert(`Текущие координаты: ${fixCoord(e.latlng.lat)}, ${fixCoord(e.latlng.lng)}`);
}

function shareMap(e) {
    const url = new URL(window.location.href);
    const searchParams = url.searchParams;
    searchParams.append('x', fixCoord(e.latlng.lat));
    searchParams.append('y', fixCoord(e.latlng.lng));
    searchParams.append('zoom', map.getZoom());
    url.searchParams = searchParams;
    const url2share = url.href;

    copyToClipboard(url2share);
    notificationControl.info(`Ссылка скопирована в буфер обмена.`);
}

// --- Геопозиция и режим навигации -----------------------------------
function bindUserLocationControl(control) {
    const button = control && control._zoomStartButton;
    if (!button) return;

    userLocationButton = button;
    button.setAttribute('aria-label', 'Моё местоположение');
    button.addEventListener('click', function (event) {
        // Перехватываем штатный обработчик ZoomBar: его setView нужен
        // только при первом позиционировании, но не во время навигации.
        event.preventDefault();
        event.stopPropagation();
        event.stopImmediatePropagation();
        handleUserLocationButtonClick();
    }, true);

    map.on('locationfound', handleUserLocationFound);
    map.on('locationerror', handleUserLocationError);
}

function handleUserLocationButtonClick() {
    if (userNavigationActive) {
        stopUserNavigation();
        return;
    }
    if (userLocationRequestPending) return;

    // Если карта всё ещё центрирована на координатах последнего GPS-фикса,
    // включаем слежение, не перемещая карту. Иначе выполняем обычное
    // позиционирование — в том числе после ручного перемещения карты.
    if (isMapCenteredOnUserLocation()) {
        startUserNavigation();
        return;
    }

    if (typeof navigator === 'undefined' || !navigator.geolocation) {
        notificationControl.warning('Моё местоположение', 'Браузер не поддерживает определение местоположения.');
        return;
    }

    userLocationRequestPending = true;
    map.locate({
        setView: true,
        maxZoom: 15,
        enableHighAccuracy: true,
        maximumAge: 0,
        timeout: 15000
    });
}

function isMapCenteredOnUserLocation() {
    return !!lastUserLocation &&
        map.distance(map.getCenter(), lastUserLocation.latlng) <= 100;
}

function handleUserLocationFound(event) {
    userLocationRequestPending = false;
    lastUserLocation = {
        latlng: event.latlng,
        accuracy: Number.isFinite(event.accuracy) ? event.accuracy : 0
    };

    if (userNavigationActive) {
        updateUserNavigationLayers(event.latlng, event.accuracy);
    }
}

function handleUserLocationError(event) {
    const wasInitialRequest = userLocationRequestPending;
    userLocationRequestPending = false;

    if (!wasInitialRequest && !userNavigationActive) return;

    let message = 'Не удалось определить местоположение.';
    if (event.code === 1) {
        message = 'Доступ к местоположению запрещён. Разрешите его в настройках браузера.';
        if (userNavigationActive) stopUserNavigation();
    } else if (event.code === 3) {
        message = 'Не удалось получить координаты вовремя. GPS может заработать при следующем обновлении.';
    } else if (event.message) {
        message = event.message;
    }
    notificationControl.warning('Моё местоположение', message, {timeout: 6000});
}

function startUserNavigation() {
    if (userNavigationActive) return;
    userNavigationActive = true;
    userNavigationHeading = 0;
    userNavigationHeadingOrigin = lastUserLocation ? lastUserLocation.latlng : null;
    userNavigationTrailPoints = [];
    userNavigationTrailLayer = null;
    if (userLocationButton) {
        userLocationButton.classList.add('om-navigation-active');
        userLocationButton.title = 'Выключить режим навигации';
        userLocationButton.setAttribute('aria-label', 'Выключить режим навигации');
    }

    // Показываем последний известный фикс сразу, не дожидаясь нового GPS-ответа.
    if (lastUserLocation) {
        updateUserNavigationLayers(lastUserLocation.latlng, lastUserLocation.accuracy);
    }

    // watch:true обновляет только маркер и круг точности. setView:false
    // принципиален: карта остаётся там, где её оставил пользователь.
    map.locate({
        watch: true,
        setView: false,
        enableHighAccuracy: true,
        maximumAge: 1000,
        timeout: 20000
    });
}

function updateUserNavigationLayers(latlng, accuracy) {
    // GPS обычно сообщает точность в метрах. Минимум 15 м оставляет круг
    // различимым и при очень хорошем/округлённом до нуля значении accuracy.
    const reportedAccuracy = Number.isFinite(accuracy) && accuracy > 0 ? accuracy : 15;
    const radius = Math.max(reportedAccuracy, 15);

    // Направление определяем по смещению от последней принятой опорной точки.
    // Небольшие перемещения игнорируются, чтобы GPS-погрешность на месте
    // не заставляла стрелку хаотично вращаться.
    if (userNavigationHeadingOrigin) {
        const distance = map.distance(userNavigationHeadingOrigin, latlng);
        const movementThreshold = Math.max(4, Math.min(12, reportedAccuracy * 0.35));
        if (distance >= movementThreshold) {
            userNavigationHeading = getUserMovementBearing(userNavigationHeadingOrigin, latlng);
            userNavigationHeadingOrigin = latlng;
        }
    } else {
        userNavigationHeadingOrigin = latlng;
    }

    if (!userLocationAccuracy) {
        userLocationAccuracy = L.circle(latlng, {
            radius: radius,
            // Цвета задаются CSS-классом, чтобы автоматически следовать теме.
            // Эти значения — запасные, если CSS-класс по какой-либо причине
            // не применился.
            color: '#2350b4',
            weight: 2.5,
            opacity: 0.9,
            fillColor: '#5b91e8',
            fillOpacity: 0.2,
            interactive: false,
            bubblingMouseEvents: false,
            className: 'om-user-location-accuracy'
        }).addTo(map);
        const accuracyElement = userLocationAccuracy.getElement();
        if (accuracyElement) {
            accuracyElement.classList.add('om-user-location-accuracy');
        }
    } else {
        userLocationAccuracy.setLatLng(latlng);
        userLocationAccuracy.setRadius(radius);
    }

    updateUserNavigationTrail(latlng, reportedAccuracy);

    if (!userLocationMarker) {
        const arrowIcon = L.divIcon({
            className: 'om-user-location-arrow-icon',
            html: `<svg class="om-user-location-arrow" viewBox="0 0 48 48" aria-hidden="true" style="transform: rotate(${userNavigationHeading}deg)"><path d="M24 2.5 5 43 24 32.5 43 43Z"></path></svg>`,
            iconSize: [44, 44],
            iconAnchor: [22, 22]
        });
        userLocationMarker = L.marker(latlng, {
            icon: arrowIcon,
            interactive: false,
            keyboard: false,
            bubblingMouseEvents: false,
            zIndexOffset: 1000
        }).addTo(map);
    } else {
        userLocationMarker.setLatLng(latlng);
        const markerElement = userLocationMarker.getElement();
        const arrowElement = markerElement && markerElement.querySelector('.om-user-location-arrow');
        if (arrowElement) {
            arrowElement.style.transform = `rotate(${userNavigationHeading}deg)`;
        }
    }
}

function updateUserNavigationTrail(latlng, accuracy) {
    const now = Date.now();
    const previousPoint = userNavigationTrailPoints[userNavigationTrailPoints.length - 1];

    // Не добавляем каждое GPS-колебание: небольшое перемещение в пределах
    // погрешности не должно превращать хвост в шумную ломаную.
    if (!previousPoint) {
        userNavigationTrailPoints.push({latlng, timestamp: now});
    } else {
        const distance = map.distance(previousPoint.latlng, latlng);
        const movementThreshold = Math.max(3, Math.min(8, accuracy * 0.2));
        if (distance >= movementThreshold) {
            userNavigationTrailPoints.push({latlng, timestamp: now});
        }
    }

    // Оставляем историю не старше 5 минут.
    while (
        userNavigationTrailPoints.length > 1 &&
        userNavigationTrailPoints[1].timestamp < now - USER_NAVIGATION_TRAIL_DURATION
    ) {
        userNavigationTrailPoints.shift();
    }

    // Дополнительно ограничиваем длину траектории одним километром.
    // Считаем именно длину пути по сегментам, а не прямое расстояние.
    let totalDistance = 0;
    for (let i = 1; i < userNavigationTrailPoints.length; i++) {
        totalDistance += map.distance(
            userNavigationTrailPoints[i - 1].latlng,
            userNavigationTrailPoints[i].latlng
        );
    }
    while (
        userNavigationTrailPoints.length > 1 &&
        totalDistance > USER_NAVIGATION_TRAIL_MAX_DISTANCE
    ) {
        totalDistance -= map.distance(
            userNavigationTrailPoints[0].latlng,
            userNavigationTrailPoints[1].latlng
        );
        userNavigationTrailPoints.shift();
    }

    const path = userNavigationTrailPoints.map(point => point.latlng);

    if (!userNavigationTrailLayer) {
        userNavigationTrailLayer = L.polyline(path, {
            color: '#2350b4',
            weight: 5,
            opacity: 0.5,
            lineCap: 'round',
            lineJoin: 'round',
            interactive: false,
            bubblingMouseEvents: false,
            className: 'om-user-location-trail'
        }).addTo(map);
    } else {
        userNavigationTrailLayer.setLatLngs(path);
    }
}

function getUserMovementBearing(from, to) {
    const toRadians = value => value * Math.PI / 180;
    const lat1 = toRadians(from.lat);
    const lat2 = toRadians(to.lat);
    const deltaLng = toRadians(to.lng - from.lng);

    const y = Math.sin(deltaLng) * Math.cos(lat2);
    const x = Math.cos(lat1) * Math.sin(lat2) -
        Math.sin(lat1) * Math.cos(lat2) * Math.cos(deltaLng);

    return (Math.atan2(y, x) * 180 / Math.PI + 360) % 360;
}

function stopUserNavigation() {
    if (!userNavigationActive) return;
    userNavigationActive = false;
    map.stopLocate();
    userNavigationHeading = 0;
    userNavigationHeadingOrigin = null;

    if (userLocationMarker) {
        map.removeLayer(userLocationMarker);
        userLocationMarker = null;
    }
    if (userLocationAccuracy) {
        map.removeLayer(userLocationAccuracy);
        userLocationAccuracy = null;
    }
    if (userNavigationTrailLayer) {
        map.removeLayer(userNavigationTrailLayer);
        userNavigationTrailLayer = null;
    }
    userNavigationTrailPoints = [];
    if (userLocationButton) {
        userLocationButton.classList.remove('om-navigation-active');
        userLocationButton.title = 'Моё местоположение';
        userLocationButton.setAttribute('aria-label', 'Моё местоположение');
    }
}

function centerMap(e) {
    map.panTo(e.latlng);
}

function hideOrients(e) {
    for (const g of allOrientGroups) {
        map.removeLayer(g);
    }
}

function clearAges(e) {
    for (const g of allAgeGroups) {
        map.removeLayer(g);
    }
}

function showAllOrients(e) {
    for (const g of allOrientGroups) {
        map.addLayer(g);
    }
}

function showAllAges(e) {
    for (const g of allAgeGroups) {
        map.addLayer(g);
    }
}

function zoomIn(e) {
    map.zoomIn();
}

function zoomOut(e) {
    map.zoomOut();
}

function editModeSwitch(e) {
    editMode = !editMode;
    if (!editMode) {
        marker1.setLatLng(ZERO_LATLNG);
        marker2.setLatLng(ZERO_LATLNG);
        marker3.setLatLng(ZERO_LATLNG);
        setOverlayOpacity(1);
    } else {
        setOverlayOpacity(.5);
    }
    if (opacitySlider) {
        opacitySlider.setValue(mapOpacity);
    }
    // map.removeControl(opacitySlider);
}

function popupsSwitch(e) {
    enablePopup = !enablePopup;
    tuneContextMenu();
}

function hideMapsSwitch(e) {
    showMapsOnSmallZoom = !showMapsOnSmallZoom;
    localStorage.setItem('showMapsOnSmallZoom', showMapsOnSmallZoom);
    location.reload();
}

function fullSizeSwitch(e) {
    enableFullSize = !enableFullSize;
    localStorage.setItem('enableFullSize', enableFullSize);
    location.reload();
}

function timelineSwitch(e) {
    timeline = !timeline;
    localStorage.setItem('timeline', timeline);
    location.reload();
}

function openStats() {
    location.href = CHARTS_PAGE;
}

function downloadSheet() {
    location.href = SHEET_PAGE;
}

function contextMenu() {
    map.contextmenu.showAt(L.point(60, 250));
}

function callCenter() {
    window.open('tg://resolve?domain=o_maps', '_blank').focus();
}
