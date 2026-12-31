#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fill_ogps.py — заполняет поле `o_gps` (ссылки на GPS-трансляции
https://o-gps-center.ru/viewer/) в записях calendar-*.js.

Значение o_gps — номер трансляции (суффикс viewer/event/<N>/) или объект
{ключ: номер}, если трансляций несколько; ключ кратко описывает трансляцию
(день, группа, день-группа: 'М', 'Ж', 'ALL', '24-М' …).

Два режима.

1. По карте соответствий (--matches FILE).
   FILE — JSON вида {"id записи": номер | {"ключ": номер, …}}. Значение
   вписывается как есть. Откуда берётся карта: её составляют вручную по
   списку трансляций o-gps-center.ru (страницы viewer/?page=N — дата,
   название, номер; на страницы самих трансляций заходить не нужно):
   трансляцию сопоставляют с записью по дате и названию/месту, отсеивая
   одноимённые старты в других регионах. Карту готовит Claude по запросу
   (сопоставление проверено вручную) или пользователь сам, например взяв за
   основу файл, записанный режимом 2 с ключом --save. В репозиторий карта не
   коммитится: после применения данные живут в самих calendar-*.js.

2. Поиск новых трансляций (без --matches).
   Берёт список трансляций o-gps-center.ru из js/map-of-maps-ogps.js
   (oGpsBroadcasts; его собирает tools/update_ogps.py — сам этот скрипт сайт
   не открывает), отбрасывает трансляции, уже указанные в каком-либо o_gps (в том числе
   закомментированном), и для остальных ищет записи календаря без o_gps:
   дата трансляции попадает в даты записи (±1 день — только в отчёт) и в
   названии трансляции есть значимые слова из названия или места записи.
   Слова сравниваются по основам из 6 букв без служебных слов («чемпионат»,
   «кубок», «этап», «спринт», «М21» …); вес слова — его редкость в названиях
   всех трансляций списка.
   По умолчанию только печатает отчёт. С --apply вписывает в файлы
   «уверенные» соответствия — все условия сразу:
     * дата трансляции внутри [date, endDate] записи; у «зонтика» с дочерними
       записями (кроме calendar-fsor.js) — только в дни без дочерней записи;
     * запись с наибольшим весом совпадения — именно эта, а у следующей
       записи с той же датой вес не больше половины (в сравнении участвуют и
       записи, у которых o_gps уже есть: если трансляция похожа на такую
       запись, она не уходит в соседнюю);
     * в названии трансляции не меньше двух значимых слов, совпало два слова
       или одно редкое слово с заглавной буквы, общий вес не меньше 6;
     * в названии трансляции нет слов с заглавной буквы (обычно топонимов),
       которых нет в названии/месте записи, кроме общих («Чемпионат»,
       «Кубок», «Короткая» …) и города/региона файла (Москва — в
       calendar-msk-*.js, Самара — в calendar-samara.js, Санкт-Петербург/
       СПб — в calendar-YYYY.js); в соседние ±1 день нет трансляции с теми же
       словами, но с другим топонимом — защита от одноимённых стартов в
       других городах («Золотая осень», «Российский азимут» …);
     * в названии трансляции нет «тренировка» («трен», «тр»), «тест»,
       «копия», «онлайн», «модель»/«training»;
     * запись — не беговой/лыжный забег (type RUN, SK_RACE).
   Файл может быть любой (решение Triton 31.12.2026; раньше calendar-fsor.js,
   calendar-iof.js и calendar-irf.js заполнялись только вручную).
   Для calendar-fsor.js есть ещё одно правило: в названии трансляции «Чемпионат /
   Первенство / Кубок России» или «ЧиП России», того же вида запись (и вид спорта
   не другой), дата внутри дат записи, место из названия — этой записи; если место
   не названо — такая запись на эту дату одна, а других названий с заглавной буквы
   нет. «ЧР», «ПР», «КР» — только вместе с местом. Рогейн, ветераны (и группы от 35
   лет) — только в запись с таким же словом.
   Трансляция вписывается в запись дня, если она есть, иначе в общую запись. Трансляции,
   которые уже стоят в общей записи, при каждом запуске переносятся в записи
   дней (во всех файлах календаря): день — по подписи («13-М»), в записи дня
   подпись без числа («М»). В общей записи остаются только дни без своей записи. Дисциплина и дата в
   названии трансляции не должны противоречить записи дня. Пока старт в этих трёх
   файлах не закончился, o_gps ему не пишется: поле вписывается один раз, со всеми
   группами.
   Остальные кандидаты — в разделе «Проверить вручную» и в файлы не пишутся.
   Правила консервативны, но это всё же сопоставление по словам: смотрите
   вывод с -n перед --apply. Проверка на прошлых ручных сопоставлениях:
   ~98% уверенных соответствий совпали с ручными.
   Чтобы поиск больше не предлагал отвергнутую трансляцию, впишите её в
   запись закомментированной строкой, например  // o_gps: 21547  —
   закомментированные номера считаются уже использованными.
   Ключи объекта при нескольких трансляциях подбираются из названий:
   день ('ДД-') у многодневных записей, затем 'М'/'Ж'/'ALL', 'Короткая'/
   'Средняя'/'Длинная', дистанция 'A'–'D' или группы ('М35/40');
   если различить нельзя — '1', '2', …

   Старты СПб и ЛО, которых нет в календаре. В конце отчёта — раздел
   «Возможно, старты СПб и ЛО, которых нет в календаре»: трансляции, для
   которых не нашлось ни одной записи календаря СПб (дата ±1 день и общие
   значимые слова), но название которых указывает на Петербург или область:
     * в названии есть «СПб», «ЛО», «Петербург», «Ленинград…», «Ленобл»;
     * или слово с заглавной буквы (обычно топоним: Токсово, Орехово,
       Щучье …), которое есть и в месте записей календаря СПб, и в названиях
       трансляций, уже вписанных в o_gps записей СПб, но нет ни в записях
       других регионов, ни в названиях их трансляций; составной топоним
       («Спас-Каменка») сравнивается целиком. При этом в названии нет слов,
       известных только по записям и трансляциям других регионов (в том
       числе частей составных слов: «Рязань-Трофи»). Названия спортшкол и
       организаций (СШОР, ДЮСШ, УТС, ФСО …) и видов (МТБО) местом не считаются,
       как и слова из списка исключений NOT_SPB в начале скрипта (Коломна,
       Чудово, Мир, Мечта …) — его пополняют по ложным срабатываниям.
   Записи календаря СПб: calendar-YYYY.js, calendar-early.js,
   calendar-other-YYYY.js, calendar-ski-YYYY.js без поля region и записи
   любых файлов с region: 'SPB' (у дочерней записи — region родителя).
   Тренировки, тесты и копии (см. ниже) и спортивная радиопеленгация
   («Охота на лис», частоты в МГц) в раздел не попадают. По каждому
   дню указано, какие записи СПб в календаре на эту дату есть: если есть,
   трансляция, возможно, относится к одной из них, а названия просто не
   совпали. Это подсказка для ручной проверки, в файлы ничего не пишется.

   Список трансляций. Вес слова считается по всему списку трансляций, поэтому
   нужен полный список: js/map-of-maps-ogps.js после хотя бы одного полного
   прохода update_ogps.py (первый запуск или --full; дата — в строке
   «// полный список:» файла). Если полного прохода ещё не было, скрипт об
   этом предупреждает. Свежие трансляции попадают в файл при обычном запуске
   update_ogps.py; для fill_ogps.py хватает быстрого: update_ogps.py --fast
   (только список, секунды). sync_calendar.py так и делает перед шагом ogps.
   Файл старого кэша tools/fill_ogps_cache.json больше не нужен.

Общие правила:
  * правка на месте в каталоге --src; записи, у которых o_gps уже есть, не
    трогаются, кроме переноса из общей записи в записи дней (повторный запуск ничего не меняет); файлы без изменений не
    перезаписываются;
  * запись со строкой-комментарием «// ! o_gps» (или «// ! *») не получает
    o_gps ни в одном режиме — как в sync_calendar.py;
  * кодировка (UTF-8/cp1251) и переводы строк (CRLF/LF) сохраняются
    пофайлово; поле o_gps вставляется последним полем записи;
  * перед правкой на реальных данных держите git чистым и смотрите -n.

Ключи:
  --matches FILE  режим 1: применить карту соответствий FILE.
  --apply         режим 2: вписать уверенные соответствия в файлы
                  (без него — только отчёт).
  --year YYYY     только записи этого года (по полю date); в режиме 2 — и
                  только трансляции этого года.
  --fresh [N]     режим 2: только трансляции за последние N дней (по
                  умолчанию 7; дата трансляции не раньше сегодня минус N,
                  будущие тоже входят). Записи календаря — любых лет.
                  Вместе с --year — пересечение обоих условий.
  --major         режим 2: просматриваются все трансляции, но в отчёт и в файлы
                  попадают только важные старты (как галочка «важные» календаря:
                  major или russialoppet у записи либо major: true у её старта в
                  js/starts.js; запись дня — по общей). Остальные записи
                  участвуют в сравнении: трансляция, похожая на обычный старт,
                  не уйдёт в важный. Раздел о стартах СПб и ЛО не печатается.
  --save FILE     режим 2: записать уверенные соответствия в FILE в формате
                  карты (для правки и применения через --matches).
  --ogps FILE     режим 2: файл трансляций (по умолчанию js/map-of-maps-ogps.js
                  в корне репозитория рядом с tools/, а не в --src).
  --src DIR       каталог с calendar-*.js (по умолчанию js).
  -n, --dry-run   ничего не записывать в calendar-*.js, только показать.
  --zip FILE      упаковать изменённые файлы в архив (внутри — каталог js/);
                  при -n и при отсутствии изменений архив не создаётся.
  -v, --verbose   вписанные записи построчно («+ id: o_gps», «= id: o_gps уже есть»),
                  а с --apply — и список «Уверенные соответствия». Без -v при
                  записи в файлы печатается только число вписанных записей по
                  файлам (в режиме отчёта, без --apply, список соответствий
                  печатается всегда — это и есть отчёт).
  --out [FILE]    дублировать отчёт (всё, что выводится в консоль, кроме строки
                  прогресса и служебных сообщений) в файл FILE, UTF-8; без
                  имени — fill_ogps_out.txt в текущем каталоге. Файл
                  перезаписывается. Работает в обоих режимах.
  -h, --help      справка.

Примеры (из корня репозитория):
  python tools/fill_ogps.py --matches ogps_matches.json -n
  python tools/fill_ogps.py --matches ogps_matches.json [--zip ogps.zip]
  python tools/update_ogps.py --fast                   # сначала — свежий список трансляций
  python tools/fill_ogps.py --year 2026                 # отчёт о новых трансляциях
  python tools/fill_ogps.py --year 2026 --apply -n      # что будет вписано
  python tools/fill_ogps.py --year 2026 --apply         # вписать уверенные
  python tools/fill_ogps.py --save new_matches.json     # все годы, карта для правки
  python tools/fill_ogps.py --fresh                     # трансляции последней недели
  python tools/fill_ogps.py --fresh 3 --apply           # за 3 дня, вписать уверенные
  python tools/fill_ogps.py --major --out               # важные старты за все годы
  python tools/fill_ogps.py --year 2026 --out           # отчёт и в консоль, и в fill_ogps_out.txt
"""
import argparse, datetime as dt, json, math, os, re, shutil, sys, time, zipfile
from collections import Counter, defaultdict

OGPS_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'js', 'map-of-maps-ogps.js')
BAR_WIDTH = 30

# ---------------------------------------------------------------- прогресс (как в check_upload.py)

def duration(seconds):
    """«14 с», «2 мин 05 с», «1 ч 03 мин»."""
    s = int(round(seconds))
    if s < 60:
        return f'{s} с'
    if s < 3600:
        return f'{s // 60} мин {s % 60:02d} с'
    return f'{s // 3600} ч {s % 3600 // 60:02d} мин'

def term_columns():
    """Ширина консоли, в которую пишет прогресс (stderr). shutil.get_terminal_size() смотрит на stdout,
    а у скрипта, запущенного из sync_calendar.py, stdout — канал (для --out), и тогда он даёт 80."""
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

class Tee:
    """stdout, который пишет и в консоль, и в файл (для --out)."""

    def __init__(self, stream, path):
        self.stream, self.file = stream, open(path, 'w', encoding='utf-8', newline='\n')

    def write(self, s):
        self.stream.write(s)
        self.file.write(s)

    def flush(self):
        self.stream.flush()
        self.file.flush()

# ---------------------------------------------------------------- файлы календаря

TEXT = {}               # путь -> (текст, кодировка) после переноса в записи дней (move_to_days)

def read(path):
    if path in TEXT:
        return TEXT[path]
    raw = open(path, 'rb').read()
    for enc in ('utf-8', 'cp1251'):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            pass
    raise SystemExit(f'не удалось декодировать {path}')

def scan(s):
    """(objs, code): objs — (start, end) объектов-записей (прямых детей массива),
    code[i] — 1, если символ s[i] не внутри комментария."""
    objs, stack = [], []
    code = bytearray(b'\x01') * len(s)
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c in '\'"`':
            q = c; i += 1
            while i < n and s[i] != q:
                i += 2 if s[i] == '\\' else 1
            i += 1; continue
        if s.startswith('//', i):
            j = s.find('\n', i); j = n if j < 0 else j
            code[i:j] = b'\x00' * (j - i); i = j; continue
        if s.startswith('/*', i):
            j = s.find('*/', i + 2); j = n if j < 0 else j + 2
            code[i:j] = b'\x00' * (j - i); i = j; continue
        if c in '{[':
            stack.append((c, i))
        elif c in '}]':
            op, p = stack.pop()
            if c == '}' and stack and stack[-1][0] == '[':
                objs.append((p, i))
        i += 1
    return objs, code

FIELD = re.compile(r"""\b(id|date|endDate|name|place|parent|type|region)\s*:\s*(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"|\[([^\]]*)\])""")
ITEMSTR = re.compile(r"""'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)\"""")
unesc = lambda v: re.sub(r'\\(.)', r'\1', v)

def top_fields(s, code, a, b):
    """Поля записи верхнего уровня (вне комментариев и вложенных объектов/массивов)."""
    live = ''.join(ch if k else ' ' for ch, k in zip(s[a + 1:b], code[a + 1:b]))
    depth, lvl, i, n = [0] * len(live), 0, 0, len(live)
    while i < n:
        c = live[i]
        depth[i] = lvl
        if c in '\'"`':
            j = i + 1
            while j < n and live[j] != c:
                j += 2 if live[j] == '\\' else 1
            for k in range(i, min(j + 1, n)):
                depth[k] = lvl
            i = j + 1; continue
        if c in '{[':
            lvl += 1
        elif c in '}]':
            lvl -= 1
        i += 1
    out = {}
    for m in FIELD.finditer(live):
        k = m.group(1)
        if depth[m.start()] != 0 or k in out:
            continue
        if m.group(2) is not None or m.group(3) is not None:
            out[k] = unesc(m.group(2) if m.group(2) is not None else m.group(3))
        else:
            out[k] = [unesc(a or b) for a, b in ITEMSTR.findall(m.group(4) or '')]
    return out

def ogps_ids(body):
    """Номера трансляций в o_gps записи (включая закомментированные)."""
    ids = []
    for m in re.finditer(r'\bo_gps\s*:\s*', body):
        rest = body[m.end():]
        if rest.startswith('{'):
            rest = rest[:rest.find('}') + 1]
            rest = re.sub(r"""(['"])[^'"]*\1\s*:""", ' ', rest)
        else:
            m2 = re.match(r"""['"]?\d+""", rest)
            rest = m2.group(0) if m2 else ''
        ids += [int(x) for x in re.findall(r'\d+', rest)]
    return ids

def locked(body):
    """o_gps зафиксировано строкой-комментарием «// ! o_gps» (или «// ! *») в записи — как в sync_calendar.py."""
    names = {x for m in re.finditer(r'^[ \t]*//[ \t]*!(.*)$', body, re.M) for x in re.split(r'[\s,;]+', m.group(1)) if x}
    return 'o_gps' in names or '*' in names


def calendar_files(src):
    return [os.path.join(src, f) for f in sorted(os.listdir(src))
            if re.fullmatch(r'calendar-.*\.js', f)]

def load_records(src):
    """Записи всех calendar-*.js: список dict(id, date, endDate, name, place, parent, type, file, has_gps)
    и множество уже использованных номеров трансляций."""
    recs, used = [], set()
    for path in calendar_files(src):
        s, _ = read(path)
        objs, code = scan(s)
        used.update(ogps_ids(s))            # и номера в закомментированных записях между записями
        for a, b in objs:
            f = top_fields(s, code, a, b)
            if 'id' not in f or 'date' not in f:
                continue
            body = s[a:b + 1]
            ids = ogps_ids(body)
            used.update(ids)
            live = ''.join(ch for ch, k in zip(body, code[a:b + 1]) if k)
            f['has_gps'] = bool(re.search(r'\bo_gps\s*:', live)) or locked(body)
            f['gps'] = ogps_ids(live)        # трансляции записи (без закомментированных)
            f['file'] = os.path.basename(path)
            recs.append(f)
    byid = {r['id']: r for r in recs}
    for r in recs:                           # запись календаря СПб: region родителя, своё region, файл
        par = byid.get(r.get('parent')) if r.get('parent') else None
        reg = r.get('region') or (par.get('region') if par else None)
        r['spb'] = reg == 'SPB' if reg else bool(SPB_FILES.fullmatch(r['file']))
    return recs, used

# ---------------------------------------------------------------- запись в файлы

def fmt_value(v, ind, nl):
    if isinstance(v, int):
        return str(v)
    lines = [f"{ind}    '{k}': {x}" for k, x in v.items()]
    return '{' + nl + (',' + nl).join(lines) + nl + ind + '}'

VERBOSE = False         # -v: вписанные записи построчно


def process(path, mapping, done, year=None):
    s, enc = read(path)
    nl = '\r\n' if '\r\n' in s else '\n'
    objs, code = scan(s)
    edits, added = [], 0
    for a, b in objs:
        body = s[a:b + 1]
        m = re.search(r"""\bid\s*:\s*['"]([^'"]+)['"]""", body)
        if not m or m.group(1) not in mapping:
            continue
        rid = m.group(1)
        if year:
            d = re.search(r"""\bdate\s*:\s*['"](\d{4})""", body)
            if not d or d.group(1) != year:
                continue
        if rid in done:
            print(f'  ! {rid}: запись встречается повторно ({os.path.basename(path)}), пропуск'); continue
        done.add(rid)
        if re.search(r'\bo_gps\s*:', ''.join(ch for ch, k in zip(body, code[a:b + 1]) if k)):
            if VERBOSE:
                print(f'  = {rid}: o_gps уже есть')
            continue
        if locked(body):
            if VERBOSE:
                print(f'  = {rid}: o_gps зафиксировано в lock')
            continue
        ls = s.rfind('\n', 0, a + m.start()) + 1
        ind = re.match(r'[ \t]*', s[ls:]).group(0)
        p = b - 1
        while p > a and (not code[p] or s[p].isspace()):
            p -= 1
        prop = f'{ind}o_gps: {fmt_value(mapping[rid], ind, nl)}'
        if s[p] not in ',{':
            edits.append((p + 1, ','))
        lb = s.rfind('\n', 0, b) + 1
        if s[lb:b].strip() == '':
            edits.append((lb, prop + nl))
        else:
            edits.append((b, nl + prop + nl))
        added += 1
        if VERBOSE:
            print(f'  + {rid}: {json.dumps(mapping[rid], ensure_ascii=False)}')
    if not edits:
        return None
    for pos, t in sorted(edits, key=lambda e: e[0], reverse=True):
        s = s[:pos] + t + s[pos:]
    return s, enc, added

def apply_mapping(src, mapping, dry, zip_path, year=None, moved=()):
    done, changed = set(), list(moved)      # moved — файлы, где трансляции перенесены в записи дней
    for path in calendar_files(src):
        r = process(path, mapping, done, year)
        if r:
            print(f'    ↑ {os.path.basename(path)}' if VERBOSE else
                  f'  {os.path.basename(path)}: o_gps вписан, записей: {r[2]}')
            if path not in changed:
                changed.append(path)
            TEXT[path] = r[:2]
    for path in changed if not dry else ():
        open(path, 'wb').write(TEXT[path][0].encode(TEXT[path][1]))
    missing = sorted(set(mapping) - done)
    if missing and not year:
        print('Не найдены записи:', ', '.join(missing))
    print(f'Изменено файлов: {len(changed)}' + (' (dry-run)' if dry else ''))
    if zip_path and changed and not dry:
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
            for p in changed:
                z.write(p, os.path.join('js', os.path.basename(p)))
        print('Архив:', zip_path)

# ---------------------------------------------------------------- перенос в записи дней

ENTRY = re.compile(r"""\s*(?:'([^'\n]*)'|"([^"\n]*)"|([\w$]+))\s*:\s*['"]?(\d+)['"]?\s*(?:,|$)""")

def ogps_field(s, code, a, b):
    """(начало, конец значения, [(подпись, номер)]) поля o_gps записи s[a:b + 1]; None — поля нет или в нём не только
    номера (комментарии, адреса, массив)."""
    m = next((m for m in re.compile(r'\bo_gps\s*:\s*').finditer(s, a, b) if code[m.start()]), None)
    if not m:
        return None
    p = m.end()
    if s[p] != '{':
        v = re.compile(r"""(['"]?)(\d+)\1(?=\s*(?:,|\}|//|/\*))""").match(s, p)
        return (m.start(), v.end(), [('', int(v.group(2)))]) if v else None
    q = s.find('}', p)
    body, pos, out = s[p + 1:q], 0, []
    while body[pos:].strip():
        e = ENTRY.match(body, pos)
        if not e:
            return None
        out.append((next(x for x in e.groups()[:3] if x is not None), int(e.group(4))))
        pos = e.end()
    return m.start(), q + 1, out

def move_to_days(src, pool, year=None, only=None, since=None):
    """Трансляции общих записей — в записи дней (parent), решение Triton 31.12.2026. День — по подписи («13-М»), без
    неё — по дате трансляции. В записи дня подпись без числа («М»). Остаются в общей записи: дни, у которых
    своей записи нет или их несколько и по дисциплине не различить; день, у которого o_gps уже есть. Записи с
    «// ! o_gps» не трогаются. Тексты — в TEXT. -> ([(id общей, {id дня: значение}, осталось)], изменённые файлы)."""
    files, recs, kids = {}, {}, defaultdict(list)
    for path in calendar_files(src):
        s, enc = read(path)
        objs, code = scan(s)
        files[path] = (s, enc, code)
        for a, b in objs:
            f = top_fields(s, code, a, b)
            if 'id' in f and 'date' in f:
                body = s[a:b + 1]
                live = ''.join(ch for ch, k in zip(body, code[a:b + 1]) if k)
                f.update(path=path, span=(a, b), locked=locked(body), has=bool(re.search(r'\bo_gps\s*:', live)))
                recs.setdefault(f['id'], f)
                if f.get('parent'):
                    kids[f['parent']].append(f)
    moves, mapping, edits = [], {}, defaultdict(list)
    for rid, r in recs.items():
        if not kids.get(rid) or not r['has'] or r['locked'] or year and r['date'][:4] != year \
                or only is not None and rid not in only or since and (r.get('endDate') or r['date']) < since:
            continue
        s, _, code = files[r['path']]
        field = ogps_field(s, code, *r['span'])
        if not field:
            print(f'  ! {rid}: o_gps не перенесён в записи дней — в поле не только номера')
            continue
        start, end, items = field
        try:
            days = {(D(r['date']) + dt.timedelta(days=i)).isoformat() for i in range(-1, (D(r.get('endDate') or r['date']) - D(r['date'])).days + 2)}
        except ValueError:
            continue
        per, stay = defaultdict(list), []
        for key, num in items:
            m = re.match(r'(\d\d)(?:-|$)', key)
            named = [x for x in days if m and x[8:] == m.group(1)]
            bc = pool.get(num, {})
            day = named[0] if len(named) == 1 else bc.get('date', '')
            fit = [k for k in kids[rid] if k['date'] <= day <= (k.get('endDate') or k['date'])]
            if len(fit) > 1:
                fit = [k for k in fit if disciplines(bc.get('name', '')) & disciplines(k.get('name', ''))]
            if len(fit) == 1 and not fit[0]['has'] and not fit[0]['locked']:
                per[fit[0]['id']].append((key[len(m.group(0)):] if len(named) == 1 else key, num))
            else:
                stay.append((key, num))
        if not per:
            continue
        done = {}
        for kid, lst in per.items():
            if len(lst) == 1 and not lst[0][0]:
                done[kid] = lst[0][1]
                continue
            val = {}
            for i, (key, num) in enumerate(lst, 1):
                val[key if key and key not in val else f'{key}-{i}'.lstrip('-')] = num
            done[kid] = val
        mapping.update(done)
        moves.append((rid, done, len(stay)))
        nl = '\r\n' if '\r\n' in s else '\n'
        if stay:
            ind = re.match(r'[ \t]*', s[s.rfind('\n', 0, start) + 1:]).group(0)
            edits[r['path']].append((start, end, 'o_gps: ' + fmt_value(dict(stay), ind, nl)))
            continue
        comma = re.compile(r'\s*,').match(s, end)      # поле убирается целиком, со своей строкой
        p = s.rfind('\n', 0, start) + 1
        p = p if not s[p:start].strip() else start
        q = comma.end() if comma else end
        eol = re.compile(r'[ \t]*\r?\n').match(s, q)
        edits[r['path']].append((p, eol.end() if eol and p != start else q, ''))
        if not comma:                               # было последним — запятая перед ним не нужна
            c = start - 1
            while c > r['span'][0] and (not code[c] or s[c].isspace()):
                c -= 1
            if s[c] == ',':
                edits[r['path']].append((c, c + 1, ''))
    changed = []
    for path, lst in edits.items():
        s, enc, _ = files[path]
        for p, q, new in sorted(lst, reverse=True):
            s = s[:p] + new + s[q:]
        TEXT[path] = (s, enc)
    ids = set()
    for path in calendar_files(src):
        quiet, out = VERBOSE, None
        globals()['VERBOSE'] = False
        try:
            out = process(path, mapping, ids)
        finally:
            globals()['VERBOSE'] = quiet
        if out:
            TEXT[path] = out[:2]
        if out or path in edits:
            changed.append(path)
    return moves, changed

# ---------------------------------------------------------------- список трансляций

def load_broadcasts(path):
    """({id: трансляция}, дата последнего полного прохода update_ogps.py или None) из js/map-of-maps-ogps.js."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import update_ogps
    rows, full = update_ogps.read_data(path)
    return {i: dict(id=i, date=r[update_ogps.DATE], name=r[update_ogps.NAME]) for i, r in rows.items()}, full

# ---------------------------------------------------------------- сопоставление

STOP = set('''и в на с по от до для из за к о об у м ж мэ жэ день дня этап этапа этапы тур все кп вся общая общий старт
 мужчины женщины дистанция дист группа группы пароль любой пф open опен фитнес фит финал пролог тренировка трен а в с d b c
 соревнования соревнование первенство чемпионат кубок года год г км ч часов часа ii iii iv i кросс классика спринт лонг
 средняя маркир эстафета рогейн ориентированию ориентирование спортивному спортивное мероприятие физкультурное
 контрольный лес длинная короткая новая старая новый лг лыжная гонка обл область области край края республика
 республики россии рф всероссийские официальная official чип спб ло мо'''.split())
# слова с заглавной буквы, которые не мешают «уверенному» соответствию, даже если их нет в записи
GENERIC = set('''чемпионат первенство кубок мемориал соревнования соревнование этап день мужчины женщины все общая финал
 пролог фитнес чип вс open опен спб санкт петербург петербурга ленинградской области ло россии россия всероссийские
 официальная official трансляция пароль дистанция группа старт эстафета спринт лонг классика маркир средняя
 рогейн трейл открытие закрытие сезона короткая длинная средняя сводная карта круг ночная ночное'''.split())
GENERIC6 = {g[:6] for g in GENERIC}
NOAUTO_NAME = re.compile(r'тренир|\bтрен\b|\bтр\b|тест|копия|онлайн|on-?line|модел|model|training', re.I)
NOAUTO_TYPES = {'RUN', 'SK_RACE'}
# чемпионаты/кубки России, IOF и IRF: для других скриптов (sync_calendar.py) эти файлы ведутся вручную,
# а o_gps с 31.12.2026 сюда пишется сам, если есть уверенность (решение Triton)
NOAUTO_FILES = {'calendar-fsor.js', 'calendar-iof.js', 'calendar-irf.js'}
# вид всероссийского старта в названии: «Первенство России …», «Кубок и Первенство России», «ЧиП России»; сокращения
# «ЧР», «ПР», «КР» — только заглавными («1 кр» — это круг) и только вместе с местом
NATIONAL = [('чемпионат', re.compile(r'чемпионат\w*(?:\s+и\s+(?:первенств|куб)\w*)?\s+росси[ия]|\bчип\s+россии', re.I)),
            ('первенство', re.compile(r'первенств\w*(?:\s+и\s+(?:чемпионат|куб)\w*)?\s+росси[ия]|\bчип\s+россии', re.I)),
            ('кубок', re.compile(r'куб\w*(?:\s+и\s+(?:чемпионат|первенств)\w*)?\s+росси[ия]', re.I))]
NATIONAL_ABBR = {'ЧР': 'чемпионат', 'ПР': 'первенство', 'КР': 'кубок'}
# вид спорта в названии трансляции -> type записи (бег — без type)
SPORT_WORDS = [('VELO', re.compile(r'вело|мтбо|мтв?о\b|mtbo', re.I)), ('SKI', re.compile(r'лыж|\bлг\b', re.I)), ('FOOT', re.compile(r'кросс|бегом', re.I))]
# дисциплина: у трансляции и записи дня не должны быть разные
DISCIPLINES = [('спринт', r'спринт|sprint'), ('классика', r'классик'), ('лонг', r'лонг|длинн|long'), ('эстафета', r'эстафет|relay'),
               ('марафон', r'марафон'), ('комбинация', r'комбинац'), ('выбор', r'выбор'), ('маркированная', r'маркир'), ('многодневный', r'многодневн'),
               ('общий старт', r'общ\w*[\s-]+старт|масс-?старт|\bос\b')]
# виды, для которых у чемпионата свои записи: трансляция и запись должны называть их одинаково
NATIONAL_SPECIAL = re.compile(r'рогейн|трейл|ветеран|студен|корпоратив', re.I)
# слова с заглавной буквы в названиях трансляций всероссийских стартов, которые не место
NATIONAL_WORDS = '''Кросс Лыжная Гонка Вело Велокросс Велосипед МТБО Маркированная Трасса Комбинация Общий Выбор Марафон
 Многодневная Многодневный Long Sprint Middle Relay Юниоры Юниорки Юноши Девушки Мужчин Женщин Человека Полигон'''
# город/регион, подразумеваемый файлом календаря (не считается «чужим» топонимом в названии трансляции)
FILE_REGION = [(r'calendar-msk', 'Москва Московский Московская Москвы'), (r'calendar-samara', 'Самара Самарский Самарская Самары'),
               (r'calendar-(\d{4}|early|common)', 'Санкт-Петербург Петербург СПб Ленинградская')]
# файлы календаря СПб: их записи без поля region — петербургские
SPB_FILES = re.compile(r'calendar-(\d{4}|early|other-\d{4}|ski-\d{4})\.js')
# указание на Петербург или область в названии трансляции
SPB_MARK = re.compile(r'(?<!\w)(?:СПб|СПБ|Спб|спб|С-Пб|ЛО|ЛенОбл)(?!\w)|[Пп]етербург|[Лл]енинград|[Лл]енобл')
CAPWORD = re.compile(r'[A-ZА-ЯЁ][A-Za-zА-Яа-яЁё]{2,}')
# не места: спортшколы, организации, виды — такие слова есть в любом регионе
NOT_PLACE = {t[:6] for t in '''сшор сдюсшор дюсш сдюшор сш цдют ддют гбоу гбу гбоудо маудо мбудо мбоудо дод
 утс фсо федерация мтбо mtbo трейл trail'''.split()}
# не считаются топонимами СПб, хотя по данным календаря выглядят так: места с тем же названием
# в других регионах, места не в СПб и ЛО, обычные слова и фамилии из названий мест;
# пополнять по ложным срабатываниям в разделе «Возможно, старты СПб и ЛО…»
NOT_SPB = '''Коломна Ильинский Чудово
 Мир Мечта Новое Тихое Горка Холм Голубая Малиновая Осиновая Болотная Яркий Ласковый Прибой Детский
 Аврора Возрождение Пролетарский
 Алексеева Егоровой Сахарова Карпинского Жени'''.split()
# не старты календаря: спортивная радиопеленгация («Охота на лис», частоты)
NOT_CALENDAR = re.compile(r'охот\w* на лис|радиопеленг|\bсрп\b|\d\s*мгц', re.I)
# слово с заглавной буквы или составной топоним через дефис («Спас-Каменка», «Усть-Луга»)
CAPTERM = re.compile(r'[A-ZА-ЯЁ][A-Za-zА-Яа-яЁё]*(?:-[A-Za-zА-Яа-яЁё]+)+|[A-ZА-ЯЁ][A-Za-zА-Яа-яЁё]{2,}')

def cap_terms(s, parts=False):
    """{основа: слово} для слов с заглавной буквы: основа — как в proper_words(),
    у составного топонима — он весь («спас-каменка»), чтобы «Каменка» не совпала со «Спас-Каменкой»;
    с parts — ещё и основы частей составного слова («рязань-трофи» -> и «рязань»)."""
    out = {}
    for w in CAPTERM.findall(s):
        if '-' in w:
            out.setdefault(w.lower().replace('ё', 'е'), w)
        if '-' not in w or parts:
            for t in toks(w):
                if t not in GENERIC6 and t not in NOT_PLACE:
                    out.setdefault(t, w)
    return out

def norm(s):
    return re.sub(r'[^a-zа-я0-9]+', ' ', s.lower().replace('ё', 'е'))

def toks(s):
    out = set()
    for t in norm(s).split():
        if t in STOP or t.isdigit() or len(t) < 2 or re.fullmatch(r'[мжmw]\d+[а-яa-z]*', t):
            continue
        out.add(t[:6])
    return out

def proper_words(name):
    """Значимые слова с заглавной буквы (обычно топонимы и названия) — в виде основ, как в toks()."""
    words = CAPWORD.findall(name)
    return {t for t in toks(' '.join(words)) if t not in GENERIC6}

def running(r):
    """Старт calendar-fsor/iof/irf.js (или его день), который ещё не закончился."""
    end = r.get('endDate') or r['date']
    return r['file'] in NOAUTO_FILES and end >= dt.date.today().isoformat()

def national(name):
    """Виды всероссийского старта в названии: {'чемпионат', 'первенство', 'кубок'} или пусто."""
    return {k for k, rx in NATIONAL if rx.search(name)}

def national_abbr(name):
    """То же по сокращениям «ЧР», «ПР», «КР» (заглавными)."""
    return {NATIONAL_ABBR[w] for w in re.findall(r'(?<![\w-])(ЧР|ПР|КР)(?![\w-])', name)}

def special(name):
    """Особые старты (рогейн, ветераны …): у трансляции и записи должны совпадать. Группа от 35 лет — ветераны."""
    out = {x.lower() for x in NATIONAL_SPECIAL.findall(name)}
    if re.search(r'(?<!\w)[МЖ]\s?-?\s?(?:3[5-9]|[4-9]\d)(?!\d)', name):
        out.add('ветеран')
    return out

def sport_clash(name, types):
    """Вид спорта в названии трансляции другой, чем у записи («велокросс» — это вело)."""
    said = next((k for k, rx in SPORT_WORDS if rx.search(name)), None)
    types = {'SKI' if 'SK' in x else 'VELO' if x in ('VELO', 'MTBO') else 'FOOT' for x in types} or {'FOOT'}
    return bool(said) and said not in types

def disciplines(name):
    return {k for k, rx in DISCIPLINES if re.search(rx, name, re.I)}

def best_rec(best):
    return best[1] if best else None

def day_record(r, e, kids):
    """Куда вписывать трансляцию e старта calendar-fsor.js r: запись дня (решение Triton 31.12.2026), а если на
    дату трансляции записи дня нет — сама общая запись. None — решать вручную: у общей записи o_gps уже есть,
    на дату несколько записей дня и по дисциплине не различить, дисциплина или дата в названии другая."""
    m = re.search(r'(?<!\d)(\d{1,2})\.(\d{1,2})(?:\.(?:20)?\d\d)?(?!\d)', e['name'])
    if m and 1 <= int(m[2]) <= 12 and (int(m[1]), int(m[2])) != (int(e['date'][8:]), int(e['date'][5:7])):
        return None
    day = [k for k in kids.get(r['id'], ()) if k['date'] <= e['date'] <= (k.get('endDate') or k['date'])]
    if not day:
        return None if r['has_gps'] else r
    said = disciplines(e['name'])
    if len(day) > 1:
        day = [k for k in day if said & disciplines(k.get('name', ''))]
    if len(day) != 1:
        return None
    have = disciplines(day[0].get('name', ''))
    return None if day[0]['has_gps'] or said and have and not said & have else day[0]

def national_match(e, hits, cands):
    """Запись calendar-fsor.js для трансляции «Чемпионат России …» и т. п. или None. Слова «чемпионат»,
    «первенство», «кубок» в сравнении слов не участвуют (STOP), поэтому здесь отдельное правило: тот же вид
    старта, дата внутри дат записи, и такая запись в эту дату одна. Место в названии трансляции — из этой
    записи; места нет — единственная запись этого вида на дату. Чужое место — не уверенно."""
    full, kinds = national(e['name']), national(e['name']) | national_abbr(e['name'])
    if not kinds or NOAUTO_NAME.search(e['name']) or NOT_CALENDAR.search(e['name']):
        return None
    d = D(e['date'])
    fit = [c for c in cands if c[0]['file'] == 'calendar-fsor.js' and c[1] <= d <= c[2]
           and kinds & national(c[0].get('name', '')) and special(c[0].get('name', '')) == special(e['name'])
           and not sport_clash(e['name'], c[4])]
    et = toks(e['name'])
    here = [c for c in fit if et & toks(c[0].get('place', ''))]
    if len(here) != 1 and (here or not full or len(fit) != 1):
        return None
    c = (here or fit)[0]
    foreign = proper_words(e['name']) - c[3] - toks(NATIONAL_WORDS)
    if not here and foreign:
        return None
    # в тех же днях и месте — другой похожий старт (всероссийские соревнования и т. п. из других файлов),
    # название которого подходит не хуже
    if any(h[1]['file'] != 'calendar-fsor.js' and h[2] and kinds & national(h[1].get('name', '')) for h in hits):
        return None
    return c

def D(s):
    return dt.date.fromisoformat(s)

GROUP = re.compile(r'(?<![А-ЯЁA-Za-zа-яё])([МЖMW])\s?-?(\d{2})([А-ЯЁA-Z]{0,2})(?![\d])')

def make_key(name, day):
    n = name.replace('ё', 'е')
    low = n.lower()
    dist = re.search(r'\b(короткая|средняя|длинная)\b', low)
    letter = re.search(r'(?:дистанция|дист\.?|группа)\s*["«]?([A-DА-Г])\b', n, re.I)
    if re.search(r'вс[еe] кп|общая|сводная|\ball\b', low):
        g = 'ALL'
    elif dist:
        g = dist.group(1).capitalize()
    elif letter:
        g = letter.group(1).upper().translate(str.maketrans('АВСДБГ', 'ABCDBG'))
    elif re.search(r'мужчин|\bмэ\b|\bmen\b|\(м\)|\bм$', low):
        g = 'М'
    elif re.search(r'женщин|\bжэ\b|\bwomen\b|\(ж\)|\bж$', low):
        g = 'Ж'
    else:
        gs = GROUP.findall(n)
        if gs:
            sex = {'M': 'М', 'W': 'Ж'}.get(gs[0][0], gs[0][0])
            same = all(({'M': 'М', 'W': 'Ж'}.get(x[0], x[0])) == sex for x in gs)
            g = sex + '/'.join(x[1] + x[2] for x in gs) if same else '/'.join(
                {'M': 'М', 'W': 'Ж'}.get(x[0], x[0]) + x[1] + x[2] for x in gs)
        else:
            g = ''
    return (day + ('-' if g else '') + g) if day else g

def build_value(rec, evs):
    if len(evs) == 1:
        return evs[0]['id']
    multi = len({e['date'] for e in evs}) > 1 or rec.get('endDate', rec['date']) != rec['date']
    keys, out = Counter(), {}
    raw = [(make_key(e['name'], e['date'][8:] if multi else ''), e) for e in sorted(evs, key=lambda e: (e['date'], e['id']))]
    cnt = Counter(k for k, _ in raw)
    for k, e in raw:
        if not k or cnt[k] > 1:
            keys[k] += 1
            k = (k + '-' if k else '') + str(keys[k])
        out[k] = e['id']
    return out

def major_ids(src):
    """id важных стартов (правило --major — в sync_calendar.py)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sync_calendar as SC
    SC.MAJOR = SC.major_starts(os.path.join(src, 'starts.js'))
    return {r.id for r in SC.Calendar(src).recs if r.id and not r.frozen}

def discover(recs, used, all_broadcasts, broadcasts, year=None, only=None, since=None):
    """Кандидаты для трансляций broadcasts (all_broadcasts — весь скачанный список, для весов слов
    и проверки неоднозначности). Возвращает (sure, check, byid, nospb); nospb — трансляции,
    для которых не нашлось ни одной записи календаря СПб (дата ±1 день, общие слова).
    since (--fresh) — раньше этой даты трансляции берутся только для записей NOAUTO_FILES: они
    заполняются после конца старта, сразу со всеми днями.
    only — id записей, которым можно ставить o_gps (--major); остальные только участвуют в сравнении."""
    byid = {r['id']: r for r in recs}
    df = Counter()
    for e in all_broadcasts.values():
        df.update(toks(e['name']))
    n = max(len(all_broadcasts), 1)
    W = lambda t: math.log(n / (1 + df[t])) if df[t] else math.log(n)
    kid_days = defaultdict(set)              # даты дочерних записей у «зонтиков» (кроме calendar-fsor.js)
    for r in recs:
        if r.get('parent') and r['file'] != 'calendar-fsor.js':
            kid_days[r['parent']].add(r['date'])

    kids = defaultdict(list)                 # общая запись calendar-fsor.js -> записи её дней
    for r in recs:
        if r.get('parent') and r['file'] == 'calendar-fsor.js':
            kids[r['parent']].append(r)

    cands = []
    for r in recs:
        par = byid.get(r.get('parent')) if r.get('parent') else None
        if par and r['file'] == 'calendar-fsor.js':
            continue                         # сравнивается общая запись, запись дня выбирает day_record()
        place = r.get('place', '') + ' ' + (par.get('place', '') if par else '')
        rt = toks(r.get('name', '') + ' ' + place)
        reg = toks(' '.join(w for f, w in FILE_REGION if re.match(f, r['file'])))
        try:
            d0 = D(r['date'])
            d1 = max(d0, D(r.get('endDate') or r['date']))
        except ValueError:
            continue
        types = r.get('type') or []
        types = set([types] if isinstance(types, str) else types)
        free = not r['has_gps'] or r['file'] == 'calendar-fsor.js' and any(not k['has_gps'] for k in kids[r['id']])
        target = free and not (year and r['date'][:4] != year) and (only is None or r['id'] in only)
        cands.append((r, d0, d1, rt, types, target, reg))
    bydate = defaultdict(list)
    for c in cands:
        d = c[1] - dt.timedelta(days=1)
        while d <= c[2] + dt.timedelta(days=1):
            if d.isoformat() not in kid_days.get(c[0]['id'], ()):
                bydate[d].append(c)
            d += dt.timedelta(days=1)
    near = defaultdict(list)                 # трансляции по датам — для проверки неоднозначности
    for e in all_broadcasts.values():
        near[e['date']].append(e)

    sure, check, nospb = defaultdict(list), defaultdict(list), []
    for e in sorted(broadcasts.values(), key=lambda e: e['id']):
        if e['id'] in used:
            continue
        d = D(e['date'])
        et, pw = toks(e['name']), proper_words(e['name'])
        hits = []
        for r, d0, d1, rt, types, target, reg in bydate.get(d, []):
            common = et & rt
            if target and r['has_gps']:      # o_gps у общей записи есть, но у записи этого дня — нет
                target = any(not k['has_gps'] and k['date'] <= e['date'] <= (k.get('endDate') or k['date']) for k in kids[r['id']])
            if common:
                hits.append((sum(W(t) for t in common), r, d0 <= d <= d1, common, types, rt | reg, target))
        if not any(h[1]['spb'] for h in hits):
            nospb.append(e)
        if not hits and not national(e['name']):
            if since and e['date'] < since:
                nospb = [x for x in nospb if x is not e]
            continue
        hits.sort(key=lambda h: -h[0])
        inside = [h for h in hits if h[2]]
        best = inside[0] if inside else None
        ok = False
        if best and best[6] and best[0] >= hits[0][0]:
            score, r, _, common, types, known, _ = best
            strong = len(common) >= 2 or any(t in pw and W(t) >= 6 for t in common)
            ambiguous = False
            for k in (-1, 0, 1):              # тот же старт в тот же день в другом месте?
                for o in near.get((d + dt.timedelta(days=k)).isoformat(), ()):
                    if o['id'] != e['id'] and common <= toks(o['name']) and proper_words(o['name']) - known:
                        ambiguous = True
            ok = ((len(inside) == 1 or inside[1][0] <= score / 2)
                  and score >= 6 and strong and len(et) >= 2 and not ambiguous
                  and not (pw - known)
                  and not NOAUTO_NAME.search(e['name'])
                  and not (types & NOAUTO_TYPES))
            if ok and r['file'] in NOAUTO_FILES:
                kinds = national(e['name']) | national_abbr(e['name'])
                if kinds and not kinds & national(r.get('name', '')) or sport_clash(e['name'], types):
                    ok = False               # трансляция первенства, а запись — чемпионат; другой вид спорта
        rec = best[1] if ok else None
        nat = national_match(e, hits, bydate.get(d, [])) if not ok else None
        if nat and nat[5]:
            rec = nat[0]
        if rec and rec['file'] == 'calendar-fsor.js':
            top, rec = rec, day_record(rec, e, kids)
            if not rec and not top['has_gps'] and top is not best_rec(best) and not (since and e['date'] < since):
                check[top['id']].append((e, True, 0.0, ['старт найден, день или дисциплина не ясны']))
                continue
        ok = bool(rec) and not running(rec)  # старт ещё идёт: o_gps вписывается один раз, со всеми группами
        if since and e['date'] < since and not (ok and rec['file'] in NOAUTO_FILES):
            if nospb and nospb[-1] is e:
                nospb.pop()
            continue
        if ok:
            sure[rec['id']].append(e)
            if nospb and nospb[-1] is e:
                nospb.pop()                  # уверенно сопоставлена с записью другого региона
            continue
        for h in hits:                       # в отчёт: записи без o_gps; ±1 день — только при весе ≥ 6
            if not h[6] or (h[4] & NOAUTO_TYPES) or (not h[2] and h[0] < 6):
                continue
            check[h[1]['id']].append((e, h[2], h[0], sorted(h[3])))
    return sure, check, byid, nospb

def spb_missing(nospb, recs, pool):
    """Из трансляций без записи СПб — те, что похожи на старты СПб и ЛО.
    pool — все известные трансляции (для слов в названиях уже вписанных в o_gps трансляций).
    Возвращает [(трансляция, причина)] и {дата: [записи СПб на эту дату]}."""
    # слова записей календаря (место и название) и трансляций, уже вписанных в o_gps:
    # составные слова целиком — для слов СПб, с частями — для слов других регионов
    spb_place, spb_bc, other = set(), set(), set()
    spb_all, other_all = set(), set()
    for r in recs:
        texts = [r.get('place', ''), r.get('name', '')] + [pool[i]['name'] for i in r['gps'] if i in pool]
        whole = [set(cap_terms(t)) for t in texts]
        if r['spb']:
            spb_place |= whole[0]
            spb_bc |= set().union(*whole[2:])
            spb_all |= set().union(*(cap_terms(t, True) for t in texts))
        else:
            other |= set().union(*whole)
            other_all |= set().union(*(cap_terms(t, True) for t in texts))
    # слово СПб: есть в месте записей СПб и в названиях их трансляций, нет у записей
    # и трансляций других регионов
    local = (spb_place & spb_bc) - other - set(cap_terms(' '.join(NOT_SPB)))
    foreign = other_all - spb_all                # слова, известные только по другим регионам

    out, days = [], set()
    for e in nospb:
        name = e['name']
        if NOAUTO_NAME.search(name) or NOT_CALENDAR.search(name):
            continue
        mark = SPB_MARK.search(name)
        terms = cap_terms(name)
        if mark:
            why = mark.group(0)
        elif terms.keys() & local and not cap_terms(name, parts=True).keys() & foreign:
            why = ', '.join(dict.fromkeys(w for t, w in terms.items() if t in local))
        else:
            continue
        out.append((e, why))
        days.add(e['date'])
    on_day = defaultdict(list)               # записи СПб, в даты которых попадает трансляция
    for r in recs:
        if not r['spb']:
            continue
        try:
            d0 = D(r['date'])
            d1 = max(d0, D(r.get('endDate') or r['date']))
        except ValueError:
            continue
        if (d1 - d0).days > 60:
            continue                         # сезонные серии и «зонтики» на месяцы — не подсказка
        d = d0
        while d <= d1:
            if d.isoformat() in days:
                on_day[d.isoformat()].append(r)
            d += dt.timedelta(days=1)
    return out, on_day

def report(sure, check, byid, brief=False):
    def head(rid):
        r = byid[rid]
        return f"{rid} {r['date']}{'..' + r['endDate'] if r.get('endDate') and r['endDate'] != r['date'] else ''} — {r.get('name', '')} | {r.get('place', '')} [{r['file']}]"
    print(f'\n== Уверенные соответствия ({len(sure)} записей) ==' + (' (список — с -v)' if brief and sure else ''))
    for rid in sorted(sure, key=lambda i: (byid[i]['date'], i)) if not brief else []:
        print(head(rid))
        for e in sure[rid]:
            print(f"    {e['id']:6} {e['date']}  {e['name']}")
    print(f'\n== Проверить вручную ({len(check)} записей) ==')
    for rid in sorted(check, key=lambda i: (byid[i]['date'], i)):
        print(head(rid))
        for e, ins, sc, common in sorted(check[rid], key=lambda x: x[0]['id']):
            print(f"    {e['id']:6} {e['date']}{'' if ins else ' [±1 день]'}  {e['name']}   ~{','.join(common)} ({sc:.1f})")

def report_moves(moves, brief=False):
    n = sum(len(v) if isinstance(v, dict) else 1 for _, done, _ in moves for v in done.values())
    print(f'\n== Перенесено из общих записей в записи дней: записей {len(moves)}, трансляций {n} ==' + (' (список — с -v)' if brief else ''))
    for rid, done, stay in moves if not brief else ():
        print(f'{rid} -> ' + ', '.join(done) + (f'; осталось в общей: {stay} (нет записи дня или у неё o_gps уже есть)' if stay else ''))

def report_spb(missing, on_day):
    print(f'\n== Возможно, старты СПб и ЛО, которых нет в календаре ({len(missing)} трансляций) ==')
    by_day = defaultdict(list)
    for e, why in missing:
        by_day[e['date']].append((e, why))
    for day in sorted(by_day):
        rs = sorted(on_day.get(day, []), key=lambda r: r['id'])
        if rs:
            known = '; '.join(f"{r['id']} {r.get('name', '')}" for r in rs[:5]) + (f' и ещё {len(rs) - 5}' if len(rs) > 5 else '')
            print(f'{day} · в календаре СПб в этот день: {known}')
        else:
            print(f'{day} · в календаре СПб в этот день записей нет')
        for e, why in sorted(by_day[day], key=lambda x: x[0]['id']):
            print(f"    {e['id']:6}  {e['name']}   [{why}]")

# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description='Заполнение o_gps в calendar-*.js (подробности — в шапке файла).')
    ap.add_argument('--matches', help='JSON-карта {id записи: o_gps}; без него — поиск новых трансляций на o-gps-center.ru')
    ap.add_argument('--apply', action='store_true', help='режим поиска: вписать уверенные соответствия')
    ap.add_argument('--year', help='только записи этого года (YYYY)')
    ap.add_argument('--fresh', nargs='?', type=int, const=7, metavar='N',
                    help='режим поиска: только трансляции за последние N дней (по умолчанию 7)')
    ap.add_argument('--major', action='store_true', help='режим поиска: только важные старты (как галочка «важные»)')
    ap.add_argument('--save', help='режим поиска: записать уверенные соответствия в JSON-карту')
    ap.add_argument('--ogps', default=OGPS_DATA, help='файл трансляций (js/map-of-maps-ogps.js, его собирает update_ogps.py)')
    ap.add_argument('--src', default='js', help='каталог с calendar-*.js (по умолчанию js)')
    ap.add_argument('-n', '--dry-run', action='store_true', help='ничего не менять в файлах')
    ap.add_argument('--zip', help='упаковать изменённые файлы в архив')
    ap.add_argument('-v', '--verbose', action='store_true', help='вписанные записи построчно')
    ap.add_argument('--out', nargs='?', const='fill_ogps_out.txt', metavar='FILE',
                    help='дублировать отчёт в файл (UTF-8), по умолчанию fill_ogps_out.txt')
    a = ap.parse_args()
    global VERBOSE
    VERBOSE = a.verbose
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(errors='replace')            # кириллица и псевдографика в консоли Windows
    if a.out:
        sys.stdout = Tee(sys.stdout, a.out)
    if a.year and not re.fullmatch(r'\d{4}', a.year):
        ap.error('--year: ожидается год вида 2026')
    if a.fresh is not None and a.fresh < 0:
        ap.error('--fresh: число дней не может быть отрицательным')

    if a.matches:
        if a.apply or a.save or a.major or a.fresh is not None:
            ap.error('--apply, --save, --major и --fresh относятся к режиму поиска (без --matches)')
        mapping = json.load(open(a.matches, encoding='utf-8'))
        apply_mapping(a.src, mapping, a.dry_run, a.zip, a.year)
        return

    pool, full_at = load_broadcasts(a.ogps)
    since = (dt.date.today() - dt.timedelta(days=a.fresh)).isoformat() if a.fresh is not None else None
    only = None
    if a.major:
        try:
            only = major_ids(a.src)
        except OSError as ex:
            ap.error(f'--major: нужен starts.js рядом с календарём ({ex})')
        print('Только важные старты (--major)')
    moves, moved = move_to_days(a.src, pool, a.year, only, since)
    recs, used = load_records(a.src)
    print(f'Записей: {len(recs)}, без o_gps: {sum(not r["has_gps"] for r in recs)}, '
          f'трансляций уже в o_gps: {len(used)}', file=sys.stderr)
    lo = max(filter(None, [f'{a.year}-01-01' if a.year else None, since]), default=None)
    if not pool:
        raise SystemExit(f'нет трансляций в {os.path.relpath(a.ogps)}: сначала запустите python tools/update_ogps.py')
    updated = dt.datetime.fromtimestamp(os.path.getmtime(a.ogps))
    broadcasts = {i: x for i, x in pool.items()
                  if (not a.year or x['date'][:4] == a.year) and (not since or x['date'] >= since)
                  and (not lo or x['date'] >= lo)}
    span = ' за ' + a.year if a.year else ''
    span += f' с {since}' if since else ''
    print(f'Трансляций{span}: {len(broadcasts)}; для весов слов: {len(pool)} '
          f'({os.path.basename(a.ogps)} от {updated:%d.%m.%Y %H:%M})', file=sys.stderr)
    if not full_at:
        print('  ! полного прохода update_ogps.py по списку ещё не было: веса слов посчитаны по части списка, '
              'и уверенных соответствий может быть меньше. Запустите один раз python tools/update_ogps.py --full --fast',
              file=sys.stderr)
    if dt.datetime.now() - updated > dt.timedelta(days=1):
        print('  ! список трансляций старше суток: новых трансляций в нём нет. '
              'Обновите: python tools/update_ogps.py --fast', file=sys.stderr)
    if since:                                # чемпионат мог начаться раньше этих N дней
        early = (D(since) - dt.timedelta(days=14)).isoformat()
        broadcasts.update((i, x) for i, x in pool.items()
                          if early <= x['date'] < since and (not a.year or x['date'][:4] == a.year))
    sure, check, byid, nospb = discover(recs, used, pool, broadcasts, a.year, only, since)
    if moves:
        report_moves(moves, brief=a.apply and not a.verbose)
    report(sure, check, byid, brief=a.apply and not a.verbose)
    if not a.major:
        report_spb(*spb_missing(nospb, recs, pool))
    mapping = {rid: build_value(byid[rid], evs) for rid, evs in sure.items()}
    if a.save:
        json.dump(mapping, open(a.save, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'\nКарта уверенных соответствий: {a.save}')
    if a.apply and (mapping or moved):
        print()
        apply_mapping(a.src, mapping, a.dry_run, a.zip, moved=moved)

if __name__ == '__main__':
    main()
