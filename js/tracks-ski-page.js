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

// Профиль рельефа в попапе трассы и переключение вариантов линии - общий код
// в track-profile.js (подключается через setupTrackLayer в main.js).

// POI заранее собираются Python-скриптом из OSM в data/ski-poi.geojson.
// Браузер больше не обращается к Overpass: он только показывает объекты в окне карты.
// Кроме того, слой POI показывает записи из js/poi.js с type: 'POI_SKI'
// (свои точки, которые вносятся вручную):
//  - без поля category - «большая» точка O-Maps: логотип и попап, как на других картах;
//  - с полем category (ski_parking, ski_rental и т.п., как в geojson) - обычный
//    маленький значок, наравне с точками из ski-poi.geojson.
function initSkiPOI(map) {
    if (!map || typeof skiPoiLayer === 'undefined' || map._skiPoiInitialized) return;

    // По умолчанию слой POI выключен. Данные загружаются только после включения слоя
    // галочкой или сразу, если галочка сохранилась с прошлого раза (см. конец функции).
    map._skiPoiInitialized = true;

    const dataUrl = 'data/ski-poi.geojson';
    const minZoom = 10;
    const markersById = new Map();
    let features = null;
    let smallFeatures = null;
    let loading = false;
    let refreshTimer;
    let manualLayer = null;

    // Свои точки из poi.js (type: 'POI_SKI') - отдельной группой, без кластеров
    // и без ограничения по зуму. Видны, даже если geojson не загрузился.
    function getManualLayer() {
        if (manualLayer) return manualLayer;
        manualLayer = L.layerGroup([]);
        if (typeof poi !== 'undefined' && typeof buildPoiMarker === 'function') {
            for (const p of poi) {
                if (!isSkiPoi(p) || p.category) continue;
                const marker = buildPoiMarker(p);
                if (marker) manualLayer.addLayer(marker);
            }
        }
        return manualLayer;
    }

    function isSkiPoi(p) {
        return p && p.coord && asList(p.type).includes('POI_SKI');
    }

    // Маленькие свои точки из poi.js (с category) - в формате объектов geojson.
    function getSmallFeatures() {
        if (smallFeatures) return smallFeatures;
        smallFeatures = [];
        if (typeof poi === 'undefined') return smallFeatures;
        for (const p of poi) {
            if (!isSkiPoi(p) || !p.category) continue;
            const website = asList(p.link).find(l => typeof l === 'string');
            smallFeatures.push({
                type: 'Feature',
                id: 'poi/' + p.id,
                geometry: {type: 'Point', coordinates: [p.coord[1], p.coord[0]]},
                properties: {
                    name: p.name || '',
                    category: p.category,
                    place: p.place || '',
                    contacts_html: p.contacts || '',  // из poi.js, HTML разрешён
                    additional_html: p.additional || '',  // из poi.js, HTML разрешён
                    info_html: p.info || '',  // текст из poi.js, HTML разрешён
                    tags: website ? {website: website} : {}
                }
            });
        }
        return smallFeatures;
    }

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
            case 'ski_changing_room': return ['👕', 'Раздевалка'];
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
            properties.place ? 'Место: ' + escapeHtml(properties.place) : '',
            properties.contacts_html ? 'Контакты: ' + properties.contacts_html : '',
            properties.ski_repair ? 'Ремонт лыж' : '',
            properties.parking_distance_m != null
                ? 'В ' + escapeHtml(properties.parking_distance_m) + ' м от ' +
                    escapeHtml(properties.parking_anchor_name || 'лыжного объекта') : '',
            properties.toilet_distance_m != null
                ? 'В ' + escapeHtml(properties.toilet_distance_m) + ' м от ' +
                    escapeHtml(properties.toilet_anchor_name || 'лыжного объекта') : '',
            tags.description ? escapeHtml(tags.description) : '',
            properties.info_html || '',
            website && /^https?:\/\//i.test(website)
                ? '<a href="' + escapeHtml(website) + '" target="_blank" rel="noopener">Сайт</a>' : '',
            osmUrl
                ? '<a href="' + escapeHtml(osmUrl) + '" target="_blank" rel="noopener">Объект в OpenStreetMap</a>' : '',
            properties.additional_html || ''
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
        if (!map.hasLayer(skiPoiLayer)) return;
        if (map.getZoom() < minZoom) {
            skiPoiLayer.clearLayers();
            return;
        }
        const bounds = map.getBounds();
        skiPoiLayer.clearLayers();
        for (const feature of getSmallFeatures().concat(features || [])) {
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
            refreshVisibleMarkers();
            if (!features && map.hasLayer(skiPoiLayer)) loadData();
        }, 180);
    }

    map.on('moveend', scheduleRefresh);
    map.on('overlayadd', event => {
        if (event.layer === skiPoiLayer) {
            getManualLayer().addTo(map);
            scheduleRefresh();
        }
    });
    map.on('overlayremove', event => {
        if (event.layer === skiPoiLayer) {
            skiPoiLayer.clearLayers();
            if (manualLayer) map.removeLayer(manualLayer);
        }
    });

    // слой уже включён сохранённой галочкой (restoreLayersState в main.js)
    if (map.hasLayer(skiPoiLayer)) {
        getManualLayer().addTo(map);
        scheduleRefresh();
    }
}
