#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
azimut.py — скачивает выпуски журнала «Азимут» с сайта ФСОР и создаёт
локальный индекс для O-Maps.

Источник:
  https://rufso.ru/журнал-азимут-по-номерам/

Основные режимы (можно запускать отдельно):
  --download  скачать все найденные PDF в каталог «external/azimut» и записать
              начальный azimut-index.json со ссылками на выпуски ФСОР;
  --index     собрать публикационные JSON и обложки из уже готовых
              технических кэшей .azimut-index/; OCR и извлечение текста
              не запускаются;
  --covers    принудительно перегенерировать обложки из локальных PDF,
              без OCR и переиндексации.

Без --download и --index выполняются оба основных этапа последовательно.
Если заданы оба ключа — также выполняются оба этапа. --covers запускается отдельно.

Безопасность и кэши:
  * если для опубликованного выпуска нет PDF или кэша, готовые JSON и обложки
    не изменяются (сообщение «СТОП»);
  * недостающий кэш восстанавливается из azimut-fulltext-ГОД.json, если PDF тот же.

Возобновление работы:
  * существующие корректные PDF повторно не скачиваются (если нет --force);
  * после каждого выпуска обновляется manifest и краткий azimut-index.json;
  * готовый технический индекс выпуска сохраняется отдельно в .azimut-index/
    и повторно не строится, если PDF не изменился (если нет --reindex);
  * при прерывании повторный запуск продолжает с первого незавершённого выпуска;
  * --index использует только готовые технические кэши .azimut-index/ и
    существующие PDF для рендеринга обложек; OCR не запускается;
  * обычный запуск скачивает новые PDF и извлекает текст/OCR только для тех
    выпусков, у которых ещё нет подходящего технического кэша;
  * повторная обработка всех выпусков выполняется только с --reindex;
  * выборочная обработка выполняется через --issue (только выбранные PDF),
    причём публикационные JSON после этого пересобираются целиком из кэшей.

Архитектура выходных данных:
  * azimut-index.json — краткий индекс для сайта: сведения о выпусках,
    распознанные статьи, ссылки на PDF, файл полнотекстового индекса нужного
    года и путь к обложке выпуска;
  * azimut-fulltext-YYYY.json — полнотекстовый индекс только за один год,
    со страницами и OCR-текстом; эти файлы можно загружать по требованию;
  * covers/azimut_ГОД_НОМЕР_thumb.jpg — изображения первых страниц выпусков;
    при совпадении года и номера добавляется короткий хеш;
  * --width/--height задают максимальную рамку обложки с сохранением пропорций;
    по умолчанию ширина — 240 px, как в прежней версии;
  * --index готовые обложки не меняет, создаёт только недостающие (правая
    половина разворота, высота 340 px); заменить обложку — --covers --issue ID;
  * --coverpart left/right выбирает соответствующую половину горизонтального
    разворота; положение сгиба уточняется по свободной вертикальной полосе.
    На вертикальных страницах обложка остаётся целой.
  * azimut-manifest.json и .azimut-index/*.json — технические файлы скрипта.

Все JSON-файлы записываются в читаемом формате с отступами. В техническом
индексе и опубликованных индексах сохраняются параметры OCR; фактические
настройки и оценки автоподбора доступны по страницам.

Защита ручных правок JSON:
  * строку, которую нельзя случайно перегенерировать, помечайте комментарием
    вида // ! ручная правка после её значения;
  * перед перезаписью или удалением такого файла скрипт запросит подтверждение;
  * при отказе (или недоступном вводе) файл останется без изменений;
  * при чтении скрипт игнорирует // ! вне строковых значений JSON.

Полнотекстовые данные хранятся в технических файлах .azimut-index/*.json
(поле pages[].text), а при публикации раскладываются по годам. Текст разбит по
страницам, поэтому результат поиска можно сразу связать со страницей PDF.
Для выпуска также сохраняются:
  * source_url — PDF на сайте ФСОР;
  * articles — названия статей и номера страниц из содержания (если удалось
    распознать оглавление);
  * pdf_page — физическая страница PDF с учётом обнаруженной нумерации;
  * url / local_url — ссылки на страницу оригинального или локального PDF.

Для извлечения текста требуется PyMuPDF:
  python -m pip install pymupdf
Для координатного OCR оглавлений и предварительной обработки требуется Pillow:
  python -m pip install pillow
OCR включён по умолчанию: без дополнительных параметров он применяется к
страницам, на которых обычное извлечение не дало достаточно текста
(менее 40 символов). Можно принудительно распознать конкретные страницы
(--issue + --ocr-pages) либо все страницы выпусков, которым требуется индексация
(--ocr-all). Уже готовые выпуски повторно не обрабатываются; для принудительного
перезапуска всех выпусков добавьте --reindex.
--ocr-auto включает адаптивный OCR: для полнотекстовых страниц сначала выполняется
один быстрый проход, а дополнительные варианты запускаются только при низком
качестве. Страницы содержания в начале выпуска дополнительно проходят отдельный,
более тщательный координатный OCR.
Рендер страницы переиспользуется между попытками. Завершённые страницы
фиксируются в .azimut-index/*.pages.ndjson, поэтому прерванный выпуск можно
продолжить с последней контрольной точки. После успешной записи технического
JSON временный постраничный файл удаляется.
Вывод Tesseract перехватывается и записывается в azimut_ocr.log рядом с PDF.
Отключить OCR можно ключом --no-ocr. --ocr-auto по умолчанию выключен.

Ключи:
  --download       только скачивание выпусков и начальный краткий индекс;
  --index          только сборка краткого и годовых JSON из готовых технических
                   кэшей, а также создание отсутствующих/устаревших обложек;
  --covers         принудительно перегенерировать обложки из локальных PDF;
                   можно сочетать с --issue для выбора отдельных выпусков;
  --width N        ширина обложки в пикселях; по умолчанию 240, если
                   --height не задан; вторая сторона рассчитывается пропорционально;
  --height N       высота обложки в пикселях; если заданы обе стороны,
                   изображение вписывается в рамку без искажения пропорций;
  --coverpart PART для горизонтального разворота взять left или right;
                   если не задано, сохраняется вся первая страница;
  --dir DIR        каталог готовых JSON и обложек (по умолчанию «azimut»);
  --pdf-dir DIR    каталог PDF, кэшей .azimut-index/ и azimut_ocr.log
                   (по умолчанию «external/azimut»; если задан только --dir,
                   всё хранится в нём, как раньше);
  --workers N      параллельных загрузок (по умолчанию 4);
  --ocr-workers N  параллельная обработка выпусков: 0 — авто по CPU/RAM (до 8), 1 — последовательно;
                    авто учитывает число CPU и свободную оперативную память;
  --force          скачивать PDF заново, даже если локальный файл уже есть;
  --reindex        заново обработать все PDF, игнорируя кэш индекса;
  --issue ID        обработать только выбранный выпуск (например, 1997_1);
                    можно повторять параметр или перечислить ID через запятую;
  --ocr-pages LIST распознать только указанные страницы PDF (например 2,3);
                    для остальных страниц использовать готовый кэш;
  --ocr-all         распознавать все страницы выпусков, требующих индексации; без --issue — все;
  --ocr-crop RECT   дополнительно распознать область для каталога статей;
                    координаты x0,y0,x1,y1 в процентах от размера страницы;
                    требует --ocr-pages или --ocr-all;
  --ocr-dpi N       разрешение OCR (по умолчанию 200);
  --ocr-psm N       режим сегментации Tesseract 0..13 (по умолчанию 3);
  --ocr-oem N       движок Tesseract 0..3 (по умолчанию 3);
  --ocr-preprocess  none, gray, otsu, threshold, invert, red, green или blue;
  --ocr-auto        адаптивный OCR: 1–4 попытки для текста, точный OCR оглавлений;
                    для оглавлений — координатное сопоставление, до 15 вариантов;
  --ocr-threshold N порог 0..255 для режима threshold (по умолчанию 170);
  --ocr            включить OCR (по умолчанию; оставлен для совместимости);
  --no-ocr         отключить OCR и использовать только текстовый слой PDF;
  --ocr-lang LANG  языки Tesseract (по умолчанию rus+eng);
  --out [FILE]     дублировать отчёт в файл FILE (без имени — azimut_out.txt);
  -h, --help       справка.

Ручные правки JSON помечайте комментарием // ! после значения в строке.
Перед перезаписью или удалением такого файла скрипт запросит подтверждение.

Примеры (из корня репозитория):
  python tools/azimut.py                     # скачать, индексировать, собрать краткий индекс, fulltext по годам и обложки
  python tools/azimut.py --download          # только скачать PDF
  python tools/azimut.py --index             # только собрать публикационные файлы из кэшей, без OCR
  python tools/azimut.py --covers            # заново создать все обложки из локальных PDF
  python tools/azimut.py --covers --coverpart right --width 240 --height 340
  python tools/azimut.py --covers --issue 1997_1 --coverpart left
  python tools/azimut.py --index --reindex    # заново обработать все выпуски
  python tools/azimut.py --index --issue 1997_0 --ocr-pages 2 --ocr-auto
  python tools/azimut.py --index --issue 1997_1 --ocr-pages 2 --ocr-auto
  python tools/azimut.py --index --issue 1997_4 --ocr-pages 8 --ocr-crop 50,0,100,100 --ocr-auto
  python tools/azimut.py --index --issue 1997_1 --ocr-all --ocr-dpi 300 --ocr-psm 6
  python tools/azimut.py --index --ocr-all --ocr-workers 8  # 8 процессов
  python tools/azimut.py --index --reindex --ocr-all --ocr-auto  # заново всё, адаптивный OCR
  python tools/azimut.py --download --force  # заново скачать все выпуски
"""

import argparse
import concurrent.futures as cf
import contextlib
import hashlib
import html
from html.parser import HTMLParser
import json
import os
import re
import shutil
import ssl
import subprocess
import tempfile
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone

ARCHIVE_URL = 'https://rufso.ru/%D0%B6%D1%83%D1%80%D0%BD%D0%B0%D0%BB-%D0%B0%D0%B7%D0%B8%D0%BC%D1%83%D1%82-%D0%BF%D0%BE-%D0%BD%D0%BE%D0%BC%D0%B5%D1%80%D0%B0%D0%BC/'
USER_AGENT = 'Mozilla/5.0 (compatible; O-Maps Azimut downloader; +https://o-maps.spb.ru/)'
BAR_WIDTH = 30
TIMEOUT = 60
RETRIES = 4
CHUNK_SIZE = 1024 * 1024
MANIFEST_NAME = 'azimut-manifest.json'
INDEX_NAME = 'azimut-index.json'
FULLTEXT_PREFIX = 'azimut-fulltext-'
CACHE_DIR = '.azimut-index'
DEFAULT_DIR = 'azimut'
DEFAULT_PDF_DIR = 'external/azimut'
# Папка PDF, технических кэшей и лога OCR. None — там же, где индексы.
_PDF_DIR = None
COVERS_DIR = 'covers'
COVER_WIDTH = 240
MANUAL_EDIT_MARKER = '// !'
_MANUAL_EDIT_DECISIONS = {}
_WORKER_LOG_STREAM = None
OCR_ADAPTIVE_VERSION = 'adaptive-fulltext-v2-toc-coordinate-v6-spread'
OCR_CHECKPOINT_VERSION = 1
OCR_FULLPAGE_CANDIDATES = (
    {'dpi': 200, 'psm': 3, 'oem': 3, 'preprocess': 'none'},
    {'dpi': 300, 'psm': 3, 'oem': 3, 'preprocess': 'gray'},
    {'dpi': 300, 'psm': 6, 'oem': 3, 'preprocess': 'gray'},
    {'dpi': 300, 'psm': 11, 'oem': 3, 'preprocess': 'otsu'},
)
OCR_RENDER_DPI = 300



def duration(seconds):
    """«14 с», «2 мин 05 с», «1 ч 03 мин»."""
    s = int(round(seconds))
    if s < 60:
        return f'{s} с'
    if s < 3600:
        return f'{s // 60} мин {s % 60:02d} с'
    return f'{s // 3600} ч {s % 3600 // 60:02d} мин'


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
        bar = '█' * full + '░' * (BAR_WIDTH - full)
        line = (f'[{bar}] {self.fmt(done, self.total)}'
                f' {frac:4.0%}  {note}{"  " if note else ""}прошло {duration(elapsed)}')
        if 0 < done < self.total:
            line += f', осталось ~{duration(elapsed / done * (self.total - done))}'
        try:
            width = shutil.get_terminal_size().columns
        except OSError:
            width = 120
        # Оставляем запас в две колонки: Windows CMD переносит строку,
        # если запись попадает в последнюю ячейку консоли.
        available = max(1, width - 2)
        line = line[:available]
        pad = max(0, min(self.width, available) - len(line))
        self.width = len(line)
        sys.stderr.write('\r' + line + ' ' * pad)
        if done == self.total:
            sys.stderr.write('\n')
            self.finished = True
        sys.stderr.flush()


class Tee:
    """stdout, который пишет и в консоль, и в файл (для --out)."""
    def __init__(self, stream, path):
        self.stream = stream
        self.file = open(path, 'w', encoding='utf-8', newline='\n')

    def write(self, s):
        self.stream.write(s)
        self.file.write(s)

    def flush(self):
        self.stream.flush()
        self.file.flush()


@contextlib.contextmanager
def capture_native_output(log_path, label):
    """Перехватывает нативные stdout/stderr (в том числе вывод Tesseract).

    PyMuPDF вызывает OCR через нативный код, поэтому перенаправления
    contextlib.redirect_stderr недостаточно: сообщения могут идти прямо
    в файловый дескриптор процесса. Здесь временно перенаправляются fd 1 и 2
    во временные файлы, а непустой вывод дописывается в отдельный лог.
    """
    captured = []
    error_info = None
    with tempfile.TemporaryFile() as stdout_tmp, tempfile.TemporaryFile() as stderr_tmp:
        sys.stdout.flush()
        sys.stderr.flush()
        saved_stdout = os.dup(1)
        saved_stderr = os.dup(2)
        try:
            os.dup2(stdout_tmp.fileno(), 1)
            os.dup2(stderr_tmp.fileno(), 2)
            try:
                yield
            except BaseException:
                error_info = sys.exc_info()
        finally:
            # Сначала сбрасываем буферы в файлы, затем возвращаем консольные fd.
            try:
                sys.stdout.flush()
                sys.stderr.flush()
            finally:
                os.dup2(saved_stdout, 1)
                os.dup2(saved_stderr, 2)
                os.close(saved_stdout)
                os.close(saved_stderr)
        stdout_tmp.seek(0)
        stderr_tmp.seek(0)
        stdout_data = stdout_tmp.read()
        stderr_data = stderr_tmp.read()
        if stdout_data:
            captured.append(('stdout', stdout_data.decode('utf-8', errors='replace')))
        if stderr_data:
            captured.append(('stderr', stderr_data.decode('utf-8', errors='replace')))

    if captured:
        os.makedirs(os.path.dirname(os.path.abspath(log_path)), exist_ok=True)
        with open(log_path, 'a', encoding='utf-8', newline='\n') as log:
            log.write(f'\n[{datetime.now().astimezone().isoformat(timespec="seconds")}] {label}\n')
            for stream_name, content in captured:
                log.write(f'--- Tesseract {stream_name} ---\n')
                log.write(content)
                if not content.endswith('\n'):
                    log.write('\n')

    if error_info:
        raise error_info[1].with_traceback(error_info[2])


def now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _atomic_replace_json(path, data):
    """Безопасная атомарная запись JSON с уникальным временным файлом.

    В Windows целевой файл может кратковременно блокироваться антивирусом,
    индексатором или редактором. os.replace повторяется несколько раз.
    """
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(
        prefix='.' + os.path.basename(path) + '.', suffix='.tmp', dir=directory
    )
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
        last_error = None
        for attempt in range(8):
            try:
                os.replace(tmp, path)
                last_error = None
                break
            except PermissionError as exc:
                last_error = exc
                if attempt < 7:
                    time.sleep(0.2 * (attempt + 1))
        if last_error is not None:
            raise PermissionError(
                f'не удалось заменить {path}: файл может быть открыт другой '
                f'программой или временно заблокирован антивирусом; закройте его и повторите запуск'
            ) from last_error
    finally:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass


def strip_manual_json_comments(source):
    """Удаляет // ! вне JSON-строк и возвращает очищенный текст с номерами строк."""
    output = []
    marked_lines = []
    in_string = False
    escaped = False
    line_number = 1
    i = 0

    while i < len(source):
        char = source[i]
        if in_string:
            output.append(char)
            if escaped:
                escaped = False
            elif char == '\\':
                escaped = True
            elif char == '"':
                in_string = False
            if char == '\n':
                line_number += 1
            i += 1
            continue

        if char == '"':
            in_string = True
            output.append(char)
            i += 1
            continue

        if source.startswith(MANUAL_EDIT_MARKER, i):
            marked_lines.append(line_number)
            while i < len(source) and source[i] != '\n':
                i += 1
            continue

        output.append(char)
        if char == '\n':
            line_number += 1
        i += 1

    return ''.join(output), marked_lines


def manual_edit_lines(path):
    try:
        with open(path, encoding='utf-8') as f:
            source = f.read()
    except (FileNotFoundError, OSError, UnicodeError):
        return []
    return strip_manual_json_comments(source)[1]


def confirm_manual_file_action(path, action='перегенерировать'):
    """Спрашивает перед изменением файла с пометками // !."""
    key = os.path.normcase(os.path.abspath(path))
    if key in _MANUAL_EDIT_DECISIONS:
        return _MANUAL_EDIT_DECISIONS[key]

    marked = manual_edit_lines(path)
    if not marked:
        return True

    print(f'\nВНИМАНИЕ: файл {path} содержит ручные правки ({MANUAL_EDIT_MARKER}).')
    shown = ', '.join(str(n) for n in marked[:20])
    if len(marked) > 20:
        shown += f' и ещё {len(marked) - 20}'
    print(f'Помеченные строки: {shown}.')

    # Пробуем запросить ответ и в IDE-консолях, где isatty() иногда
    # возвращает False, хотя input() поддерживается. Если ввода нет,
    # безопасно выбираем отказ.
    while True:
        try:
            answer = input(
                f'Действительно {action} этот файл и удалить ручные правки? [д/Н]: '
            ).strip().lower()
        except Exception:
            answer = ''

        if answer in ('д', 'да', 'y', 'yes'):
            _MANUAL_EDIT_DECISIONS[key] = True
            print('Подтверждено.')
            return True
        if answer in ('', 'н', 'нет', 'n', 'no'):
            _MANUAL_EDIT_DECISIONS[key] = False
            print('Оставляю файл без изменений.')
            return False
        print('Введите «д» или «н».')


def atomic_json(path, data):
    if not confirm_manual_file_action(path, 'перегенерировать'):
        return False
    _atomic_replace_json(path, data)
    return True


def safe_remove_json(path):
    if not os.path.exists(path):
        return True
    if not confirm_manual_file_action(path, 'удалить'):
        return False
    try:
        os.remove(path)
        return True
    except OSError as e:
        print(f'  ! не удалось удалить {path}: {e}')
        return False


def load_json(path, default=None):
    try:
        with open(path, encoding='utf-8') as f:
            source = f.read()
        clean_source, _ = strip_manual_json_comments(source)
        return json.loads(clean_source)
    except FileNotFoundError:
        return default
    except (OSError, ValueError, UnicodeError) as e:
        print(f'  ! не удалось прочитать {path}: {e}')
        return default


def available_memory_mb():
    """Оценка доступной физической памяти без обязательной зависимости psutil."""
    try:
        import psutil
        return int(psutil.virtual_memory().available / (1024 * 1024))
    except Exception:
        pass

    if os.name == 'nt':
        try:
            import ctypes

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ('dwLength', ctypes.c_ulong),
                    ('dwMemoryLoad', ctypes.c_ulong),
                    ('ullTotalPhys', ctypes.c_ulonglong),
                    ('ullAvailPhys', ctypes.c_ulonglong),
                    ('ullTotalPageFile', ctypes.c_ulonglong),
                    ('ullAvailPageFile', ctypes.c_ulonglong),
                    ('ullTotalVirtual', ctypes.c_ulonglong),
                    ('ullAvailVirtual', ctypes.c_ulonglong),
                    ('ullAvailExtendedVirtual', ctypes.c_ulonglong),
                ]

            status = MEMORYSTATUSEX()
            status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                return int(status.ullAvailPhys / (1024 * 1024))
        except Exception:
            pass

    try:
        available_pages = os.sysconf('SC_AVPHYS_PAGES')
        page_size = os.sysconf('SC_PAGE_SIZE')
        return int(available_pages * page_size / (1024 * 1024))
    except (AttributeError, OSError, ValueError):
        return None


def choose_ocr_workers(requested, jobs_count):
    """Подбирает число процессов по CPU и свободной RAM; резервирует 1,8 ГБ."""
    cpu_count = max(1, os.cpu_count() or 1)
    memory_mb = available_memory_mb()
    reserve_mb = 1800
    per_worker_mb = 700

    if memory_mb is None:
        ram_limit = 2
    else:
        ram_limit = max(1, (memory_mb - reserve_mb) // per_worker_mb)

    safe_auto = max(1, min(8, cpu_count, ram_limit))
    if requested > 0:
        selected = max(1, min(requested, max(1, jobs_count)))
        if memory_mb is not None and selected > safe_auto:
            print(
                f'ПРЕДУПРЕЖДЕНИЕ: запрошено {selected} OCR-процессов, '
                f'но по доступной памяти безопаснее около {safe_auto}. '
                f'Свободно примерно {memory_mb} МБ.'
            )
        return selected, cpu_count, memory_mb, safe_auto

    selected = max(1, min(safe_auto, max(1, jobs_count)))
    return selected, cpu_count, memory_mb, safe_auto


def page_checkpoint_signature(path, options):
    """Сигнатура совместимости промежуточного постраничного кэша."""
    return {
        'version': OCR_CHECKPOINT_VERSION,
        'algorithm': OCR_ADAPTIVE_VERSION,
        'sha256': sha256_file(path),
        'use_ocr': bool(options.get('use_ocr')),
        'tesseract_exe': options.get('tesseract_exe'),
        'ocr_lang': options.get('ocr_lang'),
        'ocr_dpi': options.get('ocr_dpi'),
        'ocr_psm': options.get('ocr_psm'),
        'ocr_oem': options.get('ocr_oem'),
        'ocr_preprocess': options.get('ocr_preprocess'),
        'ocr_threshold': options.get('ocr_threshold'),
        'ocr_pages': sorted(options.get('ocr_pages') or []),
        'ocr_all': bool(options.get('ocr_all')),
        'ocr_crop': list(options['ocr_crop']) if options.get('ocr_crop') else None,
        'ocr_auto': bool(options.get('ocr_auto')),
    }


def load_page_checkpoint(path, signature):
    """Читает постраничный NDJSON-кэш; незавершённая последняя строка игнорируется."""
    pages = {}
    if not path:
        return pages

    header = {'kind': 'meta', 'signature': signature}
    reset = not os.path.isfile(path)
    if not reset:
        try:
            with open(path, encoding='utf-8') as source:
                first_line = source.readline()
                clean, _ = strip_manual_json_comments(first_line)
                first = json.loads(clean)
                reset = first.get('kind') != 'meta' or first.get('signature') != signature
                if not reset:
                    for line in source:
                        clean, _ = strip_manual_json_comments(line)
                        if not clean.strip():
                            continue
                        try:
                            item = json.loads(clean)
                        except ValueError:
                            continue
                        if item.get('kind') == 'page':
                            try:
                                pages[int(item['pdf_page'])] = item
                            except (KeyError, TypeError, ValueError):
                                continue
        except (OSError, ValueError, UnicodeError):
            reset = True

    if reset:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='\n') as target:
            target.write(json.dumps(header, ensure_ascii=False) + '\n')
    return pages


def append_page_checkpoint(path, item):
    """Фиксирует одну завершённую страницу и немедленно сбрасывает буфер."""
    if not path:
        return
    with open(path, 'a', encoding='utf-8', newline='\n') as target:
        target.write(json.dumps(item, ensure_ascii=False, separators=(',', ':')) + '\n')
        target.flush()


def remove_page_checkpoint(path):
    if not path:
        return
    try:
        os.remove(path)
    except FileNotFoundError:
        pass
    except OSError as exc:
        print(f'  ! не удалось удалить постраничный кэш {path}: {exc}')


def append_ocr_log(path, message):
    """Пишет OCR-диагностику; в worker-процессе — в отдельный временный лог."""
    if not message:
        return
    if _WORKER_LOG_STREAM is not None:
        _WORKER_LOG_STREAM.write(message)
        if not message.endswith('\n'):
            _WORKER_LOG_STREAM.write('\n')
        _WORKER_LOG_STREAM.flush()
        return
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'a', encoding='utf-8', newline='\n') as log:
        log.write(message)
        if not message.endswith('\n'):
            log.write('\n')


def merge_worker_log(worker_log_path, folder):
    """Переносит диагностический лог завершившегося worker в общий azimut_ocr.log."""
    if not worker_log_path:
        return
    try:
        if os.path.isfile(worker_log_path):
            with open(worker_log_path, encoding='utf-8', errors='replace') as source:
                content = source.read()
            if content.strip():
                append_ocr_log(os.path.join(source_dir(folder), 'azimut_ocr.log'), content)
    except OSError as e:
        print(f'  ! не удалось объединить OCR-лог {worker_log_path}: {e}')
    finally:
        try:
            os.remove(worker_log_path)
        except OSError:
            pass


def tesseract_subprocess_env():
    """Не даёт каждому экземпляру Tesseract занимать все ядра OpenMP."""
    env = os.environ.copy()
    env['OMP_THREAD_LIMIT'] = '1'
    env['OMP_NUM_THREADS'] = '1'
    return env


def ascii_url(url):
    """Кодирует кириллицу и пробелы в адресе: urllib принимает только ASCII.

    Уже закодированные части (%D0…) не меняются.
    """
    parts = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit((
        parts.scheme,
        parts.netloc.encode('idna').decode('ascii') if not parts.netloc.isascii() else parts.netloc,
        urllib.parse.quote(parts.path, safe="/%:@!$&'()*+,;=~-._"),
        urllib.parse.quote(parts.query, safe="/%:@!$&'()*+,;=~-._?"),
        '',
    ))


# True после первой ошибки сертификата: дальше качаем через системный curl.
_USE_CURL = False


def is_certificate_error(error):
    reason = getattr(error, 'reason', error)
    return isinstance(reason, ssl.SSLCertVerificationError)


def find_curl():
    """curl, входящий в Windows, проверяет сертификаты средствами самой Windows."""
    if os.name == 'nt':
        path = os.path.join(os.environ.get('SystemRoot', r'C:\Windows'), 'System32', 'curl.exe')
        if os.path.exists(path):
            return path
    return shutil.which('curl')


def curl_to_file(url, path, timeout):
    curl = find_curl()
    if not curl:
        raise RuntimeError('Python не доверяет сертификату сайта, а программа curl не найдена')
    command = [curl, '--fail', '--location', '--silent', '--show-error',
               '--proto', '=https,http', '--connect-timeout', str(timeout),
               '--speed-limit', '1', '--speed-time', str(timeout),
               '--user-agent', USER_AGENT, '--output', path]
    if os.name == 'nt':
        # Не считать ошибкой, если сервер отзыва сертификатов недоступен.
        command.append('--ssl-revoke-best-effort')
    done = subprocess.run(command + ['--url', url], stdin=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if done.returncode:
        message = done.stderr.decode('utf-8', 'replace').strip()
        raise RuntimeError(message or f'curl завершился с кодом {done.returncode}')


def fetch_to_file(url, path, timeout=TIMEOUT):
    """Скачивает адрес в файл. Проверка сертификата никогда не отключается."""
    global _USE_CURL
    url = ascii_url(url)
    if not _USE_CURL:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as response, open(path, 'wb') as out:
                shutil.copyfileobj(response, out, CHUNK_SIZE)
            return
        except Exception as e:
            if not is_certificate_error(e):
                raise
            if not _USE_CURL:
                _USE_CURL = True
                print('  Python не доверяет сертификату сайта, скачиваю через curl.')
    curl_to_file(url, path, timeout)


def fetch_bytes(url, timeout=TIMEOUT):
    err = None
    for attempt in range(RETRIES):
        try:
            with tempfile.TemporaryDirectory() as folder:
                path = os.path.join(folder, 'page')
                fetch_to_file(url, path, timeout)
                with open(path, 'rb') as f:
                    return f.read()
        except Exception as e:
            err = e
            if attempt + 1 < RETRIES:
                time.sleep(2 + 3 * attempt)
    raise RuntimeError(f'ошибка загрузки {url}: {err}')


class ArchiveParser(HTMLParser):
    """Извлекает ссылки на PDF выпусков, сохраняя заголовок текущего года."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.heading_tag = None
        self.heading_parts = []
        self.heading = ''
        self.anchor = None
        self.items = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ('h1', 'h2', 'h3', 'h4'):
            self.heading_tag = tag
            self.heading_parts = []
        elif tag == 'a' and attrs.get('href'):
            self.anchor = {'href': attrs['href'], 'parts': []}

    def handle_data(self, data):
        if self.heading_tag:
            self.heading_parts.append(data)
        if self.anchor is not None:
            self.anchor['parts'].append(data)

    def handle_endtag(self, tag):
        if self.heading_tag == tag:
            self.heading = re.sub(r'\s+', ' ', ''.join(self.heading_parts)).strip()
            self.heading_tag = None
            self.heading_parts = []
        if tag == 'a' and self.anchor is not None:
            title = re.sub(r'\s+', ' ', ''.join(self.anchor['parts'])).strip()
            href = self.anchor['href'].strip()
            low = (href + ' ' + title).lower()
            if ('.pdf' in low or 'wp-content/uploads' in low) and (
                    'azimut' in low or 'азимут' in low):
                self.items.append({'href': href, 'title': title, 'heading': self.heading})
            self.anchor = None


def issue_year(item):
    for value in (item.get('heading', ''), item.get('title', ''), item.get('href', '')):
        m = re.search(r'\b(19\d{2}|20\d{2})\b', value)
        if m:
            return int(m.group(1))
    return None


def issue_number(item):
    title = item.get('title', '')
    low = title.lower()
    if 'специальн' in low:
        return 'special'
    if 'календар' in low:
        return 'calendar'
    m = re.search(r'(?:№|#|—|–|-|_)[\s№]*(\d{1,2})\b', title)
    if not m:
        m = re.search(r'(?:azimut[_-])(\d{1,2})[_-](?:19|20)\d{2}', item.get('href', ''), re.I)
    if not m:
        m = re.search(r'\b(\d{1,2})\b', title)
    return m.group(1) if m else 'unknown'


def safe_filename(name):
    name = urllib.parse.unquote(name)
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', name).strip(' .')
    return name or 'azimut.pdf'


def make_issue_id(year, number, url):
    base = f'{year or "unknown"}-{number or "unknown"}'
    digest = hashlib.sha1(url.encode('utf-8')).hexdigest()[:7]
    return f'{base}-{digest}'


def parse_archive_page():
    raw = fetch_bytes(ARCHIVE_URL)
    page = raw.decode('utf-8', 'replace')
    parser = ArchiveParser()
    parser.feed(page)
    found = []
    seen = set()
    for item in parser.items:
        url = urllib.parse.urljoin(ARCHIVE_URL, html.unescape(item['href']))
        if url in seen:
            continue
        seen.add(url)
        year = issue_year({**item, 'href': url})
        number = issue_number({**item, 'href': url})
        path_name = os.path.basename(urllib.parse.urlparse(url).path)
        filename = safe_filename(path_name)
        if not filename.lower().endswith('.pdf'):
            filename = safe_filename(f'Azimut_{year or ""}_{number}.pdf')
        found.append({
            'id': make_issue_id(year, number, url),
            'year': year,
            'number': number,
            'title': item['title'] or f'Журнал «Азимут» {year or ""} №{number}',
            'source_url': url,
            'local_file': filename,
            'downloaded': False,
            'indexed': False,
        })
    if not found:
        raise RuntimeError('на странице ФСОР не найдены PDF-ссылки на выпуски «Азимута»')
    # Старые выпуски первыми — так каталог и отчёт идут хронологически.
    found.sort(key=lambda x: (x.get('year') or 0, str(x.get('number', ''))))
    used_names = set()
    for item in found:
        name = item['local_file']
        if name.casefold() in used_names:
            stem, ext = os.path.splitext(name)
            item['local_file'] = safe_filename(f'{item.get("year")}_{stem}{ext}')
            name = item['local_file']
        used_names.add(name.casefold())
    return found


def resolve_pdf_url(url):
    """Если ссылка ведёт не на PDF, ищет PDF-ссылку на целевой странице."""
    if '.pdf' in urllib.parse.urlparse(url).path.lower():
        return url
    raw = fetch_bytes(url)
    page = raw.decode('utf-8', 'replace')
    parser = ArchiveParser()
    parser.feed(page)
    for item in parser.items:
        candidate = urllib.parse.urljoin(url, html.unescape(item['href']))
        if '.pdf' in urllib.parse.urlparse(candidate).path.lower():
            return candidate
    # WordPress иногда использует встроенный PDF без обычной ссылки <a>.
    m = re.search(r'''(?:href|src)=["']([^"']+\.pdf(?:\?[^"']*)?)["']''', page, re.I)
    if m:
        return urllib.parse.urljoin(url, html.unescape(m.group(1)))
    raise RuntimeError(f'на странице выпуска не найдена ссылка на PDF: {url}')


def valid_pdf(path):
    try:
        if os.path.getsize(path) < 1024:
            return False
        with open(path, 'rb') as f:
            return b'%PDF-' in f.read(1024)
    except OSError:
        return False


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(CHUNK_SIZE), b''):
            h.update(block)
    return h.hexdigest()


def download_one(issue, folder, force=False):
    path = pdf_path_for(folder, issue)
    if valid_pdf(path) and not force:
        return {'id': issue['id'], 'downloaded': True, 'local_file': issue['local_file'],
                'size': os.path.getsize(path), 'sha256': sha256_file(path), 'skipped': True}

    url = resolve_pdf_url(issue['source_url'])
    tmp = path + '.part'
    os.makedirs(source_dir(folder), exist_ok=True)
    last_error = None
    for attempt in range(RETRIES):
        try:
            fetch_to_file(url, tmp)
            with open(tmp, 'rb') as f:
                first = f.read(1024)
            if b'%PDF-' not in first:
                raise RuntimeError('сервер вернул не PDF (возможно, страницу ошибки)')
            if os.path.getsize(tmp) < 1024:
                raise RuntimeError('получен слишком маленький файл')
            os.replace(tmp, path)
            return {'id': issue['id'], 'downloaded': True, 'local_file': issue['local_file'],
                    'size': os.path.getsize(path), 'sha256': sha256_file(path), 'download_url': url,
                    'skipped': False}
        except Exception as e:
            last_error = e
            try:
                os.remove(tmp)
            except OSError:
                pass
            if attempt + 1 < RETRIES:
                time.sleep(2 + 3 * attempt)
    # При неудачном принудительном обновлении оставляем прежний исправный PDF.
    if valid_pdf(path):
        return {'id': issue['id'], 'downloaded': True, 'local_file': issue['local_file'],
                'size': os.path.getsize(path), 'sha256': sha256_file(path), 'error': True,
                'error_message': str(last_error)}
    raise RuntimeError(f'не удалось скачать {url}: {last_error}')


def source_dir(folder):
    """Папка с PDF, кэшами .azimut-index/ и логом OCR."""
    return _PDF_DIR or folder


def pdf_path_for(folder, issue):
    return os.path.join(source_dir(folder), issue.get('local_file') or '')


def manifest_path(folder):
    return os.path.join(folder, MANIFEST_NAME)


def index_path(folder):
    return os.path.join(folder, INDEX_NAME)


def cache_path(folder, issue_id):
    safe_id = re.sub(r'[^A-Za-z0-9_.-]+', '_', issue_id)
    return os.path.join(source_dir(folder), CACHE_DIR, safe_id + '.json')


def safe_cover_component(value):
    value = str(value if value not in (None, '') else 'unknown').strip()
    value = re.sub(r'[^A-Za-z0-9-]+', '_', value)
    return value.strip('_') or 'unknown'


def cover_collision_ids(issues):
    """Возвращает ID выпусков, у которых совпадают год и номер."""
    counts = Counter(
        (str(item.get('year') or 'unknown'),
         safe_cover_component(item.get('number')))
        for item in issues
    )
    return {
        item.get('id')
        for item in issues
        if counts[(str(item.get('year') or 'unknown'),
                   safe_cover_component(item.get('number')))] > 1
    }


def cover_relpath(issue, collision=False):
    year = safe_cover_component(issue.get('year'))
    number = safe_cover_component(issue.get('number'))
    stem = f'azimut_{year}_{number}'
    # Суффикс нужен только при реальном совпадении года и номера.
    if collision:
        identity = str(issue.get('id') or issue.get('source_url') or
                       issue.get('local_file') or stem)
        suffix = hashlib.sha1(identity.encode('utf-8')).hexdigest()[:7]
        stem += '_' + suffix
    return os.path.join(COVERS_DIR, stem + '_thumb.jpg').replace('\\', '/')


def cover_path(folder, issue, collision=False):
    return os.path.join(folder, cover_relpath(issue, collision=collision))


def fulltext_year_filename(year):
    return f'{FULLTEXT_PREFIX}{year}.json'


def fulltext_year_path(folder, year):
    return os.path.join(folder, fulltext_year_filename(year))


def merge_manifest(old, found):
    old_issues = (old or {}).get('issues', [])
    old_items = {x.get('id'): x for x in old_issues if x.get('id')}
    old_by_number = {(x.get('year'), str(x.get('number'))): x for x in old_issues
                     if x.get('year') and x.get('number') not in (None, '', 'unknown')}
    merged = []
    used_old = set()
    for item in found:
        key = (item.get('year'), str(item.get('number')))
        prev = old_items.get(item['id']) or old_by_number.get(key, {})
        if prev:
            used_old.add(prev.get('id'))
        # Обновляем метаданные сайта, сохраняя путь и сведения о локальной копии.
        row = {**prev, **item}
        if prev.get('source_url') == item.get('source_url') and prev.get('local_file'):
            row['local_file'] = prev['local_file']
        merged.append(row)
    present = {x['id'] for x in merged}
    present_numbers = {(x.get('year'), str(x.get('number'))) for x in merged}
    for item in old_issues:
        key = (item.get('year'), str(item.get('number')))
        if item.get('id') not in present and item.get('id') not in used_old and key not in present_numbers:
            merged.append(item)
    merged.sort(key=lambda x: (x.get('year') or 0, str(x.get('number', ''))))
    return {'schema_version': 1, 'source': ARCHIVE_URL, 'updated_at': now_iso(), 'issues': merged}


# Служебные строки TSV, попавшие в текст старых кэшей из-за чтения таблицы без
# csv.QUOTE_NONE. Шаблон строгий, чтобы не принять за начало строки число из
# самого текста («более 3 раз»): уровни 1–4 — слово 0 и уверенность -1,
# уровень 5 — уверенность с шестью знаками после точки.
_TSV_ROW = (r'(?:[1-4] 1 \d+ \d+ \d+ 0 \d+ \d+ \d+ \d+ -1'
            r'|5 1 (?:\d+ ){8}\d{1,3}\.\d{6})')
_TSV_RUN = re.compile(rf'(?<!\S){_TSV_ROW}(?: {_TSV_ROW})*(?!\S)')
_TSV_LINE_START = re.compile(r'(?:^| )[2-4] 1 (?:\d+ ){8}-1(?!\S)')
# В названиях статей от строки таблицы мог остаться только конец.
_TSV_FRAGMENT = re.compile(r'(?<!\S)(?:\d+ ){0,10}\d{1,2}\.\d{6}(?!\S)')


def strip_tsv_rows(text):
    """Убирает из текста служебные строки TSV Tesseract, сохраняя сами слова."""
    if not text or not (_TSV_RUN.search(text) or _TSV_FRAGMENT.search(text)):
        return text
    out = ''
    pos = 0
    for match in _TSV_RUN.finditer(text):
        out += text[pos:match.start()]
        pos = match.end()
        # Перенос слова на новую строку: «виде- … ли» -> «видели».
        if (_TSV_LINE_START.search(match.group())
                and re.search(r'[а-яёa-z]- $', out)
                and re.match(r' [а-яёa-z]', text[pos:])):
            out = out[:-2]
            pos += 1
    out = _TSV_FRAGMENT.sub('', out + text[pos:])
    return re.sub(r' {2,}', ' ', out).strip()


def clean_cached_tsv(cache):
    """Чистит тексты и названия из готового кэша; сам файл кэша не меняется."""
    for page in cache.get('pages', []):
        page['text'] = strip_tsv_rows(page.get('text', ''))
    for article in cache.get('articles', []):
        article['title'] = strip_tsv_rows(article.get('title', ''))
    return cache


def load_issue_cache_for_publish(folder, meta):
    path = pdf_path_for(folder, meta)
    digest = meta.get('sha256')
    if valid_pdf(path) and not digest:
        digest = sha256_file(path)
    cache = load_json(cache_path(folder, meta['id']))
    if cache and valid_pdf(path) and cache.get('sha256') == digest and cache.get('text_ready'):
        return clean_cached_tsv(cache), digest
    return None, digest


def assemble_short_issue(folder, meta, collision=False):
    issue = dict(meta)
    path = pdf_path_for(folder, issue)
    cache, digest = load_issue_cache_for_publish(folder, issue)
    if digest:
        issue['sha256'] = digest
    if valid_pdf(path):
        issue['downloaded'] = True
        issue['size'] = os.path.getsize(path)
    else:
        issue['downloaded'] = False
    if cache:
        issue.update({k: cache[k] for k in ('articles', 'page_count', 'pdf_page_offset',
                                            'text_ready', 'ocr_used', 'ocr_pages',
                                            'toc_ocr_pages', 'ocr_settings',
                                            'text_extracted_at') if k in cache})
        issue['indexed'] = True
    else:
        issue.setdefault('articles', [])
        issue.setdefault('text_ready', False)
        issue['indexed'] = False
    issue.pop('pages', None)
    if issue.get('source_url'):
        issue['url'] = issue['source_url']
    add_page_links(issue)
    cpath = cover_path(folder, issue, collision=collision)
    issue['cover_image'] = cover_relpath(issue, collision=collision) if os.path.exists(cpath) else None
    if issue.get('year') and issue.get('text_ready'):
        issue['fulltext_file'] = fulltext_year_filename(issue['year'])
    else:
        issue['fulltext_file'] = None
    return issue


def assemble_index(folder, manifest):
    collision_ids = cover_collision_ids(manifest.get('issues', []))
    issues = [
        assemble_short_issue(folder, meta, collision=meta.get('id') in collision_ids)
        for meta in manifest.get('issues', [])
    ]
    year_files = []
    by_year = {}
    for issue in issues:
        if issue.get('year') and issue.get('text_ready'):
            by_year.setdefault(issue['year'], 0)
            by_year[issue['year']] += 1
    for year in sorted(by_year):
        year_files.append({'year': year, 'file': fulltext_year_filename(year), 'issues': by_year[year]})
    return {
        'schema_version': 2,
        'title': 'Журнал «Азимут» — краткий каталог',
        'source': ARCHIVE_URL,
        'generated_at': now_iso(),
        'search': {
            'article_catalog': True,
            'fulltext_external': True,
            'fulltext_by_year': True,
            'cover_images': True,
        },
        'fulltext_files': year_files,
        'issues': issues,
    }


def assemble_fulltext_issue(folder, meta, collision=False):
    issue = dict(meta)
    cache, digest = load_issue_cache_for_publish(folder, issue)
    if not cache:
        return None
    out = {
        'id': issue['id'],
        'year': issue.get('year'),
        'number': issue.get('number'),
        'title': issue.get('title'),
        'source_url': issue.get('source_url'),
        'url': issue.get('source_url'),
        'local_file': issue.get('local_file'),
        'sha256': digest or cache.get('sha256'),
        'page_count': cache.get('page_count'),
        'pdf_page_offset': cache.get('pdf_page_offset'),
        'articles': cache.get('articles', []),
        'pages': cache.get('pages', []),
        'ocr_used': cache.get('ocr_used'),
        'ocr_pages': cache.get('ocr_pages'),
        'toc_ocr_pages': cache.get('toc_ocr_pages'),
        'ocr_settings': cache.get('ocr_settings'),
        'text_extracted_at': cache.get('text_extracted_at'),
        'cover_image': cover_relpath(issue, collision=collision) if os.path.exists(cover_path(folder, issue, collision=collision)) else None,
    }
    add_page_links(out)
    return out


def assemble_fulltext_year(folder, manifest, year):
    issues = []
    collision_ids = cover_collision_ids(manifest.get('issues', []))
    for meta in manifest.get('issues', []):
        if meta.get('year') != year:
            continue
        out = assemble_fulltext_issue(
            folder, meta, collision=meta.get('id') in collision_ids
        )
        if out:
            issues.append(out)
    issues.sort(key=lambda x: (x.get('year') or 0, str(x.get('number', ''))))
    return {
        'schema_version': 2,
        'title': f'Журнал «Азимут» — полнотекстовый индекс за {year} год',
        'source': ARCHIVE_URL,
        'year': year,
        'generated_at': now_iso(),
        'search': {'type': 'page_text', 'case_insensitive': True, 'phrase_search': True,
                   'text_field': 'issues[].pages[].text'},
        'issues': issues,
    }


def restore_caches(folder, manifest):
    """Восстанавливает недостающие кэши из опубликованных годовых JSON, без OCR.

    Кэш создаётся, только если PDF на месте и его sha256 совпадает с тем,
    по которому был сделан опубликованный текст.
    """
    missing = {
        meta['id']: meta for meta in manifest.get('issues', [])
        if not os.path.isfile(cache_path(folder, meta['id']))
        and valid_pdf(pdf_path_for(folder, meta))
    }
    restored = 0
    if not missing or not os.path.isdir(folder):
        return restored
    keys = ('id', 'sha256', 'page_count', 'pdf_page_offset', 'articles', 'pages',
            'ocr_used', 'ocr_pages', 'toc_ocr_pages', 'ocr_settings', 'text_extracted_at')
    for name in sorted(os.listdir(folder)):
        if not (name.startswith(FULLTEXT_PREFIX) and name.endswith('.json')):
            continue
        for issue in (load_json(os.path.join(folder, name), {}) or {}).get('issues', []):
            meta = missing.get(issue.get('id'))
            if not meta or not issue.get('pages'):
                continue
            if sha256_file(pdf_path_for(folder, meta)) != issue.get('sha256'):
                print(f'  ! {meta.get("local_file")}: PDF изменился, нужно новое распознавание')
                continue
            cache = {k: issue[k] for k in keys if k in issue}
            cache['text_ready'] = True
            _atomic_replace_json(cache_path(folder, issue['id']), cache)
            restored += 1
    if restored:
        print(f'Кэшей восстановлено из опубликованных JSON: {restored}')
    return restored


def issues_losing_text(folder, manifest):
    """Выпуски, чьи тексты или статьи уже опубликованы, но взять их больше неоткуда.

    Так бывает, когда рядом нет PDF или папки .azimut-index/. Без этой проверки
    сборка стирала бы готовые годовые файлы и названия статей.
    """
    published = set()
    for issue in (load_json(index_path(folder), {}) or {}).get('issues', []):
        if issue.get('articles') or issue.get('fulltext_file'):
            published.add(issue.get('id'))
    for name in os.listdir(folder):
        if name.startswith(FULLTEXT_PREFIX) and name.endswith('.json'):
            data = load_json(os.path.join(folder, name), {}) or {}
            published.update(x.get('id') for x in data.get('issues', []))
    lost = []
    for meta in manifest.get('issues', []):
        if meta.get('id') not in published:
            continue
        cache, _ = load_issue_cache_for_publish(folder, meta)
        if cache:
            continue
        if not valid_pdf(pdf_path_for(folder, meta)):
            reason = 'нет PDF'
        elif not os.path.isfile(cache_path(folder, meta['id'])):
            reason = 'нет кэша'
        else:
            reason = 'кэш не подходит к PDF или не закончен'
        lost.append((meta, reason))
    return lost


def publication_is_safe(folder, manifest):
    """False и пояснение, если сборка стёрла бы уже опубликованные данные."""
    lost = issues_losing_text(folder, manifest)
    if not lost:
        return True
    print(f'\nСТОП: {INDEX_NAME} и годовые файлы не изменены. '
          f'Для {len(lost)} опубликованных выпусков нет исходных данных:')
    for reason, count in Counter(reason for _, reason in lost).items():
        print(f'  ! {reason}: {count}')
    for meta, reason in lost[:5]:
        print(f'    {meta.get("local_file")} — {reason}')
    if len(lost) > 5:
        print(f'    … и ещё {len(lost) - 5}')
    print(f'  PDF должны лежать в {source_dir(folder)},')
    print(f'  кэши — в {os.path.join(source_dir(folder), CACHE_DIR)}. '
          'Другая папка задаётся ключом --pdf-dir.')
    return False


def save_index(folder, manifest):
    atomic_json(index_path(folder), assemble_index(folder, manifest))


def save_fulltext_indexes(folder, manifest):
    years = sorted({meta.get('year') for meta in manifest.get('issues', []) if meta.get('year')})
    keep = set()
    for year in years:
        data = assemble_fulltext_year(folder, manifest, year)
        path = fulltext_year_path(folder, year)
        if data['issues']:
            written = atomic_json(path, data)
            # При отказе от перегенерации сохраняем существующий файл
            # и не удаляем его на этапе очистки устаревших годовых индексов.
            if written or os.path.exists(path):
                keep.add(os.path.abspath(path))
        else:
            if os.path.exists(path):
                safe_remove_json(path)
    prefix = FULLTEXT_PREFIX
    suffix = '.json'
    for name in os.listdir(folder):
        if name.startswith(prefix) and name.endswith(suffix):
            path = os.path.abspath(os.path.join(folder, name))
            if path not in keep:
                safe_remove_json(path)




def covers_stage(folder, issue_selectors=None, width=None, height=None,
                 coverpart=None):
    """Принудительно пересоздаёт обложки по локальным PDF, не запуская OCR."""
    print('\n=== Этап. Перегенерация обложек ===')
    manifest = load_json(manifest_path(folder))
    if not manifest or not manifest.get('issues'):
        raise RuntimeError(
            f'не найден {MANIFEST_NAME}; сначала запустите скрипт с --download'
        )

    candidates = []
    for issue in manifest['issues']:
        path = pdf_path_for(folder, issue)
        if valid_pdf(path):
            candidates.append((issue, path))

    if issue_selectors:
        selected = []
        unmatched = []
        for selector in issue_selectors:
            matches = [(issue, path) for issue, path in candidates
                       if issue_matches_selector(issue, selector)]
            if not matches:
                unmatched.append(selector)
            else:
                for pair in matches:
                    if pair not in selected:
                        selected.append(pair)
        if unmatched:
            raise RuntimeError(
                'не найдены выпуски для --issue: ' + ', '.join(unmatched)
                + '. Используйте ID из azimut-manifest.json или имя локального PDF.'
            )
        candidates = selected

    if not candidates:
        raise RuntimeError('нет локальных PDF для создания обложек')

    collision_ids = cover_collision_ids(manifest.get('issues', []))
    progress = Progress(len(candidates))
    created = errors = 0
    for done, (issue, path) in enumerate(candidates, 1):
        try:
            ensure_cover_image(
                path, issue, folder,
                collision=issue.get('id') in collision_ids,
                width=width, height=height, coverpart=coverpart, force=True
            )
            created += 1
            part_note = f', {coverpart}' if coverpart else ''
            note = f'обложка: {issue.get("year")} №{issue.get("number")}{part_note}'
        except Exception as exc:
            errors += 1
            note = f'ошибка обложки: {issue.get("year")} №{issue.get("number")}'
            print(f'  ! {note}: {exc}', file=sys.stderr)
        progress.update(done, note)

    # Ссылки на изображения в публикационных индексах пересобираются, сами
    # технические OCR-кэши не затрагиваются.
    removed = 0
    publish_blocked = not publication_is_safe(folder, manifest)
    if not publish_blocked:
        removed = cleanup_obsolete_covers(folder, manifest)
        save_index(folder, manifest)
        save_fulltext_indexes(folder, manifest)

    print(f'Обложек перегенерировано: {created} из {len(candidates)}')
    if removed:
        print(f'Удалено устаревших обложек: {removed}')
    if errors:
        print(f'Ошибок создания обложек: {errors}')
    return bool(errors or publish_blocked)


def download_stage(folder, workers=4, force=False):
    os.makedirs(folder, exist_ok=True)
    print('\n=== Этап 1. Скачивание выпусков «Азимута» ===')
    old = load_json(manifest_path(folder), {})
    try:
        found = parse_archive_page()
        print(f'На странице ФСОР найдено выпусков: {len(found)}')
        manifest = merge_manifest(old, found)
    except Exception as e:
        if not old.get('issues'):
            raise
        print(f'  ! не удалось обновить каталог ФСОР: {e}')
        print('  Продолжаю по ранее сохранённому manifest.')
        manifest = old

    items = manifest.get('issues', [])
    atomic_json(manifest_path(folder), manifest)
    # Краткий индекс обновляем, только если это не сотрёт готовые данные.
    # При первом скачивании PDF ещё нет: проверим снова после загрузки.
    restore_caches(folder, manifest)
    can_publish = not issues_losing_text(folder, manifest)
    if can_publish:
        save_index(folder, manifest)  # начальный каталог со ссылками на сайте ФСОР
    results = {}
    errors = []
    progress = Progress(len(items))
    done = 0
    with cf.ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futures = {pool.submit(download_one, item, folder, force): item for item in items}
        for future in cf.as_completed(futures):
            item = futures[future]
            try:
                result = future.result()
                results[result['id']] = result
                if result.get('skipped'):
                    note = f'уже есть: {item["local_file"]}'
                elif result.get('error'):
                    errors.append(f'{item.get("title", item["id"])}: не удалось обновить PDF, оставлен старый файл ({result.get("error_message", "ошибка загрузки")})')
                    note = f'ошибка обновления, оставлен старый: {item["local_file"]}'
                else:
                    note = f'скачан: {item["local_file"]}'
            except Exception as e:
                errors.append(f'{item.get("title", item["id"])}: {e}')
                results[item['id']] = {'id': item['id'], 'downloaded': False,
                                       'local_file': item['local_file'], 'error_message': str(e)}
                note = f'ошибка: {item["local_file"]}'
            done += 1
            progress.update(done, note)
            for row in manifest['issues']:
                if row['id'] == item['id']:
                    row.update(results[item['id']])
                    if row.get('error_message') and valid_pdf(pdf_path_for(folder, row)):
                        row.pop('error_message', None)
                    break
            manifest['updated_at'] = now_iso()
            atomic_json(manifest_path(folder), manifest)
            if can_publish and not results[item['id']].get('skipped'):
                save_index(folder, manifest)

    # Финальная сборка даже при отсутствии изменений.
    restore_caches(folder, manifest)
    if publication_is_safe(folder, manifest):
        save_index(folder, manifest)
    ok = sum(1 for x in manifest['issues'] if valid_pdf(pdf_path_for(folder, x)))
    print(f'Локально доступно PDF: {ok} из {len(items)}')
    if errors:
        print(f'Ошибок скачивания: {len(errors)}')
        for error in errors:
            print('  ! ' + error)
    return bool(errors), manifest


def clean_text(text):
    text = text.replace('\u00ad', '').replace('\xad', '').replace('\ufffd', ' ')
    text = text.replace('\x00', ' ')
    # Убираем переносы слов с дефисом на конце строки (ориен-\nтирование).
    text = re.sub(r'(?<=[А-Яа-яЁёA-Za-z])[-‐‑]\s*\n\s*(?=[а-яёa-z])', '', text)
    text = re.sub(r'[\t\r\n\f]+', ' ', text)
    text = re.sub(r'\s{2,}', ' ', text)
    return text.strip()


def detect_page_offset(doc, word_pages=None):
    """Определяет разницу physical_page - printed_page по цифрам у краёв страниц."""
    offsets = Counter()
    for i, page in enumerate(doc, 1):
        rect = page.rect
        try:
            words = word_pages[i - 1] if word_pages is not None else page.get_text('words')
        except Exception:
            continue
        for word in words:
            x0, y0, x1, y1, token = word[:5]
            if not token.isdigit() or len(token) > 3:
                continue
            number = int(token)
            if number < 1 or number > 500:
                continue
            near_edge = y0 <= rect.height * 0.09 or y1 >= rect.height * 0.91
            if near_edge:
                offsets[i - number] += 1
    if not offsets:
        return 0
    offset, count = offsets.most_common(1)[0]
    # Одиночные совпадения часто оказываются годом/номером выпуска, а не номером страницы.
    return offset if count >= 4 else 0


def printed_page_number(physical_page, offset):
    return max(1, physical_page - offset)


TOC_LINE = re.compile(
    r'^(?P<title>.+?)(?:\.{2,}|…{1,}|_{2,}|\s{2,})(?P<page>\d{1,3})\s*$'
)


def is_toc_heading(line):
    s = line.strip()
    if not s:
        return True
    if re.search(r'содержани[ея]', s, re.I):
        return True
    letters = re.sub(r'[^А-ЯЁA-Z]', '', s)
    return len(letters) >= 4 and letters == letters.upper() and not re.search(r'[а-яёa-z]', s)


TOC_SECTION_NAMES = (
    'Спортивный календарь', 'Уроки ориентирования', 'Наш дом — Россия',
    'Наш дом - Россия', 'Информбюро', 'Соревнования', 'Консилиум',
    'Интервью', 'Встречи', 'Юбилеи', 'Персона', 'Сборная', 'Мой клуб',
    'Хобби', 'Назначение', 'Исправление', 'Новости', 'Спорт',
)


def is_toc_section(line):
    """Короткие рубрики содержания, которые не следует присоединять к статье."""
    value = clean_text(line)
    if not value or re.search(r'\d', value):
        return False
    if any(value.casefold() == name.casefold() for name in TOC_SECTION_NAMES):
        return True
    words = re.findall(r'[А-Яа-яЁёA-Za-z]+', value)
    return len(words) <= 1 and len(value) <= 28


def clean_article_title(title):
    value = clean_text(title)
    value = re.sub(r'\s*(?:[—–=-]\s*){2,}', ' — ', value)
    value = re.sub(r'^[^А-Яа-яЁёA-Za-z0-9]+', '', value)
    value = re.sub(r'(?<!\w)[0Оо](?=\s+[А-Яа-яЁё])', 'О', value)
    value = re.sub(r'\b(\d+)-ы[1l]й\b', r'\1-ый', value, flags=re.I)
    tokens = value.split()
    letters = [ch for ch in value if ch.isalpha()]
    cyrillic = sum(1 for ch in letters if 'А' <= ch.upper() <= 'Я' or ch in 'Ёё')
    mostly_cyrillic = cyrillic / max(1, len(letters)) >= 0.5
    keep = []
    one_letter_words = {'а', 'и', 'в', 'с', 'к', 'у', 'о', 'я'}
    for token in tokens:
        if token in ('—', '–', '-'):
            keep.append('—')
            continue
        bare = re.sub(r'^[^А-Яа-яЁёA-Za-z0-9]+|[^А-Яа-яЁёA-Za-z0-9]+$', '', token)
        if not bare or ':' in bare or '=' in bare:
            continue
        if (len(bare) == 1 and bare.casefold() not in one_letter_words
                and not (bare.isupper() and token.rstrip().endswith('.'))):
            continue
        if re.fullmatch(r'([А-Яа-яЁё])\1+', bare, flags=re.I):
            continue
        if (mostly_cyrillic and re.fullmatch(r'[A-Za-z]{1,3}', bare)
                and not re.fullmatch(r'[IVXLCDM]+', bare.upper())):
            continue
        keep.append(bare)
    return clean_text(' '.join(keep))


def strip_toc_section_prefix(title):
    value = clean_text(title)
    value = re.sub(r'^[^А-Яа-яЁёA-Za-z0-9]+', '', value)
    for name in sorted(TOC_SECTION_NAMES, key=len, reverse=True):
        if re.match(r'^' + re.escape(name) + r'\b', value, flags=re.I):
            remainder = value[len(name):]
            # Сохраняем односимвольные предлоги («В Олимпийском…»),
            # но пропускаем OCR-мусор между рубрикой и названием статьи.
            match = re.search(r'\b(?:[А-Яа-яЁё]\s+)?[А-Яа-яЁё]{2,}', remainder)
            if match:
                prefix = 'О ' if remainder.strip().startswith('0 ') else ''
                value = prefix + remainder[match.start():]
            elif remainder.strip().startswith('0 '):
                value = 'О ' + remainder.strip()[2:]
            else:
                value = ''
            break
    return clean_article_title(value)


def extract_articles(page_texts, offset, max_page=500):
    """Разбирает содержание в начале PDF; возвращает title/page/pdf_page."""
    articles = []
    pending = []
    toc_started = False
    empty_after_toc = 0
    pages_scanned = min(len(page_texts), 12)

    def append_article(title, page_no):
        raw_title = clean_text(title)
        # Однословная рубрика обычно не является статьёй, но если у неё
        # в оглавлении явно указан номер страницы (например, «Новости»),
        # это самостоятельный пункт и его нельзя отбрасывать как заголовок раздела.
        if raw_title.casefold() in {name.casefold() for name in TOC_SECTION_NAMES}:
            title = clean_article_title(raw_title)
        else:
            title = strip_toc_section_prefix(raw_title)
        if not title or page_no < 1 or page_no > max_page or is_toc_heading(title):
            return False
        letters = re.sub(r'[^А-Яа-яЁёA-Za-z]', '', title)
        if len(letters) < 3:
            return False
        cyr_words = re.findall(r'[А-Яа-яЁё]{2,}', title)
        latin_words = {word.casefold() for word in re.findall(r'[A-Za-z]{3,}', title)}
        english_hints = {'orienteering', 'world', 'sport', 'sports', 'ski', 'map', 'maps', 'cup'}
        if cyr_words and not any(len(word) >= 4 for word in cyr_words):
            return False
        if not cyr_words and not (latin_words & english_hints):
            return False
        pdf_page = page_no + offset
        articles.append({'title': title, 'page': page_no,
                         'pdf_page': max(1, pdf_page)})
        return True

    for physical in range(1, pages_scanned + 1):
        text = page_texts[physical - 1]
        if re.search(r'содержани[ея]', text, re.I):
            toc_started = True
            empty_after_toc = 0
        if not toc_started:
            continue
        found_on_page = 0
        for raw_line in text.splitlines():
            line = re.sub(r'[\t\r\f]+', ' ', raw_line).strip()
            if not line:
                continue
            if re.search(r'содержани[ея]', line, re.I):
                continue
            line = re.sub(r'\.\s+\.', '..', line)

            # Иногда Tesseract выводит номер страницы отдельной строкой.
            if re.fullmatch(r'\d{1,3}', line) and pending:
                title = clean_text(' '.join(pending))
                pending.clear()
                if append_article(title, int(line)):
                    found_on_page += 1
                continue

            match = TOC_LINE.match(line)
            if not match:
                match = re.match(
                    r'^(?P<title>.+?)[\t ]+(?P<page>\d{1,3})\s*$', line
                )
                if match and len(re.sub(r'[^А-Яа-яЁёA-Za-z]', '', match.group('title'))) < 3:
                    match = None
            if match:
                title_parts = pending + [match.group('title')]
                title = clean_text(' '.join(title_parts))
                pending.clear()
                if append_article(title, int(match.group('page'))):
                    found_on_page += 1
                continue

            if is_toc_heading(line) or is_toc_section(line):
                pending.clear()
                continue
            if len(line) < 2 or re.fullmatch(r'[\d\s.,:;—–-]+', line):
                continue
            pending.append(line)
            if len(pending) > 6:
                pending = pending[-6:]

        if found_on_page:
            empty_after_toc = 0
        else:
            empty_after_toc += 1
            if empty_after_toc >= 2 and physical > 2:
                break

    unique = []
    seen = set()
    for article in articles:
        key = (article['title'].casefold(), article['page'])
        if key not in seen:
            seen.add(key)
            unique.append(article)
    return unique


def configure_tesseract(ocr_lang='rus+eng'):
    """Находит Tesseract, добавляет его в PATH и проверяет языковые данные."""
    executable = shutil.which('tesseract')
    if not executable and os.name == 'nt':
        candidates = [
            os.path.join(os.environ.get('ProgramFiles', r'C:\Program Files'),
                         'Tesseract-OCR', 'tesseract.exe'),
            os.path.join(os.environ.get('ProgramFiles(x86)', r'C:\Program Files (x86)'),
                         'Tesseract-OCR', 'tesseract.exe'),
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Programs',
                         'Tesseract-OCR', 'tesseract.exe'),
        ]
        executable = next((candidate for candidate in candidates
                           if candidate and os.path.isfile(candidate)), None)
    if not executable:
        raise RuntimeError(
            'OCR включён по умолчанию, но Tesseract не найден. Установите Tesseract '
            'и добавьте его в PATH либо используйте --no-ocr.')

    tess_dir = os.path.dirname(os.path.abspath(executable))
    path_entries = os.environ.get('PATH', '').split(os.pathsep)
    if not any(os.path.normcase(os.path.abspath(x or '.')) ==
               os.path.normcase(tess_dir) for x in path_entries):
        os.environ['PATH'] = tess_dir + os.pathsep + os.environ.get('PATH', '')

    tessdata = os.path.join(tess_dir, 'tessdata')
    if os.path.isdir(tessdata):
        current = os.environ.get('TESSDATA_PREFIX')
        if not current or not os.path.isdir(current):
            os.environ['TESSDATA_PREFIX'] = tessdata

    try:
        result = subprocess.run([executable, '--list-langs'], capture_output=True,
                                text=True, encoding='utf-8', errors='replace',
                                timeout=30, check=False)
    except Exception as e:
        raise RuntimeError(f'не удалось запустить Tesseract ({executable}): {e}') from e
    if result.returncode != 0:
        details = (result.stderr or result.stdout).strip()
        raise RuntimeError(f'Tesseract не смог проверить языки: {details or result.returncode}')
    available = {line.strip() for line in result.stdout.splitlines()
                 if line.strip() and not line.lower().startswith('list of available')}
    required = [lang.strip() for lang in ocr_lang.split('+') if lang.strip()]
    missing = [lang for lang in required if lang not in available]
    if missing:
        raise RuntimeError(
            f'в Tesseract не найдены языки {", ".join(missing)}. '
            f'Доступны: {", ".join(sorted(available)) or "нет"}. '
            'Установите соответствующие traineddata или используйте --no-ocr.')
    print(f'Tesseract: {executable}; языки: {", ".join(required)}')
    return executable


def detect_spread_split(page, fitz):
    """Находит наиболее вероятный вертикальный сгиб в центральной части разворота.

    Анализируется контраст относительно фона по вертикальным полосам. Поиск
    ограничен центральными 42–58% страницы, поэтому внешние поля не влияют.
    Если заметного свободного промежутка нет, используется ровно 50%.
    """
    rect = page.rect
    midpoint = rect.x0 + rect.width / 2
    try:
        # Небольшого рендера достаточно для поиска межстраничного поля.
        pix = page.get_pixmap(matrix=fitz.Matrix(0.8, 0.8), alpha=False)
        samples = pix.samples
        channels = pix.n
        if channels < 3 or pix.width < 80 or pix.height < 80:
            return midpoint

        image_width, image_height = pix.width, pix.height
        search_left = max(1, int(image_width * 0.42))
        search_right = min(image_width - 1, int(image_width * 0.58))
        y_start = max(1, int(image_height * 0.07))
        y_end = min(image_height - 1, int(image_height * 0.93))
        if search_right - search_left < 8 or y_end - y_start < 20:
            return midpoint

        scores = [0.0] * image_width
        sampled_rows = 0
        for y in range(y_start, y_end, 2):
            row_start = y * image_width * channels
            luminance = []
            for x in range(image_width):
                pos = row_start + x * channels
                red, green, blue = samples[pos], samples[pos + 1], samples[pos + 2]
                luminance.append((299 * red + 587 * green + 114 * blue) / 1000.0)

            central = sorted(luminance[search_left:search_right])
            if not central:
                continue
            # 85-й процентиль устойчив к отдельным буквам и небольшим рисункам.
            background = central[min(len(central) - 1, int(len(central) * 0.85))]
            for x in range(search_left, search_right):
                # Считаем контрастные пиксели как содержимое; однородный фон
                # даёт малую оценку, в том числе на цветных сканах.
                scores[x] += max(0.0, background - luminance[x] - 20.0)
            sampled_rows += 1

        if not sampled_rows:
            return midpoint
        for x in range(search_left, search_right):
            scores[x] /= sampled_rows

        # Сглаживаем узкие штрихи и одиночные артефакты скана.
        radius = max(2, int(image_width * 0.006))
        smoothed = {}
        for x in range(search_left + radius, search_right - radius):
            smoothed[x] = sum(scores[x - radius:x + radius + 1]) / (2 * radius + 1)
        if not smoothed:
            return midpoint

        center_px = image_width / 2
        center_x = min(smoothed, key=lambda x: abs(x - center_px))
        center_score = smoothed[center_x]
        best_score = min(smoothed.values())

        # При несущественной разнице не пытаемся угадывать по шуму — ровно пополам.
        if center_score - best_score <= max(1.0, center_score * 0.07):
            return midpoint

        tolerance = max(0.5, best_score * 0.05)
        near_best = [x for x, score in smoothed.items() if score <= best_score + tolerance]
        # Если свободная полоса широкая, выбираем её середину, а не край.
        selected_px = min(near_best, key=lambda x: abs(x - center_px))
        ratio = selected_px / image_width
        ratio = min(0.58, max(0.42, ratio))
        return rect.x0 + rect.width * ratio
    except Exception:
        # Ошибка анализа не должна мешать созданию обложки.
        return midpoint


def ensure_cover_image(path, issue, folder, collision=False, width=None,
                       height=None, coverpart=None, force=False):
    try:
        import pymupdf as fitz
    except ImportError as e:
        raise RuntimeError('для создания обложек установите PyMuPDF: python -m pip install pymupdf') from e

    if width is not None and width < 1:
        raise ValueError('--width должен быть положительным целым числом')
    if height is not None and height < 1:
        raise ValueError('--height должен быть положительным целым числом')
    if coverpart not in (None, 'left', 'right'):
        raise ValueError('--coverpart должен быть left или right')

    out = cover_path(folder, issue, collision=collision)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    if not force:
        # Готовую обложку без явной просьбы не трогаем. Сравнивать время файлов
        # нельзя: только что скачанный PDF всегда новее обложки, и подобранные
        # вручную обложки заменялись бы целыми разворотами.
        if os.path.exists(out) and os.path.getsize(out) > 0:
            return False
        if width is None and height is None and coverpart is None:
            # Новая обложка делается как остальные на сайте: правая половина
            # разворота, высота 340 px.
            coverpart = 'right'
            height = 340

    doc = fitz.open(path)
    try:
        if doc.page_count < 1:
            raise RuntimeError('в PDF нет страниц')
        page = doc[0]
        rect = page.rect
        clip = fitz.Rect(rect)

        # Делим только горизонтальные страницы. На вертикальных обложка остаётся
        # целой независимо от значения --coverpart.
        if coverpart and rect.width > rect.height:
            split_x = detect_spread_split(page, fitz)
            if coverpart == 'left':
                clip.x1 = split_x
            else:
                clip.x0 = split_x

        source_width = max(clip.width, 1)
        source_height = max(clip.height, 1)

        # Если размеры не заданы, сохраняем прежнее поведение: ширина 240 px.
        target_width = width
        target_height = height
        if target_width is None and target_height is None:
            target_width = COVER_WIDTH

        if target_width is not None and target_height is not None:
            scale = min(target_width / source_width, target_height / source_height)
            output_width = max(1, min(target_width, int(round(source_width * scale))))
            output_height = max(1, min(target_height, int(round(source_height * scale))))
        elif target_width is not None:
            scale = target_width / source_width
            output_width = target_width
            output_height = max(1, int(round(source_height * scale)))
        else:
            scale = target_height / source_height
            output_height = target_height
            output_width = max(1, int(round(source_width * scale)))

        pix = page.get_pixmap(
            matrix=fitz.Matrix(scale, scale), clip=clip, alpha=False
        )
        # Убираем возможную погрешность округления PyMuPDF: заданная сторона
        # в результате имеет ровно запрошенное количество пикселей.
        if pix.width != output_width or pix.height != output_height:
            pix = fitz.Pixmap(pix, output_width, output_height)
        pix.save(out)
    finally:
        doc.close()
    return True



def cleanup_obsolete_covers(folder, manifest):
    """Удаляет изображения в covers/, не используемые текущим индексом."""
    issues = manifest.get('issues', [])
    collision_ids = cover_collision_ids(issues)
    expected = {
        os.path.basename(cover_relpath(
            issue, collision=issue.get('id') in collision_ids
        ))
        for issue in issues
        if valid_pdf(pdf_path_for(folder, issue))
    }
    directory = os.path.join(folder, COVERS_DIR)
    if not os.path.isdir(directory):
        return 0
    removed = 0
    for name in os.listdir(directory):
        path = os.path.join(directory, name)
        if (os.path.isfile(path)
                and name.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))
                and name not in expected):
            try:
                os.remove(path)
                removed += 1
            except OSError:
                pass
    return removed



def otsu_threshold(image):
    """Вычисляет порог Оцу для одноканального PIL-изображения."""
    histogram = image.histogram()
    total = sum(histogram)
    if not total:
        return 128
    sum_total = sum(level * count for level, count in enumerate(histogram))
    sum_background = 0
    weight_background = 0
    best_variance = -1
    best_threshold = 128
    for threshold, count in enumerate(histogram):
        weight_background += count
        if weight_background == 0:
            continue
        weight_foreground = total - weight_background
        if weight_foreground == 0:
            break
        sum_background += threshold * count
        mean_background = sum_background / weight_background
        mean_foreground = (sum_total - sum_background) / weight_foreground
        variance = (weight_background * weight_foreground
                    * (mean_background - mean_foreground) ** 2)
        if variance > best_variance:
            best_variance = variance
            best_threshold = threshold
    return best_threshold


def run_tesseract_ocr(page, executable, issue, pdf_path, ocr_lang='rus+eng',
                      dpi=200, psm=3, oem=3, preprocess='none',
                      threshold=170, crop=None, timeout=300, whitelist=None):
    """Рендерит страницу (или её область) и запускает Tesseract CLI."""
    import pymupdf as fitz
    clip = None
    if crop:
        x0, y0, x1, y1 = crop
        rect = page.rect
        clip = fitz.Rect(
            rect.x0 + rect.width * x0 / 100,
            rect.y0 + rect.height * y0 / 100,
            rect.x0 + rect.width * x1 / 100,
            rect.y0 + rect.height * y1 / 100,
        )
    # Приводим к RGB: исходные PDF могут рендериться в grayscale/CMYK,
    # а режимы red/green/blue должны получать предсказуемые цветовые каналы.
    pix = page.get_pixmap(
        matrix=fitz.Matrix(dpi / 72, dpi / 72),
        clip=clip, colorspace=fitz.csRGB, alpha=False
    )
    fd, image_path = tempfile.mkstemp(prefix='azimut_ocr_', suffix='.png')
    os.close(fd)
    try:
        pix.save(image_path)
        if preprocess != 'none':
            try:
                from PIL import Image, ImageOps
            except ImportError as e:
                raise RuntimeError(
                    'для --ocr-preprocess установите Pillow: python -m pip install pillow'
                ) from e
            with Image.open(image_path) as source:
                if preprocess in ('red', 'green', 'blue'):
                    # Цветовой канал может дать лучший контраст, чем grayscale:
                    # особенно для белого/жёлтого текста на синем или оранжевом фоне.
                    image = ImageOps.autocontrast(
                        source.getchannel({'red': 'R', 'green': 'G', 'blue': 'B'}[preprocess]), cutoff=1
                    )
                elif preprocess == 'invert':
                    image = ImageOps.autocontrast(
                        ImageOps.invert(source.convert('L')), cutoff=1
                    )
                else:
                    image = ImageOps.autocontrast(source.convert('L'), cutoff=1)
                if preprocess == 'otsu':
                    value = otsu_threshold(image)
                    image = image.point(lambda pixel: 255 if pixel > value else 0)
                elif preprocess == 'threshold':
                    image = image.point(lambda pixel: 255 if pixel > threshold else 0)
                image.save(image_path, format='PNG')

        command = [
            executable, image_path, 'stdout',
            '-l', ocr_lang,
            '--dpi', str(dpi),
            '--psm', str(psm),
            '--oem', str(oem),
            '-c', 'preserve_interword_spaces=1',
        ]
        if whitelist:
            command.extend(['-c', f'tessedit_char_whitelist={whitelist}'])
            command.extend(['-c', 'classify_bln_numeric_mode=1'])
        result = subprocess.run(
            command, capture_output=True, text=True,
            encoding='utf-8', errors='replace', timeout=timeout, check=False,
            env=tesseract_subprocess_env()
        )
        if result.stderr.strip():
            log_path = os.path.join(os.path.dirname(os.path.abspath(pdf_path)),
                                    'azimut_ocr.log')
            label = (
                f"{issue.get('id', 'unknown')} | {os.path.basename(pdf_path)} | "
                f"PDF page {page.number + 1} | dpi={dpi}, psm={psm}, oem={oem}, "
                f"preprocess={preprocess}"
            )
            append_ocr_log(
                log_path,
                f'\n[{datetime.now().astimezone().isoformat(timespec="seconds")}] '
                f'{label}\n{result.stderr.rstrip()}\n'
            )
        if result.returncode != 0:
            details = result.stderr.strip() or f'код завершения {result.returncode}'
            raise RuntimeError(f'Tesseract: {details}')
        return result.stdout
    finally:
        try:
            os.remove(image_path)
        except OSError:
            pass


def score_toc_ocr(text, max_page=500):
    """Оценивает OCR именно как текст содержания, а не по длине результата."""
    raw_lines = [re.sub(r'\s+', ' ', line).strip() for line in str(text or '').splitlines()]
    lines = [line for line in raw_lines if line]
    if not lines:
        return -1000.0, {'articles': 0, 'page_rows': 0, 'valid_rows': 0,
                         'cyrillic_ratio': 0.0, 'characters': 0,
                         'distinct_pages': 0, 'row_quality': 0.0}

    probe = str(text or '')
    if not re.search(r'содержани[ея]', probe, re.I):
        probe = 'Содержание\n' + probe
    articles = extract_articles([probe], 0, max_page=max_page)

    page_rows = []
    valid_rows = []
    quality_sum = 0.0
    for line in lines:
        match = re.search(
            r'(?:\.{2,}|…+|_{2,}|[ \t]{2,})(\d{1,3})\s*$', line
        )
        if not match:
            match = re.search(r'[ \t]+(\d{1,3})\s*$', line)
        if not match:
            continue
        title = line[:match.start()].strip(' ._…-–—')
        letters = [ch for ch in title if ch.isalpha()]
        cyrillic = sum(1 for ch in letters if 'А' <= ch.upper() <= 'Я' or ch in 'Ёё')
        words = re.findall(r'[А-Яа-яЁёA-Za-z]{2,}', title)
        page_no = int(match.group(1))
        if len(letters) < 3 or not 1 <= page_no <= max_page:
            continue
        alpha_ratio = len(letters) / max(1, len(title))
        cyr_ratio = cyrillic / max(1, len(letters))
        row = {
            'title': title, 'page': page_no,
            'length': len(title), 'words': len(words),
            'alpha_ratio': round(alpha_ratio, 3),
            'cyrillic_ratio': round(cyr_ratio, 3),
        }
        page_rows.append(row)
        # Хорошая строка содержания обычно содержит несколько слов,
        # не слишком длинна и состоит преимущественно из букв.
        quality = 0.0
        if 8 <= len(title) <= 100:
            quality += 2.0
        elif len(title) > 140:
            quality -= 3.0
        else:
            quality += 0.5
        if 2 <= len(words) <= 12:
            quality += 1.5
        elif len(words) > 16:
            quality -= 2.0
        if alpha_ratio >= 0.55:
            quality += 1.5
        elif alpha_ratio < 0.35:
            quality -= 2.0
        if cyr_ratio >= 0.65:
            quality += 1.0
        elif cyr_ratio < 0.30:
            quality -= 3.0
        elif cyr_ratio < 0.50:
            quality -= 1.0
        quality_sum += quality
        if quality >= 2.5:
            valid_rows.append(row)

    # Дополняем построчные совпадения результатами основного парсера:
    # Tesseract нередко выводит номер страницы отдельной строкой, поэтому
    # заголовок и номер нельзя оценивать только по одной строке OCR.
    known_rows = {(row['title'].casefold(), row['page']) for row in page_rows}
    for article in articles:
        title = article.get('title', '')
        key = (title.casefold(), article.get('page'))
        if key in known_rows:
            continue
        letters_in_title = [ch for ch in title if ch.isalpha()]
        words_in_title = re.findall(r'[А-Яа-яЁёA-Za-z]{2,}', title)
        cyr_in_title = sum(
            1 for ch in letters_in_title
            if 'А' <= ch.upper() <= 'Я' or ch in 'Ёё'
        )
        cyr_ratio_in_title = cyr_in_title / max(1, len(letters_in_title))
        alpha_ratio_in_title = len(letters_in_title) / max(1, len(title))
        row = {
            'title': title, 'page': article.get('page'),
            'length': len(title), 'words': len(words_in_title),
            'alpha_ratio': round(alpha_ratio_in_title, 3),
            'cyrillic_ratio': round(cyr_ratio_in_title, 3),
        }
        page_rows.append(row)
        if (8 <= len(title) <= 110 and 1 <= len(words_in_title) <= 14
                and alpha_ratio_in_title >= 0.55
                and (cyr_ratio_in_title >= 0.55 or not cyr_in_title)):
            valid_rows.append(row)
        known_rows.add(key)

    letters = [ch for ch in str(text or '') if ch.isalpha()]
    cyrillic = sum(1 for ch in letters if 'А' <= ch.upper() <= 'Я' or ch in 'Ёё')
    cyrillic_ratio = cyrillic / max(1, len(letters))
    distinct_pages = len({row['page'] for row in page_rows})
    # Не позволяем одному длинному мусорному фрагменту перевесить множество
    # аккуратно распознанных строк. Число строк оценивается с учётом качества.
    score = (
        len(valid_rows) * 75.0
        + quality_sum * 12.0
        + min(len(articles), 30) * 8.0
        + distinct_pages * 2.0
        + min(cyrillic, 500) * 0.04
        + cyrillic_ratio * 15.0
    )
    if page_rows and not valid_rows:
        score -= 30.0
    return round(score, 3), {
        'articles': len(articles),
        'page_rows': len(page_rows),
        'valid_rows': len(valid_rows),
        'distinct_pages': distinct_pages,
        'cyrillic_ratio': round(cyrillic_ratio, 4),
        'row_quality': round(quality_sum / max(1, len(page_rows)), 3),
        'characters': len(str(text or '')),
    }


OCR_AUTO_CANDIDATES = (
    # Разные варианты сегментации: одна колонка, единый блок и разреженный текст.
    *({'dpi': dpi, 'psm': psm, 'oem': 3, 'preprocess': prep}
      for dpi in (200, 300)
      for psm in (4, 6, 11)
      for prep in ('none', 'gray')),
    # Автоматическая сегментация и режим с OSD.
    *({'dpi': 300, 'psm': psm, 'oem': 3, 'preprocess': 'none'}
      for psm in (3, 12)),
    # Цветные фоны: отдельные каналы иногда лучше отделяют тёмный текст
    # от оранжевого/жёлтого фона и белые рубрики от цветной подложки.
    *({'dpi': 300, 'psm': psm, 'oem': 3, 'preprocess': prep}
      for psm in (4, 11)
      for prep in ('red', 'blue')),
    {'dpi': 300, 'psm': 6, 'oem': 3, 'preprocess': 'invert'},
    {'dpi': 300, 'psm': 11, 'oem': 3, 'preprocess': 'otsu'},
)



def render_page_image(page, dpi=OCR_RENDER_DPI):
    """Рендерит PDF-страницу в Pillow один раз для повторного OCR."""
    import pymupdf as fitz
    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError(
            'для адаптивного OCR установите Pillow: python -m pip install pillow'
        ) from exc

    pix = page.get_pixmap(
        matrix=fitz.Matrix(dpi / 72, dpi / 72),
        colorspace=fitz.csRGB, alpha=False
    )
    return Image.frombytes('RGB', (pix.width, pix.height), pix.samples)


def prepare_ocr_image(rendered_image, rendered_dpi, dpi, preprocess='none',
                      threshold=170, crop=None, relative_crop=None):
    """Подготавливает копию уже отрендеренной страницы для конкретного OCR-прохода."""
    from PIL import Image, ImageOps

    image = rendered_image.copy()
    if rendered_dpi and dpi and rendered_dpi != dpi:
        scale = float(dpi) / float(rendered_dpi)
        size = (
            max(1, int(round(image.width * scale))),
            max(1, int(round(image.height * scale))),
        )
        resampling = getattr(Image, 'Resampling', Image)
        image = image.resize(size, resampling.LANCZOS)

    if crop:
        x0, y0, x1, y1 = crop
        image = image.crop((
            max(0, int(image.width * x0 / 100)),
            max(0, int(image.height * y0 / 100)),
            min(image.width, int(image.width * x1 / 100)),
            min(image.height, int(image.height * y1 / 100)),
        ))

    if relative_crop:
        rx0, ry0, rx1, ry1 = relative_crop
        image = image.crop((
            max(0, int(image.width * rx0)),
            max(0, int(image.height * ry0)),
            min(image.width, int(image.width * rx1)),
            min(image.height, int(image.height * ry1)),
        ))

    if preprocess != 'none':
        if preprocess in ('red', 'green', 'blue'):
            image = ImageOps.autocontrast(
                image.convert('RGB').getchannel(
                    {'red': 'R', 'green': 'G', 'blue': 'B'}[preprocess]
                ),
                cutoff=1
            )
        elif preprocess == 'invert':
            image = ImageOps.autocontrast(
                ImageOps.invert(image.convert('L')), cutoff=1
            )
        else:
            image = ImageOps.autocontrast(image.convert('L'), cutoff=1)
            if preprocess == 'otsu':
                value = otsu_threshold(image)
                image = image.point(lambda pixel: 255 if pixel > value else 0)
            elif preprocess == 'threshold':
                image = image.point(lambda pixel: 255 if pixel > threshold else 0)

    return image


def run_tesseract_tsv(page, executable, issue, pdf_path, ocr_lang='rus+eng',
                      dpi=300, psm=11, oem=3, preprocess='none',
                      threshold=170, crop=None, relative_crop=None,
                      whitelist=None, timeout=300, rendered_image=None,
                      rendered_dpi=None):
    """Запускает Tesseract TSV; при повторных проходах переиспользует готовый рендер."""
    if rendered_image is None:
        rendered_image = render_page_image(page, dpi=dpi)
        rendered_dpi = dpi

    image = prepare_ocr_image(
        rendered_image, rendered_dpi or dpi, dpi,
        preprocess=preprocess, threshold=threshold,
        crop=crop, relative_crop=relative_crop
    )
    fd, image_path = tempfile.mkstemp(prefix='azimut_tsv_', suffix='.png')
    os.close(fd)
    try:
        image.save(image_path, format='PNG')
        command = [
            executable, image_path, 'stdout',
            '-l', ocr_lang,
            '--dpi', str(dpi),
            '--psm', str(psm),
            '--oem', str(oem),
            '-c', 'preserve_interword_spaces=1',
        ]
        if whitelist:
            command.extend(['-c', f'tessedit_char_whitelist={whitelist}'])
            command.extend(['-c', 'classify_bln_numeric_mode=1'])
        # Tesseract treats config files (here: tsv) as positional arguments
        # and expects them after all command-line options, including -c.
        command.append('tsv')

        result = subprocess.run(
            command, capture_output=True, text=True,
            encoding='utf-8', errors='replace', timeout=timeout, check=False,
            env=tesseract_subprocess_env()
        )
        if result.stderr.strip():
            log_path = os.path.join(os.path.dirname(os.path.abspath(pdf_path)),
                                    'azimut_ocr.log')
            label = (
                f"{issue.get('id', 'unknown')} | {os.path.basename(pdf_path)} | "
                f"PDF page {page.number + 1} | TSV | dpi={dpi}, psm={psm}, "
                f"oem={oem}, preprocess={preprocess}, crop={relative_crop or crop}"
            )
            append_ocr_log(
                log_path,
                f'\n[{datetime.now().astimezone().isoformat(timespec="seconds")}] '
                f'{label}\n{result.stderr.rstrip()}\n'
            )
        if result.returncode != 0:
            details = result.stderr.strip() or f'код завершения {result.returncode}'
            raise RuntimeError(f'Tesseract TSV: {details}')
        return result.stdout
    finally:
        try:
            os.remove(image_path)
        except OSError:
            pass


def parse_tesseract_tsv(tsv_text):
    """Разбирает TSV Tesseract в размеры изображения и строки с координатами."""
    import csv
    import io

    # Tesseract не экранирует кавычки. Без QUOTE_NONE слово, начинающееся с «"»,
    # «съедает» все следующие строки таблицы до ближайшей кавычки.
    rows = list(csv.DictReader(
        io.StringIO(str(tsv_text or ''), newline=''),
        delimiter='\t', quoting=csv.QUOTE_NONE
    ))
    image_width = image_height = 0
    grouped = {}
    words = []
    for row in rows:
        try:
            if row.get('level') == '1':
                image_width = int(row.get('width') or 0)
                image_height = int(row.get('height') or 0)
            if row.get('level') != '5' or not (row.get('text') or '').strip():
                continue
            item = {
                'text': row['text'].strip(),
                'x': int(row.get('left') or 0),
                'y': int(row.get('top') or 0),
                'w': int(row.get('width') or 0),
                'h': int(row.get('height') or 0),
                'confidence': float(row.get('conf') or -1),
            }
        except (TypeError, ValueError):
            continue
        words.append(item)
        key = (
            row.get('block_num', ''), row.get('par_num', ''),
            row.get('line_num', '')
        )
        grouped.setdefault(key, []).append(item)

    lines = []
    for line_words in grouped.values():
        line_words.sort(key=lambda item: item['x'])
        top = min(item['y'] for item in line_words)
        bottom = max(item['y'] + item['h'] for item in line_words)
        lines.append({
            'y': (top + bottom) / 2,
            'top': top,
            'bottom': bottom,
            'words': line_words,
        })
    # Сохраняем исходный порядок TSV: Tesseract обычно уже выдаёт блоки
    # в порядке чтения, что важно для двухколоночных журнальных страниц.
    return {
        'width': image_width,
        'height': image_height,
        'words': words,
        'lines': lines,
    }


def detect_toc_page_region(page, executable, issue, pdf_path, ocr_lang='rus+eng',
                           rendered_image=None, rendered_dpi=None):
    """Определяет половину разворота, на которой находится содержание.

    Ищет центральный вертикальный пробел между двумя текстовыми блоками,
    проверяет положение заголовка «Содержание» и наличие строк с номерами
    страниц только на соответствующей половине. Если доказательств мало,
    возвращает None и оставляет обычную полноформатную обработку.
    """
    import collections

    page_width = max(1.0, float(page.rect.width))
    page_height = max(1.0, float(page.rect.height))
    words = []
    lines = []
    source = 'pdf_text_layer'

    # Сначала используем координаты уже встроенного текстового слоя PDF.
    try:
        native_words = page.get_text('words', sort=True)
    except Exception:
        native_words = []

    if native_words:
        grouped = collections.defaultdict(list)
        for item in native_words:
            if len(item) < 8:
                continue
            x0, y0, x1, y1, value, block_no, line_no, _word_no = item[:8]
            value = str(value or '').strip()
            if not value or not re.search(r'[А-Яа-яЁёA-Za-z0-9]', value):
                continue
            word = {
                'text': value, 'x': float(x0), 'y': float(y0),
                'w': max(0.0, float(x1) - float(x0)),
                'h': max(0.0, float(y1) - float(y0)),
            }
            words.append(word)
            grouped[(block_no, line_no)].append(word)
        for line_words in grouped.values():
            line_words.sort(key=lambda item: item['x'])
            lines.append({
                'x0': min(item['x'] for item in line_words),
                'x1': max(item['x'] + item['w'] for item in line_words),
                'y0': min(item['y'] for item in line_words),
                'y1': max(item['y'] + item['h'] for item in line_words),
                'text': ' '.join(item['text'] for item in line_words),
            })

    def find_heading(candidate_lines):
        matches = []
        for line in candidate_lines:
            normalized = re.sub(r'[^а-яёa-z]', '', line['text'].casefold())
            if ('содержание' in normalized or 'contents' in normalized):
                y_ratio = line['y0'] / page_height
                if y_ratio <= 0.35:
                    matches.append(line)
        return min(matches, key=lambda item: item['y0']) if matches else None

    heading = find_heading(lines)

    # У сканов без текстового слоя координаты получаем одним недорогим TSV-проходом.
    if not words or not heading:
        try:
            probe_tsv = run_tesseract_tsv(
                page, executable, issue, pdf_path, ocr_lang=ocr_lang,
                dpi=200, psm=3, oem=3, preprocess='none', timeout=45,
                rendered_image=rendered_image, rendered_dpi=rendered_dpi
            )
            parsed = parse_tesseract_tsv(probe_tsv)
            words = parsed['words']
            lines = []
            for line in parsed['lines']:
                line_words = line['words']
                if not line_words:
                    continue
                lines.append({
                    'x0': min(item['x'] for item in line_words),
                    'x1': max(item['x'] + item['w'] for item in line_words),
                    'y0': min(item['y'] for item in line_words),
                    'y1': max(item['y'] + item['h'] for item in line_words),
                    'text': ' '.join(item['text'] for item in line_words),
                })
            # TSV coordinates are in rendered pixels, but only ratios are used below.
            probe_width = max(1, parsed['width'])
            probe_height = max(1, parsed['height'])
            scale_x = page_width / probe_width
            scale_y = page_height / probe_height
            for item in words:
                item['x'] *= scale_x
                item['y'] *= scale_y
                item['w'] *= scale_x
                item['h'] *= scale_y
            for line in lines:
                line['x0'] *= scale_x
                line['x1'] *= scale_x
                line['y0'] *= scale_y
                line['y1'] *= scale_y
            source = 'tesseract-tsv-probe'
            heading = find_heading(lines)
        except Exception as exc:
            return {
                'detected': False,
                'reason': f'не удалось получить координаты текста: {exc}',
                'source': source,
            }

    if not heading or len(words) < 20:
        return {
            'detected': False,
            'reason': 'не найден заголовок содержания с достаточным количеством текста',
            'source': source,
            'word_count': len(words),
        }

    # Ищем вертикальный коридор почти без текста около середины страницы.
    # Он отделяет две страницы журнального разворота от обычной двухколоночной
    # верстки: при последней строки с номерами обычно пересекают середину.
    bins_count = 200
    occupancy = [0] * bins_count
    for word in words:
        value = word['text']
        if not re.search(r'[А-Яа-яЁёA-Za-z0-9]', value):
            continue
        x0 = max(0.0, min(1.0, word['x'] / page_width))
        x1 = max(0.0, min(1.0, (word['x'] + word['w']) / page_width))
        first = max(0, min(bins_count - 1, int(x0 * bins_count)))
        last = max(0, min(bins_count - 1, int(max(x0, x1 - 0.0001) * bins_count)))
        for index in range(first, last + 1):
            occupancy[index] += 1

    # Разрешаем единичные шумовые слова в коридоре, но не сплошной текст.
    low_limit = max(1, int(len(words) * 0.0015))
    gaps = []
    index = 0
    while index < bins_count:
        if occupancy[index] <= low_limit:
            start = index
            while index < bins_count and occupancy[index] <= low_limit:
                index += 1
            end = index
            midpoint = (start + end) / (2 * bins_count)
            width = (end - start) / bins_count
            if width >= 0.015 and 0.30 <= midpoint <= 0.70:
                gaps.append((width, abs(midpoint - 0.5), start, end))
        else:
            index += 1

    if not gaps:
        return {
            'detected': False,
            'reason': 'не найден центральный вертикальный коридор между текстовыми блоками',
            'source': source,
            'heading_x_percent': round(
                (heading['x0'] + heading['x1']) / (2 * page_width) * 100, 2
            ),
        }

    # Предпочитаем самый широкий коридор, при равенстве — ближайший к центру.
    _gap_width, _center_distance, gap_start, gap_end = max(
        gaps, key=lambda item: (item[0], -item[1])
    )
    split_ratio = (gap_start + gap_end) / (2 * bins_count)
    heading_center = (heading['x0'] + heading['x1']) / 2
    toc_side = 'left' if heading_center < split_ratio * page_width else 'right'

    def line_side(line):
        center = (line['x0'] + line['x1']) / 2
        return 'left' if center < split_ratio * page_width else 'right'

    side_words = {'left': 0, 'right': 0}
    for word in words:
        center = word['x'] + word['w'] / 2
        side_words['left' if center < split_ratio * page_width else 'right'] += 1

    numbered_lines = {'left': 0, 'right': 0}
    for line in lines:
        if re.search(r'содержани[ея]', line['text'], re.I):
            continue
        value = re.sub(r'\s+', ' ', line['text']).strip()
        # Длинные точки-лидеры или явный отступ перед цифрой — признаки
        # строки оглавления, а не обычного абзаца на соседней странице.
        if re.search(r'(?:\.{2,}|…+|·{2,}|_{2,}|-{2,}|[ 	]{2,})\s*\d{1,3}\s*$', value):
            numbered_lines[line_side(line)] += 1

    opposite_side = 'right' if toc_side == 'left' else 'left'
    toc_numbered = numbered_lines[toc_side]
    other_numbered = numbered_lines[opposite_side]
    if (side_words[toc_side] < 10 or side_words[opposite_side] < 10
            or toc_numbered < 3
            or other_numbered > max(1, int(toc_numbered * 0.15))):
        return {
            'detected': False,
            'reason': 'центральный пробел найден, но распределение строк не подтверждает разворот с содержанием',
            'source': source,
            'gutter_percent': [round(gap_start / bins_count * 100, 2),
                               round(gap_end / bins_count * 100, 2)],
            'heading_x_percent': round(heading_center / page_width * 100, 2),
            'numbered_lines': numbered_lines,
            'side_word_counts': side_words,
        }

    split_percent = round(split_ratio * 100, 2)
    crop_percent = (
        [0.0, 0.0, split_percent, 100.0]
        if toc_side == 'left'
        else [split_percent, 0.0, 100.0, 100.0]
    )
    return {
        'detected': True,
        'method': 'central-text-gutter-and-toc-numbered-lines',
        'source': source,
        'side': toc_side,
        'split_percent': split_percent,
        'gutter_percent': [round(gap_start / bins_count * 100, 2),
                           round(gap_end / bins_count * 100, 2)],
        'crop_percent': crop_percent,
        'heading': heading['text'],
        'heading_x_percent': round(heading_center / page_width * 100, 2),
        'numbered_lines': numbered_lines,
        'side_word_counts': side_words,
    }


def extract_native_toc_text(page, crop_percent):
    """Извлекает текст содержания из PDF text layer в пределах выбранной половины."""
    import collections

    page_width = max(1.0, float(page.rect.width))
    x0 = page_width * float(crop_percent[0]) / 100
    x1 = page_width * float(crop_percent[2]) / 100
    grouped = collections.defaultdict(list)
    for item in page.get_text('words', sort=True):
        if len(item) < 8:
            continue
        wx0, wy0, wx1, wy1, value, block_no, line_no, _word_no = item[:8]
        if not str(value or '').strip():
            continue
        center = (float(wx0) + float(wx1)) / 2
        if not x0 <= center <= x1:
            continue
        grouped[(block_no, line_no)].append(item)

    lines = []
    for line_words in grouped.values():
        line_words.sort(key=lambda item: item[0])
        lines.append((
            min(float(item[1]) for item in line_words),
            ' '.join(str(item[4]).strip() for item in line_words
                     if str(item[4]).strip())
        ))
    lines.sort(key=lambda item: item[0])
    if not lines:
        return ''
    return 'Содержание\n' + '\n'.join(value for _y, value in lines)


def tsv_to_text(tsv_text):
    """Восстанавливает текстовую страницу из координатных строк TSV."""
    parsed = parse_tesseract_tsv(tsv_text)
    output = []
    for line in parsed['lines']:
        words = [item['text'] for item in line['words'] if item['text'].strip()]
        if words:
            output.append(' '.join(words))
    return '\n'.join(output)


def score_fullpage_tsv(tsv_text):
    """Оценивает пригодность OCR для полнотекстового поиска, а не для оглавления."""
    parsed = parse_tesseract_tsv(tsv_text)
    words = parsed['words']
    valid_conf = [max(0.0, item['confidence']) for item in words
                  if item['confidence'] >= 0]
    average_confidence = (
        sum(valid_conf) / len(valid_conf) if valid_conf else 0.0
    )
    tokens = [item['text'].strip() for item in words if item['text'].strip()]
    alpha_tokens = [
        token for token in tokens
        if re.search(r'[А-Яа-яЁёA-Za-z]', token)
    ]
    alpha_chars = sum(ch.isalpha() for token in tokens for ch in token)
    all_chars = sum(len(token) for token in tokens)
    alpha_ratio = alpha_chars / max(1, all_chars)
    cyr_chars = sum(
        1 for token in tokens for ch in token
        if 'А' <= ch.upper() <= 'Я' or ch in 'Ёё'
    )
    cyr_ratio = cyr_chars / max(1, alpha_chars)
    junk_ratio = 1.0 - len(alpha_tokens) / max(1, len(tokens))
    average_word_length = (
        sum(len(token) for token in alpha_tokens) / max(1, len(alpha_tokens))
    )

    score = (
        average_confidence * 0.68
        + min(len(alpha_tokens), 100) * 0.24
        + alpha_ratio * 28
        + min(average_word_length, 8) * 1.2
        - junk_ratio * 22
    )
    metrics = {
        'words': len(tokens),
        'alpha_words': len(alpha_tokens),
        'average_confidence': round(average_confidence, 2),
        'alpha_ratio': round(alpha_ratio, 4),
        'cyrillic_ratio': round(cyr_ratio, 4),
        'junk_ratio': round(junk_ratio, 4),
        'average_word_length': round(average_word_length, 2),
        'lines': len(parsed['lines']),
        'score': round(score, 2),
    }
    good = (
        len(alpha_tokens) >= 14
        and average_confidence >= 62
        and alpha_ratio >= 0.58
        and junk_ratio <= 0.30
    )
    acceptable = (
        len(alpha_tokens) >= 7
        and average_confidence >= 46
        and alpha_ratio >= 0.42
    )
    return round(score, 3), metrics, good, acceptable


def auto_select_fullpage_ocr(page, executable, issue, pdf_path,
                             ocr_lang='rus+eng', threshold=170):
    """Адаптивный полнотекстовый OCR: 1 быстрый проход и до 3 резервных."""
    rendered = render_page_image(page, dpi=OCR_RENDER_DPI)
    trials = []
    best = None

    for attempt, settings in enumerate(OCR_FULLPAGE_CANDIDATES, 1):
        started = time.time()
        try:
            tsv = run_tesseract_tsv(
                page, executable, issue, pdf_path, ocr_lang=ocr_lang,
                dpi=settings['dpi'], psm=settings['psm'], oem=settings['oem'],
                preprocess=settings['preprocess'], threshold=threshold,
                timeout=90, rendered_image=rendered,
                rendered_dpi=OCR_RENDER_DPI
            )
            text = tsv_to_text(tsv)
            score, metrics, good, acceptable = score_fullpage_tsv(tsv)
            trial = {
                'settings': dict(settings), 'score': score,
                'metrics': metrics, 'error': None,
            }
            if best is None or score > best['score']:
                best = {
                    'text': text, 'score': score, 'metrics': metrics,
                    'settings': dict(settings),
                }
        except Exception as exc:
            good = acceptable = False
            trial = {
                'settings': dict(settings), 'score': -1000.0,
                'metrics': None, 'error': str(exc),
            }
        trials.append(trial)

        print(
            f'  OCR fulltext {attempt}: {settings["dpi"]} dpi, '
            f'PSM {settings["psm"]}, {settings["preprocess"]}; '
            f'{trial["score"]:.1f} ({time.time() - started:.1f} с)',
            file=sys.stderr, flush=True
        )

        # Хорошее распознавание принимаем сразу. Среднее проверяем ещё одним
        # вариантом; слабое — всеми четырьмя, чтобы не ухудшать старые сканы.
        if good:
            break
        if attempt == 1 and acceptable:
            continue
        if attempt == 2 and best and best['score'] >= 58:
            break

    if best is None:
        errors = [item['error'] for item in trials if item.get('error')]
        raise RuntimeError(
            'не удалось выполнить адаптивный OCR: ' + '; '.join(errors[:3])
        )

    confidence = (
        'high' if best['metrics']['average_confidence'] >= 70
        and best['metrics']['alpha_words'] >= 20
        else 'medium' if best['metrics']['average_confidence'] >= 48
        and best['metrics']['alpha_words'] >= 7
        else 'low'
    )
    metadata = {
        'mode': 'adaptive',
        'target': 'full_page',
        'strategy': OCR_ADAPTIVE_VERSION,
        'selected': best['settings'],
        'score': best['score'],
        'metrics': best['metrics'],
        'confidence': confidence,
        'trials_total': len(trials),
        'candidate_count': len(OCR_FULLPAGE_CANDIDATES),
        'trials': trials,
        'render_dpi': OCR_RENDER_DPI,
    }
    print(
        f"  Адаптивный OCR, PDF стр. {page.number + 1}: "
        f"{len(trials)} из {len(OCR_FULLPAGE_CANDIDATES)} попыток, "
        f"уверенность {confidence}, средняя уверенность Tesseract "
        f"{best['metrics']['average_confidence']:.1f}%"
    )
    return best['text'], metadata, rendered


def extract_toc_title_lines(tsv_text):
    """Извлекает чистые строки заголовков из левой части содержания."""
    parsed = parse_tesseract_tsv(tsv_text)
    height = max(1, parsed['height'])
    result = []

    for line in parsed['lines']:
        tokens = []
        used_confidences = []
        for word in line['words']:
            value = word['text'].strip()
            if not value:
                continue
            if value in ('—', '–', '-', '='):
                if not tokens or tokens[-1] != '—':
                    tokens.append('—')
                    used_confidences.append(max(0.0, word['confidence']))
                continue
            # Точки-лидеры могут быть отдельным токеном или частью одного
            # токена с последним словом и номером страницы (например, «спорт»....6).
            leader_match = re.search(r'[.·…_—–-]{3,}', value)
            if leader_match:
                prefix = value[:leader_match.start()].strip()
                if prefix and re.search(r'[А-Яа-яЁёA-Za-z0-9]', prefix):
                    tokens.append(prefix)
                    used_confidences.append(max(0.0, word['confidence']))
                break
            if (re.fullmatch(r'[.·…_—–-]{2,}', value)
                    or re.search(r'([А-Яа-яЁёA-Za-z])\1{2,}', value, flags=re.I)):
                break
            if not re.search(r'[А-Яа-яЁёA-Za-z0-9]', value):
                continue
            # Оставляем даже слова с неидеальной уверенностью, но отсекаем
            # почти случайные символы и типичные фрагменты точечной линии.
            if word['confidence'] < 12:
                continue
            if (len(value) >= 3
                    and len(set(re.sub(r'[^А-Яа-яЁёA-Za-z]', '', value).casefold())) <= 2
                    and re.fullmatch(r'[А-Яа-яЁёA-Za-z]+', value)):
                continue
            tokens.append(value)
            used_confidences.append(max(0.0, word['confidence']))

        if not tokens:
            continue
        # При широком crop последняя цифра страницы может попасть и в OCR
        # заголовка. Удаляем её только у крайнего правого токена, чтобы не
        # затронуть числа внутри названий (например, «задания 7-8»).
        if (tokens and re.fullmatch(r'\d{1,3}', tokens[-1])
                and line['words']
                and (line['words'][-1]['x'] + line['words'][-1]['w'])
                / max(1, parsed['width']) >= 0.90):
            tokens.pop()
            if used_confidences:
                used_confidences.pop()
        title = clean_article_title(' '.join(tokens))
        title = re.sub(r'\bИЗ\b', 'из', title)
        title = re.sub(r'\bНА\b', 'на', title)
        title = re.sub(r'\bУ\b', 'у', title)
        letters = [char for char in title if char.isalpha()]
        words = re.findall(r'[А-Яа-яЁёA-Za-z]{2,}', title)
        cyrillic = sum(
            1 for char in letters
            if 'А' <= char.upper() <= 'Я' or char in 'Ёё'
        )
        cyrillic_ratio = cyrillic / max(1, len(letters))
        if len(letters) < 4 or not words or len(words) > 15 or len(title) > 125:
            continue
        if cyrillic_ratio < 0.45 and not re.search(r'[A-Za-z]{3,}', title):
            continue
        result.append({
            'title': title,
            'y_ratio': line['y'] / height,
            'y': line['y'],
            'confidence': round(
                sum(used_confidences) / max(1, len(used_confidences)), 2
            ),
            'min_word_confidence': round(min(used_confidences), 2)
                if used_confidences else 0.0,
        })

    # Tesseract может выдавать блоки не в вертикальном порядке (особенно
    # на разворотах). Для сопоставления номеров и объединения переносов
    # строки содержания сортируем сверху вниз.
    result.sort(key=lambda item: (item['y_ratio'], item['y'], item['title'].casefold()))

    # Удаляем дублирующиеся строки, возникающие из-за разбиения OCR на блоки.
    unique = []
    for item in result:
        if unique and item['title'].casefold() == unique[-1]['title'].casefold() \
                and abs(item['y_ratio'] - unique[-1]['y_ratio']) < 0.004:
            if item['confidence'] > unique[-1]['confidence']:
                unique[-1] = item
            continue
        unique.append(item)
    return unique


def collect_toc_number_candidates(page, executable, issue, pdf_path, crop,
                                  max_page=500, rendered_image=None,
                                  rendered_dpi=None, number_passes=None):
    """Распознаёт узкую правую колонку с номерами страниц несколькими способами."""
    passes = list(number_passes or NUMBER_OCR_PASSES)
    candidates = []
    for settings in passes:
        tsv = run_tesseract_tsv(
            page, executable, issue, pdf_path, ocr_lang='eng',
            dpi=settings['dpi'], psm=settings['psm'], oem=3,
            preprocess=settings['preprocess'], crop=crop,
            relative_crop=settings['relative_crop'],
            whitelist='0123456789', timeout=30,
            rendered_image=rendered_image, rendered_dpi=rendered_dpi
        )
        parsed = parse_tesseract_tsv(tsv)
        height = max(1, parsed['height'])
        for word in parsed['words']:
            token = word['text'].strip()
            if not re.fullmatch(r'\d{1,3}', token):
                continue
            number = int(token)
            if not 1 <= number <= max_page:
                continue
            y_ratio = (word['y'] + word['h'] / 2) / height
            if not 0.06 <= y_ratio <= 0.88:
                continue
            confidence = max(0.0, word['confidence'])
            effective_confidence = max(confidence, 25.0 if settings['name'].endswith('otsu') else 0.0)
            candidates.append({
                'page': number,
                'y_ratio': y_ratio,
                'confidence': round(confidence, 2),
                'quality': round(effective_confidence + settings.get('bonus', 0), 2),
                'source': settings['name'],
                'settings': {
                    'dpi': settings['dpi'], 'psm': settings['psm'],
                    'preprocess': settings['preprocess'],
                    'relative_crop': list(settings['relative_crop']),
                },
            })
    return candidates, passes


def assign_toc_page_numbers(title_lines, number_candidates, tolerance=0.009):
    """Сопоставляет цифры с ближайшими строками без требования возрастания страниц.

    Оглавления часто сгруппированы по рубрикам, поэтому номера статей могут
    идти не по порядку (например, 6, 17, 8, 20). Геометрическая близость строки
    надёжнее глобального ограничения на последовательность номеров.
    """
    per_line = [[] for _ in title_lines]
    for candidate in number_candidates:
        if not title_lines:
            break
        nearest_index = min(
            range(len(title_lines)),
            key=lambda index: abs(title_lines[index]['y_ratio'] - candidate['y_ratio'])
        )
        distance = abs(title_lines[nearest_index]['y_ratio'] - candidate['y_ratio'])
        if distance > tolerance:
            continue
        item = dict(candidate)
        item['distance'] = distance
        item['quality'] = round(candidate['quality'] - distance * 1000, 2)
        per_line[nearest_index].append(item)

    options = []
    selected = []
    for candidates in per_line:
        by_page = {}
        for candidate in candidates:
            page_no = candidate['page']
            if page_no not in by_page or candidate['quality'] > by_page[page_no]['quality']:
                by_page[page_no] = candidate
        line_options = sorted(
            by_page.values(), key=lambda item: item['quality'], reverse=True
        )
        options.append(line_options)
        selected.append(line_options[0] if line_options else None)

    return selected, per_line


def targeted_toc_number_ocr(page, executable, issue, pdf_path, base_crop,
                            title_line, dpi=300, rendered_image=None,
                            rendered_dpi=None, number_x_range=(0.86, 0.92)):
    """Резервное распознавание номера в узком горизонтальном фрагменте строки."""
    relative_y = title_line['y_ratio']
    band = 0.012
    attempts = []
    for preprocess in ('none',):
        try:
            tsv = run_tesseract_tsv(
                page, executable, issue, pdf_path, ocr_lang='eng',
                dpi=dpi, psm=13, oem=3, preprocess=preprocess,
                crop=base_crop,
                relative_crop=(
                    number_x_range[0], max(0.0, relative_y - band),
                    number_x_range[1], min(1.0, relative_y + band)
                ),
                whitelist='0123456789', timeout=15,
                rendered_image=rendered_image, rendered_dpi=rendered_dpi
            )
        except Exception:
            continue
        parsed = parse_tesseract_tsv(tsv)
        for word in parsed['words']:
            value = word['text'].strip()
            if not re.fullmatch(r'\d{1,3}', value):
                continue
            number = int(value)
            if 1 <= number <= 500:
                attempts.append({
                    'page': number,
                    'preprocess': preprocess,
                    'psm': 13,
                    'confidence': word['confidence'],
                })
    if not attempts:
        return None
    attempts.sort(key=lambda item: (
        item['confidence'],
        item['preprocess'] == 'none',
    ), reverse=True)
    return attempts[0]


def build_toc_layout_text(title_lines, number_candidates, page, executable,
                          issue, pdf_path, base_crop, recover_missing=False,
                          dpi=300, rendered_image=None, rendered_dpi=None,
                          title_relative_crop=(0.0, 0.0, 0.82, 1.0),
                          number_passes=None, number_x_range=(0.86, 0.92)):
    """Формирует текст содержания из двух OCR-колонок и вертикальных координат."""
    selected, per_line = assign_toc_page_numbers(title_lines, number_candidates)
    recovery = []

    if recover_missing:
        # Восстанавливаем пропущенные номера в отдельных строках. Порядок
        # страниц не ограничиваем: оглавление может быть сгруппировано по рубрикам.
        for index, (line, chosen, options) in enumerate(zip(title_lines, selected, per_line)):
            if chosen is not None:
                continue
            looks_numbered = bool(re.search(r'\d', line.get('title', '')))
            if not options and not looks_numbered:
                continue
            recovered = targeted_toc_number_ocr(
                page, executable, issue, pdf_path, base_crop, line, dpi=dpi,
                rendered_image=rendered_image, rendered_dpi=rendered_dpi,
                number_x_range=number_x_range
            )
            if not recovered:
                continue
            if 1 <= recovered['page'] <= 500:
                selected[index] = {
                    'page': recovered['page'],
                    'source': 'targeted-row-ocr',
                    'confidence': recovered.get('confidence'),
                    'quality': 40,
                    'settings': {
                        'dpi': dpi, 'preprocess': recovered['preprocess'],
                        'psm': recovered['psm'],
                        'relative_crop': [number_x_range[0],
                                          max(0, line['y_ratio'] - 0.008),
                                          number_x_range[1],
                                          min(1, line['y_ratio'] + 0.008)],
                    },
                }
                recovery.append({
                    'title': line['title'], **recovered
                })

    title_refinements = []
    merged_previous_indices = set()
    if recover_missing:
        # Многострочные названия объединяем целиком: номер страницы обычно
        # стоит только в последней строке заголовка. Останавливаемся на рубрике,
        # самостоятельной статье или заметном вертикальном разрыве.
        for index, (line, chosen) in enumerate(zip(title_lines, selected)):
            if chosen is None:
                continue
            parts = [line['title']]
            previous_index = index - 1
            while previous_index >= 0 and selected[previous_index] is None:
                previous = title_lines[previous_index]
                following = title_lines[previous_index + 1]
                vertical_gap = following['y_ratio'] - previous['y_ratio']
                previous_words = re.findall(
                    r'[А-Яа-яЁёA-Za-z]{2,}', previous['title']
                )
                if (vertical_gap <= 0 or vertical_gap > 0.019
                        or len(previous_words) < 2
                        or is_toc_heading(previous['title'])
                        or is_toc_section(previous['title'])):
                    break
                parts.insert(0, previous['title'])
                merged_previous_indices.add(previous_index)
                previous_index -= 1
            if len(parts) > 1:
                old_title = line['title']
                merged_title = clean_article_title(' '.join(parts))
                if merged_title and merged_title.casefold() != old_title.casefold():
                    line['title'] = merged_title
                    title_refinements.append({
                        'old_title': old_title,
                        'new_title': merged_title,
                        'method': 'join-preceding-continuation-lines',
                    })

        # Низкоуверенные слова перечитываем отдельно в 400 DPI. Основной
        # рендер 300 DPI повторно не используем через апскейл: для этого редкого
        # этапа создаём один более детальный рендер и переиспользуем его для строк.
        refinement_image = rendered_image
        refinement_dpi = rendered_dpi
        needs_refinement = any(
            number is not None and line.get('min_word_confidence', 100) < 40
            for line, number in zip(title_lines, selected)
        )
        if needs_refinement:
            refinement_image = render_page_image(page, dpi=400)
            refinement_dpi = 400

        # Низкоуверенные слова перечитываем отдельно: на короткой горизонтальной
        # полосе Tesseract лучше различает буквы и не захватывает точки-лидеры.
        for line, number in zip(title_lines, selected):
            if number is None or line.get('min_word_confidence', 100) >= 40:
                continue
            try:
                row_tsv = run_tesseract_tsv(
                    page, executable, issue, pdf_path, ocr_lang='rus',
                    dpi=400, psm=7, oem=3, preprocess='gray',
                    crop=base_crop,
                    relative_crop=(
                        title_relative_crop[0], max(0.0, line['y_ratio'] - 0.012),
                        title_relative_crop[2], min(1.0, line['y_ratio'] + 0.012)
                    ),
                    timeout=20,
                    rendered_image=refinement_image, rendered_dpi=refinement_dpi
                )
                refined_lines = extract_toc_title_lines(row_tsv)
                if not refined_lines:
                    continue
                refined_title = refined_lines[0]['title']
                old_words = re.findall(r'[А-Яа-яЁёA-Za-z]{2,}', line['title'])
                new_words = re.findall(r'[А-Яа-яЁёA-Za-z]{2,}', refined_title)
                if (len(new_words) >= max(1, len(old_words) - 1)
                        and len(refined_title) <= 125
                        and refined_title.casefold() != line['title'].casefold()
                        and not is_toc_heading(refined_title)):
                    old_title = line['title']
                    line['title'] = refined_title
                    title_refinements.append({
                        'old_title': old_title,
                        'new_title': refined_title,
                        'settings': {
                            'dpi': 400, 'psm': 7, 'oem': 3,
                            'lang': 'rus', 'preprocess': 'gray',
                            'relative_crop': [
                                title_relative_crop[0], max(0.0, line['y_ratio'] - 0.012),
                                title_relative_crop[2], min(1.0, line['y_ratio'] + 0.012)
                            ],
                        },
                    })
            except Exception:
                continue

    rows = []
    for line, number in zip(title_lines, selected):
        if number is None:
            continue
        title = line['title']
        rows.append({
            'title': title,
            'page': number['page'],
            'y_ratio': round(line['y_ratio'], 6),
            'title_confidence': line.get('confidence'),
            'number_source': number.get('source'),
            'number_confidence': number.get('confidence'),
            'title_source': (
                'multiline-joined'
                if any(
                    item.get('method') == 'join-preceding-continuation-lines'
                    and item.get('new_title') == title
                    for item in title_refinements
                )
                else 'refined-row-ocr'
                if any(
                    item.get('new_title') == title and item.get('settings')
                    for item in title_refinements
                )
                else 'title-column-tsv'
            ),
        })

    synthetic = ['Содержание']
    synthetic.extend(f"{row['title']}  {row['page']}" for row in rows)
    layout = {
        'method': 'two-column-coordinate-matching',
        'title_column_percent_of_crop': [
            round(title_relative_crop[0] * 100),
            round(title_relative_crop[2] * 100),
        ],
        'number_column_passes': [
            {
                'name': item['name'],
                'relative_crop': list(item['relative_crop']),
                'dpi': item['dpi'], 'psm': item['psm'],
                'preprocess': item['preprocess'],
            }
            for item in (number_passes or NUMBER_OCR_PASSES)
        ],
        'page_number_assignment': 'nearest-line-independent-order',
        'matched_rows': rows,
        'unmatched_title_lines': [
            line['title'] for index, (line, number) in enumerate(zip(title_lines, selected))
            if number is None and index not in merged_previous_indices
        ],
        'number_candidates_total': len(number_candidates),
        'targeted_recovery': recovery,
        'title_refinements': title_refinements,
    }
    return '\n'.join(synthetic), layout


NUMBER_OCR_PASSES = (
    {
        'name': 'right-column-raw',
        'relative_crop': (0.82, 0.0, 1.0, 1.0),
        'dpi': 300, 'psm': 11, 'preprocess': 'none',
    },
    {
        'name': 'right-column-gray',
        'relative_crop': (0.86, 0.0, 1.0, 1.0),
        'dpi': 300, 'psm': 11, 'preprocess': 'gray',
    },
    {
        'name': 'right-column-otsu',
        'relative_crop': (0.86, 0.0, 1.0, 1.0),
        'dpi': 300, 'psm': 6, 'preprocess': 'otsu',
    },
)

def auto_select_ocr(page, executable, issue, pdf_path, ocr_lang='rus+eng',
                    crop=None, threshold=170, rendered_image=None,
                    rendered_dpi=None):
    """Перебирает OCR-параметры и выбирает лучший результат для содержания."""
    trials = []
    best = None
    if rendered_image is None:
        rendered_image = render_page_image(page, dpi=OCR_RENDER_DPI)
        rendered_dpi = OCR_RENDER_DPI
    base_candidates = tuple(
        settings for settings in OCR_AUTO_CANDIDATES
        if settings['dpi'] in (200, 300)
        and settings['psm'] in (4, 6, 11)
        and settings['preprocess'] in ('none', 'gray')
        and not (
            settings['dpi'] == 300 and settings['psm'] == 11
            and settings['preprocess'] == 'gray'
        )
    )
    color_candidates = tuple(
        settings for settings in OCR_AUTO_CANDIDATES
        if settings['dpi'] == 300
        and settings['psm'] in (4, 11)
        and settings['preprocess'] in ('red', 'blue')
    )
    # Цветовые каналы особенно полезны для старых журналов с цветными фонами.
    # Они запускаются после обычных вариантов и только если ранняя оценка
    # не позволила остановить подбор.
    candidates = (
        base_candidates + color_candidates
        if crop else tuple(OCR_AUTO_CANDIDATES)
    )
    total = len(candidates)
    max_page = max(20, page.parent.page_count * 2 + 4)

    base_crop = crop
    title_relative_crop = (0.0, 0.0, 0.82, 1.0)
    number_x_range = (0.86, 0.92)
    page_region = None
    is_full_page_crop = (
        crop is None or tuple(crop) == (0, 0, 100, 100)
    )
    if crop and is_full_page_crop:
        page_region = detect_toc_page_region(
            page, executable, issue, pdf_path, ocr_lang=ocr_lang,
            rendered_image=rendered_image, rendered_dpi=rendered_dpi
        )
        if page_region and page_region.get('detected'):
            base_crop = tuple(page_region['crop_percent'])
            # На половине разворота номер страницы стоит у внешнего края,
            # а не на 82% ширины всего PDF-листа.
            title_relative_crop = (0.0, 0.0, 0.99, 1.0)
            number_x_range = (0.94, 1.0)

    if page_region is None:
        page_region = {
            'detected': False,
            'reason': 'автоопределение разворота не запускалось для заданной области OCR',
        }

    # Если разворот обнаружен по встроенному текстовому слою PDF, сначала
    # пробуем извлечь оглавление напрямую: это точнее OCR и не требует трёх
    # дополнительных распознаваний. При недостаточном качестве ниже остаётся
    # полноценный координатный OCR fallback.
    if (crop and page_region.get('detected')
            and page_region.get('source') == 'pdf_text_layer'):
        try:
            native_text = extract_native_toc_text(
                page, page_region['crop_percent']
            )
            native_score, native_metrics = score_toc_ocr(
                native_text, max_page=max_page
            )
            native_articles = extract_articles(
                [native_text], 0, max_page=max_page
            )
            good_native_articles = []
            for article in native_articles:
                title = article.get('title', '')
                words = re.findall(r'[А-Яа-яЁёA-Za-z]{2,}', title)
                letters = [char for char in title if char.isalpha()]
                cyrillic = sum(
                    1 for char in letters
                    if 'А' <= char.upper() <= 'Я' or char in 'Ёё'
                )
                cyrillic_ratio = cyrillic / max(1, len(letters))
                if (len(words) >= 2 and 8 <= len(title) <= 200
                        and (cyrillic_ratio >= 0.55 or not cyrillic)):
                    good_native_articles.append(article)

            if (len(native_articles) >= 6
                    and len(good_native_articles) >= max(
                        6, int(len(native_articles) * 0.75)
                    )
                    and native_metrics.get('valid_rows', 0) >= 6):
                page_region['native_extraction'] = {
                    'article_count': len(native_articles),
                    'quality_article_count': len(good_native_articles),
                    'score': native_score,
                }
                native_layout = {
                    'method': 'pdf-text-layer-spread-half',
                    'title_column_percent_of_crop': [0, 100],
                    'number_column_passes': [],
                    'page_number_assignment': 'embedded-in-pdf-text-layer',
                    'matched_rows': [
                        {
                            'title': article['title'],
                            'page': article['page'],
                            'title_source': 'pdf-text-layer',
                            'number_source': 'pdf-text-layer',
                        }
                        for article in native_articles
                    ],
                    'unmatched_title_lines': [],
                    'number_candidates_total': 0,
                    'targeted_recovery': [],
                    'title_refinements': [],
                }
                result = {
                    'mode': 'auto',
                    'target': 'toc_spread_half_layout',
                    'selected': {'source': 'pdf_text_layer'},
                    'score': native_score,
                    'metrics': native_metrics,
                    'confidence': 'high' if len(native_articles) >= 6 else 'medium',
                    'trials_total': 0,
                    'candidate_count': 0,
                    'trials_succeeded': 0,
                    'candidates': [],
                    'trials': [],
                    'layout': native_layout,
                    'page_region': page_region,
                    'number_ocr': {'source': 'pdf_text_layer', 'passes': [],
                                   'candidate_count': 0},
                }
                print(
                    f'  Содержание из текстового слоя PDF, PDF стр. {page.number + 1}: '
                    f'{len(native_articles)} статей; OCR дополнительной области не нужен.'
                )
                return native_text, result
        except Exception:
            # Ошибка извлечения native text layer не должна блокировать OCR.
            pass

    number_passes_for_layout = (
        [
            {
                'name': 'spread-edge-raw',
                'relative_crop': (0.92, 0.0, 1.0, 1.0),
                'dpi': 300, 'psm': 11, 'preprocess': 'none', 'bonus': 0,
            },
            {
                'name': 'spread-edge-gray',
                'relative_crop': (0.94, 0.0, 1.0, 1.0),
                'dpi': 300, 'psm': 11, 'preprocess': 'gray', 'bonus': 0,
            },
            {
                'name': 'spread-edge-otsu',
                'relative_crop': (0.94, 0.0, 1.0, 1.0),
                'dpi': 300, 'psm': 6, 'preprocess': 'otsu', 'bonus': 0,
            },
        ] if page_region.get('detected') else list(NUMBER_OCR_PASSES)
    )

    # Номера страниц распознаём один раз: их геометрия не зависит от настроек
    # распознавания заголовков, поэтому не нужно повторять эти проходы для
    # каждой комбинации автоподбора.
    number_candidates = []
    number_passes = []
    if crop:
        number_candidates, number_passes = collect_toc_number_candidates(
            page, executable, issue, pdf_path, base_crop, max_page=max_page,
            rendered_image=rendered_image, rendered_dpi=rendered_dpi,
            number_passes=number_passes_for_layout
        )

    for attempt, settings in enumerate(candidates, 1):
        settings = dict(settings)
        trial_started = time.time()
        print(f'  Автоподбор OCR: вариант {attempt}/{total}', end='\r',
              file=sys.stderr, flush=True)
        layout = None
        title_lines = None
        metrics = {}
        try:
            if crop:
                title_tsv = run_tesseract_tsv(
                    page, executable, issue, pdf_path, ocr_lang=ocr_lang,
                    dpi=settings['dpi'], psm=settings['psm'], oem=settings['oem'],
                    preprocess=settings['preprocess'], threshold=threshold,
                    crop=base_crop, relative_crop=title_relative_crop,
                    timeout=30, rendered_image=rendered_image,
                    rendered_dpi=rendered_dpi
                )
                title_lines = extract_toc_title_lines(title_tsv)
                text, layout = build_toc_layout_text(
                    title_lines, number_candidates, page, executable, issue,
                    pdf_path, base_crop, recover_missing=False, dpi=settings['dpi'],
                    rendered_image=rendered_image, rendered_dpi=rendered_dpi,
                    title_relative_crop=title_relative_crop,
                    number_passes=number_passes_for_layout,
                    number_x_range=number_x_range
                )
            else:
                text = run_tesseract_ocr(
                    page, executable, issue, pdf_path, ocr_lang=ocr_lang,
                    dpi=settings['dpi'], psm=settings['psm'], oem=settings['oem'],
                    preprocess=settings['preprocess'], threshold=threshold,
                    timeout=30
                )
                layout = None

            score, metrics = score_toc_ocr(
                text, max_page=max_page
            )
            if layout:
                title_confidence_sum = sum(
                    float(row.get('title_confidence') or 0)
                    for row in layout.get('matched_rows', [])
                )
                score += title_confidence_sum
                metrics['title_confidence_sum'] = round(title_confidence_sum, 2)
                metrics['title_confidence_avg'] = round(
                    title_confidence_sum / max(
                        1, len(layout.get('matched_rows', []))
                    ), 2
                )
            trial = {
                'settings': settings, 'score': score,
                'metrics': metrics, 'error': None,
            }
            if best is None or score > best['score']:
                best = {
                    'text': text, 'score': score, 'metrics': metrics,
                    'settings': settings, 'layout': layout,
                    'title_lines': title_lines if crop else None,
                }
        except Exception as exc:
            trial = {
                'settings': settings, 'score': -1000.0,
                'metrics': None, 'error': str(exc),
            }
        trials.append(trial)
        print(
            f'  OCR {attempt}/{total}: {settings["dpi"]} dpi, '
            f'PSM {settings["psm"]}, {settings["preprocess"]} — '
            f'{trial["score"]:.1f} ({time.time() - trial_started:.1f} с)',
            file=sys.stderr, flush=True
        )
        if crop and layout:
            matched = layout.get('matched_rows', [])
            confidence_values = [
                float(row.get('title_confidence') or 0) for row in matched
            ]
            average_title_confidence = (
                sum(confidence_values) / len(confidence_values)
                if confidence_values else 0
            )
            minimum_attempts = 3 if page_region.get('detected') else 1
            if (attempt >= minimum_attempts and len(matched) >= 6
                    and average_title_confidence >= 62
                    and metrics.get('cyrillic_ratio', 0) >= 0.45):
                break

    print(' ' * 60, file=sys.stderr, end='\r', flush=True)
    if best is None:
        errors = [item['error'] for item in trials if item.get('error')]
        raise RuntimeError('не удалось выполнить ни один вариант автоподбора OCR: '
                           + '; '.join(errors[:3]))
    if not str(best.get('text') or '').strip():
        raise RuntimeError('все варианты автоподбора OCR вернули пустой текст')

    # После выбора лучшего распознавания заголовков выполняем точечную попытку
    # для строк, в которых массовый OCR не нашёл номер страницы.
    if crop and best.get('title_lines'):
        best['text'], best['layout'] = build_toc_layout_text(
            best['title_lines'], number_candidates, page, executable, issue,
            pdf_path, base_crop, recover_missing=True,
            dpi=best['settings']['dpi'],
            rendered_image=rendered_image, rendered_dpi=rendered_dpi,
            title_relative_crop=title_relative_crop,
            number_passes=number_passes_for_layout,
            number_x_range=number_x_range
        )
        best['score'], best['metrics'] = score_toc_ocr(
            best['text'], max_page=max_page
        )
        title_confidence_sum = sum(
            float(row.get('title_confidence') or 0)
            for row in best['layout'].get('matched_rows', [])
        )
        best['score'] += title_confidence_sum
        best['metrics']['title_confidence_sum'] = round(title_confidence_sum, 2)
        best['metrics']['title_confidence_avg'] = round(
            title_confidence_sum / max(
                1, len(best['layout'].get('matched_rows', []))
            ), 2
        )

    selected = dict(best['settings'])
    confidence = (
        'high' if best['metrics']['valid_rows'] >= 6
        else 'medium' if best['metrics']['valid_rows'] >= 3
        else 'low'
    )
    result = {
        'mode': 'auto',
        'target': (
            'toc_spread_half_layout'
            if crop and page_region.get('detected')
            else 'toc_crop_layout' if crop else 'full_page'
        ),
        'selected': selected,
        'score': best['score'],
        'metrics': best['metrics'],
        'confidence': confidence,
        'trials_total': len(trials),
        'candidate_count': total,
        'trials_succeeded': sum(1 for item in trials if not item.get('error')),
        'candidates': list(candidates),
        'trials': trials,
    }
    if crop:
        result['layout'] = best.get('layout')
        result['page_region'] = page_region
        result['number_ocr'] = {
            'passes': [
                {
                    'name': item['name'],
                    'relative_crop': list(item['relative_crop']),
                    'dpi': item['dpi'], 'psm': item['psm'],
                    'preprocess': item['preprocess'],
                }
                for item in number_passes
            ],
            'candidate_count': len(number_candidates),
        }

    print(
        f"  Автоподбор OCR, PDF стр. {page.number + 1}: "
        f"лучший DPI={selected['dpi']}, PSM={selected['psm']}, "
        f"preprocess={selected['preprocess']}; "
        f"оценка {best['score']}, качественных строк {best['metrics']['valid_rows']} "
        f"({len(trials)} из {total} попыток; уверенность: {confidence})"
    )
    if crop and best.get('layout'):
        print(
            f"  Координатное содержание: найдено строк с номерами "
            f"{best['layout']['matched_rows'].__len__()}, "
            f"без номера — {len(best['layout']['unmatched_title_lines'])}"
        )
    if confidence == 'low':
        print(
            '  ВНИМАНИЕ: автоподбор не нашёл достаточно надёжных строк содержания. '
            'Проверьте область OCR и результат вручную.',
            file=sys.stderr
        )
    return best['text'], result


def issue_matches_selector(issue, selector):
    """Сопоставляет --issue с ID, именем PDF или сочетанием ГОД_НОМЕР."""
    value = str(selector or '').strip().casefold()
    if not value:
        return False
    local_file = os.path.basename(str(issue.get('local_file') or ''))
    stem = os.path.splitext(local_file)[0]
    aliases = {
        str(issue.get('id') or '').casefold(),
        local_file.casefold(),
        stem.casefold(),
        f"{issue.get('year')}_{issue.get('number')}".casefold(),
        f"{issue.get('year')}-{issue.get('number')}".casefold(),
    }
    return value in aliases


def parse_ocr_pages(values):
    """Преобразует список страниц вида ['2,3', '8'] в множество номеров."""
    if not values:
        return None
    pages = set()
    for value in values:
        for part in str(value).split(','):
            part = part.strip()
            if not part:
                continue
            try:
                number = int(part)
            except ValueError as e:
                raise ValueError(f'неверный номер страницы OCR: {part!r}') from e
            if number < 1:
                raise ValueError('номера страниц PDF в --ocr-pages должны быть >= 1')
            pages.add(number)
    return pages



def parse_ocr_crop(value):
    """Разбирает прямоугольник x0,y0,x1,y1 в процентах от страницы."""
    if not value:
        return None
    try:
        coords = tuple(float(part.strip()) for part in value.split(','))
    except ValueError as e:
        raise ValueError('--ocr-crop должен иметь вид x0,y0,x1,y1') from e
    if len(coords) != 4:
        raise ValueError('--ocr-crop должен иметь ровно четыре координаты: x0,y0,x1,y1')
    x0, y0, x1, y1 = coords
    if not (0 <= x0 < x1 <= 100 and 0 <= y0 < y1 <= 100):
        raise ValueError('--ocr-crop: координаты должны быть в диапазоне 0..100, с x0<x1 и y0<y1')
    return coords


def is_likely_toc_page(text, page_no):
    """Определяет вероятные страницы содержания в первых листах журнала."""
    if page_no > 12:
        return False
    value = clean_text(text or '')
    if re.search(r'содержани[ея]|contents|table\s+of\s+contents', value, re.I):
        return True
    _, metrics = score_toc_ocr(value, max_page=1000)
    if metrics.get('valid_rows', 0) >= 2 and metrics.get('page_rows', 0) >= 2:
        return True
    # У старых цветных сканов заголовок содержания может не распознаться.
    # Страницы 2–6 с малым объёмом текста проверяем отдельным OCR оглавления.
    return 2 <= page_no <= 6 and len(value) < 350


def extract_pdf(path, issue, use_ocr=True, ocr_lang='rus+eng',
                tesseract_exe=None, ocr_dpi=200, ocr_psm=3, ocr_oem=3,
                ocr_preprocess='none', ocr_threshold=170,
                ocr_pages=None, ocr_all=False, ocr_crop=None,
                ocr_auto=False, reuse_cache=None, checkpoint_path=None):
    try:
        import pymupdf as fitz
    except ImportError as e:
        raise RuntimeError('для индексации установите PyMuPDF: python -m pip install pymupdf') from e

    doc = fitz.open(path)
    if doc.is_encrypted and not doc.authenticate(''):
        raise RuntimeError('PDF зашифрован и требует пароль')
    current_digest = sha256_file(path)
    reuse_cache_valid = bool(
        reuse_cache
        and reuse_cache.get('sha256') == current_digest
        and len(reuse_cache.get('pages', [])) == len(doc)
    )
    page_texts = []
    toc_page_texts = []
    word_pages = []
    ocr_page_metadata = []
    ocr_count = 0
    toc_ocr_count = 0
    ocr_error = None
    forced_pages = set(ocr_pages or ())
    if forced_pages and max(forced_pages) > len(doc):
        raise RuntimeError(
            f'--ocr-pages содержит страницу {max(forced_pages)}, '
            f'но в PDF только {len(doc)} страниц'
        )

    manual_settings = {
        'dpi': ocr_dpi, 'psm': ocr_psm, 'oem': ocr_oem,
        'preprocess': ocr_preprocess,
        'threshold': ocr_threshold if ocr_preprocess == 'threshold' else None,
    }
    checkpoint_options = {
        'use_ocr': use_ocr, 'tesseract_exe': tesseract_exe,
        'ocr_lang': ocr_lang, 'ocr_dpi': ocr_dpi, 'ocr_psm': ocr_psm, 'ocr_oem': ocr_oem,
        'ocr_preprocess': ocr_preprocess, 'ocr_threshold': ocr_threshold,
        'ocr_pages': forced_pages, 'ocr_all': ocr_all,
        'ocr_crop': ocr_crop, 'ocr_auto': ocr_auto,
    }
    checkpoint_signature = page_checkpoint_signature(path, checkpoint_options)
    checkpoint_pages = load_page_checkpoint(checkpoint_path, checkpoint_signature)

    for page in doc:
        page_no = page.number + 1
        cached_page = (reuse_cache['pages'][page_no - 1]
                       if reuse_cache_valid else {})
        checkpoint_page = checkpoint_pages.get(page_no)
        if checkpoint_page:
            text = checkpoint_page.get('text', '')
            toc_text = checkpoint_page.get('toc_text', text)
            page_meta = checkpoint_page.get('ocr')
            page_texts.append(text)
            toc_page_texts.append(toc_text)
            ocr_page_metadata.append(page_meta or None)
            if checkpoint_page.get('ocr_counted'):
                ocr_count += 1
            if checkpoint_page.get('toc_ocr_counted'):
                toc_ocr_count += 1
            try:
                word_pages.append(page.get_text('words'))
            except Exception:
                word_pages.append([])
            continue

        text = page.get_text('text', sort=True)
        page_ocr_meta = cached_page.get('ocr') if isinstance(cached_page, dict) else None

        if ocr_pages is not None and not ocr_all:
            # Явный список страниц означает точечную OCR-переобработку.
            # Для остальных страниц сохраняем прежний текстовый кэш и метаданные OCR.
            should_ocr = use_ocr and page_no in forced_pages
            if not should_ocr and reuse_cache_valid:
                cached_text = cached_page.get('text', '')
                if cached_text:
                    text = cached_text
        else:
            should_ocr = bool(
                use_ocr and (ocr_all or len(clean_text(text)) < 40)
            )

        toc_text = text
        page_meta = dict(page_ocr_meta) if isinstance(page_ocr_meta, dict) else {}
        page_checkpoint_ok = True
        ocr_counted = False
        toc_ocr_counted = False
        if should_ocr:
            try:
                if not tesseract_exe:
                    raise RuntimeError('не задан путь к исполняемому файлу Tesseract')
                rendered_image = None
                if ocr_auto and not ocr_crop:
                    recognized, auto_meta, rendered_image = auto_select_fullpage_ocr(
                        page, tesseract_exe, issue, path,
                        ocr_lang=ocr_lang, threshold=ocr_threshold
                    )
                    page_meta['full_page'] = auto_meta
                else:
                    recognized = run_tesseract_ocr(
                        page, tesseract_exe, issue, path, ocr_lang=ocr_lang,
                        dpi=ocr_dpi, psm=ocr_psm, oem=ocr_oem,
                        preprocess=ocr_preprocess, threshold=ocr_threshold
                    )
                    page_meta['full_page'] = {
                        'mode': 'manual', 'settings': dict(manual_settings),
                    }
                # При принудительном OCR используем результат Tesseract даже
                # если в PDF был старый, но формально непустой текстовый слой.
                if clean_text(recognized):
                    text = recognized
                    toc_text = recognized
                    ocr_count += 1
                    ocr_counted = True

                elif reuse_cache_valid:
                    text = cached_page.get('text', text)
                    toc_text = text

                # Полнотекстовый OCR остаётся быстрым. Для первых страниц,
                # похожих на содержание (в том числе плохо распознанных),
                # отдельно запускается координатный OCR оглавления.
                if (ocr_auto and not ocr_crop and rendered_image is not None
                        and is_likely_toc_page(text, page_no)):
                    try:
                        toc_recognized, toc_meta = auto_select_ocr(
                            page, tesseract_exe, issue, path,
                            ocr_lang=ocr_lang, crop=(0, 0, 100, 100),
                            threshold=ocr_threshold,
                            rendered_image=rendered_image,
                            rendered_dpi=OCR_RENDER_DPI
                        )
                        page_meta['toc'] = toc_meta
                        matched_rows = (
                            toc_meta.get('layout', {}).get('matched_rows', [])
                            if isinstance(toc_meta, dict) else []
                        )
                        if matched_rows and clean_text(toc_recognized):
                            toc_text = toc_recognized
                            toc_ocr_count += 1
                            toc_ocr_counted = True
                    except Exception as toc_exc:
                        page_checkpoint_ok = False
                        if ocr_error is None:
                            ocr_error = f'адаптивный OCR содержания: {toc_exc}'
                        page_meta['toc'] = {
                            'mode': 'auto', 'target': 'toc_crop_layout',
                            'error': str(toc_exc),
                        }
                        append_ocr_log(
                            os.path.join(os.path.dirname(os.path.abspath(path)),
                                         'azimut_ocr.log'),
                            f'\n[{datetime.now().astimezone().isoformat(timespec="seconds")}] '
                            f'TOC OCR | {issue.get("id", "unknown")} | '
                            f'{os.path.basename(path)} | PDF page {page_no}\n{toc_exc}\n'
                        )
                rendered_image = None
            except Exception as e:
                if ocr_error is None:
                    ocr_error = str(e)
                page_checkpoint_ok = False
                page_meta['full_page'] = {
                    'mode': 'auto' if ocr_auto and not ocr_crop else 'manual',
                    'settings': dict(manual_settings), 'error': str(e),
                }
                if reuse_cache_valid:
                    text = cached_page.get('text', text)
                    toc_text = text

        # Страницы с уже встроенным текстовым слоем могут не попадать в
        # should_ocr. Тем не менее, если среди них обнаружена страница содержания,
        # запускаем его извлечение отдельно: для разворотов native text layer
        # позволяет обойтись без повторного полноформатного OCR.
        try:
            native_page_words = page.get_text('words')
            native_page_text = page.get_text('text', sort=False)
        except Exception:
            native_page_words = []
            native_page_text = ''
        has_native_toc_heading = bool(
            len(native_page_words) >= 20
            and re.search(r'(?im)^\s*(?:содержани[ея]|contents)\b', native_page_text)
        )
        if (use_ocr and ocr_auto and not ocr_crop and not toc_ocr_counted
                and has_native_toc_heading and is_likely_toc_page(text, page_no)):
            try:
                if not tesseract_exe:
                    raise RuntimeError('не задан путь к исполняемому файлу Tesseract')
                toc_recognized, toc_meta = auto_select_ocr(
                    page, tesseract_exe, issue, path,
                    ocr_lang=ocr_lang, crop=(0, 0, 100, 100),
                    threshold=ocr_threshold
                )
                page_meta['toc'] = toc_meta
                matched_rows = (
                    toc_meta.get('layout', {}).get('matched_rows', [])
                    if isinstance(toc_meta, dict) else []
                )
                if matched_rows and clean_text(toc_recognized):
                    toc_text = toc_recognized
                    toc_ocr_count += 1
                    toc_ocr_counted = True
            except Exception as toc_exc:
                page_checkpoint_ok = False
                if ocr_error is None:
                    ocr_error = f'адаптивное извлечение содержания: {toc_exc}'
                page_meta['toc'] = {
                    'mode': 'auto', 'target': 'toc_crop_layout',
                    'error': str(toc_exc),
                }
                append_ocr_log(
                    os.path.join(os.path.dirname(os.path.abspath(path)),
                                 'azimut_ocr.log'),
                    f'\n[{datetime.now().astimezone().isoformat(timespec="seconds")}] '
                    f'TOC extraction | {issue.get("id", "unknown")} | '
                    f'{os.path.basename(path)} | PDF page {page_no}\n{toc_exc}\n'
                )

        # Дополнительный OCR области содержания. При автоподборе прогоняем
        # сетку параметров на crop и используем лучший результат только для TOC;
        # полнотекстовая страница при этом остаётся полной.
        crop_requested_page = bool(
            ocr_crop and use_ocr and
            (ocr_all or (ocr_pages is not None and page_no in forced_pages))
        )
        if crop_requested_page:
            try:
                if not tesseract_exe:
                    raise RuntimeError('не задан путь к исполняемому файлу Tesseract')
                if ocr_auto:
                    cropped, auto_meta = auto_select_ocr(
                        page, tesseract_exe, issue, path, ocr_lang=ocr_lang,
                        crop=ocr_crop, threshold=ocr_threshold
                    )
                    page_meta['toc'] = auto_meta
                else:
                    cropped = run_tesseract_ocr(
                        page, tesseract_exe, issue, path, ocr_lang=ocr_lang,
                        dpi=ocr_dpi, psm=ocr_psm, oem=ocr_oem,
                        preprocess=ocr_preprocess, threshold=ocr_threshold,
                        crop=ocr_crop
                    )
                    page_meta['toc'] = {
                        'mode': 'manual', 'settings': dict(manual_settings),
                        'crop_percent': list(ocr_crop),
                    }
                if clean_text(cropped):
                    toc_text = cropped
                    toc_ocr_count += 1
                    toc_ocr_counted = True
            except Exception as e:
                if ocr_error is None:
                    ocr_error = f'дополнительный OCR области содержания: {e}'
                page_checkpoint_ok = False
                page_meta['toc'] = {
                    'mode': 'auto' if ocr_auto else 'manual',
                    'settings': dict(manual_settings),
                    'crop_percent': list(ocr_crop), 'error': str(e),
                }

        # Если OCR выполнялся на обрезанной области, заголовок «Содержание»
        # мог не попасть в crop. Добавляем служебный маркер только для парсера.
        has_coordinate_toc = bool(
            (page_meta.get('toc') or {}).get('layout', {}).get('matched_rows')
        )
        if (ocr_crop or has_coordinate_toc) and (ocr_all or page_no in forced_pages):
            if toc_text and not re.search(r'содержани[ея]', toc_text, re.I):
                toc_text = 'Содержание\n' + toc_text
        page_texts.append(text)
        toc_page_texts.append(toc_text)
        ocr_page_metadata.append(page_meta or None)
        try:
            # Для определения печатной нумерации используем координаты
            # исходного текстового слоя. OCR plain-text не содержит координат.
            word_pages.append(page.get_text('words'))
        except Exception:
            word_pages.append([])

        if page_checkpoint_ok and checkpoint_path:
            append_page_checkpoint(checkpoint_path, {
                'kind': 'page',
                'pdf_page': page_no,
                'text': text,
                'toc_text': toc_text,
                'ocr': page_meta or None,
                'ocr_counted': ocr_counted,
                'toc_ocr_counted': toc_ocr_counted,
            })

    # При выборочной переобработке --ocr-pages пользователь явно указывает
    # страницы, которые нужно заново распознать (обычно страницы содержания).
    # Не позволяем старому OCR-тексту остальных страниц случайно попасть
    # в каталог статей: иначе отдельные фразы из обычных статей могут
    # ошибочно превратиться в пункты оглавления.
    if ocr_pages is not None and not ocr_all:
        toc_page_texts = [
            value if (index + 1) in forced_pages else ''
            for index, value in enumerate(toc_page_texts)
        ]

    offset = detect_page_offset(doc, word_pages)
    if offset == 0 and reuse_cache_valid:
        offset = reuse_cache.get('pdf_page_offset', 0)
    articles = extract_articles(toc_page_texts, offset, max_page=max(20, len(doc) * 2 + 4))
    pages = []
    source_url = issue.get('source_url') or ''
    local_file = urllib.parse.quote(issue.get('local_file') or '')
    for i, text in enumerate(page_texts, 1):
        page_data = {
            'pdf_page': i,
            'page': printed_page_number(i, offset),
            'url': f'{source_url}#page={i}' if source_url else None,
            'local_url': f'{local_file}#page={i}' if local_file else None,
            'text': clean_text(text),
        }
        if ocr_page_metadata[i - 1]:
            page_data['ocr'] = ocr_page_metadata[i - 1]
        pages.append(page_data)
    page_count = len(doc)
    doc.close()
    if ocr_error:
        ocr_log = os.path.join(os.path.dirname(os.path.abspath(path)), 'azimut_ocr.log')
        os.makedirs(os.path.dirname(os.path.abspath(ocr_log)), exist_ok=True)
        append_ocr_log(
            ocr_log,
            f'\n[{datetime.now().astimezone().isoformat(timespec="seconds")}] '
            f"ОШИБКА OCR | {issue.get('id', 'unknown')} | "
            f'{os.path.basename(path)}\n{ocr_error}\n'
        )

    settings = {
        'mode': 'disabled' if not use_ocr else ('auto' if ocr_auto else 'manual'),
        'lang': ocr_lang if use_ocr else None,
        'manual_defaults': manual_settings if use_ocr else None,
        'auto': ({
            'strategy': OCR_ADAPTIVE_VERSION,
            'full_page': {
                'candidate_strategy': 'adaptive-tsv-confidence-and-text-quality',
                'candidates': list(OCR_FULLPAGE_CANDIDATES),
                'max_attempts': len(OCR_FULLPAGE_CANDIDATES),
            },
            'toc': {
                'candidate_strategy': 'spread-aware-native-text-or-coordinate-matched-columns',
                'candidates': list(OCR_AUTO_CANDIDATES),
                'early_stop': 'spread: at least 3 variants; then 6 matched rows and title confidence >= 62',
                'color_fallbacks': ['red', 'blue'],
            },
        } if use_ocr and ocr_auto else None),
        'forced_pages': sorted(forced_pages),
        'all_pages': bool(ocr_all),
        'toc_crop_percent': list(ocr_crop) if ocr_crop else None,
        'page_results': [
            {'pdf_page': i, **metadata}
            for i, metadata in enumerate(ocr_page_metadata, 1) if metadata
        ],
    }
    return {
        'id': issue['id'],
        'sha256': current_digest,
        'page_count': page_count,
        'pdf_page_offset': offset,
        'articles': articles,
        'pages': pages,
        'text_ready': not bool(ocr_error),
        'ocr_incomplete': bool(ocr_error),
        'ocr_used': bool(ocr_count),
        'ocr_pages': ocr_count,
        'toc_ocr_pages': toc_ocr_count,
        'ocr_settings': settings,
        'text_extracted_at': now_iso(),
    }


def _extract_issue_worker(task):
    """Обрабатывает один выпуск в отдельном процессе и возвращает данные/ошибку."""
    global _WORKER_LOG_STREAM

    path = task['path']
    issue = task['issue']
    folder = os.path.dirname(os.path.abspath(path))
    fd, worker_log_path = tempfile.mkstemp(
        prefix='.azimut-worker-', suffix='.log', dir=folder
    )
    os.close(fd)

    data = None
    error = None
    try:
        with open(worker_log_path, 'w', encoding='utf-8', newline='\n') as log:
            _WORKER_LOG_STREAM = log
            try:
                with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
                    cached = load_json(task['cache_file'])
                    options = dict(task['options'])
                    data = extract_pdf(
                        path, issue, reuse_cache=cached,
                        checkpoint_path=task.get('checkpoint_path'),
                        **options
                    )
                    data['ocr_requested'] = bool(options.get('use_ocr'))
                    data['ocr_lang'] = (
                        options.get('ocr_lang')
                        if options.get('use_ocr') else None
                    )
            except Exception as exc:
                error = str(exc)
            finally:
                _WORKER_LOG_STREAM = None
    except Exception as exc:
        _WORKER_LOG_STREAM = None
        error = str(exc)

    return {
        'id': issue.get('id'),
        'data': data,
        'error': error,
        'worker_log': worker_log_path,
    }


def add_page_links(issue):
    source = issue.get('source_url') or ''
    local = issue.get('local_file') or ''
    for article in issue.get('articles', []):
        page = article.get('pdf_page') or article.get('page')
        article['url'] = f'{source}#page={page}' if source else None
        article['local_url'] = f'{urllib.parse.quote(local)}#page={page}' if local else None
    return issue


def index_stage(folder, reindex=False, use_ocr=True, ocr_lang='rus+eng',
                build_text=True, issue_selectors=None, ocr_dpi=200,
                ocr_psm=3, ocr_oem=3, ocr_preprocess='none',
                ocr_threshold=170, ocr_pages=None, ocr_all=False,
                ocr_crop=None, ocr_auto=False, ocr_workers=0,
                cover_width=None, cover_height=None, coverpart=None,
                force_covers=False):
    """Собирает публикационные индексы; обработка выпусков может идти параллельно.

    build_text=True: извлекает текст только для отсутствующих/устаревших кэшей.
    build_text=False: строго использует готовые .azimut-index/*.json; OCR и
    извлечение текста не запускаются вообще.
    ocr_workers=0: автоматически до 8 процессов с учётом CPU и свободной RAM;
    1 — последовательная обработка.
    """
    print('\n=== Этап 2. Построение индекса и публикационных файлов ===')
    manifest = load_json(manifest_path(folder))
    if not manifest or not manifest.get('issues'):
        raise RuntimeError(f'не найден {MANIFEST_NAME}; сначала запустите скрипт с --download')

    os.makedirs(os.path.join(source_dir(folder), CACHE_DIR), exist_ok=True)
    restore_caches(folder, manifest)
    candidates = []
    for issue in manifest['issues']:
        path = pdf_path_for(folder, issue)
        if valid_pdf(path):
            candidates.append((issue, path))
        else:
            issue['downloaded'] = False

    if issue_selectors:
        selected = []
        unmatched = []
        for selector in issue_selectors:
            matches = [(issue, path) for issue, path in candidates
                       if issue_matches_selector(issue, selector)]
            if not matches:
                unmatched.append(selector)
            else:
                for pair in matches:
                    if pair not in selected:
                        selected.append(pair)
        if unmatched:
            raise RuntimeError(
                'не найдены выпуски для --issue: ' + ', '.join(unmatched)
                + '. Используйте ID из azimut-manifest.json или имя локального PDF.'
            )
        candidates = selected
        if ocr_pages is not None and not ocr_all:
            without_cache = []
            for issue, path in candidates:
                cached = load_json(cache_path(folder, issue['id']))
                has_complete_pages = bool(
                    cached and cached.get('sha256') == sha256_file(path)
                    and len(cached.get('pages', [])) == cached.get('page_count')
                )
                checkpoint_file = cache_path(folder, issue['id'])[:-5] + '.pages.ndjson'
                can_resume = has_complete_pages and os.path.isfile(checkpoint_file)
                if not (has_complete_pages and cached.get('text_ready')) and not can_resume:
                    without_cache.append(os.path.basename(path))
            if without_cache:
                raise RuntimeError(
                    'для точечной обработки страниц нужен готовый кэш всего выпуска: '
                    + ', '.join(without_cache)
                    + '. Для первичной полной обработки используйте --ocr-all.'
                )
        reindex = True
        build_text = True
        print('Выборочная переобработка: ' + ', '.join(
            f'{issue.get("year")}_{issue.get("number")}' for issue, _ in candidates
        ))

    print(f'Локальных PDF для обработки: {len(candidates)}')
    if not build_text:
        print('Режим публикации: только готовые технические JSON; OCR не запускается.')
    elif reindex:
        print('Режим обработки: принудительная переиндексация '
              + ('выбранных выпусков.' if issue_selectors else 'всех выпусков.'))

    # Сначала определяем кэши и проверяем ручные пометки в главном процессе:
    # worker-процессы не должны самостоятельно задавать вопросы пользователю.
    states = []
    jobs = []
    for issue, path in candidates:
        digest = sha256_file(path)
        issue['sha256'] = digest
        issue['size'] = os.path.getsize(path)
        issue['downloaded'] = True

        cache_file = cache_path(folder, issue['id'])
        checkpoint_file = cache_file[:-5] + '.pages.ndjson'
        cached = load_json(cache_file)
        cache_valid = bool(
            cached and cached.get('sha256') == digest and cached.get('text_ready')
        )
        if cache_valid and ocr_auto:
            cached_auto = (
                (cached.get('ocr_settings') or {}).get('auto')
                if isinstance(cached.get('ocr_settings'), dict) else None
            )
            cache_valid = bool(
                isinstance(cached_auto, dict)
                and cached_auto.get('strategy') == OCR_ADAPTIVE_VERSION
            )
        needs_text = bool(build_text and (reindex or not cache_valid))
        protected = False

        # Если итоговый кэш уже успешно записан, оставшийся после аварии
        # checkpoint больше не нужен. Ручные пометки в нём не трогаем.
        if cache_valid and not needs_text and os.path.isfile(checkpoint_file):
            if not manual_edit_lines(checkpoint_file):
                remove_page_checkpoint(checkpoint_file)

        if needs_text and os.path.exists(cache_file):
            if not confirm_manual_file_action(cache_file, 'перегенерировать'):
                protected = True
                needs_text = False

        if needs_text and os.path.exists(checkpoint_file):
            if not confirm_manual_file_action(checkpoint_file, 'перегенерировать'):
                protected = True
                needs_text = False
            elif manual_edit_lines(checkpoint_file):
                remove_page_checkpoint(checkpoint_file)

        state = {
            'issue': issue, 'path': path, 'digest': digest,
            'cache_file': cache_file, 'checkpoint_file': checkpoint_file,
            'cached': cached, 'cache_valid': cache_valid,
            'protected': protected, 'needs_text': needs_text,
        }
        states.append(state)
        if needs_text:
            jobs.append(state)

    tesseract_exe = None
    if build_text and use_ocr and jobs:
        tesseract_exe = configure_tesseract(ocr_lang)

    selected_workers, cpu_count, memory_mb, safe_auto = choose_ocr_workers(
        ocr_workers, len(jobs)
    )
    if jobs:
        memory_label = (
            f'{memory_mb} МБ свободно' if memory_mb is not None
            else 'объём свободной RAM определить не удалось'
        )
        mode = (
            f'задано вручную; безопасный авто-лимит {safe_auto}'
            if ocr_workers > 0
            else f'автоматически; CPU: {cpu_count}, {memory_label}'
        )
        worker_word = (
            'процесс' if selected_workers % 10 == 1 and selected_workers % 100 != 11
            else 'процесса' if 2 <= selected_workers % 10 <= 4
            and not 12 <= selected_workers % 100 <= 14
            else 'процессов'
        )
        print(f'Параллельная обработка выпусков: {selected_workers} '
              f'{worker_word} ({mode}; максимум авто — 8)')
        if use_ocr:
            print('Внутренняя многопоточность Tesseract ограничена одним потоком на процесс.')

    progress = Progress(len(candidates))
    errors = []
    missing_cache = []
    done = indexed_count = cached_count = article_count = 0
    ocr_page_count = toc_ocr_count = covers_created = 0
    collision_ids = cover_collision_ids(manifest.get('issues', []))

    def apply_cached(state, note_prefix='кэш готов'):
        nonlocal cached_count, article_count
        issue = state['issue']
        cached = state['cached']
        cached_count += 1
        issue.update({k: cached[k] for k in (
            'sha256', 'page_count', 'pdf_page_offset', 'text_ready',
            'ocr_used', 'ocr_pages', 'toc_ocr_pages', 'ocr_settings',
            'text_extracted_at'
        ) if k in cached})
        issue['indexed'] = True
        article_count += len(cached.get('articles', []))
        return f'{note_prefix}: {os.path.basename(state["path"])}'

    def finish_candidate(state, note):
        nonlocal done, covers_created
        issue = state['issue']
        path = state['path']
        try:
            if ensure_cover_image(
                path, issue, folder,
                collision=issue.get('id') in collision_ids,
                width=cover_width, height=cover_height,
                coverpart=coverpart, force=force_covers
            ):
                covers_created += 1
        except Exception as exc:
            errors.append(f'обложка {issue.get("title", issue["id"])}: {exc}')
        done += 1
        progress.update(done, note)

    # Обрабатываем кэшированные/пропущенные выпуски, пока OCR-задачи уже
    # выполняются в пуле (если процессов больше одного).
    pending_jobs = []
    for state in states:
        if state['needs_text']:
            pending_jobs.append(state)
            continue

        issue = state['issue']
        if state['cache_valid']:
            note = apply_cached(
                state,
                'сохранён ручной кэш' if state['protected'] else 'кэш готов'
            )
        elif not build_text:
            missing_cache.append(os.path.basename(state['path']))
            issue['indexed'] = False
            issue['text_ready'] = False
            note = f'нет тех. кэша: {os.path.basename(state["path"])}'
        elif state['protected']:
            missing_cache.append(os.path.basename(state['path']))
            issue['indexed'] = False
            issue['text_ready'] = False
            note = f'ручной кэш сохранён, нет актуального: {os.path.basename(state["path"])}'
        else:
            # Защитный fallback; сюда обычно не попадаем.
            missing_cache.append(os.path.basename(state['path']))
            issue['indexed'] = False
            issue['text_ready'] = False
            note = f'нет тех. кэша: {os.path.basename(state["path"])}'
        finish_candidate(state, note)

    options = {
        'use_ocr': use_ocr,
        'ocr_lang': ocr_lang,
        'tesseract_exe': tesseract_exe,
        'ocr_dpi': ocr_dpi,
        'ocr_psm': ocr_psm,
        'ocr_oem': ocr_oem,
        'ocr_preprocess': ocr_preprocess,
        'ocr_threshold': ocr_threshold,
        'ocr_pages': ocr_pages,
        'ocr_all': ocr_all,
        'ocr_crop': ocr_crop,
        'ocr_auto': ocr_auto,
    }

    def handle_worker_result(state, result):
        nonlocal indexed_count, cached_count, article_count
        nonlocal ocr_page_count, toc_ocr_count

        merge_worker_log(result.get('worker_log'), folder)
        issue = state['issue']
        if result.get('error'):
            errors.append(f'{issue.get("title", issue["id"])}: {result["error"]}')
            issue['indexed'] = False
            finish_candidate(
                state, f'ошибка: {os.path.basename(state["path"])}'
            )
            return

        data = result.get('data')
        if not data:
            errors.append(f'{issue.get("title", issue["id"])}: worker вернул пустой результат')
            issue['indexed'] = False
            finish_candidate(
                state, f'ошибка: {os.path.basename(state["path"])}'
            )
            return

        if not atomic_json(state['cache_file'], data):
            # Если ручная пометка появилась во время обработки, старый файл
            # не затираем; используем прежний кэш, если он соответствует PDF.
            if state['cache_valid']:
                note = apply_cached(state, 'сохранён ручной кэш')
            else:
                missing_cache.append(os.path.basename(state['path']))
                issue['indexed'] = False
                issue['text_ready'] = False
                note = f'ручной кэш сохранён: {os.path.basename(state["path"])}'
            finish_candidate(state, note)
            return

        if data.get('text_ready'):
            remove_page_checkpoint(state.get('checkpoint_file'))
        else:
            errors.append(
                f'{issue.get("title", issue["id"])}: OCR завершён не полностью; '
                'контрольные точки сохранены для продолжения'
            )
        issue.update({k: data[k] for k in (
            'sha256', 'page_count', 'pdf_page_offset', 'text_ready',
            'ocr_used', 'ocr_pages', 'toc_ocr_pages', 'ocr_settings',
            'text_extracted_at'
        )})
        issue['indexed'] = bool(data.get('text_ready'))
        indexed_count += 1
        article_count += len(data.get('articles', []))
        ocr_page_count += data.get('ocr_pages', 0)
        toc_ocr_count += data.get('toc_ocr_pages', 0)
        note = (f'{issue.get("year")} №{issue.get("number")}: '
                f'{len(data.get("articles", []))} статей, '
                f'{data.get("page_count", 0)} стр.')
        finish_candidate(state, note)

    def make_task(state):
        return {
            'path': state['path'],
            'issue': state['issue'],
            'cache_file': state['cache_file'],
            'checkpoint_path': state['checkpoint_file'],
            'options': options,
        }

    if pending_jobs:
        if selected_workers == 1:
            for state in pending_jobs:
                result = _extract_issue_worker(make_task(state))
                handle_worker_result(state, result)
        else:
            with cf.ProcessPoolExecutor(max_workers=selected_workers) as pool:
                future_states = {
                    pool.submit(_extract_issue_worker, make_task(state)): state
                    for state in pending_jobs
                }
                for future in cf.as_completed(future_states):
                    state = future_states[future]
                    try:
                        result = future.result()
                    except Exception as exc:
                        result = {'error': str(exc), 'data': None, 'worker_log': None}
                    handle_worker_result(state, result)

    # Публикационные JSON пересобираются из manifest и технических кэшей.
    removed_covers = 0
    publish_blocked = not publication_is_safe(folder, manifest)
    if not publish_blocked:
        # Удаляем устаревшие изображения с прежними именами, основанными на PDF.
        removed_covers = cleanup_obsolete_covers(folder, manifest)
        save_index(folder, manifest)
        save_fulltext_indexes(folder, manifest)

    full = sum(1 for issue in assemble_index(folder, manifest)['issues']
               if issue.get('text_ready'))
    year_files = len([name for name in os.listdir(folder)
                      if name.startswith(FULLTEXT_PREFIX) and name.endswith('.json')])
    print(f'Готовых технических индексов: {full} из {len(manifest["issues"])} выпусков')
    print(f'Полнотекстовых файлов по годам: {year_files}')
    print(f'Обложек создано/обновлено: {covers_created}, удалено устаревших: {removed_covers}')
    if build_text:
        print(f'За этот запуск: заново обработано {indexed_count}, '
              f'использовано готовых кэшей {cached_count}, '
              f'обнаружено статей {article_count}, OCR-страниц {ocr_page_count}, '
              f'дополнительных OCR-областей содержания {toc_ocr_count}')
    else:
        print(f'Использовано готовых технических кэшей: {cached_count}')
    if missing_cache:
        print(f'Внимание: отсутствует/защищён технический кэш для {len(missing_cache)} выпусков:')
        for name in missing_cache:
            print('  ! ' + name)
        print('Для обработки только недостающих выпусков запустите обычный полный цикл: '
              'python tools/azimut.py. Он пропустит готовые кэши.')
        print('Для принудительной переиндексации всех выпусков используйте '
              'python tools/azimut.py --index --reindex.')
    if errors:
        print(f'Ошибок индексации/обложек: {len(errors)}')
        for error in errors:
            print('  ! ' + error)
    return bool(errors or missing_cache or publish_blocked)


def main():
    ap = argparse.ArgumentParser(description='Скачивание и индексация журнала «Азимут» (подробности — в шапке файла).')
    ap.add_argument('--download', action='store_true', help='только скачать PDF и создать начальный индекс')
    ap.add_argument('--index', action='store_true', help='только собрать публикационные JSON из готовых кэшей, без OCR')
    ap.add_argument('--covers', action='store_true',
                    help='принудительно перегенерировать обложки из локальных PDF, без OCR')
    ap.add_argument('--width', type=int, metavar='N',
                    help='ширина обложки в пикселях; по умолчанию 240, если не задан --height')
    ap.add_argument('--height', type=int, metavar='N',
                    help='высота обложки в пикселях; пропорциональная ширина')
    ap.add_argument('--coverpart', choices=('left', 'right'),
                    help='для горизонтального разворота выбрать левую или правую половину')
    ap.add_argument('--dir', default=DEFAULT_DIR,
                    help='каталог готовых JSON и обложек (по умолч. azimut)')
    ap.add_argument('--pdf-dir', metavar='DIR',
                    help='каталог PDF, кэшей и лога OCR (по умолч. external/azimut; '
                         'если задан --dir — тот же каталог)')
    ap.add_argument('--workers', type=int, default=4, help='параллельных загрузок (по умолч. 4)')
    ap.add_argument('--ocr-workers', type=int, default=0, metavar='N',
                    help='параллельная обработка выпусков: 0 — авто по CPU/RAM (до 8), 1 — последовательно')
    ap.add_argument('--force', action='store_true', help='скачивать PDF заново, даже если файл уже есть')
    ap.add_argument('--reindex', action='store_true', help='принудительно заново извлечь текст/OCR для всех PDF')
    ap.add_argument('--issue', action='append', default=[], metavar='ID',
                    help='выбрать выпуск (год_номер, имя PDF или ID); можно повторять; с --covers — только его обложку')
    ap.add_argument('--ocr-pages', action='append', default=[], metavar='LIST',
                    help='распознать только эти страницы PDF (например 2,3); остальные взять из кэша; требует --issue')
    ap.add_argument('--ocr-all', action='store_true',
                    help='распознавать все страницы каждого выпуска, который требует индексации; без --issue — все выпуски')
    ap.add_argument('--ocr-auto', action='store_true',
                    help='адаптивный OCR текста и отдельный точный OCR оглавлений; требует --ocr-pages или --ocr-all')
    ap.add_argument('--ocr-crop', metavar='RECT',
                    help='дополнительно распознать область для каталога статей (x0,y0,x1,y1 в %%); требует --ocr-pages')
    ap.add_argument('--ocr-dpi', type=int, default=200, metavar='N',
                    help='разрешение OCR, 72..600 (по умолчанию 200)')
    ap.add_argument('--ocr-psm', type=int, choices=range(14), default=3, metavar='N',
                    help='режим сегментации Tesseract, 0..13 (по умолчанию 3)')
    ap.add_argument('--ocr-oem', type=int, choices=range(4), default=3, metavar='N',
                    help='движок Tesseract, 0..3 (по умолчанию 3)')
    ap.add_argument('--ocr-preprocess', choices=('none', 'gray', 'otsu', 'threshold', 'invert', 'red', 'green', 'blue'),
                    default='none', help='предобработка изображения перед OCR (по умолчанию none)')
    ap.add_argument('--ocr-threshold', type=int, default=170, metavar='N',
                    help='порог 0..255 для --ocr-preprocess threshold (по умолчанию 170)')
    ap.add_argument('--ocr', dest='use_ocr', action='store_true',
                    help='включить OCR (режим по умолчанию; ключ оставлен для совместимости)')
    ap.add_argument('--no-ocr', dest='use_ocr', action='store_false',
                    help='отключить OCR и использовать только текстовый слой PDF')
    ap.set_defaults(use_ocr=True)
    ap.add_argument('--ocr-lang', default='rus+eng', help='языки Tesseract для OCR (по умолч. rus+eng)')
    ap.add_argument('--out', nargs='?', const='azimut_out.txt', metavar='FILE',
                    help='дублировать отчёт в файл (по умолч. azimut_out.txt)')
    a = ap.parse_args()

    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(errors='replace')
    if a.out:
        sys.stdout = Tee(sys.stdout, a.out)
    if a.workers < 1:
        ap.error('--workers должен быть не меньше 1')
    if a.ocr_workers < 0:
        ap.error('--ocr-workers должен быть 0 (авто) или не меньше 1')
    if not 72 <= a.ocr_dpi <= 600:
        ap.error('--ocr-dpi должен быть в диапазоне 72..600')
    if not 0 <= a.ocr_threshold <= 255:
        ap.error('--ocr-threshold должен быть в диапазоне 0..255')
    if a.width is not None and not 1 <= a.width <= 10000:
        ap.error('--width должен быть в диапазоне 1..10000 пикселей')
    if a.height is not None and not 1 <= a.height <= 10000:
        ap.error('--height должен быть в диапазоне 1..10000 пикселей')
    if a.covers and (a.download or a.index or a.force or a.reindex or a.ocr_all
                     or a.ocr_auto or a.ocr_pages or a.ocr_crop):
        ap.error('--covers запускается отдельно и не сочетается с --download, --index, --force или параметрами OCR')
    if (a.width is not None or a.height is not None or a.coverpart) and a.download and not a.index and not a.covers:
        ap.error('параметры обложек требуют --index, --covers или обычного полного запуска')

    issue_selectors = [
        part.strip()
        for group in a.issue
        for part in str(group).split(',')
        if part.strip()
    ]
    try:
        ocr_pages = parse_ocr_pages(a.ocr_pages)
        ocr_crop = parse_ocr_crop(a.ocr_crop)
    except ValueError as e:
        ap.error(str(e))
    # --ocr-all без --issue означает принудительный OCR всех страниц всех
    # выпусков. Точечные страницы и crop остаются выборочными операциями.
    if a.ocr_pages and not issue_selectors:
        ap.error('--ocr-pages требует указания --issue')
    if a.ocr_crop and not issue_selectors:
        ap.error('--ocr-crop требует указания --issue')
    if a.ocr_crop and not (ocr_pages or a.ocr_all):
        ap.error('--ocr-crop требует --ocr-pages или --ocr-all')
    if a.ocr_pages and a.ocr_all:
        ap.error('--ocr-pages и --ocr-all нельзя использовать одновременно')
    if a.ocr_crop:
        crop_width = ocr_crop[2] - ocr_crop[0]
        if crop_width < 50:
            print(
                f'ПРЕДУПРЕЖДЕНИЕ: --ocr-crop охватывает только {crop_width:.1f}% ширины страницы. '
                'Убедитесь, что в область попали и названия статей, и номера страниц. '
                '--ocr-auto подбирает параметры распознавания, но не меняет границы области.',
                file=sys.stderr
            )
    if a.ocr_auto and not (ocr_pages or a.ocr_all):
        ap.error('--ocr-auto требует --ocr-pages или --ocr-all')
    if issue_selectors and a.download:
        ap.error('--issue нельзя использовать вместе с --download')
    if a.ocr_all and a.download:
        ap.error('--ocr-all нельзя использовать вместе с --download')
    if (a.ocr_pages or a.ocr_all or a.ocr_auto) and not a.use_ocr:
        ap.error('--ocr-pages/--ocr-all/--ocr-auto нельзя использовать вместе с --no-ocr')

    if a.covers:
        # Отдельный режим: только обложки, без индексации и OCR.
        do_download = do_index = build_text = False
    elif issue_selectors:
        # Выбор выпуска автоматически включает выборочную переобработку:
        # загрузка не выполняется, все остальные выпуски остаются в кэше.
        do_download, do_index, build_text = False, True, True
    elif a.ocr_all:
        # Глобальный --ocr-all автоматически запускает этап индексации,
        # не скачивая PDF и не затрагивая этап загрузки.
        do_download, do_index, build_text = False, True, True
    elif not a.download and not a.index:
        # Полный цикл: скачать новые PDF, обработать только отсутствующие
        # технические кэши, затем собрать публикационные JSON и обложки.
        do_download = do_index = True
        build_text = True
    else:
        do_download, do_index = a.download, a.index
        # --index сам по себе только публикует уже готовые данные.
        # Извлечение текста разрешено при явном --reindex либо при запуске
        # обоих этапов одновременно.
        build_text = bool(a.reindex or (a.download and a.index))

    global _PDF_DIR
    folder = os.path.abspath(a.dir)
    if a.pdf_dir:
        _PDF_DIR = os.path.abspath(a.pdf_dir)
    elif a.dir == DEFAULT_DIR:
        _PDF_DIR = os.path.abspath(DEFAULT_PDF_DIR)
    started = time.time()
    print(f'Каталог индексов: {folder}')
    print(f'Каталог PDF: {source_dir(folder)}')
    had_errors = False
    manifest = None
    try:
        if a.covers:
            had_errors |= covers_stage(
                folder, issue_selectors=issue_selectors,
                width=a.width, height=a.height, coverpart=a.coverpart
            )
        if do_download:
            download_errors, manifest = download_stage(folder, a.workers, a.force)
            had_errors |= download_errors
        if do_index:
            index_errors = index_stage(
                folder, a.reindex, a.use_ocr, a.ocr_lang,
                build_text=build_text,
                issue_selectors=issue_selectors,
                ocr_dpi=a.ocr_dpi, ocr_psm=a.ocr_psm, ocr_oem=a.ocr_oem,
                ocr_preprocess=a.ocr_preprocess,
                ocr_threshold=a.ocr_threshold,
                ocr_pages=ocr_pages, ocr_all=a.ocr_all,
                ocr_crop=ocr_crop, ocr_auto=a.ocr_auto,
                ocr_workers=a.ocr_workers,
                cover_width=a.width, cover_height=a.height,
                coverpart=a.coverpart,
                force_covers=bool(a.width is not None or a.height is not None or a.coverpart is not None)
            )
            had_errors |= index_errors
    except Exception as e:
        print(f'\nОШИБКА: {e}')
        return 1
    print(f'\nИндекс: {index_path(folder)}')
    print(f'Время: {duration(time.time() - started)}', file=sys.stderr)
    return 1 if had_errors else 0


if __name__ == '__main__':
    raise SystemExit(main())