#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a static OSM POI dataset around O-Maps ski GPX tracks.

Usage:
  python tools/build_ski_poi.py --tracks-js js/tracks-ski.js --index-js js/tracks-index.js

Only Python standard library is required. The script queries public Overpass
instances, so the first build can take time. It writes data/ski-poi.geojson,
data/ski-poi-report.json and a resumable data/ski-poi-checkpoint.json relative
to the selected output directory. Use --refresh to ignore the checkpoint.
"""

import argparse
import hashlib
import json
import math
import os
import re
import sys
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


def fetch_overpass(query, timeout):
    payload = urllib.parse.urlencode({'data': query}).encode('utf-8')
    last_error = None
    for endpoint in ENDPOINTS:
        for attempt in range(2):
            request = urllib.request.Request(endpoint, data=payload, headers={
                'User-Agent': USER_AGENT,
                'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            })
            started = time.time()
            try:
                with urllib.request.urlopen(request, timeout=timeout) as response:
                    raw = response.read()
                data = json.loads(raw.decode('utf-8'))
                if not isinstance(data.get('elements'), list):
                    raise RuntimeError('Overpass вернул неожиданный JSON')
                return data
            except Exception as exc:
                last_error = exc
                print(f'  {endpoint}: ошибка {exc} ({time.time()-started:.1f} c)', file=sys.stderr)
                time.sleep(2 + attempt * 3)
    raise RuntimeError(f'Все Overpass-серверы недоступны: {last_error}')


def element_coords(element):
    if element.get('type') == 'node' and 'lat' in element and 'lon' in element:
        return element['lon'], element['lat']
    center = element.get('center') or {}
    if 'lat' in center and 'lon' in center:
        return center['lon'], center['lat']
    return None


def category(tags):
    if tags.get('shop') == 'ski':
        return 'ski_shop'
    if tags.get('sport') in ('cross_country_skiing', 'nordic_skiing'):
        return 'cross_country_skiing'
    if tags.get('leisure') == 'sports_centre' and re.search(r'ski|nordic', tags.get('sport', ''), re.I):
        return 'ski_centre'
    if tags.get('club') == 'sport':
        return 'ski_club'
    return 'ski_related'


CHECKPOINT_VERSION = 1


def utc_now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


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
    """Fingerprint the exact Overpass queries, not just input filenames."""
    queries = [make_query(batch) for batch in batches]
    payload = json.dumps(
        {'checkpoint_version': CHECKPOINT_VERSION, 'queries': queries},
        ensure_ascii=False, sort_keys=True, separators=(',', ':')
    ).encode('utf-8')
    return hashlib.sha256(payload).hexdigest()


def empty_checkpoint(fingerprint, total_batches):
    return {
        'version': CHECKPOINT_VERSION,
        'fingerprint': fingerprint,
        'created_at_utc': utc_now(),
        'updated_at_utc': utc_now(),
        'total_batches': total_batches,
        'completed_batches': [],
        'failed_batches': {},
        'features': {},
    }


def load_checkpoint(path, fingerprint, total_batches, refresh=False):
    """Load a compatible checkpoint, or start a clean collection."""
    if refresh or not path.is_file():
        if refresh and path.is_file():
            print('Полный перезапуск: существующий checkpoint будет заменён.')
        return empty_checkpoint(fingerprint, total_batches), False

    try:
        saved = json.loads(path.read_text(encoding='utf-8'))
        if saved.get('version') != CHECKPOINT_VERSION or saved.get('fingerprint') != fingerprint:
            print('Параметры областей изменились: старый checkpoint не подходит, начинаю новый сбор.')
            return empty_checkpoint(fingerprint, total_batches), False
        if not isinstance(saved.get('features'), dict):
            raise ValueError('неверный формат features')
        if not isinstance(saved.get('completed_batches'), list):
            raise ValueError('неверный формат completed_batches')
        if not isinstance(saved.get('failed_batches', {}), dict):
            raise ValueError('неверный формат failed_batches')

        completed = set()
        for number in saved['completed_batches']:
            try:
                number = int(number)
            except (TypeError, ValueError):
                continue
            if 1 <= number <= total_batches:
                completed.add(number)

        checkpoint = {
            'version': CHECKPOINT_VERSION,
            'fingerprint': fingerprint,
            'created_at_utc': saved.get('created_at_utc') or utc_now(),
            'updated_at_utc': saved.get('updated_at_utc') or utc_now(),
            'total_batches': total_batches,
            'completed_batches': sorted(completed),
            'failed_batches': {
                str(number): value
                for number, value in saved.get('failed_batches', {}).items()
                if str(number).isdigit() and 1 <= int(number) <= total_batches
                and int(number) not in completed
            },
            'features': saved['features'],
        }
        resumed = bool(checkpoint['completed_batches'] or checkpoint['failed_batches'] or checkpoint['features'])
        return checkpoint, resumed
    except Exception as exc:
        print(f'Не удалось прочитать checkpoint ({exc}); начинаю новый сбор.', file=sys.stderr)
        return empty_checkpoint(fingerprint, total_batches), False


def save_checkpoint(path, checkpoint):
    checkpoint['updated_at_utc'] = utc_now()
    atomic_write_json(path, checkpoint, indent=2)


def sorted_features(features_by_id):
    return sorted(
        features_by_id.values(),
        key=lambda f: (f['properties']['category'], f['properties']['name'])
    )


def write_geojson(path, features_by_id):
    features = sorted_features(features_by_id)
    geojson = {'type': 'FeatureCollection', 'name': 'O-Maps ski POI', 'features': features}
    atomic_write_json(path, geojson, separators=(',', ':'))
    return features


def main():
    parser = argparse.ArgumentParser(description='Создание статической базы лыжных POI OSM')
    parser.add_argument('--tracks-js', type=Path, default=Path('js/tracks-ski.js'))
    parser.add_argument('--index-js', type=Path, default=Path('js/tracks-index.js'))
    parser.add_argument('--output-dir', type=Path, default=Path('.'))
    parser.add_argument('--buffer-km', type=float, default=5.0)
    parser.add_argument('--timeout', type=int, default=65)
    parser.add_argument('--delay', type=float, default=2.0, help='пауза между запросами, секунд')
    parser.add_argument(
        '--refresh', action='store_true',
        help='игнорировать checkpoint и заново запросить все области'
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
    boxes = merge_boxes(raw_boxes)
    batches = [boxes[i:i + 15] for i in range(0, len(boxes), 15)]
    print(f'GPX в tracks-ski.js: {total_paths}; с bounds: {len(matched)}; без bounds: {len(missing)}')
    print(f'Прочитано реальных GPX: {exact_gpx}; использовано прямоугольников по bounds: {len(matched)-exact_gpx}')
    print(f'Буфер: {args.buffer_km:g} км; областей после объединения: {len(boxes)}; запросов пакетами: {len(batches)}')

    args.output_dir.mkdir(parents=True, exist_ok=True)
    data_dir = args.output_dir / 'data'
    data_dir.mkdir(parents=True, exist_ok=True)
    geo_path = data_dir / 'ski-poi.geojson'
    checkpoint_path = data_dir / 'ski-poi-checkpoint.json'
    report_path = data_dir / 'ski-poi-report.json'

    fingerprint = make_fingerprint(batches)
    checkpoint, resumed = load_checkpoint(
        checkpoint_path, fingerprint, len(batches), refresh=args.refresh
    )
    features_by_id = checkpoint['features']
    completed_batches = set(checkpoint['completed_batches'])
    failed_batches = checkpoint['failed_batches']
    if resumed:
        print(
            f'Возобновление: уже завершено {len(completed_batches)} из {len(batches)} пакетов; '
            f'POI в checkpoint: {len(features_by_id)}'
        )
    else:
        print('Начинаю новый сбор POI.')
    save_checkpoint(checkpoint_path, checkpoint)

    skipped_batches = sum(1 for number in range(1, len(batches) + 1) if number in completed_batches)
    pending_batches = [
        (number, batch) for number, batch in enumerate(batches, 1)
        if number not in completed_batches
    ]
    attempted_batches = 0
    for position, (number, batch) in enumerate(pending_batches):
        print(f'[{number}/{len(batches)}] областей в запросе: {len(batch)}')
        attempted_batches += 1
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
                properties = {
                    'osm_type': osm_type,
                    'osm_id': osm_id,
                    'name': tags.get('name') or tags.get('name:ru') or '',
                    'category': category(tags),
                    'tags': tags,
                    'osm_url': f'https://www.openstreetmap.org/{osm_type}/{osm_id}',
                }
                features_by_id[key] = {
                    'type': 'Feature',
                    'id': key,
                    'geometry': {'type': 'Point', 'coordinates': coords},
                    'properties': properties,
                }
            completed_batches.add(number)
            failed_batches.pop(str(number), None)
            checkpoint['completed_batches'] = sorted(completed_batches)
            checkpoint['failed_batches'] = failed_batches
            checkpoint['features'] = features_by_id
            save_checkpoint(checkpoint_path, checkpoint)
            print(
                f'  найдено элементов: {len(data["elements"])}; '
                f'новых уникальных: {len(features_by_id)-count_before}; '
                f'всего: {len(features_by_id)}'
            )
        except Exception as exc:
            failed_batches[str(number)] = {'batch_number': number, 'areas': batch, 'error': str(exc)}
            checkpoint['completed_batches'] = sorted(completed_batches)
            checkpoint['failed_batches'] = failed_batches
            checkpoint['features'] = features_by_id
            save_checkpoint(checkpoint_path, checkpoint)
            print('  ОШИБКА:', exc, file=sys.stderr)

        if position < len(pending_batches) - 1 and args.delay > 0:
            time.sleep(args.delay)

    features = write_geojson(geo_path, features_by_id)
    counts = {}
    for feature in features:
        key = feature['properties']['category']
        counts[key] = counts.get(key, 0) + 1

    failures = [failed_batches[key] for key in sorted(failed_batches, key=lambda value: int(value))]
    report = {
        'generated_at_utc': utc_now(),
        'buffer_km': args.buffer_km,
        'tracks_in_js': total_paths,
        'tracks_with_bounds': len(matched),
        'tracks_without_bounds': missing,
        'merged_query_areas': len(boxes),
        'overpass_requests': len(batches),
        'completed_batches': len(completed_batches),
        'skipped_batches': skipped_batches,
        'attempted_batches_this_run': attempted_batches,
        'remaining_batches': len(batches) - len(completed_batches),
        'resumed_from_checkpoint': resumed,
        'checkpoint_file': str(checkpoint_path),
        'gpx_files_read': exact_gpx,
        'buffer_method': 'GPX point corridors where files exist; indexed bounding boxes otherwise',
        'poi_total': len(features),
        'poi_by_category': counts,
        'failed_areas': failures,
        'geojson_bytes': geo_path.stat().st_size,
    }
    atomic_write_json(report_path, report, indent=2)
    print('\nГОТОВО')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f'GeoJSON: {geo_path} ({geo_path.stat().st_size:,} байт)')
    print(f'Отчёт: {report_path}')
    print(f'Checkpoint: {checkpoint_path}')
    if failures:
        print('ВНИМАНИЕ: часть областей не удалось получить. Повторный запуск обработает только незавершённые пакеты.')
    elif len(completed_batches) == len(batches):
        print('Все области обработаны. Для полного повторного сбора используйте --refresh.')


if __name__ == '__main__':
    main()
