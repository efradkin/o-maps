#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
import_calendar_msk.py — импорт «Неофициального сводного календаря» Москвы
(Google Sheets) в js/calendar-msk-2026.js. Python-аналог MskCalendar.java
(источник UNOFFICIAL_2026), но файл не перегенерируется целиком:
новые записи добавляются, существующие обновляются, остальное не трогается.
Вызывается и из tools/sync_calendar.py (шаг msk) с теми же ключами.

Запуск из корня сайта (скрипт лежит в tools/, календарь — в js/):

    python tools/import_calendar_msk.py              # записать изменения
    python tools/import_calendar_msk.py -n           # только показать, что изменится
    python tools/import_calendar_msk.py --fresh 14   # только старты с сегодня-14 дней
    python tools/import_calendar_msk.py --year 2026 --out

Ключи:
    --src DIR      каталог с calendar-msk-YYYY.js или корень сайта (по умолч. js);
                   таблица — календарь SHEET_YEAR года, файл calendar-msk-SHEET_YEAR.js
    --year Y       только строки таблицы со стартами года Y (YYYY или YYYY-YYYY,
                   можно повторять)
    --fresh [N]    только строки со стартами не раньше сегодня минус N дней
                   (по умолч. 7) — прошедшие раньше не создаются и не обновляются
    -n, --dry-run  ничего не записывать, только показать (старое имя: --dry)
    --sheet URL    URL Google-таблицы (с gid)
    --xlsx FILE    взять таблицу из локального XLSX-файла
    --out [FILE]   дублировать отчёт в файл (UTF-8), без имени —
                   import_calendar_msk_out.txt в текущем каталоге
    -h, --help     справка
Без --year и --fresh обрабатываются все строки таблицы.

Колонки таблицы (первые две строки — заголовок):
    1  Дата                -> date
    3  Название            -> name  (+ owner O_KUNTSEVO для «Первенство О-Кунцево»;
                                     нестроковое значение — строка пропускается)
    4  Вид дист.           -> fmt (эстафеты — «эстафета 3х», не «3 чел.»), type (ЛГ -> SKI, рогейн -> ROGAINE,
                                          велокросс -> VELO, иначе ORIENT)
    5  Место проведения    -> place
    7  Координаты          -> coord
    8, 9, 10  Сайт/ВК/ТГ   -> link (все ссылки), owner/start по домену
    11 Регистрация         -> reg (ссылки объединяются с уже имеющимися);
                              ссылка на событие orgeo (в 8-11) -> orgeo (номер или псевдоним)

Строка таблицы, для которой есть закомментированная запись (/* … */ или «//»)
с той же датой и тем же названием или местом, пропускается — так удаляют
ненужный старт, чтобы он не появился снова (как в sync_calendar.py).

Значение, закомментированное в записи («// fmt: "…",»), не вписывается снова.
Поле, зафиксированное комментарием «// !» после значения (или строкой
«// ! поле, …» / «// ! *» внутри записи, — как в sync_calendar.py), не
меняется и не добавляется. Изменённая запись правится на месте: остальные
поля, их порядок и комментарии сохраняются.

Сопоставление с существующими записями (записи с owner MLKHT не участвуют):
та же дата и то же название (и место, если таких несколько); если название
поменялось — та же дата и то же место; если и так не нашлось (например, запись
создана sync_calendar.py из orgeo под названием orgeo) — среди ещё не
сопоставленных записей той же даты запись с тем же событием orgeo (поле orgeo
или старая ссылка в reg) или с общими значимыми словами названия и места (не меньше двух, без
равного соперника; одного — если в этот день это единственная свободная запись
и единственная несопоставленная строка; sync_calendar.same_event). Тогда name/place и остальные
поля берутся из таблицы. Поля, которых нет в таблице
(res, photo и т. п.), и пустые ячейки существующие значения не стирают. Ссылки
reg, link и orgeo дополняются, а не заменяют существующие. Ссылка на событие
orgeo из таблицы пишется в поле orgeo (номер или псевдоним), не в reg/link;
старые ссылки orgeo в reg/link переносит sync_calendar.py (и migrate_orgeo.py).
Если у записи есть событие orgeo (поле orgeo или ссылка в reg), ссылка таблицы
на список событий (orgeo.ru/event/organizer/…, …/index/…) в reg не добавляется —
событие вписывает sync_calendar.py.

Только стандартная библиотека Python (XLSX читается через zipfile + ElementTree).
"""

import argparse
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import posixpath
import zipfile
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import fill_bulletins as FB                                   # noqa: E402  разбор записей
from collections import Counter                               # noqa: E402
from fill_ogps import toks                                    # noqa: E402  значимые слова (как в sync_calendar)
from sync_calendar import (Ignored, commented_fields, fix_links, locked_fields, norm_fmt, rogaine_fmt,  # noqa: E402
                           patch_record, same, same_event, url_key, clean_redundant_link_value, start_owners, infer_open_band_owner,
                           orgeo_refs_value, orgeo_value, parse_value, record_orgeo_refs, take_orgeo_links)  # удалённые записи, «// !», формат, ссылки, orgeo

SHEET_URL = ("https://docs.google.com/spreadsheets/d/"
             "1D0_ybH3A0TBZaC4sjPHkkthQrTiwUdudkz1VES1Ai7Y/edit?gid=257262853")
XLSX_EXPORT = "https://docs.google.com/spreadsheets/d/{id}/export?format=xlsx&gid={gid}"
SHEET_YEAR = 2026       # таблица — календарь этого года
HEADER_ROWS = 2
SKIP_OWNERS = {"MLKHT"}          # записи из других импортов не трогаем

FIELD_ORDER = ["id", "date", "name", "place", "type", "fmt",
               "coord", "link", "orgeo", "reg", "res", "owner", "start"]
SHEET_FIELDS = ["name", "place", "type", "fmt", "coord", "link", "orgeo", "reg", "owner", "start"]

UA = "Mozilla/5.0 (o-maps import_calendar_msk)"


# --------------------------------------------------------------------------
# Загрузка и разбор таблицы
# --------------------------------------------------------------------------

def sheet_ids(url):
    m = re.search(r"/spreadsheets/d/([A-Za-z0-9_-]+)", url)
    if not m:
        sys.exit(f"Не удалось извлечь ID таблицы из {url}")
    gid = re.search(r"[#?&]gid=(\d+)", url)
    return m.group(1), gid.group(1) if gid else "0"


def download_xlsx(url):
    sid, gid = sheet_ids(url)
    req = urllib.request.Request(XLSX_EXPORT.format(id=sid, gid=gid),
                                 headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


# --- минимальный читатель XLSX -------------------------------------------

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "p": "http://schemas.openxmlformats.org/package/2006/relationships"}
R_ID = "{%s}id" % NS["r"]


class Cell:
    __slots__ = ("row", "column", "value", "link")

    def __init__(self, row, column, value, link=None):
        self.row, self.column, self.value, self.link = row, column, value, link


def _rels(z, part):
    d, f = posixpath.split(part)
    path = posixpath.join(d, "_rels", f + ".rels")
    if path not in z.namelist():
        return {}
    out = {}
    for rel in ET.fromstring(z.read(path)).findall("p:Relationship", NS):
        t = rel.get("Target", "")
        if rel.get("TargetMode") != "External" and not t.startswith("/"):
            t = posixpath.normpath(posixpath.join(d, t))
        out[rel.get("Id")] = t.lstrip("/") if rel.get("TargetMode") != "External" else t
    return out


def _text(el):
    """Текст <si>/<is> с учётом rich-text фрагментов (<r><t>), без фонетики."""
    if el is None:
        return ""
    parts = [t.text or "" for t in el.findall("m:t", NS)]
    parts += [t.text or "" for t in el.findall("m:r/m:t", NS)]
    return "".join(parts)


def _col_row(ref):
    m = re.match(r"([A-Z]+)(\d+)$", ref)
    col = 0
    for ch in m.group(1):
        col = col * 26 + ord(ch) - 64
    return col, int(m.group(2))


def read_xlsx_first_sheet(data):
    """-> [[Cell, ...] по строкам] для первого листа книги."""
    z = zipfile.ZipFile(io.BytesIO(data))
    wb_part = "xl/workbook.xml"
    wb = ET.fromstring(z.read(wb_part))
    first = wb.find("m:sheets/m:sheet", NS)
    sheet_part = _rels(z, wb_part)[first.get(R_ID)]

    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        sst = ET.fromstring(z.read("xl/sharedStrings.xml"))
        shared = [_text(si) for si in sst.findall("m:si", NS)]

    ws = ET.fromstring(z.read(sheet_part))
    rels = _rels(z, sheet_part)
    links = {}
    for h in ws.findall("m:hyperlinks/m:hyperlink", NS):
        target = rels.get(h.get(R_ID)) if h.get(R_ID) else None
        if target:
            ref = h.get("ref").split(":")[0]
            links[ref] = target

    rows = []
    for row in ws.findall("m:sheetData/m:row", NS):
        cells = []
        for c in row.findall("m:c", NS):
            ref = c.get("r")
            col, rn = _col_row(ref)
            t = c.get("t")
            v = c.find("m:v", NS)
            f = c.find("m:f", NS)
            if t == "s" and v is not None:
                val = shared[int(v.text)]
            elif t == "inlineStr":
                val = _text(c.find("m:is", NS))
            elif t in ("str", "e"):
                val = v.text if v is not None else None
            elif t == "b":
                val = v is not None and v.text == "1"
            elif v is not None and v.text is not None:
                val = float(v.text)
                if val.is_integer():
                    val = int(val)
            else:
                val = None
            link = links.get(ref)
            if link is None and f is not None and f.text:
                m = re.match(r'\s*HYPERLINK\(\s*"([^"]*)"', f.text, re.I)
                if m:
                    link = m.group(1)
            cells.append(Cell(rn, col, val, link))
        rows.append(cells)
    return rows


HYPERLINK_RE = re.compile(r'^=HYPERLINK\(\s*"([^"]*)"', re.I)


def url_value(cell):
    """Аналог Utils.getUrlValue: ссылка ячейки или сам текст, если это URL; иначе None."""
    if cell.link:
        return cell.link.strip()
    v = cell.value
    if isinstance(v, str):
        m = HYPERLINK_RE.match(v)
        if m:
            return m.group(1).strip()
        v = v.strip()
        if re.match(r"^https?://\S+$", v):
            return v
    return None


def is_empty(v):
    return v is None or (isinstance(v, str) and not v.strip())


def text_value(v):
    if isinstance(v, str):
        m = re.match(r'^=HYPERLINK\(\s*"[^"]*"\s*[,;]\s*"([^"]*)"', v, re.I)
        return (m.group(1) if m else v).strip()
    return str(v).strip()


def parse_date(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        # серийный номер даты Excel
        return (date(1899, 12, 30) + timedelta(days=int(v))).isoformat()
    if isinstance(v, datetime):
        return v.date().isoformat()
    if isinstance(v, date):
        return v.isoformat()
    s = str(v).strip()
    try:
        return datetime.strptime(s, "%d.%m.%Y").date().isoformat()
    except ValueError:
        return None


def parse_lat_lon(s):
    nums = re.findall(r"-?\d+(?:[.,]\d+)?", s.replace(", ", " ").replace(";", " "))
    nums = [float(x.replace(",", ".")) for x in nums]
    return nums[:2] if len(nums) >= 2 else None


def process_link(ev, url):
    if url is None:
        return
    links = ev.get("link")
    links = [] if links is None else (list(links) if isinstance(links, list) else [links])
    if not any(url_key(x) == url_key(url) for x in links):
        links.append(url)
    ev["link"] = links[0] if len(links) == 1 else links
    if ev.get("owner") is None:
        if "mosorient.ru" in url:
            ev["owner"] = "FSO_MSK"
        elif "orienteering.moscow" in url or "moscow_orienteering" in url:
            ev["owner"] = "CLEVER_MSK"
        elif "mosmeridian" in url:
            ev["owner"] = "SYTV_N"
        elif "sportident.ru/mk" in url:
            ev["start"] = "MSK_COMPASS"


def process_format(ev, s):
    ev["fmt"] = norm_fmt(s)       # «кросс-эстафета 3 чел.» -> «кросс-эстафета 3х», как принято в календаре
    if "ЛГ" in s:
        ev["type"] = "SKI"
    elif "рогейн" in s.lower():
        ev["type"] = "ROGAINE"
        ev["fmt"] = rogaine_fmt(s) or ev["fmt"]     # у рогейнов — только часы: «рогейн 2 часа» -> «2»
    elif "велокросс" in s:
        ev["type"] = "VELO"
    else:
        ev["type"] = "ORIENT"


def parse_sheet(xlsx):
    events = []
    for row in read_xlsx_first_sheet(xlsx):
        if not row or row[0].row <= HEADER_ROWS:
            continue
        cells = {c.column: c for c in row}
        if all(is_empty(c.value) for c in row):
            continue
        ev, skip = {}, False
        for col in sorted(cells):
            cell = cells[col]
            v = cell.value
            if is_empty(v):
                continue
            s = text_value(v)
            if col == 1:
                d = parse_date(v)
                if d is None:
                    print(f"  ! строка {cell.row}: не распознана дата «{s}»", file=sys.stderr)
                    skip = True
                else:
                    ev["date"] = d
            elif col == 3:
                ev["name"] = s
                if ev.get("owner") is None and "первенство о-кунцево" in s.lower():
                    ev["owner"] = "O_KUNTSEVO"
                if not isinstance(v, str):
                    skip = True
            elif col == 4:
                process_format(ev, s)
            elif col == 5:
                ev["place"] = s
            elif col == 7:
                c = parse_lat_lon(s)
                if c:
                    ev["coord"] = c
            elif col in (8, 9, 10):
                process_link(ev, url_value(cell))
            elif col == 11:
                u = url_value(cell)
                if u:
                    ev["reg"] = u
            if skip:
                break
        if skip or "date" not in ev:
            continue
        ev["_row"] = row[0].row
        take_orgeo_links(ev)            # событие orgeo из ссылок -> поле orgeo
        events.append(ev)
    return events


# --------------------------------------------------------------------------
# Разбор JS-файла (без изменения форматирования нетронутых записей)
# --------------------------------------------------------------------------

def scan_string(s, i):
    """s[i] — кавычка; вернуть индекс за закрывающей кавычкой."""
    q = s[i]
    i += 1
    while i < len(s):
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c == q:
            return i + 1
        i += 1
    raise ValueError("незакрытая строка")


def find_array(text):
    m = re.search(r"\b(?:let|var|const)\s+\w+\s*=\s*\[", text)
    if not m:
        raise ValueError("не найден массив вида `let name = [`")
    start = m.end() - 1
    depth, i = 0, start
    while i < len(text):
        c = text[i]
        if c in "'\"`":
            i = scan_string(text, i)
            continue
        if c in "[{":
            depth += 1
        elif c in "]}":
            depth -= 1
            if depth == 0:
                return start, i
        i += 1
    raise ValueError("массив не закрыт")


def split_records(text, a0, a1):
    """[(start, end_exclusive)] для объектов верхнего уровня массива."""
    spans, depth, i, st = [], 0, a0 + 1, None
    while i < a1:
        c = text[i]
        if c in "'\"`":
            i = scan_string(text, i)
            continue
        if c == "/" and text[i:i + 2] == "//":
            i = text.find("\n", i)
            i = a1 if i < 0 else i
            continue
        if c == "/" and text[i:i + 2] == "/*":
            i = text.find("*/", i) + 2
            continue
        if c in "[{":
            if depth == 0 and c == "{":
                st = i
            depth += 1
        elif c in "]}":
            depth -= 1
            if depth == 0 and st is not None:
                spans.append((st, i + 1))
                st = None
        i += 1
    return spans


def parse_fields(block):
    """'{ k: v, ... }' -> [(key, raw_value)] с сохранением порядка; комментарии
    (в том числе «// !» — фиксация поля) пропускаются (разбор fill_bulletins.py)."""
    return [(f["key"], block[f["vstart"]:f["vend"]]) for f in FB.parse_fields(block, 0, len(block) - 1)]


def clean_redundant_links_text(text, nl, years=None, since=None, starts_path=None):
    """Определить Open Band, добавить owner и очистить ссылки организаторов."""
    owners_of_start = start_owners(starts_path) if starts_path and os.path.isfile(starts_path) else {}
    a0, a1 = find_array(text)
    edits = []
    owners_added = links_removed = 0
    for st, en in split_records(text, a0, a1):
        parsed = FB.parse_fields(text, st, en - 1)
        values = {f["key"]: text[f["vstart"]:f["vend"]] for f in parsed}
        owner_values = js_strings(values.get("owner", ""))
        owner = owner_values[0] if len(owner_values) == 1 else owner_values
        start_value = js_strings(values.get("start", ""))
        start_code = start_value[0] if len(start_value) == 1 else start_value
        name = js_unquote(values.get("name", "")) or ""
        date_value = js_unquote(values.get("date", "")) or ""
        if not date_value:
            match = re.search(r"\d{4}-\d{2}-\d{2}", values.get("date", ""))
            date_value = match.group(0) if match else ""
        if years and (not date_value or int(date_value[:4]) not in years):
            continue
        if since and (not date_value or date_value < since):
            continue

        # Проверяем все строковые поля: owner должен быть добавлен до удаления
        # ссылок, в том числе когда единственным признаком является сама ссылка.
        all_strings = []
        for raw in values.values():
            all_strings.extend(js_strings(raw))
        inferred_owner, inferred = infer_open_band_owner(owner, name, all_strings)

        lock = locked_fields(text, (st, en - 1), parsed)
        changes = {}
        if inferred and "*" not in lock and "owner" not in lock:
            changes["owner"] = js_value("owner", inferred_owner, nl, "        ")
            owners_added += 1

        if "link" in values and "*" not in lock and "link" not in lock:
            old_links = js_strings(values["link"])
            new_value, changed = clean_redundant_link_value(
                inferred_owner, old_links, start_code, name, owners_of_start)
            if changed:
                remaining = [] if new_value is None else (new_value if isinstance(new_value, list) else [new_value])
                links_removed += max(1, len(old_links) - len(remaining))
                raw = None if new_value is None else js_value("link", new_value, nl, "        ")
                changes["link"] = raw

        if changes:
            block = text[st:en]
            edits.append((st, en, patch_record(block, changes, FIELD_ORDER, nl)))

    for st, en, block in sorted(edits, key=lambda x: x[0], reverse=True):
        text = text[:st] + block + text[en:]
    return text, owners_added, links_removed


def js_unquote(raw):
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] in "'\"" and raw[-1] == raw[0]:
        return re.sub(r"\\(.)", r"\1", raw[1:-1])
    return None


def js_strings(raw):
    """Строковое значение или строки из JS-массива ссылок."""
    if not raw:
        return []
    value = js_unquote(raw)
    if value is not None:
        return [value]
    out = []
    i = 0
    while i < len(raw):
        if raw[i] in "'\"":
            try:
                j = scan_string(raw, i)
            except ValueError:
                break
            out.append(re.sub(r"\\(.)", r"\1", raw[i + 1:j - 1]))
            i = j
        else:
            i += 1
    return out


def merge_url_values(old_raw, new_values):
    """Объединить новые ссылки с существующими, не удаляя старые."""
    old_links = js_strings(old_raw)
    new_links = new_values if isinstance(new_values, list) else [new_values]
    merged = list(old_links)
    known = {url_key(x) for x in merged}
    for url in new_links:
        key = url_key(url)
        if key not in known:
            merged.append(url)
            known.add(key)
    if merged == old_links:
        return None
    # Существующую строку не превращаем в массив без необходимости;
    # если ссылок несколько, сохраняем их все в массиве.
    return merged[0] if len(merged) == 1 and not (old_raw or "").strip().startswith("[") else merged


def merge_link_values(old_raw, new_values):
    """Объединить информационные ссылки таблицы с существующим link."""
    return merge_url_values(old_raw, new_values)


def js_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def js_num(x):
    return repr(round(float(x), 6)).rstrip("0").rstrip(".") if "." in repr(x) else repr(x)


def js_value(key, val, nl, ind):
    val = fix_links(val)         # http://orgeo.ru -> https://orgeo.ru
    if key == "id":
        return "'" + val + "'"
    if key == "coord":
        return "[" + ", ".join(js_num(v) for v in val) + "]"     # в строку: [55.371487, 38.812763]
    if key == "orgeo":          # номер — числом, псевдоним — строкой
        one = lambda v: str(v) if isinstance(v, int) else js_str(str(v))     # noqa: E731
        return "[" + ", ".join(one(v) for v in val) + "]" if isinstance(val, list) else one(val)
    if isinstance(val, list):
        return "[" + ", ".join(js_str(v) for v in val) + "]"
    return js_str(val)


def render_record(fields, nl, base="    "):
    """fields: [(key, raw_js_value)]"""
    ind = base + "    "
    lines = [ind + k + ": " + v for k, v in fields]
    return "{" + nl + ("," + nl).join(lines) + nl + base + "}"


def coord_of(raw):
    nums = re.findall(r"-?\d+(?:\.\d+)?", raw or "")
    return [float(x) for x in nums] if len(nums) == 2 else None


def read_text(path):
    data = open(path, "rb").read()
    for enc in ("utf-8-sig", "cp1251"):
        try:
            text = data.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    bom = data.startswith(b"\xef\xbb\xbf")
    enc = "utf-8" if enc == "utf-8-sig" else enc
    nl = "\r\n" if b"\r\n" in data else "\n"
    return text, enc, bom, nl


def node_check(text):
    """Синтаксическая проверка через node (если установлен)."""
    node = shutil.which("node")
    if not node:
        return True
    a0, a1 = find_array(text)
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write("const a = " + text[a0:a1 + 1] + ";\n"
                "if (!Array.isArray(a)) throw new Error('not array');\n"
                "console.log(a.length);\n")
        tmp = f.name
    try:
        r = subprocess.run([node, tmp], capture_output=True, text=True, encoding="utf-8")
    finally:
        os.unlink(tmp)
    if r.returncode != 0:
        print("ОШИБКА node:\n" + r.stderr, file=sys.stderr)
        return False
    return True


# --------------------------------------------------------------------------
# Основная логика
# --------------------------------------------------------------------------

ORGEO_LIST = re.compile(r"orgeo\.ru/(?:event/(?:organizer|index|archive)\b|u\d+|\?|$)", re.I)
ORGEO_EVENT = re.compile(r"orgeo\.ru/event/(?:info/)?(?!organizer\b|index\b|archive\b)[\w-]+/?$", re.I)


def keep_reg(old_raw, new, has_orgeo=False):
    """True — не добавлять ссылку на список, если у записи уже есть событие Orgeo
    (поле orgeo — has_orgeo — или страница события в reg)."""
    old = js_strings(old_raw)
    has = has_orgeo or any(ORGEO_EVENT.search(u.strip()) for u in old)
    return bool(has and any(ORGEO_LIST.search(u or "") for u in (new if isinstance(new, list) else [new])))


def parse_years(values):
    out = set()
    for v in values:
        m = re.fullmatch(r"(\d{4})(?:-(\d{4}))?", v.strip())
        if not m:
            raise ValueError(v)
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        out.update(range(min(a, b), max(a, b) + 1))
    return out


def resolve_js(src, year):
    name = f"calendar-msk-{year}.js"
    for d in (src, os.path.join(src, "js")):
        if os.path.isfile(os.path.join(d, name)):
            return os.path.join(d, name)
    sys.exit(f"Нет файла {name} в {src} (запускайте из корня сайта или укажите --src)")


class Tee:
    """stdout, который пишет и в консоль, и в файл (для --out)."""

    def __init__(self, stream, path):
        self.stream, self.file = stream, open(path, "w", encoding="utf-8", newline="\n")

    def write(self, s):
        self.stream.write(s)
        self.file.write(s)

    def flush(self):
        self.stream.flush()
        self.file.flush()


def find_match(ev, records, taken):
    cands = [r for r in records
             if r["date"] == ev["date"] and r["owner"] not in SKIP_OWNERS
             and id(r) not in taken]
    norm = lambda s: re.sub(r"\s+", " ", s).strip().lower() if s else s
    name, place = norm(ev.get("name")), norm(ev.get("place"))
    for test in (lambda r: norm(r["name"]) == name and norm(r["place"]) == place,
                 lambda r: norm(r["name"]) == name,
                 lambda r: place is not None and norm(r["place"]) == place):
        hit = [r for r in cands if test(r)]
        if hit:
            return hit[0]
    return None


def main():
    ap = argparse.ArgumentParser(description=f"Импорт сводного календаря Москвы в calendar-msk-{SHEET_YEAR}.js "
                                             "(ключи — в шапке файла)")
    ap.add_argument("--src", default="js", help="каталог с calendar-msk-YYYY.js или корень сайта (по умолч. js)")
    ap.add_argument("--year", action="append", default=[], metavar="Y",
                    help="только старты года Y (YYYY или YYYY-YYYY; можно несколько раз)")
    ap.add_argument("--fresh", nargs="?", type=int, const=7, metavar="N",
                    help="только старты не раньше сегодня минус N дней (по умолч. 7)")
    ap.add_argument("-n", "--dry-run", "--dry", dest="dry", action="store_true",
                    help="ничего не записывать, только показать")
    ap.add_argument("--sheet", default=SHEET_URL, help="URL Google-таблицы (с gid)")
    ap.add_argument("--xlsx", help="взять таблицу из локального XLSX-файла")
    ap.add_argument("--out", nargs="?", const="import_calendar_msk_out.txt", metavar="FILE",
                    help="дублировать отчёт в файл (по умолч. import_calendar_msk_out.txt)")
    args = ap.parse_args()
    if args.out:
        sys.stdout = Tee(sys.stdout, args.out)
    try:
        years = parse_years(args.year)
    except ValueError as ex:
        ap.error(f"--year: ожидается YYYY или YYYY-YYYY, получено {ex}")
    if args.fresh is not None and args.fresh < 0:
        ap.error("--fresh: число дней не может быть отрицательным")
    since = (date.today() - timedelta(days=args.fresh)).isoformat() if args.fresh is not None else None
    js_path = resolve_js(args.src, SHEET_YEAR)

    xlsx = open(args.xlsx, "rb").read() if args.xlsx else download_xlsx(args.sheet)
    sheet = parse_sheet(xlsx)
    if not sheet:
        sys.exit("В таблице не найдено ни одной записи — формат изменился?")
    sheet = [ev for ev in sheet if (not years or int(ev["date"][:4]) in years)
             and (not since or ev["date"] >= since)]

    text, enc, bom, nl = read_text(js_path)
    starts_path = os.path.join(os.path.dirname(js_path), "starts.js")
    text, open_band_owners_added, redundant_links_removed = clean_redundant_links_text(
        text, nl, years, since, starts_path)
    a0, a1 = find_array(text)
    records = []
    for st, en in split_records(text, a0, a1):
        f = parse_fields(text[st:en])
        d = dict(f)
        dt = js_unquote(d.get("date", "")) or \
            (re.findall(r"\d{4}-\d{2}-\d{2}", d.get("date", "")) or [""])[0]
        records.append({"span": (st, en), "fields": f, "date": dt,
                        "lock": locked_fields(text, (st, en - 1), FB.parse_fields(text, st, en - 1)),
                        "rejected": commented_fields(text, (st, en - 1)),
                        "id": js_unquote(d.get("id", "")) or "",
                        "name": js_unquote(d.get("name", "")),
                        "place": js_unquote(d.get("place", "")),
                        "orgeo": parse_value(d["orgeo"]) if "orgeo" in d else None,
                        "reg": js_strings(d.get("reg", "")),
                        "link": js_strings(d.get("link", "")),
                        "owner": js_unquote(d.get("owner", "")) or ""})

    prefixes = [re.match(r"([A-Z]+)_\d{8}_\d+$", r["id"]) for r in records]
    prefixes = [m.group(1) for m in prefixes if m]
    prefix = max(set(prefixes), key=prefixes.count) if prefixes else "MSK"
    used_ids = {r["id"] for r in records}

    taken = set()
    replacements, inserts = [], []
    n_new = n_upd = n_ign = 0
    ignored = [dict(r, owner=r.get("owner", ""), name=r.get("name"), place=r.get("place"))
               for r in Ignored().add_text(text).recs]
    ind = "        "

    # сопоставление в два прохода: сначала точное (дата + название/место) для всех строк, потом для
    # оставшихся — тот же старт под другим названием среди ещё свободных записей той же даты
    # (например, запись создана sync_calendar.py из orgeo): то же событие orgeo или общие слова
    matches, loose = {}, set()
    for i, ev in enumerate(sheet):
        m = find_match(ev, records, taken)
        if m:
            taken.add(id(m))
            matches[i] = m
    df = Counter(t for r in records for t in toks((r["name"] or "") + " " + (r["place"] or "")))
    common = frozenset(t for t, n in df.items() if n > max(3, len(records) // 30))    # частые слова файла
    rest = {}
    for i, ev in enumerate(sheet):
        if i not in matches:
            rest[ev["date"]] = rest.get(ev["date"], 0) + 1
    for i, ev in enumerate(sheet):
        if i in matches:
            continue
        cands = [r for r in records if r["date"] == ev["date"] and r["owner"] not in SKIP_OWNERS
                 and id(r) not in taken]
        m = same_event(ev.get("name"), ev.get("place"), ev.get("reg"), cands, alone=rest[ev["date"]] == 1,
                       common=common, orgeo=ev.get("orgeo"))
        if m:
            taken.add(id(m))
            matches[i] = m
            loose.add(i)

    for i, ev in enumerate(sheet):
        match = matches.get(i)
        if not match and find_match(ev, ignored, set()):
            n_ign += 1                      # запись закомментирована — старт не нужен
            print(f"- {ev['date']} {ev.get('name', '')} (запись закомментирована)")
            continue
        if match:
            old_vals = dict(match["fields"])
            upd = {}
            for k in SHEET_FIELDS:
                v = ev.get(k)
                if v is None or k in match["lock"] or "*" in match["lock"]:
                    continue                # поле зафиксировано комментарием «// !»
                if any(same(k, v, x) for x in match["rejected"].get(k, [])):
                    continue                # это значение закомментировано в записи — отвергнуто вручную
                if k == "orgeo":         # события дописываются к уже записанным
                    old = orgeo_refs_value(match["orgeo"])
                    value = orgeo_value([str(x) for x in old] + [str(x) for x in orgeo_refs_value(v)])
                    if not same("orgeo", match["orgeo"], value):
                        upd[k] = js_value(k, value, nl, ind)
                    continue
                if k in ("link", "reg"):
                    old = old_vals.get(k)
                    if k == "reg" and keep_reg(old, v, bool(record_orgeo_refs(match) or ev.get("orgeo"))):
                        continue
                    value = merge_url_values(old, v)
                    if value is not None:
                        upd[k] = js_value(k, value, nl, ind)
                    continue
                raw = js_value(k, v, nl, ind)
                if k in old_vals:
                    old = old_vals[k]
                    is_same = (coord_of(old) == [round(x, 6) for x in v]) if k == "coord" \
                        else js_unquote(old) == v
                    if not is_same:
                        upd[k] = raw
                else:
                    upd[k] = raw
            if upd:
                st, en = match["span"]
                # правка на месте: комментарии и порядок полей записи сохраняются
                replacements.append((st, en, patch_record(text[st:en], upd, FIELD_ORDER, nl)))
                n_upd += 1
            continue

        ymd = ev["date"].replace("-", "")
        k = 1
        while f"{prefix}_{ymd}_{k}" in used_ids:
            k += 1
        ev["id"] = f"{prefix}_{ymd}_{k}"
        used_ids.add(ev["id"])
        fields = [(key, js_value(key, ev[key], nl, ind))
                  for key in FIELD_ORDER if ev.get(key) is not None]
        block = render_record(fields, nl)

        after = None
        for r in records:
            if r["date"] and r["date"] <= ev["date"]:
                after = r
        if after is not None:
            inserts.append((after["span"][1], "," + nl + "    " + block, ev["date"], ev["_row"]))
        else:
            pos = records[0]["span"][0] if records else a0 + 1
            txt = block + "," + nl + "    " if records else "," + nl + "    " + block
            inserts.append((pos, txt, ev["date"], ev["_row"]))
        n_new += 1

    stats = (f"Прочитано из таблицы: {len(sheet)}, "
             f"создано: {n_new}, обновлено: {n_upd}"
             + (f", пропущено (запись закомментирована): {n_ign}" if n_ign else "")
             + (f", добавлен owner OPEN_BAND: {open_band_owners_added}" if open_band_owners_added else "")
             + (f", удалено ссылок из link: {redundant_links_removed}" if redundant_links_removed else ""))
    if not (n_new or n_upd or open_band_owners_added or redundant_links_removed):
        print(stats)
        return

    # правки применяем по порядку позиций; вставки в одну позицию — по дате и строке таблицы
    edits = [(st, en, t, "", 0) for st, en, t in replacements]
    edits += [(p, p, t, d, rw) for p, t, d, rw in inserts]
    edits.sort(key=lambda e: (e[0], e[1] != e[0], e[3], e[4]))
    if not records:  # пустой массив: убрать первую запятую, закрыть переводом строки
        edits[0] = (edits[0][0], edits[0][1], edits[0][2][1:]) + edits[0][3:]
        edits[-1] = (edits[-1][0], edits[-1][1], edits[-1][2] + nl) + edits[-1][3:]
    out, cur = [], 0
    for st, en, t, _, _ in edits:
        out.append(text[cur:st])
        out.append(t)
        cur = max(cur, en)
    out.append(text[cur:])
    new_text = "".join(out)
    new_text, newly_added, newly_removed = clean_redundant_links_text(
        new_text, nl, years, since, starts_path)
    open_band_owners_added += newly_added
    redundant_links_removed += newly_removed
    stats = (f"Прочитано из таблицы: {len(sheet)}, "
             f"создано: {n_new}, обновлено: {n_upd}"
             + (f", пропущено (запись закомментирована): {n_ign}" if n_ign else "")
             + (f", удалено ссылок из link: {redundant_links_removed}" if redundant_links_removed else ""))

    if not node_check(new_text):
        sys.exit("Изменения НЕ записаны.")

    if args.dry:
        print(stats + " (dry-run: файл не изменён)")
        return

    data = new_text.encode(enc)
    if bom:
        data = b"\xef\xbb\xbf" + data
    with open(js_path, "wb") as f:
        f.write(data)
    print(stats)


if __name__ == "__main__":
    t0 = time.monotonic()
    try:
        main()
    finally:
        print(f"Время исполнения: {time.monotonic() - t0:.1f} с")
