/* =====================================================================
   results-stat.js — общие числа и круговые диаграммы по результатам
   стартов на charts-spb.html.

   На лету, из полей starters / finishers календаря (те же данные и правила,
   что у диаграммы посещаемости, js/attendance-chart.js): стартовые дни,
   результаты, самый массовый старт.

   Из data/results-stat.json (его заранее делает tools/build_results_stat.py
   по JSON протоколов, имён в нём нет): число спортсменов, самый большой
   возраст, распределение по возрасту и полу. Нет файла — этих частей нет.

   Подключение: после attendance-chart.js и вызова initAttendanceChart;
   на странице — пустой блок, затем initResultsStat(id блока).
   ===================================================================== */

const initResultsStat = (() => {
    const DATA_URL = 'data/results-stat.json';
    const nf = new Intl.NumberFormat('ru-RU');

    // Возраст — ступени одного цвета от младших к старшим, пол — два цвета диаграммы посещаемости.
    const COLORS = {
        light: {
            ages: ['#7bb0f1', '#609ce4', '#4488d8', '#2874c9', '#0e61b4', '#045098', '#033f7a', '#022f5e'],
            sex: ['#257de0', '#f47230'], unknown: '#c3c8cd',
        },
        dark: {
            ages: ['#d6e8fc', '#b6d4f8', '#96bff2', '#76a9ea', '#5792df', '#407bc9', '#3266ad', '#275290'],
            sex: ['#338ced', '#e76624'], unknown: '#5f6660',
        },
    };

    const isDark = () => document.documentElement.classList.contains('o-dark');
    const cssVar = (name, fallback) =>
        getComputedStyle(document.documentElement).getPropertyValue(name).trim() || fallback;
    const percent = (n, total) => {
        const p = n * 100 / total;
        return (p > 0 && p < 1 ? '<1' : Math.round(p)) + '%';
    };
    const dateText = iso => iso.split('-').reverse().join('.');
    const eventLink = (id, date) => `<a href="event.html?id=${encodeURIComponent(id)}">${dateText(date)}</a>`;

    function plural(n, one, few, many) {
        const m10 = n % 10, m100 = n % 100;
        if (m10 === 1 && m100 !== 11) return one;
        if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return few;
        return many;
    }

    function tile(value, title, note) {
        return `<div class="col-6 col-md mb-3"><div class="h3 mb-0">${value}</div><strong>${title}</strong>` +
            `<br /><small>${note || ''}</small></div>`;
    }

    function tilesHtml(points, stat) {
        const people = points.people;
        const sum = f => people.reduce((s, p) => s + (p[f] || 0), 0);
        const best = people.reduce((a, b) => b.n > a.n ? b : a);
        const first = Math.min(...people.map(p => p.year));
        const inCalendar = points.starts.filter(p => p.year >= first).length;
        const tiles = [
            tile(nf.format(people.length), 'стартовых дней', `с протоколами, всего в календаре ${nf.format(inCalendar)}`),
        ];
        if (stat) tiles.push(tile(nf.format(stat.athletes.total), 'спортсменов',
            `мужчин ${nf.format(stat.athletes.m)}, женщин ${nf.format(stat.athletes.f)}`));
        tiles.push(tile(nf.format(sum('finishers')), 'результатов', `стартовало ${nf.format(sum('n'))}`));
        tiles.push(tile(nf.format(best.n), 'больше всего на старте', (best.name ? best.name + ', ' : '') + (best.id ? eventLink(best.id, best.date) : dateText(best.date))));
        if (stat && stat.maxAge) {
            const age = stat.maxAge.age;
            tiles.push(tile(`${age} ${plural(age, 'год', 'года', 'лет')}`, 'самый старший участник',
                eventLink(stat.maxAge.event, stat.maxAge.date)));
        }
        return `<div class="row justify-content-center text-center">${tiles.join('')}</div>`;
    }

    // Проценты на частях диаграммы (мелкие части — только в легенде и подсказке).
    const labelsPlugin = {
        id: 'resultsStatLabels',
        afterDatasetsDraw(chart) {
            const ctx = chart.ctx;
            const data = chart.data.datasets[0].data;
            const total = data.reduce((a, b) => a + b, 0);
            ctx.save();
            ctx.font = '600 13px ' + getComputedStyle(document.body).fontFamily;
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            chart.getDatasetMeta(0).data.forEach((arc, i) => {
                if (!chart.getDataVisibility(i) || data[i] < total * 0.05) return;
                const angle = (arc.startAngle + arc.endAngle) / 2;
                const r = arc.outerRadius * 0.72;
                ctx.fillStyle = textOn(chart.data.datasets[0].backgroundColor[i]);
                ctx.fillText(percent(data[i], total), arc.x + Math.cos(angle) * r, arc.y + Math.sin(angle) * r);
            });
            ctx.restore();
        }
    };

    // Чёрный или белый текст — что контрастнее на этом цвете.
    function textOn(hex) {
        const [r, g, b] = [1, 3, 5].map(i => {
            const c = parseInt(hex.substr(i, 2), 16) / 255;
            return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
        });
        return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.18 ? '#101410' : '#ffffff';
    }

    function paint(chart, kind) {
        const c = isDark() ? COLORS.dark : COLORS.light;
        chart.data.datasets[0].backgroundColor = kind === 'ages' ? c.ages : [...c.sex, c.unknown];
        chart.data.datasets[0].borderColor = cssVar('--o-bg', '#ffffff');
        chart.options.plugins.title.color = cssVar('--o-text', '#1e2620');
        chart.options.plugins.legend.labels.color = cssVar('--o-text', '#1e2620');
        chart.update();
    }

    function pie(canvas, kind, title, rows) {
        const total = rows.reduce((s, r) => s + r.n, 0);
        const chart = new Chart(canvas, {
            type: 'pie',
            data: {
                labels: rows.map(r => `${r.label} — ${percent(r.n, total)}`),
                datasets: [{data: rows.map(r => r.n), borderWidth: 2}],
            },
            options: {
                plugins: {
                    title: {display: true, text: title, font: {size: 15, weight: '600'}},
                    legend: {position: 'bottom', labels: {boxWidth: 14, font: {size: 12}}},
                    tooltip: {callbacks: {label: item => ` ${nf.format(item.raw)} ${plural(item.raw, 'участие', 'участия', 'участий')}`}},
                },
            },
            plugins: [labelsPlugin],
        });
        paint(chart, kind);
        return chart;
    }

    async function loadStat() {
        try {
            const res = await fetch(DATA_URL, {cache: 'no-cache'});
            const stat = res.ok ? await res.json() : null;
            return stat && stat.format === 'o-maps-results-stat' ? stat : null;
        } catch (e) {
            return null;            // файла нет — остаются числа из календаря
        }
    }

    return async function initResultsStat(boxId) {
        const box = document.getElementById(boxId);
        if (!box || typeof Chart === 'undefined') return;
        const points = initAttendanceChart.points();
        if (!points.people.length) return;
        const stat = await loadStat();
        box.innerHTML = tilesHtml(points, stat);
        if (!stat) return;

        box.insertAdjacentHTML('beforeend',
            '<div class="charts-grid mb-3">' +
            '<section class="chart-card"><div class="chart-container"><canvas></canvas></div>' +
            `<p class="stat_result_article">Возраст известен у ${percent(stat.entries - stat.ageUnknown, stat.entries)} участий.</p></section>` +
            '<section class="chart-card"><div class="chart-container"><canvas></canvas></div>' +
            '<p class="stat_result_article">Считается каждое участие: кто стартует чаще, тот учтён больше раз.</p></section>' +
            '</div>' +
            `<p class="stat_result_article mb-5">Спортсмены, возраст и пол — по протоколам на ${dateText(stat.updated)}. Рогейны не учтены. ` +
            'Число спортсменов приблизительное: полные тёзки одного года рождения считаются одним человеком, сменившие фамилию — двумя.</p><br /><br />');
        const [agesCanvas, sexCanvas] = box.querySelectorAll('canvas');
        const sex = [{label: 'мужчины', n: stat.sex.m}, {label: 'женщины', n: stat.sex.f}];
        if (stat.sex.unknown) sex.push({label: 'не ясно', n: stat.sex.unknown});
        const charts = [
            [pie(agesCanvas, 'ages', 'Участники по возрасту, лет', stat.ages), 'ages'],
            [pie(sexCanvas, 'sex', 'Участники по полу', sex), 'sex'],
        ];
        // смена темы (js/theme-toggle.js ставит класс на <html>) — перекрасить
        new MutationObserver(() => charts.forEach(([chart, kind]) => paint(chart, kind)))
            .observe(document.documentElement, {attributes: true, attributeFilter: ['class']});
    };
})();
