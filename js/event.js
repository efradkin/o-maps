/*
 * Страница одного события календаря: event.html?id=EVENT_ID.
 *
 * Событие ищется во всех календарях сайта (СПб, общий, «прочие», Москва,
 * Самара, лыжи) — массивы перечислены в eventSources в event.html. Календарь,
 * в котором нашлось событие, задаёт:
 *   - ссылку «В календаре» в шапке;
 *   - страницу карты по умолчанию (spb / moscow / samara / tracks / all);
 *   - соседей: «В те же и соседние дни» и «Раньше / позже в календаре».
 * К СПб страница не привязана: для события из московского календаря всё
 * ведёт в московский календарь и на moscow.html и т.д.
 *
 * Показывается то же, что в карточке календаря, но крупно и с подписями:
 *   шапка — логотип (как на map.html), дата, место, вид и формат, серия, статус
 *           (через N дней / идёт / состоялось / отменено), срок приёма
 *           заявок (endReg) с бейджем «осталось …», кнопки действий
 *           (регистрация, сайт, в свой календарь .ics, «мой старт», поделиться);
 *   «Результаты и материалы», «Подробности», «Программа» (многодневка: поле
 *   parent), «Карты» (превью), «Место» (мини-карта с картами события и
 *   отметкой), «Документы», «Серия по годам», «В те же и соседние дни»,
 *   соседние события календаря.
 *
 * Данные не «чинятся»: странные записи (дубли id и т.п.) выводятся в консоль.
 * Оформление - штатное: секции help-body, строки «Подпись: значение» как на
 * start-details, sheet-icon, help-figure/news-figure и классы Bootstrap
 * (бейджи, кнопки, сетка). Своих стилей у страницы почти нет (см. event.html).
 * Весь код - в замыкании: main.js объявляет глобальные map, marker1 и прочие.
 */
(function () {
    'use strict';

    const EVENT_ID = urlParams.get('id');

    // Календари сайта - SITE_CALENDARS в utils.js.
    // Общие (международные и всероссийские) старты - на общую карту.
    const SOURCE_MAP_PAGE = { commonEvents: 'all.html', iofEvents: 'all.html', fsorEvents: 'all.html', irfEvents: 'all.html' };

    const NOT_SERIES = ['OTHER', 'REPORT'];
    const MONTHS_GEN = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня',
        'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря'];
    const WEEK_DAYS = ['вс', 'пн', 'вт', 'ср', 'чт', 'пт', 'сб'];
    const DAY_MS = 24 * 60 * 60 * 1000;

    // --- мелочи ---------------------------------------------------------------

    // 'YYYY-MM-DD' -> локальная полночь (new Date('YYYY-MM-DD') даёт UTC и
    // западнее Гринвича съезжает на день назад).
    function parseDay(s) {
        const [y, m, d] = String(s).substring(0, 10).split('-').map(Number);
        return new Date(y, m - 1, d);
    }

    function today() {
        const now = new Date();
        return new Date(now.getFullYear(), now.getMonth(), now.getDate());
    }

    // У записи только с годом (year без date) вместо даты - год.
    function shortDate(evt, withYear) {
        if (!evt.date) return String(evt.year ?? '');
        const d = parseDay(evt.date);
        const mon = dt => MONTHS_GEN[dt.getMonth()].substring(0, 3);
        let s = d.getDate() + ' ' + mon(d);
        if (evt.endDate && evt.endDate !== evt.date) {
            const e = parseDay(evt.endDate);
            s = (e.getMonth() === d.getMonth() && e.getFullYear() === d.getFullYear())
                ? d.getDate() + '–' + e.getDate() + ' ' + mon(e)
                : s + ' – ' + e.getDate() + ' ' + mon(e);
        }
        if (withYear) s += ' ' + d.getFullYear();
        return s;
    }

    function fullDateText(evt) {
        if (!evt.date) return String(evt.year ?? '');
        const d = parseDay(evt.date);
        let s = d.getDate() + ' ' + MONTHS_GEN[d.getMonth()];
        if (evt.endDate && evt.endDate !== evt.date) {
            const e = parseDay(evt.endDate);
            s = (e.getMonth() === d.getMonth() && e.getFullYear() === d.getFullYear())
                ? d.getDate() + '–' + e.getDate() + ' ' + MONTHS_GEN[e.getMonth()]
                : s + (e.getFullYear() !== d.getFullYear() ? ' ' + d.getFullYear() : '') +
                    ' – ' + e.getDate() + ' ' + MONTHS_GEN[e.getMonth()];
            return s + ' ' + e.getFullYear();
        }
        return s + ' ' + d.getFullYear();
    }

    // Значок-логотип события перед названием - как в календаре (buildEventStart).
    function eventLogoIcon(e) {
        const logos = logoList(e);
        return logos.length ? `<img src="./logo/${htmlEscape(logos[0])}" alt="Лого" class="sheet-icon"> ` : '';
    }

    function absUrl(path) {
        return new URL(path, location.href).href;
    }


    // --- поиск события и его календаря -------------------------------------------

    function findEventEntry(id) {
        const found = [];
        for (const [source, list] of Object.entries(eventSources)) {
            for (const e of list) {
                if (e.id === id) found.push({ evt: e, source: source });
            }
        }
        if (found.length > 1) {
            console.warn('event.html: id ' + id + ' встречается в календарях несколько раз: ' +
                found.map(f => f.source).join(', ') + '. Показана первая запись.');
        }
        return found[0];
    }

    function calendarFor(source) {
        return SITE_CALENDARS.find(c => c.sources.includes(source)) ?? SITE_CALENDARS[0];
    }

    // События календаря без дублей id (первое вхождение - как findEvent()).
    function calendarEvents(calendar) {
        const ids = new Set();
        const result = [];
        for (const source of calendar.sources) {
            for (const e of (eventSources[source] ?? [])) {
                if (e.id && ids.has(e.id)) continue;
                if (e.id) ids.add(e.id);
                result.push(e);
            }
        }
        return result;
    }

    function uniqueById(events) {
        const ids = new Set();
        return events.filter(e => {
            if (!e.id || ids.has(e.id)) return false;
            ids.add(e.id);
            return true;
        });
    }

    function compareEvents(a, b) {
        const c = String(eventSortDate(a)).localeCompare(String(eventSortDate(b))) || (a.date ? 1 : 0) - (b.date ? 1 : 0);
        return c !== 0 ? c : String(a.id).localeCompare(String(b.id));
    }

    function calendarLink(calendar, source, evt) {
        let href = calendar.page;
        if (calendar.years) {
            const year = parseDay(eventSortDate(evt)).getFullYear();
            // До 2004 года (eventsEarly и ранние чемпионаты IOF) — страница «Ранние».
            const y = source === 'eventsEarly' || year < 2004 ? 'EARLY' : String(year);
            href += '?startYear=' + y;
        }
        return href;
    }

    // Страница карты O-Maps для карты m (или страница календаря по умолчанию).
    function mapPageFor(m, fallback) {
        if (m) {
            const st = Array.isArray(m.start) ? m.start[0] : m.start;
            const page = m.page ?? (st && starts[st]?.page);
            if (page) return page + '.html';
        }
        return fallback;
    }

    // --- вид спорта ---------------------------------------------------------------

    function eventKind(evt) {
        const type = getEventType(evt);
        if (type.includes('WATER')) return 'water';
        if (isEventLikeRogaine(evt) || type.includes('TOURISM')) return 'rogaine';
        if (type.includes('SKI') || type.includes('SK_RACE')) return 'ski';
        if (type.includes('ORIENT') || type.includes('INDOOR')) return 'orient';
        return 'other';
    }

    // --- статус по датам ------------------------------------------------------------

    function timeStatus(evt) {
        const start = parseDay(eventSortDate(evt));
        const end = parseDay(evt.endDate ?? eventSortDate(evt));
        const now = today();
        if (evt.cancelled) return { text: 'Отменено', cls: 'bg-danger', past: end < now };
        if (now >= start && now <= end) {
            return { text: start.getTime() === end.getTime() ? 'Сегодня' : 'Идёт сейчас', cls: 'bg-danger', past: false, now: true };
        }
        if (start > now) {
            const days = Math.round((start - now) / DAY_MS);
            const text = days === 1 ? 'Завтра' : 'Через ' + days + ' ' + pluralRu(days, 'день', 'дня', 'дней');
            return { text: text, cls: 'bg-success', past: false };
        }
        const years = Math.floor((now - end) / (365.25 * DAY_MS));
        const text = years >= 1 ? 'Состоялось ' + years + ' ' + pluralRu(years, 'год', 'года', 'лет') + ' назад' : 'Состоялось';
        return { text: text, cls: 'bg-secondary', past: true };
    }

    // --- «мои старты» (тот же ключ localStorage, что у календаря) ----------------------

    function readMyEvents() {
        try {
            const s = localStorage.getItem('myEvents');
            return s ? s.split(',').filter(Boolean) : [];
        } catch (e) {
            return [];
        }
    }

    function toggleMyEvent(id) {
        const list = readMyEvents();
        const i = list.indexOf(id);
        if (i >= 0) list.splice(i, 1); else list.push(id);
        try { localStorage.setItem('myEvents', list.join(',')); } catch (e) { /* приватный режим */ }
        return i < 0;
    }

    // --- экспорт в календарь (.ics) ------------------------------------------------------

    function icsText(value) {
        return String(value).replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n');
    }

    // Строки длиннее 75 байт переносятся (RFC 5545), не разрывая символы UTF-8.
    function icsFold(line) {
        const enc = new TextEncoder();
        let out = '', cur = '', limit = 75;
        for (const ch of line) {
            if (enc.encode(cur + ch).length > limit) {
                out += cur + '\r\n ';
                cur = ch;
                limit = 74;
            } else {
                cur += ch;
            }
        }
        return out + cur;
    }

    function icsDate(d) {
        return d.getFullYear() + String(d.getMonth() + 1).padStart(2, '0') + String(d.getDate()).padStart(2, '0');
    }

    function buildIcs(evt, pageUrl) {
        const start = parseDay(evt.date);
        const end = new Date(parseDay(evt.endDate ?? evt.date).getTime() + DAY_MS); // DTEND не включается
        const stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+/, '');
        const description = [stripTags(evt.fmt ?? ''), stripTags(getEventInfoText(evt)), pageUrl].filter(Boolean).join('\n');
        const lines = [
            'BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//O-Maps//event//RU', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
            'BEGIN:VEVENT',
            'UID:' + evt.id + '@o-maps.spb.ru',
            'DTSTAMP:' + stamp,
            'DTSTART;VALUE=DATE:' + icsDate(start),
            'DTEND;VALUE=DATE:' + icsDate(end),
            'SUMMARY:' + icsText(stripTags(evt.name)),
        ];
        const place = getEventPlace(evt);
        if (place) lines.push('LOCATION:' + icsText(stripTags(place)));
        if (evt.coord) lines.push('GEO:' + evt.coord[0] + ';' + evt.coord[1]);
        lines.push('URL:' + pageUrl, 'DESCRIPTION:' + icsText(description));
        if (evt.cancelled) lines.push('STATUS:CANCELLED');
        lines.push('END:VEVENT', 'END:VCALENDAR');
        return lines.map(icsFold).join('\r\n') + '\r\n';
    }

    function downloadIcs(evt) {
        const blob = new Blob([buildIcs(evt, absUrl(eventPageUrl(evt)))], { type: 'text/calendar;charset=utf-8' });
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = evt.id + '.ics';
        document.body.appendChild(a);
        a.click();
        setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
    }

    // --- шапка ------------------------------------------------------------------------------

    function buildPlaceLinks(evt, calendar, defaultMapPage) {
        const links = [];
        for (const name of asList(evt.map)) {
            const m = getMapForName(name);
            const page = mapPageFor(m, defaultMapPage);
            links.push(`<a href="${page}?calendar&map=${encodeURIComponent(name)}" title="Карта на O-Maps">🗺️</a>`);
        }
        if (evt.coord) {
            links.push(`<a href="${defaultMapPage}?x=${evt.coord[0]}&y=${evt.coord[1]}&calendar" title="Место на O-Maps">🌐</a>`);
        }
        if (evt.track) {
            links.push(`<a href="${getEventTrackUrl(evt)}" title="Трек на O-Maps">🚸</a>`);
            links.push(`<a href="${trackInfoUrl(asList(evt.track)[0])}" title="Маршрут и все старты на нём">🔗</a>`);
        }
        return links.join(' ');
    }

    function seriesCodes(evt) {
        return asList(evt.start).filter(code => starts[code] && !NOT_SERIES.includes(code));
    }

    function seriesLabel(code) {
        const s = starts[code];
        return stripTags(s.name ?? s.short ?? code);
    }

    // Бейдж Bootstrap (bootstrap.min.css уже подключён на всех страницах).
    function badge(text, cls) {
        return ` <span class="badge ${cls}">${text}</span>`;
    }

    function dateLine(evt) {
        if (!evt.date) return fullDateText(evt);   // только год
        const d = parseDay(evt.date);
        let week = WEEK_DAYS[d.getDay()];
        if (evt.endDate && evt.endDate !== evt.date) week += ' – ' + WEEK_DAYS[parseDay(evt.endDate).getDay()];
        return fullDateText(evt) + ', ' + week;
    }

    // «до 2 октября 2026, 12:00 (МСК)» + бейдж: сколько осталось / закрыт.
    function endRegHtml(st) {
        const date = st.day + ' ' + MONTHS_GEN[st.month] + ' ' + st.year;
        const when = st.time ? date + ', ' + st.time + ' (МСК)' : date + ' включительно';
        if (st.level === 'closed') {
            return 'закончился ' + when + badge('Заявка закрыта', 'bg-secondary');
        }
        const cls = st.level === 'urgent' ? 'bg-danger end-reg-urgent'
            : st.level === 'soon' ? 'bg-warning text-dark' : 'bg-light text-dark border';
        const icon = st.level === 'urgent' ? '🔥 ' : st.level === 'soon' ? '⏳ ' : '';
        return 'до ' + when + badge(icon + endRegLeftText(st.left), cls + ' end-reg');
    }

    // Шапка - как на map.html: логотип слева (col-md-3), сведения справа.
    function buildHero(evt, ctx) {
        const logos = logoList(evt);

        let head = `🗓️ ${dateLine(evt)}` + badge(ctx.status.text, ctx.status.cls);
        if (isMajor(evt)) head += badge('Важный старт', 'bg-warning text-dark');
        if (evt.price === -1) head += badge('Закрытое мероприятие', 'bg-light text-dark border');
        if (evt.price === 1) head += badge('💰 Платное участие', 'bg-light text-dark border');
        else if (evt.price === 0) head += badge('🆓 Бесплатное участие', 'bg-light text-dark border');
        if (evt.russialoppet) head += badge('Russialoppet', 'bg-light text-dark border');
        let html = `<h3>${head}</h3>`;

        const place = getEventPlace(evt);
        if (place || evt.map || evt.coord || evt.track) {
            html += infoRow('Место', (place ? htmlEscape(place) : 'не указано') + ' ' + buildPlaceLinks(evt, ctx.calendar, ctx.mapPage));
        }
        let sport = buildEventType(evt, false);
        // многострочный формат (лыжи: по строке на дистанцию) - здесь первая
        // строка, целиком - в «Подробностях»
        if (evt.fmt) {
            const fmt = String(evt.fmt).split(/<br\s*\/?>/i)[0];
            sport = sport ? sport + ' (' + fmt + ')' : fmt;
        }
        html += infoRow('Вид', sport);
        html += infoRow('Серия', seriesCodes(evt).map(code =>
            `<a href="start-details.html?start=${encodeURIComponent(code)}">${htmlEscape(seriesLabel(code))}</a>`).join(', '));
        if (ctx.parent) {
            html += infoRow('Часть события', buildEventPageTitle(ctx.parent));
        }

        // Окончание приёма заявок (поле endReg): срок и бейдж «осталось …»,
        // цвет бейджа - как в календаре (buildEventEndReg в utils.js).
        const endReg = getEventRegLinks(evt).length && !ctx.status.past ? endRegState(evt) : null;
        if (endReg) html += infoRow('Приём заявок', endRegHtml(endReg));

        // Действия - кнопки Bootstrap. Регистрация - главная, пока событие не
        // прошло и приём заявок не закончился.
        const actions = [];
        const btn = (d, cls) => linkChipHtml(d, 'btn btn-sm ' + cls + ' me-2 mb-2');
        const regLinks = getEventRegLinks(evt);
        if (regLinks.length && !ctx.status.past && !evt.cancelled) {
            const regCls = endReg?.level === 'closed' ? 'btn-outline-secondary' : 'btn-success';
            regLinks.forEach(r => {
                const d = describeLinkItem(r, 'reg');
                d.title = d.label;
                d.label = regLinks.length > 1 ? 'Регистрация: ' + d.label : 'Регистрация';
                actions.push(btn(d, regCls));
            });
        }
        // Сайты: сначала ссылки родительского события (parent), затем ссылки
        // самого события, без повторов. Иконка - по сервису ссылки (SERVICES в utils.js).
        const site = [];
        const addSite = (href, owner) => {
            if (href && !site.some(s => s.href === href)) site.push({ href, owner });
        };
        if (ctx.parent) asList(ctx.parent.link).forEach(l => addSite(l, ctx.parent));
        asList(evt.link).forEach(l => addSite(l, null));
        site.forEach((s, i) => {
            const service = findLinkService(s.href);
            const title = [service?.label, s.owner ? 'сайт события «' + stripTags(s.owner.name) + '»' : null]
                .filter(Boolean).join(' — ');
            actions.push(btn({
                href: s.href,
                label: site.length > 1 ? 'Сайт ' + (i + 1) : 'Сайт соревнования',
                img: linkSiteImg(s.href, 'images/external-link.png'),
                title: title || undefined
            }, 'btn-outline-secondary'));
        });
        const seriesSite = seriesCodes(evt).map(code => starts[code].link).filter(Boolean)[0];
        if (!site.length && seriesSite) {
            actions.push(btn({ href: seriesSite, label: 'Сайт серии', img: linkSiteImg(seriesSite, 'images/external-link.png') }, 'btn-outline-secondary'));
        } else if (!site.length && evt.o_site) {
            actions.push(btn({ href: O_SITE_ADDRESS_PREFIX + evt.o_site, label: 'Страница на O-Site', img: 'images/o-site.gif' }, 'btn-outline-secondary'));
        }
        const button = (id, text, extra) => `<button type="button" class="btn btn-sm btn-outline-secondary me-2 mb-2" id="${id}"${extra ?? ''}>${text}</button>`;
        if (!ctx.status.past && !evt.cancelled) actions.push(button('ev_ics', '📅 В свой календарь'));
        const isMy = readMyEvents().includes(evt.id);
        actions.push(button('ev_my', isMy ? '★ Мой старт' : '☆ Мой старт',
            ` aria-pressed="${isMy}" title="Отметка видна в календаре (фильтр «мои»)"`));
        actions.push(button('ev_share', '<img src="images/share.png" alt="" class="sheet-icon"> Поделиться'));
        html += `<div class="mt-3">${actions.join('')}</div>`;

        const hero = document.getElementById('event_hero');
        const logoHtml = logos.length > 1
            ? buildLogoCarousel(logos.map(l => 'logo/' + htmlEscape(l)), 'page-logo-carousel', 'd-block mw-100', 'd-inline-block')
            : `<img src="./logo/${htmlEscape(logos[0])}" alt="Логотип" class="mw-100">`;
        hero.innerHTML = logos.length > 0
            ? `<div class="row"><div class="col-md-3 mb-3">${logoHtml}</div><div class="col-md-9">${html}</div></div>`
            : html;
    }

    function bindHeroActions(evt) {
        document.getElementById('ev_ics')?.addEventListener('click', () => downloadIcs(evt));

        const my = document.getElementById('ev_my');
        my?.addEventListener('click', () => {
            const on = toggleMyEvent(evt.id);
            my.setAttribute('aria-pressed', String(on));
            my.textContent = on ? '★ Мой старт' : '☆ Мой старт';
        });

        const share = document.getElementById('ev_share');
        share?.addEventListener('click', async () => {
            const url = absUrl(eventPageUrl(evt));
            const title = stripTags(evt.name) + ', ' + fullDateText(evt);
            if (navigator.share && isMobile) {
                try { await navigator.share({ title: title, url: url }); } catch (e) { /* отменено */ }
                return;
            }
            try {
                await navigator.clipboard.writeText(url);
                const html = share.innerHTML;
                share.textContent = '✓ Ссылка скопирована';
                setTimeout(() => { share.innerHTML = html; }, 2000);
            } catch (e) {
                prompt('Ссылка на событие:', url);
            }
        });
    }

    // --- секции ---------------------------------------------------------------------

    // Число участников (поля starters / finishers): по строке на старт. У общей
    // записи многодневки без своих чисел - числа её записей дней (поле parent).
    function buildParticipantsHtml(evt, ctx) {
        if (hasEventParticipants(evt)) return buildEventParticipantsDetails(evt);
        const stages = ctx.all.filter(e => e.parent && e.parent === evt.id && hasEventParticipants(e)).sort(compareEvents);
        if (!stages.length) return '';
        const items = [];
        for (const st of stages) {
            for (const r of eventParticipantsRows(st)) {
                const label = htmlEscape(participantsKeyLabel(r.key ?? r.date) || stripTags(st.name));
                items.push(`<li><a href="${eventPageUrl(st)}" target="_self">${label}</a> — ${describeParticipants(r)}${buildResultsPageLink(st)}</li>`);
            }
        }
        return '<span class="text-muted">по записям дней</span><ul class="ev-participants-list">' + items.join('') + '</ul>';
    }

    function buildResultsSection(evt, ctx) {
        const page = eventResultsPageUrl(evt);
        let html = infoRow('Протоколы на O-Maps', page
            ? linkChipHtml({ href: page, label: 'смотреть сплиты и результаты', img: 'images/o-maps-r.gif' }) : '');
        html += infoRow('Результаты', linkChipsHtml(getEventResultLinks(evt), 'res'));
        html += infoRow('Сплиты', linkChipsHtml(evt.split, 'split'));
        html += infoRow('Участники', buildParticipantsHtml(evt, ctx));
        const live = getEventOrgeoLiveLinks(evt);
        html += infoRow('Live-трансляция', live.map((u, i) =>
            linkChipHtml({ href: u, label: 'Orgeo Live' + (live.length > 1 ? ' ' + (i + 1) : ''), img: 'images/orgeo_live.webp' })).join(', '));
        if (evt.reskeep) {
            const urls = asList(evt.reskeep).map(r => 'https://reskeep.ru/event/get?id=' + r);
            html += infoRow('Анализ сплитов', urls.map((u, i) =>
                linkChipHtml({ href: u, label: 'Reskeep' + (urls.length > 1 ? ' ' + (i + 1) : ''), img: 'images/r-k.gif' })).join(', '));
        }
        const gps = getGPS(evt);
        if (hasGpsValue(gps)) {
            const iconLink = (url, label) => {
                const safeLabel = htmlEscape(label);
                const broken = isBrokenLink(url);
                const brokenClass = broken ? ' class="om-broken-link om-broken-link-icon"' : '';
                const title = broken ? `${safeLabel} — Ссылка не найдена при последней проверке` : safeLabel;
                const rel = isNoReferrerUrl(url) ? 'noopener noreferrer' : 'noopener';
                return `<a${brokenClass} href="${htmlEscape(url)}" target="_blank" rel="${rel}" title="${title}" aria-label="${safeLabel}"><img src="images/${htmlEscape(gpsIcon(url, 'o-gps.gif'))}" alt="" class="sheet-icon"></a>`;
            };
            let items;
            if (Array.isArray(gps)) {
                items = gps.map((url, i) => iconLink(url, 'GPS-трансляция' + (gps.length > 1 ? ' ' + (i + 1) : '')));
            } else if (isObject(gps)) {
                items = Object.entries(gps).map(([label, url]) => isGpsArrayLabel(label)
                    ? iconLink(url, label)
                    : linkChipHtml({ href: url, label: label, img: 'images/' + gpsIcon(url, 'o-gps.gif') }));
            } else {
                items = [linkChipHtml({ href: gps, label: 'смотреть трансляцию', img: 'images/' + gpsIcon(gps, 'o-gps.gif') })];
            }
            html += infoRow('GPS-трансляция', items.join(', '));
        }
        html += infoRow('Фото', buildFotoStripHtml(evt) + linkChipsHtml(evt.photo, 'photo'));
        html += infoRow('Видео', linkChipsHtml(evt.video, 'video'));
        html += infoRow('Карты с дистанциями', linkChipsHtml(evt.publish, 'photo'));
        if (HAS_ME_PARAM && (evt.me || evt.strava)) {
            const strava = asList(evt.strava).map(s => 'https://www.strava.com/activities/' + s);
            html += infoRow('Моё участие', (evt.me ? htmlEscape(evt.me) + ' ' : '') + linkChipsHtml(strava));
        }
        return infoSection('ev_results', 'Результаты и материалы', html);
    }

    // Организаторы: у владельца выводится title, а если его нет - name.
    // Владелец - поле owner события, иначе владелец его старта (getOwner).
    function buildOwnersHtml(evt) {
        const codes = asList(getOwners(evt));
        const known = codes.filter(code => owners[code]);
        const unknown = codes.filter(code => !owners[code]);
        if (unknown.length) {
            console.warn('event.html: у события ' + evt.id + ' неизвестные владельцы: ' + unknown.join(', '));
        }
        const item = code => {
            const o = owners[code];
            const logo = o.logo ? `<img src="./logo/${htmlEscape(o.logo)}" alt="" class="sheet-icon"> ` : '';
            return logo + (o.title ?? o.name);
        };
        if (known.length === 0) return '';
        if (known.length === 1) return item(known[0]);
        return '<ol>' + known.map(code => `<li>${item(code)}</li>`).join('') + '</ol>';
    }

    // Призёры (поле prizers) таблицей и источники сведений о них (поле source).
    // null - место неизвестно, '-' - места нет (например, после дележа),
    // массив имён - место поделили.
    function buildPrizersSection(evt) {
        const list = asList(evt.prizers);
        const several = list.length > 1;
        const discipline = p => [p.fmt && capitalize(p.fmt), several && p.date && p.date.slice(5).split('-').reverse().join('.')].filter(Boolean).join(', ');
        const place = x => x === '-' ? '—'
            : x == null ? '<span class="text-muted">неизвестно</span>' : asList(x).map(htmlEscape).join('<br>');
        const rows = list.flatMap(p => [['М', p.M], ['Ж', p.W], ['МЖ', p.MW]].filter(([, places]) => places)
            .map(([label, places], i) => (i === 0 && discipline(p) ? `<tr><th colspan="4">${htmlEscape(discipline(p))}</th></tr>` : '')
                + `<tr><td>${label}</td>${[0, 1, 2].map(n => `<td>${place(places[n])}</td>`).join('')}</tr>`)).join('');
        let html = rows ? '<div class="table-responsive"><table class="table table-sm"><thead><tr><th></th><th>1-е место</th>'
            + `<th>2-е место</th><th>3-е место</th></tr></thead><tbody>${rows}</tbody></table></div>` : '';
        html += list.filter(p => p.note).map(p =>
            `<p class="small">${htmlEscape((several && p.fmt ? capitalize(p.fmt) + ' — ' : '') + p.note)}</p>`).join('');
        const sources = asList(evt.source).map(s => {
            const src = typeof s === 'string' ? { url: s } : s;
            const label = src.name ?? describeLinkItem(src.url).label;
            // В поле for группа записана как в prizers: M, W, MW.
            const part = asList(src.for).map(f => f.replace(/(^| )MW$/, '$1МЖ').replace(/(^| )M$/, '$1М').replace(/(^| )W$/, '$1Ж')).join('; ');
            return '<li>' + (src.url ? linkChipHtml({ href: src.url, label: label }) : htmlEscape(label))
                + (part ? ` (${htmlEscape(part)})` : '') + '</li>';
        });
        if (sources.length) html += infoRow('Источники', '<ul>' + sources.join('') + '</ul>');
        return infoSection('ev_prizers', 'Призёры', html);
    }

    function buildDetailsSection(evt) {
        let html = evt.info ? `<p>${evt.info}</p>` : '';
        if (evt.bulletin) {
            html += infoRow('Информационный бюллетень', asList(evt.bulletin).map(b =>
                linkChipHtml({ href: b, label: describeLinkItem(b).label, img: 'images/info.png' })).join(', '));
        }
        const regLinks = getEventRegLinks(evt);
        if (regLinks.length) html += infoRow('Регистрация', linkChipsHtml(regLinks, 'reg'));
        html += infoRow('Организаторы', buildOwnersHtml(evt));
        html += infoRow('Планирование дистанций', buildPlanners(evt, null, true));
        if (evt.o_site) {
            html += infoRow('Страница на O-Site', linkChipHtml({ href: O_SITE_ADDRESS_PREFIX + evt.o_site, label: evt.o_site, img: 'images/o-site.gif' }));
        }
        if (evt.fmt && String(evt.fmt).includes('<br')) html += infoRow('Дистанции', '<br>' + evt.fmt); // лыжные: по строке на дистанцию
        return infoSection('ev_details', 'Подробности', html);
    }

    // Программа многодневки: «родитель» и его этапы (поле parent), текущее - жирным.
    function buildProgramSection(evt, ctx) {
        const root = ctx.parent ?? evt;
        const stages = ctx.all.filter(e => e.parent && e.parent === root.id).sort(compareEvents);
        if (stages.length === 0) return '';
        const item = e => {
            const eventTitle = e === evt
                ? `<b>${e.name}${e.cancelled ? ' (ОТМЕНА!)' : ''}</b>` + buildEventSiteIcons(e)
                : buildEventPageTitle(e);
            const text = `${shortDate(e, false)} — ` + eventLogoIcon(e) + eventTitle +
                (e.place && e.place !== root.place ? ` (${htmlEscape(e.place)})` : '') +
                buildEventParticipants(e);
            return text;
        };
        const html = `<ul><li>${item(root)}<ul>` + stages.map(e => `<li>${item(e)}</li>`).join('') + '</ul></li></ul>';
        return infoSection('ev_program', 'Программа', html);
    }

    // Карты: одна карта - крупное превью слева, сведения справа (сетка Bootstrap;
    // на телефоне превью над текстом во всю ширину); несколько карт - каждая
    // своей строкой: небольшое превью в столбце той же ширины, что и у одной
    // карты, справа её название и ссылки (на телефоне превью над ними). Сначала карты O-Maps (поле map), затем внешние
    // файлы карт (поле maps) - как на странице старта: ссылка прямо на файл,
    // изображение - превью, PDF, OCAD и файлы с хостов за капчей - значок без
    // превью; затем карты O-Stuff (поле o_stuff) - ссылка на страницу карты,
    // превью - её маленькая картинка, полоса 400x100 (не загрузилась - превью
    // скрыто, ссылка остаётся).
    function buildMapsSection(evt, ctx) {
        const names = asList(evt.map);
        const extMaps = getEventExternalMapItems(evt);
        if (names.length === 0 && extMaps.length === 0) return '';
        // карты по порядку: {body - сведения о карте, preview - превью или null}
        const items = names.map(name => {
            const m = getMapForName(name);
            if (!m) {
                console.warn('event.html: у события ' + evt.id + ' указана неизвестная карта ' + name);
                return { body: infoRow('', htmlEscape(name)), preview: null };
            }
            const page = mapPageFor(m, ctx.mapPage);
            const infoHref = 'map.html?map=' + encodeURIComponent(name);
            const preview = (!isMapHidden(m) && m.url) ? { href: infoHref, m: m } : null;
            let html = infoRow('', `<a href="${infoHref}" target="_self">${stripTags(mapTitle(m, false, false))}</a> ` +
                `<a href="${page}?calendar&map=${encodeURIComponent(name)}" title="Карта на O-Maps">🗺️</a>` +
                (m.poster ? ' ' + linkChipHtml({ href: m.poster, label: 'плакат', img: 'images/' + downloadIconExt(m.poster) + '-file.png' }) : ''));
            const authorsHtml = buildAuthors(m);
            if (authorsHtml) html += infoRow('Авторы', authorsHtml.replace(/<br\s*\/?>$/i, ''));
            if (isMapHidden(m)) html += infoRow('', 'Просмотр карты не разрешён правообладателем.');
            return { body: html, preview: preview };
        });
        for (const x of extMaps) {
            items.push({
                body: infoRow('', linkChipHtml({ href: x.url, label: x.label, img: x.icon, title: x.title })),
                preview: x.preview ? { href: x.url, m: { url: x.preview, name: x.label }, external: true, attrs: externalMapPreviewAttrs(x) } : null
            });
        }
        const previews = items.filter(it => it.preview).map(it => it.preview);
        const img = (p, cls, extra) => {
            const broken = !!p.external && isBrokenLink(p.href);
            const brokenAttrs = broken
                ? `class="om-broken-link om-broken-link-icon" title="${htmlEscape((p.m.name ?? 'Карта') + ' — Ссылка не найдена при последней проверке')}"`
                : '';
            return `<a ${brokenAttrs} href="${htmlEscape(p.href)}" ${p.external ? `target="_blank" rel="noopener${isNoReferrerUrl(p.href) ? ' noreferrer' : ''}"` : 'target="_self"'}><img src="${htmlEscape(p.m.url)}" loading="lazy" class="${cls}" alt="${htmlEscape(p.m.name ?? 'Карта')}"${extra ?? ''}${p.attrs ?? ''}></a>`;
        };
        let html;
        if (items.length === 1 && previews.length === 1) {
            html = `<div class="row"><div class="col-sm-5 col-lg-3 mb-3" data-preview-box>${img(previews[0], 'help-figure mw-100')}</div>` +
                `<div class="col-sm-7 col-lg-9">${items[0].body}</div></div>`;
        } else {
            html = items.map(it => it.preview
                ? `<div class="row ev-map-row"><div class="col-sm-4 col-lg-3 mb-2" data-preview-box>${img(it.preview, 'help-figure')}</div>` +
                  `<div class="col-sm-8 col-lg-9">${it.body}</div></div>`
                : it.body).join('');
        }
        return infoSection('ev_maps', names.length + extMaps.length > 1 ? 'Карты' : 'Карта', html);
    }

    // Место: мини-карта с картами события (повёрнутые подложки, как на
    // основной карте) и отметкой. Отметка - в coord, иначе в центре карты,
    // как у маркеров календаря на основной карте (createEventMarker в main.js).
    function eventPoint(evt) {
        if (evt.coord) return evt.coord;
        for (const name of asList(evt.map)) {
            const m = getMapForName(name);
            if (m?.bounds?.length >= 3) {
                return [(m.bounds[0][0] + m.bounds[2][0]) / 2, (m.bounds[0][1] + m.bounds[1][1]) / 2];
            }
        }
        return null;
    }

    function buildPlaceSection(evt, ctx) {
        ctx.point = eventPoint(evt);
        if (!ctx.point) return '';
        const links = [];
        if (evt.coord) {
            links.push(linkChipHtml({ href: `${ctx.mapPage}?x=${evt.coord[0]}&y=${evt.coord[1]}&calendar`, label: 'Открыть на карте O-Maps', img: 'images/map_24.png' }, 'btn btn-sm btn-outline-secondary me-2 mb-2'));
        } else {
            const name = asList(evt.map)[0];
            const page = mapPageFor(getMapForName(name), ctx.mapPage);
            links.push(linkChipHtml({ href: `${page}?calendar&map=${encodeURIComponent(name)}`, label: 'Открыть на карте O-Maps', img: 'images/map_24.png' }, 'btn btn-sm btn-outline-secondary me-2 mb-2'));
        }
        // Маршрут - до coord события, а без него до центра карты (eventPoint),
        // той же точки, где стоит маркер события на основной карте. И для
        // прошедших событий: место пригодится и для тренировки.
        const p = ctx.point;
        links.push(linkChipHtml({
            href: yandexRouteUrl(p),
            label: evt.coord ? 'Маршрут в Яндексе до центра' : 'Маршрут в Яндексе до карты', emoji: '🚗',
            title: evt.coord ? 'Маршрут до места события' : 'Маршрут до центра карты события'
        }, 'btn btn-sm btn-outline-secondary me-2 mb-2'));
        const coords = evt.coord ? infoRow('Координаты', `${evt.coord[0]}, ${evt.coord[1]}`) : '';
        return infoSection('ev_place', 'Место', `<div id="event_map" role="img" aria-label="Карта места события"></div>${coords}<div>${links.join('')}</div>`);
    }

    function initPlaceMap(evt, ctx) {
        const el = document.getElementById('event_map');
        if (!el || typeof L === 'undefined') return;
        // Подложка и строка атрибуции - те же, что на основной карте (createPlaceMiniMap в utils.js).
        const lmap = createPlaceMiniMap(el, 'event.html');

        let bounds = null;
        for (const name of asList(evt.map)) {
            const m = getMapForName(name);
            if (!m || !m.bounds || m.bounds.length < 3) continue;
            const ll = m.bounds.slice(0, 3).map(b => L.latLng(b));
            L.imageOverlay.rotated(mapImageUrl(m), ll[0], ll[1], ll[2], { opacity: 0.85, alt: m.name }).addTo(lmap);
            // габарит карты - копия: mapLatLngBounds() кэширует его в m._llb, а extend() меняет объект
            const b = mapLatLngBounds(m);
            bounds = bounds ? bounds.extend(b) : L.latLngBounds(b.getSouthWest(), b.getNorthEast());
        }

        const s = ctx.status;
        let icon = 'images/event_marker' + (s.past ? '_old' : (s.now || timeStatusSoon(evt) ? '_now' : ''));
        const kindIcon = { water: '_water', rogaine: '_rogaine', ski: '_ski' }[ctx.kind] ??
            (getEventType(evt).includes('VELO') ? '_velo' : '');
        icon += kindIcon + '.png';
        const place = getEventPlace(evt);
        L.marker(ctx.point, {
            icon: L.icon({ iconUrl: icon, iconSize: [34, 48], iconAnchor: [17, 48] }),
            title: stripTags(place ?? evt.name),
            keyboard: false
        }).addTo(lmap);

        if (bounds) {
            bounds.extend(L.latLng(ctx.point));
            lmap.fitBounds(bounds, { padding: [24, 24], maxZoom: 15 });
        } else {
            lmap.setView(ctx.point, 13);
        }
    }

    // «Скоро» для маркера - как isActual() на основной карте (неделя).
    function timeStatusSoon(evt) {
        const start = parseDay(eventSortDate(evt));
        const d = (start - today()) / DAY_MS;
        return d >= 0 && d < 7;
    }

    // Документы - иконками скачивания, как на start-details (buildDownloadLinks).
    function buildDocsSection(evt) {
        let html = evt.docs ? infoRow('Документы события', buildDownloadLinks(null, evt.docs)) : '';
        const related = relatedHistoryDocs(evt);
        if (related.length) {
            html += '<ul>' + related.map(d =>
                `<li>${d.name ?? 'Документ'}${d.info ? ' — ' + d.info : ''} ${buildDownloadLinks(d.link, d.links)}</li>`
            ).join('') + '</ul>';
        }
        return infoSection('ev_docs', 'Документы', html);
    }

    // Исторические документы (history-docs.js): с картой этого события или
    // со стартом этого события и датой в днях события.
    function relatedHistoryDocs(evt) {
        if (typeof historyDocs === 'undefined') return [];
        const maps = asList(evt.map);
        const codes = asList(evt.start);
        return historyDocs.filter(d => {
            if (asList(d.map).some(m => maps.includes(m))) return true;
            return codes.some(c => checkStartMap(c, d)) && isDateInEventDays(d.date, evt);
        });
    }

    // Серия по годам: «корневые» события старта (без parent), окно вокруг текущего.
    const SERIES_WINDOW = 24;

    function buildSeriesBlock(evt, ctx) {
        let html = '';
        const current = ctx.parent ?? evt;
        for (const code of seriesCodes(evt)) {
            const all = uniqueById(oEvents.filter(e => !e.parent && checkStartMap(code, e))).sort(compareEvents);
            if (all.length < 2) continue;
            const idx = all.findIndex(e => e.id === current.id);
            let list = all;
            if (all.length > SERIES_WINDOW) {
                const from = Math.max(0, Math.min((idx < 0 ? all.length : idx) - SERIES_WINDOW / 2, all.length - SERIES_WINDOW));
                list = all.slice(from, from + SERIES_WINDOW);
            }
            const perYear = {};
            for (const e of all) {
                const y = parseDay(eventSortDate(e)).getFullYear();
                perYear[y] = (perYear[y] ?? 0) + 1;
            }
            const items = list.map(e => {
                const y = parseDay(eventSortDate(e)).getFullYear();
                const label = perYear[y] > 1 ? shortDate(e, true) : String(y);
                const title = htmlEscape(stripTags(e.name) + ', ' + fullDateText(e));
                return e.id === current.id
                    ? `<b title="${title}">${label}</b>`
                    : `<a href="${eventPageUrl(e)}" target="_self" title="${title}">${label}</a>`;
            });
            html += infoRow(htmlEscape(seriesLabel(code)), items.join(', ') +
                `. Всего событий: ${all.length}, <a href="start-details.html?start=${encodeURIComponent(code)}">страница серии</a>.`);
        }
        return html;
    }

    // В те же и соседние дни: события того же календаря, пересекающиеся с днями
    // события, расширенными на SAME_DAYS_MARGIN дней в обе стороны (чтобы
    // попадали старты того же уикенда).
    const SAME_DAYS_LIMIT = 10;
    const SAME_DAYS_MARGIN = 1;

    // 'YYYY-MM-DD' со сдвигом на days дней (локальная дата, как parseDay).
    function shiftDay(s, days) {
        const d = parseDay(s);
        d.setDate(d.getDate() + days);
        return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    }

    function buildSameDaysBlock(evt, ctx) {
        if (!evt.date) return '';   // у записи только с годом дней нет
        const from = shiftDay(evt.date, -SAME_DAYS_MARGIN);
        const to = shiftDay(evt.endDate ?? evt.date, SAME_DAYS_MARGIN);
        const family = new Set([evt.id, ctx.parent?.id, ...ctx.all.filter(e => e.parent && (e.parent === evt.id || e.parent === ctx.parent?.id)).map(e => e.id)]);
        const list = ctx.calendarEvents
            .filter(e => !family.has(e.id) && e.date && String(e.date).substring(0, 10) <= to && String(e.endDate ?? e.date).substring(0, 10) >= from)
            .sort(compareEvents);
        if (!list.length) return '';
        const shown = list.slice(0, SAME_DAYS_LIMIT);
        let items = shown.map(e => {
            const place = getEventPlace(e)
            return `<li>${shortDate(e, false)} — ${eventLogoIcon(e)}<a href="${eventPageUrl(e)}" target="_self">${e.name}</a>` +
                (place ? ` (${htmlEscape(place)})` : '') + '</li>';
        }).join('');
        if (list.length > shown.length) {
            items += `<li>и ещё ${list.length - shown.length} — <a href="${ctx.calendarHref}">в календаре</a></li>`;
        }
        return infoRow('В те же и соседние дни', `<ul>${items}</ul>`);
    }

    function buildAroundSection(evt, ctx) {
        const html = buildSeriesBlock(evt, ctx) + buildSameDaysBlock(evt, ctx);
        return infoSection('ev_around', 'Рядом в календаре', html);
    }

    function buildNav(evt, ctx) {
        const list = ctx.calendarEvents.slice().sort(compareEvents);
        const i = list.indexOf(evt);
        if (i < 0) return '';
        const prev = list[i - 1], next = list[i + 1];
        const link = (e, prefix, suffix, cls) => e
            ? `<div class="${cls}"><small>${prefix}${shortDate(e, true)}${suffix}</small><br>${eventLogoIcon(e)}${buildEventPageTitle(e)}</div>`
            : '<div></div>';
        return `<section aria-label="Соседние события календаря"><div class="d-flex justify-content-between gap-3">` +
            link(prev, '← ', '', '') + link(next, '', ' →', 'text-end') + '</div></section>';
    }

    // --- SEO: заголовок, описание, структурированные данные -------------------------------

    // Организаторы для schema.org: только владельцы с title (name у владельцев -
    // подпись-копирайт карты, часто с контактами). url - первая http-ссылка в title.
    function ldOrganizers(evt) {
        return asList(getOwners(evt)).filter(code => owners[code]?.title).map(code => {
            const div = document.createElement('div');
            div.innerHTML = owners[code].title;
            const org = { '@type': 'Organization', name: div.textContent.replace(/\s+/g, ' ').trim() };
            const a = div.querySelector('a[href^="http"]');
            if (a) org.url = a.href;
            return org;
        });
    }

    // Предложения (регистрация) для schema.org - как кнопки «Регистрация» в шапке:
    // только пока событие не прошло и не отменено; только http(s)-ссылки из reg.
    // Цена - лишь когда известно, что участие бесплатное (price: 0).
    function ldOffers(evt, ctx) {
        const regLinks = getEventRegLinks(evt);
        if (!regLinks.length || ctx.status.past || evt.cancelled) return [];
        const endReg = endRegState(evt);
        return regLinks.filter(r => /^https?:\/\//i.test(r)).map(r => {
            const offer = { '@type': 'Offer', url: r };
            if (evt.price === 0) {
                offer.price = 0;
                offer.priceCurrency = 'RUB';
            }
            if (endReg) offer.validThrough = endReg.deadline.toISOString();
            if (endReg?.level !== 'closed') offer.availability = 'https://schema.org/InStock';
            return offer;
        });
    }

    function applyMeta(evt, ctx) {
        const name = stripTags(evt.name);
        // Место в title: у одноимённых событий (например, «Лыжня России» в
        // двух десятках мест в один день) иначе одинаковые заголовки, и Google
        // склеивает такие страницы как копии.
        const place = getEventPlace(evt);
        const title = name + ', ' + fullDateText(evt)
            + (place ? ', ' + stripTags(place) : '') + ' — O-Maps';
        document.title = title;
        const parts = [fullDateText(evt)];
        if (place) parts.push(stripTags(place));
        const type = buildEventType(evt, false);
        if (type) parts.push(type + (evt.fmt ? ' (' + stripTags(String(evt.fmt).split(/<br\s*\/?>/i)[0]) + ')' : ''));
        let fullDescription = name + '. ' + parts.join('. ') + '.';
        const infoText = getEventInfoText(evt);
        if (infoText) fullDescription += ' ' + stripTags(infoText);
        let description = fullDescription;
        if (description.length > 160) description = description.substring(0, 157).replace(/\s+\S*$/, '') + '…';
        setMetaContent('meta[name="description"]', description);
        setMetaContent('meta[property="og:title"]', title);
        setMetaContent('meta[property="og:description"]', description);
        // Картинка: логотип события, иначе первая карта события с файлом,
        // иначе общая превью-картинка сайта (она же og:image в event.html).
        const logos = logoList(evt);
        const firstMapUrl = asList(evt.map).map(n => getMapForName(n)?.url).find(Boolean);
        const image = logos.length ? absUrl('logo/' + logos[0])
            : firstMapUrl ? absUrl(firstMapUrl)
            : document.head.querySelector('meta[property="og:image"]')?.getAttribute('content');
        if (image) setMetaContent('meta[property="og:image"]', image);

        const ld = {
            '@context': 'https://schema.org',
            '@type': 'SportsEvent',
            name: name,
            startDate: evt.date ?? evt.year,
            endDate: evt.endDate ?? evt.date ?? evt.year,
            eventStatus: evt.cancelled ? 'https://schema.org/EventCancelled' : 'https://schema.org/EventScheduled',
            eventAttendanceMode: 'https://schema.org/OfflineEventAttendanceMode',
            url: absUrl(eventPageUrl(evt)),
            description: fullDescription,
        };
        if (place || ctx.point) {
            ld.location = { '@type': 'Place', name: stripTags(place ?? name) };
            if (place) ld.location.address = stripTags(place);
            const p = evt.coord ?? ctx.point;
            if (p) ld.location.geo = { '@type': 'GeoCoordinates', latitude: p[0], longitude: p[1] };
        }
        if (type) ld.sport = type;
        if (image) ld.image = image;
        const organizers = ldOrganizers(evt);
        if (organizers.length) ld.organizer = organizers.length === 1 ? organizers[0] : organizers;
        const offers = ldOffers(evt, ctx);
        if (offers.length) ld.offers = offers.length === 1 ? offers[0] : offers;
        // Без места Google считает разметку мероприятия недопустимой (location -
        // обязательное поле), поэтому для событий без place, coord и карты с
        // границами JSON-LD не выводится вовсе.
        if (!ld.location) {
            console.warn('event.html: у события ' + evt.id + ' нет места (place / coord / map) - структурированные данные не выводятся');
            return;
        }
        const script = document.createElement('script');
        script.type = 'application/ld+json';
        script.textContent = JSON.stringify(ld);
        document.head.appendChild(script);
    }

    // --- свои фото старта (поле foto) ----------------------------------------------

    // Сколько миниатюр показывать в ленте; остальные - ссылкой «ещё фото».
    const FOTO_STRIP_MAX = 6;

    // Лента миниатюр pic_1 … pic_N (getEventFotoUrls в utils.js). Клик открывает
    // слайдшоу (js/slideshow.js) с этого фото; без слайдшоу ссылка ведёт на картинку.
    function buildFotoStripHtml(evt) {
        const urls = getEventFotoUrls(evt);
        if (!urls.length) return '';
        const n = urls.length;
        const data = `data-foto-id="${htmlEscape(evt.id)}" data-foto-count="${n}"`;
        const thumbs = urls.slice(0, FOTO_STRIP_MAX).map((u, i) =>
            `<a href="${htmlEscape(u)}" class="ev-foto-thumb" ${data} onclick="return openEventFotos(this, ${i})"` +
            ` title="Фото ${i + 1}"><img src="${htmlEscape(u)}" alt="Фото ${i + 1}" loading="lazy"></a>`).join('');
        const more = n > FOTO_STRIP_MAX
            ? `<a href="${htmlEscape(urls[FOTO_STRIP_MAX])}" class="ev-foto-more" ${data}` +
              ` onclick="return openEventFotos(this, ${FOTO_STRIP_MAX})">ещё фото</a>`
            : '';
        return `<div id="foto" class="ev-foto-strip">${thumbs}${more}</div>`;
    }

    // event.html?id=…#foto (значок foto.png со страниц без слайдшоу, лента Android-
    // приложения) - сразу открыть фото. slideshow.js подключён в конце страницы,
    // поэтому ждём загрузки.
    function openFotoFromHash() {
        if (location.hash !== '#foto') return;
        window.addEventListener('load', () => {
            const first = document.querySelector('#foto .ev-foto-thumb');
            if (first) openEventFotos(first, 0);
        });
    }

    // --- событие не найдено -----------------------------------------------------------

    function renderNotFound() {
        const text = EVENT_ID
            ? `В календарях O-Maps нет события с кодом <b>${htmlEscape(EVENT_ID)}</b>. Возможно, ссылка устарела или в ней опечатка.`
            : 'В адресе не указан код события: страница открывается как <code>event.html?id=КОД_СОБЫТИЯ</code>.';
        renderRecordNotFound('event_title', 'Событие не найдено', 'event_hero', `<p>${text}</p><p>Найти старт можно в календарях: ` +
            SITE_CALENDARS.map(c => `<a href="${c.page}">${c.title}</a>`).join(', ') + '.</p>');
    }

    // --- сборка страницы ---------------------------------------------------------------

    function render() {
        const entry = EVENT_ID ? findEventEntry(EVENT_ID) : null;
        if (!entry) {
            renderNotFound();
            return;
        }
        const evt = entry.evt;
        const calendar = calendarFor(entry.source);
        const all = uniqueById(oEvents);
        const ctx = {
            calendar: calendar,
            mapPage: SOURCE_MAP_PAGE[entry.source] ?? calendar.mapPage,
            calendarHref: calendarLink(calendar, entry.source, evt),
            calendarEvents: calendarEvents(calendar),
            all: all,
            parent: evt.parent ? findEvent(evt.parent) : null,
            status: timeStatus(evt),
            kind: eventKind(evt),
        };
        if (evt.parent && !ctx.parent) {
            console.warn('event.html: у события ' + evt.id + ' parent ' + evt.parent + ' не найден ни в одном календаре');
        }

        document.getElementById('event_title').innerHTML = evt.name + (evt.cancelled ? ' (отменено)' : '');

        const calLink = document.getElementById('event_calendar_link');
        calLink.href = ctx.calendarHref;
        calLink.title = calendar.title;
        const mapLinkEl = document.getElementById('event_map_link');
        const firstMap = asList(evt.map)[0];
        if (firstMap) {
            mapLinkEl.href = mapPageFor(getMapForName(firstMap), ctx.mapPage) + '?calendar&map=' + encodeURIComponent(firstMap);
        } else if (evt.coord) {
            mapLinkEl.href = `${ctx.mapPage}?x=${evt.coord[0]}&y=${evt.coord[1]}&calendar`;
        } else if (evt.track) {
            mapLinkEl.href = getEventTrackUrl(evt);
        } else {
            mapLinkEl.href = ctx.mapPage + '?calendar';
        }

        buildHero(evt, ctx);

        // Для прошедших событий важнее результаты, для будущих - подробности.
        const results = buildResultsSection(evt, ctx);
        const details = buildDetailsSection(evt);
        const html = buildPrizersSection(evt) + (ctx.status.past ? results + details : details + results) +
            buildProgramSection(evt, ctx) +
            buildMapsSection(evt, ctx) +
            buildPlaceSection(evt, ctx) +
            buildDocsSection(evt) +
            buildAroundSection(evt, ctx) +
            buildNav(evt, ctx) +
            `<p class="text-end small text-muted">Код события: ${htmlEscape(evt.id)}</p>`;
        document.getElementById('event_sections').innerHTML = html;

        bindHeroActions(evt);
        openFotoFromHash();
        initPlaceMap(evt, ctx);
        applyMeta(evt, ctx);
    }

    render();
})();
