# -*- coding: utf-8 -*-
r"""Комплексная обработка GPX для O-Maps: геометрия, индекс и высотные профили.

Запуск из корня проекта O-Maps (Windows CMD):

  .venv-dem\Scripts\python.exe tools\process_tracks.py

По умолчанию используются JS-файлы, подключённые на tracks.html:
  js/tracks-run.js, js/tracks-ski.js, js/tracks.js

Можно задать другой набор источников (параметр повторяется):
  .venv-dem\Scripts\python.exe tools\process_tracks.py ^
      --data-js js\tracks-ski.js

Результаты:
  dev-data\track-profiles\             полные, форматированные данные и служебные файлы
  data\track-profiles\                 компактные данные для сайта
  js\tracks-index.js                    пространственный индекс карты

В обеих папках структура tracks/ полностью повторяет расположение исходных GPX.
Один GPX соответствует одному JSON независимо от количества сегментов и видов
активности, указанных в JS. Типы активности генератор не читает и не хранит.

Режим --check обновляет manifest.json, главный index.json и js/tracks-index.js
без обращения к DEM. Режим --rebuild-index пересоздаёт только js/tracks-index.js
из сохранённого index.json, не читая GPX и DEM.

Полные dev-данные содержат высотные точки всех непрерывных частей GPX. Публичный JSON
содержит точки профиля только для GPX с одной непрерывной линией. Если линий несколько,
они не соединяются и не интерпретируются как один маршрут: публикуется только общая
статистика рельефа без длины и набора/сброса высоты как характеристик единого маршрута.

Bounding box всех GPX в папке tracks/ рассчитывается при той же проверке геометрии,
что и число сегментов. Из главного dev index.json формируется js/tracks-index.js
в прежнем формате TRACK_BOUNDS_INDEX; отдельный build_tracks_index.py больше не нужен.

GEDTM30 читается как COG через GDAL/Rasterio HTTP Range; глобальный растр целиком
в память не загружается. Используются исходные Float32-значения в метрах без
применения metadata scale=0.1. Вертикальная система — EGM2008 (EPSG:3855).

После каждого GPX атомарно сохраняются dev JSON, public JSON и checkpoint.json.
Главный index.json сохраняется пакетами по 20 файлов, при прерывании и в конце.
Геометрия, прочитанная при предварительной проверке GPX, повторно используется при
расчёте профиля. Повторный запуск пропускает неизменившиеся файлы.

Для экономии времени первая новая генерация может перенести односегментные
профили из старого dem-test/ski-profiles (если они есть и исходные GPX не менялись).
Многосегментные GPX пересчитываются, поскольку старая версия не сохраняла точки
их отдельных сегментов. dem-test после миграции остаётся только архивом экспериментов.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import shutil
import sys
import threading
import time
import xml.etree.ElementTree as ET
from bisect import bisect_left
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

import numpy as np
import rasterio
from pyproj import Geod
from rasterio.warp import transform as transform_coords
from rasterio.windows import Window


GEDTM_URL = (
    "https://s3.opengeohub.org/global/dtm/v1.2/"
    "gedtm_rf_m_30m_s_20060101_20151231_go_epsg.4326.3855_v1.2.tif"
)
DEFAULT_DATA_JS = [
    Path("js/tracks-run.js"),
    Path("js/tracks-ski.js"),
    Path("js/tracks.js"),
]
DEFAULT_PROJECT_ROOT = Path(".")
DEFAULT_DEV_DIR = Path("dev-data/track-profiles")
DEFAULT_PUBLIC_DIR = Path("data/track-profiles")
DEFAULT_LEGACY_DIR = Path("dem-test/ski-profiles")
DEFAULT_TRACKS_INDEX = Path("js/tracks-index.js")
GEOD = Geod(ellps="WGS84")
DEM_NATIVE_RESOLUTION_M = 30.0
DEM_VERTICAL_DATUM = "EGM2008 (EPSG:3855)"
DEV_SCHEMA_VERSION = "o-maps-track-profile-dev-v1"
PUBLIC_SCHEMA_VERSION = "o-maps-track-profile-public-v1"
INDEX_SCHEMA_VERSION = "o-maps-track-profiles-index-v2"
CHECKPOINT_SCHEMA_VERSION = "o-maps-track-profiles-checkpoint-v1"
THRESHOLDS_M = (1.0, 2.0, 3.0, 5.0)
INDEX_SAVE_EVERY = 20


class ProgressBar:
    """Compact terminal progress line with live elapsed time and ETA."""

    def __init__(self, phase, total, width=18, initial_done=0, elapsed_offset=0.0):
        self.phase = phase
        self.total = max(0, int(total))
        self.width = width
        self.started = time.monotonic()
        self.elapsed_offset = max(0.0, float(elapsed_offset or 0.0))
        self.interactive = bool(getattr(sys.stdout, "isatty", lambda: False)())
        self.last_line_width = 0
        self.last_reported = -1
        self.report_step = max(1, math.ceil(self.total / 20)) if self.total else 1
        self.done = min(max(0, int(initial_done)), self.total)
        self.last_done = self.done
        self.last_tick = self.started
        self.run_done = 0
        self.recent_item_seconds = deque(maxlen=20)
        self.current = ""
        self.lock = threading.Lock()
        self.stop_event = threading.Event()
        self.refresh_thread = None

    @staticmethod
    def format_duration(seconds):
        if seconds is None:
            return "--:--"
        seconds = max(0, int(round(seconds)))
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        if hours:
            return f"{hours}:{minutes:02d}:{seconds:02d}"
        return f"{minutes:02d}:{seconds:02d}"

    @staticmethod
    def shorten(value, limit):
        value = str(value or "")
        if len(value) <= limit:
            return value
        if limit <= 3:
            return value[:limit]
        return "..." + value[-(limit - 3):]

    def render(self):
        done = min(max(0, int(self.done)), self.total)
        fraction = (done / self.total) if self.total else 1.0
        session_elapsed = time.monotonic() - self.started
        elapsed = self.elapsed_offset + session_elapsed
        remaining_items = self.total - done
        if self.recent_item_seconds and remaining_items > 0:
            average_item_seconds = sum(self.recent_item_seconds) / len(self.recent_item_seconds)
            current_item_elapsed = max(0.0, time.monotonic() - self.last_tick)
            remaining_current = max(0.0, average_item_seconds - current_item_elapsed)
            remaining = remaining_current + average_item_seconds * max(0, remaining_items - 1)
        elif self.run_done > 0 and remaining_items > 0:
            remaining = (session_elapsed / self.run_done) * remaining_items
        else:
            remaining = None
        eta = self.format_duration(remaining)
        elapsed_text = self.format_duration(elapsed)
        columns = max(60, shutil.get_terminal_size((100, 20)).columns)
        bar_width = min(self.width, max(8, columns // 8))
        filled = int(round(bar_width * fraction))
        bar = "#" * filled + "-" * (bar_width - filled)
        prefix = (
            f"{self.phase} [{bar}] {fraction * 100:5.1f}% "
            f"{done}/{self.total} | прошло {elapsed_text} "
            f"| ETA ~{eta} | "
        )
        current_limit = max(8, columns - len(prefix))
        line = prefix + self.shorten(self.current, current_limit)
        if len(line) > columns:
            line = line[:columns]
        return line

    def _write_interactive_line(self):
        line = self.render()
        padding = " " * max(0, self.last_line_width - len(line))
        sys.stdout.write("\r" + line + padding)
        sys.stdout.flush()
        self.last_line_width = len(line)

    def _refresh_loop(self):
        while not self.stop_event.wait(1.0):
            with self.lock:
                self._write_interactive_line()

    def update(self, done, current=""):
        done = min(max(0, int(done)), self.total)
        with self.lock:
            now = time.monotonic()
            if done > self.last_done:
                elapsed_batch = now - self.last_tick
                completed_batch = done - self.last_done
                self.recent_item_seconds.append(elapsed_batch / completed_batch)
                self.last_done = done
                self.last_tick = now
                self.run_done += completed_batch
            self.done = done
            self.current = str(current or "")

            if self.interactive:
                self._write_interactive_line()
                if self.refresh_thread is None:
                    self.refresh_thread = threading.Thread(target=self._refresh_loop, daemon=True)
                    self.refresh_thread.start()
                return

            line = self.render()
            if (
                self.last_reported < 0
                or done >= self.total
                or done - self.last_reported >= self.report_step
            ):
                print(line)
                self.last_reported = done

    def finish(self):
        self.stop_event.set()
        if self.refresh_thread is not None:
            self.refresh_thread.join()
        if self.interactive and self.last_line_width:
            with self.lock:
                sys.stdout.write("\n")
                sys.stdout.flush()
                self.last_line_width = 0



def now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def add_timing(timings, key, started):
    if timings is not None:
        timings[key] = timings.get(key, 0.0) + (time.perf_counter() - started)


def js_string(text: str, pos: int):
    """Read one single- or double-quoted JavaScript string."""
    while pos < len(text) and text[pos].isspace():
        pos += 1
    if pos >= len(text) or text[pos] not in ("'", '"'):
        raise ValueError("Ожидалась строка JavaScript")
    quote = text[pos]
    pos += 1
    out = []
    while pos < len(text):
        ch = text[pos]
        if ch == quote:
            return "".join(out), pos + 1
        if ch == "\\" and pos + 1 < len(text):
            nxt = text[pos + 1]
            simple = {"n": "\n", "r": "\r", "t": "\t", "b": "\b", "f": "\f", "v": "\v", "0": "\0"}
            if nxt in simple:
                out.append(simple[nxt]); pos += 2; continue
            if nxt in ("'", '"', "\\", "/"):
                out.append(nxt); pos += 2; continue
            if nxt == "u" and pos + 5 < len(text):
                try:
                    out.append(chr(int(text[pos + 2:pos + 6], 16))); pos += 6; continue
                except ValueError:
                    pass
            if nxt == "x" and pos + 3 < len(text):
                try:
                    out.append(chr(int(text[pos + 2:pos + 4], 16))); pos += 4; continue
                except ValueError:
                    pass
            out.append(nxt); pos += 2; continue
        out.append(ch); pos += 1
    raise ValueError("Незакрытая строка JavaScript")


def js_comment_mask(source: str):
    """Replace JS comments with spaces while preserving offsets and string literals."""
    chars = list(source)
    i = 0
    while i < len(source):
        if source[i] in ("'", '"', '`'):
            quote = source[i]
            i += 1
            escaped = False
            while i < len(source):
                ch = source[i]
                if escaped:
                    escaped = False
                elif ch == "\\":
                    escaped = True
                elif ch == quote:
                    i += 1
                    break
                i += 1
            continue
        if source.startswith("//", i):
            end = source.find("\n", i + 2)
            if end < 0:
                end = len(source)
            for j in range(i, end):
                chars[j] = " "
            i = end
            continue
        if source.startswith("/*", i):
            end = source.find("*/", i + 2)
            end = len(source) if end < 0 else end + 2
            for j in range(i, end):
                if chars[j] != "\n":
                    chars[j] = " "
            i = end
            continue
        i += 1
    return "".join(chars)


def js_property_string(block: str, key: str):
    mask = js_comment_mask(block)
    match = re.search(r"(?m)(?:^|[,{]|\n)\s*" + re.escape(key) + r"\s*:\s*", mask)
    if not match:
        return None
    try:
        value, _ = js_string(block, match.end())
        return value
    except ValueError:
        return None


def js_property_number(block: str, key: str):
    mask = js_comment_mask(block)
    match = re.search(
        r"(?m)(?:^|[,{]|\n)\s*" + re.escape(key) + r"\s*:\s*(-?\d+(?:\.\d+)?)\b",
        mask,
    )
    return float(match.group(1)) if match else None


def _skip_js_string_or_comment(source, i):
    """Return the first character after a JS string or comment, or i if none."""
    if i >= len(source):
        return i
    if source[i] in ("'", '"', '`'):
        quote = source[i]
        i += 1
        escaped = False
        while i < len(source):
            ch = source[i]
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                return i + 1
            i += 1
        return i
    if source.startswith("//", i):
        end = source.find("\n", i + 2)
        return len(source) if end < 0 else end + 1
    if source.startswith("/*", i):
        end = source.find("*/", i + 2)
        return len(source) if end < 0 else end + 2
    return i


def extract_array_records(source: str, array_start: int):
    """Extract top-level object literals from a JS array, ignoring comments/strings."""
    records = []
    i = array_start + 1
    brace_depth = 0
    nested_square = 0
    object_start = None
    while i < len(source):
        skipped = _skip_js_string_or_comment(source, i)
        if skipped != i:
            i = skipped
            continue
        ch = source[i]
        if ch == "{":
            if brace_depth == 0 and nested_square == 0:
                object_start = i
            brace_depth += 1
        elif ch == "}":
            brace_depth -= 1
            if brace_depth == 0 and object_start is not None:
                records.append(source[object_start:i + 1])
                object_start = None
        elif brace_depth == 0 and ch == "[":
            nested_square += 1
        elif brace_depth == 0 and ch == "]":
            if nested_square:
                nested_square -= 1
            else:
                return records, i + 1
        i += 1
    raise ValueError("Не найдена закрывающая скобка массива JavaScript")


def find_js_array_declarations(source: str):
    """Find top-level-style let/const/var declarations assigned an array."""
    declarations = []
    i = 0
    while i < len(source):
        skipped = _skip_js_string_or_comment(source, i)
        if skipped != i:
            i = skipped
            continue
        if source[i].isalpha() or source[i] in "_$":
            start = i
            i += 1
            while i < len(source) and (source[i].isalnum() or source[i] in "_$"):
                i += 1
            word = source[start:i]
            if word not in ("let", "const", "var"):
                continue
            j = i
            while j < len(source) and source[j].isspace():
                j += 1
            name_start = j
            if j >= len(source) or not (source[j].isalpha() or source[j] in "_$"):
                continue
            j += 1
            while j < len(source) and (source[j].isalnum() or source[j] in "_$"):
                j += 1
            name = source[name_start:j]
            while j < len(source) and source[j].isspace():
                j += 1
            if j >= len(source) or source[j] != "=":
                continue
            j += 1
            while j < len(source) and source[j].isspace():
                j += 1
            if j < len(source) and source[j] == "[":
                records, end = extract_array_records(source, j)
                declarations.append((name, records))
                i = end
            continue
        i += 1
    return declarations


def parse_gpx_property(block: str):
    """Return (variant label, GPX path) pairs from string/object/array gpx values."""
    mask = js_comment_mask(block)
    match = re.search(r"(?m)(?:^|[,{]|\n)\s*gpx\s*:\s*", mask)
    if not match:
        return []
    pos = match.end()
    while pos < len(block) and block[pos].isspace():
        pos += 1
    if pos < len(block) and block[pos] in ("'", '"'):
        value, _ = js_string(block, pos)
        return [(None, value)]
    if pos < len(block) and block[pos] == "[":
        end = block.find("]", pos + 1)
        if end < 0:
            return []
        body = block[pos + 1:end]
        values = []
        i = 0
        while i < len(body):
            skipped = _skip_js_string_or_comment(body, i)
            if skipped != i:
                if body[i] in ("'", '"'):
                    try:
                        value, _ = js_string(body, i)
                        values.append((None, value))
                    except ValueError:
                        pass
                i = skipped
            else:
                i += 1
        return values
    if pos >= len(block) or block[pos] != "{":
        return []

    depth = 0
    i = pos
    while i < len(mask):
        skipped = _skip_js_string_or_comment(mask, i)
        if skipped != i:
            i = skipped
            continue
        if mask[i] == "{":
            depth += 1
        elif mask[i] == "}":
            depth -= 1
            if depth == 0:
                break
        i += 1
    body = block[pos + 1:i]
    entries = []
    # Object entries in O-Maps are one key/value pair per line.
    body_mask = js_comment_mask(body)
    pattern = re.compile(
        r"(?m)^\s*(?:(['\"])(.*?)\1|([A-Za-z_$][\w$]*))\s*:\s*(['\"])(.*?)\4\s*,?\s*$"
    )
    for item in pattern.finditer(body_mask):
        label = item.group(2) if item.group(1) else item.group(3)
        raw_value = item.group(5)
        quote_char = item.group(4)
        try:
            value, _ = js_string(quote_char + raw_value + quote_char, 0)
        except ValueError:
            value = raw_value
        entries.append((label, value))
    return entries


def normalize_gpx_path(value: str):
    value = str(value or "").strip().replace("\\", "/")
    if not value or "://" in value or value.startswith("/") or re.match(r"^[A-Za-z]:/", value):
        return None
    while value.startswith("./"):
        value = value[2:]
    path = PurePosixPath(value)
    if any(part in ("", ".", "..") for part in path.parts):
        raise ValueError(f"Недопустимый относительный путь GPX: {value}")
    normalized = path.as_posix()
    if not normalized.lower().endswith(".gpx"):
        return None
    return normalized


def load_track_manifest(data_js_files, project_root: Path):
    """Read all GPX references from the supplied O-Maps JS data arrays."""
    root = project_root.resolve()
    by_path = {}
    reference_counts = defaultdict(int)
    js_summaries = []
    external_gpx = []
    total_records = 0
    total_references = 0

    for supplied in data_js_files:
        js_path = Path(supplied)
        if not js_path.is_absolute():
            js_path = root / js_path
        js_path = js_path.resolve()
        try:
            js_display = js_path.relative_to(root).as_posix()
        except ValueError:
            raise ValueError(f"JS-файл должен находиться внутри корня проекта: {js_path}")
        if not js_path.is_file():
            raise FileNotFoundError(f"Не найден JS-файл данных: {js_display}")
        source = js_path.read_text(encoding="utf-8")
        arrays = find_js_array_declarations(source)
        js_record_count = 0
        js_gpx_count = 0
        parsed_arrays = 0
        for array_name, records in arrays:
            has_gpx = any(parse_gpx_property(block) for block in records)
            if not has_gpx:
                continue
            parsed_arrays += 1
            js_record_count += len(records)
            for record_index, block in enumerate(records):
                name = js_property_string(block, "name") or f"Запись #{record_index + 1}"
                region = js_property_string(block, "region")
                length_km = js_property_number(block, "length")
                for variant, raw_gpx in parse_gpx_property(block):
                    if not str(raw_gpx).lower().endswith(".gpx"):
                        continue
                    normalized = normalize_gpx_path(raw_gpx)
                    if normalized is None:
                        external_gpx.append({"data_js": js_display, "gpx": raw_gpx, "name": name})
                        continue
                    total_references += 1
                    js_gpx_count += 1
                    reference_counts[normalized] += 1
                    reference = {
                        "data_js": js_display,
                        "array": array_name,
                        "record_index": record_index,
                        "name": name,
                        "variant": variant,
                        "region": region,
                        "declared_length_km": length_km,
                    }
                    refs = by_path.setdefault(normalized, [])
                    if reference not in refs:
                        refs.append(reference)
        if parsed_arrays == 0:
            raise ValueError(
                f"В {js_display} не найдено JS-массивов записей с полем gpx. "
                "Проверьте, что передан именно файл данных маршрутов."
            )
        total_records += js_record_count
        js_summaries.append({
            "file": js_display,
            "arrays": parsed_arrays,
            "records": js_record_count,
            "gpx_references": js_gpx_count,
        })

    return {
        "records_count": total_records,
        "gpx_reference_count": total_references,
        "tracks": by_path,
        "reference_counts": dict(reference_counts),
        "data_js": js_summaries,
        "external_gpx": external_gpx,
    }


def local_name(tag):
    return tag.rsplit("}", 1)[-1]


def child_text(element, wanted):
    for child in list(element):
        if local_name(child.tag) == wanted and child.text:
            return child.text.strip()
    return None


def parse_point(element):
    try:
        lat = float(element.attrib["lat"])
        lon = float(element.attrib["lon"])
    except (KeyError, TypeError, ValueError):
        return None
    if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
        return None
    elevation = None
    raw_ele = child_text(element, "ele")
    if raw_ele:
        try:
            value = float(raw_ele)
            if math.isfinite(value):
                elevation = value
        except ValueError:
            pass
    return {"lat": lat, "lon": lon, "gpx_elevation_m": elevation}


def split_valid_point_runs(elements):
    runs = []
    current = []
    invalid_count = 0
    south = west = float("inf")
    north = east = float("-inf")
    valid_count = 0

    for element in elements:
        point = parse_point(element)
        if point is None:
            invalid_count += 1
            if len(current) >= 2:
                runs.append(current)
            current = []
        else:
            lat = point["lat"]
            lon = point["lon"]
            south = min(south, lat)
            west = min(west, lon)
            north = max(north, lat)
            east = max(east, lon)
            valid_count += 1
            current.append(point)

    if len(current) >= 2:
        runs.append(current)

    bounds = None
    if valid_count:
        bounds = [round(south, 6), round(west, 6), round(north, 6), round(east, 6)]
    return runs, invalid_count, bounds


def merge_bounds(current, incoming):
    if incoming is None:
        return current
    if current is None:
        return list(incoming)
    return [
        round(min(current[0], incoming[0]), 6),
        round(min(current[1], incoming[1]), 6),
        round(max(current[2], incoming[2]), 6),
        round(max(current[3], incoming[3]), 6),
    ]


def parse_gpx_parts(path: Path):
    root = ET.parse(path).getroot()
    parts = []
    invalid_points = 0
    bounds = None
    track_index = 0

    for track in (e for e in root.iter() if local_name(e.tag) == "trk"):
        track_index += 1
        track_name = child_text(track, "name")
        segments = [e for e in list(track) if local_name(e.tag) == "trkseg"]
        if not segments:
            direct_points = [e for e in list(track) if local_name(e.tag) == "trkpt"]
            segments = [track] if direct_points else []
        for segment_index, segment in enumerate(segments, 1):
            point_elements = [e for e in list(segment) if local_name(e.tag) == "trkpt"]
            runs, invalid, part_bounds = split_valid_point_runs(point_elements)
            invalid_points += invalid
            bounds = merge_bounds(bounds, part_bounds)
            for run_index, run in enumerate(runs, 1):
                parts.append({
                    "geometry_type": "track",
                    "track_index": track_index,
                    "segment_index": segment_index,
                    "run_index": run_index,
                    "name": track_name,
                    "source_point_count": len(run),
                    "points": run,
                })

    route_index = 0
    for route in (e for e in root.iter() if local_name(e.tag) == "rte"):
        route_index += 1
        route_name = child_text(route, "name")
        point_elements = [e for e in list(route) if local_name(e.tag) == "rtept"]
        runs, invalid, part_bounds = split_valid_point_runs(point_elements)
        invalid_points += invalid
        bounds = merge_bounds(bounds, part_bounds)
        for run_index, run in enumerate(runs, 1):
            parts.append({
                "geometry_type": "route",
                "track_index": None,
                "segment_index": route_index,
                "run_index": run_index,
                "name": route_name,
                "source_point_count": len(run),
                "points": run,
            })

    return parts, invalid_points, bounds


def geodesic_resample(points, interval_m: float):
    """Resample one continuous GPX part without crossing a segment boundary."""
    clean = [points[0]]
    for point in points[1:]:
        previous = clean[-1]
        _, _, distance = GEOD.inv(previous["lon"], previous["lat"], point["lon"], point["lat"])
        if distance < 0.01:
            if previous["gpx_elevation_m"] is None and point["gpx_elevation_m"] is not None:
                clean[-1] = point
            continue
        clean.append(point)

    if len(clean) < 2:
        return [], 0.0

    # Calculate each source edge's azimuth and distance once. The previous
    # implementation repeated GEOD.inv for every resampled point on the edge.
    edge_azimuths = []
    cumulative = [0.0]
    for first, second in zip(clean, clean[1:]):
        azimuth, _, distance = GEOD.inv(
            first["lon"], first["lat"], second["lon"], second["lat"]
        )
        edge_azimuths.append(azimuth)
        cumulative.append(cumulative[-1] + distance)

    total = cumulative[-1]
    if total <= 0:
        return [], 0.0

    targets = [0.0]
    target = interval_m
    while target < total:
        targets.append(target)
        target += interval_m
    if total - targets[-1] > 0.01:
        targets.append(total)
    else:
        targets[-1] = total

    result = []
    source_index = 0
    for target in targets:
        while source_index < len(cumulative) - 2 and cumulative[source_index + 1] < target:
            source_index += 1
        first = clean[source_index]
        second = clean[source_index + 1]
        segment_length = cumulative[source_index + 1] - cumulative[source_index]
        fraction = 0.0 if segment_length <= 0 else (target - cumulative[source_index]) / segment_length
        azimuth = edge_azimuths[source_index]
        lon, lat, _ = GEOD.fwd(first["lon"], first["lat"], azimuth, segment_length * fraction)

        e1 = first["gpx_elevation_m"]
        e2 = second["gpx_elevation_m"]
        gpx_elevation = None if e1 is None or e2 is None else e1 + (e2 - e1) * fraction

        result.append({
            "segment_distance_m": float(target),
            "lat": float(lat),
            "lon": float(lon),
            "gpx_elevation_m": gpx_elevation,
        })
    return result, total


def bilinear_sample(dataset, points, tile_size=256, timings=None):
    """
    Bilinear sampling from local raster windows.

    Points are grouped into small raster windows. The global COG is never
    materialized as a whole; each read is limited to a small block.
    """
    if not points:
        return []

    xs = [p["lon"] for p in points]
    ys = [p["lat"] for p in points]
    if dataset.crs is None:
        raise RuntimeError("У DEM отсутствует CRS")
    if dataset.crs.to_epsg() != 4326:
        xs, ys = transform_coords("EPSG:4326", dataset.crs, xs, ys)

    inverse = ~dataset.transform
    samples = []
    groups = defaultdict(list)

    for index, (x, y) in enumerate(zip(xs, ys)):
        col_corner, row_corner = inverse * (x, y)
        # Rasterio affine maps pixel corners; interpolation uses pixel centres.
        col_f = col_corner - 0.5
        row_f = row_corner - 0.5
        col0 = math.floor(col_f)
        row0 = math.floor(row_f)
        dx = col_f - col0
        dy = row_f - row0

        if row0 < 0 or col0 < 0 or row0 + 1 >= dataset.height or col0 + 1 >= dataset.width:
            samples.append(None)
            continue

        samples.append(None)
        groups[(row0 // tile_size, col0 // tile_size)].append(
            (index, row0, col0, dx, dy)
        )

    for group_items in groups.values():
        min_row = min(item[1] for item in group_items)
        min_col = min(item[2] for item in group_items)
        max_row = max(item[1] for item in group_items)
        max_col = max(item[2] for item in group_items)
        window = Window(
            min_col,
            min_row,
            max_col - min_col + 2,
            max_row - min_row + 2,
        )
        read_started = time.perf_counter()
        block = dataset.read(1, window=window, masked=True)
        add_timing(timings, "dem_window_read_seconds", read_started)
        mask = np.ma.getmaskarray(block)

        for index, row0, col0, dx, dy in group_items:
            rr = row0 - min_row
            cc = col0 - min_col
            cells = (
                (rr, cc),
                (rr, cc + 1),
                (rr + 1, cc),
                (rr + 1, cc + 1),
            )
            if any(mask[r, c] for r, c in cells):
                continue
            v00, v10, v01, v11 = (float(block[r, c]) for r, c in cells)
            if not all(math.isfinite(v) for v in (v00, v10, v01, v11)):
                continue
            value = (
                v00 * (1 - dx) * (1 - dy)
                + v10 * dx * (1 - dy)
                + v01 * (1 - dx) * dy
                + v11 * dx * dy
            )
            # Do NOT apply dataset.scales[0] (0.1): previous comparisons use raw
            # GEDTM30 float values as metres.
            samples[index] = float(value)

    return samples


def contiguous_valid_runs(values):
    start = None
    for index, value in enumerate(values):
        if value is not None and math.isfinite(value):
            if start is None:
                start = index
        elif start is not None:
            yield start, index
            start = None
    if start is not None:
        yield start, len(values)


def median_smooth(values, distances, window_m):
    result = [None] * len(values)
    half_window = window_m / 2.0
    for start, end in contiguous_valid_runs(values):
        left = start
        right = start
        for index in range(start, end):
            centre = distances[index]
            while left < end and distances[left] < centre - half_window:
                left += 1
            if right < index:
                right = index
            while right + 1 < end and distances[right + 1] <= centre + half_window:
                right += 1
            chunk = [values[j] for j in range(left, right + 1) if values[j] is not None]
            if chunk:
                result[index] = float(np.median(chunk))
    return result


def simple_gain_loss(values):
    ascent = 0.0
    descent = 0.0
    for start, end in contiguous_valid_runs(values):
        for first, second in zip(values[start:end], values[start + 1:end]):
            delta = second - first
            if delta > 0:
                ascent += delta
            elif delta < 0:
                descent -= delta
    return ascent, descent


def threshold_swings(values, threshold):
    """Ignore reversals smaller than threshold; process each valid run separately."""
    ascent = 0.0
    descent = 0.0
    for start, end in contiguous_valid_runs(values):
        run = values[start:end]
        if len(run) < 2:
            continue
        anchor = run[0]
        extreme = run[0]
        direction = 0

        for value in run[1:]:
            if direction == 0:
                if value >= anchor + threshold:
                    direction = 1
                    extreme = value
                elif value <= anchor - threshold:
                    direction = -1
                    extreme = value
            elif direction == 1:
                if value > extreme:
                    extreme = value
                elif extreme - value >= threshold:
                    ascent += max(0.0, extreme - anchor)
                    anchor = extreme
                    direction = -1
                    extreme = value
            else:
                if value < extreme:
                    extreme = value
                elif value - extreme >= threshold:
                    descent += max(0.0, anchor - extreme)
                    anchor = extreme
                    direction = 1
                    extreme = value

        if direction == 1:
            ascent += max(0.0, extreme - anchor)
        elif direction == -1:
            descent += max(0.0, anchor - extreme)

    return ascent, descent


def grade_metrics(values, distances, baseline_m=100.0):
    uphill = []
    downhill = []
    absolute = []
    for start, end in contiguous_valid_runs(values):
        run_values = values[start:end]
        run_distances = distances[start:end]
        for i in range(len(run_values) - 1):
            target = run_distances[i] + baseline_m
            j = bisect_left(run_distances, target, lo=i + 1)
            if j >= len(run_values):
                continue
            span = run_distances[j] - run_distances[i]
            if span < baseline_m * 0.75 or span > baseline_m * 1.25:
                continue
            grade = (run_values[j] - run_values[i]) / span * 100.0
            absolute.append(abs(grade))
            if grade > 0:
                uphill.append(grade)
            elif grade < 0:
                downhill.append(grade)
    return {
        "max_uphill_grade_100m_pct": None if not uphill else round(max(uphill), 2),
        "max_downhill_grade_100m_pct": None if not downhill else round(min(downhill), 2),
        "max_absolute_grade_100m_pct": None if not absolute else round(max(absolute), 2),
    }


def rounded(value, digits=2):
    if value is None or not math.isfinite(value):
        return None
    return round(float(value), digits)



def profile_relative_path(gpx_relative_path: str) -> str:
    return PurePosixPath(gpx_relative_path).with_suffix(".json").as_posix()


def output_path(root: Path, relative_path: str) -> Path:
    candidate = (root / Path(*PurePosixPath(relative_path).parts)).resolve()
    resolved_root = root.resolve()
    if candidate != resolved_root and resolved_root not in candidate.parents:
        raise ValueError(f"Путь результата выходит за пределы каталога: {relative_path}")
    return candidate


def build_public_document(dev_document):
    raw_summary = dev_document.get("summary")
    raw_summary = normalize_summary(dict(raw_summary)) if isinstance(raw_summary, dict) else None
    segments = dev_document.get("segments") or []
    full_available = bool(
        dev_document.get("full_profile_available")
        and len(segments) == 1
    )
    summary = None
    if raw_summary is not None:
        common_fields = (
            "coverage_pct",
            "elevation_min_m",
            "elevation_max_m",
            "elevation_range_m",
            "max_uphill_grade_100m_pct",
            "max_downhill_grade_100m_pct",
            "max_absolute_grade_100m_pct",
        )
        summary = {key: raw_summary[key] for key in common_fields if key in raw_summary}
        if full_available:
            for key in ("length_km", "ascent_m", "descent_m", "mean_absolute_grade_pct"):
                if key in raw_summary:
                    summary[key] = raw_summary[key]
    document = {
        "schema": PUBLIC_SCHEMA_VERSION,
        "full_profile_available": full_available,
        "summary": summary,
    }
    if full_available:
        points = []
        for point in segments[0].get("points", []):
            points.append({
                "distance_m": point.get("distance_m"),
                "elevation_m": point.get("elevation_m"),
                "lat": point.get("lat"),
                "lon": point.get("lon"),
                "grade_pct": point.get("grade_pct"),
            })
        document["points"] = points
    return document


def process_one_gpx(
    gpx_relative_path, path, references, dataset, args, source_file,
    parsed_parts=None, invalid_points=0, timings=None,
):
    if parsed_parts is None:
        parts, invalid_points, _bounds = parse_gpx_parts(path)
    else:
        parts = parsed_parts
    segment_count = len(parts)
    output_parts = []
    flat_points = []
    total_length = 0.0
    total_source_points = 0

    geometry_started = time.perf_counter()
    for part in parts:
        resampled, length_m = geodesic_resample(part["points"], args.interval)
        if len(resampled) < 2:
            continue
        total_length += length_m
        total_source_points += part["source_point_count"]
        for point in resampled:
            point["distance_m"] = point.pop("segment_distance_m")
            flat_points.append(point)
        output_parts.append({
            "id": f'{part["geometry_type"]}-{part["track_index"] or part["segment_index"]}-{part["segment_index"]}-{part["run_index"]}',
            "geometry_type": part["geometry_type"],
            "track_index": part["track_index"],
            "segment_index": part["segment_index"],
            "run_index": part["run_index"],
            "name": part["name"],
            "source_point_count": part["source_point_count"],
            "length_m": length_m,
            "points": resampled,
        })
    add_timing(timings, "geometry_resampling_seconds", geometry_started)

    if not flat_points:
        profile_started = time.perf_counter()
        dev_document = {
            "schema": DEV_SCHEMA_VERSION,
            "generated_at": now_iso(),
            "references": references,
            "source_file": source_file,
            "dem": {
                "name": "GEDTM30", "version": "v1.2", "url": args.dem,
                "vertical_datum": DEM_VERTICAL_DATUM,
                "native_resolution_m_approx": DEM_NATIVE_RESOLUTION_M,
            },
            "sampling": {
                "interval_m": args.interval,
                "smoothing": "rolling median",
                "smoothing_window_m": args.smooth_window,
                "ascent_descent_method": "threshold swing",
                "primary_threshold_m": args.gain_threshold,
                "additional_thresholds_m": list(THRESHOLDS_M),
                "grade_baseline_m": 100.0,
            },
            "status": "empty_geometry",
            "segments_count": segment_count,
            "full_profile_available": False,
            "summary": None,
            "quality": {
                "dem_sample_coverage_pct": 0.0,
                "coverage_class": "none",
                "valid_samples": 0,
                "total_samples": 0,
                "invalid_gpx_coordinate_points": invalid_points,
                "absolute_height_accuracy": "not_assessed_per_track",
                "overall_confidence": "preliminary",
            },
            "segments": [],
        }
        entry = {
            "gpx": gpx_relative_path,
            "references": references,
            "source_file": source_file,
            "segments_count": segment_count,
            "full_profile_available": False,
            "dev_file": profile_relative_path(gpx_relative_path),
            "public_file": profile_relative_path(gpx_relative_path),
            "summary": None,
            "quality": dev_document["quality"],
            "status": "empty_geometry",
            "processing_config": processing_config(args),
            "needs_regeneration": False,
        }
        public_document = build_public_document(dev_document)
        add_timing(timings, "profile_and_summary_seconds", profile_started)
        return entry, dev_document, public_document

    dem_sampling_started = time.perf_counter()
    elevations = bilinear_sample(dataset, flat_points, tile_size=args.tile_size, timings=timings)
    add_timing(timings, "dem_sampling_seconds", dem_sampling_started)
    profile_started = time.perf_counter()
    offset = 0
    all_smoothed = []
    part_summaries = []
    detailed_parts = []
    threshold_summary_single = None
    ascent_simple_single = None
    descent_simple_single = None

    for part in output_parts:
        count = len(part["points"])
        raw = elevations[offset:offset + count]
        distances = [point["distance_m"] for point in part["points"]]
        smooth = median_smooth(raw, distances, args.smooth_window)
        all_smoothed.extend(smooth)

        for index, point in enumerate(part["points"]):
            point["elevation_raw_m"] = rounded(raw[index], 2)
            point["elevation_m"] = rounded(smooth[index], 2)
            if index == 0 or smooth[index] is None or smooth[index - 1] is None:
                point["grade_pct"] = None
            else:
                span = distances[index] - distances[index - 1]
                point["grade_pct"] = (
                    None if span <= 0
                    else rounded((smooth[index] - smooth[index - 1]) / span * 100.0, 2)
                )

        valid_raw = [value for value in raw if value is not None]
        valid_smooth = [value for value in smooth if value is not None]
        valid_pct = 100.0 * len(valid_raw) / len(raw) if raw else 0.0
        grades = grade_metrics(smooth, distances)
        part_summary = {
            "id": part["id"],
            "geometry_type": part["geometry_type"],
            "track_index": part["track_index"],
            "segment_index": part["segment_index"],
            "run_index": part["run_index"],
            "name": part["name"],
            "length_m": rounded(part["length_m"], 1),
            "source_point_count": part["source_point_count"],
            "sample_count": len(raw),
            "valid_samples": len(valid_raw),
            "coverage_pct": rounded(valid_pct, 1),
            **grades,
        }
        part["summary"] = part_summary
        part_summaries.append(part_summary)
        detailed_parts.append(part)

        if segment_count == 1 and len(output_parts) == 1:
            ascent_simple, descent_simple = simple_gain_loss(smooth)
            thresholds = {}
            for threshold in THRESHOLDS_M:
                up, down = threshold_swings(smooth, threshold)
                thresholds[str(int(threshold))] = {
                    "ascent_m": rounded(up, 1),
                    "descent_m": rounded(down, 1),
                }
            threshold_summary_single = thresholds
            ascent_simple_single = rounded(ascent_simple, 1)
            descent_simple_single = rounded(descent_simple, 1)
        offset += count

    valid_raw_all = [value for value in elevations if value is not None]
    valid_smooth_all = [value for value in all_smoothed if value is not None]
    total_samples = len(elevations)
    valid_pct_all = 100.0 * len(valid_raw_all) / total_samples if total_samples else 0.0
    elevation_min = min(valid_smooth_all) if valid_smooth_all else None
    elevation_max = max(valid_smooth_all) if valid_smooth_all else None
    elevation_range = (
        elevation_max - elevation_min
        if elevation_min is not None and elevation_max is not None else None
    )
    max_uphill = [row["max_uphill_grade_100m_pct"] for row in part_summaries if row["max_uphill_grade_100m_pct"] is not None]
    max_downhill = [row["max_downhill_grade_100m_pct"] for row in part_summaries if row["max_downhill_grade_100m_pct"] is not None]
    max_absolute = [row["max_absolute_grade_100m_pct"] for row in part_summaries if row["max_absolute_grade_100m_pct"] is not None]

    # A public profile is valid only when the GPX contains one continuous,
    # ordered line. Multiple parts may describe a trail network; never join
    # them or infer a route from their endpoints/intersections.
    full_profile_available = segment_count == 1 and len(output_parts) == 1
    primary_threshold = str(int(args.gain_threshold))
    ascent_m = threshold_summary_single[primary_threshold]["ascent_m"] if full_profile_available and threshold_summary_single else None
    descent_m = threshold_summary_single[primary_threshold]["descent_m"] if full_profile_available and threshold_summary_single else None
    coverage_class = "high" if valid_pct_all >= 99 else ("medium" if valid_pct_all >= 90 else "low")
    quality = {
        "dem_sample_coverage_pct": rounded(valid_pct_all, 1),
        "coverage_class": coverage_class,
        "valid_samples": len(valid_raw_all),
        "total_samples": total_samples,
        "missing_samples": total_samples - len(valid_raw_all),
        "invalid_gpx_coordinate_points": invalid_points,
        "native_dem_resolution_m": DEM_NATIVE_RESOLUTION_M,
        "sampling_interval_m": args.interval,
        "smoothing_window_m": args.smooth_window,
        "absolute_height_accuracy": "not_assessed_per_track",
        "overall_confidence": "preliminary",
        "interpretation": (
            "coverage_class оценивает только полноту выборки DEM. "
            "Она не является оценкой абсолютной точности высот. "
            "Шаг профиля — интервал интерполяции, а не эффективное разрешение DEM."
        ),
    }

    summary = {
        "segments_count": segment_count,
        "processed_segments_count": len(output_parts),
        "full_profile_available": full_profile_available,
        "source_gpx_points": total_source_points,
        "samples": total_samples,
        "valid_samples": len(valid_raw_all),
        "coverage_pct": rounded(valid_pct_all, 1),
        "total_fragment_length_km": rounded(total_length / 1000.0, 3),
        "longest_segment_length_km": rounded(max((part["length_m"] for part in output_parts), default=0.0) / 1000.0, 3),
        "elevation_min_m": rounded(elevation_min, 1),
        "elevation_max_m": rounded(elevation_max, 1),
        "elevation_range_m": rounded(elevation_range, 1),
        "elevation_range_scope": "whole_gpx",
        "max_uphill_grade_100m_pct": rounded(max(max_uphill), 2) if max_uphill else None,
        "max_downhill_grade_100m_pct": rounded(min(max_downhill), 2) if max_downhill else None,
        "max_absolute_grade_100m_pct": rounded(max(max_absolute), 2) if max_absolute else None,
        "ascent_m": ascent_m,
        "descent_m": descent_m,
        "ascent_simple_m": ascent_simple_single if full_profile_available else None,
        "descent_simple_m": descent_simple_single if full_profile_available else None,
        "ascent_by_threshold_m": threshold_summary_single if full_profile_available else None,
        "length_km": rounded(total_length / 1000.0, 3) if full_profile_available else None,
        "mean_absolute_grade_pct": rounded(((ascent_simple_single or 0) + (descent_simple_single or 0)) / total_length * 100.0, 2)
            if full_profile_available and total_length > 0 else None,
    }

    status = "ok" if full_profile_available else "summary_only"
    dev_document = {
        "schema": DEV_SCHEMA_VERSION,
        "generated_at": now_iso(),
        "references": references,
        "source_file": source_file,
        "dem": {
            "name": "GEDTM30",
            "version": "v1.2",
            "url": args.dem,
            "horizontal_crs": str(dataset.crs),
            "vertical_datum": DEM_VERTICAL_DATUM,
            "native_resolution_m_approx": DEM_NATIVE_RESOLUTION_M,
            "band": 1,
            "raw_float_values_are_metres": True,
            "band_scale_applied": False,
            "interpolation": "bilinear",
        },
        "sampling": {
            "interval_m": args.interval,
            "smoothing": "rolling median",
            "smoothing_window_m": args.smooth_window,
            "ascent_descent_method": "threshold swing",
            "primary_threshold_m": args.gain_threshold,
            "additional_thresholds_m": list(THRESHOLDS_M),
            "grade_baseline_m": 100.0,
        },
        "status": status,
        "segments_count": segment_count,
        "full_profile_available": full_profile_available,
        "summary": summary,
        "quality": quality,
        "segment_summaries": part_summaries,
        "segments": detailed_parts,
    }
    entry = {
        "gpx": gpx_relative_path,
        "references": references,
        "source_file": source_file,
        "segments_count": segment_count,
        "full_profile_available": full_profile_available,
        "dev_file": profile_relative_path(gpx_relative_path),
        "public_file": profile_relative_path(gpx_relative_path),
        "summary": summary,
        "quality": quality,
        "status": status,
        "processing_config": processing_config(args),
        "needs_regeneration": False,
    }
    public_document = build_public_document(dev_document)
    add_timing(timings, "profile_and_summary_seconds", profile_started)
    return entry, dev_document, public_document



def write_json(path: Path, data, pretty=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    with temp.open("w", encoding="utf-8", newline="\n") as stream:
        if pretty:
            json.dump(data, stream, ensure_ascii=False, allow_nan=False, indent=2)
            stream.write("\n")
        else:
            json.dump(data, stream, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    temp.replace(path)


def write_tracks_bounds_index(path: Path, bounds_index):
    """Write the legacy TRACK_BOUNDS_INDEX JavaScript from the master index data."""
    ordered = {key: bounds_index[key] for key in sorted(bounds_index)}
    payload = "const TRACK_BOUNDS_INDEX = " + json.dumps(
        ordered, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ) + ";\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(payload, encoding="utf-8", newline="\n")
    temp.replace(path)


def source_file_metadata(path: Path):
    stat = path.stat()
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    modified = datetime.fromtimestamp(stat.st_mtime, timezone.utc).replace(microsecond=0).isoformat()
    return {
        "size_bytes": stat.st_size,
        "modified_at_utc": modified,
        "modified_at_ns": stat.st_mtime_ns,
        "sha256": digest.hexdigest(),
    }


def processing_config(args):
    return {
        "schema": DEV_SCHEMA_VERSION,
        "dem": args.dem,
        "interval_m": args.interval,
        "smoothing_window_m": args.smooth_window,
        "gain_threshold_m": args.gain_threshold,
        "grade_baseline_m": 100.0,
        "interpolation": "bilinear",
        "smoothing": "rolling median",
    }


def normalize_summary(summary):
    if not isinstance(summary, dict):
        return summary
    minimum = summary.get("elevation_min_m")
    maximum = summary.get("elevation_max_m")
    if isinstance(minimum, (int, float)) and isinstance(maximum, (int, float)):
        summary["elevation_range_m"] = rounded(maximum - minimum, 1)
    summary.pop("network_elevation_range_m", None)
    summary.pop("max_segment_elevation_range_m", None)
    summary["elevation_range_scope"] = "whole_gpx"
    return summary


def same_source_file(old, current):
    if not isinstance(old, dict):
        return False
    return all(old.get(key) == current.get(key) for key in (
        "size_bytes", "modified_at_ns", "sha256"
    ))


def load_previous_entries(index_path):
    if not index_path.exists():
        return {}
    try:
        data = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return {}
    rows = data.get("tracks") or []
    return {
        row["gpx"]: row for row in rows
        if isinstance(row, dict) and row.get("gpx")
    }


def load_checkpoint(path: Path):
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return None
    return data if isinstance(data, dict) else None


def checkpoint_can_resume(checkpoint, config, names, force=False):
    if force or not isinstance(checkpoint, dict):
        return False
    return bool(
        checkpoint.get("schema") == CHECKPOINT_SCHEMA_VERSION
        and checkpoint.get("status") in ("running", "interrupted")
        and checkpoint.get("processing_config") == config
        and checkpoint.get("requested_files") == list(names)
    )


def recover_entry_from_checkpoint(gpx_path, references, source_metadata, segment_count,
                                  config, dev_dir):
    """Rebuild an index entry for a completed file not yet in the batched index."""
    relative = profile_relative_path(gpx_path)
    path = output_path(dev_dir, relative)
    if not path.is_file():
        return None
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return None
    if document.get("schema") != DEV_SCHEMA_VERSION:
        return None
    if document.get("source_file") != source_metadata:
        return None
    if document.get("segments_count") != segment_count:
        return None
    status = document.get("status")
    if status not in ("ok", "summary_only", "empty_geometry"):
        return None
    summary = document.get("summary")
    if isinstance(summary, dict):
        summary = normalize_summary(dict(summary))
    return {
        "gpx": gpx_path,
        "references": references,
        "source_file": source_metadata,
        "segments_count": segment_count,
        "full_profile_available": bool(document.get("full_profile_available")),
        "dev_file": relative,
        "public_file": relative,
        "summary": summary,
        "quality": document.get("quality"),
        "status": status,
        "processing_config": config,
        "needs_regeneration": False,
        "recovered_from_checkpoint": True,
    }


def write_summary_csv(path, entries):
    columns = [
        "gpx", "segments_count", "full_profile_available", "status",
        "total_fragment_length_km", "longest_segment_length_km",
        "elevation_min_m", "elevation_max_m", "elevation_range_m",
        "max_uphill_grade_100m_pct", "max_downhill_grade_100m_pct",
        "max_absolute_grade_100m_pct", "ascent_m", "descent_m",
        "coverage_pct", "source_size_bytes", "source_modified_at_utc",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    with temp.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for entry in entries:
            summary = entry.get("summary") or {}
            source = entry.get("source_file") or {}
            writer.writerow({
                "gpx": entry.get("gpx"),
                "segments_count": entry.get("segments_count"),
                "full_profile_available": entry.get("full_profile_available"),
                "status": entry.get("status"),
                **summary,
                "source_size_bytes": source.get("size_bytes"),
                "source_modified_at_utc": source.get("modified_at_utc"),
            })
    temp.replace(path)


def build_index_document(referenced, source_metadata, segment_counts, entries_by_path, config, args, data_js, track_bounds):
    final_entries = []
    for gpx_path, references in referenced.items():
        entry = entries_by_path.get(gpx_path)
        expected_file = profile_relative_path(gpx_path)
        if entry is None:
            entry = {
                "gpx": gpx_path,
                "bounds": track_bounds.get(gpx_path),
                "references": references,
                "source_file": source_metadata[gpx_path],
                "segments_count": segment_counts[gpx_path],
                "full_profile_available": False,
                "dev_file": expected_file,
                "public_file": expected_file,
                "summary": None,
                "quality": None,
                "status": "not_generated",
                "processing_config": None,
                "needs_regeneration": True,
            }
        else:
            entry = dict(entry)
            source_changed = not same_source_file(entry.get("source_file"), source_metadata[gpx_path])
            config_changed = entry.get("processing_config") != config
            entry["bounds"] = track_bounds.get(gpx_path)
            entry["references"] = references
            entry["source_file"] = source_metadata[gpx_path]
            entry["segments_count"] = segment_counts[gpx_path]
            entry["dev_file"] = expected_file
            entry["public_file"] = expected_file
            dev_missing = not output_path(Path(args.dev_output_dir), expected_file).is_file()
            if source_changed or config_changed or dev_missing:
                if entry.get("status") != "error":
                    entry["status"] = "stale"
                entry["summary"] = None
                entry["quality"] = None
                entry["full_profile_available"] = False
                entry["needs_regeneration"] = True
            else:
                if isinstance(entry.get("summary"), dict):
                    entry["summary"] = normalize_summary(dict(entry["summary"]))
                entry["needs_regeneration"] = entry.get("status") == "error"
        final_entries.append(entry)

    return {
        "schema": INDEX_SCHEMA_VERSION,
        "generated_at": now_iso(),
        "data_js": data_js,
        "dem": {
            "name": "GEDTM30",
            "version": "v1.2",
            "url": args.dem,
            "vertical_datum": DEM_VERTICAL_DATUM,
            "native_resolution_m_approx": DEM_NATIVE_RESOLUTION_M,
        },
        "sampling": {
            "interval_m": args.interval,
            "smoothing": "rolling median",
            "smoothing_window_m": args.smooth_window,
            "ascent_descent_method": "threshold swing",
            "primary_threshold_m": args.gain_threshold,
        },
        "track_bounds": {key: track_bounds[key] for key in sorted(track_bounds)},
        "tracks": final_entries,
    }


def load_legacy_index(legacy_dir):
    index_path = legacy_dir / "index.json"
    if not index_path.is_file():
        return {}
    try:
        data = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return {}
    rows = data.get("tracks") or []
    return {row.get("gpx"): row for row in rows if isinstance(row, dict) and row.get("gpx")}


def legacy_config_matches(old_config, current_config):
    if not isinstance(old_config, dict):
        return False
    keys = ("dem", "interval_m", "smoothing_window_m", "gain_threshold_m")
    return all(old_config.get(key) == current_config.get(key) for key in keys)


def try_migrate_legacy_single(gpx_relative_path, references, source_metadata, current_config, legacy_dir):
    """Migrate old ski-only one-segment profile without reading DEM again."""
    path = PurePosixPath(gpx_relative_path)
    if path.parts[:2] != ("tracks", "ski"):
        return None
    legacy_index = getattr(try_migrate_legacy_single, "legacy_index", None)
    if legacy_index is None:
        legacy_index = load_legacy_index(legacy_dir)
        try_migrate_legacy_single.legacy_index = legacy_index
    old_entry = legacy_index.get(path.name)
    if not old_entry or not old_entry.get("full_profile_available"):
        return None
    if not same_source_file(old_entry.get("source_file"), source_metadata):
        return None
    if not legacy_config_matches(old_entry.get("processing_config"), current_config):
        return None
    profile_name = old_entry.get("profile_file") or old_entry.get("profile")
    if not profile_name or Path(profile_name).name != profile_name:
        return None
    legacy_profile_path = legacy_dir / profile_name
    if not legacy_profile_path.is_file():
        return None
    try:
        old_profile = json.loads(legacy_profile_path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return None
    segments = old_profile.get("segments") or []
    if len(segments) != 1 or len(segments[0].get("points") or []) < 2:
        return None
    summary = old_profile.get("summary") or old_entry.get("summary")
    if not isinstance(summary, dict):
        return None
    summary = normalize_summary(dict(summary))
    dev_document = {
        "schema": DEV_SCHEMA_VERSION,
        "generated_at": old_profile.get("generated_at") or now_iso(),
        "references": references,
        "source_file": source_metadata,
        "dem": old_profile.get("dem") or {
            "name": "GEDTM30", "version": "v1.2", "url": current_config["dem"],
            "vertical_datum": DEM_VERTICAL_DATUM,
            "native_resolution_m_approx": DEM_NATIVE_RESOLUTION_M,
        },
        "sampling": old_profile.get("sampling") or {
            "interval_m": current_config["interval_m"],
            "smoothing": "rolling median",
            "smoothing_window_m": current_config["smoothing_window_m"],
            "ascent_descent_method": "threshold swing",
            "primary_threshold_m": current_config["gain_threshold_m"],
            "additional_thresholds_m": list(THRESHOLDS_M),
            "grade_baseline_m": 100.0,
        },
        "status": "ok",
        "segments_count": 1,
        "full_profile_available": True,
        "summary": summary,
        "quality": old_profile.get("quality") or old_entry.get("quality"),
        "segment_summaries": [],
        "segments": segments,
        "migrated_from_legacy": True,
    }
    return dev_document, build_public_document(dev_document)


def build_run_report(status, data_js, project_root, dev_dir, public_dir, args, config,
                     names, results, unchanged, migrated, public_rebuilt,
                     completed_names, resumed, elapsed_seconds, status_counts,
                     missing, unreferenced, track_bounds_count, tracks_index_output,
                     geometry_errors, duplicate_references):
    return {
        "generated_at": now_iso(),
        "run_status": status,
        "data_js": data_js,
        "project_root": str(project_root),
        "dev_output_dir": str(dev_dir),
        "public_output_dir": str(public_dir),
        "dem": args.dem,
        "processing_config": config,
        "requested": len(names),
        "processed_this_run": len(results),
        "unchanged": len(unchanged),
        "migrated_from_legacy": migrated,
        "public_rebuilt_from_dev": public_rebuilt,
        "completed_total": len(completed_names),
        "pending_total": max(0, len(names) - len(completed_names)),
        "resumed_from_checkpoint": bool(resumed),
        "elapsed_seconds": round(elapsed_seconds, 1),
        "success_full_profile": sum(1 for row in results if row.get("status") == "ok"),
        "summary_only": sum(1 for row in results if row.get("status") == "summary_only"),
        "empty_geometry": sum(1 for row in results if row.get("status") == "empty_geometry"),
        "errors": sum(1 for row in results if row.get("status") == "error"),
        "status_counts_in_index": status_counts,
        "missing_gpx": missing,
        "unreferenced_gpx_count": len(unreferenced),
        "track_bounds_count": track_bounds_count,
        "tracks_index_output": str(tracks_index_output),
        "geometry_errors": geometry_errors,
        "duplicate_gpx_references": duplicate_references,
        "results": results,
    }


def resolve_selected_paths(selected, referenced):
    resolved = []
    unknown = []
    for item in selected:
        normalized = str(item).replace("\\", "/").lstrip("./")
        if normalized in referenced:
            resolved.append(normalized)
            continue
        basename_matches = [path for path in referenced if PurePosixPath(path).name == PurePosixPath(normalized).name]
        if len(basename_matches) == 1:
            resolved.append(basename_matches[0])
        elif len(basename_matches) > 1:
            raise SystemExit(
                f"Имя {item!r} неоднозначно. Укажите полный относительный путь: "
                + ", ".join(basename_matches)
            )
        else:
            unknown.append(item)
    if unknown:
        raise SystemExit("Эти GPX отсутствуют в переданных JS-файлах: " + ", ".join(unknown))
    return list(dict.fromkeys(resolved))



def count_gpx_parts(path: Path):
    parts, _invalid_points, bounds = parse_gpx_parts(path)
    return len(parts), bounds


def main():
    parser = argparse.ArgumentParser(
        description="Комплексная обработка GPX для O-Maps: геометрия, tracks-index.js и высотные профили."
    )
    parser.add_argument(
        "gpx", nargs="*",
        help="Необязательные GPX для выборочной обработки; лучше указывать полный относительный путь.",
    )
    parser.add_argument(
        "--data-js", action="append", default=None,
        help="JS-файл данных маршрутов. Можно указывать несколько раз. По умолчанию tracks-run.js, tracks-ski.js и tracks.js.",
    )
    parser.add_argument("--project-root", default=str(DEFAULT_PROJECT_ROOT), help="Корень проекта O-Maps.")
    parser.add_argument("--dev-output-dir", default=str(DEFAULT_DEV_DIR), help="Каталог полных данных.")
    parser.add_argument("--public-output-dir", default=str(DEFAULT_PUBLIC_DIR), help="Каталог компактных данных сайта.")
    parser.add_argument("--legacy-dir", default=str(DEFAULT_LEGACY_DIR), help="Старый каталог dem-test/ski-profiles для переноса односегментных профилей.")
    parser.add_argument("--tracks-index-output", default=str(DEFAULT_TRACKS_INDEX), help="Куда записывать js/tracks-index.js.")
    parser.add_argument("--no-legacy-migration", action="store_true", help="Не переносить старые односегментные лыжные профили.")
    parser.add_argument("--dem", default=GEDTM_URL, help="URL или локальный путь к GEDTM30 GeoTIFF/COG.")
    parser.add_argument("--interval", type=float, default=30.0, help="Шаг выборки профиля в метрах (по умолчанию соответствует номинальному разрешению GEDTM30).")
    parser.add_argument("--smooth-window", type=float, default=60.0, help="Окно медианного сглаживания в метрах.")
    parser.add_argument("--gain-threshold", type=float, choices=(1.0, 2.0, 3.0, 5.0), default=2.0, help="Основной порог набора/сброса, м.")
    parser.add_argument("--tile-size", type=int, default=256, help="Размер группируемого окна чтения DEM.")
    parser.add_argument("--only", nargs="+", help="Обработать только указанные GPX; допускается полный относительный путь.")
    parser.add_argument("--max-files", type=int, help="Ограничить число GPX (для теста).")
    parser.add_argument("--manifest-only", action="store_true", help="Проверить JS/GPX, обновить оба индекса и не обращаться к DEM.")
    parser.add_argument("--check", action="store_true", help="То же, что --manifest-only: проверка без расчёта высот.")
    parser.add_argument("--rebuild-index", action="store_true", help="Пересоздать js/tracks-index.js из dev-data/track-profiles/index.json без чтения GPX и DEM.")
    parser.add_argument("--cleanup-stale", action="store_true", help="Разрешить удаление результатов GPX, отсутствующих в явно заданном наборе JS-файлов.")
    parser.add_argument("--force", action="store_true", help="Принудительно пересчитать выбранные GPX.")
    args = parser.parse_args()

    if args.interval <= 0 or args.smooth_window < 0 or args.gain_threshold < 0 or args.tile_size < 16:
        parser.error("Проверьте interval, smooth-window, gain-threshold и tile-size.")
    if args.max_files is not None and args.max_files < 1:
        parser.error("--max-files должен быть не меньше 1.")
    if args.rebuild_index and (args.manifest_only or args.check or args.force or args.only or args.gpx):
        parser.error("--rebuild-index нельзя совмещать с другими режимами обработки.")

    overall_started = time.perf_counter()
    timings = {
        "js_manifest_and_file_discovery_seconds": 0.0,
        "gpx_xml_parse_seconds": 0.0,
        "source_sha256_seconds": 0.0,
        "manifest_write_seconds": 0.0,
        "cache_validation_and_migration_seconds": 0.0,
        "dem_open_and_metadata_seconds": 0.0,
        "geometry_resampling_seconds": 0.0,
        "dem_sampling_seconds": 0.0,
        "dem_window_read_seconds": 0.0,
        "profile_and_summary_seconds": 0.0,
        "dev_json_write_seconds": 0.0,
        "public_json_write_seconds": 0.0,
        "index_snapshot_seconds": 0.0,
        "tracks_index_js_write_seconds": 0.0,
        "checkpoint_write_seconds": 0.0,
        "summary_csv_write_seconds": 0.0,
    }

    project_root = Path(args.project_root).resolve()
    data_js_files = [Path(p) for p in (args.data_js or [str(p) for p in DEFAULT_DATA_JS])]
    dev_dir = Path(args.dev_output_dir)
    public_dir = Path(args.public_output_dir)
    if not dev_dir.is_absolute():
        dev_dir = project_root / dev_dir
    if not public_dir.is_absolute():
        public_dir = project_root / public_dir
    dev_dir = dev_dir.resolve()
    public_dir = public_dir.resolve()
    legacy_dir = Path(args.legacy_dir)
    if not legacy_dir.is_absolute():
        legacy_dir = project_root / legacy_dir
    legacy_dir = legacy_dir.resolve()
    tracks_index_output = Path(args.tracks_index_output)
    if not tracks_index_output.is_absolute():
        tracks_index_output = project_root / tracks_index_output
    tracks_index_output = tracks_index_output.resolve()
    args.dev_output_dir = str(dev_dir)
    args.public_output_dir = str(public_dir)

    index_path = dev_dir / "index.json"
    report_path = dev_dir / "report.json"
    summary_path = dev_dir / "tracks-summary.csv"
    checkpoint_path = dev_dir / "checkpoint.json"
    manifest_path = dev_dir / "manifest.json"
    config = processing_config(args)

    if args.rebuild_index:
        if not index_path.is_file():
            raise SystemExit(f"Не найден главный индекс: {index_path}. Сначала выполните обычную проверку или обработку.")
        try:
            master_index = json.loads(index_path.read_text(encoding="utf-8"))
        except (OSError, ValueError, TypeError) as exc:
            raise SystemExit(f"Не удалось прочитать главный индекс {index_path}: {exc}")
        bounds_index = master_index.get("track_bounds")
        if not isinstance(bounds_index, dict) or not bounds_index:
            raise SystemExit("В главном index.json нет track_bounds. Выполните --check для обновления геометрии.")
        write_tracks_bounds_index(tracks_index_output, bounds_index)
        print(f"TRACK_BOUNDS_INDEX: {len(bounds_index)} GPX")
        print("Файл:", tracks_index_output)
        print("GPX и DEM повторно не читались.")
        return

    manifest_started = time.perf_counter()
    manifest = load_track_manifest(data_js_files, project_root)
    referenced = manifest["tracks"]
    if not referenced:
        raise SystemExit("В переданных JS-файлах не найдено ни одной ссылки на GPX.")

    tracks_root = project_root / "tracks"
    all_paths = {
        path.relative_to(project_root).as_posix(): path
        for path in tracks_root.rglob("*.gpx")
    } if tracks_root.is_dir() else {}
    all_gpx = set(all_paths)
    add_timing(timings, "js_manifest_and_file_discovery_seconds", manifest_started)

    missing = sorted(set(referenced) - all_gpx)
    source_paths = {gpx_path: all_paths[gpx_path] for gpx_path in referenced if gpx_path in all_paths}
    if missing:
        print("Отсутствующие GPX:")
        for name in missing[:100]:
            print("  -", name)
        raise SystemExit("Сначала устраните отсутствующие GPX: массовая обработка остановлена.")

    unreferenced = sorted(all_gpx - set(referenced))
    duplicate_references = {
        path: count for path, count in sorted(manifest["reference_counts"].items()) if count > 1
    }

    source_metadata = {}
    segment_counts = {}
    track_bounds = {}
    invalid_coordinate_counts = {}
    geometry_errors = []
    geometry_cache = {}
    cache_geometry_for_processing = not (args.manifest_only or args.check)
    scan_names = sorted(all_gpx)
    scan_progress = ProgressBar("Проверка GPX", len(scan_names))
    scan_progress.update(0, scan_names[0] if scan_names else "")
    try:
        for number, gpx_relative_path in enumerate(scan_names, 1):
            path = all_paths[gpx_relative_path]
            try:
                parse_started = time.perf_counter()
                parts, invalid_points, bounds = parse_gpx_parts(path)
                add_timing(timings, "gpx_xml_parse_seconds", parse_started)
                if bounds is None:
                    raise ValueError("нет корректных trkpt/rtept")
                track_bounds[gpx_relative_path] = bounds
                invalid_coordinate_counts[gpx_relative_path] = invalid_points
                segment_counts[gpx_relative_path] = len(parts)
                hash_started = time.perf_counter()
                source_metadata[gpx_relative_path] = source_file_metadata(path)
                add_timing(timings, "source_sha256_seconds", hash_started)
                if cache_geometry_for_processing and gpx_relative_path in referenced:
                    geometry_cache[gpx_relative_path] = (parts, invalid_points)
            except (ET.ParseError, OSError, ValueError, KeyError) as exc:
                geometry_errors.append(f"{gpx_relative_path}: {type(exc).__name__}: {exc}")
            next_name = scan_names[number] if number < len(scan_names) else "Готово"
            scan_progress.update(number, next_name)
    finally:
        scan_progress.finish()

    data_js_display = manifest["data_js"]
    manifest_document = {
        "schema": "o-maps-track-manifest-v2",
        "generated_at": now_iso(),
        "data_js": data_js_display,
        "js_records": manifest["records_count"],
        "gpx_references": manifest["gpx_reference_count"],
        "unique_gpx_references": len(referenced),
        "gpx_files_found": len(all_gpx),
        "gpx_files_with_bounds": len(track_bounds),
        "missing_gpx": missing,
        "unreferenced_gpx": unreferenced,
        "external_gpx_references": manifest["external_gpx"],
        "duplicate_gpx_references": duplicate_references,
        "geometry_errors": geometry_errors,
        "invalid_coordinate_points": {
            key: invalid_coordinate_counts[key]
            for key in sorted(invalid_coordinate_counts)
            if invalid_coordinate_counts[key]
        },
        "single_segment_files": sum(1 for value in segment_counts.values() if value == 1),
        "multi_segment_files": sum(1 for value in segment_counts.values() if value > 1),
        "zero_segment_files": sum(1 for value in segment_counts.values() if value == 0),
        "track_bounds": {key: track_bounds[key] for key in sorted(track_bounds)},
        "tracks": [
            {
                "gpx": gpx_path,
                "bounds": track_bounds.get(gpx_path),
                "invalid_coordinate_points": invalid_coordinate_counts.get(gpx_path, 0),
                "segments_count": segment_counts.get(gpx_path),
                "full_profile_eligible": segment_counts.get(gpx_path) == 1,
                "source_file": source_metadata.get(gpx_path),
                "references": referenced[gpx_path],
            }
            for gpx_path in sorted(referenced)
        ],
    }
    dev_dir.mkdir(parents=True, exist_ok=True)
    manifest_write_started = time.perf_counter()
    write_json(manifest_path, manifest_document, pretty=True)
    add_timing(timings, "manifest_write_seconds", manifest_write_started)

    print(f"JS-файлов данных: {len(data_js_display)}")
    print(f"Записей в JS-массивах: {manifest['records_count']}")
    print(f"Ссылок на GPX: {manifest['gpx_reference_count']}")
    print(f"Уникальных GPX: {len(referenced)}")
    print(f"GPX на диске: {len(all_gpx)}; bounding box рассчитан: {len(track_bounds)}")
    print(f"Один сегмент: {manifest_document['single_segment_files']}; несколько сегментов: {manifest_document['multi_segment_files']}")
    print(f"Отсутствующих GPX: {len(missing)}; неиспользуемых GPX: {len(unreferenced)}")
    print(f"Повторных ссылок на один GPX: {len(duplicate_references)}; ошибок геометрии: {len(geometry_errors)}")

    if unreferenced:
        print("\nНе используются в JS (но остаются в TRACK_BOUNDS_INDEX):")
        for name in unreferenced[:30]:
            print("  -", name)
        if len(unreferenced) > 30:
            print(f"  ... ещё {len(unreferenced) - 30}")

    if duplicate_references:
        print("\nGPX используются в нескольких JS-записях:")
        for name, count in list(duplicate_references.items())[:30]:
            print(f"  - {name}: {count} ссылок")

    if geometry_errors:
        print("\nОшибки чтения геометрии:")
        for error in geometry_errors[:50]:
            print("  -", error)
        raise SystemExit("Индексы не обновлены: сначала исправьте ошибки геометрии GPX.")

    previous_entries = load_previous_entries(index_path)
    entries_by_path = {
        gpx_path: old_entry
        for gpx_path, old_entry in previous_entries.items()
        if gpx_path in all_gpx
    }
    index_referenced = dict(referenced)
    preserve_unselected = args.data_js is not None and not args.cleanup_stale
    if preserve_unselected:
        for gpx_path, old_entry in entries_by_path.items():
            if gpx_path not in index_referenced:
                index_referenced[gpx_path] = old_entry.get("references") or []

    if args.manifest_only or args.check:
        index_document = build_index_document(
            index_referenced, source_metadata, segment_counts, entries_by_path,
            config, args, data_js_display, track_bounds,
        )
        write_json(index_path, index_document, pretty=True)
        write_tracks_bounds_index(tracks_index_output, index_document["track_bounds"])
        print("Проверка завершена; DEM не открывалась.")
        print("Манифест:", manifest_path)
        print("Главный индекс:", index_path)
        print("Пространственный индекс:", tracks_index_output)
        return

    selected = args.gpx or args.only
    if selected:
        names = resolve_selected_paths(selected, referenced)
    else:
        names = list(referenced)
    if args.max_files:
        names = names[:args.max_files]
    if not names:
        raise SystemExit("Нет GPX для обработки.")

    previous_checkpoint = load_checkpoint(checkpoint_path)
    resumed = checkpoint_can_resume(previous_checkpoint, config, names, force=args.force)
    if resumed:
        for gpx_relative_path in previous_checkpoint.get("completed_files", []):
            if gpx_relative_path not in names:
                continue
            recovered = recover_entry_from_checkpoint(
                gpx_relative_path,
                referenced[gpx_relative_path],
                source_metadata[gpx_relative_path],
                segment_counts[gpx_relative_path],
                config,
                dev_dir,
            )
            if recovered is not None:
                entries_by_path[gpx_relative_path] = recovered

    unchanged = []
    migrated = []
    public_rebuilt = []
    to_process = []
    cache_progress = ProgressBar("Проверка результатов", len(names))
    cache_progress.update(0, names[0] if names else "")
    cache_started = time.perf_counter()
    try:
        for number, gpx_relative_path in enumerate(names, 1):
            source = source_metadata[gpx_relative_path]
            refs = referenced[gpx_relative_path]
            dev_relative = profile_relative_path(gpx_relative_path)
            public_relative = profile_relative_path(gpx_relative_path)
            dev_path = output_path(dev_dir, dev_relative)
            public_path = output_path(public_dir, public_relative)
            old = entries_by_path.get(gpx_relative_path)
            fresh = bool(
                old
                and old.get("processing_config") == config
                and same_source_file(old.get("source_file"), source)
                and old.get("segments_count") == segment_counts[gpx_relative_path]
                and dev_path.is_file()
                and old.get("status") not in ("error", "stale", "not_generated")
            ) and not args.force

            if fresh:
                try:
                    dev_document = json.loads(dev_path.read_text(encoding="utf-8"))
                    if dev_document.get("schema") != DEV_SCHEMA_VERSION:
                        fresh = False
                    else:
                        if dev_document.get("references") != refs or dev_document.get("source_file") != source:
                            dev_document["references"] = refs
                            dev_document["source_file"] = source
                            write_json(dev_path, dev_document, pretty=True)
                        public_current = False
                        if public_path.is_file():
                            try:
                                public_existing = json.loads(public_path.read_text(encoding="utf-8"))
                                public_current = public_existing.get("schema") == PUBLIC_SCHEMA_VERSION
                            except (OSError, ValueError, TypeError):
                                public_current = False
                        if not public_current:
                            write_json(public_path, build_public_document(dev_document), pretty=False)
                            public_rebuilt.append(gpx_relative_path)
                        unchanged.append(gpx_relative_path)
                        entry = dict(old)
                        entry["references"] = refs
                        entry["source_file"] = source
                        entry["dev_file"] = dev_relative
                        entry["public_file"] = public_relative
                        entry["needs_regeneration"] = False
                        entries_by_path[gpx_relative_path] = entry
                except (OSError, ValueError, TypeError):
                    fresh = False

            if not fresh:
                # Never leave a public profile that belongs to a changed source/config.
                # Keep the old full dev file for diagnosis; it is marked stale in index.json.
                if old and not args.force:
                    old_source_matches = same_source_file(old.get("source_file"), source)
                    old_config_matches = old.get("processing_config") == config
                    if (not old_source_matches or not old_config_matches or not dev_path.is_file()) and public_path.is_file():
                        public_path.unlink()
                migrated_result = None
                if not args.no_legacy_migration and not args.force:
                    migrated_result = try_migrate_legacy_single(
                        gpx_relative_path, refs, source, config, legacy_dir
                    )
                if migrated_result:
                    dev_document, public_document = migrated_result
                    entry = {
                        "gpx": gpx_relative_path,
                        "references": refs,
                        "source_file": source,
                        "segments_count": 1,
                        "full_profile_available": True,
                        "dev_file": dev_relative,
                        "public_file": public_relative,
                        "summary": dev_document.get("summary"),
                        "quality": dev_document.get("quality"),
                        "status": "ok",
                        "processing_config": config,
                        "needs_regeneration": False,
                        "migrated_from_legacy": True,
                    }
                    write_json(dev_path, dev_document, pretty=True)
                    write_json(public_path, public_document, pretty=False)
                    entries_by_path[gpx_relative_path] = entry
                    migrated.append(gpx_relative_path)
                else:
                    to_process.append(gpx_relative_path)
            next_name = names[number] if number < len(names) else "Готово"
            cache_progress.update(number, next_name)
    finally:
        cache_progress.finish()
        add_timing(timings, "cache_validation_and_migration_seconds", cache_started)

    # Keep only parsed geometry that will actually be processed. This avoids
    # reparsing GPX XML while limiting the lifetime of the in-memory cache.
    geometry_cache = {
        gpx_path: geometry_cache[gpx_path]
        for gpx_path in to_process
        if gpx_path in geometry_cache
    }
    if geometry_cache:
        print(
            f"Геометрия подготовлена заранее для {len(geometry_cache)} GPX; "
            "повторное чтение XML при расчёте не потребуется."
        )

    elapsed_offset = float(previous_checkpoint.get("elapsed_seconds") or 0.0) if resumed else 0.0
    if resumed:
        print(
            f"Возобновление предыдущего запуска: готовые результаты проверены; "
            f"осталось пересчитать {len(to_process)} GPX."
        )
    else:
        print(
            f"Без пересчёта DEM: {len(unchanged)}; перенесено из старого каталога: {len(migrated)}; "
            f"требуется расчёт: {len(to_process)}."
        )

    results = []
    errors = []
    completed_names = set(unchanged) | set(migrated)
    attempted_names = []
    run_started = time.monotonic()
    run_started_at = now_iso()

    def elapsed_total():
        return elapsed_offset + (time.monotonic() - run_started)

    last_completed_gpx = None
    if resumed and previous_checkpoint.get("last_completed_gpx") in completed_names:
        last_completed_gpx = previous_checkpoint.get("last_completed_gpx")
    elif completed_names:
        last_completed_gpx = next((name for name in reversed(names) if name in completed_names), None)
    current_gpx = None
    completed_since_index_save = 0

    def save_checkpoint(status, current=None):
        checkpoint_started = time.perf_counter()
        checkpoint = {
            "schema": CHECKPOINT_SCHEMA_VERSION,
            "status": status,
            "updated_at": now_iso(),
            "run_started_at": run_started_at,
            "processing_config": config,
            "requested_files": list(names),
            "completed_files": [name for name in names if name in completed_names],
            "attempted_files": list(attempted_names),
            "pending_files": [name for name in names if name not in completed_names],
            "last_completed_gpx": last_completed_gpx,
            "current_gpx": current,
            "completed_count": len(completed_names),
            "total_count": len(names),
            "elapsed_seconds": round(elapsed_total(), 1),
            "resumed_from_checkpoint": bool(resumed),
        }
        write_json(checkpoint_path, checkpoint, pretty=True)
        add_timing(timings, "checkpoint_write_seconds", checkpoint_started)

    def save_index_snapshot(write_bounds_index=False):
        index_started = time.perf_counter()
        document = build_index_document(
            index_referenced, source_metadata, segment_counts, entries_by_path,
            config, args, data_js_display, track_bounds,
        )
        write_json(index_path, document, pretty=True)
        add_timing(timings, "index_snapshot_seconds", index_started)
        if write_bounds_index:
            tracks_index_started = time.perf_counter()
            write_tracks_bounds_index(tracks_index_output, document["track_bounds"])
            add_timing(timings, "tracks_index_js_write_seconds", tracks_index_started)
        return document

    def save_report_and_csv(status, index_document=None):
        if index_document is None:
            index_document = save_index_snapshot()
        final_entries = index_document["tracks"]
        csv_started = time.perf_counter()
        write_summary_csv(summary_path, final_entries)
        add_timing(timings, "summary_csv_write_seconds", csv_started)
        status_counts = {}
        for entry in final_entries:
            item_status = entry.get("status", "unknown")
            status_counts[item_status] = status_counts.get(item_status, 0) + 1
        report = build_run_report(
            status, data_js_display, project_root, dev_dir, public_dir, args,
            config, names, results, unchanged, migrated, public_rebuilt,
            completed_names, resumed, elapsed_total(), status_counts,
            missing, unreferenced, len(track_bounds), tracks_index_output,
            geometry_errors, duplicate_references,
        )
        report["attempted_files"] = attempted_names
        report["pending_files"] = [name for name in names if name not in completed_names]
        report["last_completed_gpx"] = last_completed_gpx
        report["current_gpx"] = current_gpx
        timing_snapshot = {key: round(value, 3) for key, value in timings.items()}
        timing_snapshot["total_wall_seconds_before_report_write"] = round(
            time.perf_counter() - overall_started, 3
        )
        report["timings"] = timing_snapshot
        report["timings_note"] = (
            "Стадии измеряются отдельно; cache_validation_and_migration включает "
            "проверку и возможное восстановление публичных файлов. "
            "total_wall_seconds_before_report_write включает подготовку, обработку "
            "и CSV, но не финальную запись самого report.json. "
            "dem_window_read_seconds входит в dem_sampling_seconds и отдельно "
            "показывает суммарное время чтения окон растра."
        )
        write_json(report_path, report, pretty=True)

    # Initial snapshots preserve previous results if the process stops during DEM open.
    index_document = save_index_snapshot(write_bounds_index=True)
    save_checkpoint("running")

    progress = None
    try:
        if to_process:
            env_options = {
                "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",
                "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".tif,.tiff",
                "GDAL_HTTP_VERSION": "2",
                "GDAL_HTTP_MULTIRANGE": "YES",
                "GDAL_HTTP_MERGE_CONSECUTIVE_RANGES": "YES",
                "VSI_CACHE": "TRUE",
                "VSI_CACHE_SIZE": "50000000",
            }
            print("Подключение к DEM...")
            with rasterio.Env(**env_options):
                dem_open_started = time.perf_counter()
                with rasterio.open(args.dem) as dataset:
                    if dataset.count < 1:
                        raise RuntimeError("В DEM нет растровых каналов.")
                    if dataset.crs is None:
                        raise RuntimeError("У DEM отсутствует CRS.")
                    print("DEM:", dataset.crs, "| resolution:", dataset.res, "| dtype:", dataset.dtypes[0])
                    print("Scale metadata:", dataset.scales, "(не применяется)")
                    print("Vertical datum:", DEM_VERTICAL_DATUM)
                    add_timing(timings, "dem_open_and_metadata_seconds", dem_open_started)

                    initial_done = len(unchanged) + len(migrated)
                    progress = ProgressBar(
                        "Расчёт DEM", len(names), initial_done=initial_done,
                        elapsed_offset=elapsed_offset,
                    )
                    progress.update(initial_done, to_process[0])
                    try:
                        for number, gpx_relative_path in enumerate(to_process, 1):
                            path = source_paths[gpx_relative_path]
                            attempted_names.append(gpx_relative_path)
                            current_gpx = gpx_relative_path
                            save_checkpoint("running", current=current_gpx)
                            try:
                                cached_geometry = geometry_cache.pop(gpx_relative_path, None)
                                entry, dev_document, public_document = process_one_gpx(
                                    gpx_relative_path,
                                    path,
                                    referenced[gpx_relative_path],
                                    dataset,
                                    args,
                                    source_metadata[gpx_relative_path],
                                    parsed_parts=cached_geometry[0] if cached_geometry else None,
                                    invalid_points=cached_geometry[1] if cached_geometry else 0,
                                    timings=timings,
                                )
                                entry["processing_config"] = config
                                entry["needs_regeneration"] = False
                                dev_path = output_path(dev_dir, entry["dev_file"])
                                public_path = output_path(public_dir, entry["public_file"])
                                dev_write_started = time.perf_counter()
                                write_json(dev_path, dev_document, pretty=True)
                                add_timing(timings, "dev_json_write_seconds", dev_write_started)
                                public_write_started = time.perf_counter()
                                write_json(public_path, public_document, pretty=False)
                                add_timing(timings, "public_json_write_seconds", public_write_started)
                                entries_by_path[gpx_relative_path] = entry
                                results.append(entry)
                                completed_names.add(gpx_relative_path)
                                last_completed_gpx = gpx_relative_path
                            except KeyboardInterrupt:
                                raise
                            except Exception as exc:
                                error = {
                                    "gpx": gpx_relative_path,
                                    "references": referenced[gpx_relative_path],
                                    "source_file": source_metadata[gpx_relative_path],
                                    "segments_count": segment_counts[gpx_relative_path],
                                    "full_profile_available": False,
                                    "dev_file": profile_relative_path(gpx_relative_path),
                                    "public_file": profile_relative_path(gpx_relative_path),
                                    "summary": None,
                                    "quality": None,
                                    "status": "error",
                                    "processing_config": config,
                                    "needs_regeneration": True,
                                    "error": f"{type(exc).__name__}: {exc}",
                                }
                                entries_by_path[gpx_relative_path] = error
                                results.append(error)
                                errors.append(error)

                            # Per-file JSON and checkpoint are durable immediately.
                            # The large master index is rewritten in batches to avoid
                            # serializing the entire collection after every GPX.
                            completed_since_index_save += 1
                            done = initial_done + number
                            if completed_since_index_save >= INDEX_SAVE_EVERY or done >= len(names):
                                index_document = save_index_snapshot()
                                completed_since_index_save = 0
                            current_gpx = None
                            save_checkpoint("running")
                            next_name = to_process[number] if number < len(to_process) else "Готово"
                            progress.update(done, next_name)
                    finally:
                        progress.finish()
        else:
            print("Все выбранные GPX уже рассчитаны или перенесены. DEM не открывается.")
    except KeyboardInterrupt:
        if progress is not None:
            progress.finish()
        index_document = save_index_snapshot()
        save_checkpoint("interrupted", current=current_gpx)
        save_report_and_csv("interrupted", index_document)
        print("\nВыполнение прервано. Все ранее завершённые GPX сохранены.")
        if current_gpx:
            print(f"Текущий файл ({current_gpx}) при следующем запуске будет обработан заново.")
        print(f"Готово: {len(completed_names)} из {len(names)}; осталось: {len(names) - len(completed_names)}.")
        print("При следующем запуске неизменившиеся результаты будут пропущены.")
        print("Контрольная точка:", checkpoint_path)
        return

    if errors:
        print(f"Ошибки обработки: {len(errors)}")
        for error in errors[:20]:
            print(f"  {error['gpx']}: {error['error']}")
        if len(errors) > 20:
            print(f"  ... ещё {len(errors) - 20} ошибок; полный список находится в report.json")

    # Remove files for GPX that disappeared from the complete JS reference set.
    # Cleanup is disabled for partial runs to avoid deleting unselected outputs.
    full_run = not selected and not args.max_files and (args.data_js is None or args.cleanup_stale)
    if full_run:
        for old_gpx in set(previous_entries) - set(referenced):
            try:
                old_relative = profile_relative_path(old_gpx)
                old_dev = output_path(dev_dir, old_relative)
                old_public = output_path(public_dir, old_relative)
                if old_dev.is_file():
                    old_dev.unlink()
                if old_public.is_file():
                    old_public.unlink()
            except (ValueError, OSError):
                pass

    index_document = save_index_snapshot()
    final_status = "completed_with_errors" if errors else "completed"
    save_checkpoint(final_status)
    save_report_and_csv(final_status, index_document)

    final_entries = index_document["tracks"]
    print("\nИТОГО")
    print(f"В индексе: {len(final_entries)} GPX")
    print(f"Полные профили (1 сегмент): {sum(1 for row in final_entries if row.get('full_profile_available'))}")
    print(f"Сводная информация (несколько сегментов): {sum(1 for row in final_entries if row.get('summary') is not None and not row.get('full_profile_available'))}")
    print(f"Требуют пересчёта: {sum(1 for row in final_entries if row.get('needs_regeneration'))}")
    print("Полные данные:", dev_dir)
    print("Данные сайта:", public_dir)
    print("Главный индекс:", index_path)
    print("Пространственный индекс:", tracks_index_output)
    print("Сводная таблица:", summary_path)
    print("Отчёт:", report_path)
    print("Контрольная точка:", checkpoint_path)
    print("\nВРЕМЯ ПО ЭТАПАМ (сек)")
    for key in (
        "js_manifest_and_file_discovery_seconds",
        "gpx_xml_parse_seconds",
        "source_sha256_seconds",
        "manifest_write_seconds",
        "cache_validation_and_migration_seconds",
        "dem_open_and_metadata_seconds",
        "geometry_resampling_seconds",
        "dem_sampling_seconds",
        "dem_window_read_seconds",
        "profile_and_summary_seconds",
        "dev_json_write_seconds",
        "public_json_write_seconds",
        "index_snapshot_seconds",
        "tracks_index_js_write_seconds",
        "checkpoint_write_seconds",
        "summary_csv_write_seconds",
    ):
        print(f"{key}: {timings[key]:.3f}")
    print(f"total_wall_seconds_before_report_write: {time.perf_counter() - overall_started:.3f}")


if __name__ == "__main__":
    main()
