/*
 * start-participants.js — вкладка «Участники» на страницах старта
 * (start.html и start-details.html): посещаемость по годам, в среднем и по дням.
 *
 * Данные — только поля записей календаря starters / finishers (их ставит
 * tools/convert_results.py; разбор см. eventParticipantsRows в js/utils.js).
 * Файлы результатов страница не читает.
 *
 * Диаграмма: ось X — годы, в году рядом столбцы по стартам (дням) в порядке
 * дат, между годами зазор. Высота столбца — сколько стартовало; нижняя тёмная часть — сколько
 * с результатом. Если у старта только одно число — столбец одного цвета.
 * Переключатель «по годам» / «по дням»: по годам — один столбец на год, сумма
 * всех стартов года (так открывается). Между ними «в среднем»: один столбец
 * на год, средняя посещаемость старта (этапа) года - например, этапы 200, 300
 * и 700 дают 400. Под диаграммой — таблица (свёрнута).
 *
 * Записи старта — с этим кодом в поле start и их записи дней (parent).
 * Многодневка с общей записью и записями дней: берутся числа записей дней,
 * у общей записи — только старты на даты, которых нет у дней (ничего дважды).
 *
 * Chart.js (js/ext/chart-4.4.8.js) загружается, только когда вкладку открыли.
 * Подключение: initStartParticipants(код старта) до выбора начальной вкладки;
 * вкладка появляется, только если есть хоть одно число. ?tab=participants
 * открывает её сразу.
 */

const START_PARTICIPANTS_CHART_SRC = 'js/ext/chart-4.4.8.js';

// Старты (дни) с числами: [{year, date, label, starters, finishers, evt}] по возрастанию даты.
function collectStartParticipants(code, events) {
    const seen = new Set();
    const own = [];
    for (const e of events) {
        if (checkStartMap(code, e) && !seen.has(e)) {
            seen.add(e);
            own.push(e);
        }
    }
    const ids = new Set(own.map(e => e.id).filter(Boolean));
    // записи дней, у которых поле start забыто, - по parent
    for (const e of events) {
        if (e.parent && ids.has(e.parent) && !seen.has(e)) {
            seen.add(e);
            own.push(e);
        }
    }
    // Даты, на которые есть числа у записей дней, - по id общей записи.
    // У общей записи берутся только старты на другие даты (бывает, что записи
    // одного из дней нет, а его числа есть у общей записи).
    const dayDates = {};
    for (const e of own) {
        if (!e.parent || !hasEventParticipants(e)) continue;
        const dates = (dayDates[e.parent] ??= new Set());
        for (const r of eventParticipantsRows(e)) dates.add(r.date ?? e.date);
    }
    const byId = new Set();
    const points = [];
    for (const e of own) {
        if (!hasEventParticipants(e)) continue;
        if (e.id) {
            if (byId.has(e.id)) continue; // одна запись в двух календарях
            byId.add(e.id);
        }
        const covered = e.id ? dayDates[e.id] : null;
        for (const r of eventParticipantsRows(e)) {
            const date = r.date ?? e.date ?? null;
            if (covered && (!date || r.key === '?' || covered.has(date))) continue;
            const year = date ? Number(date.substring(0, 4)) : (e.year ? Number(e.year) : null);
            if (!year) continue;
            points.push({
                year: year,
                date: date ?? String(year),
                label: r.key ? participantsKeyLabel(r.key) : (date ? participantsKeyLabel(date) : String(year)),
                starters: r.starters,
                finishers: r.finishers,
                evt: e
            });
        }
    }
    points.sort((a, b) => a.date.localeCompare(b.date) || a.label.localeCompare(b.label));
    return points;
}

// Режим «по годам»: один «старт» на год, числа - суммы (null - поля нет ни у одного дня).
function participantsByYear(points) {
    const perYear = new Map();
    for (const p of points) {
        if (!perYear.has(p.year)) perYear.set(p.year, []);
        perYear.get(p.year).push(p);
    }
    return [...perYear.entries()].map(([year, list]) => {
        const total = sumParticipants(list);
        return {
            year: year, date: String(year), label: String(year), days: list.length,
            starters: total.starters, finishers: total.finishers, evt: null
        };
    });
}

// Режим «в среднем»: один «старт» на год, числа - среднее по стартам (дням) года,
// у каждого поля - по тем стартам, где оно есть (округлено до целого).
function participantsAverageByYear(points) {
    return participantsByYear(points).map(y => {
        const list = points.filter(p => p.year === y.year);
        const avg = field => {
            const vals = list.map(p => p[field]).filter(v => v !== null && v !== undefined);
            return vals.length ? Math.round(vals.reduce((a, v) => a + v, 0) / vals.length) : null;
        };
        return {...y, starters: avg('starters'), finishers: avg('finishers'), avg: true};
    });
}

function loadChartJs() {
    if (typeof Chart !== 'undefined') return Promise.resolve();
    return new Promise((resolve, reject) => {
        const s = document.createElement('script');
        s.src = START_PARTICIPANTS_CHART_SRC;
        s.onload = () => resolve();
        s.onerror = () => reject(new Error('не загрузился ' + START_PARTICIPANTS_CHART_SRC));
        document.head.appendChild(s);
    });
}

function participantsChartColors() {
    const dark = document.documentElement.classList.contains('o-dark');
    return {
        finishers: dark ? '#6fbf85' : '#2f7d46',
        starters: dark ? '#3b5a44' : '#b7dcc0',
        text: getComputedStyle(document.body).color,
        grid: dark ? 'rgba(255,255,255,.12)' : 'rgba(0,0,0,.08)'
    };
}

// Диаграмма: одна категория оси X на старт (в режиме «по годам» - на год).
// «По дням»: между годами пустая категория-зазор, годы без чисел пропущены.
// «По годам»: год без чисел - пустое место с подписью.
// Подпись года - под первым стартом года.
// Клик по столбцу: «по дням» - страница события, «по годам» / «в среднем» - календарь СПб
// с этим стартом и годом (startYear; до 2004 года - «Ранние»). Всё - в новой вкладке.
function startCalendarYearUrl(code, year) {
    const y = year < 2004 ? 'EARLY' : String(year);
    return 'calendar.html?startYear=' + y + '&start=' + encodeURIComponent(code);
}

function renderStartParticipantsChart(points, canvasBox, code) {
    const perYear = {};
    for (const p of points) (perYear[p.year] ??= []).push(p);
    const minYear = points[0].year, maxYear = points[points.length - 1].year;
    const cats = []; // {point, label}
    const byDays = points.some(p => p.evt); // режим «по дням»: годы без чисел пропускаем
    for (let y = minYear; y <= maxYear; y++) {
        if (byDays && !perYear[y]) continue;
        const list = perYear[y] ?? [null];
        if (byDays && cats.length) cats.push({point: null, label: ''}); // зазор между годами
        list.forEach((p, i) => cats.push({point: p, label: i === 0 ? String(y) : ''}));
    }
    const slots = cats;

    // Много столбцов - диаграмма шире экрана, прокрутка по горизонтали.
    canvasBox.style.minWidth = (slots.length * 9) + 'px';

    const colors = participantsChartColors();
    const pointOf = index => slots[index]?.point;
    const datasets = [{
        // нижняя часть - с результатом (или единственное число finishers)
        label: 'с результатом',
        data: slots.map(c => c.point ? (c.point.finishers ?? 0) : null),
        backgroundColor: colors.finishers
    }, {
        // верхняя часть - стартовало, но без результата (или единственное число starters)
        label: 'стартовало',
        data: slots.map(c => c.point ? (c.point.starters === null ? 0 : Math.max(0, c.point.starters - (c.point.finishers ?? 0))) : null),
        backgroundColor: colors.starters
    }];
    return new Chart(canvasBox.querySelector('canvas'), {
        type: 'bar',
        data: {labels: slots.map(c => c.label), datasets: datasets},
        options: {
            locale: 'ru-RU',
            maintainAspectRatio: false,
            animation: false,
            interaction: {mode: 'index', intersect: false},
            datasets: {bar: {categoryPercentage: 0.9, barPercentage: 1}},
            scales: {
                x: {
                    stacked: true,
                    grid: {display: false},
                    // «по дням» подписан только первый старт года - без пропусков, при тесноте
                    // подписи встают вертикально; «по годам» - обычный автопропуск
                    ticks: byDays
                        ? {color: colors.text, autoSkip: false, maxRotation: 90, callback: (v, i) => slots[i].label}
                        : {color: colors.text, autoSkip: true, maxRotation: 0}
                },
                y: {stacked: true, beginAtZero: true, ticks: {color: colors.text, precision: 0}, grid: {color: colors.grid}}
            },
            plugins: {
                legend: {display: false},
                tooltip: {
                    displayColors: false,
                    // одна подсказка на столбец; у пустого места - никакой
                    filter: (item, idx) => idx === 0 && !!pointOf(item.dataIndex),
                    callbacks: {
                        title: items => {
                            const p = items.length ? pointOf(items[0].dataIndex) : null;
                            return p ? p.label + (p.label.includes(String(p.year)) ? '' : ' ' + p.year) : '';
                        },
                        label: item => {
                            const p = pointOf(item.dataIndex);
                            if (!p) return '';
                            const lines = [];
                            if (p.starters !== null) lines.push('Стартовало: ' + p.starters);
                            if (p.finishers !== null) {
                                lines.push('С результатом: ' + p.finishers +
                                    (p.starters ? ' (' + Math.round(p.finishers * 100 / p.starters) + '%)' : ''));
                            }
                            return lines;
                        },
                        footer: items => {
                            const p = items.length ? pointOf(items[0].dataIndex) : null;
                            if (!p) return '';
                            if (p.evt) return stripTags(p.evt.name);
                            if (p.avg) return 'в среднем на старт, стартов: ' + p.days;
                            return p.days + ' ' + pluralRu(p.days, 'старт', 'старта', 'стартов');
                        }
                    }
                }
            },
            onClick: (event, elements) => {
                const p = elements.length ? pointOf(elements[0].index) : null;
                if (!p) return;
                if (p.evt) {
                    if (p.evt.id) window.open(eventPageUrl(p.evt), '_blank', 'noopener'); // в новом окне
                } else if (code) {
                    window.open(startCalendarYearUrl(code, p.year), '_blank', 'noopener');
                }
            },
            onHover: (event, elements) => {
                const p = elements.length ? pointOf(elements[0].index) : null;
                event.native.target.style.cursor = (p?.evt ? p.evt.id : p && code) ? 'pointer' : 'default';
            }
        }
    });
}

function buildStartParticipantsTable(points) {
    const num = v => v === null ? '' : v;
    const rows = [...points].reverse().map(p => {
        const name = p.evt.id
            ? `<a href="${eventPageUrl(p.evt)}" target="_self">${p.evt.name}</a>`
            : p.evt.name;
        const pct = p.starters && p.finishers !== null ? Math.round(p.finishers * 100 / p.starters) + '%' : '';
        return `<tr><td>${p.year}</td><td>${htmlEscape(p.label)}</td><td>${name}</td>` +
            `<td class="num">${num(p.starters)}</td><td class="num">${num(p.finishers)}</td><td class="num">${pct}</td></tr>`;
    });
    return '<details><summary>Таблица</summary>' +
        '<table class="table table-sm start-participants-table"><thead><tr>' +
        '<th>Год</th><th>Дата</th><th>Событие</th><th class="num">Стартовало</th><th class="num">С результатом</th><th class="num">%</th>' +
        `</tr></thead><tbody>${rows.join('')}</tbody></table></details>`;
}

// Добавляет вкладку «Участники» (кнопка перед переключателем вида, панель
// в конец .tab-content). Возвращает true, если вкладка добавлена.
function initStartParticipants(code) {
    if (!code || typeof oEvents === 'undefined') return false;
    const points = collectStartParticipants(code, oEvents);
    if (!points.length) return false;
    const tabs = document.querySelector('ul.nav-tabs');
    const content = document.querySelector('.tab-content');
    if (!tabs || !content) return false;

    const li = document.createElement('li');
    li.className = 'nav-item';
    li.setAttribute('role', 'presentation');
    li.id = 'participants-tab-item';
    li.innerHTML = '<button class="nav-link" id="participants-tab" data-bs-toggle="tab" data-bs-target="#participants" type="button" role="tab" aria-controls="participants" aria-selected="false">Участники</button>';
    const switchItem = tabs.querySelector('.start-view-switch')?.closest('li');
    tabs.insertBefore(li, switchItem ?? null);

    const pane = document.createElement('div');
    pane.className = 'tab-pane fade';
    pane.id = 'participants';
    pane.setAttribute('role', 'tabpanel');
    pane.setAttribute('aria-labelledby', 'participants-tab');
    pane.innerHTML =
        '<p class="small mt-2 mb-2">' +
        '<span class="start-participants-key" style="background:' + participantsChartColors().starters + '"></span> стартовало ' +
        '<span class="start-participants-key" style="background:' + participantsChartColors().finishers + '"></span> из них с результатом. ' +
        '</p><div class="btn-group btn-group-sm mb-2" role="group" aria-label="Режим диаграммы">' +
        '<button type="button" class="btn btn-outline-secondary active" data-mode="years" aria-pressed="true">По годам</button>' +
        '<button type="button" class="btn btn-outline-secondary" data-mode="avg" aria-pressed="false">В среднем</button>' +
        '<button type="button" class="btn btn-outline-secondary" data-mode="days" aria-pressed="false">По дням</button></div>' +
        '<p class="text-muted mb-2"><small class="start-participants-hint"></small></p>' +
        '<div style="overflow-x: auto"><div class="start-participants-chart"><canvas></canvas></div></div>' +
        buildStartParticipantsTable(points);
    content.appendChild(pane);

    const HINTS = {
        years: 'Столбец — год, сумма всех стартов года. Нажмите на столбец, чтобы открыть календарь этого года.',
        avg: 'Столбец — год, средняя посещаемость одного старта (этапа) года. Нажмите на столбец, чтобы открыть календарь этого года.',
        days: 'Столбец — один старт (день); в году столбцы по порядку дат. Нажмите на столбец, чтобы открыть событие.'
    };
    let mode = 'years';
    let chart = null;
    const draw = () => {
        if (chart && chart !== 'loading') chart.destroy();
        pane.querySelector('.start-participants-hint').textContent = HINTS[mode];
        const data = mode === 'years' ? participantsByYear(points)
            : mode === 'avg' ? participantsAverageByYear(points) : points;
        chart = renderStartParticipantsChart(data,
            pane.querySelector('.start-participants-chart'), code);
    };
    const render = () => {
        if (chart || !pane.classList.contains('active')) return;
        chart = 'loading';
        loadChartJs()
            .then(draw)
            .catch(e => { chart = null; console.warn('start-participants: ' + e.message); });
    };
    pane.querySelectorAll('button[data-mode]').forEach(btn => btn.addEventListener('click', () => {
        if (btn.dataset.mode === mode) return;
        mode = btn.dataset.mode;
        pane.querySelectorAll('button[data-mode]').forEach(b => {
            b.classList.toggle('active', b === btn);
            b.setAttribute('aria-pressed', String(b === btn));
        });
        if (chart && chart !== 'loading') draw();
    }));
    li.querySelector('button').addEventListener('shown.bs.tab', render);
    // вкладку могли открыть сразу (?tab=participants) - без события Bootstrap
    setTimeout(render, 0);
    return true;
}

// Открыть вкладку «Участники» без Bootstrap (он ещё не загружен): для ?tab=participants.
function activateStartParticipantsTab() {
    const target = document.getElementById('participants-tab');
    if (!target) return false;
    const active = target.closest('ul').querySelector('button.nav-link.active');
    if (active && active !== target) {
        active.classList.remove('active');
        active.setAttribute('aria-selected', 'false');
        document.querySelector(active.dataset.bsTarget)?.classList.remove('show', 'active');
    }
    target.classList.add('active');
    target.setAttribute('aria-selected', 'true');
    document.getElementById('participants').classList.add('show', 'active');
    return true;
}
