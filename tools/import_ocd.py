#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
import_ocd.py — добавляет в каталог O-Maps карты OCAD (*.ocd) с готовой картинкой.

Что делает
----------
Для каждого файла .ocd (один файл или все .ocd в папке):
1. Ищет рядом картинку с тем же именем: .gif, .png, .jpg, .jpeg, .webp,
   .tif, .tiff, .bmp (регистр не важен). Картинку делаете вы сами экспортом
   из OCAD или OpenOrienteering Mapper. Нет картинки — файл пропускается.
2. Определяет координаты углов картинки. Привязка карты к местности берётся
   из OCD (строка параметров 1039: масштаб, точка, угол, сетка). Нет привязки
   (в OCAD не включены «реальные координаты» или сетка локальная) — файл
   пропускается. Место картинки на карте:
   - по world-файлу рядом с картинкой (лучший способ): имя картинки с
     расширением .pgw/.jgw/.gfw/.tfw/.bpw/.wld или .pngw/.jpgw/... — в OCAD и
     Mapper при экспорте картинки отметьте «world file»;
   - без world-файла — по габариту всех объектов карты в OCD, если пропорции
     картинки с ним совпадают (до 1 %); иначе файл пропускается. Так бывает
     верно, если картинка экспортирована «вся карта» без полей. В отчёте такие
     карты помечены «по габариту» — проверьте их на сайте.
3. Кладёт полноразмерную картинку в original_maps/<папка>/<имя>_omaps.<расширение>.
   Без --format картинка только копируется под новым именем, расширение то же
   (лучше gif, png, jpg или webp: tif и bmp браузер не покажет). С --format webp
   (quality 75, method 6 — как jpg2webp.py) или --format gif — преобразуется.
   С --with-ocad рядом кладётся и сам OCD: <имя>_omaps.ocd, а link становится
   массивом [картинка, ocd] — как у других карт с OCD.
4. Делает превью до --preview пикселей по длинной стороне:
   maps/<папка>/<имя>.webp.
5. Добавляет запись в js/maps-<папка>.js: name, year (или date), url, link,
   bounds, region, author, owner, type, info. Запись встаёт после последней
   карты того же региона (или в конец массива).

<папка> по умолчанию — из имени js-файла: maps-other.js -> other. Можно
задать --dir other/portugal (тогда и картинки, и url — в этой подпапке).

Название и год
--------------
Из имени файла .ocd: «Ковров Гридино 2026.ocd» -> name 'Ковров Гридино',
year 2026; дата в имени (2026-07-17, 2026_07_17, 17.07.2026) -> date
'2026-07-17'. Подчёркивания в названии становятся пробелами. Для одного файла
можно задать --name, --year или --date. Имя файлов картинок — латиницей из
названия: kovrov_gridino_2026.webp; задаётся --slug (для одного файла).

Регион
------
--region KEY (ключ из regions в js/utils.js). Без него регион определяется по
центру карты через OpenStreetMap Nominatim (обратное геокодирование, нужен
интернет, не чаще запроса в секунду): субъект РФ (код ISO 3166-2, таблица
RU_REGIONS), страна (COUNTRY_REGIONS) или город со своим ключом
(CITY_REGIONS: Геленджик, Новороссийск). Не вышло (нет сети, ключа нет в
таблицах) или задан --no-geocode — регион ближайшей карты того же js-файла,
если она не дальше 300 км. Сам регион подбирается, только если в js-файле
регион указан хотя бы у половины карт (как в maps-other.js); в региональных
каталогах (maps-moscow.js и т. п.) — только с --region.

Повторный запуск ничего не меняет: карта, чей url уже есть в js-файле,
пропускается; готовые картинки не перезаписываются (кроме --force).
js-файл без изменений не перезаписывается, кодировка и переводы строк
сохраняются, перед записью — node --check. Ключи author, owner и region
проверяются по js/authors.js, js/owners.js и js/utils.js.

Нужны: python -m pip install Pillow pyproj

Ключи:
  PATH             файл .ocd или папка с ними (можно несколько).
  -r, --recursive  искать .ocd и во вложенных папках.
  --root DIR       корень сайта (по умолчанию — каталог над tools).
  --js FILE        js-файл каталога (по умолчанию maps-other.js; имя или путь).
  --dir SUB        папка картинок в maps/ и original_maps/ (по умолчанию из --js).
  --name NAME      название карты (только для одного файла).
  --year Y         год (только для одного файла).
  --date D         дата YYYY-MM-DD вместо года (только для одного файла).
  --slug S         латинское имя файлов без года (только для одного файла).
  --author A       автор(ы) карты: ключ из authors.js; несколько — через запятую.
  --owner O        владелец: ключ из owners.js.
  --region R       регион: ключ из regions (js/utils.js).
  --type T         типы через запятую: CITY,SPRINT,PARK,ROGAINE,...
  --info TEXT      поле info.
  --format F       преобразовать полноразмерную картинку: webp или gif
                   (без ключа — копируется как есть).
  --with-ocad      положить рядом с картинкой и OCD-файл (link — массив).
  --no-geocode     не спрашивать регион у Nominatim (только ближайшая карта).
  --check          только список: какие OCD привязаны, а какие нет (и есть ли
                   картинка и world-файл). Ничего не меняет, js не нужен.
  --preview N      длинная сторона превью, пикселей (по умолчанию 1200).
  --force          перезаписать уже готовые картинки.
  -n, --dry-run    ничего не записывать, только показать.
  -v, --verbose    подробнее: привязка, углы, размеры.
  --out [FILE]     дублировать отчёт в файл (без имени — import_ocd_out.txt).
  -h, --help       справка.

Пока идёт работа, в консоли одной строкой показывается прогресс (как в
fill_ogps.py); строки прогресса нет, если вывод перенаправлен в файл.

Примеры (из корня репозитория):
  python tools/import_ocd.py D:/maps/kovrov_2026.ocd --author TKMKV_K --owner GRN_V -n
  python tools/import_ocd.py D:/maps -r --check
  python tools/import_ocd.py D:/maps/altai --author PSTVTV --owner SFSO_ALTAI --region ALTAI
  python tools/import_ocd.py D:/maps/porto --dir other/portugal --format gif --type CITY,SPRINT
  python tools/import_ocd.py D:/maps/kovrov_2026.ocd --with-ocad --region VLADIMIR
"""

import argparse
import datetime as dt
import math
import os
import re
import shutil
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
sys.dont_write_bytecode = True
import fill_ogps as OG          # noqa: E402  прогресс, Tee
import fill_bulletins as FB     # noqa: E402  разбор js-файлов, запись, node --check
import ocd_file as OF           # noqa: E402  чтение OCD и привязка

IMAGE_EXT = ['.gif', '.png', '.jpg', '.jpeg', '.webp', '.tif', '.tiff', '.bmp']
WORLD_EXT = {'.gif': ['.gfw'], '.png': ['.pgw'], '.jpg': ['.jgw'], '.jpeg': ['.jgw'],
             '.webp': ['.wpw'], '.tif': ['.tfw'], '.tiff': ['.tfw'], '.bmp': ['.bpw']}
NEAR_REGION_KM = 300
NOMINATIM = 'https://nominatim.openstreetmap.org/reverse?format=jsonv2&zoom=10&lat=%.6f&lon=%.6f'
USER_AGENT = 'Mozilla/5.0 (o-maps.spb.ru import_ocd)'

# Субъект РФ (ISO 3166-2, поле ISO3166-2-lvl4 ответа Nominatim) -> ключ regions (js/utils.js)
RU_REGIONS = {
    'RU-AL': 'ALTAI', 'RU-ALT': 'ALTAYSKI_KRAI', 'RU-AMU': 'AMUR', 'RU-ARK': 'ARKHANGELSK',
    'RU-BA': 'BASH', 'RU-BEL': 'BELGOROD', 'RU-BU': 'BURYATIA', 'RU-NGR': 'NOVGOROD',
    'RU-VLA': 'VLADIMIR', 'RU-VGG': 'VOLGOGRAD', 'RU-VLG': 'VOLOGDA', 'RU-VOR': 'VORONEZH',
    'RU-DA': 'DAGESTAN', 'RU-ZAB': 'ZABAIKALSKY', 'RU-IRK': 'IRKUTSK', 'RU-KB': 'KABARDA',
    'RU-KGD': 'KLNNGRD', 'RU-KLU': 'KLGA', 'RU-KC': 'KRCHCHRK', 'RU-KAM': 'KAMCHATKA',
    'RU-KR': 'KARELIA', 'RU-KEM': 'KEMEROVO', 'RU-KIR': 'KIROV', 'RU-KO': 'KOMI',
    'RU-KOS': 'KOSTROMA', 'RU-KDA': 'KRASNODAR', 'RU-KYA': 'KRASNOYARSK', 'RU-KGN': 'KURGAN',
    'RU-KRS': 'KURSK', 'RU-MAG': 'MAGADAN', 'RU-MO': 'MORDOVIA', 'RU-MOW': 'MSK',
    'RU-MOS': 'MSK', 'RU-MUR': 'MURMANSK', 'RU-NEN': 'NENETS', 'RU-NIZ': 'N_NOVGOROD',
    'RU-NVS': 'NSK', 'RU-ORE': 'ORENBURG', 'RU-ORL': 'ORLOV', 'RU-PER': 'PERM',
    'RU-PRI': 'PRIMORSKY', 'RU-PSK': 'PSKOV', 'RU-TY': 'TUVA', 'RU-ROS': 'ROSTOV',
    'RU-RYA': 'RYAZAN', 'RU-SPE': 'SPB', 'RU-LEN': 'SPB', 'RU-SAM': 'SAMARA',
    'RU-SAK': 'SAKHALIN', 'RU-SAR': 'SARATOV', 'RU-SVE': 'EKB', 'RU-STA': 'STAVROPOL',
    'RU-TAM': 'TAMBOV', 'RU-TA': 'TATARSTAN', 'RU-TVE': 'TVER', 'RU-TUL': 'TULA',
    'RU-TOM': 'TOMSK', 'RU-TYU': 'TYUMEN', 'RU-UD': 'UDMURTIA', 'RU-KHA': 'KHABAROVSK',
    'RU-KK': 'KHAKASSIA', 'RU-KHM': 'KHMAO', 'RU-CHE': 'CHELYABINSK', 'RU-CU': 'CHUVASHIA',
    'RU-YAN': 'YAMAL', 'RU-YAR': 'YAROSLAVL', 'RU-IVA': 'IVANOVO', 'RU-ME': 'MARI_EL',
    'RU-OMS': 'OMSK', 'RU-PNZ': 'PENZA', 'RU-SMO': 'SMOLENSK', 'RU-ULY': 'ULYANOVSK',
    'RU-SA': 'SAKHA',
}
# Города со своим ключом (внутри субъекта)
CITY_REGIONS = {'Геленджик': 'GLNDZHK', 'Новороссийск': 'NVRSYSK'}
# Страна (country_code Nominatim) -> ключ
COUNTRY_REGIONS = {
    'at': 'AUSTRIA', 'by': 'BELARUS', 'bg': 'BULGARIA', 'ba': 'BOSNIA', 'ge': 'GEORGIA',
    'es': 'ESP', 'kz': 'KAZAKHSTAN', 'cn': 'CHINA', 'lv': 'LATVIA', 'lt': 'LIETUVA',
    'md': 'MOLDOVA', 'nz': 'NZ', 'no': 'NORWAY', 'pt': 'PORTUGAL', 'rs': 'SERBIA',
    'ua': 'UKRAINE', 'fi': 'FINLAND', 'fr': 'FRA', 'cz': 'CZECH', 'ch': 'SWITZERLAND',
    'ee': 'ESTONIA', 'me': 'MONTENEGRO',
}
WEBP_MAX = 16383                # предел размера WebP по стороне
ASPECT_TOL = 0.01

TRANSLIT = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя',
                    ['a', 'b', 'v', 'g', 'd', 'e', 'e', 'zh', 'z', 'i', 'y', 'k', 'l', 'm', 'n',
                     'o', 'p', 'r', 's', 't', 'u', 'f', 'h', 'ts', 'ch', 'sh', 'sch', '', 'y', '',
                     'e', 'yu', 'ya']))


# ---------------------------------------------------------------- имена

def translit(s):
    s = ''.join(TRANSLIT.get(c, c) for c in s.lower())
    s = re.sub(r'[^a-z0-9]+', '_', s)
    return s.strip('_')


DATE_RES = [
    (re.compile(r'(?<!\d)((?:19|20)\d\d)[-_.](\d\d)[-_.](\d\d)(?!\d)'), lambda m: (m[1], m[2], m[3])),
    (re.compile(r'(?<!\d)(\d\d)[-_.](\d\d)[-_.]((?:19|20)\d\d)(?!\d)'), lambda m: (m[3], m[2], m[1])),
]
YEAR_RE = re.compile(r'(?<!\d)((?:19|20)\d\d)(?!\d)')


def name_from_file(path):
    """-> (название, год или None, дата 'YYYY-MM-DD' или None)."""
    stem = os.path.splitext(os.path.basename(path))[0]
    date = year = None
    for rx, parts in DATE_RES:
        m = rx.search(stem)
        if m:
            y, mo, d = parts(m)
            try:
                dt.date(int(y), int(mo), int(d))
            except ValueError:
                continue
            date, year = '%s-%s-%s' % (y, mo, d), int(y)
            stem = stem[:m.start()] + ' ' + stem[m.end():]
            break
    if date is None:
        m = YEAR_RE.search(stem)
        if m:
            year = int(m[1])
            stem = stem[:m.start()] + ' ' + stem[m.end():]
    name = re.sub(r'[\s_]+', ' ', stem).strip(' -,.')
    return name, year, date


# ---------------------------------------------------------------- картинка и world-файл

def find_image(ocd_path):
    d, stem = os.path.split(ocd_path)
    stem = os.path.splitext(stem)[0]
    try:
        names = os.listdir(d or '.')
    except OSError:
        return None
    by_lower = {n.lower(): n for n in names}
    for ext in IMAGE_EXT:
        n = by_lower.get((stem + ext).lower())
        if n:
            return os.path.join(d, n)
    return None


def find_world(img_path):
    d, fn = os.path.split(img_path)
    stem, ext = os.path.splitext(fn)
    by_lower = {n.lower(): n for n in os.listdir(d or '.')}
    cands = [stem + e for e in WORLD_EXT.get(ext.lower(), [])] + [fn + 'w', stem + ext + 'w', stem + '.wld']
    for c in cands:
        n = by_lower.get(c.lower())
        if n:
            return os.path.join(d, n)
    return None


def read_world(path):
    """World-файл: 6 чисел A, D, B, E, C, F. X = A*col + B*row + C; Y = D*col + E*row + F
    (col, row — центр пикселя)."""
    with open(path, encoding='utf-8', errors='replace') as f:
        vals = [float(x.replace(',', '.')) for x in f.read().split()[:6]]
    if len(vals) != 6:
        raise ValueError('в world-файле не 6 чисел')
    return vals


def world_corners(world, w, h):
    """Углы картинки (ЛВ, ПВ, ЛН) в координатах сетки по world-файлу."""
    a, d, b, e, c, f = world

    def at(col, row):
        return a * col + b * row + c, d * col + e * row + f
    return at(-0.5, -0.5), at(w - 0.5, -0.5), at(-0.5, h - 0.5)


# ---------------------------------------------------------------- js-файл каталога

def load_keys(path, var):
    """Ключи верхнего уровня объекта `let|const var = {...}`."""
    try:
        text = FB.read_js(path)[0]
    except OSError:
        return None
    m = re.search(r'(?:let|const|var)\s+%s\s*=\s*\{' % var, text)
    if not m:
        return None
    keys, depth, i = set(), 1, m.end()
    for mm in re.finditer(r"[{}]|^\s{4}([A-Za-z_]\w*)\s*:", text[i:], re.M):
        tok = mm.group(0)
        if tok == '{':
            depth += 1
        elif tok == '}':
            depth -= 1
            if depth == 0:
                break
        elif depth == 1:
            keys.add(mm.group(1))
    return keys


def parse_catalog(text):
    """Записи js-файла: [dict(start, end, url, region, center)]."""
    recs = []
    for s, e in FB.find_records(text):
        rec = {'start': s, 'end': e, 'url': None, 'region': None, 'center': None}
        for f in FB.parse_fields(text, s, e):
            raw = text[f['vstart']:f['vend']]
            if f['key'] == 'url':
                rec['url'] = FB.single_string(raw)
            elif f['key'] == 'region':
                rec['region'] = FB.single_string(raw)
            elif f['key'] == 'bounds':
                nums = [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?', raw)]
                if len(nums) >= 2:
                    lats, lngs = nums[0::2], nums[1::2]
                    rec['center'] = (sum(lats) / len(lats), sum(lngs) / len(lngs))
        recs.append(rec)
    return recs


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(min(1, math.sqrt(h)))


_last_query = [0.0]


def geocode_region(lat, lng):
    """Регион по координатам через OpenStreetMap Nominatim (обратное геокодирование).
    -> (ключ или None, описание места). Не чаще запроса в секунду (правила Nominatim)."""
    import json
    import ssl
    import time
    import urllib.request
    wait = 1.1 - (time.time() - _last_query[0])
    if wait > 0:
        time.sleep(wait)
    _last_query[0] = time.time()
    req = urllib.request.Request(NOMINATIM % (lat, lng),
                                 headers={'User-Agent': USER_AGENT, 'Accept-Language': 'ru'})
    try:
        with urllib.request.urlopen(req, timeout=20, context=ssl.create_default_context()) as r:
            data = json.loads(r.read().decode('utf-8'))
    except (OSError, ValueError) as e:
        return None, 'Nominatim недоступен: %s' % e
    a = data.get('address') or {}
    place = ', '.join(x for x in (a.get('city') or a.get('town') or a.get('village') or a.get('county'),
                                  a.get('state'), a.get('country')) if x)
    for k in ('city', 'town'):
        if a.get(k) in CITY_REGIONS:
            return CITY_REGIONS[a[k]], place
    cc = (a.get('country_code') or '').lower()
    if cc == 'ru':
        iso = a.get('ISO3166-2-lvl4') or a.get('ISO3166-2-lvl3') or ''
        return RU_REGIONS.get(iso), place + (' [%s]' % iso if iso else '')
    return COUNTRY_REGIONS.get(cc), place


def nearest_region(recs, center):
    best = None
    for r in recs:
        if r['region'] and r['center']:
            d = km(r['center'], center)
            if best is None or d < best[0]:
                best = (d, r['region'])
    if best and best[0] <= NEAR_REGION_KM:
        return best[1], best[0]
    return None, None


def js_value(v):
    if isinstance(v, list):
        return '[' + ','.join(FB.js_quote(x) for x in v) + ']'
    if isinstance(v, (int, float)):
        return str(v)
    return FB.js_quote(v)


def record_text(fields, indent='    '):
    lines = []
    for k, v in fields:
        if k == 'bounds':
            v = '[' + ', '.join('[%.7f, %.7f]' % p for p in v) + ']'
        else:
            v = js_value(v)
        lines.append('%s    %s: %s' % (indent, k, v))
    return indent + '{\n' + ',\n'.join(lines) + '\n' + indent + '}'


def insertion_point(text, recs, region):
    """(позиция, текст-префикс, текст-суффикс) для новой записи."""
    same = [r for r in recs if region and r['region'] == region]
    if same:
        pos = same[-1]['end'] + 1                    # после '}'
        return pos, ',\n', ''
    if recs:
        pos = recs[-1]['end'] + 1
        return pos, ',\n', ''
    m = re.search(r'=\s*\[', text)
    return m.end(), '\n', ''


# ---------------------------------------------------------------- обработка карты

def to_mode(img, fmt):
    if fmt == 'gif':
        if img.mode != 'P':
            img = img.convert('RGB').quantize(colors=256, method=2, dither=0)
        return img
    if img.mode not in ('RGB', 'RGBA'):
        img = img.convert('RGBA' if 'A' in img.getbands() or img.mode == 'P' else 'RGB')
    return img


def save_image(img, path, fmt):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if fmt == 'gif':
        img.save(path, 'GIF', optimize=False)
    else:
        img.save(path, 'WEBP', quality=75, method=6)


class Job:
    pass


def plan(path, args, single, cat, root, sub):
    """Подготовить карту: -> Job или строка-причина пропуска."""
    j = Job()
    j.ocd = path
    j.img = find_image(path)
    if not j.img:
        return 'нет картинки с тем же именем'
    try:
        ocd = OF.OcdFile(path)
    except (OSError, OF.OcdError) as e:
        return 'OCD не прочитан: %s' % e
    g = ocd.georef()
    if g is None or not g.real:
        return 'нет привязки к местности'
    if not g.epsg:
        if 1000 <= g.grid < 2000:
            return 'локальная сетка OCAD (%d) — нет привязки к местности' % g.grid
        return 'неизвестная сетка OCAD %d — нет в таблице ocd_file.GRIDS' % g.grid
    j.georef = g
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    try:
        with Image.open(j.img) as im:
            j.size = im.size
    except OSError as e:
        return 'картинка не открылась: %s' % e
    w, h = j.size
    world = find_world(j.img)
    if world:
        try:
            gc = world_corners(read_world(world), w, h)
        except (OSError, ValueError) as e:
            return 'world-файл %s не прочитан: %s' % (os.path.basename(world), e)
        j.how = 'world-файл'
    else:
        try:
            b = ocd.bounds()
        except OF.OcdError as e:
            return '%s; положите рядом world-файл' % e
        if not b:
            return 'нет world-файла, а в OCD нет объектов'
        bw, bh = b[2] - b[0], b[3] - b[1]
        if not bw or not bh or abs((w / h) / (bw / bh) - 1) > ASPECT_TOL:
            return ('нет world-файла, а пропорции картинки (%d x %d) не совпадают с габаритом '
                    'карты (%.1f x %.1f мм)' % (w, h, bw / 100, bh / 100))
        gc = [g.paper_to_grid(b[0], b[3]), g.paper_to_grid(b[2], b[3]), g.paper_to_grid(b[0], b[1])]
        j.how = 'по габариту'
    try:
        j.bounds = [g.grid_to_latlng(e, n) for e, n in gc]
    except Exception as e:          # pyproj: неизвестный EPSG и т. п.
        return 'координаты не пересчитаны: %s' % e
    for lat, lng in j.bounds:
        if not (-90 <= lat <= 90 and -180 <= lng <= 180):
            return 'координаты вне Земли — проверьте привязку'
    # название, год
    name, year, date = name_from_file(path)
    if single:
        name = args.name or name
        if args.date:
            date, year = args.date, int(args.date[:4])
        elif args.year:
            year, date = args.year, None
    if not name:
        return 'не понятно название (задайте --name)'
    if not year:
        return 'не найден год в имени файла (задайте --year или --date)'
    slug = (args.slug if single and args.slug else translit(name)) or 'map'
    slug += '_' + (date.replace('-', '_') if date else str(year))
    j.name, j.year, j.date, j.slug = name, year, date, slug
    fmt = args.format or os.path.splitext(j.img)[1].lower().lstrip('.')
    j.full_rel = 'original_maps/%s/%s_omaps.%s' % (sub, slug, fmt)
    j.ocd_rel = 'original_maps/%s/%s_omaps.ocd' % (sub, slug) if args.with_ocad else None
    j.prev_rel = 'maps/%s/%s.webp' % (sub, slug)
    j.full = os.path.join(root, *j.full_rel.split('/'))
    j.prev = os.path.join(root, *j.prev_rel.split('/'))
    j.url, j.link = './' + j.prev_rel, './' + j.full_rel
    if j.ocd_rel:
        j.ocd_dst = os.path.join(root, *j.ocd_rel.split('/'))
        j.link = [j.link, './' + j.ocd_rel]
    if j.url in cat['urls']:
        return 'уже есть в %s (%s)' % (cat['name'], j.url)
    return j


def make_images(j, args):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    notes = []
    with Image.open(j.img) as im:
        im.load()
        full = im
        if not args.format:
            if args.force or not os.path.exists(j.full):
                if not args.dry_run:
                    os.makedirs(os.path.dirname(j.full), exist_ok=True)
                    shutil.copyfile(j.img, j.full)
            else:
                notes.append('полноразмерная уже есть')
        elif args.format == 'webp' and max(full.size) > WEBP_MAX:
            k = WEBP_MAX / max(full.size)
            full = full.resize((int(full.width * k), int(full.height * k)), Image.LANCZOS)
            notes.append('уменьшена до %d x %d (предел WebP)' % full.size)
        if args.format:
            if args.force or not os.path.exists(j.full):
                if not args.dry_run:
                    save_image(to_mode(full, args.format), j.full, args.format)
            else:
                notes.append('полноразмерная уже есть')
        if args.force or not os.path.exists(j.prev):
            pv = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
            k = min(1.0, args.preview / float(max(pv.size)))
            if k < 1:
                pv = pv.resize((max(1, round(pv.width * k)), max(1, round(pv.height * k))), Image.LANCZOS)
            j.prev_size = pv.size
            if not args.dry_run:
                save_image(pv, j.prev, 'webp')
        else:
            notes.append('превью уже есть')
    if j.ocd_rel:
        if args.force or not os.path.exists(j.ocd_dst):
            if not args.dry_run:
                shutil.copyfile(j.ocd, j.ocd_dst)
        else:
            notes.append('ocd уже есть')
    return notes


def record_fields(j, args):
    f = [('name', j.name)]
    f.append(('date', j.date) if j.date else ('year', j.year))
    f += [('url', j.url), ('link', j.link)]
    if args.info:
        f.append(('info', args.info))
    f.append(('bounds', j.bounds))
    if args.types:
        f.append(('type', args.types))
    if args.authors:
        f.append(('author', args.authors if len(args.authors) > 1 else args.authors[0]))
    if args.owner:
        f.append(('owner', args.owner))
    if j.region:
        f.append(('region', j.region))
    return f


# ---------------------------------------------------------------- main

def georef_status(path):
    """-> (привязана ли, коротко о привязке)."""
    try:
        ocd = OF.OcdFile(path)
    except (OSError, OF.OcdError) as e:
        return False, 'не читается: %s' % e
    ver = 'OCAD %d' % ocd.version
    g = ocd.georef()
    if g is None:
        return False, '%s, нет привязки%s' % (ver, ' (OCAD 8 и старше)' if ocd.version < 9 else '')
    if not g.real:
        return False, '%s, нет привязки (r0)' % ver
    if not g.epsg:
        if 1000 <= g.grid < 2000:
            return False, '%s, локальная сетка' % ver
        return False, '%s, неизвестная сетка %d' % (ver, g.grid)
    return True, '%s, EPSG:%d, 1:%g' % (ver, g.epsg, g.scale)


def check_list(files):
    """--check: одна строка на файл, сначала привязанные."""
    if not files:
        print('Нет файлов .ocd.')
        return 0
    rows = []
    for f in files:
        ok, info = georef_status(f)
        img = find_image(f)
        if img:
            pic = os.path.splitext(img)[1].lower().lstrip('.') + (' + world' if find_world(img) else ', без world')
        else:
            pic = 'нет картинки'
        rows.append((not ok, f, ok, info, pic))
    rows.sort(key=lambda r: (r[0], r[1].lower()))
    w = max(len(os.path.basename(r[1])) for r in rows)
    n_ok = sum(1 for r in rows if r[2])
    print('Привязаны: %d из %d' % (n_ok, len(rows)))
    for _s, f, ok, info, pic in rows:
        print('%s %-*s  %s; %s' % ('+' if ok else '-', w, os.path.basename(f), info, pic))
    return 0


def collect(paths, recursive):
    out = []
    for p in paths:
        if os.path.isdir(p):
            if recursive:
                for d, _dirs, files in os.walk(p):
                    out += [os.path.join(d, f) for f in sorted(files) if f.lower().endswith('.ocd')]
            else:
                out += [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.lower().endswith('.ocd')]
        elif os.path.isfile(p):
            out.append(p)
        else:
            print('!! нет такого файла или папки: %s' % p)
    seen, res = set(), []
    for p in out:
        k = os.path.normcase(os.path.abspath(p))
        if k not in seen:
            seen.add(k)
            res.append(p)
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                 add_help=False)
    ap.add_argument('paths', nargs='*', metavar='PATH')
    ap.add_argument('-r', '--recursive', action='store_true')
    ap.add_argument('--root', default=os.path.dirname(TOOLS))
    ap.add_argument('--js', default='maps-other.js')
    ap.add_argument('--dir')
    ap.add_argument('--name')
    ap.add_argument('--year', type=int)
    ap.add_argument('--date')
    ap.add_argument('--slug')
    ap.add_argument('--author')
    ap.add_argument('--owner')
    ap.add_argument('--region')
    ap.add_argument('--type')
    ap.add_argument('--info')
    ap.add_argument('--format', choices=['webp', 'gif'])
    ap.add_argument('--with-ocad', action='store_true')
    ap.add_argument('--no-geocode', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--preview', type=int, default=1200)
    ap.add_argument('--force', action='store_true')
    ap.add_argument('-n', '--dry-run', action='store_true')
    ap.add_argument('-v', '--verbose', action='store_true')
    ap.add_argument('--out', nargs='?', const='import_ocd_out.txt')
    ap.add_argument('-h', '--help', action='store_true')
    args = ap.parse_args()
    if args.help or not args.paths:
        print(__doc__)
        return 0
    if args.out:
        sys.stdout = OG.Tee(sys.stdout, args.out)
    try:
        import PIL      # noqa: F401
        import pyproj   # noqa: F401
    except ImportError as e:
        print('!! нет модуля %s: python -m pip install Pillow pyproj' % e.name)
        return 1

    if args.check:
        return check_list(collect(args.paths, args.recursive))

    root = os.path.abspath(args.root)
    js_path = args.js if os.path.dirname(args.js) else os.path.join(root, 'js', args.js)
    if not os.path.isfile(js_path):
        print('!! нет js-файла %s' % js_path)
        return 1
    js_name = os.path.basename(js_path)
    m = re.match(r'maps-(.+)\.js$', js_name)
    sub = (args.dir or (m.group(1) if m else '')).strip('/\\').replace('\\', '/')
    if not sub:
        print('!! не понятна папка картинок — задайте --dir')
        return 1
    if args.date and not re.fullmatch(r'\d{4}-\d\d-\d\d', args.date):
        print('!! --date нужен в виде YYYY-MM-DD')
        return 1

    # проверка ключей
    args.authors = [a.strip() for a in (args.author or '').split(',') if a.strip()]
    args.types = [t.strip().upper() for t in (args.type or '').split(',') if t.strip()]
    errs = []
    checks = [('authors.js', 'authors', args.authors, 'автор'),
              ('owners.js', 'owners', [args.owner] if args.owner else [], 'владелец'),
              ('utils.js', 'regions', [args.region] if args.region else [], 'регион')]
    for fn, var, vals, what in checks:
        if not vals:
            continue
        keys = load_keys(os.path.join(root, 'js', fn), var)
        if keys is None:
            print('(не удалось прочитать %s — %s не проверяется)' % (fn, what))
            continue
        errs += ['%s %s — нет в js/%s' % (what, v, fn) for v in vals if v not in keys]
    if errs:
        print('!! ' + '\n!! '.join(errs))
        return 1

    files = collect(args.paths, args.recursive)
    if not files:
        print('Нет файлов .ocd.')
        return 0
    single = len(files) == 1
    if not single and (args.name or args.year or args.date or args.slug):
        print('(--name, --year, --date, --slug действуют только для одного файла — не используются)')

    text, enc, eol = FB.read_js(js_path)
    recs = parse_catalog(text)
    cat = {'name': js_name, 'urls': {r['url'] for r in recs if r['url']}}
    # регион подбирается сам, только если в каталоге он есть хотя бы у половины карт
    auto_region = sum(1 for r in recs if r['region']) * 2 >= max(1, len(recs))
    region_keys = load_keys(os.path.join(root, 'js', 'utils.js'), 'regions') or set()

    print('%s: %d файл(ов) .ocd; каталог %s, картинки maps/%s и original_maps/%s%s'
          % ('Проверка' if args.dry_run else 'Импорт', len(files), js_name, sub, sub,
             ' (-n: ничего не записывается)' if args.dry_run else ''))
    prog = OG.Progress(len(files))
    done, skipped, edits = [], [], []
    for i, path in enumerate(files):
        prog.update(i, os.path.basename(path))
        j = plan(path, args, single, cat, root, sub)
        if isinstance(j, str):
            skipped.append((path, j))
            continue
        j.region, j.region_src = args.region, ('--region' if args.region else None)
        if not args.region and auto_region:
            c = (sum(p[0] for p in j.bounds[1:]) / 2, sum(p[1] for p in j.bounds[1:]) / 2)
            if not args.no_geocode:
                j.region, place = geocode_region(*c)
                j.region_src = 'по координатам: %s' % place
                if j.region and region_keys and j.region not in region_keys:
                    j.region_src += ' (ключа %s нет в utils.js)' % j.region
                    j.region = None
            if not j.region:
                reg, d = nearest_region(recs, c)
                if reg:
                    j.region = reg
                    j.region_src = ('%s; ' % j.region_src if not args.no_geocode else '') + \
                        'по ближайшей карте, %.0f км' % d
        try:
            j.notes = make_images(j, args)
        except OSError as e:
            skipped.append((path, 'картинка не сохранена: %s' % e))
            continue
        cat['urls'].add(j.url)
        rec = record_text(record_fields(j, args))
        pos, pre, post = insertion_point(text, recs, j.region)
        edits.append((pos, len(edits), pre + rec + post))
        j.rec = rec
        done.append(j)
    prog.update(len(files))

    # отчёт
    for j in done:
        print('\n+ %s -> %s' % (os.path.basename(j.ocd), j.url))
        print('  картинка %s (%d x %d), место: %s' % (os.path.basename(j.img), j.size[0], j.size[1], j.how))
        if j.region or auto_region or args.region:
            print('  регион: %s (%s)' % (j.region or '—', j.region_src or 'не найден'))
        if j.notes:
            print('  ' + '; '.join(j.notes))
        if args.verbose:
            print('  привязка: %s' % j.georef.describe())
            print('  полноразмерная: %s' % j.full_rel)
            print(j.rec)
    if skipped:
        print('\nПропущены (%d):' % len(skipped))
        for p, why in skipped:
            print('  - %s: %s' % (os.path.basename(p), why))

    # запись js
    if edits:
        new = text
        # вставки в одно место идут в порядке файлов: позднюю вставляем первой
        for pos, _k, ins in sorted(edits, key=lambda e: (e[0], e[1]), reverse=True):
            new = new[:pos] + ins + new[pos:]
        err = FB.node_check(new, eol, enc)
        if err:
            print('\n!! %s: node --check не прошёл, файл не записан:\n%s' % (js_name, err))
            return 1
        if not args.dry_run:
            FB.write_js(js_path, new, enc, eol)
    if edits:
        tail = '%s %s.' % ('Будет изменён' if args.dry_run else 'Изменён', js_name)
    else:
        tail = '%s не меняется.' % js_name
    print('\nИтого: добавлено %d, пропущено %d. %s' % (len(done), len(skipped), tail))
    return 0


if __name__ == '__main__':
    sys.exit(main())
