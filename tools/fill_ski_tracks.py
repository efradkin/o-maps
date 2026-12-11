#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fill_ski_tracks.py — поле track (лыжная трасса O-Maps) у записей js/calendar-ski.js.

Что делает
----------
Для лыжных гонок без поля track ищет трассу в js/tracks-ski.js и вписывает
её ID. На сайте у такой гонки рядом с местом появляется значок 🚸 — ссылка
на трассу на карте ski-tracks.html (getEventTrackUrl() в js/utils.js).
Записи, у которых track уже есть, не трогаются (ручное значение главнее);
для них только проверяется, что такая трасса есть.

ID трассы
---------
Отдельного поля id у трасс нет. ID — имя первого GPX-файла трассы без папки
и суффикса _omaps.gpx:
    tracks/ski/ohtapark_ski_omaps.gpx  ->  ohtapark_ski
Это то же значение, что в параметре ?track= страниц tracks.html и
ski-tracks.html (gpxTrackId() и isTrackForParam() в js/utils.js) и в поиске
(trackId() в build_search_index.js). Если у трассы несколько GPX (объект gpx),
берётся первый: его и рисует карта; страница находит трассу и по ID любого её
GPX. Переименовали файл — ID поменялся: скрипт сообщит о track, для которых
трассы больше нет («track указывает на несуществующую трассу»).

Как сопоставляется (по порядку)
--------------------------------
1. Словарь мест PLACES (в начале скрипта): place записи подходит под шаблон —
   берётся трасса из словаря. Если у записи есть coord и до этой трассы дальше
   MAX_ALIAS_KM (3 км) — не вписывается, а идёт в «Спорные» (неверен словарь
   или coord).
2. Координаты: трассы, у которых ближайшая точка GPX не дальше NEAR_KM
   (500 м) от coord. Одна — берётся она. Несколько — та, чьё название есть в
   place или name записи (все слова названия от 4 букв); не вышло — в
   «Спорные» со списком трасс и расстояний.
3. Название: place записи совпадает с названием трассы (без регистра,
   кавычек, «г.», «п.» и т.п.), и такое название среди лыжных трасс одно.
Иначе запись остаётся без track; в отчёте — места таких записей по
частоте: по ним видно, что стоит добавить в словарь.

Словарь PLACES ведётся вручную: шаблон (регулярное выражение по place, без
учёта регистра) -> ID трассы. Первый подошедший шаблон выигрывает, поэтому
более точные шаблоны — выше («виролайнен» выше «кавголово»).

Запрет. Запись со строкой-комментарием «// ! track» (или «// ! *») не получает
track, а закомментированное значение («// track: utc_ski») больше не
предлагается — как в sync_calendar.py.

Вызов из sync_calendar.py
-------------------------
Шаг tracks (последний): --src — временная копия календаря, --root — корень
сайта (оттуда js/tracks-ski.js и GPX), ключи области — те же, что у прогона,
и --quiet (без -v): короткий отчёт без «Спорных» и мест без трассы.

Общие правила: правка на месте в --src, повторный запуск ничего не меняет,
файл без изменений не перезаписывается, кодировка и переводы строк
сохраняются, перед записью — node --check. Перед запуском держите git чистым
и смотрите -n.

Ключи:
  --src DIR        каталог с calendar-*.js или корень сайта (по умолчанию js).
  --root DIR       корень сайта: js/tracks-ski.js и tracks/ (по умолчанию —
                   каталог над --src).
  --fresh [N]      старты за последние N дней (по умолчанию 14) и будущие.
  --year Y         старты года Y (YYYY или YYYY-YYYY; можно повторять).
  --all            вся история (по умолчанию, если не задан ни один из
                   --fresh, --year, --all: скрипт быстрый).
  --id ID          только эти записи (можно повторять).
  -n, --dry-run    ничего не записывать, только показать.
  -v, --verbose    подробный отчёт: ещё и все записи без трассы с coord.
  --quiet          короткий отчёт: итог и вписанные записи (для sync_calendar.py).
  --zip FILE       упаковать изменённый calendar-ski.js в архив (внутри —
                   каталог js/); при -n и без изменений архив не создаётся.
  --out [FILE]     дублировать отчёт в файл FILE (UTF-8), без имени —
                   fill_ski_tracks_out.txt в текущем каталоге.
  -h, --help       справка.

Пока считаются расстояния до трасс, в консоли одной строкой показывается
прогресс (как в fill_ogps.py); строки прогресса нет, если вывод
перенаправлен в файл.

Примеры (из корня репозитория):
  python tools/fill_ski_tracks.py -n               # вся история, что будет вписано
  python tools/fill_ski_tracks.py                  # то же с записью
  python tools/fill_ski_tracks.py --year 2026 -n -v --out
  python tools/fill_ski_tracks.py --fresh 30
  python tools/fill_ski_tracks.py --id SKI_20260222_2 -n -v
"""

import argparse
import datetime as dt
import math
import os
import re
import sys
import time
import zipfile

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
sys.dont_write_bytecode = True
import fill_ogps as OG          # noqa: E402  прогресс, Tee
import fill_bulletins as FB     # noqa: E402  разбор js-файлов, запись, node --check
import sync_calendar as SC      # noqa: E402  разбор и правка записей календаря

CAL = 'calendar-ski.js'
NEAR_KM = 0.5       # coord ближе к трассе — трасса-кандидат
MAX_ALIAS_KM = 3    # словарь не применяется, если coord дальше от его трассы

# Место (регулярное выражение по place, без учёта регистра) -> ID трассы.
# В Python \b с русскими буквами работает, но в шаблонах лучше явно: (\s|,|$).
PLACES = [
    (r'виролайнен', 'kavgolovo_virolaynen_ski'),
    (r'сшор|сдюсшор', 'pargolovo_ski_2026'),
    (r'кавголово|утц|усб|фтц', 'utc_ski'),
    (r'токсово.*динамо', 'kavgolovo_dinamo_ski'),
    (r'(^|[^а-яё])ска([^а-яё]|$)', 'toksovo_cup_17_ski'),    # Токсово, база СКА
    (r'вифк', 'vifk_ski'),
    (r'охта.?парк', 'ohtapark_ski'),
    (r'гарболово', 'garbolovo_tourist_ski'),
    (r'орехово', 'orekhovo_12_ski_2026'),
    (r'парголово', 'pargolovo_ski_2026'),
    (r'крестовский', 'krestovsky_ski'),
    (r'можайск', 'mozhaika_dudergof_ski'),
    (r'красное озеро|коробицыно', 'red_lake_ski'),
    (r'прибой', 'zelenogorsk_marathon_17_ski'),
    (r'зеленогорск', 'zelenogorsk_marathon_17_ski'),          # б/о «Прибой»
    (r'сертолово', 'sertolovo_ski'),
    (r'муринский парк', 'murinsky_ski'),
    (r'отдельный парк', 'pushkin_otdelny_ski_2026'),
    (r'полежаевский', 'polezhaevsky_park_ski'),
    (r'туутари', 'tuutari_ski'),
    (r'тул+онск', 'kronshtadt_ski'),
    (r'игора', 'igora_ski_10km'),
    (r'кировск(?!ие)', 'kirovsk_lenoblast_ski'),
    (r'лемболово', 'lembolovo_ski'),
    (r'малахит', 'sosnovy_bor_malakhit'),
    (r'^пески(\s|,|$)', 'peski_jarvi_total'),
]


# ------------------------------------------------------------------ трассы

def raw(t, f):
    return t[f['vstart']:f['vend']] if f else ''


def gpx_paths(t, f):
    """Пути GPX трассы: строка или объект {подпись: путь} — по порядку."""
    v = raw(t, f).strip()
    if v.startswith('{'):
        items = [(g['key'], FB.single_string(raw(t, g)))
                 for g in FB.parse_fields(t, f['vstart'], f['vend'] - 1)]
        # порядок как у Object.values() в JS: ключи-числа ('2025', '1') — первыми, по
        # возрастанию, остальные — как записаны; первый путь рисует карта (getFirstTrack)
        num = sorted((int(k), p) for k, p in items if re.fullmatch(r'0|[1-9]\d*', k))
        rest = [p for k, p in items if not re.fullmatch(r'0|[1-9]\d*', k)]
        return [p for p in [p for _, p in num] + rest if p]
    p = FB.single_string(v)
    return [p] if p else []


def gpx_track_id(p):
    """Как gpxTrackId() в js/utils.js."""
    name = re.split(r'[?#]', p)[0].rsplit('/', 1)[-1]
    name = re.sub(r'\.[^.]+$', '', name)
    return name[:-6] if name.endswith('_omaps') else name


def norm(s):
    s = (s or '').lower().replace('ё', 'е')
    s = re.sub(r'["«»“”\'()]', ' ', s)
    s = re.sub(r'(^|\s)(г|п|пос|д|дер|ст|жд/ст)\.\s*', ' ', s)
    s = re.sub(r'[.,;:\-–—/]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def load_tracks(path):
    t, _, _ = FB.read_js(path)
    out = []
    for s, e in FB.find_records(t):
        fm = {f['key']: f for f in FB.parse_fields(t, s, e)}
        paths = gpx_paths(t, fm.get('gpx'))
        if not paths:
            continue
        name = FB.single_string(raw(t, fm.get('name'))) or ''
        out.append(dict(name=name, paths=paths, id=gpx_track_id(paths[0]), norm=norm(name)))
    return out


# ------------------------------------------------------------------ точки GPX

POINT = re.compile(r'<(?:trkpt|rtept|wpt)\b[^>]*>')
LAT = re.compile(r'lat="([-\d.]+)"')
LON = re.compile(r'lon="([-\d.]+)"')


def km(a, b):
    rad = math.pi / 180
    d_lat, d_lon = (b[0] - a[0]) * rad, (b[1] - a[1]) * rad
    h = math.sin(d_lat / 2) ** 2 + math.cos(a[0] * rad) * math.cos(b[0] * rad) * math.sin(d_lon / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


class Points:
    """Точки GPX трасс (читаются по первому запросу) и расстояние до них."""

    def __init__(self, root):
        self.root = root
        self.cache = {}

    def get(self, tr):
        if tr['id'] not in self.cache:
            pts = []
            for p in tr['paths']:
                fn = os.path.join(self.root, p)
                if not os.path.isfile(fn):
                    continue
                with open(fn, encoding='utf-8', errors='replace') as f:
                    text = f.read()
                for m in POINT.finditer(text):
                    la, lo = LAT.search(m.group(0)), LON.search(m.group(0))
                    if la and lo:
                        pts.append((float(la.group(1)), float(lo.group(1))))
            box = None
            if pts:
                box = (min(p[0] for p in pts), min(p[1] for p in pts),
                       max(p[0] for p in pts), max(p[1] for p in pts))
            self.cache[tr['id']] = (pts, box)
        return self.cache[tr['id']]

    def distance_km(self, coord, tr):
        pts, box = self.get(tr)
        if not box:
            return math.inf
        # грубый отсев по рамке: 0.05° широты ≈ 5.5 км
        if (coord[0] < box[0] - 0.05 or coord[0] > box[2] + 0.05 or
                coord[1] < box[1] - 0.1 or coord[1] > box[3] + 0.1):
            return math.inf
        return min(km(coord, p) for p in pts)


# ------------------------------------------------------------------ сопоставление

def coord_of(rec):
    c = rec.get('coord')
    if isinstance(c, list) and len(c) == 2:
        try:
            return float(c[0]), float(c[1])
        except (TypeError, ValueError):
            return None
    return None


class Matcher:
    def __init__(self, tracks, points):
        self.tracks = tracks
        self.points = points
        self.by_id = {}
        for tr in tracks:
            for p in tr['paths']:
                self.by_id.setdefault(gpx_track_id(p), tr)
        self.name_count = {}
        for tr in tracks:
            self.name_count[tr['norm']] = self.name_count.get(tr['norm'], 0) + 1
        self.places = [(re.compile(rx, re.I), tid) for rx, tid in PLACES]
        self.bad_places = [tid for _, tid in PLACES if tid not in self.by_id]

    @staticmethod
    def mentions(rec, tr):
        text = ' %s %s ' % (norm(rec.get('place')), norm(rec.get('name')))
        words = [w for w in tr['norm'].split(' ') if len(w) >= 4]
        return bool(words) and all(w in text for w in words)

    def match(self, rec):
        """-> (id, как) | (None, почему спорно) | (None, None)."""
        place = rec.get('place') or ''
        coord = coord_of(rec)
        for rx, tid in self.places:
            if not rx.search(place):
                continue
            tr = self.by_id.get(tid)
            if not tr:
                return None, 'словарь: нет трассы %s' % tid
            if coord:
                d = self.points.distance_km(coord, tr)
                if d > MAX_ALIAS_KM:
                    return None, 'словарь даёт %s, но coord в %s км от трассы' % (
                        tid, '>10' if d == math.inf else '%.1f' % d)
                return tr['id'], 'словарь, coord в %d м' % round(d * 1000)
            return tr['id'], 'словарь'

        if coord:
            near = [(self.points.distance_km(coord, tr), tr) for tr in self.tracks]
            near = sorted([x for x in near if x[0] <= NEAR_KM], key=lambda x: x[0])
            if len(near) == 1:
                return near[0][1]['id'], 'coord, %d м' % round(near[0][0] * 1000)
            if len(near) > 1:
                named = [x for x in near if self.mentions(rec, x[1])]
                if len(named) == 1:
                    return named[0][1]['id'], 'coord + название, %d м' % round(named[0][0] * 1000)
                return None, 'неоднозначно по coord: ' + '; '.join(
                    '%s (%s, %d м)' % (tr['id'], tr['name'], round(d * 1000)) for d, tr in near)

        n = norm(place)
        if n:
            same = [tr for tr in self.tracks if tr['norm'] == n]
            if len(same) == 1 and self.name_count.get(n) == 1:
                return same[0]['id'], 'название'
        return None, None


# ------------------------------------------------------------------ главное

def main(argv=None):
    ap = argparse.ArgumentParser(description='Поле track (лыжная трасса) у записей calendar-ski.js '
                                             '(подробности — в шапке файла).')
    ap.add_argument('--src', default='js', help='каталог с calendar-*.js или корень сайта (по умолч. js)')
    ap.add_argument('--root', help='корень сайта (по умолч. — каталог над --src)')
    ap.add_argument('--fresh', nargs='?', type=int, const=SC.FRESH_DEFAULT, metavar='N',
                    help='старты за последние N дней и будущие (по умолч. %d)' % SC.FRESH_DEFAULT)
    ap.add_argument('--year', action='append', default=[], metavar='Y',
                    help='старты года Y (YYYY или YYYY-YYYY; можно несколько раз)')
    ap.add_argument('--all', action='store_true', help='вся история (по умолчанию)')
    ap.add_argument('--id', action='append', metavar='ID', help='только эти записи')
    ap.add_argument('-n', '--dry-run', action='store_true', help='ничего не записывать')
    ap.add_argument('-v', '--verbose', action='store_true', help='подробный отчёт')
    ap.add_argument('--quiet', action='store_true', help='короткий отчёт (для sync_calendar.py)')
    ap.add_argument('--zip', help='упаковать изменённый файл в архив')
    ap.add_argument('--out', nargs='?', const='fill_ski_tracks_out.txt', metavar='FILE',
                    help='дублировать отчёт в файл (по умолч. fill_ski_tracks_out.txt)')
    a = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(errors='replace')
    if a.out:
        sys.stdout = OG.Tee(sys.stdout, a.out)
    if sum(bool(x) for x in (a.fresh is not None, a.year, a.all)) > 1:
        ap.error('--fresh, --year и --all взаимоисключающие')
    try:
        years = SC.parse_years(a.year)
    except ValueError as ex:
        ap.error('--year: ожидается YYYY или YYYY-YYYY, получено %s' % ex)
    if years:
        scope = SC.Scope('years', years=years)
    elif a.fresh is not None:
        if a.fresh < 0:
            ap.error('--fresh: число дней не может быть отрицательным')
        scope = SC.Scope('fresh', since=dt.date.today() - dt.timedelta(days=a.fresh))
    else:
        scope = SC.Scope('all')
    quiet = a.quiet and not a.verbose
    src = FB.resolve_src(a.src)
    root = os.path.abspath(a.root or os.path.dirname(os.path.abspath(src)))
    t0 = time.time()
    print('Область: %s%s' % ('записи ' + ', '.join(a.id) if a.id else scope,
                             ' (dry-run)' if a.dry_run else ''))

    tracks_js = os.path.join(root, 'js', 'tracks-ski.js')
    if not os.path.isfile(tracks_js):
        sys.exit('Не найден %s (задайте --root)' % tracks_js)
    if not os.path.isfile(os.path.join(src, CAL)):
        sys.exit('В %s нет %s' % (src, CAL))
    matcher = Matcher(load_tracks(tracks_js), Points(root))
    for tid in matcher.bad_places:
        print('!! словарь PLACES: трассы %s нет в tracks-ski.js' % tid)

    cal = SC.Calendar(src)
    cfile = cal.files[CAL]
    if cfile.error:
        sys.exit('!! %s не разобран: %s' % (CAL, cfile.error))
    ids = set(a.id or [])
    recs = [r for r in cfile.recs if (r.id in ids if ids else
                                      (r.d0 is not None and scope.hits(r.d0, r.d1)))]

    found, problems, missing, broken, blocked = [], [], [], [], []
    kept = 0
    prog = OG.Progress(len(recs))
    for i, rec in enumerate(recs, 1):
        prog.update(i, 'записей')
        if rec.get('track') is not None:
            kept += 1
            if rec.get('track') not in matcher.by_id:
                broken.append(rec)
            continue
        tid, how = matcher.match(rec)
        if tid:
            if rec.set('track', tid, how):
                found.append((rec, tid, how))
            else:
                blocked.append((rec, tid, how))
        elif how:
            problems.append((rec, how))
        else:
            missing.append(rec)

    def line(r):
        return '%s  %s  —  %s' % (r.id, r.get('place') or '', r.get('name') or '')

    print('Записей: %d; track уже был: %d; найдено: %d; спорных: %d; без трассы: %d' % (
        len(recs), kept, len(found), len(problems), len(missing)))
    if found:
        by_how = {}
        for _, _, how in found:
            key = how.split(',')[0]
            by_how[key] = by_how.get(key, 0) + 1
        print('Как найдено: ' + ', '.join('%s %d' % kv for kv in by_how.items()))

    if broken:
        print('\ntrack указывает на несуществующую трассу:')
        for r in broken:
            print('  %s  [track: %s]' % (line(r), r.get('track')))
    if blocked and not quiet:
        print('\nЗапрещено комментарием «// !» или значение закомментировано:')
        for r, tid, how in blocked:
            print('  %s  ->  %s  (%s)' % (line(r), tid, how))
    if found:
        print('\n%s:' % ('Будет вписано' if a.dry_run else 'Вписано'))
        for r, tid, how in found:
            print('  + %s  ->  %s  (%s)' % (line(r), tid, how))

    if quiet:
        if problems or missing:
            print('Спорных: %d, без трассы: %d — подробно: python tools/fill_ski_tracks.py -n'
                  % (len(problems), len(missing)))
    else:
        if problems:
            print('\nСпорные (не вписаны):')
            for r, why in problems:
                print('  %s\n      %s' % (line(r), why))
        if missing:
            places = {}
            for r in missing:
                p = r.get('place') or ''
                places[p] = places.get(p, 0) + 1
            print('\nБез трассы, места по числу записей:')
            for p, c in sorted(places.items(), key=lambda x: -x[1]):
                print('  %d  %s' % (c, p or '(пусто)'))
        if a.verbose and missing:
            print('\nБез трассы, записи:')
            for r in missing:
                c = coord_of(r)
                print('  %s%s' % (line(r), '  coord %s, %s' % c if c else ''))

    changed = []
    if found:
        text = cal.render(cfile)
        if text != cfile.text:
            err = FB.node_check(text, cfile.eol, cfile.enc)
            if err:
                print('\n!! %s: node --check не прошёл, файл не записан:\n%s' % (CAL, err))
            else:
                changed.append(CAL)
                if not a.dry_run:
                    FB.write_js(cfile.path, text, cfile.enc, cfile.eol)
    verb = 'Будут изменены' if a.dry_run else 'Изменены'
    print('\n%s файлы (%d): %s' % (verb, len(changed), ', '.join(changed) or '—'))
    if a.zip and changed and not a.dry_run:
        with zipfile.ZipFile(a.zip, 'w', zipfile.ZIP_DEFLATED) as z:
            z.write(cfile.path, os.path.join('js', CAL))
        print('Архив:', a.zip)
    print('Время: %s' % OG.duration(time.time() - t0), file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
