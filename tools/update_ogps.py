#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
update_ogps.py — собирает GPS-трансляции O-GPS-Center (https://o-gps-center.ru/viewer/)
для «Карты карт» (map-of-maps.html) и для tools/fill_ogps.py.

Результат: js/map-of-maps-ogps.js — массив oGpsBroadcasts, по строке на трансляцию:
    [номер, углы, дата, время, название, карта, дистанция]
Углы — привязка картинки карты, как поле bounds у карт O-Maps: три угла
[[широта, долгота] левого верхнего, правого верхнего, левого нижнего] (для
L.imageOverlay.rotated); null — страница трансляции ещё не открывалась, false —
карты (привязки) у трансляции нет. Карта — имя файла картинки карты на
O-GPS-Center ('map_22490_….jpeg', полный адрес —
https://viewer.o-gps-center.ru/newmaps/ + имя; все картинки лежат в /newmaps/,
а если когда-нибудь встретится другая папка, в поле будет путь от корня сайта,
начиная с '/'); у нескольких трансляций одного старта
(группы, дни) файл обычно один и тот же, по нему страница собирает их в один
маркер; '' — карты нет, null — страница ещё не открывалась. Дистанция — так же
имя картинки карты с дистанцией (course.url, 'course_<номер>_….png'),
если к трансляции её приложили ('' — нет); обычно она того же размера, что и
карта, и ложится на те же углы (если в course.mapping нет сдвига и масштаба).
Дата — 'ГГГГ-ММ-ДД', время — 'ЧЧ:ММ' (по часовому поясу трансляции).
Какие трансляции показывать (тесты, копии, уже указанные у стартов), страница
решает сама; скрипт отвечает только за список.

Как работает.
  1. Список трансляций. Проходит https://o-gps-center.ru/viewer/?page=N (по 25
     трансляций на странице, ~700 страниц; список идёт по дате, новые и будущие —
     первыми) и берёт номер, дату, время и название. Обычный запуск
     останавливается на первой странице, где все трансляции уже известны: дальше
     идут старые. С --full (и при первом запуске, когда файла ещё нет) проходит
     весь список в --workers потоков и обновляет названия всех трансляций;
     трансляции, которых в полном списке больше нет (удалены на сайте), убирает.
     Список идёт по дате, а не по номеру: трансляция прошедшего старта, созданная
     позже (например, с загруженными треками), окажется глубоко в списке, и
     обычный запуск её не увидит. Поэтому время от времени (раз в месяц)
     запускайте с --full.
  2. Страница трансляции. Для трансляций, у которых углы ещё null, открывает
     https://viewer.o-gps-center.ru/viewer/event/N/ и берёт из её скрипта углы
     картинки карты (map.transform → boundary: 4 угла по порядку левый верхний,
     правый верхний, правый нижний, левый нижний; в файл идут три, как у O-Maps)
     адрес файла карты (map.url) и карты с дистанцией (course.url). Больше ничего полезного на странице нет:
     организатора и места O-GPS-Center не хранит. Нет карты — углы false. Если страница не открылась (ошибка сети), трансляция
     останется с null и будет запрошена в следующий раз.
     Привязка O-GPS-Center — сетка (mesh), а не поворот, так что три угла
     наложат картинку чуть неточно у краёв; для маркера и для обзора этого хватает.
  3. Записывает js/map-of-maps-ogps.js (по ходу — каждые 50 трансляций). Этот файл
     служит и памятью скрипта: известные трансляции заново не запрашиваются.
     Дата последнего полного прохода по списку — в строке «// полный список:»;
     по ней fill_ogps.py понимает, что список полный (веса слов точные).

Обычный запуск занимает секунды: одна-две страницы списка и страницы новых
трансляций. Первый запуск долгий: ~700 страниц списка и ~17 000 страниц
трансляций (~40 КБ каждая); в 4 потока с паузой 1 с — около 1 ч 15 мин. Его можно
прервать (Ctrl+C): сделанное сохранится, следующий запуск продолжит.

Общие правила:
  * страницы запрашиваются в несколько потоков (--workers), у каждого потока
    пауза между запросами (--delay); при ошибке сети — до 3 попыток;
  * файл пишется через временный (*.tmp), так что прерванный запуск его не портит;
  * версию скрипта в map-of-maps.html (?v=N) скрипт не меняет.

Ключи:
  --fast             быстрый режим: только список, страницы трансляций не
                     открываются (углы новых остаются null — их возьмёт
                     следующий обычный запуск). Этого достаточно для
                     fill_ogps.py (его запускает так sync_calendar.py).
  --full             пройти весь список, а не только до первой знакомой страницы.
  --retry-empty      ещё раз открыть страницы трансляций без карты (false).
  --delay СЕК        пауза между запросами одного потока, по умолчанию 1.0.
  --workers N        сколько страниц запрашивать одновременно, по умолчанию 4.
                     Обычный запуск идёт по списку по одной странице.
  --max-pages N      не больше N страниц списка.
  --limit N          не больше N запросов страниц трансляций.
  -n, --dry-run      ничего не записывать, только показать.

Примеры:
  python tools/update_ogps.py
  python tools/update_ogps.py --fast
  python tools/update_ogps.py --full
  python tools/update_ogps.py --limit 100
"""

import argparse, concurrent.futures as cf, datetime as dt, html, json, os, re, shutil, signal, sys, time, urllib.error, urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / 'js' / 'map-of-maps-ogps.js'
LIST_URL = 'https://o-gps-center.ru/viewer/?page={}'
EVENT_URL = 'https://viewer.o-gps-center.ru/viewer/event/{}/'
USER_AGENT = 'Mozilla/5.0 (compatible; o-maps map-of-maps updater)'

FIELDS = ['номер', 'углы', 'дата', 'время', 'название', 'карта', 'дистанция']
ID, BOUNDS, DATE, TIME, NAME, MAP, COURSE = range(7)
has_coords = lambda r: isinstance(r[BOUNDS], list)
FULL_MARK = '// полный список: '
SAVE_EVERY = 50
BAR_WIDTH = 30


def text(s):
    """HTML -> простой текст."""
    s = re.sub(r'<[^>]*>', ' ', s or '')
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


# ------------------------------------------------------------------ разбор страниц --

ITEM = re.compile(r'<a href="//viewer\.o-gps-center\.ru/viewer/event/(\d+)/?">([\s\S]*?)</a>\s*</h2>\s*'
                  r'<div class="complementaries_informations">\s*(\d{4}-\d\d-\d\d)(?:\s+(\d\d:\d\d))?'
                  r'')


def parse_list_page(page):
    """Страница списка -> (трансляции [строки без углов и карты], номер последней страницы или 0)."""
    items = []
    for block in page.split('class="box_article"')[1:]:
        m = ITEM.search(block)
        if not m:
            continue
        i, name, date, tm = m.groups()
        items.append([int(i), None, date, tm or '', text(name), None, None])
    if page.count('class="box_article"') != len(items):
        print(f'\n  ! на странице разобрано {len(items)} из {page.count("class=\"box_article\"")} трансляций', file=sys.stderr)
    pages = [int(x) for x in re.findall(r'[?&]page=(\d+)', page)]
    return items, max(pages or [0])


IMAGE_DIR = '/newmaps/'


def short_image(url):
    """'/newmaps/map_1_….jpeg' -> 'map_1_….jpeg'; путь из другой папки остаётся как есть."""
    url = (url or '').strip()
    return url[len(IMAGE_DIR):] if url.startswith(IMAGE_DIR) else url


def parse_event_page(page):
    """Страница трансляции -> (углы [[широта, долгота] ×3] или None, адрес файла карты или '',
    адрес карты с дистанцией или '').
    None вместо всего — на странице нет данных трансляции (удалена, закрыта, другая разметка)."""
    if not re.search(r'\brace\s*:\s*\{', page):
        return None
    def image_url(block):       # viewer.map.url / viewer.course.url — картинки карты и дистанции
        m = re.search(r"\b" + block + r"\s*:\s*\{[^{}]*?\burl\s*:\s*'([^']+)'", page)
        return short_image(m.group(1)) if m else ''
    image, course = image_url('map'), image_url('course')
    pts = []        # углы картинки: левый верхний, правый верхний, правый нижний, левый нижний
    try:
        b = re.search(r'"boundary"\s*:\s*\[\s*\[([^\]]*)\]\s*,\s*\[([^\]]*)\]\s*\]', page)
        if b:
            lons, lats = [float(x) for x in b.group(1).split(',')], [float(x) for x in b.group(2).split(',')]
            if len(lons) == len(lats) == 4:
                pts = list(zip(lats, lons))
        if not pts:   # нет boundary — прямоугольник сетки привязки (Xmm — долготы, Ymm — широты)
            x = re.search(r'"Xmm"\s*:\s*\[([^\]]*)\]', page)
            y = re.search(r'"Ymm"\s*:\s*\[([^\]]*)\]', page)
            if x and y:
                (x0, x1), (y0, y1) = [float(v) for v in x.group(1).split(',')][:2], [float(v) for v in y.group(1).split(',')][:2]
                pts = [(max(y0, y1), min(x0, x1)), (max(y0, y1), max(x0, x1)), (min(y0, y1), max(x0, x1)), (min(y0, y1), min(x0, x1))]
    except ValueError:
        pts = []
    if pts and all(-90 <= la <= 90 and -180 <= lo <= 180 for la, lo in pts) and any(la or lo for la, lo in pts):
        tl, tr, _, bl = pts
        return [[round(la, 7), round(lo, 7)] for la, lo in (tl, tr, bl)], image, course
    return None, image, course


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
            if e.code in (404, 410):      # нет такой страницы (трансляция удалена)
                time.sleep(delay)
                return ''
            err = e
        except Exception as e:  # сеть, таймаут
            err = e
        if attempt < 3:
            time.sleep(max(delay, 1) * 5)
    raise RuntimeError(f'{url}: {err}')


# ------------------------------------------------------------------ файл данных --

def read_data(path=None):
    """({номер: строка}, дата последнего полного прохода по списку или None)."""
    path = Path(path or OUT)
    if not path.exists():
        return {}, None
    rows, full = {}, None
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line.startswith(FULL_MARK):
            full = line[len(FULL_MARK):].strip() or None
            continue
        line = line.rstrip(',')
        if line.startswith('[') and line.endswith(']'):
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, list) and row and isinstance(row[0], int):
                row = (row + [None, '', '', '', None, None])[:len(FIELDS)]
                for k in (MAP, COURSE):         # старый формат: путь с /newmaps/
                    if isinstance(row[k], str):
                        row[k] = short_image(row[k])
                rows[row[0]] = row
    return rows, full


def write_data(rows, full, dry):
    lines = [
        '// GPS-трансляции O-GPS-Center (o-gps-center.ru) для «Карты карт» (map-of-maps.html)',
        '// и tools/fill_ogps.py. Собирает tools/update_ogps.py — вручную не править.',
        '// [' + ', '.join(FIELDS) + ']',
        '// углы — как bounds карт O-Maps: [левый верхний, правый верхний, левый нижний] [широта, долгота];',
        '// null — страница трансляции ещё не открывалась, false — карты нет;',
        "// карта, дистанция — имена картинок карты и карты с дистанцией в https://viewer.o-gps-center.ru/newmaps/",
        "// ('' — нет, null — не проверялось)",
        FULL_MARK + (full or ''),
        'const oGpsBroadcasts = [',
    ]
    for key in sorted(rows, reverse=True):
        lines.append(json.dumps(rows[key], ensure_ascii=False) + ',')
    lines += ['];', '']
    if dry:
        return
    tmp = OUT.with_suffix('.tmp')
    tmp.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    tmp.replace(OUT)


# ------------------------------------------------------------------ прогресс --
# как в fill_ogps.py, update_ostuff.py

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

    def finish(self):
        """Закончить досрочно (остановка, все трансляции уже известны): строку — дописать до конца."""
        if self.on and not self.finished and self.width:
            sys.stderr.write('\n')
            sys.stderr.flush()
            self.finished = True


# ------------------------------------------------------------------ основное --

def merge(rows, items, new_ids):
    """Трансляции со страницы списка -> в rows: название — новое, углы и карта — прежние."""
    for r in items:
        old = rows.get(r[ID])
        if old:
            r[BOUNDS], r[MAP], r[COURSE] = old[BOUNDS], old[MAP], old[COURSE]
        else:
            new_ids.append(r[ID])
        rows[r[ID]] = r


def main():
    ap = argparse.ArgumentParser(description='Сбор трансляций O-GPS-Center для «Карты карт» и fill_ogps.py (подробности — в шапке файла).')
    ap.add_argument('--full', action='store_true', help='пройти весь список, а не только новые трансляции')
    ap.add_argument('--fast', action='store_true', help='быстрый режим: только список, без страниц трансляций (без карт)')
    ap.add_argument('--retry-empty', action='store_true', help='ещё раз открыть страницы трансляций без карты')
    ap.add_argument('--delay', type=float, default=1.0, metavar='СЕК', help='пауза между запросами одного потока, с (1.0)')
    ap.add_argument('--workers', type=int, default=4, metavar='N', help='потоков для страниц (4)')
    ap.add_argument('--max-pages', type=int, default=0, metavar='N', help='не больше N страниц списка')
    ap.add_argument('--limit', type=int, default=0, metavar='N', help='не больше N запросов страниц трансляций')
    ap.add_argument('-n', '--dry-run', action='store_true', help='ничего не записывать')
    args = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(errors='replace')            # кириллица и псевдографика в консоли Windows
    workers = max(1, args.workers)

    stopped = []

    def on_sigint(*_):
        if not stopped:
            stopped.append(True)
            sys.stderr.write('\nОстанавливаюсь, сделанное будет сохранено…\n')
    signal.signal(signal.SIGINT, on_sigint)

    rows, full_at = read_data()
    known_before = set(rows)
    print(f'{OUT.name}: {len(rows)} трансляций, с картой {sum(1 for r in rows.values() if has_coords(r))}'
          + (f', полный список — {full_at}' if full_at else ', полного прохода по списку ещё не было'))

    # 1. список трансляций
    print('Список трансляций O-GPS-Center (viewer/?page=N)…')
    new_ids, note, pages_done, list_errors = [], '', 0, 0
    try:
        first = fetch(LIST_URL.format(1), args.delay)
    except RuntimeError as e:
        first, note = '', f'ошибка: {e}'
    items, last = parse_list_page(first) if first else ([], 0)
    if first and not items:
        note = 'на странице 1 трансляций не найдено'
    if items:
        pages_done = 1
        merge(rows, items, new_ids)
        if args.max_pages:
            last = min(last, args.max_pages)
        if args.full or not known_before:
            # весь список: страницы с номерами, в --workers потоков
            seen = {r[ID] for r in items}
            progress = Progress(last, fmt=lambda d, t: f'стр. {d}/{t}')
            progress.update(1, f'трансляций: {len(seen)}')

            def load_list(p):
                if stopped:
                    return p, None
                try:
                    return p, parse_list_page(fetch(LIST_URL.format(p), args.delay))[0]
                except RuntimeError:
                    return p, False
            with cf.ThreadPoolExecutor(workers) as pool:
                for fut in cf.as_completed([pool.submit(load_list, p) for p in range(2, last + 1)]):
                    p, got = fut.result()
                    if got is None:
                        continue
                    pages_done += 1
                    if not got:          # ошибка сети или пустая страница в середине списка
                        list_errors += 1
                        continue
                    seen.update(r[ID] for r in got)
                    merge(rows, got, new_ids)
                    progress.update(pages_done, f'трансляций: {len(seen)}, новых: {len(new_ids)}'
                                    + (f', ошибок: {list_errors}' if list_errors else ''))
            progress.finish()
            if stopped:
                note = 'остановлено'
            elif list_errors:
                note = f'страниц с ошибкой или пустых: {list_errors} — полный проход не засчитан'
            elif args.max_pages:
                note = 'ограничение --max-pages'
            else:
                gone = [i for i in rows if i not in seen]
                for i in gone:        # нет в полном списке — удалена на сайте
                    del rows[i]
                full_at = dt.date.today().isoformat()
                note = 'весь список' + (f', удалено с сайта: {len(gone)}' if gone else '')
        else:
            # обычный запуск: по одной странице, пока не встретится страница из известных трансляций
            p = 1
            all_known = all(r[ID] in known_before for r in items)
            while not all_known and not stopped:
                p += 1
                if p > last:
                    note = 'конец списка'
                    break
                try:
                    got = parse_list_page(fetch(LIST_URL.format(p), args.delay))[0]
                except RuntimeError as e:
                    note = f'ошибка: {e}'
                    break
                if not got:
                    note = f'на странице {p} трансляций не найдено'
                    break
                pages_done = p
                merge(rows, got, new_ids)
                all_known = all(r[ID] in known_before for r in got)
            if all_known:
                note = f'страница {pages_done}: все трансляции уже известны, дальше старые'
    print(f'  страниц: {pages_done}, новых трансляций: {len(new_ids)}' + (f' ({note})' if note else ''))

    # 2. страницы трансляций: углы ещё не проверялись (null), с --retry-empty — и без карты (false)
    done = found = errors = 0
    if not args.fast:
        want = [i for i, r in rows.items() if r[BOUNDS] is None]
        if args.retry_empty:
            want += [i for i, r in rows.items() if r[BOUNDS] is False]
        want = sorted(set(want), reverse=True)
        if args.limit:
            want = want[:args.limit]
        if want and not stopped:
            print(f'Страницы трансляций (углы и файлы карт): {len(want)}…')
            progress = Progress(len(want))
            progress.update(0, 'с картой: 0')

            def load(i):
                """Один запрос (в потоке): (номер, результат parse_event_page или None, ошибка)."""
                if stopped:
                    return None
                try:
                    page = fetch(EVENT_URL.format(i), args.delay)
                    return i, parse_event_page(page) if page else None, False
                except RuntimeError:
                    return i, None, True

            # запросы идут в --workers потоков; результаты записываются в главном потоке
            with cf.ThreadPoolExecutor(workers) as pool:
                for fut in cf.as_completed([pool.submit(load, i) for i in want]):
                    got = fut.result()
                    if got is None:      # остановлено (Ctrl+C): оставшиеся запросы не выполняются
                        continue
                    i, res, failed = got
                    done += 1
                    errors += failed
                    if not failed:
                        bounds, image, course = res or (None, '', '')
                        rows[i][BOUNDS] = bounds or False           # false — проверено: карты нет
                        rows[i][MAP], rows[i][COURSE] = image, course
                        found += bool(bounds)
                    progress.update(done, f'с картой: {found}' + (f', ошибок: {errors}' if errors else ''))
                    if done % SAVE_EVERY == 0:
                        write_data(rows, full_at, args.dry_run)
            progress.finish()
            print(f'  запрошено: {done}, с картой: {found}' + (f', ошибок сети: {errors}' if errors else '')
                  + (' (остановлено)' if stopped else ''))

    write_data(rows, full_at, args.dry_run)
    with_coords = sum(1 for r in rows.values() if has_coords(r))
    unchecked = sum(1 for r in rows.values() if r[BOUNDS] is None)
    print(f'Итого: трансляций {len(rows)} (новых {len(new_ids)}), с картой {with_coords}, '
          f'без карты {len(rows) - with_coords - unchecked}, не проверено {unchecked}. '
          + ('Ничего не записано (-n).' if args.dry_run else f'Записан js/{OUT.name}'))


if __name__ == '__main__':
    sys.exit(main())
