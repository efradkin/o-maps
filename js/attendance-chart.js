/* =====================================================================
   attendance-chart.js — диаграмма посещаемости местных стартов по годам
   на charts-spb.html (Chart.js, как остальные диаграммы страницы).

   Столбец — год, высота — сколько стартовало (поле starters записей
   календаря; его ставит tools/convert_results.py). Части столбца —
   пять организаторов (owners) с наибольшим числом участников за все
   годы, «другие» и «не указан». Всё считается при открытии страницы.
   Организаторы старта — owner записи (он переопределяет остальное), без
   него — owner её стартов (js/starts.js), без них — от общей записи (у
   записи дня); если организаторов несколько, участники делятся поровну.

   Местные записи — как галочка «местные» calendar.html: записи файлов
   calendar-YYYY.js, calendar-early.js, calendar-other-2026.js, записи
   с region: 'SPB' из остальных календарей и записи дней (parent) таких
   записей. Записи с одинаковым id считаются один раз. Рогейны не учтены.

   Многодневка: числа берутся у записей дней, у общей записи — только
   на даты, которых нет у дней (как вкладка «Участники» start.html).

   Подключение: до этого файла — Chart.js, owners.js, starts.js и все
   календари из ATT_LOCAL_SOURCES и ATT_OTHER_SOURCES; на странице —
   <canvas> и <p> для итогов, затем initAttendanceChart(id canvas, id p).
   Для другого региона — третий аргумент {region, localSources, otherSources}.
   ===================================================================== */

// Всё внутри функции: на charts-spb.html много своих глобальных имён.
// Наружу выходит только initAttendanceChart.
const initAttendanceChart = (() => {
    const ATT_TOP = 5;

    /* Короткие названия для легенды; остальные — title или name из owners.js. */
    const ATT_SHORT_NAMES = {
        SFSO_SPB: 'Федерация ориентирования СПб',
        SFSO_LO: 'Федерация ориентирования ЛО',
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

    const nf = new Intl.NumberFormat('ru-RU');
    let attData = null;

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

        const local = records.filter(r => isLocal(r) && (r.evt.starters !== undefined || r.evt.finishers !== undefined));
        // даты, на которые есть числа у записей дней, - по id общей записи
        const dayDates = new Map();
        for (const r of local) {
            if (!parentOf(r)) continue;
            const set = dayDates.get(r.evt.parent) || new Set();
            for (const row of rowsOf(r.evt)) set.add(String(row.date || r.evt.date || '').substring(0, 10));
            dayDates.set(r.evt.parent, set);
        }
        const points = [];
        for (const r of local) {
            if (typesOf(r).some(t => String(t).includes('ROGAINE'))) continue;
            const covered = r.evt.id ? dayDates.get(r.evt.id) : null;
            for (const row of rowsOf(r.evt)) {
                const date = String(row.date || r.evt.date || '').substring(0, 10);
                if (covered && (!date || row.key === '?' || covered.has(date))) continue;
                const n = row.starters ?? row.finishers;
                if (!/^\d{4}-/.test(date) || !n) continue;
                points.push({year: +date.substring(0, 4), n: n, owners: [...new Set(ownersOf(r))]});
            }
        }
        return points;
    }

    function ownerLabel(code) {
        if (ATT_SHORT_NAMES[code]) return ATT_SHORT_NAMES[code];
        const o = (globalValue('owners') || {})[code];
        if (!o) return code;
        const names = [o.title, o.name].filter(Boolean).map(t => plainText(t).replace(/\s*\([^)]*\)\s*$/, ''));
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

    function buildData(points) {
        const totals = new Map();
        for (const p of points) {
            for (const [o, n] of shares(p)) if (o) totals.set(o, (totals.get(o) || 0) + n);
        }
        const top = [...totals.entries()].sort((a, b) => b[1] - a[1]).slice(0, ATT_TOP).map(x => x[0]);
        const cats = top.map((code, i) => ({
            key: code, label: ownerLabel(code), slot: i
        }));
        cats.push({key: 'OTHER', label: 'Другие организаторы', slot: 5});
        cats.push({key: 'NONE', label: 'Организатор не указан', slot: 6});
        const catOf = o => top.includes(o) ? o : (o ? 'OTHER' : 'NONE');

        const years = new Map();
        for (const p of points) {
            if (!years.has(p.year)) years.set(p.year, {year: p.year, total: 0, days: 0, parts: {}});
            const y = years.get(p.year);
            y.total += p.n;
            y.days++;
            const dayCats = new Set();
            for (const [o, n] of shares(p)) {
                const c = catOf(o);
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

    // Цвета частей: 5 организаторов, «другие», «не указан»; для тёмной темы - свои ступени.
    const ATT_COLORS = {
        light: ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#8a9099', '#c9ced4'],
        dark: ['#338ced', '#e76624', '#00a888', '#d28e05', '#e24d8b', '#7d848c', '#4a5049'],
    };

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
            ds.backgroundColor = palette[attData.cats[i].slot];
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

    function summaryHtml(d) {
        const last = d.years[d.years.length - 1];
        const best = d.years.reduce((a, b) => b.total > a.total ? b : a);
        const now = new Date();
        const lastNote = last.year === now.getFullYear()
            ? ' (по ' + now.toLocaleDateString('ru-RU', {day: 'numeric', month: 'long'}) + ')' : '';
        const share = d.total ? Math.round((d.catTotals.NONE || 0) * 100 / d.total) : 0;
        return `<strong>Рекорд: ${nf.format(best.total)} участников в ${best.year} году. ` +
            `В ${last.year} году${lastNote}: ${nf.format(last.total)}. ` +
            `Всего за ${d.years.length} ${plural(d.years.length, 'год', 'года', 'лет')}: ${nf.format(d.total)}, ` +
            `${nf.format(d.days)} ${plural(d.days, 'стартовый день', 'стартовых дня', 'стартовых дней')}.</strong><br />` +
            `Рогейны не учтены. Организатор не указан у ${share}% участий. Ранние годы неполные: протоколы есть не у всех стартов.`;
    }

    // opts (необязательно): {region: 'MSK', localSources: ['mskEvents2026', ...],
    // otherSources: [...]} - по умолчанию СПб, как в calendar.html.
    function initAttendanceChart(canvasId, summaryId, opts = {}) {
        attRegion = opts.region || attRegion;
        attLocalSources = opts.localSources || attLocalSources;
        attOtherSources = opts.otherSources || attOtherSources;
        const canvas = document.getElementById(canvasId);
        if (!canvas || typeof Chart === 'undefined') return;
        const points = collectPoints();
        if (!points.length) return;
        attData = buildData(points);
        const d = attData;
        const narrow = window.innerWidth < 700;
        const chart = new Chart(canvas, {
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
                        text: 'Посещаемость местных стартов: участников за год',
                        font: {size: 15, weight: '600'},
                    },
                    legend: {position: 'top', labels: {boxWidth: 14, font: {size: 12}}},
                    tooltip: {
                        itemSort: (a, b) => b.datasetIndex - a.datasetIndex,
                        filter: item => item.raw > 0,
                        callbacks: {
                            title: items => items.length ? items[0].label + ' год' : '',
                            label: item => {
                                const yr = d.years[item.dataIndex];
                                const part = yr.parts[d.cats[item.datasetIndex].key];
                                return ` ${item.dataset.label}: ${nf.format(Math.round(item.raw))} (${part.days} ` +
                                    `${plural(part.days, 'день', 'дня', 'дней')})`;
                            },
                            footer: items => {
                                if (!items.length) return '';
                                const yr = d.years[items[0].dataIndex];
                                return `Всего: ${nf.format(yr.total)}, ${yr.days} ` +
                                    plural(yr.days, 'стартовый день', 'стартовых дня', 'стартовых дней');
                            }
                        }
                    }
                }
            },
            plugins: [totalsPlugin]
        });
        chartColors(chart);
        chart.update();
        // смена темы (js/theme-toggle.js ставит класс на <html>) - перекрасить
        new MutationObserver(() => {
            chartColors(chart);
            chart.update();
        }).observe(document.documentElement, {attributes: true, attributeFilter: ['class']});

        const summary = summaryId && document.getElementById(summaryId);
        if (summary) summary.innerHTML = summaryHtml(d);
    }

    return initAttendanceChart;
})();
