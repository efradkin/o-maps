#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ocd_file.py — чтение файлов OCAD (*.ocd) без OCAD. Модуль для import_ocd.py.

Что умеет
---------
- заголовок файла (версия OCAD);
- строки параметров (string index), в том числе 1039 — масштаб и привязку
  к местности: m (масштаб), x/y (восток/север точки 0,0 бумаги, метры),
  a (угол поворота сетки, градусы), r (1 — привязка включена),
  i (код сетки OCAD: страна * 1000 + зона);
- перевод кода сетки OCAD в EPSG (таблица GRIDS — из OpenOrienteering
  Mapper, ocd_georef_fields.cpp, плюс несколько кодов из ocad2geojson);
- перевод координат бумаги (0,01 мм) в координаты сетки (метры) и в
  широту/долготу WGS84 (нужен pyproj: python -m pip install pyproj);
- цвета, знаки и объекты (OCAD 9–2018) и габарит видимых объектов bounds():
  по нему import_ocd.py ставит картинку, если рядом нет world-файла.

OCAD 8 и старше: привязка там хранится иначе, и такие файлы считаются
непривязанными — пересохраните их в новом формате (OCAD или Mapper).

Формат файла описан на сайте OCAD (wiki «OCAD 12 File Format» и
«OCAD 2018 File Format»); числа в файле — little-endian.
"""

import math
import struct

OCAD_MARK = 0x0CAD

# Код сетки OCAD -> EPSG. UTM WGS84 (2001..2060 — север, -2001..-2060 — юг)
# считается формулой в epsg_for_grid().
GRIDS = {
    3028: 31257, 3031: 31258, 3034: 31259, 3035: 31254, 3036: 31255, 3038: 31256, 4001: 31300,
    4002: 3447, 4003: 3812, 5000: 27700, 6001: 2391, 6002: 2392, 6003: 2393, 6004: 2394,
    6005: 3067, 6006: 3873, 6007: 3874, 6008: 3875, 6009: 3876, 6010: 3877, 6011: 3878,
    6012: 3879, 6013: 3880, 6014: 3881, 6015: 3882, 6016: 3883, 6017: 3884, 6018: 3885,
    6019: 3126, 6020: 3127, 6021: 3128, 6022: 3129, 6023: 3130, 6024: 3131, 6025: 3132,
    6026: 3133, 6027: 3134, 6028: 3135, 6029: 3136, 6030: 3137, 6031: 3138, 6032: 3387,
    7001: 27591, 7002: 27581, 7003: 27592, 7004: 27572, 7005: 27593, 7006: 27583, 7007: 27594,
    7008: 27584, 7009: 2154, 7010: 3942, 7011: 3943, 7012: 3944, 7013: 3945, 7014: 3946,
    7015: 3947, 7016: 3948, 7017: 3949, 7018: 3950, 8002: 31466, 8003: 31467, 8004: 31468,
    8005: 31469, 8006: 25831, 8007: 25832, 8008: 25833, 8013: 3068, 8014: 3068, 9001: 29902,
    9002: 29903, 9003: 2157, 11001: 30161, 11002: 30162, 11003: 30163, 11004: 30164, 11005: 30165,
    11006: 30166, 11007: 30167, 11008: 30168, 11009: 30169, 11010: 30170, 11011: 30171, 11012: 30172,
    11013: 30173, 11014: 30174, 11015: 30175, 11016: 30176, 11017: 30177, 11018: 30178, 11019: 30179,
    11020: 2443, 11021: 2444, 11022: 2445, 11023: 2446, 11024: 2447, 11025: 2448, 11026: 2449,
    11027: 2450, 11028: 2451, 11029: 2452, 11030: 2453, 11031: 2454, 11032: 2455, 11033: 2456,
    11034: 2457, 11035: 2458, 11036: 2459, 11037: 2460, 11039: 2461, 12001: 27391, 12002: 27392,
    12003: 27393, 12004: 27394, 12005: 27395, 12006: 27396, 12007: 27397, 12008: 27398, 12009: 23031,
    12010: 23032, 12011: 23033, 12012: 23034, 12013: 23035, 12014: 23036, 13001: 6124, 13002: 3006,
    13003: 3007, 13004: 3008, 13005: 3009, 13006: 3010, 13007: 3011, 13008: 3012, 13009: 3013,
    13010: 3014, 13011: 3015, 13012: 3016, 13013: 3017, 13014: 3018, 14001: 21781, 14002: 2056,
    15001: 3912, 15002: 3794, 16001: 4685, 16002: 4686, 16003: 23031, 16004: 23032, 16005: 23033,
    16006: 23034, 16007: 25832, 16008: 25833, 16009: 6707, 16010: 6708, 16011: 6875, 16012: 6876,
    17001: 2206, 17002: 2207, 17003: 2208, 17004: 2209, 17005: 2210, 17006: 2211, 17007: 2212,
    17008: 7006, 18001: 2046, 18002: 2047, 18003: 2048, 18004: 2049, 18005: 2050, 18006: 2051,
    18007: 2052, 18008: 2053, 18009: 2054, 18010: 2055, 19000: 2193, 20001: 28348, 20002: 28349,
    20003: 28350, 20004: 28351, 20005: 28352, 20006: 28353, 20007: 28354, 20008: 28355, 20009: 28356,
    20010: 28357, 20011: 28358, 20012: 3112, 20016: 7849, 20017: 7850, 20018: 7851, 20019: 7852,
    20020: 7853, 20021: 7854, 20022: 7855, 20023: 7856, 21001: 23032, 21002: 23033, 21003: 25832,
    21004: 25833, 24000: 4272, 26000: 3346, 27000: 3301, 28000: 3059, 29000: 2100, 30001: 23028,
    30002: 23029, 30003: 23030, 30004: 23030, 30005: 23031, 30006: 23031, 31007: 3765, 32000: 23033,
    33001: 2169, 33002: 23031, 34000: 29902, 35000: 2462, 36001: 25833, 36002: 25834, 37001: 25834,
    37002: 25835, 38004: 3057, 39000: 23033, 40000: 23032, 41001: 28991, 41002: 23031, 41003: 23032,
    41004: 28992, 42001: 27493, 42002: 23028, 44000: 23033, 46001: 5514, 46002: 28403, 47001: 5514,
    47002: 28403, 47003: 28404, 48001: 2180, 48002: 2176, 48003: 2177, 48004: 2178, 48005: 2179,
    49000: 23700, 50001: 26929, 50002: 26930, 50004: 26932, 50005: 26933, 50006: 26934, 50007: 26935,
    50008: 26936, 50009: 26937, 50010: 26938, 50011: 26939, 50012: 26940, 50013: 26948, 50014: 26949,
    50015: 26950, 50016: 26951, 50017: 26952, 50018: 26941, 50019: 26942, 50020: 26943, 50021: 26944,
    50022: 26945, 50023: 26946, 50024: 26953, 50025: 26954, 50026: 26955, 50027: 26956, 50028: 26957,
    50029: 26958, 50030: 26959, 50031: 26960, 50032: 26966, 50033: 26967, 50034: 26961, 50035: 26962,
    50036: 26963, 50037: 26964, 50038: 26965, 50039: 26968, 50040: 26969, 50041: 26970, 50042: 26971,
    50043: 26972, 50044: 26973, 50045: 26974, 50046: 26975, 50047: 26976, 50048: 26977, 50049: 26978,
    50050: 26979, 50051: 26980, 50052: 26981, 50053: 26982, 50054: 32199, 50055: 26983, 50056: 26984,
    50057: 26985, 50058: 26986, 50059: 26987, 50060: 26988, 50061: 26989, 50062: 26990, 50063: 26991,
    50064: 26992, 50065: 26993, 50066: 26994, 50067: 26995, 50068: 26996, 50069: 26997, 50070: 26998,
    50071: 32100, 50072: 32104, 50073: 32107, 50074: 32108, 50075: 32109, 50076: 32110, 50077: 32111,
    50078: 32112, 50079: 32113, 50080: 32114, 50081: 32115, 50082: 32116, 50083: 32117, 50084: 32118,
    50085: 32119, 50086: 32120, 50087: 32121, 50088: 32122, 50089: 32123, 50090: 32124, 50091: 32125,
    50092: 32126, 50093: 32127, 50094: 32128, 50095: 32129, 50096: 32130, 50097: 32133, 50098: 32134,
    50099: 32135, 50100: 32136, 50101: 32137, 50102: 32138, 50103: 32139, 50104: 32140, 50105: 32141,
    50106: 32142, 50107: 32143, 50108: 32144, 50109: 32145, 50110: 32146, 50111: 32147, 50112: 32148,
    50113: 32149, 50114: 32150, 50115: 32151, 50116: 32152, 50117: 32153, 50118: 32154, 50119: 32155,
    50120: 32156, 50121: 32157, 50122: 32158, 50123: 32161, 52004: 22521, 52005: 22522, 52006: 22523,
    52007: 22524, 52008: 22525, 52009: 5875, 52010: 5876, 52011: 5877, 52012: 5531, 52013: 5858,
    52014: 5533, 52015: 5534, 52016: 5535, 52017: 31978, 52018: 31979, 52019: 31980, 52020: 31981,
    52021: 31982, 52022: 31983, 52023: 31984, 52024: 31985, 53000: 2039, 54001: 3375, 54002: 3376,
    56000: 3857, 57000: 2041, 61000: 2326, 62001: 26901, 62002: 26902, 62004: 26903, 62005: 26904,
    62006: 26905, 62007: 26906, 62008: 26907, 62009: 26908, 62010: 26909, 62011: 26910, 62012: 26911,
    62013: 26912, 62014: 26913, 62015: 26914, 62016: 26915, 62017: 26916, 62018: 26917, 62019: 26918,
    62020: 26919, 62021: 26920, 62022: 26921, 62023: 26922, 62024: 26923, 63001: 25828, 63002: 25829,
    63003: 25830, 63004: 25831, 63005: 25832, 63006: 25833, 63007: 25834, 63008: 25835, 63009: 25836,
    63010: 25837, 63011: 25838, 64000: 3785, 65000: 3857, 66001: 102629, 66002: 102630, 66013: 2222,
    66014: 2223, 66015: 2224, 66016: 3433, 66017: 3434, 66018: 2225, 66019: 2226, 66020: 2227,
    66021: 2228, 66022: 2229, 66023: 2230, 66024: 2231, 66025: 2232, 66026: 2233, 66027: 2234,
    66028: 2235, 66029: 2236, 66030: 2237, 66031: 2238, 66032: 2239, 66033: 2240, 66036: 3759,
    66039: 2241, 66040: 2242, 66041: 2243, 66042: 3435, 66043: 3436, 66044: 2244, 66045: 2245,
    66046: 3417, 66047: 3418, 66048: 3419, 66049: 3420, 66050: 2246, 66051: 2247, 66052: 3451,
    66053: 3452, 66054: 3453, 66055: 26847, 66056: 26848, 66057: 2248, 66058: 2249, 66059: 2250,
    66060: 2251, 66061: 2252, 66062: 2253, 66063: 26849, 66064: 26850, 66065: 26851, 66066: 2254,
    66067: 2255, 66068: 102696, 66069: 102697, 66070: 102698, 66071: 2256, 66072: 26852, 66073: 3421,
    66074: 3422, 66075: 3423, 66076: 3437, 66077: 3424, 66078: 2257, 66079: 2258, 66080: 2259,
    66081: 2260, 66082: 2261, 66083: 2262, 66084: 2263, 66085: 2264, 66086: 2265, 66087: 2266,
    66088: 3734, 66089: 3735, 66090: 2267, 66091: 2268, 66092: 2269, 66093: 2270, 66094: 2271,
    66095: 2272, 66096: 3438, 66097: 2273, 66098: 3454, 66099: 3455, 66100: 2274, 66101: 2275,
    66102: 2276, 66103: 2277, 66104: 2278, 66105: 2279, 66106: 3560, 66107: 3566, 66108: 3567,
    66109: 102745, 66110: 2283, 66111: 2284, 66112: 2285, 66113: 2286, 66114: 26853, 66115: 26854,
    66116: 2287, 66117: 2288, 66118: 2289, 66119: 3736, 66120: 3737, 66121: 3738, 66122: 3739,
    66123: 102761, 68000: 21037, 69000: 2586, 70000: 2019,
}


class OcdError(Exception):
    pass


class OcdFile:
    """Файл OCAD: header, strings {тип: [строки]}, data (bytes)."""

    def __init__(self, path):
        with open(path, 'rb') as f:
            self.data = f.read()
        self.path = path
        b = self.data
        if len(b) < 60:
            raise OcdError('файл слишком мал для OCAD')
        mark, self.file_type, _st, self.version, self.subversion, self.subsub = \
            struct.unpack_from('<hBBhBB', b, 0)
        if mark != OCAD_MARK:
            raise OcdError('это не файл OCAD (нет метки 0x0CAD)')
        self.symbol_index, self.object_index = struct.unpack_from('<II', b, 8)
        self.string_index = struct.unpack_from('<I', b, 32)[0] if self.version >= 8 else 0
        self.strings = self._read_strings()
        self.warnings = []
        self._colors = self._symbols = self._objects = None

    # ------------------------------------------------------------ строки параметров

    def _read_strings(self):
        """{тип: [str, ...]} — строки параметров из всех блоков string index."""
        b, out, off, seen = self.data, {}, self.string_index, set()
        while off and off not in seen and off + 4 + 256 * 16 <= len(b):
            seen.add(off)
            nxt = struct.unpack_from('<i', b, off)[0]
            for i in range(256):
                pos, ln, rec_type, _obj = struct.unpack_from('<iiii', b, off + 4 + 16 * i)
                if rec_type <= 0 or pos <= 0 or pos >= len(b):
                    continue
                raw = b[pos:pos + max(ln, 0)].split(b'\0')[0]
                try:
                    s = raw.decode('utf-8')
                except UnicodeDecodeError:
                    s = raw.decode('cp1251', 'replace')   # старые файлы OCAD 8/9
                out.setdefault(rec_type, []).append(s)
            off = nxt
        return out

    def params(self, rec_type):
        """Первая строка типа rec_type как dict {код: значение}; '' — первое поле."""
        vals = self.strings.get(rec_type)
        if not vals:
            return None
        return parse_param_string(vals[0])

    # ------------------------------------------------------------ привязка

    def georef(self):
        """Georef или None, если в файле нет строки 1039."""
        p = self.params(1039)
        if p is None:
            return None
        return Georef(p)


    # ------------------------------------------------------------ цвета, знаки, объекты

    def check_version(self):
        if self.version < 9:
            raise OcdError('OCAD %d не поддерживается (нужен OCAD 9 и новее). '
                           'Откройте файл в OCAD или Mapper и сохраните в новом формате.' % self.version)

    @property
    def colors(self):
        """{номер цвета: Color}; Color.order — место в списке цветов (0 — верхний)."""
        if self._colors is None:
            self._colors = {}
            for i, s in enumerate(self.strings.get(9, [])):
                p = parse_param_string(s)
                try:
                    n = int(p.get('n'))
                except (TypeError, ValueError):
                    continue
                cmyk = [_num(p.get(k)) / 100.0 for k in 'cmyk']
                self._colors.setdefault(n, Color(n, p[''], cmyk, i))
        return self._colors

    @property
    def symbols(self):
        """{номер знака: Symbol}."""
        if self._symbols is None:
            self.check_version()
            self._symbols = {}
            b, off, seen = self.data, self.symbol_index, set()
            while off and off not in seen and off + 4 + 256 * 4 <= len(b):
                seen.add(off)
                nxt = struct.unpack_from('<i', b, off)[0]
                for pos in struct.unpack_from('<256i', b, off + 4):
                    if pos <= 0 or pos >= len(b):
                        continue
                    try:
                        s = read_symbol(b, pos, self.version)
                    except (struct.error, ValueError, IndexError) as e:
                        self.warnings.append('знак по адресу %d не прочитан: %s' % (pos, e))
                        continue
                    if s is not None:
                        self._symbols[s.number] = s
                off = nxt
        return self._symbols

    @property
    def objects(self):
        """Видимые объекты карты (status 1 — обычные; скрытые и удалённые пропускаются)."""
        if self._objects is None:
            self.check_version()
            self._objects = []
            b, off, seen = self.data, self.object_index, set()
            while off and off not in seen and off + 4 + 256 * 40 <= len(b):
                seen.add(off)
                nxt = struct.unpack_from('<i', b, off)[0]
                for i in range(256):
                    e = off + 4 + 40 * i
                    pos, size, sym, otype, _enc, status, view = struct.unpack_from('<IIiBBBB', b, e + 16)
                    if status != 1 or view != 0 or pos <= 0 or pos >= len(b):
                        continue
                    try:
                        o = read_object(b, pos, self.version)
                    except (struct.error, ValueError, IndexError) as ex:
                        self.warnings.append('объект по адресу %d не прочитан: %s' % (pos, ex))
                        continue
                    if o is not None:
                        self._objects.append(o)
                off = nxt
        return self._objects

    def bounds(self):
        """(xmin, ymin, xmax, ymax) всех видимых объектов в 0,01 мм или None."""
        xs, ys = [], []
        for o in self.objects:
            sym = self.symbols.get(o.sym)
            if sym is None or sym.hidden:
                continue
            for p in o.coords:
                xs.append(p.x)
                ys.append(p.y)
        if not xs:
            return None
        return min(xs), min(ys), max(xs), max(ys)


def parse_param_string(s):
    parts = s.split('\t')
    out = {'': parts[0]}
    for part in parts[1:]:
        if part:
            out.setdefault(part[0], part[1:])
    return out


def _num(s, default=0.0):
    try:
        return float(str(s).replace(',', '.'))
    except (TypeError, ValueError):
        return default


def epsg_for_grid(grid):
    """EPSG для кода сетки OCAD или None."""
    if 2001 <= grid <= 2060:
        return 32600 + grid - 2000          # WGS 84 / UTM, северное полушарие
    if -2060 <= grid <= -2001:
        return 32700 - grid - 2000          # WGS 84 / UTM, южное полушарие
    return GRIDS.get(grid)


class Georef:
    """Привязка карты к местности (строка 1039)."""

    def __init__(self, p):
        self.scale = _num(p.get('m'), 0) or 0
        self.easting = _num(p.get('x'))
        self.northing = _num(p.get('y'))
        self.angle = _num(p.get('a'))           # градусы
        self.real = _num(p.get('r')) == 1
        self.grid = int(_num(p.get('i'), 0))
        self.epsg = epsg_for_grid(self.grid) if self.real else None
        self._tr = None

    def describe(self):
        if not self.real:
            return 'без привязки (r0)'
        e = ('EPSG:%d' % self.epsg) if self.epsg else 'неизвестная сетка'
        return 'сетка %d -> %s, масштаб 1:%g, угол %.2f°' % (self.grid, e, self.scale, self.angle)

    def paper_to_grid(self, x, y):
        """Бумага (0,01 мм, ось y вверх) -> метры сетки."""
        t = -math.radians(self.angle)
        rx = x * math.cos(t) - y * math.sin(t)
        ry = x * math.sin(t) + y * math.cos(t)
        k = self.scale / 100000.0
        return rx * k + self.easting, ry * k + self.northing

    def grid_to_latlng(self, e, n, epsg=None):
        epsg = epsg or self.epsg
        if not epsg:
            raise OcdError('у карты нет известной системы координат')
        if self._tr is None or self._tr[0] != epsg:
            from pyproj import Transformer
            self._tr = (epsg, Transformer.from_crs(epsg, 4326, always_xy=True))
        lng, lat = self._tr[1].transform(e, n)
        return lat, lng

    def paper_to_latlng(self, x, y):
        return self.grid_to_latlng(*self.paper_to_grid(x, y))


# ---------------------------------------------------------------- цвета

class Color:
    def __init__(self, number, name, cmyk, order):
        self.number, self.name, self.cmyk, self.order = number, name, cmyk, order
        c, m, y, k = cmyk
        self.rgb = ((1 - c) * (1 - k), (1 - m) * (1 - k), (1 - y) * (1 - k))   # 0..1


# ---------------------------------------------------------------- координаты

class Pt:
    """Точка объекта: x, y в 0,01 мм и флаги OCAD."""
    __slots__ = ('x', 'y', 'fx', 'fy')

    def __init__(self, x, y, fx=0, fy=0):
        self.x, self.y, self.fx, self.fy = x, y, fx, fy

    @property
    def bezier1(self):          # первая управляющая точка кривой
        return bool(self.fx & 1)

    @property
    def bezier2(self):          # вторая управляющая точка кривой
        return bool(self.fx & 2)

    @property
    def no_left(self):          # нет левой линии (двойная линия)
        return bool(self.fx & 4)

    @property
    def corner(self):           # угловая точка
        return bool(self.fy & 1)

    @property
    def hole(self):             # первая точка дырки площади
        return bool(self.fy & 2)

    @property
    def no_right(self):
        return bool(self.fy & 4)

    @property
    def dash(self):
        return bool(self.fy & 8)


def read_points(b, pos, n):
    out = []
    for i in range(n):
        x, y = struct.unpack_from('<ii', b, pos + 8 * i)
        out.append(Pt(x >> 8, y >> 8, x & 0xFF, y & 0xFF))
    return out


# ---------------------------------------------------------------- знаки

POINT, LINE, AREA, TEXT, LINETEXT, RECT = 1, 2, 3, 4, 6, 7


class Element:
    """Элемент точечного знака: 1 линия, 2 площадь, 3 окружность, 4 точка."""

    def __init__(self, etype, flags, color, width, diameter, coords):
        self.type, self.flags, self.color = etype, flags, color
        self.width, self.diameter, self.coords = width, diameter, coords


def read_elements(b, pos, n_slots):
    """Элементы знака; размер данных — в 8-байтных ячейках. -> (список, конец)."""
    out, i = [], 0
    while i < n_slots:
        p = pos + 8 * i
        etype, flags, color, width, diam, ncoords = struct.unpack_from('<HHHhhH', b, p)
        if not 1 <= etype <= 4 or ncoords > 10000:
            break
        out.append(Element(etype, flags, color, width, diam, read_points(b, p + 16, ncoords)))
        i += 2 + ncoords
    return out, pos + 8 * n_slots


class Symbol:
    def __init__(self, number, stype, flags, status, desc):
        self.number, self.type, self.flags, self.status = number, stype, flags, status
        self.desc = desc
        self.hidden = bool(status & 2)
        self.rotatable = bool(flags & 1)

    @property
    def code(self):
        return '%d.%d' % (self.number // 1000, self.number % 1000)


def _pascal(b, pos, maxlen, enc='cp1251'):
    n = min(b[pos], maxlen)
    return b[pos + 1:pos + 1 + n].decode(enc, 'replace')


def read_symbol(b, pos, version):
    size, number, stype, flags, _sel, status = struct.unpack_from('<IIBBBB', b, pos)
    if version >= 11:
        desc = b[pos + 64:pos + 64 + 128].decode('utf-16-le', 'replace').split('\0')[0]
        p = pos + 800
    else:
        desc = _pascal(b, pos + 60, 31)
        p = pos + 572
    s = Symbol(number, stype, flags, status, desc)
    if stype == POINT:
        data_size = struct.unpack_from('<H', b, p)[0]
        s.elements, _ = read_elements(b, p + 4, data_size)
    elif stype == LINE:
        v = struct.unpack_from('<HHHhhhhhhhhhh' 'HHHHHhhhhhH' 'HH' 'HHH' 'HhH' 'HHHHH' 'BB', b, p)
        (s.line_color, s.line_width, s.line_style, s.dist_from_start, s.dist_from_end,
         s.main_length, s.end_length, s.main_gap, s.sec_gap, s.end_gap, s.min_sym,
         s.num_prim_sym, s.prim_sym_dist,
         s.dbl_mode, s.dbl_flags, s.dbl_color, s.dbl_left_color, s.dbl_right_color,
         s.dbl_width, s.dbl_left_width, s.dbl_right_width, s.dbl_length, s.dbl_gap, _bg,
         _r1, _r2, s.dec_mode, s.dec_last, _r3, s.fr_color, s.fr_width, s.fr_style,
         prim, sec, corner, start, end, _act, _r4) = v
        q = p + 76
        s.prim, q = read_elements(b, q, prim)
        s.sec, q = read_elements(b, q, sec)
        s.corner_syms, q = read_elements(b, q, corner)
        s.start_syms, q = read_elements(b, q, start)
        s.end_syms, q = read_elements(b, q, end)
    elif stype == AREA:
        (s.border_sym, s.fill_color, s.hatch_mode, s.hatch_color, s.hatch_width, s.hatch_dist,
         s.hatch_angle1, s.hatch_angle2, s.fill_on, s.border_on, s.struct_mode, s.struct_draw,
         s.struct_width, s.struct_height, s.struct_angle) = struct.unpack_from('<iHHHHHhhBBBBHHh', b, p)
        data_size = struct.unpack_from('<H', b, p + 28 + (4 if version >= 12 else 0) + 2)[0]
        s.elements, _ = read_elements(b, p + 28 + (4 if version >= 12 else 0) + 4, data_size)
    elif stype in (TEXT, LINETEXT):
        s.font = _pascal(b, p, 31, 'utf-8' if version >= 11 else 'cp1251')
        (s.font_color, s.font_size, s.weight, italic, _cs, s.char_space, s.word_space,
         s.alignment) = struct.unpack_from('<HHHBBHHH', b, p + 32)
        s.italic = bool(italic)
        if stype == TEXT:
            s.line_space, s.para_space = struct.unpack_from('<Hh', b, p + 46)
        else:
            s.line_space, s.para_space = 100, 0
    elif stype == RECT:
        s.line_color, s.line_width, s.corner_radius = struct.unpack_from('<HHH', b, p)
    else:
        return None
    return s


# ---------------------------------------------------------------- объекты

class Obj:
    def __init__(self, sym, otype, angle, coords, text=''):
        self.sym, self.type, self.angle, self.coords, self.text = sym, otype, angle, coords, text


def _decode_text(raw):
    """Текст объекта: в OCAD 10+ — UTF-16; в старых файлах бывает 8-битный."""
    if len(raw) >= 2 and (raw[1] == 0 or raw[1] == 4):
        s = raw.decode('utf-16-le', 'replace')
    else:
        s = raw.decode('cp1251', 'replace')
    return s.split('\0')[0].replace('\r', '')


def read_object(b, pos, version):
    if version >= 12:
        sym, otype, _c, ang = struct.unpack_from('<iBBh', b, pos)
        nitem, ntext = struct.unpack_from('<IH', b, pos + 44)
        p = pos + 56
    else:
        sym, otype, _c, ang, nitem, ntext = struct.unpack_from('<iBBhIH', b, pos)
        p = pos + 40
    if nitem > 5000000:
        raise ValueError('слишком много точек')
    coords = read_points(b, p, nitem)
    text = ''
    if ntext:
        text = _decode_text(b[p + 8 * nitem:p + 8 * nitem + 8 * ntext])
    return Obj(sym, otype, ang / 10.0, coords, text)
