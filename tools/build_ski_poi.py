#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""Сборщик лыжных POI OpenStreetMap для проекта O-Maps.

НАЗНАЧЕНИЕ
----------
Скрипт формирует статическую базу точечных объектов инфраструктуры, полезной
лыжникам, из данных OpenStreetMap.

Основной источник для России — полная выгрузка Geofabrik Russia PBF. Она
обрабатывается локально программой Osmium Tool (C++): сначала отбираются
кандидаты по OSM-тегам, затем строятся геометрии и экспортируются в GeoJSON
Text Sequence. Python выполняет окончательную проверку тегов, присваивает
категории и формирует базу сайта.

При обычном полном запуске российская территория берётся из PBF, а области
за пределами России могут дополнительно запрашиваться через Overpass API.
Режим --russia-pbf-only полностью отключает Overpass. Сейчас это рекомендуемый
режим для обновления российской базы, поскольку зарубежную загрузку мы
временно не используем.

ЧТО ПОПАДАЕТ В БАЗУ
-------------------
Среди поддерживаемых объектов:
- лыжные магазины, прокаты и школы;
- лыжные центры, клубы и объекты биатлона;
- лыжные карты и информационные пункты;
- кассы с явной лыжной привязкой;
- пункты первой помощи;
- туалеты не далее 300 м от строго определённых лыжных объектов;
- парковки с явной лыжной привязкой, а также обычные парковки не далее
  300 м от строго определённых лыжных объектов: лыжных центров с
  однозначными лыжными тегами, лыжных трасс/пист, биатлонных объектов,
  лыжных клубов и лыжных школ;
- горноспасательные службы и пункты проверки лавинных датчиков.

Если у лыжного магазина или проката в OSM указана услуга ремонта лыж,
в свойства объекта добавляется ski_repair=true. Это признак в карточке
существующего POI, а не отдельный объект.

ИСКЛЮЧЕНИЯ
----------
- обычные укрытия amenity=shelter;
- горные и дикие приюты tourism=alpine_hut/wilderness_hut;
- туалеты дальше 300 м от строгих лыжных ориентиров;
- обычные парковки без явной лыжной привязки и дальше 300 м от строгих
  лыжных ориентиров;
- парковки рядом с воднолыжными объектами, ледовыми катками и смешанными
  неспециализированными спортивными площадками;
- отдельные аптечки emergency=first_aid_kit.

ГЕОГРАФИЯ
---------
Российский PBF обрабатывается целиком, независимо от расположения GPX-трасс
и буфера 5 км. Параметр --buffer-km применяется только к областям поиска
Overpass за пределами покрытия российского PBF.

Если PBF не найден и не указан параметр его скачивания, скрипт работает
в прежнем режиме Overpass для всех областей поиска.

ТРЕБОВАНИЯ К ОКРУЖЕНИЮ
---------------------
1. Python 3.12. Подойдёт существующее виртуальное окружение проекта
   .venv-dem. Для самого Python-скрипта используются только модули
   стандартной библиотеки. Устанавливать пакет `pip install osmium`
   не требуется.
2. Отдельная программа Osmium Tool для Windows x64. Проверенная версия:
   Osmium Tool 1.19.1 / libosmium 2.23.1. Это самостоятельный osmium.exe,
   а не Python-пакет `osmium`.
3. Доступ в интернет нужен для первоначального скачивания PBF и границы
   России с Geofabrik. Overpass нужен только для полного режима с зарубежными
   областями, не для --russia-pbf-only.
4. Запускать команды следует из корневой папки O-Maps, чтобы относительные
   пути js/, data/, dev-data/ и tracks/ разрешались правильно.

В Windows Osmium Tool можно использовать двумя способами:
- активировать Conda-окружение, в котором установлен пакет osmium-tool,
  и передать --osmium osmium;
- либо запускать из обычного CMD и передать полный путь к osmium.exe
  через --osmium. Второй способ не требует команды conda в PATH.

ПРИМЕРЫ ЗАПУСКА (Windows CMD)
----------------------------

А. РЕКОМЕНДУЕМЫЙ РЕЖИМ: обновить только POI России, без Overpass.
   PBF должен уже находиться в dev-data/osm/ либо его можно скачать
   командой из следующего примера.

   .venv-dem\Scripts\python.exe tools\build_ski_poi.py ^
     --osmium "%USERPROFILE%\miniforge3\envs\osmium-tool\Library\bin\osmium.exe" ^
     --russia-pbf-only ^
     --tracks-js js\tracks-ski.js ^
     --index-js js\tracks-index.js

Б. ПЕРВЫЙ ЗАПУСК: скачать российский PBF (загрузка возобновляется после
   обрыва) и сразу построить российскую базу, не обращаясь к Overpass.

   .venv-dem\Scripts\python.exe tools\build_ski_poi.py ^
     --osmium "%USERPROFILE%\miniforge3\envs\osmium-tool\Library\bin\osmium.exe" ^
     --download-russia-pbf --russia-pbf-only ^
     --tracks-js js\tracks-ski.js ^
     --index-js js\tracks-index.js

В. ПОЛНЫЙ РЕЖИМ: Россия из PBF плюс зарубежные области через Overpass.
   Не использовать, пока зарубежную загрузку решено отложить.

   .venv-dem\Scripts\python.exe tools\build_ski_poi.py ^
     --osmium "%USERPROFILE%\miniforge3\envs\osmium-tool\Library\bin\osmium.exe" ^
     --tracks-js js\tracks-ski.js ^
     --index-js js\tracks-index.js

Г. Принудительно скачать свежий PBF и заново извлечь POI:

   добавить к команде:
   --refresh-russia-pbf

   ВНИМАНИЕ: это повторно скачает большой PBF. Без этого параметра уже
   скачанный PBF используется повторно, а готовый POI-кэш — если он актуален.

ОСНОВНЫЕ ПАРАМЕТРЫ
------------------
--tracks-js PATH
    JS-файл со списком GPX лыжных трасс. По умолчанию js/tracks-ski.js.

--index-js PATH
    Индекс TRACK_BOUNDS_INDEX. По умолчанию js/tracks-index.js.

--output-dir PATH
    Корневая папка для data/ и dev-data/. По умолчанию текущая папка.

--osmium PATH
    Имя команды osmium или полный путь к osmium.exe.

--russia-pbf-only
    Обработать российский PBF, объединить результат с сохранёнными
    незапрещёнными объектами в текущем GeoJSON и завершить работу.
    Overpass не запускается.

--download-russia-pbf
    Скачать Geofabrik Russia PBF. Загрузка поддерживает продолжение
    с уже полученной позиции и проверку контрольной суммы.

--refresh-russia-pbf
    Принудительно скачать актуальный PBF заново и пересобрать POI-кэш.

--russia-pbf PATH
    Использовать PBF по указанному пути вместо стандартного файла.

--refresh
    Сбросить checkpoint Overpass и повторно запросить все внешние области.
    Не является командой обновления российского PBF.

--buffer-km N
    Буфер вокруг GPX при формировании областей Overpass. По умолчанию 5 км.
    Не ограничивает полноту российской базы из PBF.

--timeout N
    Таймаут Overpass-запроса в секундах. По умолчанию 65.

--delay N
    Пауза между пакетами Overpass в секундах. По умолчанию 2.

--poi-progress-interval N
    Частота вывода прогресса при разборе GeoJSONSEQ (число записей).
    По умолчанию 100000.

СТРУКТУРА РЕЗУЛЬТАТОВ
---------------------
Готовый файл для сайта:
    data/ski-poi.geojson

Постоянные рабочие данные:
    dev-data/osm/russia-latest.osm.pbf
    dev-data/osm/russia.poly
    dev-data/ski-poi/russia-poi.geojson
    dev-data/ski-poi/russia-poi-meta.json
    dev-data/ski-poi/russia-pbf-report.json
    dev-data/ski-poi/ski-poi-checkpoint.json
    dev-data/ski-poi/ski-poi-report.json

Временные файлы Osmium Tool размещаются в:
    dev-data/ski-poi/osmium-work/

После успешного формирования и сохранения кэша крупные промежуточные
файлы удаляются. Исходный PBF, постоянный кэш POI, метаданные, отчёты
и checkpoint сохраняются для следующих запусков.

ВОЗОБНОВЛЕНИЕ И КЭШИРОВАНИЕ
---------------------------
- Прерванная загрузка PBF продолжается из .part-файла при следующем запуске.
- Российский POI-кэш повторно используется, если совпадают версия экстрактора,
  параметры фильтра и характеристики исходного PBF.
- Изменение набора фильтров или версии экстрактора автоматически требует
  пересборки российского POI-кэша.
- Для Overpass сохраняется checkpoint: успешно завершённые пакеты не
  запрашиваются повторно, неудачные пакеты остаются для следующего запуска.
- Записи JSON сохраняются атомарно, чтобы прерывание процесса не оставляло
  частично записанный файл.

ВАЖНО
-----
Не удаляйте и не переименовывайте файлы в dev-data без необходимости:
там находятся скачанный PBF, постоянный кэш, метаданные и прогресс загрузки.
Файл data/ski-poi.geojson — опубликованный набор данных для сайта.

Ссылка на объект OpenStreetMap не хранится в каждом POI отдельно:
она восстанавливается на сайте из osm_type и osm_id.

Скрипт не меняет версии подключаемых JS/CSS в HTML. Имена файлов проекта
сохраняются.
"""

import argparse
import collections
import hashlib
import json
import shutil
import math
import os
import re
import sys
import subprocess
import tempfile
import time
import urllib.parse
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from pathlib import Path

ENDPOINTS = [
    'https://overpass-api.de/api/interpreter',
    'https://overpass.kumi.systems/api/interpreter',
    'https://overpass.private.coffee/api/interpreter',
]
USER_AGENT = 'O-Maps-Ski-POI-Builder/1.0 (https://o-maps.spb.ru/)'

GEOFABRIK_RUSSIA_PBF_URL = 'https://download.geofabrik.de/russia-latest.osm.pbf'
GEOFABRIK_RUSSIA_POLY_URL = 'https://download.geofabrik.de/russia.poly'
PBF_EXTRACTOR_VERSION = 10
POI_TAG_KEYS = (
    'shop', 'sport', 'leisure', 'landuse', 'club', 'amenity', 'education',
    'rental', 'ski:rental', 'ski:parking', 'tourism', 'information', 'ski',
    'piste:type', 'emergency', 'healthcare', 'repair', 'ski:repair'
)


# Tested on the Saint Petersburg/Leningrad Oblast sample:
# these expressions are a safe superset of matches_poi_query().
# The final exact category filter is still applied in Python.
PARKING_PROXIMITY_RADIUS_M = 300
TOILET_PROXIMITY_RADIUS_M = 300
PARKING_ANCHOR_POLICY = 'strict-ski-facility-tags-v1'
PARKING_ANCHOR_SPORTS = frozenset({
    'ski', 'skiing', 'cross_country_skiing', 'nordic_skiing',
    'biathlon', 'ski_jumping',
})
PARKING_PISTE_TYPES = frozenset({'nordic', 'downhill', 'snow_park'})

OSMIUM_POI_FILTER_EXPRESSIONS = (
    'nwr/shop=ski,ticket',
    'nwr/sport=*ski*',
    'nwr/sport=*nordic*',
    'nwr/sport=*biathlon*',
    'nwr/landuse=winter_sports',
    'nwr/amenity=ski_rental,ski_school,avalanche_transceiver,first_aid,parking,toilets',
    'nwr/emergency=mountain_rescue,first_aid',
    'nwr/healthcare=first_aid',
    'nwr/ski=yes',
    'nwr/ski:parking=yes',
    'nwr/education=ski_school',
    'nwr/rental=*ski*',
    'nwr/ski:rental=yes',
    'nwr/tourism=visitor_centre,information_office',
    'nwr/information=visitor_centre,office,map',
)


def read_inputs(tracks_js, index_js):
    tracks_text = tracks_js.read_text(encoding='utf-8-sig')
    paths = sorted(set(re.findall(r"gpx\s*:\s*['\"]([^'\"]+\.gpx)['\"]", tracks_text)))
    index_text = index_js.read_text(encoding='utf-8-sig')
    match = re.search(r'const\s+TRACK_BOUNDS_INDEX\s*=\s*(\{.*?\});', index_text, re.S)
    if not match:
        raise RuntimeError('Не найден TRACK_BOUNDS_INDEX в ' + str(index_js))
    bounds_index = json.loads(match.group(1))
    matched = [(p, bounds_index[p]) for p in paths if p in bounds_index]
    missing = [p for p in paths if p not in bounds_index]
    return matched, missing, len(paths)


def expand_bounds(bounds, km):
    south, west, north, east = bounds
    mid = (south + north) / 2
    lat_pad = km / 111.0
    lon_pad = km / max(10.0, 111.0 * abs(math.cos(math.radians(mid))))
    return [max(-85, south-lat_pad), max(-180, west-lon_pad),
            min(85, north+lat_pad), min(180, east+lon_pad)]


def merge_boxes(boxes, max_span=0.35):
    # Merge intersecting rectangles, but do not let chains create huge search areas.
    boxes = [list(b) for b in boxes]
    changed = True
    while changed:
        changed = False
        result = []
        while boxes:
            current = boxes.pop()
            again = True
            while again:
                again = False
                rest = []
                for other in boxes:
                    intersects = not (current[2] < other[0] or other[2] < current[0] or
                                      current[3] < other[1] or other[3] < current[1])
                    if intersects:
                        merged = [min(current[0], other[0]), min(current[1], other[1]),
                                  max(current[2], other[2]), max(current[3], other[3])]
                        if merged[2] - merged[0] <= max_span and merged[3] - merged[1] <= max_span:
                            current = merged
                            again = True
                            changed = True
                        else:
                            rest.append(other)
                    else:
                        rest.append(other)
                boxes = rest
            result.append(current)
        boxes = result
    return sorted(boxes)


def make_query(boxes):
    """Find ski facilities, services and visitor infrastructure around ski tracks."""
    filters = []
    for box in boxes:
        bbox = ','.join(f'{v:.6f}' for v in box)
        filters.extend([
            # Ski shops and sports shops explicitly tagged for skiing.
            f'nwr["shop"="ski"]({bbox});',
            f'nwr["shop"~"^(sports|outdoor)$"]["sport"~"(^|;)(skiing|cross_country_skiing|nordic_skiing)(;|$)"]({bbox});',

            # Ski and biathlon facilities, clubs and winter-sports areas.
            f'nwr["sport"~"(^|;)(skiing|cross_country_skiing|nordic_skiing|biathlon)(;|$)"]({bbox});',
            f'nwr["leisure"~"^(sports_centre|stadium)$"]["sport"~"(^|;)(skiing|cross_country_skiing|nordic_skiing|biathlon)(;|$)"]({bbox});',
            f'nwr["leisure"="sports_centre"]["sport"~"(ski|nordic)"]({bbox});',
            f'nwr["landuse"="winter_sports"]({bbox});',
            f'nwr["club"="sport"]["sport"~"(^|;)(cross_country_skiing|nordic_skiing|skiing|biathlon)(;|$)"]({bbox});',

            # Ski rental and ski schools. Both established and newer school tags are included.
            f'nwr["amenity"~"^(ski_rental|ski_school)$"]({bbox});',
            f'nwr["education"="ski_school"]({bbox});',
            f'nwr["rental"~"(^|;)ski(;|$)"]({bbox});',
            f'nwr["ski:rental"="yes"]({bbox});',

            # Visitor centres and ski information boards/maps.
            f'nwr["tourism"~"^(visitor_centre|information_office)$"]({bbox});',
            f'nwr["tourism"="information"]["information"~"^(visitor_centre|office)$"]({bbox});',
            f'nwr["information"="visitor_centre"]({bbox});',
            f'nwr["information"="map"]["ski"="yes"]({bbox});',

            # Ticket offices are included only when the object has an explicit ski tag.
            f'nwr["shop"="ticket"]["ski"="yes"]({bbox});',
            f'nwr["shop"="ticket"]["sport"~"(^|;)(skiing|cross_country_skiing|nordic_skiing|biathlon)(;|$)"]({bbox});',
            f'nwr["shop"="ticket"]["piste:type"]({bbox});',

            # First-aid facilities (not individual first-aid kits).
            f'nwr["amenity"="first_aid"]({bbox});',
            f'nwr["emergency"="first_aid"]({bbox});',
            f'nwr["healthcare"="first_aid"]({bbox});',

            # Toilets are candidates only; they are attached to strict ski anchors
            # after all search batches have been collected.
            f'nwr["amenity"="toilets"]({bbox});',

            # Ski-specific parking only; do not collect ordinary town parking.
            f'nwr["amenity"="parking"]["ski"~"^(yes|designated)$"]({bbox});',
            f'nwr["amenity"="parking"]["ski:parking"~"^(yes|designated)$"]({bbox});',
            f'nwr["amenity"="parking"]["sport"~"(^|;)(skiing|cross_country_skiing|nordic_skiing|biathlon)(;|$)"]({bbox});',

            # Rescue stations and avalanche transceiver points.
            f'nwr["emergency"="mountain_rescue"]({bbox});',
            f'nwr["amenity"="avalanche_transceiver"]({bbox});',
        ])
    return '[out:json][timeout:45];(' + ''.join(filters) + ');out center tags;'


def make_legacy_query(boxes):
    """The version-1 query, used only to recognize and migrate the old checkpoint."""
    filters = []
    for box in boxes:
        bbox = ','.join(f'{v:.6f}' for v in box)
        filters.extend([
            f'nwr["shop"="ski"]({bbox});',
            f'nwr["sport"~"^(cross_country_skiing|nordic_skiing)$"]({bbox});',
            f'nwr["leisure"="sports_centre"]["sport"~"(ski|nordic)"]({bbox});',
            f'nwr["club"="sport"]["sport"~"^(cross_country_skiing|nordic_skiing|skiing)$"]({bbox});',
        ])
    return '[out:json][timeout:45];(' + ''.join(filters) + ');out center tags;'


def get_track_boxes(project_root, path, bounds, buffer_km):
    """Use actual GPX points when available; fall back to indexed bounds otherwise."""
    gpx_path = project_root / path
    if not gpx_path.is_file():
        return [expand_bounds(bounds, buffer_km)], False
    try:
        root = ET.parse(gpx_path).getroot()
        boxes = []
        for point in root.iter():
            if point.tag.rsplit('}', 1)[-1] not in ('trkpt', 'rtept', 'wpt'):
                continue
            lat = float(point.attrib['lat'])
            lon = float(point.attrib['lon'])
            boxes.append(expand_bounds([lat, lon, lat, lon], buffer_km))
        if boxes:
            return boxes, True
    except Exception as exc:
        print(f'  Не удалось прочитать GPX {gpx_path}: {exc}; использую bounds', file=sys.stderr)
    return [expand_bounds(bounds, buffer_km)], False


RETRIES_PER_ENDPOINT = 2
RETRY_DELAYS = (3, 6, 12, 20, 30)


def fetch_overpass(query, timeout):
    """Return only a complete Overpass response; reject HTTP-200 responses with remark."""
    payload = urllib.parse.urlencode({'data': query}).encode('utf-8')
    errors = []
    total_attempts = len(ENDPOINTS) * RETRIES_PER_ENDPOINT
    attempt_number = 0

    for endpoint in ENDPOINTS:
        for endpoint_attempt in range(1, RETRIES_PER_ENDPOINT + 1):
            attempt_number += 1
            request = urllib.request.Request(endpoint, data=payload, headers={
                'User-Agent': USER_AGENT,
                'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            })
            started = time.time()
            try:
                with urllib.request.urlopen(request, timeout=timeout) as response:
                    raw = response.read()
                data = json.loads(raw.decode('utf-8'))
                if not isinstance(data, dict):
                    raise RuntimeError('Overpass вернул JSON не в виде объекта')
                if not isinstance(data.get('elements'), list):
                    raise RuntimeError('Overpass вернул неожиданный JSON: отсутствует массив elements')

                # Overpass can return HTTP 200 and a partial/empty elements array
                # together with a runtime error in `remark`. Never accept such a
                # response as a completed batch: retry another attempt/server.
                remark = data.get('remark')
                if remark is not None and str(remark).strip():
                    raise RuntimeError(f'Overpass сообщил об ошибке в remark: {remark}')

                return data
            except Exception as exc:
                elapsed = time.time() - started
                error_text = f'{endpoint} (попытка {endpoint_attempt}/{RETRIES_PER_ENDPOINT}): {exc} ({elapsed:.1f} c)'
                errors.append(error_text)
                print(f'  {error_text}', file=sys.stderr)
                if attempt_number < total_attempts:
                    delay_index = min(attempt_number - 1, len(RETRY_DELAYS) - 1)
                    delay = RETRY_DELAYS[delay_index]
                    print(f'  Повторная попытка через {delay} с.', file=sys.stderr)
                    time.sleep(delay)

    details = '\n'.join(errors)
    raise RuntimeError(
        f'Не удалось получить полноценный ответ Overpass после {total_attempts} попыток. '
        f'Пакет останется незавершённым и будет повторён при следующем запуске.\n{details}'
    )


def element_coords(element):
    if element.get('type') == 'node' and 'lat' in element and 'lon' in element:
        return element['lon'], element['lat']
    center = element.get('center') or {}
    if 'lat' in center and 'lon' in center:
        return center['lon'], center['lat']
    return None


def sport_values(tags):
    return {
        value.strip().lower()
        for value in re.split(r'[;,]', tags.get('sport', ''))
        if value.strip()
    }




def is_first_aid(tags):
    """Recognize mapped first-aid facilities, not standalone first-aid kits."""
    return (
        tags.get('amenity') == 'first_aid' or
        tags.get('emergency') == 'first_aid' or
        tags.get('healthcare') == 'first_aid'
    )


def is_ski_parking(tags):
    """Only include parking with an explicit ski association; never all car parks."""
    if tags.get('amenity') != 'parking':
        return False
    sports = sport_values(tags)
    ski_sports = {'skiing', 'cross_country_skiing', 'nordic_skiing', 'biathlon'}
    return (
        tags.get('ski', '').strip().lower() in ('yes', 'designated') or
        tags.get('ski:parking', '').strip().lower() in ('yes', 'designated') or
        bool(sports & ski_sports)
    )


def is_ski_repair(tags):
    """Mark repair service on an already selected ski shop/rental, without creating POIs."""
    repair_values = {
        value.strip().lower()
        for value in re.split(r'[;,]', tags.get('repair', ''))
        if value.strip()
    }
    ski_repair = tags.get('ski:repair', '').strip().lower() in ('yes', 'designated', 'true', '1')
    explicit_repair = bool(repair_values & {'ski', 'skis'})
    generic_repair = (
        bool(repair_values & {'yes', 'true', '1'}) and (
            tags.get('shop') == 'ski' or
            (tags.get('shop') in ('sports', 'outdoor') and bool(
                sport_values(tags) & {'skiing', 'cross_country_skiing', 'nordic_skiing'}
            )) or
            tags.get('amenity') == 'ski_rental'
        )
    )
    return ski_repair or explicit_repair or generic_repair


def matches_poi_query(tags):
    """Match selected ski POIs, excluding shelters/huts and generic parking."""
    if tags.get('tourism') in ('alpine_hut', 'wilderness_hut'):
        return False
    if is_first_aid(tags) or is_ski_parking(tags):
        return True

    sports = sport_values(tags)
    ski_sports = {'skiing', 'cross_country_skiing', 'nordic_skiing', 'biathlon'}

    if tags.get('shop') == 'ski':
        return True
    if tags.get('shop') in ('sports', 'outdoor') and sports & {
            'skiing', 'cross_country_skiing', 'nordic_skiing'}:
        return True
    if sports & ski_sports:
        return True
    if (tags.get('leisure') in ('sports_centre', 'stadium') and sports & ski_sports):
        return True
    if tags.get('leisure') == 'sports_centre' and re.search(r'ski|nordic', tags.get('sport', ''), re.I):
        return True
    if tags.get('landuse') == 'winter_sports':
        return True
    if tags.get('club') == 'sport' and sports & ski_sports:
        return True
    if tags.get('amenity') in ('ski_rental', 'ski_school'):
        return True
    if tags.get('education') == 'ski_school':
        return True
    if 'ski' in re.split(r'[;,]', tags.get('rental', '').lower()):
        return True
    if tags.get('ski:rental') == 'yes':
        return True
    if tags.get('tourism') in ('visitor_centre', 'information_office'):
        return True
    if tags.get('tourism') == 'information' and tags.get('information') in ('visitor_centre', 'office'):
        return True
    if tags.get('information') == 'visitor_centre':
        return True
    if tags.get('information') == 'map' and tags.get('ski') == 'yes':
        return True
    if tags.get('shop') == 'ticket' and (
            tags.get('ski') == 'yes' or sports & ski_sports or tags.get('piste:type')):
        return True
    if tags.get('emergency') == 'mountain_rescue':
        return True
    if tags.get('amenity') == 'avalanche_transceiver':
        return True
    return False


def category(tags):
    sports = sport_values(tags)
    ski_sports = {'skiing', 'cross_country_skiing', 'nordic_skiing', 'biathlon'}

    if is_first_aid(tags):
        return 'ski_first_aid'
    if is_ski_parking(tags):
        return 'ski_parking'
    if tags.get('amenity') == 'avalanche_transceiver':
        return 'avalanche_transceiver'
    if tags.get('emergency') == 'mountain_rescue':
        return 'mountain_rescue'
    if tags.get('information') == 'map' and tags.get('ski') == 'yes':
        return 'ski_map'
    if (tags.get('information') == 'visitor_centre' or
            tags.get('tourism') in ('visitor_centre', 'information_office') or
            (tags.get('tourism') == 'information' and
             tags.get('information') in ('visitor_centre', 'office'))):
        return 'ski_information'
    if (tags.get('shop') == 'ticket' and
            (tags.get('ski') == 'yes' or bool(sports & ski_sports) or tags.get('piste:type'))):
        return 'ski_ticket_office'
    if tags.get('amenity') == 'ski_school' or tags.get('education') == 'ski_school':
        return 'ski_school'
    if tags.get('amenity') == 'ski_rental':
        return 'ski_rental'
    if tags.get('shop') == 'ski' or (
            tags.get('shop') in ('sports', 'outdoor') and bool(sports & ski_sports)):
        return 'ski_shop'
    if 'biathlon' in sports:
        return 'biathlon'
    if tags.get('club') == 'sport' and bool(sports & ski_sports):
        return 'ski_club'
    if (tags.get('landuse') == 'winter_sports' or
            (tags.get('leisure') == 'sports_centre' and re.search(r'ski|nordic', tags.get('sport', ''), re.I)) or
            (tags.get('leisure') == 'stadium' and bool(sports & ski_sports))):
        return 'ski_centre'
    if sports & {'cross_country_skiing', 'nordic_skiing'}:
        return 'cross_country_skiing'
    if ('ski' in re.split(r'[;,]', tags.get('rental', '').lower()) or
            tags.get('ski:rental') == 'yes'):
        return 'ski_rental'
    return 'ski_related'


CHECKPOINT_VERSION = 6


def utc_now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())



def strip_redundant_osm_url(feature):
    """Remove the derived osm_url property; the site rebuilds it from type/id."""
    if not isinstance(feature, dict):
        return False
    properties = feature.get('properties')
    if not isinstance(properties, dict) or 'osm_url' not in properties:
        return False
    properties.pop('osm_url', None)
    return True


def strip_redundant_osm_urls(features_by_id):
    """Sanitize a feature dictionary in place and return the number of fields removed."""
    removed = 0
    if isinstance(features_by_id, dict):
        for feature in features_by_id.values():
            removed += int(strip_redundant_osm_url(feature))
    return removed


def atomic_write_json(path, data, indent=None, separators=None):
    """Write JSON atomically so an interrupted run cannot corrupt the last save."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode='w', encoding='utf-8', newline='\n',
            dir=path.parent, prefix=path.name + '.', suffix='.tmp', delete=False
        ) as temp_file:
            temp_path = Path(temp_file.name)
            json.dump(data, temp_file, ensure_ascii=False, indent=indent, separators=separators)
            temp_file.flush()
            os.fsync(temp_file.fileno())
        os.replace(temp_path, path)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()


def make_fingerprint(batches):
    """Fingerprint the exact expanded Overpass queries."""
    queries = [make_query(batch) for batch in batches]
    payload = json.dumps(
        {'checkpoint_version': CHECKPOINT_VERSION, 'queries': queries},
        ensure_ascii=False, sort_keys=True, separators=(',', ':')
    ).encode('utf-8')
    return hashlib.sha256(payload).hexdigest()


def make_legacy_fingerprint(batches):
    """Fingerprint the old query so its completed results can be migrated safely."""
    queries = [make_legacy_query(batch) for batch in batches]
    payload = json.dumps(
        {'checkpoint_version': 1, 'queries': queries},
        ensure_ascii=False, sort_keys=True, separators=(',', ':')
    ).encode('utf-8')
    return hashlib.sha256(payload).hexdigest()


def make_spatial_fingerprint(boxes, russia_pbf_enabled=False):
    """Identify Overpass coverage and whether Russia is covered by a local PBF extract."""
    payload = json.dumps(
        {'boxes': boxes, 'russia_pbf_enabled': bool(russia_pbf_enabled)},
        ensure_ascii=False, sort_keys=True, separators=(',', ':')
    ).encode('utf-8')
    return hashlib.sha256(payload).hexdigest()


def empty_checkpoint(fingerprint, spatial_fingerprint, total_batches):
    return {
        'version': CHECKPOINT_VERSION,
        'fingerprint': fingerprint,
        'spatial_fingerprint': spatial_fingerprint,
        'created_at_utc': utc_now(),
        'updated_at_utc': utc_now(),
        'total_batches': total_batches,
        'completed_batches': [],
        'failed_batches': {},
        'batch_statuses': {str(number): 'pending' for number in range(1, total_batches + 1)},
        'features': {},
        'toilet_candidates': {},
    }


def load_checkpoint(path, fingerprint, spatial_fingerprint, legacy_fingerprint,
                    total_batches, refresh=False):
    """Load progress, migrate an older checkpoint, or start a clean collection."""
    if refresh or not path.is_file():
        if refresh and path.is_file():
            print('Полный перезапуск: существующий checkpoint будет заменён.')
        return empty_checkpoint(fingerprint, spatial_fingerprint, total_batches), False

    try:
        saved = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(saved.get('features'), dict):
            raise ValueError('неверный формат features')

        saved_version = saved.get('version')

        # Version 1 used the original four POI selectors. Preserve its objects,
        # but rerun all areas with the expanded selectors.
        if (saved_version == 1 and
                saved.get('fingerprint') == legacy_fingerprint):
            checkpoint = empty_checkpoint(fingerprint, spatial_fingerprint, total_batches)
            checkpoint['features'] = saved['features']
            checkpoint['toilet_candidates'] = saved.get('toilet_candidates', {})
            checkpoint['created_at_utc'] = saved.get('created_at_utc') or utc_now()
            print('Обнаружен checkpoint прежней версии: сохраняю старые POI и повторно проверяю все области расширенным запросом.')
            return checkpoint, True

        if saved.get('spatial_fingerprint') != spatial_fingerprint:
            checkpoint = empty_checkpoint(fingerprint, spatial_fingerprint, total_batches)
            checkpoint['features'] = saved['features']
            checkpoint['toilet_candidates'] = saved.get('toilet_candidates', {})
            checkpoint['created_at_utc'] = saved.get('created_at_utc') or utc_now()
            print('География поиска изменилась: сохраняю ранее найденные POI и заново проверяю текущие области.')
            return checkpoint, True

        # Version 2 did not reject Overpass `remark` responses. Some batches may
        # therefore have been marked complete after a timed-out/partial response.
        # Keep all collected features, but deliberately invalidate its completion
        # marks and recheck every batch once with strict response validation.
        if saved_version == 2:
            checkpoint = empty_checkpoint(fingerprint, spatial_fingerprint, total_batches)
            checkpoint['features'] = saved['features']
            checkpoint['toilet_candidates'] = saved.get('toilet_candidates', {})
            checkpoint['created_at_utc'] = saved.get('created_at_utc') or utc_now()
            print('Обнаружен checkpoint версии 2: сохраняю все найденные POI и повторно проверяю все области, чтобы исключить ранее принятые неполные ответы Overpass.')
            return checkpoint, True

        if saved_version != CHECKPOINT_VERSION:
            checkpoint = empty_checkpoint(fingerprint, spatial_fingerprint, total_batches)
            checkpoint['features'] = saved['features']
            checkpoint['toilet_candidates'] = saved.get('toilet_candidates', {})
            checkpoint['created_at_utc'] = saved.get('created_at_utc') or utc_now()
            print(
                f'Checkpoint версии {saved_version}: сохраняю найденные POI, '
                'но перепроверяю текущие Overpass-области.'
            )
            return checkpoint, True

        if saved.get('fingerprint') != fingerprint:
            checkpoint = empty_checkpoint(fingerprint, spatial_fingerprint, total_batches)
            checkpoint['features'] = saved['features']
            checkpoint['toilet_candidates'] = saved.get('toilet_candidates', {})
            checkpoint['created_at_utc'] = saved.get('created_at_utc') or utc_now()
            print('Набор POI изменился: сохраняю ранее найденные объекты и повторно обрабатываю все области.')
            return checkpoint, True

        if not isinstance(saved.get('completed_batches'), list):
            raise ValueError('неверный формат completed_batches')
        if not isinstance(saved.get('failed_batches', {}), dict):
            raise ValueError('неверный формат failed_batches')
        saved_statuses = saved.get('batch_statuses', {})
        if not isinstance(saved_statuses, dict):
            saved_statuses = {}

        completed = set()
        for number in saved['completed_batches']:
            try:
                number = int(number)
            except (TypeError, ValueError):
                continue
            if 1 <= number <= total_batches:
                completed.add(number)

        failed = {
            str(number): value
            for number, value in saved.get('failed_batches', {}).items()
            if str(number).isdigit() and 1 <= int(number) <= total_batches
            and int(number) not in completed
        }
        statuses = {}
        for number in range(1, total_batches + 1):
            key = str(number)
            if number in completed:
                statuses[key] = 'completed'
            elif saved_statuses.get(key) == 'in_progress':
                # A process may have stopped while this request was running.
                # It was not committed as completed, so it must be retried.
                statuses[key] = 'pending_retry'
            elif key in failed:
                statuses[key] = 'failed_retry_pending'
            else:
                statuses[key] = 'pending'

        checkpoint = {
            'version': CHECKPOINT_VERSION,
            'fingerprint': fingerprint,
            'spatial_fingerprint': spatial_fingerprint,
            'created_at_utc': saved.get('created_at_utc') or utc_now(),
            'updated_at_utc': saved.get('updated_at_utc') or utc_now(),
            'total_batches': total_batches,
            'completed_batches': sorted(completed),
            'failed_batches': failed,
            'batch_statuses': statuses,
            'features': saved['features'],
            'toilet_candidates': saved.get('toilet_candidates', {}),
        }
        resumed = bool(checkpoint['completed_batches'] or checkpoint['failed_batches'] or checkpoint['features'])
        return checkpoint, resumed
    except Exception as exc:
        print(f'Не удалось прочитать checkpoint ({exc}); начинаю новый сбор.', file=sys.stderr)
        return empty_checkpoint(fingerprint, spatial_fingerprint, total_batches), False


def save_checkpoint(path, checkpoint):
    # Checkpoints can contain records collected by older script versions.
    strip_redundant_osm_urls(checkpoint.get('features', {}))
    strip_redundant_osm_urls(checkpoint.get('toilet_candidates', {}))
    checkpoint['updated_at_utc'] = utc_now()
    atomic_write_json(path, checkpoint, indent=2)


def sorted_features(features_by_id):
    return sorted(
        features_by_id.values(),
        key=lambda f: (f['properties']['category'], f['properties']['name'])
    )


def write_geojson(path, features_by_id):
    strip_redundant_osm_urls(features_by_id)
    features = sorted_features(features_by_id)
    geojson = {'type': 'FeatureCollection', 'name': 'O-Maps ski POI', 'features': features}
    atomic_write_json(path, geojson, separators=(',', ':'))
    return features



def checkpoint_feature_count(path):
    """Return the number of saved features in a readable checkpoint, else None."""
    try:
        saved = json.loads(path.read_text(encoding='utf-8'))
        features = saved.get('features') if isinstance(saved, dict) else None
        return len(features) if isinstance(features, dict) else None
    except Exception:
        return None


def archive_legacy_checkpoint(path, archive_dir):
    """Move an obsolete checkpoint out of the website data directory, preserving its name."""
    if not path.is_file():
        return None
    archive_dir.mkdir(parents=True, exist_ok=True)
    target = archive_dir / path.name
    if target.exists():
        print(
            f'Старый checkpoint оставлен на месте: архив уже существует ({target}).',
            file=sys.stderr
        )
        return None
    os.replace(path, target)
    return target



def md5_file(path, chunk_size=8 * 1024 * 1024):
    digest = hashlib.md5()
    with path.open('rb') as source:
        while True:
            chunk = source.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def fetch_text(url, timeout=60):
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode('utf-8', errors='replace')


def remote_md5(url):
    text = fetch_text(url + '.md5')
    match = re.search(r'\b([0-9a-fA-F]{32})\b', text)
    if not match:
        raise RuntimeError(f'Не удалось прочитать MD5 из {url}.md5')
    return match.group(1).lower()


def remote_content_length(url):
    request = urllib.request.Request(url, method='HEAD', headers={'User-Agent': USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            value = response.headers.get('Content-Length')
            return int(value) if value else None
    except Exception:
        return None


def download_resumable(url, destination, expected_md5=None, expected_size=None, force=False):
    """Download with HTTP Range resume. Keep .part when interrupted."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    part_path = destination.with_name(destination.name + '.part')
    part_meta_path = destination.with_name(destination.name + '.part.meta.json')
    final_meta_path = destination.with_name(destination.name + '.meta.json')

    if destination.is_file() and not force:
        local_md5 = md5_file(destination)
        if expected_md5 and local_md5 == expected_md5:
            print(f'Файл уже актуален: {destination}')
            return local_md5
        # A previously downloaded PBF can be intentionally kept between daily
        # Geofabrik updates. The caller uses --refresh-russia-pbf to update it.
        if destination.stat().st_size > 0 and not expected_md5:
            print(f'Использую существующий файл: {destination}')
            return local_md5
        if destination.stat().st_size > 0 and expected_md5 and local_md5 != expected_md5:
            saved_meta = None
            try:
                saved_meta = json.loads(final_meta_path.read_text(encoding='utf-8'))
            except Exception:
                pass
            if saved_meta and saved_meta.get('md5') == local_md5:
                print(f'Использую ранее скачанную версию: {destination}')
                return local_md5

    if expected_md5:
        try:
            partial_meta = json.loads(part_meta_path.read_text(encoding='utf-8'))
        except Exception:
            partial_meta = None
        if part_path.exists() and partial_meta and partial_meta.get('md5') != expected_md5:
            part_path.unlink()
            part_meta_path.unlink(missing_ok=True)

    if expected_md5:
        atomic_write_json(part_meta_path, {'md5': expected_md5, 'url': url}, indent=2)

    total_size = expected_size or remote_content_length(url)
    downloaded = part_path.stat().st_size if part_path.exists() else 0
    if total_size and downloaded > total_size:
        part_path.unlink()
        downloaded = 0

    # A previous process may have received the final byte and stopped before
    # verifying/renaming the .part file. Finalize it without requesting Range
    # from byte == Content-Length (which would normally produce HTTP 416).
    if total_size and downloaded == total_size and part_path.is_file():
        actual_md5 = md5_file(part_path)
        if expected_md5 and actual_md5 != expected_md5:
            part_path.unlink(missing_ok=True)
            part_meta_path.unlink(missing_ok=True)
            raise RuntimeError(
                f'Контрольная сумма частичного PBF не совпала: ожидалась {expected_md5}, '
                f'получена {actual_md5}. Частичный файл удалён; повторите запуск.'
            )
        os.replace(part_path, destination)
        atomic_write_json(final_meta_path, {
            'md5': actual_md5,
            'url': url,
            'size_bytes': destination.stat().st_size,
            'downloaded_at_utc': utc_now(),
        }, indent=2)
        part_meta_path.unlink(missing_ok=True)
        print(f'Загрузка уже была завершена: {destination}')
        return actual_md5

    headers = {'User-Agent': USER_AGENT}
    if downloaded:
        headers['Range'] = f'bytes={downloaded}-'
        print(f'Продолжаю загрузку с позиции {downloaded:,} байт.')
    else:
        print(f'Начинаю загрузку {url}')

    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=180) as response:
        status = getattr(response, 'status', response.getcode())
        content_range = response.headers.get('Content-Range', '')
        range_match = re.search(r'/(\d+)$', content_range)
        if range_match:
            total_size = int(range_match.group(1))
        elif not total_size:
            length = response.headers.get('Content-Length')
            if length:
                total_size = int(length) + (downloaded if status == 206 else 0)

        if downloaded and status == 206:
            mode = 'ab'
        else:
            mode = 'wb'
            downloaded = 0

        last_report = downloaded
        with part_path.open(mode) as target:
            while True:
                chunk = response.read(4 * 1024 * 1024)
                if not chunk:
                    break
                target.write(chunk)
                downloaded += len(chunk)
                if downloaded - last_report >= 128 * 1024 * 1024:
                    if total_size:
                        percent = downloaded * 100 / total_size
                        print(f'  Загружено {downloaded:,} / {total_size:,} байт ({percent:.1f}%)')
                    else:
                        print(f'  Загружено {downloaded:,} байт')
                    last_report = downloaded
            target.flush()
            os.fsync(target.fileno())

    if total_size and downloaded != total_size:
        raise RuntimeError(
            f'Загрузка неполная: получено {downloaded:,} из {total_size:,} байт. '
            'Файл .part сохранён; запустите команду повторно для продолжения.'
        )

    actual_md5 = md5_file(part_path)
    if expected_md5 and actual_md5 != expected_md5:
        part_path.unlink(missing_ok=True)
        part_meta_path.unlink(missing_ok=True)
        raise RuntimeError(
            f'Контрольная сумма PBF не совпала: ожидалась {expected_md5}, получена {actual_md5}. '
            'Повторите загрузку.'
        )

    os.replace(part_path, destination)
    atomic_write_json(final_meta_path, {
        'md5': actual_md5,
        'url': url,
        'size_bytes': destination.stat().st_size,
        'downloaded_at_utc': utc_now(),
    }, indent=2)
    part_meta_path.unlink(missing_ok=True)
    print(f'Загрузка завершена: {destination} ({destination.stat().st_size:,} байт)')
    return actual_md5


def ensure_russia_files(osm_dir, download=False, force_download=False, custom_pbf=None):
    """Resolve the Russia PBF and its polygon boundary."""
    osm_dir.mkdir(parents=True, exist_ok=True)
    pbf_path = custom_pbf or (osm_dir / 'russia-latest.osm.pbf')
    poly_path = osm_dir / 'russia.poly'

    if download or force_download:
        expected = remote_md5(GEOFABRIK_RUSSIA_PBF_URL)
        size = remote_content_length(GEOFABRIK_RUSSIA_PBF_URL)
        download_resumable(
            GEOFABRIK_RUSSIA_PBF_URL, pbf_path,
            expected_md5=expected, expected_size=size, force=force_download
        )
    elif not pbf_path.is_file():
        if custom_pbf:
            raise FileNotFoundError(f'Указанный PBF-файл не найден: {pbf_path}')
        return None, None

    if not poly_path.is_file():
        print('Скачиваю границу России для исключения российских областей из Overpass-запросов.')
        poly_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = poly_path.with_name(poly_path.name + '.tmp')
        try:
            request = urllib.request.Request(GEOFABRIK_RUSSIA_POLY_URL, headers={'User-Agent': USER_AGENT})
            with urllib.request.urlopen(request, timeout=60) as response, temp_path.open('wb') as target:
                shutil.copyfileobj(response, target)
                target.flush()
                os.fsync(target.fileno())
            os.replace(temp_path, poly_path)
        except Exception as exc:
            temp_path.unlink(missing_ok=True)
            print(
                f'Не удалось скачать russia.poly ({exc}). PBF будет использован, '
                'но Overpass-области не будут отсекаться.',
                file=sys.stderr
            )
            return pbf_path, None

    return pbf_path, poly_path


def parse_poly(path):
    """Parse the OSM .poly format into outer and hole rings (lon, lat)."""
    rings = []
    current = None
    current_is_hole = False
    for raw_line in path.read_text(encoding='utf-8-sig').splitlines():
        line = raw_line.strip()
        if not line:
            continue
        parts = line.split()
        if line == 'END':
            if current is not None:
                if len(current) >= 3:
                    rings.append({'hole': current_is_hole, 'points': current})
                current = None
                continue
            break
        if len(parts) == 1:
            # First one-word line is the polygon name; it starts an empty ring.
            # Subsequent one-word lines are ring identifiers.
            if current is not None and len(current) >= 3:
                rings.append({'hole': current_is_hole, 'points': current})
            current = []
            current_is_hole = parts[0].startswith('!')
            continue
        if current is not None and len(parts) >= 2:
            try:
                current.append((float(parts[0]), float(parts[1])))
            except ValueError:
                continue
    if current is not None and len(current) >= 3:
        rings.append({'hole': current_is_hole, 'points': current})
    if not any(not ring['hole'] for ring in rings):
        raise ValueError(f'В файле границ не найдены внешние полигоны: {path}')
    return rings


def point_in_ring(lon, lat, points):
    inside = False
    j = len(points) - 1
    for i, (xi, yi) in enumerate(points):
        xj, yj = points[j]
        if ((yi > lat) != (yj > lat)):
            crossing_lon = (xj - xi) * (lat - yi) / ((yj - yi) or 1e-30) + xi
            if lon < crossing_lon:
                inside = not inside
        j = i
    return inside


def point_in_country(lon, lat, rings):
    in_outer = any(
        not ring['hole'] and point_in_ring(lon, lat, ring['points'])
        for ring in rings
    )
    if not in_outer:
        return False
    return not any(
        ring['hole'] and point_in_ring(lon, lat, ring['points'])
        for ring in rings
    )


def orientation(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def segments_intersect(a, b, c, d):
    o1 = orientation(a, b, c)
    o2 = orientation(a, b, d)
    o3 = orientation(c, d, a)
    o4 = orientation(c, d, b)
    eps = 1e-12
    if ((o1 > eps and o2 < -eps) or (o1 < -eps and o2 > eps)) and (
            (o3 > eps and o4 < -eps) or (o3 < -eps and o4 > eps)):
        return True

    def on_segment(p, q, r, value):
        return (min(p[0], r[0]) - eps <= q[0] <= max(p[0], r[0]) + eps and
                min(p[1], r[1]) - eps <= q[1] <= max(p[1], r[1]) + eps and
                abs(value) <= eps)

    return (
        on_segment(a, c, b, o1) or on_segment(a, d, b, o2) or
        on_segment(c, a, d, o3) or on_segment(c, b, d, o4)
    )


def segment_intersects_box(a, b, west, south, east, north):
    if (max(a[0], b[0]) < west or min(a[0], b[0]) > east or
            max(a[1], b[1]) < south or min(a[1], b[1]) > north):
        return False
    if (west <= a[0] <= east and south <= a[1] <= north) or (
            west <= b[0] <= east and south <= b[1] <= north):
        return True
    corners = [
        (west, south), (east, south), (east, north), (west, north)
    ]
    for index in range(4):
        if segments_intersect(a, b, corners[index], corners[(index + 1) % 4]):
            return True
    return False


def box_fully_inside_country(box, rings):
    south, west, north, east = box
    samples = [
        (west, south), (east, south), (east, north), (west, north),
        ((west + east) / 2, south), ((west + east) / 2, north),
        (west, (south + north) / 2), (east, (south + north) / 2),
        ((west + east) / 2, (south + north) / 2),
    ]
    if not all(point_in_country(lon, lat, rings) for lon, lat in samples):
        return False

    # A border or hole may cross a rectangle even when all sample points are
    # inside. Keep such edge rectangles in Overpass to avoid missing neighbours.
    for ring in rings:
        points = ring['points']
        for index, a in enumerate(points):
            b = points[(index + 1) % len(points)]
            if segment_intersects_box(a, b, west, south, east, north):
                return False
    return True


def filter_overpass_boxes_for_russia(boxes, rings):
    kept = []
    skipped = 0
    for box in boxes:
        if box_fully_inside_country(box, rings):
            skipped += 1
        else:
            kept.append(box)
    return kept, skipped



def is_excluded_poi(feature):
    """True for categories/tags intentionally excluded from the website POI dataset."""
    properties = (feature or {}).get('properties') or {}
    tags = properties.get('tags') or {}
    return (
        properties.get('category') in ('ski_shelter', 'ski_hut') or
        tags.get('tourism') in ('alpine_hut', 'wilderness_hut')
    )



def make_poi_feature(osm_type, osm_id, tags, coords):
    key = f'{osm_type}/{osm_id}'
    properties = {
        'osm_type': osm_type,
        'osm_id': osm_id,
        'name': tags.get('name') or tags.get('name:ru') or '',
        'category': category(tags),
        'tags': tags,
    }
    if is_ski_repair(tags):
        properties['ski_repair'] = True
    return key, {
        'type': 'Feature',
        'id': key,
        'geometry': {'type': 'Point', 'coordinates': [coords[0], coords[1]]},
        'properties': properties,
    }




def osmium_environment(osmium_exe):
    env = os.environ.copy()
    executable_dir = str(Path(osmium_exe).resolve().parent)
    env['PATH'] = executable_dir + os.pathsep + env.get('PATH', '')
    return env


def resolve_osmium_tool(command='osmium'):
    """Find the standalone Osmium Tool executable, not the Python bindings."""
    command = str(command)
    candidate = Path(command)
    if candidate.is_file():
        return str(candidate.resolve())
    resolved = shutil.which(command)
    if resolved:
        return str(Path(resolved).resolve())
    raise RuntimeError(
        'Не найден Osmium Tool (osmium.exe). Активируйте Conda-окружение '
        '(osmium-tool) перед запуском или укажите путь через --osmium. '
        'Пакет pip install osmium сам по себе не устанавливает osmium.exe.'
    )


def run_osmium_tool(osmium_exe, arguments, title, capture_output=False):
    """Run Osmium Tool using argv[0] == 'osmium' (required by some Windows builds)."""
    env = osmium_environment(osmium_exe)
    command = ['osmium'] + [str(value) for value in arguments]
    print(f'\n{title}', flush=True)
    print('Команда:', subprocess.list2cmdline(command), flush=True)
    return subprocess.run(
        command,
        # Keep argv[0] as "osmium" for Osmium Tool's Windows command dispatch,
        # but tell CreateProcess the exact executable path explicitly.
        executable=osmium_exe,
        env=env,
        check=True,
        text=True,
        encoding='utf-8',
        errors='replace',
        capture_output=capture_output,
    )


def osmium_tool_version(osmium_exe):
    result = run_osmium_tool(osmium_exe, ['--version'], 'Проверка версии Osmium Tool', True)
    return (result.stdout or result.stderr or '').strip()


def geometry_points(geometry):
    """Return all coordinates from a GeoJSON geometry, using outer polygon rings."""
    if not geometry:
        return []
    geometry_type = geometry.get('type')
    coordinates = geometry.get('coordinates')
    if geometry_type == 'Point':
        return [coordinates] if coordinates and len(coordinates) >= 2 else []
    if geometry_type == 'LineString':
        return list(coordinates or [])
    if geometry_type == 'MultiLineString':
        return [point for line in (coordinates or []) for point in line]
    if geometry_type == 'Polygon':
        return list(coordinates[0]) if coordinates else []
    if geometry_type == 'MultiPolygon':
        return [
            point
            for polygon in (coordinates or [])
            if polygon
            for point in polygon[0]
        ]
    return []



def haversine_distance_m(lon1, lat1, lon2, lat2):
    """Great-circle distance between two WGS84 points, in metres."""
    earth_radius_m = 6371008.8
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    dlat = lat2_rad - lat1_rad
    dlon = math.radians((lon2 - lon1 + 180.0) % 360.0 - 180.0)
    value = (
        math.sin(dlat / 2.0) ** 2 +
        math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2.0) ** 2
    )
    return 2.0 * earth_radius_m * math.asin(min(1.0, math.sqrt(value)))


def parking_anchor_sports(tags):
    """Read primary and auxiliary sport tags, including nonstandard sport_1/sport_2."""
    values = set()
    for key, value in tags.items():
        if key == 'sport' or key.startswith('sport_') or key.startswith('sport:'):
            values.update(
                item.strip().lower()
                for item in re.split(r'[;,]', str(value))
                if item.strip()
            )
    return values


def is_parking_anchor(feature):
    """Return True only for clearly ski-specific facilities or piste objects.

    Category alone is not enough: older broad classification also admitted
    water-ski centres, ice rinks and mixed-use sports grounds.
    """
    properties = (feature or {}).get('properties') or {}
    tags = properties.get('tags') or {}
    sports = parking_anchor_sports(tags)
    leisure = tags.get('leisure')

    # Explicit non-ski uses are never ski parking anchors.
    if leisure in ('ice_rink', 'water_park'):
        return False
    if sports & {'water_ski', 'water_skiing', 'ice_skating'}:
        return False
    if tags.get('tourism') in ('alpine_hut', 'wilderness_hut'):
        return False

    # Explicit piste/route tags are the strongest signal, even when a piste
    # is also used for running, cycling or roller skiing.
    if tags.get('piste:type') in PARKING_PISTE_TYPES or tags.get('route') == 'piste':
        return True

    # These tags identify a ski facility without relying on broad sport names.
    if tags.get('amenity') == 'ski_school' or tags.get('education') == 'ski_school':
        return True

    # A biathlon object is a specific winter-sport facility.
    if 'biathlon' in sports:
        return True

    # A winter-sports landuse is accepted unless its tags explicitly identify
    # a different or mixed non-ski activity.
    if tags.get('landuse') == 'winter_sports':
        return not sports or sports.issubset(PARKING_ANCHOR_SPORTS)

    # General sports venues and clubs are accepted only when every sport tag
    # identifies a ski discipline. This rejects soccer/skiing, fitness/skiing,
    # water-skiing and similar mixed-use venues.
    if leisure in ('sports_centre', 'stadium', 'track', 'resort'):
        return bool(sports) and sports.issubset(PARKING_ANCHOR_SPORTS)

    if tags.get('club') == 'sport':
        return bool(sports) and sports.issubset(PARKING_ANCHOR_SPORTS)

    return False


def add_nearby_ski_candidates(feature_map, candidates, category_name,
                              field_prefix, radius_m):
    """Attach candidate facilities to the nearest strict ski anchor within radius_m."""
    anchors = []
    anchor_counts = collections.Counter()
    for feature in feature_map.values():
        if not is_parking_anchor(feature):
            continue
        properties = feature.get('properties') or {}
        coordinates = (feature.get('geometry') or {}).get('coordinates') or []
        if len(coordinates) < 2:
            continue
        lon, lat = float(coordinates[0]), float(coordinates[1])
        anchor_category = properties.get('category') or 'unknown'
        anchor_id = feature.get('id') or (
            f"{properties.get('osm_type', 'unknown')}/{properties.get('osm_id', '')}"
        )
        anchor_name = properties.get('name') or ''
        anchors.append((lon, lat, anchor_id, anchor_category, anchor_name))
        anchor_counts[anchor_category] += 1

    if not anchors or not candidates:
        return {
            'anchor_count': len(anchors),
            'anchor_count_by_category': dict(sorted(anchor_counts.items())),
            'candidate_count': len(candidates),
            'nearby_added': 0,
            'nearby_added_by_anchor_category': {},
            'nearest_distance_m': None,
            'max_added_distance_m': None,
        }

    cell_size = 0.005
    world_cells = round(360.0 / cell_size)
    grid = {}
    for lon, lat, anchor_id, anchor_category, anchor_name in anchors:
        x = int(math.floor((lon + 180.0) / cell_size)) % world_cells
        y = int(math.floor((lat + 90.0) / cell_size))
        grid.setdefault((x, y), []).append(
            (lon, lat, anchor_id, anchor_category, anchor_name)
        )

    nearby_added = 0
    nearest_distances = []
    added_distances = []
    added_by_anchor_category = collections.Counter()

    for key, feature in candidates.items():
        coordinates = (feature.get('geometry') or {}).get('coordinates') or []
        if len(coordinates) < 2:
            continue
        lon, lat = float(coordinates[0]), float(coordinates[1])
        x = int(math.floor((lon + 180.0) / cell_size)) % world_cells
        y = int(math.floor((lat + 90.0) / cell_size))

        lat_cell_m = 111320.0 * cell_size
        lat_radius_cells = int(math.ceil(radius_m / lat_cell_m)) + 1
        lon_cell_m = 111320.0 * max(0.01, abs(math.cos(math.radians(lat)))) * cell_size
        lon_radius_cells = int(math.ceil(radius_m / lon_cell_m)) + 1

        nearest = None
        for dy in range(-lat_radius_cells, lat_radius_cells + 1):
            for dx in range(-lon_radius_cells, lon_radius_cells + 1):
                cell_x = (x + dx) % world_cells
                for anchor in grid.get((cell_x, y + dy), ()):
                    distance = haversine_distance_m(lon, lat, anchor[0], anchor[1])
                    if nearest is None or distance < nearest[0]:
                        nearest = (distance, anchor)

        if nearest is not None:
            nearest_distances.append(nearest[0])
        if nearest is not None and nearest[0] <= radius_m:
            distance, anchor = nearest
            properties = feature.setdefault('properties', {})
            properties['category'] = category_name
            properties[f'{field_prefix}_match'] = 'within_radius_of_strict_ski_facility'
            properties[f'{field_prefix}_distance_m'] = int(round(distance))
            properties[f'{field_prefix}_anchor_id'] = anchor[2]
            properties[f'{field_prefix}_anchor_category'] = anchor[3]
            if anchor[4]:
                properties[f'{field_prefix}_anchor_name'] = anchor[4]
            feature_map[key] = feature
            nearby_added += 1
            added_distances.append(distance)
            added_by_anchor_category[anchor[3]] += 1

    return {
        'anchor_count': len(anchors),
        'anchor_count_by_category': dict(sorted(anchor_counts.items())),
        'candidate_count': len(candidates),
        'nearby_added': nearby_added,
        'nearby_added_by_anchor_category': dict(sorted(added_by_anchor_category.items())),
        'nearest_distance_m': round(min(nearest_distances), 1) if nearest_distances else None,
        'max_added_distance_m': round(max(added_distances), 1) if added_distances else None,
    }


def add_nearby_ski_parkings(feature_map, parking_candidates,
                            radius_m=PARKING_PROXIMITY_RADIUS_M):
    """Add ordinary parking only within radius_m of strict ski-facility anchors."""
    return add_nearby_ski_candidates(
        feature_map, parking_candidates, 'ski_parking', 'parking', radius_m
    )


def add_nearby_ski_toilets(feature_map, toilet_candidates,
                           radius_m=TOILET_PROXIMITY_RADIUS_M):
    """Add toilets only within radius_m of strict ski-facility anchors."""
    return add_nearby_ski_candidates(
        feature_map, toilet_candidates, 'ski_toilet', 'toilet', radius_m
    )

def convert_osmium_geojsonseq(path, feature_map, parking_candidates,
                               toilet_candidates, progress_interval=100000):
    """Stream GeoJSONSEQ, classify ski POIs and collect generic parking/toilet candidates."""
    ignored = 0
    records = 0
    direct_parking = 0
    started = time.perf_counter()

    with path.open('r', encoding='utf-8') as source:
        for line_number, raw_line in enumerate(source, 1):
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith('\x1e'):
                line = line[1:].lstrip()
            if not line:
                continue
            try:
                exported = json.loads(line)
            except json.JSONDecodeError as exc:
                raise RuntimeError(
                    f'Некорректная запись GeoJSONSEQ, строка {line_number}: {exc}'
                ) from exc

            records += 1
            properties = exported.get('properties') or {}
            osm_type = properties.get('@type')
            osm_id = properties.get('@id')
            if osm_type not in ('node', 'way', 'relation') or osm_id is None:
                ignored += 1
                continue

            tags = {
                key: value for key, value in properties.items()
                if not key.startswith('@') and value is not None
            }

            # General parking and toilets are candidates, not standalone POIs.
            is_parking = tags.get('amenity') == 'parking'
            is_toilet = tags.get('amenity') == 'toilets'
            if not is_parking and not is_toilet and not matches_poi_query(tags):
                ignored += 1
                continue

            points = geometry_points(exported.get('geometry'))
            if not points:
                ignored += 1
                continue

            longitudes = [float(point[0]) for point in points]
            latitudes = [float(point[1]) for point in points]
            coords = (
                (min(longitudes) + max(longitudes)) / 2,
                (min(latitudes) + max(latitudes)) / 2,
            )
            key, feature = make_poi_feature(osm_type, int(osm_id), tags, coords)

            if is_toilet:
                toilet_candidates[key] = feature
            elif is_parking and not is_ski_parking(tags):
                parking_candidates[key] = feature
            else:
                feature_map[key] = feature
                if is_parking:
                    direct_parking += 1

            if records % max(1, progress_interval) == 0:
                now = time.perf_counter()
                print(
                    f'  GeoJSONSEQ: записей {records:,}; '
                    f'лыжных POI {len(feature_map):,}; '
                    f'кандидатов парковок {len(parking_candidates):,}; '
                    f'кандидатов туалетов {len(toilet_candidates):,}; '
                    f'скорость {(records / max(0.001, now - started)):,.0f} записей/с',
                    flush=True
                )

    elapsed = time.perf_counter() - started
    print(
        f'Потоковый разбор GeoJSONSEQ завершён: {records:,} записей, '
        f'{len(feature_map):,} лыжных POI, '
        f'{len(parking_candidates):,} обычных парковок-кандидатов, '
        f'{len(toilet_candidates):,} кандидатов туалетов, '
        f'{direct_parking:,} парковок с явными лыжными тегами, '
        f'{ignored:,} пропущено, {elapsed:.1f} с.',
        flush=True
    )
    return records, ignored, elapsed, direct_parking

def extract_russia_poi(
        pbf_path, cache_path, meta_path, work_dir, osmium_exe,
        force=False, progress_interval=100000):
    """Extract Russia POIs with Osmium Tool (C++), then normalize GeoJSONSEQ."""
    source_size = pbf_path.stat().st_size
    source_mtime_ns = pbf_path.stat().st_mtime_ns
    filter_fingerprint = hashlib.sha256(
        json.dumps(
            {
                'expressions': OSMIUM_POI_FILTER_EXPRESSIONS,
                'parking_proximity_radius_m': PARKING_PROXIMITY_RADIUS_M,
                'toilet_proximity_radius_m': TOILET_PROXIMITY_RADIUS_M,
                'parking_anchor_policy': PARKING_ANCHOR_POLICY,
                'parking_anchor_sports': sorted(PARKING_ANCHOR_SPORTS),
                'parking_piste_types': sorted(PARKING_PISTE_TYPES),
            },
            ensure_ascii=False,
            sort_keys=True,
            separators=(',', ':')
        ).encode('utf-8')
    ).hexdigest()
    saved_meta = None

    # Fast cache check: avoid hashing the 4.2 GB source on every ordinary run.
    if not force and cache_path.is_file() and meta_path.is_file():
        try:
            saved_meta = json.loads(meta_path.read_text(encoding='utf-8'))
            same_source = (
                saved_meta.get('extractor_version') == PBF_EXTRACTOR_VERSION and
                saved_meta.get('filter_fingerprint') == filter_fingerprint and
                saved_meta.get('source_size') == source_size and
                saved_meta.get('source_mtime_ns') == source_mtime_ns
            )
            if same_source:
                cached = json.loads(cache_path.read_text(encoding='utf-8'))
                feature_map = {
                    feature['id']: feature for feature in cached.get('features', [])
                    if isinstance(feature, dict) and feature.get('id')
                }
                print(
                    f'Локальная база POI из PBF уже подготовлена: '
                    f'{len(feature_map):,} объектов.'
                )
                return feature_map, saved_meta
        except Exception as exc:
            print(f'Кэш PBF не удалось прочитать ({exc}); извлекаю заново.', file=sys.stderr)

    source_md5 = md5_file(pbf_path)
    if (not force and saved_meta and cache_path.is_file() and
            saved_meta.get('extractor_version') == PBF_EXTRACTOR_VERSION and
            saved_meta.get('filter_fingerprint') == filter_fingerprint and
            saved_meta.get('source_md5') == source_md5 and
            saved_meta.get('source_size') == source_size):
        cached = json.loads(cache_path.read_text(encoding='utf-8'))
        feature_map = {
            feature['id']: feature for feature in cached.get('features', [])
            if isinstance(feature, dict) and feature.get('id')
        }
        print(f'Кэш PBF подтверждён по MD5: {len(feature_map):,} объектов.')
        return feature_map, saved_meta

    work_dir.mkdir(parents=True, exist_ok=True)
    expressions_path = work_dir / 'russia-poi-filter-expressions.txt'
    filtered_pbf_path = work_dir / 'russia-poi-filtered.osm.pbf'
    geojsonseq_path = work_dir / 'russia-poi.geojsonseq'
    node_index_path = work_dir / 'russia-poi-node-index.cache'

    expressions_path.write_text(
        '\n'.join(OSMIUM_POI_FILTER_EXPRESSIONS) + '\n',
        encoding='utf-8'
    )
    for temporary_path in (filtered_pbf_path, geojsonseq_path, node_index_path):
        temporary_path.unlink(missing_ok=True)

    print(f'Извлекаю POI из российского PBF: {pbf_path} ({source_size:,} байт).')
    print('Движок обработки: Osmium Tool / libosmium (C++).')
    print('Оперативная память не используется для хранения полного индекса координат.')
    version_text = osmium_tool_version(osmium_exe)

    # Stage 1: filter a safe superset of POI candidates in C++.
    filter_started = time.perf_counter()
    run_osmium_tool(
        osmium_exe,
        [
            'tags-filter', '--progress', '--remove-tags',
            '--expressions', expressions_path,
            '-o', filtered_pbf_path,
            pbf_path,
        ],
        'Этап 1/3. Фильтрация OSM-объектов по лыжным тегам (C++)'
    )
    filter_seconds = time.perf_counter() - filter_started
    if not filtered_pbf_path.is_file():
        raise RuntimeError('Osmium Tool не создал отфильтрованный PBF.')

    filtered_size = filtered_pbf_path.stat().st_size
    print(
        f'Фильтрация завершена за {filter_seconds:.1f} с.; '
        f'промежуточный PBF: {filtered_size:,} байт.',
        flush=True
    )

    # Stage 2: build geometries and stream them as GeoJSON Text Sequence.
    export_started = time.perf_counter()
    run_osmium_tool(
        osmium_exe,
        [
            'export', '--progress', '--verbose',
            '--index-type', f'sparse_file_array,{node_index_path.resolve()}',
            '--attributes', 'type,id',
            '--output-format', 'geojsonseq',
            '-o', geojsonseq_path,
            filtered_pbf_path,
        ],
        'Этап 2/3. Построение геометрии и экспорт GeoJSONSEQ (C++)'
    )
    export_seconds = time.perf_counter() - export_started
    if not geojsonseq_path.is_file():
        raise RuntimeError('Osmium Tool не создал GeoJSON Text Sequence.')

    geojsonseq_size = geojsonseq_path.stat().st_size
    print(
        f'Экспорт завершён за {export_seconds:.1f} с.; '
        f'GeoJSONSEQ: {geojsonseq_size:,} байт.',
        flush=True
    )

    # Stage 3: stream records; only the comparatively small POI set is kept in RAM.
    feature_map = {}
    parking_candidates = {}
    toilet_candidates = {}
    records, ignored, normalize_seconds, direct_parking = convert_osmium_geojsonseq(
        geojsonseq_path, feature_map, parking_candidates, toilet_candidates,
        progress_interval=progress_interval
    )
    parking_stats = add_nearby_ski_parkings(
        feature_map, parking_candidates, PARKING_PROXIMITY_RADIUS_M
    )
    toilet_stats = add_nearby_ski_toilets(
        feature_map, toilet_candidates, TOILET_PROXIMITY_RADIUS_M
    )
    parking_stats['directly_tagged'] = direct_parking
    parking_stats['rejected_candidates'] = (
        len(parking_candidates) - parking_stats['nearby_added']
    )
    print(
        f'Парковки: {direct_parking:,} с явной лыжной разметкой + '
        f'{parking_stats["nearby_added"]:,} в радиусе '
        f'{PARKING_PROXIMITY_RADIUS_M} м от лыжных объектов; '
        f'{parking_stats["rejected_candidates"]:,} обычных парковок исключено.',
        flush=True
    )

    print(
        f'Туалеты: {toilet_stats["nearby_added"]:,} в радиусе '
        f'{TOILET_PROXIMITY_RADIUS_M} м от лыжных объектов; '
        f'{toilet_stats["candidate_count"] - toilet_stats["nearby_added"]:,} исключено.',
        flush=True
    )

    features = sorted_features(feature_map)
    atomic_write_json(cache_path, {
        'type': 'FeatureCollection',
        'name': 'O-Maps Russia ski POI (PBF cache)',
        'features': features,
    }, separators=(',', ':'))

    counts = {}
    for feature in features:
        key = feature['properties']['category']
        counts[key] = counts.get(key, 0) + 1

    total_seconds = filter_seconds + export_seconds + normalize_seconds
    meta = {
        'extractor_version': PBF_EXTRACTOR_VERSION,
        'source_file': str(pbf_path),
        'source_md5': source_md5,
        'source_size': source_size,
        'source_mtime_ns': source_mtime_ns,
        'filter_fingerprint': filter_fingerprint,
        'extracted_at_utc': utc_now(),
        'engine': 'Osmium Tool / libosmium (C++)',
        'coverage': 'all Russia; independent of GPX tracks and 5 km buffer',
        'excluded_categories': ['ski_shelter', 'ski_hut'],
        'parking_proximity_radius_m': PARKING_PROXIMITY_RADIUS_M,
        'toilet_proximity_radius_m': TOILET_PROXIMITY_RADIUS_M,
        'parking_anchor_policy': PARKING_ANCHOR_POLICY,
        'parking_anchor_sports': sorted(PARKING_ANCHOR_SPORTS),
        'parking_piste_types': sorted(PARKING_PISTE_TYPES),
        'parking_candidates': parking_stats,
        'toilet_candidates': toilet_stats,
        'osmium_tool': osmium_exe,
        'osmium_version': version_text,
        'filter_expressions': list(OSMIUM_POI_FILTER_EXPRESSIONS),
        'filter_seconds': round(filter_seconds, 2),
        'filtered_pbf_bytes': filtered_size,
        'export_seconds': round(export_seconds, 2),
        'geojsonseq_bytes': geojsonseq_size,
        'exported_records': records,
        'ignored_records': ignored,
        'normalize_seconds': round(normalize_seconds, 2),
        'total_processing_seconds': round(total_seconds, 2),
        'poi_total': len(features),
        'poi_by_category': counts,
    }
    atomic_write_json(meta_path, meta, indent=2)

    # Large intermediates are disposable after the verified cache has been written.
    # Keep the filter expressions and metadata for reproducibility.
    for temporary_path in (filtered_pbf_path, geojsonseq_path, node_index_path):
        try:
            temporary_path.unlink(missing_ok=True)
        except OSError as exc:
            print(
                f'Не удалось удалить временный файл {temporary_path}: {exc}',
                file=sys.stderr
            )

    print(
        f'Извлечение завершено: {len(features):,} уникальных POI; '
        f'общее время C++ + нормализация: {total_seconds:.1f} с.',
        flush=True
    )
    return feature_map, meta



def main():
    parser = argparse.ArgumentParser(description='Создание статической базы лыжных POI OSM')
    parser.add_argument('--tracks-js', type=Path, default=Path('js/tracks-ski.js'))
    parser.add_argument('--index-js', type=Path, default=Path('js/tracks-index.js'))
    parser.add_argument('--output-dir', type=Path, default=Path('.'))
    parser.add_argument('--buffer-km', type=float, default=5.0)
    parser.add_argument('--timeout', type=int, default=65)
    parser.add_argument('--delay', type=float, default=2.0, help='пауза между запросами, секунд')
    parser.add_argument(
        '--osmium', default='osmium',
        help='команда или полный путь к osmium.exe (по умолчанию ищется в PATH)'
    )
    parser.add_argument(
        '--poi-progress-interval', type=int, default=100000,
        help='интервал прогресса разбора GeoJSONSEQ, количество записей'
    )
    parser.add_argument(
        '--refresh', action='store_true',
        help='игнорировать Overpass checkpoint и заново запросить все внешние области'
    )
    parser.add_argument(
        '--download-russia-pbf', action='store_true',
        help='скачать (с возможностью продолжения) полную выгрузку России Geofabrik и использовать её вместо Overpass для российских областей'
    )
    parser.add_argument(
        '--refresh-russia-pbf', action='store_true',
        help='принудительно скачать актуальную выгрузку России Geofabrik заново'
    )
    parser.add_argument(
        '--russia-pbf', type=Path, default=None,
        help='использовать уже скачанный PBF России по указанному пути'
    )
    parser.add_argument(
        '--russia-pbf-only', action='store_true',
        help='только скачать/обработать PBF России и объединить его с текущим GeoJSON; Overpass не запускать'
    )
    args = parser.parse_args()

    matched, missing, total_paths = read_inputs(args.tracks_js, args.index_js)
    if not matched:
        raise SystemExit('Не найдено ни одного GPX с bounds в индексе')
    project_root = args.tracks_js.resolve().parent.parent
    raw_boxes = []
    exact_gpx = 0
    for path, bounds in matched:
        track_boxes, used_gpx = get_track_boxes(project_root, path, bounds, args.buffer_km)
        raw_boxes.extend(track_boxes)
        exact_gpx += int(used_gpx)
    all_boxes = merge_boxes(raw_boxes)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    data_dir = args.output_dir / 'data'
    dev_data_dir = args.output_dir / 'dev-data' / 'ski-poi'
    osm_dir = args.output_dir / 'dev-data' / 'osm'
    archive_dir = dev_data_dir / 'archive'
    data_dir.mkdir(parents=True, exist_ok=True)
    dev_data_dir.mkdir(parents=True, exist_ok=True)
    osm_dir.mkdir(parents=True, exist_ok=True)

    geo_path = data_dir / 'ski-poi.geojson'
    checkpoint_path = dev_data_dir / 'ski-poi-checkpoint.json'
    report_path = dev_data_dir / 'ski-poi-report.json'
    legacy_checkpoint_path = data_dir / 'ski-poi-checkpoint.json'
    legacy_report_path = data_dir / 'ski-poi-report.json'
    checkpoint_source_path = checkpoint_path
    legacy_feature_count = checkpoint_feature_count(legacy_checkpoint_path)

    # Enable local Russia coverage when requested or when the PBF already exists.
    pbf_features = {}
    pbf_meta = None
    pbf_enabled = False
    country_rings = None
    pbf_path = args.russia_pbf or (osm_dir / 'russia-latest.osm.pbf')
    pbf_requested = bool(args.download_russia_pbf or args.refresh_russia_pbf or args.russia_pbf)
    if args.refresh_russia_pbf:
        args.download_russia_pbf = True

    if pbf_requested or pbf_path.is_file():
        # Verify the standalone C++ executable before downloading a large PBF.
        try:
            osmium_exe = resolve_osmium_tool(args.osmium)
        except RuntimeError as exc:
            raise SystemExit(str(exc)) from exc
        resolved_pbf, poly_path = ensure_russia_files(
            osm_dir,
            download=args.download_russia_pbf,
            force_download=args.refresh_russia_pbf,
            custom_pbf=args.russia_pbf,
        )
        if resolved_pbf is not None:
            pbf_enabled = True
            pbf_path = resolved_pbf
            cache_path = dev_data_dir / 'russia-poi.geojson'
            pbf_meta_path = dev_data_dir / 'russia-poi-meta.json'
            osmium_work_dir = dev_data_dir / 'osmium-work'
            pbf_features, pbf_meta = extract_russia_poi(
                pbf_path, cache_path, pbf_meta_path, osmium_work_dir, osmium_exe,
                force=args.refresh_russia_pbf,
                progress_interval=args.poi_progress_interval
            )
            if poly_path and poly_path.is_file():
                try:
                    country_rings = parse_poly(poly_path)
                except Exception as exc:
                    print(
                        f'Не удалось прочитать границу России ({exc}); '
                        'не исключаю Overpass-области, чтобы не потерять POI.',
                        file=sys.stderr
                    )
            if args.russia_pbf_only:
                existing_features = {}
                old_total = 0
                old_russia_removed = 0
                old_excluded_removed = 0
                if geo_path.is_file():
                    try:
                        old_geojson = json.loads(geo_path.read_text(encoding='utf-8'))
                        for feature in old_geojson.get('features', []):
                            if not isinstance(feature, dict):
                                continue
                            properties = feature.get('properties') or {}
                            key = feature.get('id')
                            if not key and properties.get('osm_type') and properties.get('osm_id'):
                                key = f"{properties['osm_type']}/{properties['osm_id']}"
                            if not key:
                                continue
                            old_total += 1
                            if is_excluded_poi(feature):
                                old_excluded_removed += 1
                                continue
                            if country_rings:
                                try:
                                    lon, lat = feature['geometry']['coordinates'][:2]
                                    if point_in_country(float(lon), float(lat), country_rings):
                                        old_russia_removed += 1
                                        continue
                                except Exception:
                                    pass
                            existing_features[key] = feature
                    except Exception as exc:
                        raise RuntimeError(
                            f'Не удалось прочитать существующий {geo_path}; '
                            f'старый GeoJSON не будет перезаписан: {exc}'
                        ) from exc

                merged = dict(existing_features)
                merged.update(pbf_features)
                final_features = write_geojson(geo_path, merged)
                pbf_only_report = {
                    'generated_at_utc': utc_now(),
                    'source': 'Geofabrik Russia PBF',
                    'pbf': pbf_meta,
                    'existing_geojson_features': old_total,
                    'old_russia_features_replaced': old_russia_removed,
                    'old_excluded_features_removed': old_excluded_removed,
                    'merged_features': len(final_features),
                    'pbf_features': len(pbf_features),
                    'russia_coverage': 'all Russia; independent of GPX tracks and 5 km buffer',
                    'excluded_categories': ['ski_shelter', 'ski_hut'],
                    'foreign_poi_policy': 'preserve previously collected POIs except excluded categories; do not query Overpass',
                    'overpass_started': False,
                    'geojson_file': str(geo_path),
                    'geojson_bytes': geo_path.stat().st_size,
                }
                atomic_write_json(dev_data_dir / 'russia-pbf-report.json', pbf_only_report, indent=2)
                print('PBF-only режим: Overpass не запускался.')
                print(json.dumps(pbf_only_report, ensure_ascii=False, indent=2))
                print(f'GeoJSON: {geo_path} ({geo_path.stat().st_size:,} байт)')
                return

            if country_rings:
                overpass_boxes, skipped_russia_boxes = filter_overpass_boxes_for_russia(
                    all_boxes, country_rings
                )
            else:
                overpass_boxes, skipped_russia_boxes = all_boxes, 0
            print(
                f'Россия из PBF: {len(pbf_features):,} POI; '
                f'областей полностью внутри России передано локальной базе: {skipped_russia_boxes}; '
                f'оставлено для Overpass: {len(overpass_boxes)}.'
            )
        else:
            overpass_boxes, skipped_russia_boxes = all_boxes, 0
    else:
        if args.russia_pbf_only:
            raise SystemExit('--russia-pbf-only требует существующий PBF или ключ --download-russia-pbf.')
        overpass_boxes, skipped_russia_boxes = all_boxes, 0
        print(
            'Российский PBF не найден. Работаю в прежнем режиме Overpass для всех областей. '
            'Для загрузки России используйте --download-russia-pbf.'
        )

    batches = [overpass_boxes[i:i + 15] for i in range(0, len(overpass_boxes), 15)]
    print(f'GPX в tracks-ski.js: {total_paths}; с bounds: {len(matched)}; без bounds: {len(missing)}')
    print(f'Прочитано реальных GPX: {exact_gpx}; использовано прямоугольников по bounds: {len(matched)-exact_gpx}')
    print(
        f'Буфер: {args.buffer_km:g} км; исходных областей: {len(all_boxes)}; '
        f'областей Overpass: {len(overpass_boxes)}; пакетов Overpass: {len(batches)}'
    )

    fingerprint = make_fingerprint(batches)
    spatial_fingerprint = make_spatial_fingerprint(overpass_boxes, pbf_enabled)
    legacy_fingerprint = make_legacy_fingerprint(batches)
    checkpoint, resumed = load_checkpoint(
        checkpoint_source_path, fingerprint, spatial_fingerprint, legacy_fingerprint,
        len(batches), refresh=args.refresh
    )
    features_by_id = checkpoint['features']
    toilet_candidates = checkpoint.get('toilet_candidates', {})
    if not isinstance(toilet_candidates, dict):
        toilet_candidates = {}
    removed_checkpoint_excluded = [
        key for key, feature in features_by_id.items() if is_excluded_poi(feature)
    ]
    if removed_checkpoint_excluded:
        for key in removed_checkpoint_excluded:
            features_by_id.pop(key, None)
        checkpoint['features'] = features_by_id
        checkpoint['toilet_candidates'] = toilet_candidates
        save_checkpoint(checkpoint_path, checkpoint)
        print(
            f'Из checkpoint удалено объектов исключённых категорий: '
            f'{len(removed_checkpoint_excluded)}.'
        )
    completed_batches = set(checkpoint['completed_batches'])
    failed_batches = checkpoint['failed_batches']
    batch_statuses = checkpoint['batch_statuses']

    # Once Russia is covered by the country PBF, remove any old Overpass copy of
    # Russian objects from the working checkpoint. The local PBF cache is merged
    # separately when the final website GeoJSON is written.
    if country_rings:
        before = len(features_by_id)
        filtered_features = {}
        for key, feature in features_by_id.items():
            try:
                lon, lat = feature['geometry']['coordinates'][:2]
                if not point_in_country(float(lon), float(lat), country_rings):
                    filtered_features[key] = feature
            except Exception:
                filtered_features[key] = feature
        if len(filtered_features) != before:
            print(f'Удаляю из Overpass checkpoint {before - len(filtered_features)} российских POI: их заменяет PBF.')
            features_by_id = filtered_features
            checkpoint['features'] = features_by_id
            checkpoint['toilet_candidates'] = toilet_candidates
            save_checkpoint(checkpoint_path, checkpoint)

    if resumed:
        print(
            f'Возобновление: уже завершено {len(completed_batches)} из {len(batches)} пакетов; '
            f'POI в checkpoint: {len(features_by_id)}'
        )
    else:
        print('Начинаю новый сбор POI.')
    save_checkpoint(checkpoint_path, checkpoint)

    if legacy_checkpoint_path.is_file() and checkpoint_source_path == legacy_checkpoint_path:
        carried_features = len(features_by_id)
        if legacy_feature_count is not None and carried_features >= legacy_feature_count:
            legacy_checkpoint_path.unlink()
            print('Старый checkpoint удалён из data/: рабочая копия находится в dev-data/ski-poi/.')
        else:
            archived = archive_legacy_checkpoint(legacy_checkpoint_path, archive_dir)
            if archived:
                print(f'Предыдущий checkpoint сохранён в архиве: {archived}')

    skipped_batches = sum(1 for number in range(1, len(batches) + 1) if number in completed_batches)
    pending_batches = [
        (number, batch) for number, batch in enumerate(batches, 1)
        if number not in completed_batches
    ]
    attempted_batches = 0
    for position, (number, batch) in enumerate(pending_batches):
        print(f'[{number}/{len(batches)}] областей в запросе: {len(batch)}')
        attempted_batches += 1
        batch_statuses[str(number)] = 'in_progress'
        checkpoint['completed_batches'] = sorted(completed_batches)
        checkpoint['failed_batches'] = failed_batches
        checkpoint['batch_statuses'] = batch_statuses
        checkpoint['features'] = features_by_id
        checkpoint['toilet_candidates'] = toilet_candidates
        save_checkpoint(checkpoint_path, checkpoint)
        try:
            data = fetch_overpass(make_query(batch), args.timeout)
            count_before = len(features_by_id)
            for element in data['elements']:
                coords = element_coords(element)
                if not coords:
                    continue
                tags = element.get('tags') or {}
                osm_type = element.get('type')
                osm_id = element.get('id')
                key = f'{osm_type}/{osm_id}'
                _, feature = make_poi_feature(osm_type, osm_id, tags, coords)
                if tags.get('amenity') == 'toilets':
                    toilet_candidates[key] = feature
                else:
                    features_by_id[key] = feature
            completed_batches.add(number)
            failed_batches.pop(str(number), None)
            batch_statuses[str(number)] = 'completed'
            checkpoint['completed_batches'] = sorted(completed_batches)
            checkpoint['failed_batches'] = failed_batches
            checkpoint['batch_statuses'] = batch_statuses
            checkpoint['features'] = features_by_id
            checkpoint['toilet_candidates'] = toilet_candidates
            save_checkpoint(checkpoint_path, checkpoint)
            print(
                f'  найдено элементов: {len(data["elements"])}; '
                f'новых уникальных: {len(features_by_id)-count_before}; '
                f'всего: {len(features_by_id)}'
            )
        except Exception as exc:
            failed_batches[str(number)] = {'batch_number': number, 'areas': batch, 'error': str(exc)}
            batch_statuses[str(number)] = 'failed_retry_pending'
            checkpoint['completed_batches'] = sorted(completed_batches)
            checkpoint['failed_batches'] = failed_batches
            checkpoint['batch_statuses'] = batch_statuses
            checkpoint['features'] = features_by_id
            checkpoint['toilet_candidates'] = toilet_candidates
            save_checkpoint(checkpoint_path, checkpoint)
            print('  ОШИБКА:', exc, file=sys.stderr)

        if position < len(pending_batches) - 1 and args.delay > 0:
            time.sleep(args.delay)

    # PBF POIs are the authoritative countrywide Russia dataset. Overpass results
    # from border-crossing boxes are retained and de-duplicated by OSM type/id.
    combined_features = dict(pbf_features)
    combined_features.update(features_by_id)
    overpass_toilet_stats = add_nearby_ski_toilets(
        combined_features, toilet_candidates, TOILET_PROXIMITY_RADIUS_M
    )
    features = write_geojson(geo_path, combined_features)
    counts = {}
    for feature in features:
        key = feature['properties']['category']
        counts[key] = counts.get(key, 0) + 1

    failures = [failed_batches[key] for key in sorted(failed_batches, key=lambda value: int(value))]
    batch_status_report = []
    status_counts = {}
    for number, batch in enumerate(batches, 1):
        status = batch_statuses.get(str(number), 'pending')
        status_counts[status] = status_counts.get(status, 0) + 1
        status_item = {
            'batch_number': number,
            'status': status,
            'areas_in_batch': len(batch),
        }
        if str(number) in failed_batches:
            status_item['last_error'] = failed_batches[str(number)].get('error', '')
        batch_status_report.append(status_item)
    report = {
        'generated_at_utc': utc_now(),
        'buffer_km': args.buffer_km,
        'tracks_in_js': total_paths,
        'tracks_with_bounds': len(matched),
        'tracks_without_bounds': missing,
        'merged_query_areas_total': len(all_boxes),
        'merged_query_areas_overpass': len(overpass_boxes),
        'areas_covered_by_russia_pbf': skipped_russia_boxes,
        'overpass_requests': len(batches),
        'completed_batches': len(completed_batches),
        'skipped_batches': skipped_batches,
        'attempted_batches_this_run': attempted_batches,
        'remaining_batches': len(batches) - len(completed_batches),
        'batch_status_counts': status_counts,
        'batch_statuses': batch_status_report,
        'resumed_from_checkpoint': resumed,
        'checkpoint_file': str(checkpoint_path),
        'gpx_files_read': exact_gpx,
        'buffer_method': 'GPX point corridors where files exist; indexed bounding boxes otherwise',
        'russia_pbf': pbf_meta,
        'poi_total': len(features),
        'poi_by_category': counts,
        'overpass_toilet_candidates': overpass_toilet_stats,
        'failed_areas': failures,
        'geojson_bytes': geo_path.stat().st_size,
    }
    atomic_write_json(report_path, report, indent=2)
    if legacy_report_path.is_file():
        legacy_report_path.unlink()
        print('Старый отчёт удалён из data/: актуальный отчёт находится в dev-data/ski-poi/.')
    print('\nГОТОВО')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f'GeoJSON: {geo_path} ({geo_path.stat().st_size:,} байт)')
    print(f'Отчёт: {report_path}')
    print(f'Checkpoint: {checkpoint_path}')
    if failures:
        print('ВНИМАНИЕ: часть областей не удалось получить. Они НЕ отмечены завершёнными и будут повторены при следующем запуске.')
    elif len(completed_batches) == len(batches):
        print('Все внешние области обработаны. Россия обслуживается локальным PBF, если он подключён.')


if __name__ == '__main__':
    main()
