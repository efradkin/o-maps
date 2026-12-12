let m = getMapForName(MAP_NAME_PARAM);
const events = findEventsForMap(m, true);

let url = m.url ?? m.link;
if (Array.isArray(url)) {
    url = url[0];
}
document.getElementById('map_title').href = mapLink(url, m);

let elName = document.getElementById('map_name');
if (elName) {
    elName.innerHTML = mapTitle(m, false, false, events);
}
if (m.start && starts[m.start] && ('REPORT' !== m.start && 'OTHER' !== m.start)) {
    document.getElementById('map_start').innerHTML = starts[m.start].name;
}
let info = '';
if (m.info) {
    info += m.info;
}
info += buildMapResultsLinks(m);
info += ' ' + buildOrderPanel(m);
if (info) {
    let el = document.getElementById('map_info');
    if (el) {
        el.innerHTML = info;
    }
}

let MAP_TEMPLATE = '<a href="#preview_href" target="_blank" title="Скачать карту" class="map_preview" target="_blank"><img src="#img_src" /></a><br /><br />';
let previews = '';
if (!isMapHidden(m)) {
    if (m.link) {
        document.querySelector('#download_links').innerHTML = buildDownloadLinks(m.link, m.links);

        let links = Array.isArray(m.link) ? m.link : [m.link];
        for (const l of links) {
            if (!l.endsWith('pdf')) {
                previews += MAP_TEMPLATE.replace('#preview_href', l).replace('#img_src', l);
            }
        }
    }
    if (!previews) {
        previews = MAP_TEMPLATE.replace('#img_src', url).replace('#preview_href', '#');
    }
} else {
    putValue('#map_hidden', ' ');
}
document.querySelector('#preview_maps').innerHTML = previews;

let DOC_TEMPLATE = '<a href="#doc_src" target="_blank" title="Скачать документ" class="map_preview" target="_blank"><img src="#doc_src" /></a><br /><br />';
previews = '';
if (m.docs) {
    //document.querySelector('#download_links').innerHTML = buildDownloadLinks(m.link);

    for (let d = 1; d <= m.docs[1]; d++) {
        let ext = m.docs.length > 2 ? m.docs[2] : 'jpg';
        let url = 'docs/' + m.docs[0] + '/doc_' + d + '_omaps.' + ext;
        previews += DOC_TEMPLATE.replaceAll('#doc_src', url);
    }
    if (!previews) {
        previews = DOC_TEMPLATE.replace('#doc_src', m.url).replace('#preview_href', '#');
    }
    document.querySelector('#docs_images').innerHTML = previews;
}

putValue('#map_gps', buildGpsLinks(m));
putValue('#map_author', buildAuthors(m));
putValue('#map_owner', buildOwners(m));

let mapStarts = '';
for (const e of events) {
    if (e !== m) {
        mapStarts += buildEventDescription(e, true) + '<br />';
    }
}
putValue('#map_starts', mapStarts);
let logo = logoList(m, events);
if (logo.length > 1) {
    const img = document.querySelector('#map_logo img');
    img.outerHTML = buildLogoCarousel(logo.map(l => 'logo/' + l), 'page-logo-carousel', 'd-block mw-100', 'd-inline-block', img.getAttribute('style') ?? '');
} else if (!isEmpty(logo)) {
    document.querySelector('#map_logo img').src = './logo/' + logo[0];
} else if (m.photo) {
    document.querySelector('#map_logo img').src = m.photo;
} else {
    document.querySelector('#map_logo .col-md-3').classList.remove('col-md-3');
    document.querySelector('#map_logo .col-md-9').classList.remove('col-md-9');
}
let typesList = getTypesList(m);
if (typesList) {
    document.getElementById('types_list').innerHTML = typesList;
}

// с параметром events-table - вместо страницы простая таблица стартов на карте
if (HAS_EVENTS_TABLE_PARAM) {
    renderEventsTable(events.filter(e => e !== m));
}

function putValue(el, value) {
    if (value) {
        let span = document.querySelector(el + ' span');
        if (span) {
            span.innerHTML = value;
            document.querySelector(el).style.display = 'inline-block';
        }
    }
}
