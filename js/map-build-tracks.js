
let background = BACKGROUND_PARAM || localStorage.getItem('background') || BACKGROUND_YANDEX;

const BASEMENT =
    (HAS_EMBEDDED_PARAM || background === BACKGROUND_YANDEX || background === BACKGROUND_SATELLITE) ?
        '<a href="https://yandex.ru/legal/maps_termsofuse/ru/?lang=ru">Я.Картах</a>' : '<a href="https://www.openstreetmap.org/copyright">OSM</a>';
const ATTRIBUTION = '© <a href="https://github.com/efradkin/o-maps">O-Maps</a> | <a href="https://t.me/o_maps">Спорт. карты</a> на ' + BASEMENT;

let osmLayer, openTopoLayer, yandexLayer, yandexSatelliteLayer, activeLayers = [];

let calendarGroup = buildCalendarGroup();
let calendarPastGroup = buildCalendarGroup();

let poiLayer = L.layerGroup([]);
let skiPoiLayer = (typeof L.markerClusterGroup === 'function') ?
    L.markerClusterGroup({maxClusterRadius: 35, showCoverageOnHover: false}) : L.layerGroup([]);
let openSnowMapLayer = null;
let stravaWinterLayer = null;
let ooptLayer = buildOoptLayer();

let runGroup = L.layerGroup([]);
let walkGroup = L.layerGroup([]);
let skiGroup = L.layerGroup([]);
let veloGroup = L.layerGroup([]);
let waterGroup = L.layerGroup([]);
//let mapsGroup = L.layerGroup([]);
let rogaineGroup = L.layerGroup([]);

let allOrientGroups = [
    runGroup,
    walkGroup,
    skiGroup,
    veloGroup,
    waterGroup,
];

let mapElement = document.getElementById('map');
if (mapElement) {
    osmLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 17,
        attribution: ATTRIBUTION
    });
    openTopoLayer = L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png', {
        maxZoom: 17,
        attribution: ATTRIBUTION
    });
    yandexLayer = L.yandex({
        maxZoom: 17,
        attribution: ATTRIBUTION
    });
    yandexSatelliteLayer = L.yandex({
        type: 'satellite',
        maxZoom: 17,
        attribution: ATTRIBUTION
    });
    if (typeof SKI_TRACKS_PAGE !== 'undefined' && SKI_TRACKS_PAGE) {
        openSnowMapLayer = L.tileLayer('https://tiles.opensnowmap.org/pistes/{z}/{x}/{y}.png', {
            pane: 'skiOsmPane',
            maxZoom: 18,
            maxNativeZoom: 17,
            opacity: 0.9,
            className: 'ski-osm-tiles',
            attribution: '<a href="https://www.opensnowmap.org/">OpenSnowMap</a> | © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        });
        // Strava Heatmap: публичные зимние XYZ-тайлы.
        // Пустые тайлы могут возвращать 404; вместо них показываем прозрачный тайл.
        stravaWinterLayer = L.tileLayer(
            'https://heatmap-external-{s}.strava.com/tiles/winter/hot/{z}/{x}/{y}.png?px=256',
            {
                pane: 'stravaWinterPane',
                subdomains: 'abc',
                maxZoom: 18,
                maxNativeZoom: 12,
                updateWhenZooming: true,
                updateWhenIdle: false,
                updateInterval: 100,
                keepBuffer: 0,
                opacity: 0.55,
                errorTileUrl: 'data:image/gif;base64,R0lGODlhAQABAAD/ACwAAAAAAQABAAACADs=',
                attribution: '<a href="https://www.strava.com/maps">Strava Heatmap</a>'
            }
        );
    }

    setActiveBackground();
    const layers = [runGroup, walkGroup, skiGroup, veloGroup, waterGroup];
    if (HAS_CALENDAR_PARAM) {
        layers.push(calendarGroup);
        layers.push(calendarPastGroup);
    }
    if (HAS_POI_PARAM) {
        layers.push(poiLayer);
    }
    activeLayers.push(...layers);
}

function buildOverlayMapsContents() {
    if (typeof SKI_TRACKS_PAGE !== 'undefined' && SKI_TRACKS_PAGE) {
        return {
            "<span class='SKI'>Лыжные трассы</span>": skiGroup,
            "<span class='layer-separator'>Лыжный OSM</span>": openSnowMapLayer,
            "<span class='layer-separator'>Strava Heatmap</span>": stravaWinterLayer,
            "<span class='layer-separator'>Карты</span>": rogaineGroup,
            "<span class='layer-separator' id='calendar-group-check'>Календарь</span>": calendarGroup,
            "<span class='layer-shifted' id='calendar-past-group-check'>прошлые</span>": calendarPastGroup,
            "<span class='layer-separator'>ООПТ</span>": ooptLayer,
            "<span class='layer-separator'>POI</span>": skiPoiLayer
        };
    }
    return {
        "<span class='RUN'>Бег</span>": runGroup,
        "<span class='VELO'>Вело</span>": veloGroup,
        "<span class='WATER'>Водные</span>": waterGroup,
        "<span class='SKI'>Лыжи</span>": skiGroup,
        "<span class='WALK'>Пешие</span>": walkGroup,
        "<span class='layer-separator'>Карты</span>": rogaineGroup,
        "<span class='layer-separator' id='poi-group-check'>POI</span>": poiLayer,
        "<span class='layer-separator'>ООПТ</span>": ooptLayer
    };
}

function allocateMap(m, layer) {
    m.groups = [];

    if (m.gpx) {
        // треки
        if (m.type.includes('RUN')) {
            processTrackMap(m, layer, runGroup);
        }
        if (m.type.includes('VELO')) {
            processTrackMap(m, layer, veloGroup);
        }
        if (m.type.includes('WATER')) {
            processTrackMap(m, layer, waterGroup);
        }
        if (m.type.includes('SKI')) {
            processTrackMap(m, layer, skiGroup);
        }
        if (m.type.includes('WALK')) {
            processTrackMap(m, layer, walkGroup);
        }
        m.layer = layer; // save bounds for search
    } else {
        // карты: как и на остальных страницах, в группу не кладутся —
        // показ и отсечение делает syncMaps() по id группы
        if (isMapAcceptable(m)) {
            pushAgeFreeGroupToMap(m, rogaineGroup);
        } else {
            //processTrackMap(m, layer, mapsGroup);
        }
    }
}

function processTrackMap(m, layer, group) {
    pushGroupToMap(m, group);
    layer.addTo(group);
}

// Слой варианта маршрута (другой GPX из вкладки профиля рельефа,
// track-profile.js) - в те же группы, что и основной трек.
function addTrackVariantLayer(m, layer) {
    const groups = {RUN: runGroup, VELO: veloGroup, WATER: waterGroup, SKI: skiGroup, WALK: walkGroup};
    let added = false;
    for (const type of asList(m.type)) {
        if (groups[type]) {
            layer.addTo(groups[type]);
            added = true;
        }
    }
    if (!added && map) {
        layer.addTo(map);
    }
}

function isSkiTracksPage() {
    return typeof SKI_TRACKS_PAGE !== 'undefined' && SKI_TRACKS_PAGE;
}

// Слой «Карты»: рогейны; на странице лыжных трасс ещё и зимние карты
// (тип ROGAINE или WINTER, один или с другими)
function isMapAcceptable(m) {
    return m.type && (m.type.includes('ROGAINE') || (isSkiTracksPage() && m.type.includes('WINTER'))) && !m.hidden;
}

// Только для лыжных трасс: порядок карт без своего zindex (см. applyMapStyles
// в main.js) - зимние (и рогейн+зима) поверх рогейнов, как бы ни догружались картинки.
// Не выше 1: первый подъём кликом (upZindex, maxZindex = 2) должен быть выше всех.
const pageMapZIndex = isSkiTracksPage() ? function (m) {
    return m.type && m.type.includes('WINTER') ? 1 : 0;
} : undefined;

function buildContextmenuItems() {
    return [{
        text: 'О проекте',
        icon: 'images/information.png',
        callback: openWelcome
    }, '-', {
        text: 'Координаты',
        icon: 'images/coordinates.png',
        callback: showCoordinates
    }, {
        text: 'Центр сюда',
        icon: 'images/point.png',
        callback: centerMap
    }, {
        text: 'Поделиться',
        icon: 'images/share.png',
        callback: shareMap
    }, '-', {
        text: "Показать все треки",
        icon: 'images/maps.png',
        callback: showAllOrients
    }, {
        text: "Скрыть все треки",
        icon: 'images/eraser.png',
        callback: hideOrients
    }, '-', {
        text: 'Увеличить',
        icon: 'images/zoom-in.png',
        callback: zoomIn
    }, {
        text: 'Уменьшить',
        icon: 'images/zoom-out.png',
        callback: zoomOut
    }, '-', {
        text: 'Всплыв.подсказки',
        icon: 'images/info.png',
        callback: popupsSwitch
    }, {
        text: 'Выделять полноразмеры',
        icon: 'images/expand.png',
        callback: fullSizeSwitch
    }, '-', {
        text: 'Редактирование',
        icon: 'images/edit.png',
        callback: editModeSwitch
    }];
}