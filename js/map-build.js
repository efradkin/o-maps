
let background = BACKGROUND_PARAM || localStorage.getItem('background') || BACKGROUND_YANDEX;

const BASEMENT =
    (HAS_EMBEDDED_PARAM || background === BACKGROUND_YANDEX || background === BACKGROUND_SATELLITE) ?
        '<a href="https://yandex.ru/legal/maps_termsofuse/ru/?lang=ru">Я.Картах</a>' : '<a href="https://www.openstreetmap.org/copyright">OSM</a>';
const ATTRIBUTION = '© <a href="https://github.com/efradkin/o-maps">O-Maps</a> | <a href="https://t.me/o_maps">Спорт. карты</a> на ' + BASEMENT;
const CLEAR_MAP_LABEL = 'Убрать ориенты';
const SHOW_ALL_LABEL = 'Показать все ориенты';

let osmLayer, openTopoLayer, yandexLayer, yandexSatelliteLayer, activeLayers = [];

let calendarGroup = buildCalendarGroup();
let calendarPastGroup = buildCalendarGroup();

let poiLayer = L.layerGroup([]);
let ooptLayer = buildOoptLayer();

let tracksGroup = L.layerGroup([]);

let funGroup = L.layerGroup([]);
let specialGroup = L.layerGroup([]);
let forestGroup = L.layerGroup([]);
let parkGroup = L.layerGroup([]);
let cityGroup = L.layerGroup([]);

let rogaineGroup = L.layerGroup([]);

let groupRetro = L.layerGroup([]);
let group90th = L.layerGroup([]);
let group2000th = L.layerGroup([]);
let group2010th = L.layerGroup([]);
let group2020th = L.layerGroup([]);
let groupUnknownYear = L.layerGroup([]);

let allOrientGroups = [
    specialGroup,
    forestGroup,
    parkGroup,
    cityGroup,
];
let allAgeGroups = [
    groupRetro,
    group90th,
    group2000th,
    group2010th,
    group2020th,
    groupUnknownYear
];

const mapsStatObj = { // collects the maps statistics
    funGroup: [],
    cityGroup: [],
    parkGroup: [],
    forestGroup: [],
    specialGroup: [],
    rogaineGroup: [],
};

if (HAS_ALL_YEARS_PARAM) {
    allYearsRequired = true;
}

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

    if (HAS_EMBEDDED_PARAM) {
        activeLayers.push(yandexLayer);
    } else {
        setActiveBackground();
    }
    const layers = [parkGroup, cityGroup, forestGroup];
    if (HAS_RETRO_PARAM) {
        layers.push(groupRetro);
    } else {
        layers.push(group2020th, group2010th, group2000th, groupUnknownYear);
        if (typeof allYearsRequired !== 'undefined' && allYearsRequired || (START_NAME_PARAM && starts[START_NAME_PARAM]?.retro)) {
            layers.push(group90th, groupRetro);
        }
        if ('FOTO' === TYPE_PARAM || 'FUN' === TYPE_PARAM) {
            layers.push(funGroup);
        }
        if ('WINTER' === TYPE_PARAM || 'VELO' === TYPE_PARAM || 'RELIEF' === TYPE_PARAM || 'SPECIAL' === TYPE_PARAM || 'INDOOR' === TYPE_PARAM ||
            (typeof specialRequired !== 'undefined' && specialRequired)) {
            layers.push(specialGroup);
        }
    }
    if ((OWNER_PARAM && owners[OWNER_PARAM]?.rogaine) || (START_NAME_PARAM && starts[START_NAME_PARAM]?.rogaine) ||
        ('ROGAINE' === TYPE_PARAM) || (typeof rogaineRequired !== 'undefined' && rogaineRequired)) {
        layers.push(rogaineGroup);
    }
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
    const contents = {
        "Город": cityGroup,
        "Парки": parkGroup,
        "Лес": forestGroup,
        "Специальные": specialGroup,
        "<span class='layer-separator'>2020-е</span>": group2020th,
        "2010-е": group2010th,
        "2000-е": group2000th,
        "90-е": group90th,
        "Ретро": groupRetro,
        "???": groupUnknownYear,
        "<span class='layer-separator' id='funs-group-check'>Необычные</span>": funGroup,
        "<span class='layer-separator'>Рогейн</span>": rogaineGroup,
        "<span class='layer-separator' id='tracks-group-check'>Маршруты</span>": tracksGroup,
        "<span class='layer-separator' id='calendar-group-check'>Календарь</span>": calendarGroup,
        "<span class='layer-shifted' id='calendar-past-group-check'>прошлые</span>": calendarPastGroup,
        "<span class='layer-separator' id='poi-group-check'>POI</span>": poiLayer,
        "<span class='layer-separator'>ООПТ</span>": ooptLayer
    };
    // Страница может поправить набор слоёв (map-of-maps.html: без десятилетий, со своими
    // слоями): pageOverlayContents(contents) объявляется на странице до map-build.js.
    return typeof pageOverlayContents === 'function' ? pageOverlayContents(contents) : contents;
}

// Все карты (ориент, рогейн, необычные) раскладываются одинаково: в группы
// они не добавляются, у карты запоминаются id групп, а показ, отсечение за
// экраном и олив на мелком масштабе делает syncMaps(). Рогейн и необычные
// от годов не зависят; десятилетие фильтрует только ориент-часть карты.
function allocateMap(m, imgLayer) {
    m.groups = [];
    m.ageGroups = [];
    m.ageFreeGroups = [];
    if (m.gpx) {
        // треки
        pushGroupToMap(m, tracksGroup);
        imgLayer.addTo(tracksGroup);
    } else {
        // карты
        let added = false;
        if (m.type) {
            if (m.type.includes('ROGAINE')) {
                added = true;
                mapsStatObj.rogaineGroup.push(imgLayer);
                pushAgeFreeGroupToMap(m, rogaineGroup);
            }
            if (isSpecialMap(m)) {
                added = true;
                mapsStatObj.specialGroup.push(imgLayer);
                pushGroupToMap(m, specialGroup);
            }
            if (m.type.includes('CITY')) {
                added = true;
                mapsStatObj.cityGroup.push(imgLayer);
                pushGroupToMap(m, cityGroup);
            }
            if (m.type.includes('PARK')) {
                added = true;
                mapsStatObj.parkGroup.push(imgLayer);
                pushGroupToMap(m, parkGroup);
            }
            if (isFun(m)) {
                added = true;
                mapsStatObj.funGroup.push(imgLayer);
                pushAgeFreeGroupToMap(m, funGroup);
            }
        }
        if (!added || (m.type.includes('FOREST'))) {
            mapsStatObj.forestGroup.push(imgLayer);
            pushGroupToMap(m, forestGroup);
        }

        if (isOrientMap(m)) {
            pushAgeGroupToMap(m, ageGroupForMap(m));
        }
    }
}

function ageGroupForMap(m) {
    let y = year(m);
    if (m.correct) {
        y = m.correct;
    }
    if (!y) {
        return groupUnknownYear;
    } else if (y >= 2020) {
        return group2020th;
    } else if (y >= 2010) {
        return group2010th;
    } else if (y >= 2000) {
        return group2000th;
    } else if (y >= 1990) {
        return group90th;
    }
    return groupRetro;
}

function isMapAcceptable(m) {
    // свой фильтр страницы (map-of-maps.html: годы и текст), объявляется до map-build.js
    if (typeof pageMapFilter === 'function' && !pageMapFilter(m)) {
        return false;
    }
    return isOrientMap(m) || isRogaine(m) || isFun(m);
}

function buildContextmenuItems() {
    const items = buildDefaultContextmenuItems();
    // своё меню страницы (map-of-maps.html), объявляется до map-build.js
    return typeof pageContextmenuItems === 'function' ? pageContextmenuItems(items) : items;
}

function buildDefaultContextmenuItems() {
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
        text: SHOW_ALL_LABEL,
        icon: 'images/maps.png',
        callback: showAllOrients
    }, {
        text: CLEAR_MAP_LABEL,
        icon: 'images/eraser.png',
        callback: hideOrients
    }, {
        text: 'Показать все годы',
        icon: 'images/calendar.png',
        callback: showAllAges
    }, {
        text: 'Очистить все годы',
        icon: 'images/white-calendar.png',
        callback: clearAges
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