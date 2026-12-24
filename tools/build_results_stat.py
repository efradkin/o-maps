#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_results_stat.py — статистика по участникам стартов и профили спортсменов.

Читает JSON протоколов data/results/<год>/<id>.json (их делает convert_results.py) и пишет:

  data/results-stat.json        общие числа для charts-spb.html: сколько спортсменов, самый
                                большой возраст, распределение по возрасту и полу. Имён в файле
                                нет, его можно хранить в git и выкладывать на сайт.
  external/results/athletes.json
                                профили спортсменов: имя, год рождения, пол, варианты написания,
                                число стартов. Это персональные данные: файл лежит вне git и на
                                сайт не выкладывается.

Число стартов, участников и рекорд посещаемости здесь не считаются: страница берёт их
сама из полей starters / finishers календаря (js/results-stat.js).

Что считается
-------------
  * местные старты (как --local у convert_results.py), без рогейнов — как диаграмма посещаемости;
  * участие — строка протокола со стартовавшим (без DNS), повторы в «Абсолюте» — один раз.
    У старта берётся тот протокол (split или res), где стартовало больше, как для starters;
  * общая запись многодневки — только дни, которых нет у записей дней;
  * возраст — год старта минус год рождения. Нет года в протоколе — берётся из профиля, нет
    и там — из возрастной группы (М14, Ж45); М21, буквенные группы и сумма лет в эстафете
    (М110) возраста не дают;
  * пол — по имени, фамилии, а если по ним не ясно — по группе.

Профиль спортсмена
------------------
Один человек — одинаковые фамилия, имя и год рождения. Перед сравнением: регистр, «ё» = «е»,
латинские буквы внутри русского слова, отчество отбрасывается, «Имя Фамилия» переставляется,
короткие имена заменяются полными (Дима — Дмитрий).
  * опечатка в годе рождения — тот же человек, если в один день оба года не встречались:
    соседний год — не больше десятой части участий (1–2 — против пятикратного числа); одна
    неверная цифра или две переставленные, разница до 17 лет — 1–2 участия против 20 и более;
  * в протоколе нет года: ищется человек с такими фамилией и именем, подходящий по возрасту
    группы (М14, Ж45), годам, когда он стартовал, и коллективу. Подходит один (или у одного 90%
    участий) — это он; несколько — участие считается, но никому не приписывается; по возрасту
    не подходит никто — это другой человек, без года рождения;
  * полные тёзки одного года — один профиль: различить их по протоколам нельзя;
  * только фамилия, «Резерв» и подобное — не спортсмен (участие считается).
Похожие профили (одна буква в фамилии, при том же имени и годе) сами НЕ объединяются: они
попадают в список suspects файла athletes.json — для проверки.

Ручные правки — external/results/athletes-manual.json (файла может не быть):
  {
    "merge":     [["иванов иван 1985", "иваноф иван 1985"]],     один человек; первый — главный
    "different": [["иванов иван 1985", "иваново иван 1985"]]     разные люди, больше не показывать
    "badYears":  ["иванов иван 1912"]                            год рождения неверный: считать, что его нет
  }
Ключ профиля — поле key: «фамилия имя год» (без года — «фамилия имя»).

Параметры
---------
  --root DIR      корень сайта (по умолчанию — над папкой tools)
  --rogaine       считать и рогейны
  --workers N     процессов для чтения (по умолчанию — по числу ядер)
  -n, --dry-run   ничего не записывать
  -h, --help      эта справка

Порядок: convert_results.py --local → build_results_stat.py → upload_results.py → push.
Если числа не изменились, data/results-stat.json не перезаписывается.
"""

import argparse
import json
import multiprocessing
import os
import re
import sys
import time
from collections import Counter, OrderedDict, defaultdict
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import convert_results as CR        # noqa: E402  правила счёта стартовавших, области «местные»

OG = CR.SR.OG
MAX_AGE = 100           # возраст больше — ошибка в годе рождения
MIN_AGE = 2
AGES = [                # (ключ, подпись, от, до)
    ('0-12', 'до 12', 0, 12), ('13-16', '13–16', 13, 16), ('17-20', '17–20', 17, 20),
    ('21-34', '21–34', 21, 34), ('35-44', '35–44', 35, 44), ('45-54', '45–54', 45, 54),
    ('55-64', '55–64', 55, 64), ('65+', '65 и старше', 65, 999),
]

# --------------------------------------------------------------------------- #
#  Имена                                                                        #
# --------------------------------------------------------------------------- #

# полное имя: другие написания и короткие формы (без «ё»). Саша, Женя, Валя — по полу, см. BOTH
MEN = """
адам | альберт | александр: шура | алексей: леша алеша | анатолий: толя | андрей | антон: антоша | аркадий | арсений: сеня | артем: артемий тема
артур | богдан | борис: боря | вадим | валентин | валерий: валера | василий: вася | виктор: витя | виталий: виталик
владимир: володя вова | владислав: влад | всеволод: сева | вячеслав | геннадий: гена | георгий: жора | герман | глеб | григорий: гриша
данил: даниил данила | денис | дмитрий: дима митя | добрыня | евгений | егор | захар | иван: ваня | игорь | илья | иннокентий | кирилл
климент: клим | константин: костя | лев: лева | лука | леонид: леня | макар | максим: макс | марк | матвей | михаил: миша | мирон | никита
николай: коля | олег | павел: паша | петр: петя | платон | роберт | родион | роман: рома | руслан | савелий: сава савва
ростислав | святослав | семен | сергей: сережа | станислав: стас | степан: степа | тимофей: тима | тихон | тимур | федор: федя | филипп | эдуард: эдик
юрий: юра | ян | яков: яша | ярослав
"""
WOMEN = """
александра | алена | алина | алиса | алла | альбина | анастасия: настя | ангелина | анна: аня | антонина: тоня | арина
валентина | валерия: лера | владислава | варвара: варя | василиса | вера | вероника | виктория: вика | галина: галя | дарья: даша дария
диана | ева | евгения | екатерина: катя | елена: лена | елизавета: лиза | есения | жанна | зинаида: зина | злата | зоя | инна | ирина: ира
карина | кира | кристина | ксения: ксюша | лариса: лара | лидия: лида | лилия: лиля | любовь: люба | людмила: люда | майя
маргарита: рита | марина | мария: маша марья | мила | милана | надежда: надя | наталья: наталия наташа | нина | николь | оксана | олеся | ольга: оля
полина: поля | прасковья | раиса: рая | регина | римма | светлана: света | серафима | снежана | софия: софья соня | таисия: таисья | тамара
татьяна: таня | ульяна: уля | устинья: устиния | эльвира | эмилия | юлиана | юлия: юля | яна | ярослава
"""
BOTH = {'саша': ('александр', 'александра'), 'женя': ('евгений', 'евгения'), 'валя': ('валентин', 'валентина')}

FULL, SEX = {}, {}
for _text, _sex in ((MEN, 'm'), (WOMEN, 'f')):
    for _item in _text.replace('\n', ' | ').split('|'):
        if not _item.strip():
            continue
        _name, _, _alts = _item.partition(':')
        _name = _name.strip()
        SEX[_name] = _sex
        for _x in [_name] + _alts.split():
            FULL[_x] = _name

LOOKALIKE = str.maketrans('aceopxykmtbh', 'асеорхукмтвн')
NOT_PERSON = re.compile(r'\b(резерв\w*|участник\w*|спортсмен\w*|команда|аренда|чип|тест|test|vacant|вакант\w*|лично)\b', re.I)
PATRONYMIC = re.compile(r'(вич|вна|чна|ична|инич|оглы|кызы)$')
SUR_F = re.compile(r'(ова|ева|ина|ына|ская|цкая|ная)$')
SUR_M = re.compile(r'(ов|ев|ин|ын|ский|цкий|ный|ной)$')


def words(name):
    """Слова имени для сравнения: строчные, без «ё», знаков и латинских букв внутри русских слов."""
    s = re.sub(r'\s*-\s*', '-', name.lower().replace('ё', 'е'))
    out = []
    for w in re.findall(r"[^\W\d_]+(?:[-'][^\W\d_]+)*", s):
        if re.search(r'[а-я]', w) and re.search(r'[a-z]', w):
            w = w.translate(LOOKALIKE)
        out.append(w)
    return out


def surname_sex(sur):
    return 'f' if SUR_F.search(sur) else 'm' if SUR_M.search(sur) else ''


def person(last, first, group_sex):
    """(фамилия, полное имя) или None, если это не человек или имя неполное."""
    raw = ' '.join(x for x in (last, first) if x)
    if NOT_PERSON.search(raw) or re.search(r'\d', raw):
        return None
    w = words(raw)
    if len(w) == 3 and PATRONYMIC.search(w[2]):
        w = w[:2]
    if len(w) == 3 and PATRONYMIC.search(w[1]):         # Иван Иванович Иванов
        w = [w[2], w[0]]
    if len(w) < 2 or any(len(x) < 2 for x in w):        # одна фамилия, «Иванов И.»
        return None
    if len(w) == 2 and w[0] in FULL and w[1] not in FULL and w[1] not in BOTH:
        w = [w[1], w[0]]
    sur, name = ' '.join(w[:-1]), w[-1]
    if name in BOTH:
        sex = surname_sex(sur) or group_sex
        if sex:
            name = BOTH[name][sex == 'f']
    return sur, FULL.get(name, name)


def people(r, group_sex):
    """Люди строки протокола: [((фамилия, имя) или None, как записано)]. Обычно один."""
    name = r.get('name') or ''
    if r.get('last') or r.get('first'):
        raw = ' '.join(x for x in (r.get('last'), r.get('first')) if x)
        return [(person(r.get('last'), r.get('first'), group_sex), raw)]
    parts = [p.strip() for p in re.split(r'\s*[/,;+]\s*|\s+и\s+', name) if p.strip()]
    if len(parts) > 1 and all(len(words(p)) >= 2 for p in parts):       # «Иванов Иван, Петров Петр»
        return [(person(p, '', group_sex), p) for p in parts]
    return [(person(name, '', group_sex), name)]


GROUP_WORDS = [(re.compile(r'\b(муж|юнош|мальч|юниоры|men\b|boys)', re.I), 'm'),
               (re.compile(r'\b(жен|девуш|девоч|юниорк|women\b|girls)', re.I), 'f')]
GROUP_CODE = re.compile(r'(?<![^\W_])Н?([МMЖWДHD])(?=$|[\s_\-,.(]|\d|[А-ЯA-Z](?![^\W_]))')


def group_sex(name):
    """Пол по названию группы: 'm', 'f' или '' (общая, не ясно)."""
    found = {sex for rx, sex in GROUP_WORDS if rx.search(name)}
    if re.search(r'(?<![^\W_])(МЖ|ЖМ|MW|WM|MX)', name):
        return ''
    if not found:
        for m in GROUP_CODE.finditer(name):
            c = m.group(1)
            if c in 'HDД' and not re.match(r'\s?\d\d', name[m.end():]):     # H21, D21; а «D» — дистанция
                continue
            found.add('m' if c in 'МMH' else 'f')
    return found.pop() if len(found) == 1 else ''


def group_age(name, relay):
    """Возраст по группе (М14 — 14, Ж45 — 45) или None. М21 и сумма лет в эстафете — None."""
    m = re.search(r'(?<![^\W_])Н?[МMЖWHD]Ж?[\s_\-]?(\d{1,2})(?!\d)', name) \
        or re.search(r'(?:юнош|девуш|мальч|девоч|юниор)\D*(\d{1,2})(?!\d)', name, re.I)
    if not m:
        return None
    a = int(m.group(1))
    if 7 <= a <= 20:
        return a
    return a if not relay and 35 <= a <= 80 and a % 5 == 0 else None


# --------------------------------------------------------------------------- #
#  Чтение протоколов                                                            #
# --------------------------------------------------------------------------- #

def chosen_starts(doc):
    """Старты документа, по одному протоколу на старт — тот же выбор, что у starters
    (convert_results.section_counts): split или res, где стартовало больше; из стартов
    с пометкой «=» одной даты — наибольший."""
    by = OrderedDict()
    for f in CR.SECTIONS:
        for st in doc.get(f) or []:
            n = CR.counts(st)[0]
            sid = CR.start_id(st)
            old = by.get(sid)
            if old is None:
                by[sid] = [n, st, bool(st.get('max')) and not st.get('sum')]
            else:
                old[2] = old[2] or bool(st.get('max')) and not st.get('sum')
                if n > old[0]:
                    old[0], old[1] = n, st
    top = {}
    for (day, _), (n, _st, mx) in by.items():
        if mx:
            top[day] = max(top.get(day, 0), n)
    for (day, _), (n, st, mx) in by.items():
        if mx:
            if n != top.get(day):
                continue
            top[day] = None             # при равенстве — один
        yield st


def read_doc(job):
    """Процесс: (id, путь) -> (id, [(дата, [(человек, запись, год, пол группы, возраст группы, коллектив, число)])], ошибка)."""
    rid, path = job
    try:
        doc = CR.load_doc(path)
        out = []
        for st in chosen_starts(doc):
            rows = Counter()
            groups = {}
            keep = {id(r) for r in CR.unique_rows(st) if CR.started(r)}
            for c in st.get('classes') or []:
                gname = str(c.get('name') or '')
                for r in c['results']:
                    if id(r) not in keep:
                        continue
                    g = '%s\0%s' % (gname, r.get('group') or '')
                    key = (g, r.get('leg') is not None)
                    if key not in groups:
                        own = str(r.get('group') or '')
                        groups[key] = (group_sex(own) or group_sex(gname),
                                       group_age(own, key[1]) or group_age(gname, key[1]))
                    gs, ga = groups[key]
                    year = r.get('year')
                    year = year if isinstance(year, int) else None
                    who = people(r, gs)
                    team = team_key(r.get('team'))
                    for p, raw in who:
                        rows[(p, raw, year if len(who) == 1 else None, gs, ga, team)] += 1
            out.append((st.get('date') or doc.get('date') or '', [k + (n,) for k, n in rows.items()]))
        return rid, out, None
    except Exception as e:                              # один битый файл не должен остановить всё
        return rid, [], '%s: %s' % (type(e).__name__, e)


# --------------------------------------------------------------------------- #
#  Профили                                                                      #
# --------------------------------------------------------------------------- #

class Profile:
    __slots__ = ('who', 'years', 'dates', 'names', 'sexes', 'teams', 'n', 'year', 'first', 'last')

    def __init__(self, who, year):
        self.who, self.year, self.n = who, year, 0
        self.years, self.dates, self.names, self.sexes, self.teams = \
            Counter(), set(), Counter(), Counter(), Counter()

    @property
    def key(self):
        return ' '.join(self.who) + (' %d' % self.year if self.year else '')

    def add(self, day, raw, year, sex, team, n):
        self.n += n
        self.dates.add(day)
        self.names[' '.join(raw.split())] += n
        if year:
            self.years[year] += n
        if sex:
            self.sexes[sex] += n
        if team:
            self.teams[team] += n

    def absorb(self, other):
        self.n += other.n
        self.dates |= other.dates
        for f in ('years', 'names', 'sexes', 'teams'):
            getattr(self, f).update(getattr(other, f))

    def sex(self):
        known = SEX.get(self.who[1]) or surname_sex(self.who[0])
        if known:
            return known
        top = self.sexes.most_common(2)
        return top[0][0] if top and (len(top) == 1 or top[0][1] > top[1][1]) else ''


def valid_year(year, day):
    """Год рождения, если возраст правдоподобен, иначе None. «85» — 1985, «05» — 2005."""
    if year and 0 < year < 100 and day[:4].isdigit():
        year += 2000 if int(day[:4]) - 2000 - year >= MIN_AGE else 1900
    return year if year and day[:4].isdigit() and MIN_AGE <= int(day[:4]) - year <= MAX_AGE else None


def year_typo(y, z, a, b):
    """Год y (профиль a) — опечатка в годе z (профиль b): редкий против частого, вместе в один
    день не встречались. Соседний год — до десятой части участий; одна неверная цифра или две
    переставленные (разница до 17 лет, чтобы не слить отца с сыном) — не больше 2 против 20."""
    if a.dates & b.dates:
        return False
    if abs(y - z) == 1:
        return a.n * 5 <= b.n if a.n <= 2 else a.n * 10 <= b.n
    return a.n <= 2 and b.n >= 20 and abs(y - z) <= 17 and one_edit(str(y), str(z)) \
        and len(str(y)) == len(str(z))


def fits(p, day, ga, strict):
    """Подходит ли профиль строке без года: strict=False — возраст возможен (иначе это другой
    человек), strict=True — ещё и группа своя, и год старта рядом с другими его стартами."""
    if not day[:4].isdigit():
        return True
    now = int(day[:4])
    age = now - p.year
    if not 4 <= age <= MAX_AGE:
        return False
    if ga is not None and (age > ga + (1 if strict else 3) if ga <= 20 else age < ga - (1 if strict else 8)):
        return False
    if not strict:
        return True
    if ga is not None and (age < ga - 4 if ga <= 20 else age > ga + 14):
        return False
    return p.first - 2 <= now <= p.last + 2


def choose(ps, day, ga, team):
    """Чья строка без года: Profile; None — подходят несколько; False — никто не подходит по возрасту."""
    can = [p for p in ps if fits(p, day, ga, False)]
    if not can:
        return False
    if len(can) > 1:
        can = [p for p in can if fits(p, day, ga, True)] or can
    if len(can) > 1 and team:
        can = [p for p in can if p.teams[team]] or can
    top = max(can, key=lambda p: p.n)
    return top if top.n >= 0.9 * sum(p.n for p in can) else None


def team_key(team):
    """Коллектив для сравнения; «лично» и пустой — ''."""
    w = words(str(team or ''))
    return '' if not w or w[0].startswith('личн') else ' '.join(w)


def build_profiles(rows, manual):
    """-> (профили {ключ: Profile}, find(строка) -> Profile | None, сколько участий без профиля)."""
    by_name = defaultdict(dict)                         # (фамилия, имя) -> {год: Profile}
    for day, who, raw, year, gs, _ga, team, n in rows:
        if who and year:
            ps = by_name[who]
            if year not in ps:
                ps[year] = Profile(who, year)
            ps[year].add(day, raw, year, gs, team, n)

    moved = {}                                          # (человек, год) -> Profile
    for who, ps in by_name.items():
        years = sorted(ps, key=lambda y: -ps[y].n)
        for y in reversed(years):
            for z in years:
                if y != z and z in ps and year_typo(y, z, ps[y], ps[z]):
                    ps[z].absorb(ps.pop(y))
                    moved[who, y] = ps[z]
                    break
    for ps in by_name.values():                         # годы первого и последнего старта — по строкам с годом
        for p in ps.values():
            days = [int(d[:4]) for d in p.dates if d[:4].isdigit()]
            p.first, p.last = min(days, default=0), max(days, default=9999)

    # строки без года: сначала решение по всем, потом — прибавить (решение не зависит от порядка)
    free, loose = {}, 0
    known = {who: list(ps.values()) for who, ps in by_name.items()}
    for day, who, raw, year, gs, ga, team, n in rows:
        if who and not year and (who, day, ga, team) not in free:
            free[who, day, ga, team] = choose(known[who], day, ga, team) if who in known else False
    for day, who, raw, year, gs, ga, team, n in rows:
        if who and not year:
            p = free[who, day, ga, team]
            if p is False:                              # такого возраста нет ни у кого — человек без года
                ps = by_name[who]
                if None not in ps:
                    ps[None] = Profile(who, None)
                p = free[who, day, ga, team] = ps[None]
            if p is None:
                loose += n
            else:
                p.add(day, raw, None, gs, team, n)

    profiles = {p.key: p for ps in by_name.values() for p in ps.values()}
    joined, missing = {}, []
    for group in manual.get('merge') or []:
        keys = [manual_key(k) for k in group]
        main = joined.get(keys[0], profiles.get(keys[0]))
        for k in keys[1:]:
            other = joined.get(k, profiles.get(k))
            if main is None or other is None:
                missing.append(' = '.join(group))
            elif other is not main:
                main.absorb(other)
                joined[other.key] = main
                del profiles[other.key]
    if missing:
        print('athletes-manual.json: нет таких профилей: ' + '; '.join(missing), file=sys.stderr)

    def find(who, year, day, ga, team):
        if who is None:
            return None
        p = free[who, day, ga, team] if not year else moved.get((who, year)) or by_name[who].get(year)
        while p is not None and p.key in joined:
            p = joined[p.key]
        return p
    return profiles, find, loose


def manual_key(k):
    return ' '.join(words(re.sub(r'\d', '', k)) + re.findall(r'\d{4}', k))


def one_edit(a, b):
    """Слова отличаются ровно одной буквой (замена, пропуск, лишняя) или перестановкой соседних."""
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    if len(a) == len(b):
        return a[i + 1:] == b[i + 1:] or (a[i:i + 2] == b[i:i + 2][::-1] and a[i + 2:] == b[i + 2:])
    return a[i + 1:] == b[i:] or a[i:] == b[i + 1:]


def suspects(profiles, manual):
    """Пары похожих профилей: то же имя и год, фамилия отличается одной буквой, в один день
    вместе не встречались."""
    skip = {frozenset(manual_key(k) for k in x) for x in manual.get('different') or []}
    blocks = defaultdict(list)
    for p in profiles.values():
        if p.year and len(p.who[0]) >= 5:
            blocks[p.who[1], p.year].append(p)
    out = []
    for lst in blocks.values():
        # общий ключ у слов с одной правкой: слово без одной буквы
        near = defaultdict(set)
        for i, p in enumerate(lst):
            s = p.who[0]
            for w in {s} | {s[:k] + s[k + 1:] for k in range(len(s))}:
                near[w].add(i)
        pairs = {(i, j) for ids in near.values() for i in ids for j in ids if i < j}
        for i, j in pairs:
            a, b = sorted((lst[i], lst[j]), key=lambda p: (-p.n, p.key))
            if one_edit(a.who[0], b.who[0]) and not a.dates & b.dates and frozenset((a.key, b.key)) not in skip:
                out.append([a.key, b.key])
    return sorted(out)


# --------------------------------------------------------------------------- #
#  Запуск                                                                       #
# --------------------------------------------------------------------------- #

def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def save_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + '.tmp', 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(text)
    os.replace(path + '.tmp', path)


def collect(root, rogaine):
    """[(id, путь JSON)] местных записей и календарь (Parents)."""
    par = CR.Parents(os.path.join(root, 'js'))
    local = CR.scope_filter(root, par, False, True)
    folder = os.path.join(root, 'data', 'results')
    jobs = []
    for year in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        sub = os.path.join(folder, year)
        for fn in sorted(os.listdir(sub)) if os.path.isdir(sub) else []:
            rid, ext = os.path.splitext(fn)
            if ext != '.json' or rid not in par.meta or not local(rid):
                continue
            types = par.meta[rid].get('type') or par.meta.get(par.parent.get(rid), {}).get('type') or []
            if not rogaine and any('ROGAINE' in t for t in types):
                continue
            jobs.append((rid, os.path.join(sub, fn)))
    return jobs, par


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument('--rogaine', action='store_true')
    ap.add_argument('--workers', type=int, default=os.cpu_count() or 1)
    ap.add_argument('-n', '--dry-run', action='store_true')
    a = ap.parse_args()
    t0 = time.time()
    root = os.path.abspath(a.root)
    store = os.path.join(root, 'external', 'results')
    manual = load_json(os.path.join(store, 'athletes-manual.json'), {})
    jobs, par = collect(root, a.rogaine)
    if not jobs:
        sys.exit('в data/results нет JSON местных стартов — сначала запустите convert_results.py --local')

    docs, errors = {}, []
    prog = OG.Progress(len(jobs))
    with multiprocessing.Pool(max(1, a.workers)) as pool:
        for i, (rid, starts, err) in enumerate(pool.imap_unordered(read_doc, jobs, chunksize=4), 1):
            docs[rid] = starts
            if err:
                errors.append('%s: %s' % (rid, err))
            prog.update(i, 'чтение протоколов')

    # общая запись многодневки: дни, которые есть у записей дней, — из них
    rows, events = [], {}
    bad_years = {manual_key(k) for k in manual.get('badYears') or []}
    for rid in sorted(docs):
        kids = {day for k in par.children.get(rid, []) if k != rid for day, _ in docs.get(k, [])}
        for day, lst in docs[rid]:
            if day in kids:
                continue
            for who, raw, year, gs, ga, team, n in lst:
                year = valid_year(year, day)
                if who and year and '%s %d' % (' '.join(who), year) in bad_years:
                    year = None
                rows.append((day, who, raw, year, gs, ga, team, n))
                if who:
                    events.setdefault((who, year, day), rid)

    profiles, find, loose = build_profiles(rows, manual)
    ages, sexes, total, no_age, no_person = Counter(), Counter(), 0, 0, 0
    oldest = {}                                         # ключ профиля -> (возраст, день, id записи, подтверждён)
    for day, who, raw, year, gs, ga, team, n in rows:
        p = find(who, year, day, ga, team)
        total += n
        no_person += 0 if who else n
        sexes[(p.sex() if p else who and (SEX.get(who[1]) or surname_sex(who[0]))) or gs or '?'] += n
        born = p.year if p and p.year else year
        age = int(day[:4]) - born if born and valid_year(born, day) else ga
        if age is None:
            no_age += n
        else:
            ages[next(k for k, _, lo, hi in AGES if lo <= age <= hi)] += n
        if p and year and valid_year(born, day):        # рекорд — только по строкам, где год есть в протоколе
            age = int(day[:4]) - born
            if age > oldest.get(p.key, (0,))[0]:
                oldest[p.key] = (age, day, events[who, year, day])
    # год рождения надёжен, если он стоит в протоколах хотя бы двух дней
    top = sorted(((v, k) for k, v in oldest.items()), key=lambda x: (-x[0][0], x[0][1]))
    sure = [x for x in top if profiles[x[1]].years[profiles[x[1]].year] >= 2 and len(profiles[x[1]].dates) >= 2]

    people_sex = Counter(p.sex() or '?' for p in profiles.values())
    stat = OrderedDict([
        ('format', 'o-maps-results-stat'), ('version', 1), ('updated', date.today().isoformat()),
        ('protocols', sum(len(v) for v in docs.values())),
        ('entries', total),
        ('athletes', OrderedDict([('total', len(profiles)), ('m', people_sex['m']), ('f', people_sex['f']),
                                  ('unknown', people_sex['?'])])),
        ('sex', OrderedDict([('m', sexes['m']), ('f', sexes['f']), ('unknown', sexes['?'])])),
        ('ages', [OrderedDict([('label', lab), ('n', ages[k])]) for k, lab, _, _ in AGES]),
        ('ageUnknown', no_age),
    ])
    if sure:
        (age, day, rid), _ = sure[0]
        stat['maxAge'] = OrderedDict([('age', age), ('date', day), ('event', rid)])

    similar = suspects(profiles, manual)
    path = os.path.join(root, 'data', 'results-stat.json')
    old = load_json(path, {})
    same = {k: v for k, v in old.items() if k != 'updated'} == \
        {k: v for k, v in json.loads(json.dumps(stat)).items() if k != 'updated'}
    if not a.dry_run:
        if not same:
            save_text(path, json.dumps(stat, ensure_ascii=False, indent=1) + '\n')
        dump = lambda v: json.dumps(v, ensure_ascii=False)       # noqa: E731
        lines = []
        for k in sorted(profiles):
            p = profiles[k]
            days = sorted(d for d in p.dates if d)
            o = OrderedDict([('key', k), ('name', p.names.most_common(1)[0][0]), ('year', p.year), ('sex', p.sex()),
                             ('entries', p.n), ('first', days[0] if days else None), ('last', days[-1] if days else None),
                             ('variants', dict(p.names.most_common()) if len(p.names) > 1 else None),
                             ('years', {str(y): n for y, n in p.years.most_common()} if len(p.years) > 1 else None)])
            lines.append(dump(OrderedDict((f, v) for f, v in o.items() if v)))
        save_text(os.path.join(store, 'athletes.json'),
                  '{"format":"o-maps-athletes","version":1,\n"suspects":[\n%s\n],\n"athletes":[\n%s\n]}\n'
                  % (',\n'.join(map(dump, similar)), ',\n'.join(lines)))

    pct = lambda n: '%d%%' % round(100 * n / max(total, 1))      # noqa: E731
    print('Записей %d, участий %d, спортсменов %d (м %d, ж %d, не ясно %d)'
          % (len(docs), total, len(profiles), people_sex['m'], people_sex['f'], people_sex['?']))
    print('Возраст не известен: %s участий; пол не известен: %s; имя неполное: %d; тёзки без года: %d'
          % (pct(no_age), pct(sexes['?']), no_person, loose))
    print('Похожих профилей: %d (список suspects в external/results/athletes.json)' % len(similar))
    print('Самые старшие (проверьте год рождения; «?» — год есть только в одном протоколе, на сайт не идёт):')
    sure_keys = {k for _, k in sure}
    for (age, day, rid), k in top[:10]:
        print('  %s %d — %s, %s, %s' % (' ' if k in sure_keys else '?', age, k, day, rid))
    for e in errors:
        print('НЕ ПРОЧИТАН ' + e, file=sys.stderr)
    print('data/results-stat.json: ' + ('пробный запуск, не записан' if a.dry_run else 'без изменений' if same else 'записан'))
    print('Время: %s' % OG.duration(time.time() - t0), file=sys.stderr)
    return 1 if errors else 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit('\nпрервано')
