#!/usr/bin/env python3
"""Очищает GPX, сохраняя координаты и высоту без переформатирования XML.

По умолчанию исходные файлы перезаписываются. С --target результат записывается
в отдельную папку с сохранением имён файлов и структуры подпапок.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Element:
    name: str
    start: int
    open_end: int
    end: int = 0
    children: list["Element"] = field(default_factory=list)
    parent: "Element | None" = None


_NAME_RE = re.compile(rb"^<\s*([^\s/>]+)")
_ATTR_RE = re.compile(rb"""([^\s=/>]+)(\s*=\s*)(?:"[^"]*"|'[^']*')""")


def _tag_end(data: bytes, start: int) -> int:
    quote = None
    i = start + 1
    while i < len(data):
        byte = data[i]
        if quote:
            if byte == quote:
                quote = None
        elif byte in (34, 39):
            quote = byte
        elif byte == 62:
            return i + 1
        i += 1
    raise ValueError("Незакрытый XML-тег")


def _scan_xml(data: bytes) -> Element:
    root = None
    stack = []
    i, n = 0, len(data)
    while True:
        start = data.find(b"<", i)
        if start < 0:
            break
        if data.startswith(b"<!--", start):
            end = data.find(b"-->", start + 4)
            if end < 0:
                raise ValueError("Незакрытый XML-комментарий")
            i = end + 3
            continue
        if data.startswith(b"<![CDATA[", start):
            end = data.find(b"]]>", start + 9)
            if end < 0:
                raise ValueError("Незакрытый CDATA-блок")
            i = end + 3
            continue
        if data.startswith(b"<?", start):
            end = data.find(b"?>", start + 2)
            if end < 0:
                raise ValueError("Незакрытая XML-инструкция")
            i = end + 2
            continue
        if data.startswith(b"<!", start):
            quote, depth, j = None, 0, start + 2
            while j < n:
                b = data[j]
                if quote:
                    if b == quote:
                        quote = None
                elif b in (34, 39):
                    quote = b
                elif b == 91:
                    depth += 1
                elif b == 93:
                    depth = max(0, depth - 1)
                elif b == 62 and depth == 0:
                    break
                j += 1
            if j >= n:
                raise ValueError("Незакрытая XML-декларация")
            i = j + 1
            continue

        end = _tag_end(data, start)
        token = data[start:end]
        if token.startswith(b"</"):
            match = re.match(rb"</\s*([^\s>]+)", token)
            if not match or not stack:
                raise ValueError("Некорректная закрывающая XML-тег")
            name = match.group(1).decode("utf-8")
            node = stack.pop()
            if node.name != name:
                raise ValueError(f"Несовпадающие XML-теги: {node.name} и {name}")
            node.end = end
        else:
            match = _NAME_RE.match(token)
            if not match:
                raise ValueError("Некорректный открывающий XML-тег")
            name = match.group(1).decode("utf-8")
            parent = stack[-1] if stack else None
            node = Element(name, start, end, parent=parent)
            if parent:
                parent.children.append(node)
            elif root is None:
                root = node
            else:
                raise ValueError("В XML найдено несколько корневых элементов")
            if token.rstrip().endswith(b"/>"):
                node.end = end
            else:
                stack.append(node)
        i = end

    if stack:
        raise ValueError(f"Не закрыт XML-тег: {stack[-1].name}")
    if root is None:
        raise ValueError("Не найден корневой XML-элемент")
    return root


def _local(name: str) -> str:
    return name.rsplit(":", 1)[-1]


def _allowed(parent: str, child: str) -> bool:
    # Описание сохраняем независимо от того, в каком элементе GPX оно находится.
    if _local(child) == "desc":
        return True

    rules = {
        "gpx": {"metadata", "wpt", "trk", "rte"},
        # Название и метаданные самого трека сохраняем.
        "trk": {"name", "type", "metadata", "trkseg"},
        "trkseg": {"trkpt"},
        "rte": {"name", "rtept"},
        "trkpt": {"ele"},
        "rtept": {"ele"},
    }
    return _local(child) in rules.get(_local(parent), set())


def _attribute_edits(data: bytes, node: Element):
    tag = data[node.start:node.open_end]
    match = _NAME_RE.match(tag)
    if not match:
        return []
    edits = []
    for attr in _ATTR_RE.finditer(tag, match.end()):
        name = attr.group(1).decode("utf-8", errors="replace")
        if _local(name) not in {"lat", "lon"}:
            edits.append((node.start + attr.start(), node.start + attr.end(), b""))
    return edits


def _collect_edits(data: bytes, root: Element):
    edits, point_count = [], 0

    def visit(node):
        nonlocal point_count
        node_name = _local(node.name)
        # Метаданные и waypoint (в том числе POI) сохраняем целиком.
        if node_name in {"metadata", "wpt"}:
            return
        if node_name in {"trkpt", "rtept"}:
            point_count += 1
            edits.extend(_attribute_edits(data, node))
        for child in node.children:
            if _allowed(node.name, child.name):
                visit(child)
            else:
                edits.append((child.start, child.end, b""))

    for child in root.children:
        if _allowed(root.name, child.name):
            visit(child)
        else:
            edits.append((child.start, child.end, b""))
    return edits, point_count


def clean_gpx(source: Path, destination: Path):
    original = source.read_bytes()
    root = _scan_xml(original)
    edits, points = _collect_edits(original, root)
    if not edits:
        return False, points

    result = bytearray(original)
    for start, end, replacement in sorted(edits, key=lambda item: item[0], reverse=True):
        result[start:end] = replacement

    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(
        prefix=destination.name + ".", suffix=".tmp", dir=str(destination.parent)
    )
    try:
        with os.fdopen(fd, "wb") as temp:
            temp.write(result)
            temp.flush()
            os.fsync(temp.fileno())
        os.replace(temp_name, destination)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
    return True, points


def collect_files(source: Path):
    if source.is_file():
        if source.suffix.lower() != ".gpx":
            raise ValueError("Нужно указать GPX-файл.")
        return [source]
    if source.is_dir():
        return sorted(p for p in source.rglob("*") if p.is_file() and p.suffix.lower() == ".gpx")
    raise FileNotFoundError(f"Не найден файл или папка: {source}")


def progress(done: int, total: int, width: int = 32):
    filled = int(width * done / total)
    bar = "#" * filled + "-" * (width - filled)
    print(f"\r[{bar}] {done}/{total} ({done * 100 // total:3d}%)", end="", flush=True)
    if done == total:
        print()


def main():
    parser = argparse.ArgumentParser(description="Очищает GPX без изменения неизменяемых частей XML.")
    parser.add_argument("input", type=Path, help="GPX-файл или папка с подпапками")
    parser.add_argument("--target", type=Path, help="папка для результата; без неё исходники перезаписываются")
    args = parser.parse_args()

    source = args.input.expanduser().resolve()
    target = args.target.expanduser().resolve() if args.target else None
    try:
        files = collect_files(source)
        if not files:
            print("GPX-файлы не найдены.")
            return 1
        if target is not None:
            if source.is_dir() and (target == source or source in target.parents):
                raise ValueError("Целевая папка не должна совпадать с исходной или находиться внутри неё.")
            target.mkdir(parents=True, exist_ok=True)

        changed = errors = 0
        for i, file_path in enumerate(files, 1):
            relative = file_path.name if source.is_file() else file_path.relative_to(source)
            destination = file_path if target is None else target / relative
            try:
                was_changed, _ = clean_gpx(file_path, destination)
                changed += int(was_changed)
            except (OSError, ValueError) as error:
                errors += 1
                print(f"\nОшибка: {relative}: {error}", file=sys.stderr)
            progress(i, len(files))

        print(f"Файлов обработано: {len(files)}")
        print(f"Файлов изменено: {changed}")
        print(f"Ошибок: {errors}" if errors else "Ошибок: нет")
        return 1 if errors else 0
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
