/*
 * Форматы показа протоколов (results.html).
 *
 * Протокол из data/results/<год>/<id>.json (формат - в шапке tools/convert_results.py)
 * превращается в самостоятельный HTML-документ. Один и тот же документ показывается
 * на странице results.html (во фрейме) и скачивается файлом, поэтому в нём нет ссылок
 * на стили и скрипты сайта.
 *
 *   resultsTable(cls, isSplit)  - одна группа протокола: колонки, строки, отсечки
 *                                 с перегонами и местами (в JSON хранится только
 *                                 накопленное время);
 *   RESULTS_FORMATS             - форматы: {id: {label, build(doc), filter(win, words)}}.
 *                                 Новый формат - ещё одна запись здесь, страница
 *                                 подхватит её сама.
 *
 * doc: {name, date ('20.12.2026'), race, isSplit, classes, source (подпись источника)}.
 * build(doc) возвращает текст HTML-документа. Группы в документе отмечены атрибутом
 * data-group (кнопка или заголовок группы): по нему страница сохраняет открытую группу
 * при смене протокола и формата.
 * filter(win, words) оставляет в показанном документе (win - окно фрейма) строки, где в
 * фамилии, имени, команде или сведениях есть все слова words (см. resultsFilterWords), и
 * группы с такими строками; пустой список - показать всё. Возвращает {rows, groups} - сколько
 * найдено. В скачанный файл фильтр не попадает: он строится заново из doc.
 *
 * Нужен js/utils-common.js (htmlEscape, pluralRu).
 */

// Статус вместо времени (status в JSON); снят - как пишет SFR.
const RESULTS_STATUS = {
    MP: 'снят', DSQ: 'дискв.', DNF: 'сошёл', DNS: 'не старт.', OT: 'прев. КВ', NR: 'нет рез.'
};
const RESULTS_NOTE = 'Данный протокол не является официальным документом';

// Текст фильтра -> слова для поиска: регистр и «ё» не важны, порядок слов тоже.
function resultsFilterWords(text) {
    return resultsFilterText(text).split(/\s+/).filter(Boolean);
}

function resultsFilterText(text) {
    return String(text ?? '').toLowerCase().replace(/ё/g, 'е');
}

function resultsPad(n) {
    return String(n).padStart(2, '0');
}

// Результат: 723 -> '00:12:03'.
function resultsTime(sec) {
    return resultsPad(Math.floor(sec / 3600)) + ':' + resultsPad(Math.floor(sec / 60) % 60) + ':' + resultsPad(sec % 60);
}

// Отсечка, перегон, отставание: 723 -> '12:03', 3838 -> '63:58' (минуты не переходят в часы, как в SFR).
function resultsShortTime(sec) {
    return Math.floor(sec / 60) + ':' + resultsPad(sec % 60);
}

// Отметки участника punches [[код, время], ...] по местам КП группы: наибольшая общая
// последовательность кодов. Так снятый с пропущенным КП или с лишней отметкой виден в
// общей таблице. Возвращает {cum: [время | null, ...], extra: [отметки не по порядку]}.
function resultsAlignPunches(controls, punches) {
    const n = controls.length, m = punches.length;
    const len = Array.from({length: n + 1}, () => new Array(m + 1).fill(0));
    const same = (i, j) => controls[i] !== null && controls[i] === punches[j][0];
    for (let i = n - 1; i >= 0; i--) {
        for (let j = m - 1; j >= 0; j--) {
            len[i][j] = same(i, j) ? len[i + 1][j + 1] + 1 : Math.max(len[i + 1][j], len[i][j + 1]);
        }
    }
    const cum = new Array(n).fill(null), extra = [];
    let i = 0, j = 0;
    while (j < m) {
        if (i < n && same(i, j) && len[i][j] === len[i + 1][j + 1] + 1) {
            cum[i++] = punches[j++][1];
        } else if (i < n && len[i + 1][j] >= len[i][j + 1]) {
            i++;
        } else {
            extra.push(punches[j++]);
        }
    }
    return {cum: cum, extra: extra};
}

// Места по возрастанию времени в столбце: равное время - равное место.
function resultsPlaces(values) {
    const place = new Map();
    values.filter(v => v !== null).sort((a, b) => a - b)
        .forEach((v, i) => { if (!place.has(v)) place.set(v, i + 1); });
    return values.map(v => v === null ? null : place.get(v));
}

/*
 * Группа протокола -> таблица:
 *   {name, sub, twoNames, free, cols: [{id, title}], rows, legs}
 *   cols - обычные колонки (только те, что в группе есть), rows - [{cells: {id: текст}, punches, extra}],
 *   legs - заголовки отсечек [{n: '1' | 'F', code}],
 *   punches - по строке отсечек: {code, cum, leg, cumPlace, legPlace} | null.
 * free - порядок КП свободный (рогейн, выбор, разные варианты дистанции): в столбцах
 * отметки по порядку взятия, у каждой свой код, места на перегонах не считаются.
 */
function resultsTable(cls, isSplit) {
    const results = cls.results ?? [];
    const has = key => results.some(r => r[key] !== undefined && r[key] !== null);
    const relay = has('leg'), points = has('points');
    const twoNames = has('last') || has('first');
    const free = !cls.controls;

    // --- отсечки
    let legs = [], punches = results.map(() => []), extras = results.map(() => []);
    if (isSplit && (cls.controls || has('punches'))) {
        let cums;
        if (free) {
            cums = results.map(r => (r.punches ?? []).map(p => p[1]));
            const max = cums.reduce((a, c) => Math.max(a, c.length), 0);
            legs = Array.from({length: max}, (_, i) => ({n: String(i + 1), code: null}));
        } else {
            legs = cls.controls.map((code, i) => ({n: String(i + 1), code: code}));
            cums = results.map((r, k) => {
                if (r.splits) return cls.controls.map((_, i) => r.splits[i] ?? null);
                if (!r.punches) return cls.controls.map(() => null);
                const a = resultsAlignPunches(cls.controls, r.punches);
                extras[k] = a.extra;
                return a.cum;
            });
        }
        // финиш - отдельным столбцом; в результат со штрафом входит штраф, перегона из него не получить
        const withFinish = cums.some((c, k) => c.some(v => v !== null) && results[k].time);
        if (withFinish) legs.push({n: 'F', code: null});
        const count = legs.length - (withFinish ? 1 : 0);
        punches = results.map((r, k) => {
            const row = [];
            const cum = cums[k];
            for (let i = 0; i < count; i++) {
                const v = cum[i] ?? null;
                if (v === null) { row.push(null); continue; }
                const prev = i === 0 ? 0 : (cum[i - 1] ?? null);
                row.push({
                    code: free ? (r.punches[i][0] ?? '?') : null, cum: v,
                    leg: prev !== null && v >= prev ? v - prev : null, cumPlace: null, legPlace: null
                });
            }
            if (withFinish) {
                if (r.time && cum.some(v => v !== null)) {
                    const last = cum[(free ? cum.length : count) - 1] ?? null;
                    const fine = !points && r.penalty;
                    row.push({
                        code: null, cum: r.time,
                        leg: last !== null && r.time >= last && !fine ? r.time - last : null, cumPlace: null, legPlace: null
                    });
                } else {
                    row.push(null);
                }
            }
            return row;
        });
        if (!free) {
            legs.forEach((_, i) => {
                const cumPlaces = resultsPlaces(punches.map(row => row[i] ? row[i].cum : null));
                const legPlaces = resultsPlaces(punches.map(row => row[i] ? row[i].leg : null));
                punches.forEach((row, k) => {
                    if (row[i]) { row[i].cumPlace = cumPlaces[k]; row[i].legPlace = legPlaces[k]; }
                });
            });
        }
    }

    // --- обычные колонки
    const cols = [{id: 'no', title: 'п/п'}, {id: 'name', title: 'Фамилия, Имя'}];
    const add = (id, title, show) => { if (show) cols.push({id: id, title: title}); };
    add('year', 'Г.р', has('year'));
    add('rank', 'Разр.', has('rank'));
    add('group', 'Группа', has('group'));
    add('team', 'Команда', has('team'));
    add('info', 'Сведения', has('info'));
    add('bib', 'Номер', has('bib'));
    add('leg', 'Этап', relay);
    add('time', relay ? 'Рез. этапа' : 'Результат', true);
    add('points', 'Очки', points);
    add('penalty', 'Штраф', has('penalty'));
    add('teamTime', 'Рез. команды', has('team_time'));
    add('teamPlace', 'Место команды', has('team_place'));
    add('place', 'Место', !relay || has('place'));
    // отставание - от лучшего времени в зачёте; в эстафете и на очки его нет
    const times = results.filter(r => r.status === 'OK' && r.time).map(r => r.time);
    const best = !relay && !points && times.length ? Math.min(...times) : null;
    add('gap', 'Отст.', best !== null);

    const rows = results.map((r, k) => ({
        cells: {
            no: k + 1,
            name: r.name ?? [r.last, r.first].filter(Boolean).join(' '),
            last: r.last ?? r.name ?? '', first: r.first ?? '',
            members: r.members ?? [],
            year: r.year, rank: r.rank, group: r.group, team: r.team, info: r.info, bib: r.bib, leg: r.leg,
            time: RESULTS_STATUS[r.status] ?? (r.time ? resultsTime(r.time) : ''),
            points: r.points, penalty: r.penalty,
            teamTime: r.team_time ? resultsTime(r.team_time) : '', teamPlace: r.team_place,
            place: r.status === 'NC' ? 'в/к' : r.place,
            gap: best !== null && r.status === 'OK' && r.time > best ? '+' + resultsShortTime(r.time - best) : ''
        },
        punches: punches[k],
        extra: extras[k]
    }));

    const sub = [];
    if (isSplit && cls.controls) sub.push(cls.controls.length + ' КП');
    sub.push(results.length + ' ' + pluralRu(results.length, 'участник', 'участника', 'участников'));
    return {name: cls.name || '—', sub: sub.join(', '), twoNames: twoNames, free: free, cols: cols, rows: rows, legs: legs};
}

// Заголовок отсечки: '#1 (31)', '#1' (кода нет), '#F'.
function resultsLegTitle(leg) {
    return '#' + leg.n + (leg.code !== null && leg.code !== undefined ? ' (' + leg.code + ')' : '');
}

function resultsDocTitle(doc) {
    return [doc.name, doc.race, doc.date].filter(Boolean).join(' - ');
}

// --- SFR-2: новый SFR event centre (группы кнопками, закреплённые колонки) ---------------

const RESULTS_SFR2_CSS = `
:root { --navy: #036; --dark: #024; --row-even: #fec; --border: #ddd; --f-size: 14px; }
body { font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; letter-spacing: -0.03em; font-size: var(--f-size); margin: 0; display: flex; flex-direction: column; height: 100vh; height: 100dvh; color: var(--dark); overflow: hidden; background: #fff; }
header, footer { background: #fff; text-align: center; flex-shrink: 0; position: relative; }
header { padding: 5px; border-bottom: 1px solid var(--border); }
footer { padding: 6px; border-top: 1px solid var(--border); }
header h1 { margin: 6px 100px; font-size: 14px; font-weight: normal; color: var(--navy); }
header p, footer p { margin: 1px 0 0; color: #568; font-size: 12px; }
footer a { color: inherit; }
.print-btn { position: absolute; right: 10px; top: 4px; padding: 6px 12px; cursor: pointer; background: var(--navy); color: #fff; border: none; border-radius: 3px; font-size: 14px; font-family: inherit; }
main { display: flex; flex: 1; overflow: hidden; }
nav { background: #fff; min-width: 120px; display: flex; flex-direction: column; padding: 6px; gap: 4px; overflow-y: auto; flex-shrink: 0; border-right: 1px solid var(--border); }
nav button { padding: 6px 10px; border: 1px solid var(--navy); background: #eee; color: var(--navy); cursor: pointer; border-radius: 4px; text-align: left; white-space: nowrap; font-family: inherit; flex-shrink: 0; }
nav button.active { background: var(--navy); color: #fff; }
.view { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
#gt { background: #eee; padding: 10px 15px; border-bottom: 1px solid var(--border); color: var(--navy); flex-shrink: 0; }
#content { flex: 1; overflow: auto; position: relative; background: #fff; }
.sub { color: #568; font-size: 12px; margin-left: 8px; }
table { border-collapse: separate; border-spacing: 0; width: max-content; margin-bottom: 30px; }
th, td { border-right: 1px solid var(--border); border-bottom: 1px solid var(--border); padding: 2px 5px; white-space: nowrap; font-weight: normal; line-height: 1.2; vertical-align: middle; background: #fff; }
th { background: var(--navy); color: #fff; position: sticky; top: 0; z-index: 20; }
.st { position: sticky; z-index: 10; }
th.st { z-index: 30; }
tbody tr { cursor: pointer; }
tbody tr:nth-child(even) td { background: var(--row-even); }
.al { text-align: left; } .ac { text-align: center; }
.none { margin: 15px; color: #568; }
.mb { color: #568; font-size: 12px; }
.group h2 { font-size: 16px; margin: 0; }
#modal { display: none; position: fixed; z-index: 100; inset: 0; background: rgba(0,0,0,0.5); align-items: center; justify-content: center; }
.modal-cont { background: #fff; padding: 10px; border-radius: 8px; width: max-content; max-width: 98%; max-height: 90vh; box-sizing: border-box; display: flex; flex-direction: column; box-shadow: 0 5px 15px rgba(0,0,0,0.3); }
.close-btn { flex-shrink: 0; margin-bottom: 8px; padding: 6px; cursor: pointer; background: #800; color: #fff; border: none; border-radius: 3px; font-family: inherit; }
#modal-body { overflow-y: auto; flex: 1; }
.v-table { width: 100%; border-collapse: collapse; margin: 0; }
.v-table tr { cursor: auto; }
.v-table td, .v-table tr:nth-child(even) td { padding: 5px; border: 1px solid var(--border); text-align: left; font-size: 13px; background: #fff; white-space: normal; }
.v-table tr td:first-child, .v-table tr:nth-child(even) td:first-child { background: var(--dark); color: #fff; width: 1%; white-space: nowrap; }
.grid-cell { display: grid; grid-template-columns: 50px 46px 50px 1fr; column-gap: 6px; align-items: center; justify-items: end; line-height: 1; white-space: nowrap; }
.grid-cell > :last-child { justify-self: start; color: #666; }
.slow { color: #800; } .fast { color: #060; }
@media (max-width: 900px) {
  :root { --f-size: 12px; }
  main { flex-direction: column; }
  nav { border-right: none; border-bottom: 2px solid var(--navy); flex-direction: row; overflow-x: auto; padding: 8px 5px; }
  header { display: none; }
  #gt { padding: 6px 10px; }
}
@media print {
  body { overflow: visible; height: auto; display: block; }
  header, footer, nav, #modal { display: none !important; }
  main, .view, #content { display: block; overflow: visible; }
  .group { margin-top: 15px; border-top: 1px solid #000; }
  .group h2 { padding-top: 5px; page-break-after: avoid; }
  table { width: 100%; border-collapse: collapse; margin-bottom: 10px; }
  tr { page-break-inside: avoid; }
  th, td, tbody tr:nth-child(even) td { border: 1px solid #000; background: #fff; white-space: normal; color: #000; }
  th { background: #eee; }
  th, .st { position: static; }
}
`;

// Скрипт документа SFR-2. Он выполняется в самом документе (и в скачанном файле тоже),
// поэтому не может обращаться к функциям сайта: текст функции вставляется в документ.
// db: [{n: группа, s: пояснение, h: [[заголовок, выравнивание]], c: сколько обычных колонок,
//       r: [[ячейки]], x: {строка: отметки не по порядку}}], все строки - готовый HTML.
function resultsSfr2Script(db) {
    const el = id => document.getElementById(id);
    let current = 0;        // показанная группа
    let chosen = 0;         // группа, которую открыл посетитель: фильтр может временно показать другую
    let words = [];         // фильтр: слова, которые должны быть в строке
    // на results.html кнопка печати есть в панели страницы, своя нужна только скачанному файлу
    if (window.top !== window) document.querySelector('.print-btn').hidden = true;

    // Текст строки для фильтра - колонки с выравниванием влево (имя, команда, сведения).
    function rowText(g, k) {
        g.t = g.t ?? [];
        if (g.t[k] === undefined) {
            const cell = document.createElement('div');
            cell.innerHTML = g.r[k].filter((c, i) => g.h[i][1] === 'al').join(' ').replace(/<br>/g, ' ');
            g.t[k] = cell.textContent.toLowerCase().replace(/ё/g, 'е');
        }
        return g.t[k];
    }
    const matches = (g, k) => words.every(w => rowText(g, k).includes(w));
    const found = g => words.length ? g.r.filter((r, k) => matches(g, k)).length : g.r.length;

    // Фильтр ставит страница results.html (RESULTS_FORMATS.sfr2.filter).
    window.resultsFilter = list => {
        words = list;
        const counts = db.map(found);
        document.querySelectorAll('nav button').forEach((b, i) => { b.hidden = !counts[i] && words.length > 0; });
        const idx = counts[chosen] ? chosen : counts.findIndex(n => n > 0);
        if (idx >= 0 || !words.length) {
            show(Math.max(idx, 0));
        } else {
            el('gt').textContent = '';
            el('content').innerHTML = '<p class="none">Ничего не найдено</p>';
        }
        return {rows: counts.reduce((a, n) => a + n, 0), groups: counts.filter(Boolean).length};
    };

    function table(g, isPrint) {
        const cls = i => (!isPrint && i < 2 ? 'st c' + (i + 1) + ' ' : '') + g.h[i][1];
        let html = '<table><thead><tr>' + g.h.map((h, i) => `<th class="${cls(i)}">${h[0]}</th>`).join('') + '</tr></thead><tbody>';
        g.r.forEach((r, k) => {
            if (!matches(g, k)) return;
            html += `<tr data-row="${k}">` + r.map((c, i) => `<td class="${cls(i)}">${c}</td>`).join('') + '</tr>';
        });
        return html + '</tbody></table>';
    }

    function show(idx) {
        current = idx;
        const g = db[idx];
        document.querySelectorAll('nav button').forEach((b, i) => { b.className = i === idx ? 'active' : ''; });
        el('gt').innerHTML = g.n + `<span class="sub">${g.s}${words.length ? ', показано: ' + found(g) : ''}</span>`;
        el('content').innerHTML = table(g);
        el('content').scrollTop = 0;
        requestAnimationFrame(stick);
    }

    // вторая закреплённая колонка стоит сразу за первой
    function stick() {
        const first = document.querySelector('#content th.c1');
        if (!first) return;
        document.querySelectorAll('#content .c1').forEach(c => { c.style.left = '0'; });
        document.querySelectorAll('#content .c2').forEach(c => { c.style.left = first.offsetWidth + 'px'; });
    }

    const seconds = s => s.split(':').reduce((a, v) => a * 60 + Number(v), 0);
    // ячейка отсечки '3:06(6)<br>1:16(2)' -> ['3:06(6)', '1:16(2)']
    const parts = c => c.split('<br>').map(s => s.trim());
    const legOf = c => { const m = /^(\d+:\d\d)\(/.exec(parts(c)[1] ?? ''); return m ? seconds(m[1]) : null; };

    // Карточка участника: столбцы строками, у перегонов - отставание от лучшего и его имя.
    function details(k) {
        const g = db[current], row = g.r[k];
        let html = '<table class="v-table">';
        g.h.forEach((h, i) => {
            if (!row[i]) return;
            let content;
            if (i < g.c) {
                content = row[i].replace(/<br>/g, ' ');
            } else {
                const p = parts(row[i]), leg = legOf(row[i]);
                let gap = '', leader = '';
                if (leg !== null) {
                    let best = null;
                    g.r.forEach(r => {
                        const t = r[i] ? legOf(r[i]) : null;
                        if (t !== null && (best === null || t < best)) { best = t; leader = r[1].replace(/<br>/g, ' '); }
                    });
                    const d = leg - best;
                    gap = d > 0 ? `<span class="slow">+${Math.floor(d / 60)}:${String(d % 60).padStart(2, '0')}</span>` : '<span class="fast">0:00</span>';
                }
                content = `<div class="grid-cell"><span>${p[0]}</span><span>${p[1] ?? ''}</span><span>${gap}</span><span>${leader}</span></div>`;
            }
            html += `<tr><td>${h[0].replace(/<br>/g, ' ')}</td><td>${content}</td></tr>`;
        });
        if (g.x[k]) html += `<tr><td>Не по порядку</td><td>${g.x[k]}</td></tr>`;
        el('modal-body').innerHTML = html + '</table>';
        el('modal').style.display = 'flex';
    }

    const hide = () => { el('modal').style.display = 'none'; };
    el('modal').addEventListener('click', e => { if (e.target === el('modal')) hide(); });
    document.querySelector('.close-btn').addEventListener('click', hide);
    document.addEventListener('keydown', e => { if (e.key === 'Escape') hide(); });
    el('content').addEventListener('click', e => {
        const row = e.target.closest('tbody tr');
        if (row) details(Number(row.dataset.row));
    });

    // Печать - все группы подряд (и по Ctrl+P); после печати возвращается открытая группа.
    window.addEventListener('beforeprint', () => {
        hide();
        el('gt').innerHTML = document.querySelector('header h1').outerHTML;
        el('content').innerHTML = db.filter(found).map(g => `<div class="group"><h2>${g.n}</h2><span class="sub">${g.s}</span>${table(g, true)}</div>`).join('');
    });
    window.addEventListener('afterprint', () => { if (found(db[current])) show(current); else window.resultsFilter(words); });
    document.querySelector('.print-btn').addEventListener('click', () => window.print());

    db.forEach((g, i) => {
        const b = document.createElement('button');
        b.innerHTML = g.n;
        b.dataset.group = b.textContent;
        b.addEventListener('click', () => { chosen = i; show(i); });
        document.querySelector('nav').appendChild(b);
    });
    if (db.length) show(0);
}

// Имя в две строки, если под ним отсечки в две строки: «Фамилия<br>Имя».
function resultsSfr2Name(cells, twoLines) {
    let name = htmlEscape(cells.name);
    if (twoLines) name = name.trim().replace(/\s+/, '<br>');
    return name + (cells.members.length ? '<br><span class="mb">' + cells.members.map(htmlEscape).join('<br>') + '</span>' : '');
}

function buildResultsSfr2(doc) {
    const left = ['name', 'team', 'info'];
    const db = doc.classes.map(cls => {
        const t = resultsTable(cls, doc.isSplit);
        const place = p => p ? '(' + p + ')' : '';
        const punch = p => {
            if (!p) return '';
            if (p.code !== null) { // свободный порядок: код КП у каждой отметки свой
                return resultsShortTime(p.cum) + ' [' + htmlEscape(p.code) + ']<br>' + (p.leg !== null ? resultsShortTime(p.leg) : '');
            }
            return resultsShortTime(p.cum) + place(p.cumPlace) + '<br>' + (p.leg !== null ? resultsShortTime(p.leg) + place(p.legPlace) : '');
        };
        const extra = {};
        t.rows.forEach((r, k) => {
            if (r.extra.length) extra[k] = r.extra.map(p => resultsShortTime(p[1]) + ' [' + htmlEscape(p[0] ?? '?') + ']').join(', ');
        });
        return {
            n: htmlEscape(t.name), s: htmlEscape(t.sub), c: t.cols.length,
            h: [...t.cols.map(c => [c.title, left.includes(c.id) ? 'al' : 'ac']), ...t.legs.map(l => [resultsLegTitle(l), 'ac'])],
            r: t.rows.map(r => [
                ...t.cols.map(c => c.id === 'name' ? resultsSfr2Name(r.cells, t.legs.length > 0) : htmlEscape(r.cells[c.id])),
                ...t.legs.map((_, i) => punch(r.punches[i]))
            ]),
            x: extra
        };
    });
    const title = htmlEscape(resultsDocTitle(doc));
    // «<» в данных не должен закрыть <script>
    const json = JSON.stringify(db).replace(/</g, '\\u003c').replace(/\u2028|\u2029/g, ' ');
    return `<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title} - ${doc.isSplit ? 'сплиты' : 'результаты'}</title>
<style>${RESULTS_SFR2_CSS}</style>
</head>
<body>
<div id="modal"><div class="modal-cont"><button class="close-btn" type="button">ЗАКРЫТЬ</button><div id="modal-body"></div></div></div>
<header>
<button class="print-btn" type="button">ПЕЧАТЬ</button>
<h1>${title}</h1>
<p>${RESULTS_NOTE}</p>
</header>
<main><nav></nav><div class="view"><div id="gt"></div><div id="content"></div></div></main>
<footer><p>${resultsFooter(doc)}</p></footer>
<script>(${resultsSfr2Script.toString()})(${json});</script>
</body>
</html>
`;
}

function resultsFooter(doc) {
    return `<a href="https://o-maps.spb.ru/" target="_blank">O-Maps</a>, оформление в стиле SFR event centre` +
        (doc.source ? '. Источник: ' + htmlEscape(doc.source) : '');
}

// --- Старый SFR: все группы подряд на одной странице, лучшие отсечки жирным ---------------

const RESULTS_SFR1_CSS = `
body {font-family: 'Arial Narrow', Arial, sans-serif; font-size: 10pt; background: #fff; color: #000;}
table.rezult {font-size: 10pt; border:1px solid #AA0055; background: #DDDDAA;text-align: center;}
table.rezult td {padding: 0 2px; background: #FFFFFF; white-space: nowrap;}
table.rezult tr.yl td {background: #FFFFAA;}
table.rezult td.cr {text-align:left;}
.rezult th {white-space: nowrap; font-style: italic; font-size: 10pt;color: #AA0055;padding: 2px 3px; background: #EEEEBB;}
h1 {font-size: 14pt;font-weight: bold;color: #AA0055;text-align: left;}
h2 {font-size: 12pt;font-weight: bold;color: #220066;}
span.name {font-style: italic; font-size: 10pt;color: #AA0055;}
span.name a {color: inherit;}
div.group {font-size: 12pt;font-weight: bold;line-height: 1.5;}
div.group a {margin-right: 12px;}
@media print {div.group {display: none;}}
`;

function buildResultsSfr1(doc) {
    const left = ['last', 'first', 'name', 'team', 'info'];
    const titles = {no: '№ п/п', gap: 'Отставание', year: 'Г.р.', rank: 'Разряд'};
    const tables = doc.classes.map(cls => resultsTable(cls, doc.isSplit));
    const anchors = tables.map((t, i) => `<a href="#g${i + 1}">${htmlEscape(t.name)}</a>`).join(' ');
    const bold = (text, on) => on ? '<b>' + text + '</b>' : text;
    const punch = (p, isFirst) => {
        if (!p) return '';
        if (p.code !== null) {
            return resultsShortTime(p.cum) + '[' + htmlEscape(p.code) + ']<br>' + (p.leg !== null && !isFirst ? resultsShortTime(p.leg) : '');
        }
        return bold(resultsShortTime(p.cum) + '(' + p.cumPlace + ')', p.cumPlace === 1) + '<br>' +
            (p.leg !== null && !isFirst ? bold(resultsShortTime(p.leg) + '(' + p.legPlace + ')', p.legPlace === 1) : '');
    };
    const body = tables.map((t, i) => {
        // порядок колонок старого SFR: номер сразу после № п/п, фамилия и имя отдельно
        const cols = [];
        for (const c of t.cols) {
            if (c.id === 'bib') continue;
            if (c.id === 'name' && t.twoNames) {
                cols.push({id: 'last', title: 'Фамилия'}, {id: 'first', title: 'Имя'});
            } else {
                cols.push(c);
            }
            if (c.id === 'no' && t.cols.some(x => x.id === 'bib')) cols.push({id: 'bib', title: 'Номер'});
        }
        const nameId = t.twoNames ? 'last' : 'name';
        const cell = (r, c) => htmlEscape(r.cells[c.id]) +
            (c.id === nameId && r.cells.members.length ? '<br>' + r.cells.members.map(htmlEscape).join('<br>') : '');
        return `<div class="section"><div class="group" id="g${i + 1}">${anchors}</div>
<h2 data-group="${htmlEscape(t.name)}">${htmlEscape(t.name)}</h2>
<table class="rezult">
<tr>${cols.map(c => `<th>${titles[c.id] ?? c.title}</th>`).join('')}${t.legs.map(l => `<th>${resultsLegTitle(l)}</th>`).join('')}</tr>
` + t.rows.map((r, k) => `<tr${k % 2 ? ' class="yl"' : ''}>` +
            cols.map(c => `<td${left.includes(c.id) ? ' class="cr"' : ''}>${cell(r, c)}</td>`).join('') +
            t.legs.map((_, j) => `<td>${punch(r.punches[j], j === 0)}</td>`).join('') + '</tr>').join('\n') + `
</table><br></div>`;
    }).join('\n');
    const kind = doc.isSplit ? 'Протокол результатов (промежуточные времена).' : 'Протокол результатов.';
    const title = [doc.name, doc.race, doc.date].filter(Boolean).map(s => htmlEscape(s) + '.').join(' &nbsp; ');
    return `<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${htmlEscape(resultsDocTitle(doc))} - ${doc.isSplit ? 'сплиты' : 'результаты'}</title>
<style>${RESULTS_SFR1_CSS}</style>
</head>
<body>
<h1>${title} &nbsp; ${kind}</h1>
<span class="name">${resultsFooter(doc)}. ${RESULTS_NOTE}</span><br><br>
${body}
</body>
</html>
`;
}

// Фильтр старого SFR: в документе нет скрипта, строки и группы прячет страница.
function filterResultsSfr1(win, words) {
    const d = win.document;
    const total = {rows: 0, groups: 0};
    const empty = new Set();
    d.querySelectorAll('.section').forEach(section => {
        let shown = 0;
        section.querySelectorAll('table.rezult tr:not(:first-child)').forEach(row => {
            const text = resultsFilterText([...row.querySelectorAll('td.cr')].map(c => c.innerHTML.includes('<br>') ? c.innerText : c.textContent).join(' '));
            row.hidden = !words.every(w => text.includes(w));
            if (!row.hidden) row.classList.toggle('yl', shown++ % 2 === 1); // полосы - по видимым строкам
        });
        section.hidden = words.length > 0 && !shown;
        if (section.hidden) empty.add('#' + section.querySelector('.group').id);
        total.rows += shown;
        if (shown) total.groups++;
    });
    d.querySelectorAll('.group a').forEach(a => { a.hidden = empty.has(a.getAttribute('href')); });
    return total;
}

const RESULTS_FORMATS = {
    sfr2: {label: 'SFR-2', build: buildResultsSfr2, filter: (win, words) => win.resultsFilter(words)},
    sfr: {label: 'SFR (старый)', build: buildResultsSfr1, filter: filterResultsSfr1}
};
