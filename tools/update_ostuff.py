#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
update_ostuff.py — обновляет карты O-Stuff (https://maps.o-stuff.net) для страницы
«Карта карт» (map-of-maps.html).

Результат: js/map-of-maps-ostuff.js — массив oStuffMaps, по строке на карту:
    [номер, широта, долгота, дата, название, пользователь, вид, страна, район,
     дисциплина, дистанция, организатор, результаты]
Широта и долгота — null, если ещё не проверялись, и false, если у карты на
O-Stuff нет привязки. Карту без координат
страница ставит в место старта календаря O-Maps, у которого в поле o_stuff её
номер, а без такого старта не показывает. Организатор — null, если страница
карты ещё не открывалась (тогда скрипт откроет её при следующем запуске), и '',
если организатор не указан; по организатору страница выбирает логотип в
карточке. Результаты — адрес ссылки «Результаты» со страницы карты, '' — ссылки
нет. Связь карт со стартами, рогейн/ориент, фильтры — всё считает сама
страница; скрипт отвечает только за список карт.

Как работает.
  1. Список карт. Проходит https://maps.o-stuff.net/ru/lastmaps (по 10 карт на
     странице, новые — первыми; к следующей странице — по ссылке «>») и берёт
     название, дату, пользователя, вид (соревнования/тренировка), страну, район,
     дисциплину и дистанцию. Останавливается на первой странице, где все карты
     уже известны, — дальше идут старые. С --full проходит весь список (~780
     страниц) и обновляет описания всех карт.
  2. Страница карты. Для новых карт (и всех, у которых организатор ещё null)
     открывает show_map.php?map=N и берёт организатора («Организатор:»),
     ссылку «Результаты» и координаты центра карты (скрытое поле
     gmap_coordinates). Нет привязки —
     координаты false. Если страница не открылась (ошибка сети), карта
     останется с организатором null и будет запрошена в следующий раз.
  3. Записывает js/map-of-maps-ostuff.js (по ходу — каждые 25 карт). Этот файл
     служит и памятью скрипта: известные карты заново не запрашиваются.

Обычный запуск занимает секунды: одна-две страницы списка и страницы новых карт.
Первый запуск долгий: ~7800 страниц карт (и ~780 страниц списка, если файла
данных ещё нет); в 4 потока с паузой 1 с — около часа (сеть и сам сайт могут
замедлить). Его можно прервать (Ctrl+C): сделанное
сохранится, следующий запуск продолжит. Координаты, уже скачанные старым
Node-скриптом (tools/map-of-maps/ostuff-coords.json), берутся ключом
--import-cache.

Общие правила:
  * страницы карт запрашиваются в несколько потоков (--workers), у каждого потока
    пауза между запросами (--delay); при ошибке сети — до 3 попыток;
  * файл пишется через временный (*.tmp), так что прерванный запуск его не портит;
  * версию скрипта в map-of-maps.html (?v=N) скрипт не меняет.

Ключи:
  --fast             быстрый режим: страницы карт не открываются, поэтому нет
                     организатора и результатов (остаются null — их возьмёт следующий
                     обычный запуск). Координаты — из KML (export_kml.php, меньше 1 КБ)
                     у всех карт, где они ещё не проверялись (null).
  --full             пройти весь список, а не только до первой знакомой страницы
                     (обновить описания всех карт; координаты не перезапрашиваются).
  --retry-empty      ещё раз запросить и карты без привязки (false) (с --fast — KML).
  --import-cache FILE
                     взять координаты из кэша старого Node-скрипта
                     (ostuff-coords.json: {"maps": {"номер": [широта, долгота] | null}}).
  --delay СЕК        пауза между запросами одного потока, по умолчанию 1.0.
  --workers N        сколько страниц карт (или KML) запрашивать одновременно,
                     по умолчанию 4 (с паузой 1 с — около 4 запросов в секунду).
                     Сайт O-Stuff небольшой: больше 4–6 ставить не стоит.
                     Список карт (lastmaps) всегда идёт по одной странице.
  --max-pages N      не больше N страниц списка.
  --limit N          не больше N запросов страниц карт.
  -n, --dry-run      ничего не записывать, только показать.

Примеры:
  python tools/update_ostuff.py
  python tools/update_ostuff.py --fast
  python tools/update_ostuff.py --full
  python tools/update_ostuff.py --retry-empty
  python tools/update_ostuff.py --import-cache tools/map-of-maps/ostuff-coords.json --retry-empty
"""

import argparse, concurrent.futures as cf, html, json, os, re, shutil, signal, sys, time, urllib.error, urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / 'js' / 'map-of-maps-ostuff.js'
SITE = 'https://maps.o-stuff.net'
LIST_URL = SITE + '/ru/lastmaps'
MAP_URL = SITE + '/ru/show_map.php?map={}'
KML_URL = SITE + '/ru/export_kml.php?id={}&format=kml'
USER_AGENT = 'Mozilla/5.0 (compatible; o-maps map-of-maps updater)'

FIELDS = ['номер', 'широта', 'долгота', 'дата', 'название', 'пользователь', 'вид',
          'страна', 'район', 'дисциплина', 'дистанция', 'организатор', 'результаты']
ID, LAT, LON, ORG, RES = 0, 1, 2, 11, 12
has_coords = lambda r: isinstance(r[LAT], (int, float)) and not isinstance(r[LAT], bool)
SAVE_EVERY = 25
BAR_WIDTH = 30

MONTHS = {m: i + 1 for i, m in enumerate(
    ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа',
     'сентября', 'октября', 'ноября', 'декабря'])}
PROPS = {'Страна': 7, 'Район': 8, 'Дисциплина': 9, 'Дистанция': 10}



def text(s):
    """HTML -> простой текст."""
    s = re.sub(r'<[^>]*>', ' ', s or '')
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def parse_date(s):
    """'13 декабря 2026 г.' -> '2026-12-13'."""
    m = re.search(r'(\d{1,2})\s+([а-я]+)\s+(\d{4})', s or '')
    if not m or m.group(2) not in MONTHS:
        return ''
    return f'{m.group(3)}-{MONTHS[m.group(2)]:02d}-{int(m.group(1)):02d}'


# ------------------------------------------------------------------ разбор страниц --

def parse_list_page(page):
    """Страница lastmaps -> (карты [строки без координат], адрес следующей страницы, 'стр. N из M')."""
    maps = []
    for card in page.split('class="activity card')[1:]:
        m = re.search(r'show_map\.php\?map=(\d+)', card)
        if not m:
            continue
        row = [int(m.group(1)), None, None, '', '', '', '', '', '', '', '', None, '']
        user = re.search(r'class="badge[^"]*"[^>]*>([\s\S]*?)</a>', card)
        row[5] = text(user.group(1)) if user else ''
        kind = re.search(r'</a>\s*<span>\s*-\s*([^<]*)</span>', card)
        row[6] = text(kind.group(1)) if kind else ''
        date = re.search(r'class="activity-date[^"]*">([\s\S]*?)</div>', card)
        row[3] = parse_date(text(date.group(1))) if date else ''
        name = re.search(r'class="activity-name[^"]*">[\s\S]*?<a[^>]*>([\s\S]*?)</a>', card)
        row[4] = text(name.group(1)) if name else ''
        for prop in re.findall(r'class="activity__property[^"]*">([\s\S]*?)</div>', card):
            key, _, value = text(prop).partition(':')
            if key.strip() in PROPS:
                row[PROPS[key.strip()]] = value.strip()
        maps.append(row)
    nxt = re.search(r'href="(/ru/lastmaps/next/[^"]+)"', page)
    pages = re.search(r'страница\s+(\d+)\s+из\s+(\d+)', page)
    return maps, (SITE + html.unescape(nxt.group(1)) if nxt else None), \
        (f'{pages.group(1)} из {pages.group(2)}' if pages else '')


def parse_map_page(page):
    """Страница карты -> ([широта, долгота] или None, организатор или '', результаты или '')."""
    coords = None
    m = re.search(r'id="gmap_coordinates"[^>]*value="\s*([-\d.]+)\s*,\s*([-\d.]+)\s*"', page)
    if m:
        lat, lon = float(m.group(1)), float(m.group(2))
        if lat or lon:
            coords = [round(lat, 5), round(lon, 5)]
    # свойства карты: <div class="property"><span class="caption">Организатор: </span>eon</div>;
    # результаты — ссылка в самой подписи: <span class="caption"><a href="…">Результаты</a></span>
    org = res = ''
    for prop in re.findall(r'<div class="property">([\s\S]*?)</div>', page):
        cap = re.search(r'<span class="caption">([\s\S]*?)</span>([\s\S]*)', prop)
        if not cap:
            continue
        caption, value = text(cap.group(1)), cap.group(2)
        if caption.rstrip(':').strip() == 'Организатор':
            org = text(value)
        elif caption.rstrip(':').strip() == 'Результаты':
            link = re.search(r'href="([^"]+)"', cap.group(1)) or re.search(r'href="([^"]+)"', value)
            res = html.unescape(link.group(1)).strip() if link else text(value)
    if res.startswith('/'):
        res = SITE + res
    return coords, org, res


def parse_kml(kml):
    """KML карты (быстрый режим) -> [широта, долгота] центра или None (нет привязки)."""
    def num(tag):
        m = re.search(rf'<{tag}>\s*([-\d.eE]+)\s*</{tag}>', kml)
        return float(m.group(1)) if m else None
    n, s, e, w = num('north'), num('south'), num('east'), num('west')
    if None not in (n, s, e, w):
        lat, lon = (n + s) / 2, (e + w) / 2
    else:
        # повёрнутая карта: <gx:LatLonQuad><coordinates>долгота,широта … (4 угла)
        c = re.search(r'<(?:gx:)?LatLonQuad>[\s\S]*?<coordinates>([\s\S]*?)</coordinates>', kml)
        pts = []
        for t in (c.group(1).split() if c else []):
            try:
                lon_, lat_ = map(float, t.split(',')[:2])
                pts.append((lat_, lon_))
            except ValueError:
                pass
        if not pts:
            return None
        lat, lon = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    if not lat and not lon:
        return None
    return [round(lat, 5), round(lon, 5)]


# ------------------------------------------------------------------ сеть --

def fetch(url, delay):
    for attempt in range(1, 4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
            with urllib.request.urlopen(req, timeout=60) as res:
                body = res.read().decode('utf-8', errors='replace')
            time.sleep(delay)
            return body
        except urllib.error.HTTPError as e:
            if e.code == 404:
                time.sleep(delay)
                return ''
            err = e
        except Exception as e:  # сеть, таймаут
            err = e
        if attempt < 3:
            time.sleep(delay * 5)
    raise RuntimeError(f'{url}: {err}')


# ------------------------------------------------------------------ файл данных --

def read_data():
    if not OUT.exists():
        return {}
    rows = {}
    for line in OUT.read_text(encoding='utf-8').splitlines():
        line = line.strip().rstrip(',')
        if line.startswith('[') and line.endswith(']'):
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, list) and row and isinstance(row[0], int):
                row = (row + [''] * ORG)[:ORG] + (row[ORG:ORG + 1] or [None]) + (row[RES:RES + 1] or [''])
                rows[row[0]] = row
    return rows


def write_data(rows, dry):
    lines = [
        '// Карты O-Stuff (maps.o-stuff.net) для «Карты карт» (map-of-maps.html).',
        '// Собирает tools/update_ostuff.py — вручную не править.',
        '// [' + ', '.join(FIELDS) + ']',
        '// широта/долгота: null — ещё не проверялись, false — у карты нет привязки;',
        '// организатор null — страница карты ещё не открывалась',
        'const oStuffMaps = [',
    ]
    for key in sorted(rows, reverse=True):
        lines.append(json.dumps(rows[key], ensure_ascii=False) + ',')
    lines += ['];', '']
    body = '\n'.join(lines)
    if dry:
        return
    tmp = OUT.with_suffix('.tmp')
    tmp.write_text(body, encoding='utf-8', newline='\n')
    tmp.replace(OUT)


# ------------------------------------------------------------------ основное --

# ------------------------------------------------------------------ прогресс --
# как в fill_ogps.py, check_broken_links.py, jpg2webp.py

def duration(seconds):
    """«14 с», «2 мин 05 с», «1 ч 03 мин»."""
    s = int(round(seconds))
    if s < 60:
        return f'{s} с'
    if s < 3600:
        return f'{s // 60} мин {s % 60:02d} с'
    return f'{s // 3600} ч {s % 3600 // 60:02d} мин'


def term_columns():
    """Ширина консоли, в которую пишет прогресс (stderr)."""
    try:
        return os.get_terminal_size(sys.stderr.fileno()).columns
    except (OSError, ValueError, AttributeError):
        return shutil.get_terminal_size().columns


class Progress:
    """Прогресс-бар в одной строке stderr; выключен, если stderr — не консоль."""

    def __init__(self, total, fmt=None):
        self.total, self.started, self.shown, self.width = max(total, 1), time.time(), 0.0, 0
        self.fmt = fmt or (lambda done, total: f'{done:>{len(str(total))}}/{total}')
        self.on, self.finished = sys.stderr.isatty(), False

    def update(self, done, note=''):
        done = min(done, self.total)
        now = time.time()
        if not self.on or self.finished or (done < self.total and now - self.shown < 0.1):
            return
        self.shown = now
        frac = done / self.total
        full = int(frac * BAR_WIDTH)
        elapsed = now - self.started
        line = (f'[{"█" * full}{"░" * (BAR_WIDTH - full)}] {self.fmt(done, self.total)}'
                f' {frac:4.0%}  {note}{"  " if note else ""}прошло {duration(elapsed)}')
        if 0 < done < self.total:
            line += f', осталось ~{duration(elapsed / done * (self.total - done))}'
        line = line[:term_columns() - 1]   # длиннее окна — строка перенесётся и \r не сработает
        pad = max(0, self.width - len(line))                    # стереть хвост более длинной прежней строки
        self.width = len(line)
        sys.stderr.write('\r' + line + ' ' * pad)
        if done == self.total:
            sys.stderr.write('\n')
            self.finished = True
        sys.stderr.flush()

    def finish(self, note=''):
        """Закончить досрочно (остановка, все карты уже известны): строку — дописать до конца."""
        if self.on and not self.finished and self.width:
            sys.stderr.write('\n')
            sys.stderr.flush()
            self.finished = True


# ------------------------------------------------------------------ основное --

def main():
    ap = argparse.ArgumentParser(description='Обновление карт O-Stuff для «Карты карт» (подробности — в шапке файла).')
    ap.add_argument('--full', action='store_true', help='пройти весь список, а не только новые карты')
    ap.add_argument('--fast', action='store_true',
                    help='быстрый режим: без страниц карт (без организатора и результатов), координаты новых карт — из KML')
    ap.add_argument('--retry-empty', action='store_true', help='ещё раз открыть страницы карт без координат')
    ap.add_argument('--import-cache', metavar='FILE', help='взять координаты из кэша старого скрипта (ostuff-coords.json)')
    ap.add_argument('--delay', type=float, default=1.0, metavar='СЕК', help='пауза между запросами одного потока, с (1.0)')
    ap.add_argument('--workers', type=int, default=4, metavar='N', help='потоков для страниц карт и KML (4)')
    ap.add_argument('--max-pages', type=int, default=0, metavar='N', help='не больше N страниц списка')
    ap.add_argument('--limit', type=int, default=0, metavar='N', help='не больше N запросов страниц карт')
    ap.add_argument('-n', '--dry-run', action='store_true', help='ничего не записывать')
    args = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(errors='replace')            # кириллица и псевдографика в консоли Windows

    stopped = []

    def on_sigint(*_):
        if not stopped:
            stopped.append(True)
            sys.stderr.write('\nОстанавливаюсь, сделанное будет сохранено…\n')
    signal.signal(signal.SIGINT, on_sigint)

    rows = read_data()
    known_before = set(rows)
    print(f'{OUT.name}: {len(rows)} карт, с координатами {sum(1 for r in rows.values() if has_coords(r))}')

    imported = {}
    if args.import_cache:
        cache = json.loads(Path(args.import_cache).read_text(encoding='utf-8'))
        imported = {int(k): v for k, v in (cache.get('maps') or {}).items()}
        added = 0
        for map_id, row in rows.items():
            if not has_coords(row) and imported.get(map_id):
                row[LAT], row[LON] = imported[map_id][:2]
                added += 1
        print(f'Кэш {args.import_cache}: координат {sum(1 for v in imported.values() if v)} из {len(imported)}, '
              f'добавлено к известным картам {added}')

    # 1. список карт
    print('Список карт O-Stuff (lastmaps)…')
    url, page_no, new_ids, pages_total, progress, note = LIST_URL, 0, [], 0, None, ''
    while url and not stopped:
        if args.max_pages and page_no >= args.max_pages:
            note = 'ограничение --max-pages'
            break
        page_no += 1
        try:
            page = fetch(url, args.delay)
        except RuntimeError as e:
            note = f'ошибка: {e}'
            break
        maps, url, where = parse_list_page(page)
        if not maps:
            note = f'на странице {page_no} карт не найдено'
            break
        m = re.search(r'из\s+(\d+)', where)
        if m and not pages_total:
            pages_total = int(m.group(1))
            # прогресс — только когда идём по всему списку; обычно хватает одной-двух страниц
            if args.full or not known_before:
                progress = Progress(pages_total, fmt=lambda d, t: f'стр. {d}/{t}')
        all_known = all(r[ID] in known_before for r in maps)
        for r in maps:
            old = rows.get(r[ID])
            if old:
                r[LAT], r[LON], r[ORG], r[RES] = old[LAT], old[LON], old[ORG], old[RES]   # описание — новое, остальное — прежнее
            else:
                new_ids.append(r[ID])
                if imported.get(r[ID]):
                    r[LAT], r[LON] = imported[r[ID]][:2]
            rows[r[ID]] = r
        if progress:
            progress.update(page_no, f'новых карт: {len(new_ids)}')
        if all_known and not args.full:
            note = f'страница {page_no}: все карты уже известны, дальше старые'
            break
    if progress:
        progress.finish()
    print(f'  страниц: {page_no}, новых карт: {len(new_ids)}' + (f' ({note})' if note else ''))

    # 2. страницы карт: ещё не открывавшиеся (организатор null) и, с --retry-empty, карты без привязки
    # --fast: вместо страниц — KML, только для карт, где координаты ещё не проверялись (null), а с
    # --retry-empty — и для карт без привязки (false); организатор остаётся null — его возьмёт обычный запуск
    if args.fast:
        want = [i for i, r in rows.items() if r[LAT] is None]   # координаты ещё не проверялись
    else:
        want = [i for i, r in rows.items() if r[ORG] is None]
    if args.retry_empty:
        want += [i for i, r in rows.items() if not has_coords(r)]
    want = sorted(set(want), reverse=True)
    if args.limit:
        want = want[:args.limit]
    done = found = errors = 0
    if want and not stopped:
        print(f'Координаты (KML, --fast): {len(want)} карт…' if args.fast else
              f'Страницы карт (организатор, результаты, координаты): {len(want)}…')
        progress = Progress(len(want))
        progress.update(0, 'с координатами: 0')
        def load(map_id):
            """Один запрос (в потоке): (номер, координаты, организатор или None, результаты, ошибка)."""
            if stopped:
                return None
            try:
                if args.fast:
                    return map_id, parse_kml(fetch(KML_URL.format(map_id), args.delay)), None, '', False
                return (map_id, *parse_map_page(fetch(MAP_URL.format(map_id), args.delay)), False)
            except RuntimeError:
                return map_id, None, None, '', True

        # запросы идут в --workers потоков; результаты записываются в главном потоке
        with cf.ThreadPoolExecutor(max(1, args.workers)) as pool:
            for fut in cf.as_completed([pool.submit(load, i) for i in want]):
                got = fut.result()
                if got is None:      # остановлено (Ctrl+C): оставшиеся запросы не выполняются
                    continue
                map_id, coords, org, res, failed = got
                done += 1
                errors += failed
                if org is not None:
                    rows[map_id][ORG], rows[map_id][RES] = org, res
                if coords:
                    rows[map_id][LAT], rows[map_id][LON] = coords
                elif not failed and not has_coords(rows[map_id]):
                    rows[map_id][LAT] = rows[map_id][LON] = False   # проверено: привязки нет
                if has_coords(rows[map_id]):
                    found += 1
                progress.update(done, f'с координатами: {found}' + (f', ошибок: {errors}' if errors else ''))
                if done % SAVE_EVERY == 0:
                    write_data(rows, args.dry_run)
        progress.finish()
        print(f'  запрошено: {done}, с координатами: {found}' + (f', ошибок сети: {errors}' if errors else '')
              + (' (остановлено)' if stopped else ''))

    write_data(rows, args.dry_run)
    with_coords = sum(1 for r in rows.values() if has_coords(r))
    print(f'Итого: карт {len(rows)} (новых {len(new_ids)}), с координатами {with_coords}, '
          f'без привязки {len(rows) - with_coords}. '
          + ('Ничего не записано (-n).' if args.dry_run else f'Записан js/{OUT.name}'))


if __name__ == '__main__':
    sys.exit(main())
