// https://github.com/BenPortner/leaflet-burgermenu
const GLOBAL_MENU_ITEMS = [
    { title: '🔍 Поиск по каталогу', page: 'search' },
    {
        title: 'Регионы',
        menuItems: [
            {
                title: 'С-Петербург',
                menuItems: [
                    { title: '🗺️ Карты на карте', page: 'spb' },
                    { title: '🗓️ Календарь', page: 'calendar' },
                    { title: '📑 Таблица карт', page: 'sheet-spb' },
                    { title: '🔢 Статистика', page: 'charts-spb' },
                    { title: '🏅 Старты на карте', page: 'starts' },
                    { title: '🏅 Таблица стартов', page: 'sheet-starts' },
                    { title: '🥾 Маршруты на карте', page: 'tracks' },
                    { title: '🥾 Таблица маршрутов', page: 'sheet-tracks' },
                    { title: '❌ Закрытые районы', page: 'sheet-spb.html?restricted' },
                    // { title: '⛷️ Лыжные гонки', page: 'calendar-ski' },
                    { title: '👨‍👩‍👧‍👧 Клубы', page: 'clubs' },
                ],
            },
            {
                title: 'Москва',
                menuItems: [
                    { title: '🗺️ Карты на карте', page: 'moscow' },
                    { title: '📑 Таблица карт', page: 'sheet-moscow' },
                    { title: '🔢 Статистика', page: 'charts-moscow' },
                    { title: '🗓️ Календарь', page: 'calendar-msk' },
                ],
            },
            {
                title: 'Башкирия',
                menuItems: [
                    { title: '🗺️ Карты на карте', page: 'bash' },
                    { title: '📑 Таблица карт', page: 'sheet-bash' },
                    { title: '🔢 Статистика', page: 'charts-bash' },
                ],
            },
            {
                title: 'Белград',
                menuItems: [
                    { title: '🗺️ Карты на карте', page: 'serbia' },
                    { title: '📑 Таблица карт', page: 'sheet-serbia' },
                    { title: '🔢 Статистика', page: 'charts-serbia' },
                ],
            },
            {
                title: 'Псков',
                menuItems: [
                    { title: '🗺️ Карты на карте', page: 'pskov' },
                    { title: '📑 Таблица карт', page: 'sheet-pskov' },
                    { title: '🔢 Статистика', page: 'charts-pskov' },
                    { title: '🥾 Маршруты', page: 'tracks' },
                ],
            },
            {
                title: 'Рязань',
                menuItems: [
                    { title: '🗺️ Карты на карте', page: 'ryazan' },
                    { title: '📑 Таблица карт', page: 'sheet-ryazan' },
                    { title: '🔢 Статистика', page: 'charts-ryazan' },
                ],
            },
            {
                title: 'Самара',
                menuItems: [
                    { title: '🗺️ Карты на карте', page: 'samara' },
                    { title: '📑 Таблица карт', page: 'sheet-samara' },
                    { title: '🔢 Статистика', page: 'charts-samara' },
                    { title: '🗓️ Календарь', page: 'calendar-samara' },
                ],
            },
            {
                title: 'Все вместе',
                menuItems: [
                    { title: '🌍 Карта карт', page: 'map-of-maps' },
                    { title: '🗺️ Карты на карте', page: 'all' },
                    { title: '📑 Таблица карт', page: 'sheet-all' },
                    { title: '🔢 Статистика', page: 'charts-all' },
                    { title: '⛷️ Лыжные трассы', page: 'ski-tracks.html' },
                    { title: '🔢 Статистика маршрутов', page: 'charts-tracks' },
                ],
            },
        ],
    },
    {
        title: 'Календарь',
        menuItems: [
            { title: '🗓️ С-Петербург', page: 'calendar' },
            { title: '🗓️ Москва', page: 'calendar-msk' },
            { title: '🗓️ Самара', page: 'calendar-samara' },
            { title: '🗓️ Главные старты', page: 'calendar.html?start=major' },
            { title: '🗓️ ФСОР', page: 'calendar.html?owner=FSOR' },
            {
                title: '🌍 Чемпионаты IOF',
                menuItems: [
                    { title: '🗓️ Все чемпионаты IOF', page: 'calendar.html?owner=IOF&startYear=ALL' },
                    { title: '🏃 Мира (WOC)', page: 'calendar.html?startYear=ALL&start=WOC' },
                    { title: '🏃 Европы (EOC)', page: 'calendar.html?startYear=ALL&start=EOC' },
                    { title: '⛷️ Мира на лыжах (SKI-WOC)', page: 'calendar.html?startYear=ALL&start=SKI_WOC' },
                    { title: '⛷️ Европы на лыжах (SKI-EOC)', page: 'calendar.html?startYear=ALL&start=SKI_EOC' },
                    { title: '🚵 Мира на велосипедах (WMTBOC)', page: 'calendar.html?startYear=ALL&start=WMTBOC' },
                    { title: '🚵 Европы на велосипедах (EMTBOC)', page: 'calendar.html?startYear=ALL&start=EMTBOC' },
                ]
            },
            {
                title: '🏆 Чемпионаты СССР и России',
                menuItems: [
                    { title: '🥇 Хронология и призёры', page: 'champs' },
                    { title: '🏃 СССР', page: 'calendar.html?startYear=ALL&start=USSR' },
                    { title: '⛷️ СССР на лыжах', page: 'calendar.html?startYear=ALL&start=SKI_USSR' },
                    { title: '🏃 России', page: 'calendar.html?startYear=ALL&start=RUS' },
                    { title: '⛷️ России на лыжах', page: 'calendar.html?startYear=ALL&start=SKI_RUS' },
                    { title: '🚵 России на велосипедах', page: 'calendar.html?startYear=ALL&start=MTBO_RUS' },
                ]
            },
            {
                title: '🧭 Чемпионаты по рогейну',
                menuItems: [
                    { title: '🗓️ Все чемпионаты IRF', page: 'calendar.html?owner=IRF&startYear=ALL' },
                    { title: '🌐 Мира (WRC)', page: 'calendar.html?startYear=ALL&start=WRC' },
                    { title: '🌍 Европы (ERC)', page: 'calendar.html?startYear=ALL&start=ERC' },
                    { title: '🏆 России', page: 'calendar.html?startYear=ALL&start=RRC' },
                ]
            },
            { title: '⛷️ Лыжные гонки', page: 'calendar-ski' },
            { title: '📲️ Android-приложение', page: 'help/calendar_app' },
        ]
    },
    {
        title: 'Разное',
        menuItems: [
            { title: '🗺️ Запросы на рисовку', page: 'sheet-orders.html' },
            {
                title: '🏆 Чемпионат СССР',
                menuItems: [
                    { title: '🗺️ На карте', page: 'all.html?start=USSR' },
                    { title: '📑 Списком', page: 'sheet-all.html?start=USSR' },
                    { title: '🗺️ Плитками', page: 'start.html?start=USSR' },
                    { title: '📃 Документы', page: 'documents.html?start=USSR' },
                ]
            },
            {
                title: '🏆 Чемпионат России',
                menuItems: [
                    { title: '🗺️ На карте', page: 'all.html?start=RUS' },
                    { title: '📑 Списком', page: 'sheet-all.html?start=RUS' },
                    { title: '🗺️ Плитками', page: 'start.html?start=RUS' },
                    { title: '🗓️ В календаре', page: 'calendar.html?startYear=ALL&start=RUS' },
                ]
            },
            {
                title: '🏆 Чемпионат России по рогейну',
                menuItems: [
                    { title: '🗺️ На карте', page: 'all.html?start=RRC' },
                    { title: '📑 Списком', page: 'sheet-all.html?start=RRC' },
                    { title: '🗺️ Плитками', page: 'start.html?start=RRC' },
                    { title: '🗓️ В календаре', page: 'calendar.html?startYear=ALL&start=RRC' },
                ]
            },
            { title: '🗺️ Авторы-составители карт', page: 'authors' },
            { title: '🏆 Соревнования', page: 'sheet-starts' },
            { title: '📊 Соревнования по годам', page: 'starts-stat' },
            { title: '📃 Сканы документов', page: 'documents' },
            { title: '💼 Руководства и правила', page: 'rules' },
            { title: '📖 Книги и статьи', page: 'books' },
            { title: '🧭 Журнал «Азимут»', page: 'azimut' },
            { title: '📰 Газета «Ориентир»', page: 'orientir' },
            { title: '❓ Неопределённые карты', page: 'unknown' },
        ]
    },
    {
        title: 'История',
        menuItems: [
            { title: '📖 Оглавление', page: 'history/index' },
            { title: '🌍 Мир', page: 'history/world-history' },
            { title: '🇪🇺 Европа', page: 'history/europe-history' },
            { title: '🇷🇺 Россия и СССР', page: 'history/russia-history' },
            { title: '🏛️ Москва', page: 'history/moscow-history' },
            { title: '🏙️ Ленинград, Петербург', page: 'history/spb-history' },
            { title: '🌏 Рогейн в мире', page: 'history/rogaine-world-history' },
            { title: '🇷🇺 Рогейн в России', page: 'history/rogaine-russia-history' },
            {
                title: '🏆 Чемпионаты мира и Европы',
                menuItems: [
                    { title: '📖 Оглавление', page: 'history/iof' },
                    { title: '🏃 Чемпионаты мира (WOC)', page: 'history/woc' },
                    { title: '🏃 Чемпионаты Европы (EOC)', page: 'history/eoc' },
                    { title: '⛷️ Чемпионаты мира на лыжах (SKI-WOC)', page: 'history/ski-woc' },
                    { title: '⛷️ Чемпионаты Европы на лыжах (SKI-EOC)', page: 'history/ski-eoc' },
                    { title: '🚵 Чемпионаты мира на велосипедах (WMTBOC)', page: 'history/wmtboc' },
                    { title: '🚵 Чемпионаты Европы на велосипедах (EMTBOC)', page: 'history/emtboc' },
                ]
            },
            {
                title: '🏆 Чемпионаты СССР и России',
                menuItems: [
                    { title: '📖 Оглавление', page: 'history/domestic' },
                    { title: '🥇 Хронология и призёры', page: 'champs' },
                    { title: '🏃 Чемпионат СССР', page: 'history/ussr-foot' },
                    { title: '⛷️ Чемпионат СССР на лыжах', page: 'history/ussr-ski' },
                    { title: '🏃 Чемпионат России', page: 'history/russia-foot' },
                    { title: '⛷️ Чемпионат России на лыжах', page: 'history/russia-ski' },
                    { title: '🚵 Чемпионат России на велосипедах', page: 'history/russia-mtbo' },
                ]
            },
        ]
    },
    {
        title: 'Персонально',
        menuItems: [
            { title: '👩🏻‍🎨 Олеся Мосьпан', page: 'mospan' },
            { title: '🎗️ Константин Токмаков', page: 'tokma' },
            { title: '🎗️ Андрей Волков', page: 'volkov_av' },
        ]
    },
    {
        title: 'О сайте',
        menuItems: [
            { title: '🏠 Главная страница', page: 'index' },
            { title: '📞 Контакты', page: 'help/contacts' },
            { title: '🆕 Новости', page: 'news' },
            { title: 'ℹ️ Справка', page: 'help/help' },
            { title: 'Рекламные баннеры', page: 'integration/banners' },
        ]
    }
];

function convertMenuNewToOld(items) {
    return items.map(item => {
        const { page, menuItems, ...rest } = item;

        const result = { ...rest };

        if (Array.isArray(menuItems)) {
            result.menuItems = convertMenuNewToOld(menuItems);
        } else if (page) {
            result.onClick = () => goPage(page);
        }

        return result;
    });
}

function buildGlobalMenu() {
    L.control.burgerMenu({
        title: 'Главное меню',
        menuItems: convertMenuNewToOld(GLOBAL_MENU_ITEMS),
    }).addTo(map);
}

function buildMenuHtml(items, options = {}) {
    const {
        rootButtonId = 'dropdownMenuButton',
        rootAriaLabelledBy = 'dropdownMenuButton222',
        submenuAriaLabelledBy = 'dropdown-layouts',
        buttonImage = 'images/burger_24.png',
        buttonAlt = 'Меню',
        urlPrefix = ''
    } = options;

    function escapeHtml(value) {
        return String(value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function escapeJsString(value) {
        return String(value)
            .replace(/\\/g, '\\\\')
            .replace(/'/g, "\\'");
    }

    function renderItems(menuItems, level, options) {
        return menuItems.map(item => renderItem(item, level, options)).join('\n');
    }

    function renderItem(item, level, options) {
        const indent = '    '.repeat(level);
        const title = escapeHtml(item.title || '');

        if (Array.isArray(item.menuItems) && item.menuItems.length > 0) {
            return `${indent}<div class="dropdown dropend">
${indent}    <a class="dropdown-item dropdown-toggle" href="#" data-bs-toggle="dropdown"${staticDisplayAttr} aria-haspopup="true" aria-expanded="false">${title}</a>
${indent}    <div class="dropdown-menu" aria-labelledby="${submenuAriaLabelledBy}">
${renderItems(item.menuItems, level + 2, options)}
${indent}    </div>
${indent}</div>`;
        }

        const page = escapeJsString(item.page || '');

        return `${indent}<a class="dropdown-item" href="${options.urlPrefix}${page.includes('.') ? page : page + '.html'}" target="_self">${title}</a>`;
    }


    const hoverClass =
        window.matchMedia('(hover: hover) and (pointer: fine)').matches
            ? ' dropdown-hover-all'
            : '';

    // На узких экранах подменю размещает setupMobileSubmenus(), а не Popper.
    // data-bs-display="static" отключает у Popper запись inline-стилей
    // (applyStyles), иначе он будет затирать наши left/top/width при каждой
    // прокрутке. На десктопе всё остаётся как было.
    const staticDisplayAttr = isNarrowGlobalMenu() ? ' data-bs-display="static"' : '';

    return `<div class="dropdown-button-right d-flex${hoverClass}">
    <div class="dropdown">
        <button class="btn btn-secondary dropdown-toggle btn-light global-menu-button-with-local-indicator" type="button" id="${rootButtonId}" data-bs-toggle="dropdown" aria-haspopup="true" aria-expanded="false">
            <img src="${options.urlPrefix}${escapeHtml(buttonImage)}" alt="${escapeHtml(buttonAlt)}" />
            <span class="global-menu-local-indicator" aria-hidden="true">★</span>
        </button>
        <div class="dropdown-menu" aria-labelledby="${rootAriaLabelledBy}">
${renderItems(items, 3, options)}
        </div>
    </div>
</div>`;
}

function getLocalMenuItemTitleFromRightButton(link) {
    const title = link.getAttribute('title') ||
        (link.querySelector('img') && link.querySelector('img').getAttribute('alt')) ||
        link.textContent ||
        'Открыть';

    // Значок пункта можно задать у кнопки явно: data-menu-icon="🗓️" (нужно,
    // когда у кнопки не картинка, а встроенный SVG, как на event.html).
    if (link.dataset.menuIcon) return `${link.dataset.menuIcon} ${title}`;

    const imgSrc = (link.querySelector('img') && link.querySelector('img').getAttribute('src')) || '';
    if (imgSrc.includes('map_24')) return `🗺️ ${title}`;
    if (imgSrc.includes('search_24')) return `🔍 ${title}`;
    if (imgSrc.includes('ceramics_24')) return `🧩 ${title}`;
    return title;
}

function isHomeRightButton(link) {
    const href = (link.getAttribute('href') || '').replace(/^\.\//, '');
    const title = link.getAttribute('title') || '';
    const imgAlt = (link.querySelector('img') && link.querySelector('img').getAttribute('alt')) || '';

    return href === 'index.html' ||
        href === '/index.html' ||
        title === 'Главная страница' ||
        imgAlt === 'Главная страница';
}

function isVisibleBeforeMobileHiding(link) {
    return getComputedStyle(link).display !== 'none' &&
        getComputedStyle(link).visibility !== 'hidden';
}

function cloneRightButtonAsMenuItem(link) {
    const item = document.createElement('a');
    item.className = 'dropdown-item local-menu-item';
    item.href = link.getAttribute('href') || link.href || '#';
    item.target = link.getAttribute('target') || '_self';
    item.textContent = getLocalMenuItemTitleFromRightButton(link);

    const onclick = link.getAttribute('onclick');
    if (onclick) {
        item.setAttribute('onclick', onclick);
    }

    return item;
}

function addLocalRightButtonsToGlobalMenuOnMobile() {
    if (!isMobile) {
        return;
    }

    const rootMenu = document.querySelector('.dropdown-button-right > .dropdown > .dropdown-menu');
    if (!rootMenu || rootMenu.dataset.localButtonsAdded === 'true') {
        return;
    }

    const localLinks = Array.from(document.querySelectorAll('.stat-map-link-right'))
        .filter(link => !isHomeRightButton(link))
        .filter(link => !link.hasAttribute('data-in-global-menu'))
        .filter(isVisibleBeforeMobileHiding);

    if (localLinks.length === 0) {
        return;
    }

    // Пункты этой страницы - в самое начало меню, перед «Регионами»,
    // и отделены от общих пунктов чертой.
    const insertBefore = rootMenu.firstChild;
    localLinks.forEach(link => {
        const menuItem = cloneRightButtonAsMenuItem(link);
        rootMenu.insertBefore(menuItem, insertBefore);
        rootMenu.insertBefore(document.createTextNode('\n'), insertBefore);
    });
    const divider = document.createElement('hr');
    divider.className = 'dropdown-divider';
    rootMenu.insertBefore(divider, insertBefore);

    const menuButtonWrapper = rootMenu.closest('.dropdown-button-right');
    if (menuButtonWrapper) {
        menuButtonWrapper.classList.add('global-menu-has-local-items');
        menuButtonWrapper.setAttribute('title', 'В меню добавлены пункты этой страницы');
    }

    rootMenu.dataset.localButtonsAdded = 'true';
}

function hideRightButtonsOnMobile() {
    if (!isMobile) {
        return;
    }

    document.querySelectorAll('.stat-map-link-right').forEach(link => {
        link.classList.add('stat-map-link-right-mobile-hidden');
        link.setAttribute('aria-hidden', 'true');
        link.tabIndex = -1;
    });
}

/* ============================================================= */
/* Размещение подменю глобального меню на узких экранах.

   Кнопка меню стоит у правого края, поэтому корневой список прижат к
   правому краю экрана (css/theme.css, блок [17]). Подменю раскрывается
   влево — там свободно; но у третьего-четвёртого уровня места слева уже
   не остаётся, и такое подменю раскрывается «гармошкой» внутрь списка.

   Выбор нельзя сделать в CSS: нужно измерить, сколько места слева от
   родительского списка. Поэтому JS вешает на .dropdown.dropend один из
   двух классов, а всю отрисовку делает CSS.                          */

const GLOBAL_MENU_MOBILE = {
    breakpoint: 900,     // px: ниже этой ширины действуют мобильные правила
    flyoutWidth: 260,    // px: ширина всплывающей панели, от места не зависит
    minFlyoutWidth: 150, // px: если и столько не помещается на экране — гармошка
    edgeGap: 6,          // px: отступ от краёв экрана
    overlap: 2           // px: подменю чуть наезжает на родителя, как в hover-меню
};

function isNarrowGlobalMenu() {
    return window.matchMedia(`(max-width: ${GLOBAL_MENU_MOBILE.breakpoint}px)`).matches;
}

function getGlobalMenuRoot() {
    return document.querySelector('.dropdown-button-right > .dropdown > .dropdown-menu');
}

/* Координаты пишем с priority = 'important'.

   Базовое (оно же аварийное) правило гармошки в theme.css задаёт
   left/top: auto !important — иначе его перебивали бы inline-стили Popper.
   Обычный inline-стиль против !important из таблицы стилей проигрывает,
   и панель вставала бы в позицию гармошки. Inline + important выигрывает
   у всех, поэтому ставим и снимаем свойства только так.                */
function setSubmenuStyle(submenu, property, value) {
    if (value === null) {
        submenu.style.removeProperty(property);
    } else {
        submenu.style.setProperty(property, value, 'important');
    }
}

function resetSubmenuPlacement(submenuBox, submenu) {
    submenuBox.classList.remove('gm-submenu-flyout', 'gm-submenu-flyout-right');
    ['left', 'top', 'width', 'max-height'].forEach(property => setSubmenuStyle(submenu, property, null));
}

function placeSubmenu(submenuBox, toggle, submenu) {
    const parentMenu = submenuBox.parentElement.closest('.dropdown-menu');
    if (!parentMenu) {
        return;
    }

    const cfg = GLOBAL_MENU_MOBILE;
    const parentRect = parentMenu.getBoundingClientRect();
    const available = window.innerWidth - 2 * cfg.edgeGap;

    // Гармошка осталась только для совсем узких экранов: на всех остальных
    // панель всегда влезает, потому что её ширина фиксирована и от свободного
    // места не зависит.
    if (available < cfg.minFlyoutWidth) {
        resetSubmenuPlacement(submenuBox, submenu);
        return;
    }

    // Уходим в ту сторону, где просторнее, — так наложение будет меньше.
    // У подменю первого уровня справа ничего нет (корневой список прижат к
    // правому краю), поэтому оно всегда раскрывается влево.
    const freeLeft = parentRect.left - cfg.edgeGap;
    const freeRight = window.innerWidth - parentRect.right - cfg.edgeGap;
    const toRight = freeRight > freeLeft;

    submenuBox.classList.add('gm-submenu-flyout');
    submenuBox.classList.toggle('gm-submenu-flyout-right', toRight);

    // Ширину не подгоняем под остаток места: узкая панель разносит названия
    // вроде «Чемпионат России по рогейну» на три строки. Вместо этого панель
    // упирается в край экрана и наезжает на родительский список — так читается
    // лучше, а родитель всё равно виден полоской сбоку.
    const width = Math.min(cfg.flyoutWidth, available);
    const wanted = toRight
        ? parentRect.right - cfg.overlap
        : parentRect.left + cfg.overlap - width;
    const left = Math.max(cfg.edgeGap, Math.min(wanted, window.innerWidth - cfg.edgeGap - width));

    setSubmenuStyle(submenu, 'width', `${width}px`);
    setSubmenuStyle(submenu, 'left', `${left}px`);
    setSubmenuStyle(submenu, 'max-height', `${window.innerHeight - 2 * cfg.edgeGap}px`);

    // Высоту читаем только после установки ширины: от неё зависят переносы строк.
    const toggleTop = toggle.getBoundingClientRect().top;
    const maxTop = window.innerHeight - cfg.edgeGap - submenu.offsetHeight;
    setSubmenuStyle(submenu, 'top', `${Math.max(cfg.edgeGap, Math.min(toggleTop - cfg.edgeGap, maxTop))}px`);
}

function forEachOpenFlyoutSubmenu(callback) {
    const root = getGlobalMenuRoot();
    if (!root) {
        return;
    }

    root.querySelectorAll('.dropdown.dropend.gm-submenu-flyout').forEach(submenuBox => {
        const toggle = submenuBox.querySelector(':scope > .dropdown-toggle');
        const submenu = submenuBox.querySelector(':scope > .dropdown-menu');
        if (toggle && submenu && submenu.classList.contains('show')) {
            callback(submenuBox, toggle, submenu);
        }
    });
}

function setupMobileSubmenus() {
    if (!isNarrowGlobalMenu()) {
        return;
    }

    const root = getGlobalMenuRoot();
    if (!root) {
        return;
    }

    root.querySelectorAll('.dropdown.dropend').forEach(submenuBox => {
        const toggle = submenuBox.querySelector(':scope > .dropdown-toggle');
        const submenu = submenuBox.querySelector(':scope > .dropdown-menu');
        if (!toggle || !submenu) {
            return;
        }

        // shown, а не show: к этому моменту подменю уже отображено и его можно
        // измерить. Обработчик Bootstrap вызывает синхронно, до отрисовки кадра,
        // поэтому промежуточного положения на экране не видно.
        toggle.addEventListener('shown.bs.dropdown', () => placeSubmenu(submenuBox, toggle, submenu));
        toggle.addEventListener('hidden.bs.dropdown', () => resetSubmenuPlacement(submenuBox, submenu));
    });

    // Всплывающее подменю — position: fixed, само за прокруткой корневого
    // списка оно не поедет, поэтому пересчитываем координаты.
    const reposition = () => forEachOpenFlyoutSubmenu(placeSubmenu);
    root.addEventListener('scroll', reposition, { passive: true });
    window.addEventListener('resize', reposition);
    window.addEventListener('orientationchange', reposition);
}

function setupResponsiveRightButtons() {
    addLocalRightButtonsToGlobalMenuOnMobile();
    hideRightButtonsOnMobile();
    setupMobileSubmenus();
}

function runAfterDomReady(callback) {
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', callback);
    } else {
        callback();
    }
}

// Кнопка поиска по каталогу в шапке — перед меню, на всех страницах, кроме самой search.html.
// На телефоне кнопки шапки прячутся (hideRightButtonsOnMobile) — поиск остаётся пунктом меню.
function buildSearchButtonHtml(urlPrefix) {
    if (/\/search\.html$/.test(location.pathname)) {
        return '';
    }
    // Значок — лупа (SVG цветом текста темы), не images/search_24.png: та картинка уже значит
    // поиск по документам и поиск в календаре. На телефоне в меню кнопку не копируем:
    // там уже есть пункт «Поиск по каталогу» (data-in-global-menu).
    return `<a href="${urlPrefix}search.html" target="_self" class="stat-map-link stat-map-link-right" title="Поиск по каталогу" data-in-global-menu>` +
        `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" ` +
        `aria-hidden="true" style="color: var(--o-text)"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg></a>\n`;
}

function writeGlobalMenuHtml(urlPrefix = '') {
    document.currentScript.insertAdjacentHTML('beforebegin',
        buildSearchButtonHtml(urlPrefix) + buildMenuHtml(GLOBAL_MENU_ITEMS, {urlPrefix: urlPrefix}));
    runAfterDomReady(setupResponsiveRightButtons);
}

function goPage(page) {
    location.href = page.includes('.') ? page : page + '.html';
    return false;
}
