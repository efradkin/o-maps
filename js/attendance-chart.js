/* =====================================================================
   attendance-chart.js — диаграмма посещаемости местных стартов по годам
   на charts-spb.html (Chart.js, как остальные диаграммы страницы).

   Столбец — год, высота — сколько стартовало (поле starters записей
   календаря; его ставит tools/convert_results.py). Части столбца —
   в каждом году своя пятёрка организаторов (owners) с наибольшим числом
   за этот год, «другие» и «не указан». Всё считается при открытии страницы.
   Организаторы старта — owner записи (он переопределяет остальное), без
   него — owner её стартов (js/starts.js), без них — от общей записи (у
   записи дня); если организаторов несколько, участники делятся поровну.

   Местные записи — как галочка «местные» calendar.html: записи файлов
   calendar-YYYY.js, calendar-early.js, calendar-other-2026.js, записи
   с region: 'SPB' из остальных календарей и записи дней (parent) таких
   записей. Записи с одинаковым id считаются один раз. Рогейны не учтены.

   Многодневка: числа берутся у записей дней, у общей записи — только
   на даты, которых нет у дней (как вкладка «Участники» start.html).
   Одно число у многодневной записи — общий протокол (участники
   многодневки): оно считается в каждый день date..endDate.

   Подключение: до этого файла — Chart.js, owners.js, starts.js и все
   календари из ATT_LOCAL_SOURCES и ATT_OTHER_SOURCES; на странице —
   <canvas> и <p> для итогов, затем initAttendanceChart(id canvas, id p).
   Над диаграммой — переключатели «Участники» / «Старты» (стартовые дни)
   и «Бег» / «Вело» / «Лыжи» / «Все вместе» (по умолчанию — все вместе).
   Для другого региона — третий аргумент {region, localSources, otherSources}.
   ===================================================================== */

// Всё внутри функции: на charts-spb.html много своих глобальных имён.
// Наружу выходит только initAttendanceChart.
const initAttendanceChart = (() => {
    // Сколько организаторов показывать отдельно в каждом году (остальные за этот
    // год - «Другие организаторы»). Можно менять: цвета - по порядку из ATT_COLORS.owners.
    const ATT_TOP = 6;

    /* Короткие названия для легенды; остальные — title или name из owners.js. */
    const ATT_SHORT_NAMES = {
        SFSO_SPB: 'ФСО СПб',
        SFSO_LO: 'ФСО ЛО',
        AZIMUT: 'Азимут',
        FENIX: 'Феникс',
        FSOR: 'ФСОР',
        TEAM_110: '110%',
        GOLFSTREAM: 'Гольфстрим',
        VYBORG: 'Выборг',
        RFAR: 'RFAR',
        IMPULS: 'Импульс',
    };

    const ATT_LOCAL_SOURCES = [
        'eventsEarly', 'events2004', 'events2005', 'events2006', 'events2007', 'events2008',
        'events2009', 'events2010', 'events2011', 'events2012', 'events2013', 'events2014',
        'events2015', 'events2016', 'events2017', 'events2018', 'events2019', 'events2020',
        'events2021', 'events2022', 'events2023', 'events2024', 'events2025', 'events2026',
        'events2027', 'otherEvents2026',
    ];
    const ATT_OTHER_SOURCES = ['commonEvents', 'iofEvents', 'fsorEvents', 'irfEvents'];
    // Регион и его календари; другая страница статистики может передать свои (opts в initAttendanceChart).
    let attRegion = 'SPB';
    let attLocalSources = ATT_LOCAL_SOURCES;
    let attOtherSources = ATT_OTHER_SOURCES;
    // Календарь, который открывается щелчком по столбцу года (в новой вкладке; ?startYear=, до 2004 - «Ранние»;
    // local=1 - только местные старты, как на диаграмме).
    // null - щелчок ничего не делает (у календаря нет страниц по годам).
    let attCalendarPage = 'calendar.html';
    const ATT_EARLY_BEFORE = 2004;

    const nf = new Intl.NumberFormat('ru-RU');
    let attData = null;
    let attPoints = null;       // collectPoints() - один раз на страницу

    /* Календари объявлены через let, поэтому в window их нет. */
    function globalValue(name) {
        try {
            return (new Function('return typeof ' + name + ' !== "undefined" ? ' + name + ' : undefined;'))();
        } catch (e) {
            return undefined;
        }
    }

    function listOf(v) {
        return v === undefined || v === null ? [] : (Array.isArray(v) ? v : [v]);
    }

    function plainText(html) {
        const box = document.createElement('div');
        box.innerHTML = html || '';
        return (box.textContent || '').replace(/\s+/g, ' ').trim();
    }

    function plural(n, one, few, many) {
        const m10 = n % 10, m100 = n % 100;
        if (m10 === 1 && m100 !== 11) return one;
        if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return few;
        return many;
    }

    // Дни события 'YYYY-MM-DD': date..endDate включительно (не больше 400).
    function eventDays(e) {
        const first = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(listOf(e.date)[0] ?? ''));
        if (!first) return [];
        const last = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(listOf(e.endDate)[0] ?? '')) || first;
        const d = new Date(Date.UTC(+first[1], first[2] - 1, +first[3]));
        const end = new Date(Date.UTC(+last[1], last[2] - 1, +last[3]));
        const days = [];
        while (d <= end && days.length < 400) {
            days.push(d.toISOString().substring(0, 10));
            d.setUTCDate(d.getUTCDate() + 1);
        }
        return days.length ? days : [first[0]];
    }

    /* ============================ разбор ============================ */

    function collectRecords() {
        const records = [];
        const ids = new Set();
        const add = (list, local) => {
            for (const e of listOf(list)) {
                if (!e) continue;
                if (e.id) {
                    if (ids.has(e.id)) continue;
                    ids.add(e.id);
                }
                records.push({evt: e, local: local || e.region === attRegion});
            }
        };
        attLocalSources.forEach(name => add(globalValue(name), true));
        attOtherSources.forEach(name => add(globalValue(name), false));
        return records;
    }

    function collectPoints() {
        const startsData = globalValue('starts') || {};
        const records = collectRecords();
        const byId = new Map(records.filter(r => r.evt.id).map(r => [r.evt.id, r]));
        const parentOf = r => {
            const p = r.evt.parent;
            return p && p !== r.evt.id ? byId.get(p) : undefined;
        };
        const isLocal = (r, depth = 0) => r.local || (depth < 5 && !!parentOf(r) && isLocal(parentOf(r), depth + 1));
        // owner записи переопределяет всё остальное (не складывается со стартами);
        // без него - owner её стартов, без них - организаторы общей записи.
        const ownersOf = (r, depth = 0) => {
            if (listOf(r.evt.owner).length) return listOf(r.evt.owner);
            const list = [];
            for (const s of listOf(r.evt.start)) {
                if (startsData[s]) list.push(...listOf(startsData[s].owner));
            }
            if (!list.length && depth < 5 && parentOf(r)) return ownersOf(parentOf(r), depth + 1);
            return list;
        };
        const typesOf = (r, depth = 0) => {
            const list = listOf(r.evt.type);
            if (!list.length && depth < 5 && parentOf(r)) return typesOf(parentOf(r), depth + 1);
            return list;
        };
        // Вид спорта для переключателя: SKI - лыжи, VELO - вело, MULTI (несколько
        // видов) - только в «Все вместе», остальное (без type, INDOOR, ...) - бег.
        const sportOf = r => {
            const types = typesOf(r).map(String);
            if (types.includes('MULTI')) return 'multi';
            if (types.includes('SKI')) return 'ski';
            if (types.includes('VELO')) return 'velo';
            return 'run';
        };
        const rowsOf = e => {
            const rows = new Map();
            for (const field of ['starters', 'finishers']) {
                const v = e[field];
                if (v === undefined || v === null) continue;
                const entries = (typeof v === 'object' && !Array.isArray(v)) ? Object.entries(v) : [[null, v]];
                for (const [key, n] of entries) {
                    if (typeof n !== 'number') continue;
                    if (!rows.has(key)) {
                        const m = key ? /^(\d{4}-\d{2}-\d{2})/.exec(key) : null;
                        rows.set(key, {key: key, date: key ? (m ? m[1] : null) : (e.date || null), starters: null, finishers: null});
                    }
                    rows.get(key)[field] = n;
                }
            }
            return [...rows.values()];
        };
        // Для счёта участников: одно число у многодневной записи - это общий
        // протокол (участники многодневки), он считается в каждый её день
        // (date..endDate). Дни, у которых есть свои записи с числами, потом
        // берутся из них.
        const peopleRowsOf = e => {
            const rows = rowsOf(e);
            const days = eventDays(e);
            if (rows.length !== 1 || rows[0].key !== null || days.length < 2) return rows;
            return days.map(day => ({...rows[0], key: day, date: day}));
        };

        const local = records.filter(r => isLocal(r) && (r.evt.starters !== undefined || r.evt.finishers !== undefined));
        // даты, на которые есть числа у записей дней, - по id общей записи
        const dayDates = new Map();
        for (const r of local) {
            if (!parentOf(r)) continue;
            const set = dayDates.get(r.evt.parent) || new Set();
            for (const row of peopleRowsOf(r.evt)) set.add(String(row.date || r.evt.date || '').substring(0, 10));
            dayDates.set(r.evt.parent, set);
        }
        const points = [];
        for (const r of local) {
            if (typesOf(r).some(t => String(t).includes('ROGAINE'))) continue;
            const sport = sportOf(r);
            const covered = r.evt.id ? dayDates.get(r.evt.id) : null;
            for (const row of peopleRowsOf(r.evt)) {
                const date = String(row.date || r.evt.date || '').substring(0, 10);
                if (covered && (!date || row.key === '?' || covered.has(date))) continue;
                const n = row.starters ?? row.finishers;
                if (!/^\d{4}-/.test(date) || !n) continue;
                points.push({year: +date.substring(0, 4), date: date, id: r.evt.id, name: r.evt.name, n: n, finishers: row.finishers, sport: sport, owners: [...new Set(ownersOf(r))]});
            }
        }

        // Старты: один стартовый день записи = 1 (числа участников не нужны).
        // Дни записи - даты из ключей starters/finishers, иначе date..endDate.
        // У общей записи - только дни, которых нет у её записей дней.
        // Отменённые, будущие и рогейны не считаются.
        const today = new Date().toISOString().substring(0, 10);
        const daysOf = e => {
            const keyed = rowsOf(e).map(row => row.key ? row.date : null).filter(Boolean);
            return keyed.length ? [...new Set(keyed)] : eventDays(e);
        };
        const localAll = records.filter(r => isLocal(r) && !r.evt.cancelled);
        const childDays = new Map();
        for (const r of localAll) {
            if (!parentOf(r)) continue;
            const set = childDays.get(r.evt.parent) || new Set();
            daysOf(r.evt).forEach(day => set.add(day));
            childDays.set(r.evt.parent, set);
        }
        const starts = [];
        for (const r of localAll) {
            if (typesOf(r).some(t => String(t).includes('ROGAINE'))) continue;
            const sport = sportOf(r);
            const covered = r.evt.id ? childDays.get(r.evt.id) : null;
            for (const day of daysOf(r.evt)) {
                if (day > today || (covered && covered.has(day))) continue;
                starts.push({year: +day.substring(0, 4), n: 1, sport: sport, owners: [...new Set(ownersOf(r))]});
            }
        }
        return {people: points, starts: starts};
    }

    function ownerLabel(code) {
        if (ATT_SHORT_NAMES[code]) return ATT_SHORT_NAMES[code];
        const o = (globalValue('owners') || {})[code];
        if (!o) return code;
        const names = [o.title, o.name].filter(Boolean).map(t => plainText(t).replace(/\s*\([^)]*\)\s*$/, '').replace(/\.$/, ''));
        names.sort((a, b) => a.length - b.length);
        return names[0] || code;
    }

    // Участники старта с несколькими организаторами делятся между ними поровну
    // (доли дробные, округляются только при выводе); стартовый день
    // засчитывается каждой части, куда попала доля.
    function shares(p) {
        if (!p.owners.length) return [[null, p.n]];
        return p.owners.map(o => [o, p.n / p.owners.length]);
    }

    // Цвет (номер в ATT_COLORS.owners) закреплён за организатором на всю страницу:
    // при переключении вида цвет остаётся за организатором, а не за местом.
    const ownerSlots = new Map();
    function ownerSlot(code) {
        if (!ownerSlots.has(code)) ownerSlots.set(code, ownerSlots.size);
        return ownerSlots.get(code);
    }

    // В каждом году отдельно - ATT_TOP организаторов с наибольшим числом за этот
    // год, остальные - «Другие организаторы». Части диаграммы - все, кто хоть раз
    // попал в пятёрку года; снизу вверх - по сумме за годы, где они в пятёрке.
    // range - [первый год, последний год]: годы без данных - пустые столбцы
    // (ось одна и та же при любом выборе в переключателях).
    function buildData(points, range) {
        const perYear = new Map();          // год -> Map(организатор -> число)
        for (const p of points) {
            const m = perYear.get(p.year) || new Map();
            for (const [o, n] of shares(p)) if (o) m.set(o, (m.get(o) || 0) + n);
            perYear.set(p.year, m);
        }
        const yearTop = new Map();          // год -> Set(организаторы пятёрки)
        const shown = new Map();            // организатор -> сумма за годы в пятёрке
        for (const [year, m] of perYear) {
            const top = [...m.entries()].sort((a, b) => b[1] - a[1]).slice(0, ATT_TOP);
            yearTop.set(year, new Set(top.map(x => x[0])));
            for (const [o, n] of top) shown.set(o, (shown.get(o) || 0) + n);
        }
        const order = [...shown.entries()].sort((a, b) => b[1] - a[1]).map(x => x[0]);
        const cats = order.map(code => ({key: code, label: ownerLabel(code), slot: ownerSlot(code)}));
        cats.push({key: 'OTHER', label: 'Другие организаторы', slot: 'other'});
        cats.push({key: 'NONE', label: 'Организатор не указан', slot: 'none'});
        const catOf = (o, year) => !o ? 'NONE' : (yearTop.get(year).has(o) ? o : 'OTHER');

        const years = new Map();
        if (range) {
            for (let y = range[0]; y <= range[1]; y++) years.set(y, {year: y, total: 0, days: 0, parts: {}});
        }
        for (const p of points) {
            if (!years.has(p.year)) years.set(p.year, {year: p.year, total: 0, days: 0, parts: {}});
            const y = years.get(p.year);
            y.total += p.n;
            y.days++;
            const dayCats = new Set();
            for (const [o, n] of shares(p)) {
                const c = catOf(o, p.year);
                const part = y.parts[c] || (y.parts[c] = {n: 0, days: 0});
                part.n += n;
                if (!dayCats.has(c)) {
                    dayCats.add(c);
                    part.days++;
                }
            }
        }
        const list = [...years.values()].sort((a, b) => a.year - b.year);
        const catTotals = {};
        for (const y of list) for (const [c, part] of Object.entries(y.parts)) catTotals[c] = (catTotals[c] || 0) + part.n;
        return {
            cats: cats, years: list, catTotals: catTotals,
            total: list.reduce((s, y) => s + y.total, 0),
            days: list.reduce((s, y) => s + y.days, 0)
        };
    }

    /* ============================ вывод ============================ */

    // Цвета частей: owners - организаторы по порядку (первые восемь проверены на
    // различимость, в том числе при дальтонизме; дальше - по кругу), other -
    // «Другие организаторы», none - «Организатор не указан». Для тёмной темы - свои ступени.
    const ATT_COLORS = {
        light: {
            owners: ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#6a4ce2', '#008a17', '#ec4647',
                '#00808f', '#a05a2c', '#8f6bb5', '#5c7a29', '#b8336a', '#4f6d7a', '#c99a2e', '#3d348b',
                '#d1495b', '#00a6a6', '#8a5a83', '#6b8f71'],
            other: '#7d848c', none: '#e3e6e9', noneLine: '#a9afb5',
        },
        dark: {
            owners: ['#338ced', '#e76624', '#00a888', '#d28e05', '#e24d8b', '#9887ef', '#0aac23', '#eb6263',
                '#1fa3b3', '#c47a45', '#b08fd6', '#86a94a', '#d65a8a', '#7a98a6', '#d8ad4a', '#7a70d0',
                '#e0707f', '#33c1c1', '#b585ad', '#93b89a'],
            other: '#8d949c', none: '#2c312d', noneLine: '#5f6660',
        },
    };

    // «Организатор не указан» - штриховка, чтобы не путать с серыми «Другими».
    function hatch(base, line) {
        const c = document.createElement('canvas');
        c.width = c.height = 8;
        const g = c.getContext('2d');
        g.fillStyle = base;
        g.fillRect(0, 0, 8, 8);
        g.strokeStyle = line;
        g.lineWidth = 1.5;
        g.beginPath();
        for (const o of [-8, 0, 8]) {
            g.moveTo(o, 8);
            g.lineTo(o + 8, 0);
        }
        g.stroke();
        return g.createPattern(c, 'repeat');
    }

    function catColor(palette, slot) {
        if (typeof slot === 'number') return palette.owners[slot % palette.owners.length];
        if (slot === 'none') return hatch(palette.none, palette.noneLine);
        return palette[slot];
    }

    function isDark() {
        return document.documentElement.classList.contains('o-dark');
    }

    function cssVar(name, fallback) {
        return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || fallback;
    }

    // Сумма года над столбцом (если столбец достаточно широкий).
    const totalsPlugin = {
        id: 'attendanceTotals',
        afterDatasetsDraw(chart) {
            const meta = chart.getDatasetMeta(0);
            if (!meta.data.length || meta.data[0].width < 26) return;
            const ctx = chart.ctx;
            ctx.save();
            ctx.font = '600 11px ' + getComputedStyle(document.body).fontFamily;
            ctx.fillStyle = cssVar('--o-text', '#1e2620');
            ctx.textAlign = 'center';
            ctx.textBaseline = 'bottom';
            const yScale = chart.scales.y;
            attData.years.forEach((yr, i) => {
                let sum = 0;
                chart.data.datasets.forEach((ds, j) => {
                    if (chart.isDatasetVisible(j)) sum += ds.data[i] || 0;
                });
                if (sum) ctx.fillText(nf.format(Math.round(sum)), meta.data[i].x, yScale.getPixelForValue(sum) - 4);
            });
            ctx.restore();
        }
    };

    function chartColors(chart) {
        const palette = isDark() ? ATT_COLORS.dark : ATT_COLORS.light;
        chart.data.datasets.forEach((ds, i) => {
            ds.backgroundColor = catColor(palette, attData.cats[i].slot);
        });
        const ink = cssVar('--o-text', '#1e2620');
        const muted = cssVar('--o-text-muted', '#6a7468');
        const grid = cssVar('--o-border-soft', '#e9ede4');
        const o = chart.options;
        o.plugins.title.color = ink;
        o.plugins.legend.labels.color = ink;
        o.scales.x.ticks.color = muted;
        o.scales.y.ticks.color = muted;
        o.scales.y.grid.color = grid;
        o.scales.x.grid.color = grid;
    }

    // Вид спорта (второй переключатель); all - все вместе.
    const ATT_SPORTS = {
        run: {button: 'Бег', title: 'бег'},
        velo: {button: 'Вело', title: 'вело'},
        ski: {button: 'Лыжи', title: 'лыжи'},
        all: {button: 'Все вместе', title: ''},
    };

    // Два вида: участники (поле starters) и старты (стартовые дни).
    const ATT_MODES = {
        people: {
            button: 'Участники',
            title: 'Посещаемость стартов у организаторов (участников за год)',
            unit: n => plural(n, 'участник', 'участника', 'участников'),
        },
        starts: {
            button: 'Старты',
            title: 'Стартовых дней за год (по организаторам)',
            unit: n => plural(n, 'стартовый день', 'стартовых дня', 'стартовых дней'),
        },
    };

    function summaryHtml(d, mode) {
        const last = d.years[d.years.length - 1];
        const best = d.years.reduce((a, b) => b.total > a.total ? b : a);
        const now = new Date();
        const lastNote = last.year === now.getFullYear()
            ? ' (по ' + now.toLocaleDateString('ru-RU', {day: 'numeric', month: 'long'}) + ')' : '';
        const share = d.total ? Math.round((d.catTotals.NONE || 0) * 100 / d.total) : 0;
        const unit = ATT_MODES[mode].unit;
        let html = `<strong>Рекорд: ${nf.format(best.total)} ${unit(best.total)} в ${best.year} году. ` +
            `В ${last.year} году${lastNote}: ${nf.format(last.total)}. ` +
            `Всего за ${d.years.length} ${plural(d.years.length, 'год', 'года', 'лет')}: ${nf.format(d.total)} ${unit(d.total)}` +
            (mode === 'people' ? `, ${nf.format(d.days)} ${plural(d.days, 'стартовый день', 'стартовых дня', 'стартовых дней')}` : '') +
            '.</strong><br />Рогейны не учтены. ';
        html += mode === 'people'
            ? `Организатор не указан у ${share}% участий. Ранние годы совсем неполные: протоколы есть далеко не у всех стартов.`
            : `Организатор не указан у ${share}% дней.`;
        return html;
    }

    function chartConfig(d, mode, sport) {
        const narrow = window.innerWidth < 700;
        const unit = ATT_MODES[mode].unit;
        return {
            type: 'bar',
            data: {
                labels: d.years.map(y => String(y.year)),
                datasets: d.cats.map(c => ({
                    label: c.label,
                    data: d.years.map(y => y.parts[c.key] ? y.parts[c.key].n : 0),
                    borderWidth: 0,
                    borderSkipped: false,
                    categoryPercentage: 0.8,
                    barPercentage: 0.9,
                }))
            },
            options: {
                onClick: (event, elements) => {
                    if (!attCalendarPage || !elements.length) return;
                    const year = d.years[elements[0].index]?.year;
                    if (!year) return;
                    const y = year < ATT_EARLY_BEFORE ? 'EARLY' : String(year);
                    window.open(attCalendarPage + '?startYear=' + y + '&local=1', '_blank', 'noopener'); // только местные
                },
                onHover: (event, elements) => {
                    event.native.target.style.cursor = attCalendarPage && elements.length ? 'pointer' : 'default';
                },
                aspectRatio: narrow ? 0.9 : 2.4,
                interaction: {mode: 'index', intersect: false},
                layout: {padding: {top: 16}},
                scales: {
                    x: {stacked: true, grid: {display: false}, ticks: {font: {size: 12}, maxRotation: 0, autoSkipPadding: 6}},
                    y: {
                        stacked: true, beginAtZero: true,
                        ticks: {font: {size: 12}, callback: v => v >= 1000 ? nf.format(v / 1000) + ' тыс.' : nf.format(v)}
                    }
                },
                plugins: {
                    title: {
                        display: true,
                        text: ATT_SPORTS[sport].title
                            ? ATT_MODES[mode].title.replace(':', ' (' + ATT_SPORTS[sport].title + '):')
                            : ATT_MODES[mode].title,
                        font: {size: 15, weight: '600'},
                    },
                    legend: {position: 'top', labels: {boxWidth: 14, font: {size: 12}}},
                    tooltip: {
                        itemSort: (a, b) => b.datasetIndex - a.datasetIndex,
                        filter: item => item.raw > 0,
                        callbacks: {
                            title: items => items.length ? items[0].label + ' год' : '',
                            label: item => {
                                const value = ` ${item.dataset.label}: ${nf.format(Math.round(item.raw))}`;
                                if (mode !== 'people') return value;
                                const part = d.years[item.dataIndex].parts[d.cats[item.datasetIndex].key];
                                return value + ` (${part.days} ${plural(part.days, 'день', 'дня', 'дней')})`;
                            },
                            footer: items => {
                                if (!items.length) return '';
                                const yr = d.years[items[0].dataIndex];
                                return `Всего: ${nf.format(yr.total)} ${unit(yr.total)}` + (mode === 'people'
                                    ? `, ${yr.days} ${plural(yr.days, 'стартовый день', 'стартовых дня', 'стартовых дней')}` : '');
                            }
                        }
                    }
                }
            },
            plugins: [totalsPlugin]
        };
    }

    // opts (необязательно): {region: 'MSK', localSources: ['mskEvents2026', ...],
    // otherSources: [...], calendarPage: null} - по умолчанию СПб, как в calendar.html.
    function initAttendanceChart(canvasId, summaryId, opts = {}) {
        attRegion = opts.region || attRegion;
        attLocalSources = opts.localSources || attLocalSources;
        attOtherSources = opts.otherSources || attOtherSources;
        if (opts.calendarPage !== undefined) attCalendarPage = opts.calendarPage;
        const canvas = document.getElementById(canvasId);
        if (!canvas || typeof Chart === 'undefined') return;
        const points = attPoints = collectPoints();
        if (!points.people.length) return;
        // годы - как у участников всех видов; старты - за те же годы
        const all = buildData(points.people);
        const range = [all.years[0].year, all.years[all.years.length - 1].year];
        const cache = {};
        const dataFor = (mode, sport) => {
            const key = mode + '/' + sport;
            if (!cache[key]) {
                const list = points[mode === 'people' ? 'people' : 'starts']
                    .filter(p => p.year >= range[0] && p.year <= range[1] && (sport === 'all' || p.sport === sport));
                cache[key] = buildData(list, range);
            }
            return cache[key];
        };
        dataFor('people', 'all');   // первым - чтобы цвета раздавались по участникам всех видов
        const summary = summaryId && document.getElementById(summaryId);

        // переключатели над диаграммой (классы bootstrap): что показывать и вид спорта
        const group = (attr, label, items) =>
            `<div class="btn-group btn-group-sm mx-2 mb-1" role="group" aria-label="${label}">` +
            Object.entries(items).map(([key, m]) =>
                `<button type="button" class="btn btn-outline-secondary" data-${attr}="${key}">${m.button}</button>`).join('') +
            '</div>';
        const bar = document.createElement('div');
        bar.className = 'text-center mb-2';
        bar.innerHTML = group('mode', 'Что показывать', ATT_MODES) + group('sport', 'Вид спорта', ATT_SPORTS);
        canvas.parentNode.insertBefore(bar, canvas);

        const state = {mode: 'people', sport: 'all'};
        let chart = null;
        const show = () => {
            attData = dataFor(state.mode, state.sport);
            if (chart) chart.destroy();
            chart = new Chart(canvas, chartConfig(attData, state.mode, state.sport));
            chartColors(chart);
            chart.update();
            if (summary) summary.innerHTML = summaryHtml(attData, state.mode);
            bar.querySelectorAll('button').forEach(b => {
                const on = b.dataset.mode ? b.dataset.mode === state.mode : b.dataset.sport === state.sport;
                b.classList.toggle('active', on);
                b.setAttribute('aria-pressed', on ? 'true' : 'false');
            });
        };
        bar.addEventListener('click', ev => {
            const b = ev.target.closest('button');
            if (!b || b.classList.contains('active')) return;
            if (b.dataset.mode) state.mode = b.dataset.mode;
            else if (b.dataset.sport) state.sport = b.dataset.sport;
            else return;
            show();
        });
        show();
        // смена темы (js/theme-toggle.js ставит класс на <html>) - перекрасить
        new MutationObserver(() => {
            chartColors(chart);
            chart.update();
        }).observe(document.documentElement, {attributes: true, attributeFilter: ['class']});
    }

    // Те же данные для других блоков страницы (js/results-stat.js): {people: участники
    // по стартовым дням, starts: стартовые дни календаря}; считаются один раз.
    initAttendanceChart.points = () => attPoints || (attPoints = collectPoints());

    return initAttendanceChart;
})();
