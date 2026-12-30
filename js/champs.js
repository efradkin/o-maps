/* =====================================================================
   champs.js — страница «Чемпионаты СССР и России» (champs.html).

   Данные: записи fsorEvents (js/calendar-fsor.js) с полем prizers и
   спортсмены из js/persons.js. Страница ничего не хранит в себе, всё
   считается при открытии: добавился призёр в календаре — он появится здесь.

   Гонка — один элемент prizers. Её строка на ленте определяется по
   дисциплине (rowOf), похожие старые названия объединены. Название из
   календаря показано в карточке гонки.
   ===================================================================== */
(() => {
    'use strict';

    const SPORTS = {
        F: { title: 'Бегом', prefix: 'Кросс', icon: '🏃' },
        S: { title: 'На лыжах', prefix: 'Лыжная гонка', icon: '⛷️' },
        V: { title: 'На велосипеде', prefix: 'Велокросс', icon: '🚵' },
    };

    // Строки ленты по порядку. Строка без гонок (после фильтра или поиска) не показывается.
    const ROWS = {
        F: ['supersprint', 'sprint', 'sprint_ms', 'short', 'middle', 'classic', 'ms', 'long', 'long_ms', 'marathon',
            'choice', 'days', 'night', 'omr', 'relay', 'relay2', 'relay_mix', 'other'],
        S: ['sprint', 'short', 'middle', 'classic', 'ms', 'long', 'long_ms', 'marathon', 'marked', 'combi',
            'days', 'omr', 'relay', 'relay2', 'relay_marked', 'other'],
        V: ['sprint', 'classic', 'long', 'ms', 'relay', 'relay2', 'relay_mix', 'other'],
    };
    const ROW_TITLES = {
        supersprint: 'сверхкороткая', sprint: 'спринт', sprint_ms: 'спринт, общий старт',
        short: 'короткая', middle: 'средняя', classic: 'классика', ms: 'общий старт',
        long: 'лонг', long_ms: 'лонг, общий старт', marathon: 'марафон', choice: 'выбор',
        days: 'многодневный', night: 'ночной', omr: 'индивидуальная эстафета', marked: 'маркированная трасса',
        combi: 'комбинация', relay: 'эстафета 3–4 чел.', relay2: 'эстафета 2 чел.',
        relay_mix: 'эстафета смешанная', relay_marked: 'эстафета, маркированная трасса', other: 'другое',
    };
    // На чемпионатах СССР классика называлась заданным направлением или просто личными соревнованиями
    const USSR_CLASSIC = /заданн|личные|лично-командные/;
    const RELAYS = new Set(['relay', 'relay2', 'relay_mix', 'relay_marked']);

    const GROUPS = [['M', 'Мужчины'], ['W', 'Женщины'], ['MW', 'Смешанная']];
    const MEDALS = ['золото', 'серебро', 'бронза'];
    const RATING_LIMIT = 50;

    function rowTitle(sport, row) {
        const title = sport === 'S' && row === 'days' ? 'многодневная' : ROW_TITLES[row];
        return `${SPORTS[sport].prefix} — ${title}`;
    }

    // Дисциплина не названа, известна только длина: «2,51 км (М), 2,46 км (Ж)».
    // Женская дистанция короче, для сравнения приводим её к мужской.
    function rowByLength(fmt, sport) {
        const m = /([\d,]+) км(?: \((М|Ж)\))?/.exec(fmt);
        const km = parseFloat(m[1].replace(',', '.')) / (m[2] === 'Ж' ? 0.65 : 1);
        if (sport === 'F') return km < 4 ? 'sprint' : km < 10 ? 'middle' : 'long';
        if (sport === 'S') return km < 5 ? 'sprint' : km < 8 ? 'middle' : km < 12 ? 'classic' : 'long';
        return km < 9 ? 'sprint' : km < 20 ? 'classic' : 'long';
    }

    function rowOf(fmt, sport, ussr, mixed) {
        const f = String(fmt || '').toLowerCase();
        const mass = f.includes('общий старт');
        if (/индивидуальная эстафета|one-man/.test(f)) return 'omr';
        if (f.includes('эстафета')) {
            if (mixed) return 'relay_mix';
            if (f.includes('маркир')) return 'relay_marked';
            return f.includes('2х') ? 'relay2' : 'relay';
        }
        if (ussr && USSR_CLASSIC.test(f) && !f.includes('коротк')) return 'classic';
        if (/^\d+(,\d+)? км/.test(f)) return rowByLength(f, sport);
        if (f.includes('комбинац')) return 'combi';
        if (f.includes('маркир')) return 'marked';
        if (/многоднев|сумма/.test(f)) return 'days';
        if (f.includes('выбор')) return 'choice';
        if (f.includes('ночн')) return 'night';
        if (/марафон|сверхдлин/.test(f)) return 'marathon';
        if (/сверхкорот|суперспринт/.test(f)) return 'supersprint';
        if (f.includes('спринт')) return mass && sport === 'F' ? 'sprint_ms' : 'sprint';
        if (/лонг|длинная|удлин/.test(f)) return mass ? 'long_ms' : 'long';
        if (f.includes('короткая')) return 'short';
        if (f.includes('средняя')) return 'middle';
        if (/классика|заданн/.test(f)) return mass ? 'ms' : 'classic';
        if (mass) return 'ms';
        return 'other';
    }

    // --- Спортсмены -------------------------------------------------------

    const plain = s => String(s).replace(/ё/g, 'е').replace(/Ё/g, 'Е');

    const FIRST_NAMES = new Map(); // вариант имени -> основные имена
    for (const [main, variants] of Object.entries(firstNames)) {
        for (const v of [main, ...variants]) {
            const key = plain(v);
            FIRST_NAMES.set(key, [...(FIRST_NAMES.get(key) ?? []), plain(main)]);
        }
    }

    // Основное имя. Саша, Женя, Валя бывают и мужскими, и женскими: смотрим на группу.
    function mainFirst(first, last, group) {
        const list = FIRST_NAMES.get(plain(first)) ?? [plain(first)];
        if (list.length === 1) return list[0];
        const woman = group === 'W' || (group === 'MW' && /[ая]$/.test(last));
        return list.find(n => /[ая]$/.test(n) === woman) ?? list[0];
    }

    const people = new Map();

    function personFor(name, group) {
        const year = Number(/\((\d{4}) г\.р\.\)/.exec(name)?.[1]) || null;
        const words = name.replace(/\([^)]*\)/g, '').trim().split(/\s+/);
        const last = words.length > 1 ? words.slice(1).join(' ') : words[0];
        const first = words.length > 1 ? words[0] : '';
        const main = first && mainFirst(first, last, group);
        const known = first && persons.find(p =>
            asList(p.last).some(l => plain(l) === plain(last)) &&
            asList(p.first).some(f => mainFirst(f, last, group) === main) &&
            (!year || !p.year || p.year === year));
        const key = known ? 'p' + persons.indexOf(known) : main + ' ' + plain(last);
        let person = people.get(key);
        if (!person) {
            person = { key, names: new Map(), results: [], group };
            if (known) {
                const twin = persons.some(p => p !== known && asList(p.last)[0] === asList(known.last)[0] &&
                    asList(p.first)[0] === asList(known.first)[0]);
                person.name = `${asList(known.first)[0]} ${asList(known.last)[0]}` + (twin ? ` (${known.year} г.р.)` : '');
                person.lasts = asList(known.last);
            }
            people.set(key, person);
        }
        const shown = first ? `${first} ${last}` : last;
        person.names.set(shown, (person.names.get(shown) ?? 0) + 1);
        return person;
    }

    // Состав команды: «Москва (Имя Фамилия, …; порядок этапов неизвестен)»,
    // «Сборная команда: Имя Фамилия (регион), …», «Имя Фамилия, Имя Фамилия, …».
    function teamNames(place) {
        const s = place.replace(/\s*\(\?\)/g, '').trim();
        let list = '';
        if (s.includes(':')) {
            list = s.slice(s.indexOf(':') + 1);
        } else if (s.includes('(')) {
            let depth = 0, from = 0;
            for (let i = 0; i < s.length; i++) {
                if (s[i] === '(' && depth++ === 0) from = i + 1;
                if (s[i] === ')' && --depth === 0) list = s.slice(from, i);
            }
        } else if (s.includes(',')) {
            list = s;
        }
        return list.split(/[,;]/).map(n => n.trim())
            .filter(n => n && !/стан$/.test(n)) // «Сергей Болотов, Башкортостан» — это регион
            .filter(n => !/не назван|неизвест|не указан|остальные|порядок|теперь/.test(n))
            .map(n => /г\.р\./.test(n) ? n : n.replace(/\s*\(.*$/, ''));
    }

    // --- Регионы ----------------------------------------------------------

    // Город вместо региона, старые и сокращённые названия
    const REGION_ALIASES = {
        'Башкортостан': 'Респ. Башкортостан', 'Башкортастан': 'Респ. Башкортостан', 'Уфа': 'Респ. Башкортостан',
        'Карелия': 'Респ. Карелия', 'Петрозаводск': 'Респ. Карелия', 'Мордовия': 'Респ. Мордовия',
        'Белгород': 'Белгородская обл.', 'Волгоград': 'Волгоградская обл.', 'Воронеж': 'Воронежская обл.',
        'Дзержинск': 'Нижегородская обл.', 'Нижний Новгород': 'Нижегородская обл.', 'Иваново': 'Ивановская обл.',
        'Екатеринбург': 'Свердловская обл.', 'Свердловск': 'Свердловская обл.', 'Нижний Тагил': 'Свердловская обл.',
        'Новоуральск': 'Свердловская обл.', 'Колпино': 'Санкт-Петербург', 'Красноярск': 'Красноярский край',
        'Пермь': 'Пермская обл.', 'Псков': 'Псковская обл.', 'Раменское': 'Московская обл.',
        'Ростов-на-Дону': 'Ростовская обл.', 'Самара': 'Самарская обл.', 'Тольятти': 'Самарская обл.',
        'Саратов': 'Саратовская обл.', 'Хабаровск': 'Хабаровский край', 'Челябинск': 'Челябинская обл.',
        'Рига': 'Латвийская ССР', 'Даугавпилс': 'Латвийская ССР', 'Таллин': 'Эстонская ССР',
    };
    // Регион только сменил название: если встречаются оба, показываем новое
    const REGION_RENAMED = {
        'Ленинград': 'Санкт-Петербург', 'Пермская обл.': 'Пермский край',
        'Латвийская ССР': 'Латвия', 'Эстонская ССР': 'Эстония', 'Украинская ССР': 'Украина',
    };

    // «Москва-1» -> «Москва», «респ.Башкортостан» -> «Респ. Башкортостан», «Миасс, Челябинская обл.» -> «Челябинская обл.»
    // Сборные нескольких регионов, спортивные общества и команды без региона — не регион, вернём ''.
    // «Красн.кр.» в протоколах 2005 года — и Краснодарский, и Красноярский край, его тоже пропускаем.
    function regionOf(text) {
        let s = String(text ?? '').split(',').pop().trim().replace(/[- ]\d$/, '').replace(/ (?:область|обл)$/, ' обл.');
        const short = s.replace(/^(?:республика|респ\.|р\.)\s*/i, '');
        s = REGION_ALIASES[s] ?? REGION_ALIASES[short] ?? (short === s ? s : 'Респ. ' + short);
        if (/\/| и | - /.test(s)) return '';
        return /^РСФСР$|(?: обл\.| край| ССР)$|^Респ\. |^(?:Москва|Санкт-Петербург|Ленинград|Севастополь|Латвия|Эстония|Украина)$/.test(s) ? s : '';
    }

    // Все регионы спортсмена по порядку: [{ name, from, to }]
    function regionsOf(person) {
        const list = new Map();
        for (const { race, region } of [...person.results].sort((a, b) => a.race.year - b.race.year || a.race.date.localeCompare(b.race.date))) {
            if (!region) continue;
            const x = list.get(region) ?? { name: region, from: race.year };
            x.to = race.year;
            list.set(region, x);
        }
        for (const [old, name] of Object.entries(REGION_RENAMED)) {
            if (!list.has(old) || !list.has(name)) continue;
            const x = list.get(old);
            x.name = name;
            x.to = Math.max(x.to, list.get(name).to);
            list.delete(name);
        }
        if (list.size > 1) list.delete('РСФСР'); // сборная республики, регион известен по другим гонкам
        return [...list.values()];
    }

    // --- Гонки ------------------------------------------------------------

    const eventsById = new Map(fsorEvents.map(e => [e.id, e]));
    const races = [];

    function champCode(evt) {
        const codes = asList(evt.start).join(' ');
        const m = /(?:^| )(SKI_|MTBO_)?(USSR|RUS)(?:_\d{4})?(?= |$)/.exec(codes);
        return m && { sport: m[1] === 'SKI_' ? 'S' : m[1] === 'MTBO_' ? 'V' : 'F', ussr: m[2] === 'USSR' };
    }

    function addRace(evt, code, p) {
        const fmt = p.fmt || evt.fmt || '';
        const row = rowOf(fmt, code.sport, code.ussr, Boolean(p.MW));
        const parent = eventsById.get(evt.parent);
        const race = {
            evt, fmt, row, sport: code.sport, ussr: code.ussr,
            date: p.date || evt.date || '',
            year: Number((p.date || evt.date || String(evt.year)).slice(0, 4)),
            place: evt.place || parent?.place || '',
            ussrClassic: code.ussr && row === 'classic' && USSR_CLASSIC.test(fmt.toLowerCase()),
            prolog: code.ussr && row === 'classic' && fmt.includes('лично-командные'),
            byLength: /^\d+(,\d+)? км/.test(fmt),
            groups: GROUPS.filter(([g]) => p[g]).map(([g]) => ({ g, places: [0, 1, 2].map(i => p[g][i] ?? null) })),
            note: p.note || '',
            medals: new Map(), // спортсмен -> лучшее место
        };
        // Группа, о которой в записи ничего нет: призёры тоже не известны
        race.noGroup = race.row === 'relay_mix' ? [] : ['M', 'W'].filter(g => !p[g]);
        const all = race.groups.flatMap(x => x.places);
        race.unknown = all.filter(x => x === null).length;
        race.status = race.unknown === all.length ? 'none' : race.unknown || race.noGroup.length ? 'part' : 'full';
        const relay = RELAYS.has(row);
        for (const { g, places } of race.groups) {
            places.forEach((place, i) => {
                for (const name of asList(place)) {
                    if (!name || name === '-') continue;
                    const solo = name.replace(/\s*\(\?\)/g, '');
                    // Одно слово без скобок в личной гонке — это регион, имя спортсмена неизвестно
                    const names = relay ? teamNames(name) : /[ (]/.test(solo) ? [solo] : [];
                    for (const n of names) {
                        const person = personFor(n, g);
                        // В эстафете регион — это команда, а у сборной он может стоять после имени
                        const own = /\((?!\d{4} г\.р)([^()]+)\)\s*$/.exec(n)?.[1] ?? (relay ? relayRegion(solo, n) : '');
                        person.results.push({ race, place: i, relay, g, region: regionOf(own) });
                        race.medals.set(person, Math.min(i, race.medals.get(person) ?? 9));
                    }
                }
            });
        }
        races.push(race);
    }

    // Регион участника эстафеты: «Имя Фамилия (регион)» в сборной или название команды
    function relayRegion(team, name) {
        const after = team.slice(team.indexOf(name) + name.length);
        return /^ \((?!\d{4} г\.р)([^()]+)\)/.exec(after)?.[1] ?? (/[:(]/.test(team) ? team.split(/[:(]/)[0].trim() : '');
    }

    // «А. Ситдикова» — это Алия Ситдикова, если других подходящих спортсменов нет.
    function mergeInitials() {
        for (const [key, person] of people) {
            const m = /^([А-ЯЁ])\. (.+)$/.exec(key);
            if (!m) continue;
            const g = person.results[0].g;
            const same = [...people.values()].filter(p => p !== person && p.results.some(x => x.g === g) &&
                [...p.names.keys()].some(n => plain(n).startsWith(m[1]) && !n.includes('. ') &&
                    [n.split(' ').slice(1).join(' '), ...(p.lasts ?? [])].some(l => plain(l) === m[2])));
            if (same.length !== 1) continue;
            same[0].results.push(...person.results);
            for (const { race } of person.results) {
                race.medals.set(same[0], Math.min(race.medals.get(person), race.medals.get(same[0]) ?? 9));
                race.medals.delete(person);
            }
            people.delete(key);
        }
    }

    function collectRaces() {
        const parents = new Set(fsorEvents.map(e => e.parent).filter(Boolean));
        const today = new Date().toISOString().slice(0, 10);
        const list = fsorEvents.filter(e => !e.cancelled && champCode(e))
            .sort((a, b) => String(a.date ?? a.year).localeCompare(String(b.date ?? b.year)));
        for (const evt of list) {
            if (evt.prizers) {
                asList(evt.prizers).forEach(p => addRace(evt, champCode(evt), p));
            } else if (evt.parent && evt.fmt && !parents.has(evt.id) && !eventsById.get(evt.parent)?.prizers &&
                (evt.endDate ?? evt.date ?? '9') < today) {
                // гонка прошла, а призёров в календаре ещё нет
                addRace(evt, champCode(evt), { M: [], W: [] });
            }
        }
        races.sort((a, b) => (a.date || String(a.year)).localeCompare(b.date || String(b.year)));
        mergeInitials();
        for (const person of people.values()) {
            // Участник смешанной эстафеты: мужчина или женщина, видно по другим гонкам или по фамилии
            const men = person.results.filter(x => x.g === 'M').length, women = person.results.filter(x => x.g === 'W').length;
            person.group = men !== women ? (men > women ? 'M' : 'W')
                : /[ая]$/.test([...person.names.keys()][0]) ? 'W' : 'M';
            const variants = [...person.names].sort((a, b) => b[1] - a[1]).map(x => x[0]);
            person.name ??= variants[0];
            person.regions = regionsOf(person);
            person.hay = sheetFilterNormalize([person.name, ...variants,
                ...(person.lasts ?? []).map(l => `${person.name.split(' ')[0]} ${l}`),
                ...variants.map(v => v.split(' ').reverse().join(' '))].join(' | '));
        }
        for (const race of races) {
            race.text = [race.place, race.evt.name, race.fmt, rowTitle(race.sport, race.row), race.date || race.year,
                ...race.groups.flatMap(x => x.places).flat().filter(Boolean)].join(' | ');
            race.hay = sheetFilterNormalize(race.text + ' | ' + [...race.medals.keys()].map(p => p.hay).join(' | '));
        }
    }

    // --- Состояние: вкладка, фильтры, поиск (всё это есть и в адресе) -------

    const TABS = ['chrono', 'rating', 'calendar'];
    const state = { tab: 'chrono', country: 'ALL', sport: 'ALL', kind: 'ALL', sex: 'ALL', sort: 'gold', all: false, query: '' };
    let found = null; // результат поиска: { races: Set, people: [] } или null

    const $ = id => document.getElementById(id);

    function readUrl() {
        const allowed = { tab: TABS, country: ['USSR', 'RUS'], sport: ['F', 'S', 'V'], kind: ['solo', 'relay'], sex: ['M', 'W'] };
        for (const [name, values] of Object.entries(allowed)) {
            const v = urlParams.get(name);
            if (values.includes(v)) state[name] = v;
        }
    }

    function writeUrl() {
        const url = new URL(location.href);
        const put = (name, value, empty) => value === empty ? url.searchParams.delete(name) : url.searchParams.set(name, value);
        put('tab', state.tab, 'chrono');
        ['country', 'sport', 'kind', 'sex'].forEach(n => put(n, state[n], 'ALL'));
        put('q', state.query, '');
        history.replaceState(null, '', url);
    }

    const inFilter = r => (state.country === 'ALL' || r.ussr === (state.country === 'USSR')) &&
        (state.sport === 'ALL' || r.sport === state.sport);

    // Правила поиска общие для сайта (sheet-filter.js): пробел — ИЛИ, AND — И, кавычки — фраза.
    // Одно отличие: если все слова подходят одному спортсмену («Мария Кечкина»), ищем его.
    function search() {
        state.query = $('calSearchInput').value.trim();
        let groups = sheetFilterParseQuery(state.query);
        if (!groups.length) {
            found = null;
            return;
        }
        const words = groups.flat();
        if (groups.length > 1 && [...people.values()].some(p => words.every(w => p.hay.includes(w)))) groups = [words];
        const match = hay => groups.some(g => g.every(w => hay.includes(w)));
        found = {
            people: [...people.values()].filter(p => match(p.hay)),
            races: new Set(races.filter(r => match(r.hay))),
        };
        // Нашёлся спортсмен — нужны только его гонки, а не те, где слова совпали у разных людей.
        if (found.people.length && groups.length === 1 && words.length > 1) {
            found.races = new Set(found.people.flatMap(p => p.results.map(x => x.race)));
        }
    }

    function visibleRaces() {
        return races.filter(r => inFilter(r) && (!found || found.races.has(r)));
    }

    // Лучшая медаль найденных спортсменов в гонке: 0, 1, 2 или null
    function foundMedal(race) {
        if (!found?.people.length) return null;
        const list = found.people.filter(p => race.medals.has(p)).map(p => race.medals.get(p));
        return list.length ? Math.min(...list) : null;
    }

    // --- Лента --------------------------------------------------------------

    const STATUS_TEXT = { full: 'все призёры известны', part: 'известны не все призёры', none: 'призёры неизвестны' };

    function renderChrono() {
        const list = visibleRaces();
        const box = $('champ_chrono');
        if (!list.length) {
            box.innerHTML = '<p class="text-muted">Ничего не найдено.</p>';
            return;
        }
        const years = list.map(r => r.year);
        const from = Math.min(...years), to = Math.max(...years);
        const columns = Array.from({ length: to - from + 1 }, (_, i) => from + i);
        const cells = new Map();
        list.forEach(r => {
            const key = `${r.sport}|${r.row}|${r.year}`;
            cells.set(key, [...(cells.get(key) ?? []), r]);
        });
        let html = '<table class="champ-lane"><thead><tr><th></th>' +
            columns.map(y => `<th scope="col">${y}</th>`).join('') + '</tr></thead><tbody>';
        for (const sport of Object.keys(ROWS)) {
            const rows = ROWS[sport].filter(row => columns.some(y => cells.has(`${sport}|${row}|${y}`)));
            if (!rows.length) continue;
            html += `<tr class="champ-lane-sport"><th scope="rowgroup">${SPORTS[sport].icon} ${SPORTS[sport].title}</th>` +
                `<td colspan="${columns.length}"></td></tr>`;
            for (const row of rows) {
                html += `<tr><th scope="row" title="${htmlEscape(rowTitle(sport, row))}">${rowTitle(sport, row)}</th>` +
                    columns.map(y => `<td>${(cells.get(`${sport}|${row}|${y}`) ?? []).map(lanePart).join('')}</td>`).join('') + '</tr>';
            }
        }
        box.innerHTML = html + '</tbody></table>';
        box.scrollLeft = box.scrollWidth; // новые годы справа
    }

    function lanePart(race) {
        const medal = foundMedal(race);
        const cls = medal === null ? `is-${race.status}` : `is-medal-${medal + 1}`;
        const label = `${rowTitle(race.sport, race.row)}, ${race.year}, ${race.place}: ` +
            (medal === null ? STATUS_TEXT[race.status] : MEDALS[medal]);
        return `<a class="champ-part ${cls}" href="${eventPageUrl(race.evt)}" data-race="${races.indexOf(race)}"` +
            ` aria-label="${htmlEscape(label)}">${medal === null ? '' : medal + 1}</a>`;
    }

    const placeText = place => place === '-' ? '—' : place === null
        ? '<span class="text-muted">неизвестно</span>' : asList(place).map(htmlEscape).join('<br>');

    function raceCard(race, withLink) {
        const date = race.date ? formatDateString(race.date, true, true) : `${race.year} год, точная дата неизвестна`;
        const calendarName = race.fmt && !race.byLength && !rowTitle(race.sport, race.row).toLowerCase().endsWith('— ' + race.fmt) ? `В календаре: ${race.fmt}` : '';
        let html = `<b>${htmlEscape(rowTitle(race.sport, race.row))}</b>` +
            `<div>${date}${race.place ? ' · ' + htmlEscape(race.place) : ''}</div>` +
            `<div class="text-muted">${htmlEscape(race.evt.name)}</div>`;
        if (race.ussrClassic && race.sport === 'F') {
            html += `<div class="text-muted">${race.prolog ? 'Первая гонка, лично-командная (пролог). В рейтинг не входит.' : 'Личный чемпионат.'}</div>`;
        }
        if (race.byLength) {
            html += `<div class="text-muted">Дисциплина в источниках не названа, определена по длине: ${htmlEscape(race.fmt)}.</div>`;
        } else if (calendarName) {
            html += `<div class="text-muted">${htmlEscape(calendarName)}</div>`;
        }
        for (const { g, places } of race.groups) {
            html += `<div class="champ-card-group">${GROUPS.find(x => x[0] === g)[1]}</div><ol>` +
                places.map(p => `<li>${placeText(p)}</li>`).join('') + '</ol>';
        }
        race.noGroup.forEach(g => {
            html += `<div class="champ-card-group">${GROUPS.find(x => x[0] === g)[1]}</div><div class="text-muted">нет данных</div>`;
        });
        if (race.note) html += `<div class="text-muted">${htmlEscape(race.note)}</div>`;
        if (withLink) html += `<a href="${eventPageUrl(race.evt)}">Открыть страницу события</a>`;
        return html;
    }

    function initCard() {
        const card = $('champ_card'), box = $('champ_chrono');
        let touch = false;
        const partOf = e => e.target.closest?.('.champ-part');
        const hide = () => { card.hidden = true; };
        const show = (part, withLink) => {
            card.innerHTML = raceCard(races[part.dataset.race], withLink);
            card.classList.toggle('is-touch', withLink);
            card.hidden = false;
            const r = part.getBoundingClientRect(), w = card.offsetWidth, h = card.offsetHeight;
            const x = Math.min(Math.max(8, r.left + r.width / 2 - w / 2), innerWidth - w - 8);
            const y = r.bottom + 8 + h < innerHeight ? r.bottom + 8 : Math.max(8, r.top - h - 8);
            card.style.left = x + 'px';
            card.style.top = y + 'px';
        };
        box.addEventListener('pointerdown', e => { touch = e.pointerType !== 'mouse'; });
        box.addEventListener('mouseover', e => { if (!touch) { const p = partOf(e); p ? show(p, false) : hide(); } });
        box.addEventListener('mouseleave', () => { if (!touch) hide(); });
        box.addEventListener('focusin', e => { const p = partOf(e); if (p && !touch) show(p, false); });
        box.addEventListener('focusout', () => { if (!touch) hide(); });
        // На телефоне наведения нет: первое касание открывает карточку, в ней — ссылка на событие.
        box.addEventListener('click', e => { const p = partOf(e); if (p && touch) { e.preventDefault(); show(p, true); } });
        document.addEventListener('pointerdown', e => { if (!card.contains(e.target) && !partOf(e)) hide(); });
        document.addEventListener('keydown', e => { if (e.key === 'Escape') hide(); });
        box.addEventListener('scroll', hide);
        window.addEventListener('scroll', hide, { passive: true });
    }

    // --- Рейтинг --------------------------------------------------------------

    function countMedals() {
        const list = [];
        for (const person of people.values()) {
            if (found && !found.people.includes(person)) continue;
            const results = person.results.filter(x => inFilter(x.race) && !x.race.prolog &&
                (state.kind === 'ALL' || x.relay === (state.kind === 'relay')));
            if (!results.length || (state.sex !== 'ALL' && person.group !== state.sex)) continue;
            const medals = [0, 1, 2].map(i => results.filter(x => x.place === i).length);
            const years = results.map(x => x.race.year);
            list.push({
                person, results, medals, total: results.length,
                first: Math.min(...years), last: Math.max(...years),
                sports: Object.keys(SPORTS).filter(s => results.some(x => x.race.sport === s)),
            });
        }
        return list;
    }

    const byGold = (a, b) => b.medals[0] - a.medals[0] || b.medals[1] - a.medals[1] || b.medals[2] - a.medals[2] ||
        a.person.name.localeCompare(b.person.name, 'ru');
    const SORTS = {
        gold: byGold,
        silver: (a, b) => b.medals[1] - a.medals[1] || byGold(a, b),
        bronze: (a, b) => b.medals[2] - a.medals[2] || byGold(a, b),
        total: (a, b) => b.total - a.total || byGold(a, b),
        name: (a, b) => a.person.name.split(' ').pop().localeCompare(b.person.name.split(' ').pop(), 'ru') || byGold(a, b),
    };

    // Больше всего побед подряд в одной дисциплине. Гонка, где победитель неизвестен, серию прерывает.
    function bestStreak(list, sex) {
        const allowed = new Set(list.map(x => x.person));
        const runs = new Map(); // строка ленты -> { спортсмен -> { n, from } }
        let best = null;
        for (const race of races) {
            if (!inFilter(race) || race.prolog || RELAYS.has(race.row) || race.row === 'other') continue;
            if (!race.groups.some(x => x.g === sex)) continue;
            const key = race.sport + race.row, prev = runs.get(key) ?? new Map(), next = new Map();
            for (const person of race.medals.keys()) {
                if (!person.results.some(x => x.race === race && x.place === 0 && x.g === sex)) continue;
                const run = { n: (prev.get(person)?.n ?? 0) + 1, from: prev.get(person)?.from ?? race.year };
                next.set(person, run);
                if (allowed.has(person) && (!best || run.n > best.n)) best = { person, n: run.n, from: run.from, to: race.year, race };
            }
            runs.set(key, next);
        }
        return best;
    }

    const years = (a, b) => a === b ? String(a) : `${a}–${b}`;
    const personLink = p => `<a href="${personUrl(p)}" target="_self" data-person="${htmlEscape(p.key)}">${htmlEscape(p.name)}</a>`;
    const personUrl = p => 'champs.html?q=' + encodeURIComponent(`"${personQuery(p)}"`);
    const personQuery = p => p.name.replace(/\s*\(.*$/, '');

    function renderRecords(list) {
        const best = (items, value) => items.reduce((m, x) => !m || value(x) > value(m) ? x : m, null);
        const tiles = [
            ['Больше всего побед', sexes(g => {
                const x = best(g, y => y.medals[0]);
                return x?.medals[0] && `${personLink(x.person)} — ${x.medals[0]}`;
            })],
            ['Больше всего медалей', sexes(g => {
                const x = best(g, y => y.total);
                return x && `${personLink(x.person)} — ${x.total}`;
            })],
            ['От первой медали до последней', sexes(g => {
                const x = best(g, y => y.last - y.first);
                const n = x && x.last - x.first;
                return n > 0 && `${personLink(x.person)} — ${n} ${pluralRu(n, 'год', 'года', 'лет')} (${years(x.first, x.last)})`;
            })],
        ];
        if (state.kind !== 'relay') {
            tiles.push(['Больше всего побед подряд в одной дисциплине', sexes((g, sex) => {
                const x = bestStreak(g, sex);
                return x && x.n > 1 && `${personLink(x.person)} — ${x.n} (${rowTitle(x.race.sport, x.race.row).toLowerCase()}, ${years(x.from, x.to)})`;
            })]);
        }
        function sexes(fn) {
            return [['M', 'М'], ['W', 'Ж']].filter(([g]) => state.sex === 'ALL' || state.sex === g)
                .map(([g, label]) => [label, fn(list.filter(x => x.person.group === g), g)])
                .filter(x => x[1]).map(([label, text]) => `<div>${label}: ${text}</div>`).join('');
        }
        $('champ_records').innerHTML = found ? '' : tiles.filter(t => t[1])
            .map(([title, body]) => `<div class="champ-record"><div class="text-muted">${title}</div>${body}</div>`).join('');
    }

    function renderRating() {
        const list = countMedals();
        renderRecords(list);
        // Место считается по золоту, серебру и бронзе; при равенстве оно общее.
        const ranked = [...list].sort(byGold);
        ranked.forEach((x, i) => {
            const prev = ranked[i - 1];
            x.rank = prev && prev.medals.join() === x.medals.join() ? prev.rank : i + 1;
        });
        const sorted = [...list].sort(SORTS[state.sort]);
        const shown = state.all || found ? sorted : sorted.slice(0, RATING_LIMIT);
        document.querySelectorAll('#champ_rating th[data-sort]').forEach(th => {
            th.toggleAttribute('data-order', th.dataset.sort === state.sort);
            if (th.dataset.sort === state.sort) th.dataset.order = state.sort === 'name' ? 'asc' : 'desc';
        });
        $('champ_rating_rows').innerHTML = shown.map(x => `<tr><td>${x.rank}</td><td>${personLink(x.person)}` +
            (x.person.names.size > 1 || x.person.lasts?.length > 1 ? otherNames(x.person) : '') + '</td>' +
            `<td>${x.person.regions.map(r => `<span title="${years(r.from, r.to)}">${htmlEscape(r.name)}</span>`).join(', ')}</td>` +
            `<td>${x.sports.map(s => `<span title="${SPORTS[s].title}">${SPORTS[s].icon}</span>`).join(' ')}</td>` +
            `<td>${years(x.first, x.last)}</td>` + x.medals.map(n => `<td class="champ-num">${n || '<span class="text-muted">—</span>'}</td>`).join('') +
            `<td class="champ-num"><b>${x.total}</b></td></tr>`).join('') ||
            '<tr><td colspan="9" class="text-muted">Ничего не найдено.</td></tr>';
        const more = $('champ_rating_more');
        more.hidden = shown.length === sorted.length;
        more.textContent = `Показать всех: ${sorted.length}`;
    }

    // Другие фамилии спортсмена: по ним его знали раньше
    function otherNames(person) {
        const main = plain(person.name.replace(/\s*\(.*$/, '').split(' ').slice(1).join(' '));
        // Разные написания одной фамилии (Шипицина — Щипицина) не показываем
        const spelling = l => l.length === main.length && [...l].filter((c, i) => c !== main[i]).length < 3;
        const lasts = new Map(); // ключ без «ё», чтобы не повторять фамилию
        for (const l of [...(person.lasts ?? []), ...[...person.names.keys()].map(n => n.split(' ').slice(1).join(' '))]) {
            const key = plain(l);
            if (l && key !== main && !spelling(key) && !lasts.has(key)) lasts.set(key, l);
        }
        return lasts.size ? ` <small class="text-muted">(${[...lasts.values()].map(htmlEscape).join(', ')})</small>` : '';
    }

    // --- Календарь ------------------------------------------------------------

    function renderCalendar() {
        const byEvent = new Map();
        visibleRaces().forEach(r => byEvent.set(r.evt, [...(byEvent.get(r.evt) ?? []), r]));
        let html = '', year = 0, n = 0;
        for (const [evt, list] of byEvent) {
            const y = list[0].year;
            if (y !== year) {
                html += `<tr><td colspan="7" class="month-row"><span class="month-year">${y}</span></td></tr>`;
                year = y;
                n = 0;
            }
            const sport = list[0].sport;
            const several = list.length > 1;
            const part = fn => list.map(r => (several ? `<div class="champ-fmt">${htmlEscape(capitalize(r.fmt || 'дисциплина неизвестна'))}` +
                `${r.date ? ', ' + formatDateString(r.date) : ''}</div>` : '') + fn(r)).join('');
            const places = (r, g) => {
                const x = r.groups.find(q => q.g === g);
                return x ? '<ol>' + x.places.map(p => `<li>${placeText(p)}</li>`).join('') + '</ol>' : '';
            };
            const men = r => places(r, 'MW') ? '<div class="text-muted">Смешанная эстафета</div>' + places(r, 'MW')
                : places(r, 'M') || '<div class="text-muted">нет данных</div>';
            const women = r => places(r, 'W') || (places(r, 'MW') ? '' : '<div class="text-muted">нет данных</div>');
            html += `<tr class="${sport === 'S' ? 'ski' : sport === 'F' ? 'orient' : ''}">` +
                `<td>${++n}&nbsp;${SPORTS[sport].icon}</td>` +
                `<td>${buildEventDate(evt, true)}</td>` +
                `<td>${buildLink(eventPageUrl(evt), evt.name, 'Страница события')}<br><small>${htmlEscape(list[0].place)}</small></td>` +
                `<td>${list.map(r => htmlEscape(r.fmt || 'неизвестно')).join('<br>')}</td>` +
                `<td>${part(men)}</td><td>${part(women)}</td>` +
                `<td>${buildEventResults(evt) || buildEventResults(eventsById.get(evt.parent) ?? {})}${list.filter(r => r.note).map(r => `<div><small>${htmlEscape(r.note)}</small></div>`).join('')}</td></tr>`;
        }
        $('champ_calendar_rows').innerHTML = html || '<tr><td colspan="7" class="text-muted">Ничего не найдено.</td></tr>';
    }

    // --- «Помогите найти» -------------------------------------------------------

    function renderMissing() {
        const list = races.filter(r => inFilter(r) && r.status !== 'full');
        const unknown = list.reduce((n, r) => n + r.unknown, 0);
        $('champ_missing_title').textContent = `Помогите найти: ${unknown} ${pluralRu(unknown, 'место', 'места', 'мест')}`;
        $('champ_missing').hidden = !list.length;
        $('champ_missing_list').innerHTML = list.map(r => {
            const lacks = r.groups.map(({ g, places }) => {
                const miss = places.map((p, i) => p === null ? i + 1 : 0).filter(Boolean);
                return miss.length && `${GROUPS.find(x => x[0] === g)[1].toLowerCase()}: ${miss.length === 3 ? 'все места' : miss.map(i => i + '-е').join(', ')}`;
            }).concat(r.noGroup.map(g => `${GROUPS.find(x => x[0] === g)[1].toLowerCase()}: нет данных`)).filter(Boolean);
            return `<li>${r.date ? formatDateString(r.date, true) : r.year}, ${SPORTS[r.sport].icon} ` +
                `<a href="${eventPageUrl(r.evt)}">${htmlEscape(r.place || r.evt.name)}</a>, ` +
                `${htmlEscape(r.fmt || 'дисциплина неизвестна')} — ${lacks.join('; ')}</li>`;
        }).join('');
    }

    // --- Всё вместе ---------------------------------------------------------------

    function renderStatus() {
        const list = visibleRaces();
        const events = new Set(list.map(r => r.evt.parent && eventsById.has(r.evt.parent) ? r.evt.parent : r.evt.id));
        let html = `${events.size} ${pluralRu(events.size, 'чемпионат', 'чемпионата', 'чемпионатов')}, ` +
            `${list.length} ${pluralRu(list.length, 'гонка', 'гонки', 'гонок')}`;
        if (found?.people.length) {
            const shown = found.people.filter(p => p.results.some(x => inFilter(x.race)))
                .sort((a, b) => b.results.length - a.results.length);
            html += shown.length > 1 ? '. Спортсмены: ' + shown.slice(0, 12).map(p => personLink(p) + otherNames(p)).join(', ') +
                (shown.length > 12 ? ` и ещё ${shown.length - 12}` : '') : shown.length ? `. ${htmlEscape(shown[0].name)}${otherNames(shown[0])}` : '';
        }
        $('champ_status').innerHTML = html;
        $('calSearch').classList.toggle('is-active', Boolean(found));
        const medals = Boolean(found?.people.length);
        $('champ_legend_data').hidden = medals;
        $('champ_legend_medals').hidden = !medals;
    }

    const RENDER = { chrono: renderChrono, rating: renderRating, calendar: renderCalendar };

    function render() {
        for (const tab of TABS) {
            $('champ_tab_' + tab).hidden = tab !== state.tab;
            const button = document.querySelector(`#champ_tabs [data-tab="${tab}"]`);
            button.classList.toggle('active', tab === state.tab);
            button.setAttribute('aria-selected', String(tab === state.tab));
        }
        renderStatus();
        RENDER[state.tab]();
        renderMissing();
        writeUrl();
    }

    function setQuery(text) {
        $('calSearchInput').value = text;
        $('calSearch').classList.toggle('is-open', Boolean(text));
        search();
    }

    function init() {
        readUrl();
        collectRaces();
        initCard();
        for (const name of ['country', 'sport', 'kind', 'sex']) {
            const select = $('champ_' + name);
            select.value = state[name];
            select.addEventListener('change', () => { state[name] = select.value; render(); });
        }
        document.querySelectorAll('#champ_tabs [data-tab]').forEach(b =>
            b.addEventListener('click', () => { state.tab = b.dataset.tab; render(); }));
        document.querySelectorAll('#champ_rating th[data-sort]').forEach(th =>
            th.addEventListener('click', () => { state.sort = th.dataset.sort; renderRating(); }));
        $('champ_rating_more').addEventListener('click', () => { state.all = true; renderRating(); });

        // Клик по имени: поиск этого спортсмена на ленте, без перезагрузки страницы
        document.addEventListener('click', e => {
            const a = e.target.closest('a[data-person]');
            if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
            e.preventDefault();
            setQuery(`"${personQuery(people.get(a.dataset.person))}"`);
            state.tab = 'chrono';
            render();
            $('champ_tabs').scrollIntoView({ block: 'nearest' });
        });

        // Поле поиска общее для сайта, sheet-filter.js сам открывает и очищает его.
        // Поэтому после любого действия с полем сверяем запрос с показанным.
        const input = $('calSearchInput');
        let timer = 0;
        const sync = delay => {
            clearTimeout(timer);
            timer = setTimeout(() => { if (input.value.trim() !== state.query) { search(); render(); } }, delay);
        };
        input.addEventListener('input', () => sync(350));
        input.addEventListener('keydown', () => sync(350));
        input.addEventListener('blur', () => sync(0));
        $('calSearchBtn').addEventListener('click', () => sync(0));

        search();
        render();
    }

    document.addEventListener('DOMContentLoaded', init);
})();
