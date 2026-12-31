#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
convert_results.py — переводит протоколы сплитов и результатов записей календаря
в единый формат JSON для анализа на сайте: data/results/<год>/<id записи>.json.

Откуда берутся файлы
--------------------
Из локального хранилища tools/sync_results.py: external/results/records.json — по
id записи её файлы в секциях split и res (ссылки из полей split и res, копия
reskeep, таблицы O-Time, дни трансляции orgeo, ручные файлы из external/results/manual).
Сеть не нужна. Сначала запускается sync_results.py, потом этот скрипт.

Старты
------
Единица данных — старт: соревновательный день или забег (пролог и финал в один
день — два старта). Секция split и секция res записи — списки стартов, у каждого
дата (date) и, если в день стартов несколько, название (race). Это годится для
всех видов многодневок в календаре: одна запись на все дни; запись на каждый
день; общая запись и записи дней (поле parent у записей дней).

Что конвертируется автоматически
--------------------------------
Секция split и секция res — каждая отдельно. Дата старта для ссылки: день orgeo
(из records.json); у однодневной записи — её дата; дата в имени файла
(250118_split.htm; должна входить в даты записи); единственная дата заголовка
протокола из index.json в днях записи.
  * на старт ровно одна ссылка — она конвертируется;
  * на одну дату больше одной ссылки (предварительные и окончательные, разные
    сервисы, пролог и финал) — этот старт автоматически не делается: нужен
    ручной режим. Остальные старты записи делаются. Протоколы из разных файлов
    никогда не сливаются;
  * дни orgeo — разные старты, даже в одну дату (race: «день N»);
  * несколько ссылок на старт, и ровно одна из них — файл, скачанный вручную
    (external/results/manual): берётся он, в обеих секциях (решение Triton 19.12.2026);
  * страницы онлайн-сервисов (вид online: orgeo.ru/live, t.me …) не в счёт, а в res —
    и страницы, где протокола нет (видео, фото), если рядом есть протокол;
  * сплиты, несколько ссылок на дату (решения Triton 18.12.2026):
    - файлы, формат которых не разбирается (XLS, DOC, ZIP…, PDF не из SportOrg), не в счёт;
    - с o-site.spb.ru ровно один файл (остальные — reskeep, orgeo…) — берётся он;
    - все файлы с одного сайта (не orgeo) — разные забеги одного дня (дети,
      лабиринт…), race — имя файла; если у двух из них больше половины участников
      общие (варианты одного протокола) — вручную;
  * несколько файлов на старт с совершенно одинаковым протоколом (те же группы,
    участники, времена, сплиты) — это один протокол: берётся один файл (прямой, а не
    из архива; o-site.spb.ru; первый), остальные пропускаются с предупреждением в
    логе. Пропущенные файлы записываются у старта в поле duplicates (local, sha256):
    пока оба файла не менялись, второй заново не разбирается. Касается обеих секций
    и файлов с разных сайтов; если протоколы различаются — как раньше (вручную);
  * результаты: два файла с одного сайта, «16156.pdf» и «16156k.pdf» (взрослые и
    дети, O-Time) — разные забеги, race — имя файла;
  * два протокола одной даты, в одном только мужские группы, в другом только женские
    (velo-m-sprint.pdf и velo-zh-sprint.pdf) — два забега, race «Мужчины» и «Женщины»
    (решение Triton 31.12.2026). Файлы не сливаются; число участников дня — сумма обоих.
    Пол — по названиям групп, а если в них его нет — по имени файла;
  * ссылок несколько, а у какой-то дату старта не узнать — вся секция вручную;
  * одна ссылка — это один файл: два адреса с одинаковой копией (o-site и
    reskeep) — одна ссылка; JSON и выгрузка одного дня orgeo — тоже одна
    (берётся JSON); архив с двумя протоколами внутри — две ссылки;
  * общая запись (на неё ссылается parent записей дней) не берёт файлы, которые
    есть у записей дней: иначе один протокол посчитался бы дважды. В отчёте —
    «файл есть у записи дня»; прежние старты из этих файлов и числа участников у
    общей записи убираются сами. Один файл у записей с пересекающимися датами без
    parent между ними — в отчёте, список «похоже, не хватает parent».
Секция res — только протоколы результатов (без отсечек на КП). Файл со сплитами
(orgeo со сплитами, страница SportOrg с данными забега) — только в секции split:
результаты из сплитов не делаются (решение Triton 19.12.2026; раскладывает
sync_results.py в records.json). Прежние автоматические старты res из такого файла
удаляются сразу, без --prune. starters/finishers — из split или res, где стартовало больше.

Повторный запуск ничего не меняет. Автоматический старт разбирается заново,
только если изменился файл (sha256) или версия его разборщика (PARSER_VERSIONS); JSON
перезаписывается, только если изменилось содержимое. Если разбор не удался,
прежний старт остаётся (в отчёте — «не разобран»); если у старта стало больше
одной ссылки — тоже. Старт, ссылки которого в записи больше нет, и JSON записи,
которой нет в records.json, удаляются только ключом --prune. Ручные старты
("manual": true) автоматический прогон не трогает никогда, --prune тоже;
автоматические старты в дату ручного не делаются.

Календарь: starters и finishers
-------------------------------
После прогона в записи календаря (calendar-*.js) пишутся:
  starters   — стартовало: все участники, кроме «не старт» (DNS) и «результата
               нет» (NR) без времени и без единой отметки (так обычно записана
               неявка); снятые, сошедшие, вне конкурса — стартовали;
  finishers  — с результатом: зачётным (status OK) или вне конкурса (NC) со временем;
               снятые, дисквалифицированные, сошедшие, превысившие КВ — не входят.
По каждому старту — из того протокола (split или res), где стартовало больше (при
равенстве — split): в официальные результаты попадают не все. Участник с тем же
номером в двух группах («Абсолют», основная + возрастная) считается один раз.
Один старт — число; несколько
— объект по стартам: {'2025-07-02': 212, '2025-07-03': 198}, в день несколько
стартов — {'2025-07-02 Пролог': 120, '2025-07-02 Финал': 60}, дата не известна —
ключ «?». Забеги одной даты складываются в одно число дня, если у каждой пары
общих участников меньше 10% (разные протоколы одного старта: чемпионат, первенство,
ветераны); пролог и финал остаются отдельно. Вручную — пометка «+» (сложить) или «=»
(взять наибольшее) в конце ручного старта (см. ниже). Поля с «// !» не меняются; без JSON поля не удаляются (их могли вписать
руками). Ключ --no-calendar — календарь не трогать.

Ручной режим
------------
  python3 tools/convert_results.py --id SPB_20250118_1 --split 250118_split.htm --res 250118_res.htm
  python3 tools/convert_results.py --id SPB_20250510_1 --res "250510_res_prolog@Пролог" \
                                   --res "250510_res_final@Финал"
ФАЙЛ в --split / --res — часть адреса или имени файла из ссылок этой записи в
records.json (ищется в обеих секциях; должна подходить ровно одна), или путь к
файлу на диске. Ключи можно повторять (несколько стартов). После «@» —
необязательные дата старта и его название; без даты она определяется, как в
автоматическом режиме. Ручной старт заменяет старт с той же датой и названием;
остальные старты секции остаются.
  «=» в конце — разные протоколы одного старта (версии, разные сервисы): разбираются все,
  а число участников дня — из того старта с «=», где стартовало больше ("max": true):
    --res "res_v1@2025-07-02 Предв=" --res "res_v2@2025-07-02 Оконч="
  «+» в конце — участников складывать с другими стартами этой даты, помеченными «+»
  (пометка запоминается: "sum": true; запуск без «+» её снимает):
    --res "161001_rezCH@2016-10-01 Чемпионат+" --res "161001_rezPERV@2016-10-01 Первенство+"
  -          убрать секцию:            --split -
  auto       убрать ручные старты секции и сделать её автоматически: --res auto
--split и --res — только вместе с одним --id (весь календарь так не меняется).
Ключи выполняются по порядку: «--res - --res Ф1@… --res Ф2@…» — секция заново из Ф1 и Ф2.
В отчёте (окно записи) эти команды копируются кнопками: «⧉ вручную» у файла, «⧉ авто»,
«⧉ убрать», «⧉ сложить» (+) и «⧉ максимум» (=) у секции — для файлов с галочкой (в обеих
секциях), без галочек — для всех файлов секции. «⧉ М и Ж» — два забега: у каждого файла
кнопки «М» и «Ж» (обычно уже нажаты по имени файла), в команду идут файлы с нажатой кнопкой.
Если записи нет в records.json (у неё нет ни одной ссылки), положите файл в
external/results/manual/<id>/ и запустите sync_results.py --offline.

Формат файла (версия 3)
-----------------------
  {
    "format": "o-maps-results", "version": 3,
    "event": "SPB_20171014_2",          id записи календаря
    "date": "2017-10-14", "endDate": …, "name": "…",   из календаря
    "split": [                          секция сплитов (может не быть) — список стартов
     {
      "date": "2017-10-14",             дата старта (нет поля — не известна)
      "race": "Пролог",                 название старта, если в день их несколько
      "manual": true,                   только у сделанных вручную
      "date_from": "имя файла",         откуда дата (orgeo | запись | имя файла | заголовок)
      "source": "http://…/171014_split.htm",   адрес (у ручных файлов без адреса нет)
      "local": "o-site.spb.ru/…",       путь от external/results (или от корня сайта)
      "keep_invalid": true,             запущено с --keep-invalid: файл не бракуется
      "sha256": "…",                    первые 16 знаков sha256 файла
      "parser": "winorient",            чем разобран (ключ PARSER_VERSIONS)
      "converter": 2,                   версия этого разборщика
      "software": "SFR",                программа, которая сделала протокол
      "title": "Кубок Белых Ночей. 1 этап …",   заголовок протокола
      "classes": [
        {
          "name": "МА",                   группа
          "controls": [31, 32, …],        коды КП по порядку, без финиша; у групп без
                                          заданного порядка (рогейн, выбор) — поля нет;
                                          если протокол кодов не даёт (старый WinOrient:
                                          только «13 КП») — [null, null, …] по числу КП
          "results": [
            {
              "name": "ПОПОВ АРТЕМ",      как в протоколе: «Фамилия Имя» — если протокол
                                          не даёт фамилию и имя раздельно;
              "last": "ПОПОВ", "first": "АРТЕМ",   если даёт — вместо name (name = «last first»).
                                          Имя для показа: name, а нет его — last + " " + first
              "year": 1990,               год рождения, если есть
              "team": "МВАА", "bib": "134", "rank": "КМС",   если есть
              "group": "М45",             возрастная группа, если дистанция общая (O-Time)
              "members": ["Калинин Олег М-36", …],   рогейн: состав команды как в протоколе
              "info": "1998 3ю 17 СЕСТРОРЕЦК",   текст колонок без заголовка, как в протоколе
                                          (текстовый SFR: что из этого коллектив — не известно)
              "status": "OK",             OK | MP (снят, ошибка отметки) | DNF | DNS | DSQ |
                                          OT (превышение контрольного времени) | NC (вне конкурса) |
                                          NR (результата нет, причина в протоколе не указана)
              "place": 1,                 место (нет — нет поля)
              "time": 2474,               результат, секунды (нет — нет поля)
              "splits": [134, 194, …],    накопленное время на каждом КП из controls,
                                          секунды; нет отметки — null (место в списке =
                                          КП); нет ни одной отметки — поля нет
              "punches": [[14, 43], …],   вместо splits у групп без заданного порядка:
                                          [код КП, накопленное время, с] в порядке взятия;
                                          код null — протокол его не даёт (у участника меньше
                                          отметок, чем КП, а какой КП пропущен, не указано)
              "points": 136, "penalty": 1,   рогейн/выбор: итог очков и штраф (сколько очков
                                          снято, положительное число), если есть
              "leg": 2, "team_time": 4253, "team_place": 1,   эстафета: этап, время команды после
                                          этапа, место команды; time — время этапа, place — null;
                                          отметки (punches) — от старта этапа
              "invalid": "…"              только если данные участника не сходятся (см. ниже)
            }, …
          ]
        }, …
      ]
     }, …
    ],
    "res": [ … ]                        секция результатов: то же, но без controls,
                                        splits и punches
  }
В файле по участнику в строке, без отступов. Пустые поля (null, "", []) не
пишутся: нет поля — значения нет. Строка без имени, без времени и без отметок
(пустой резервный номер) не пишется.

Перегоны и места на перегонах не хранятся — они вычисляются из накопленных
времён. Имена не сопоставляются между протоколами: это отдельная задача.

Проверка. У каждого участника число сплитов должно быть равно числу КП, а у
финишировавших (status OK) ещё: накопленные времена не убывают, последнее не
больше результата, места в группе не убывают с ростом результата (в группах
без заданного порядка КП и с очками места идут по очкам, поэтому этот признак
там не проверяется), время этапа эстафеты не больше времени команды. Участник,
у которого не сошлось, сохраняется как в протоколе, но с полем "invalid"
(причина) — анализ может его пропустить; случай попадает в отчёт. Ничего не
исправляется. Если у участников больше MAX_INVALID от всех структурные
несовпадения (число сплитов не равно числу КП, у финишировавшего нет результата,
колонки строки не совпадают с заголовком), протокол, скорее всего, прочитан
неверно: файл не пишется, причина в отчёте (не так — --keep-invalid). Отметок меньше, чем КП, без кодов
(какой КП пропущен, протокол не говорит) — свойство протокола, а не разбора:
такие участники только помечаются, отметки — в punches с кодом null.

Программы-источники. Разбираются HTML-протоколы SFR (таблицы и новый шаблон
с данными в скрипте), WinOrient (блоки <pre>), SportOrg (данные забега в странице)
таблицы программы результатов рогейна (WRC, ERC, ЧР), выгрузки отметок станций
в XLSX (orgeo.ru), JSON трансляций orgeo (полный протокол дня из sync_results.py; старый
ответ top_mans — не больше 16 в группе — не разбирается; мест в JSON нет, они считаются
по результату; дистанция группы — самая частая последовательность КП у финишировавших),
текстовые протоколы SFR-manager
(o-site 2007–2008; в HTML, TXT и RTF), протоколы SportOrg, сохранённые из браузера
в PDF (o-site 2024–2026; нужен pypdf 4 и новее — текст читается с расположением
колонок, у снятых пустые ячейки КП остаются null), официальные протоколы результатов
в PDF из Word и из Excel, официальные протоколы эстафет в PDF (o-site 2016; SportOrg через Word — Химки 2026), протоколы
«Новогодней эстафеты» и O-Time в PDF (2016–2018, 2023), таблицы результатов страниц O-Time
(reg.o-time.ru/race/N, складывает sync_results.py) и протоколы результатов SFR, напечатанные в PDF (только для
секции res, без сплитов; так же — текст WinOrient, напечатанный в PDF: kfso.ru 2026; сканы без текста не разбираются), файлы
.osv (формат импорта WinSplits), страницы ФСОР rufso.orgeo.ru/result/view/… и распечатки сплитов по участникам (блоки
«Старт … Финиш», любая программа). Остальные программы определяются (WinOrient, SportOrg, SI-Config,
OE2010, MeOS …) и попадают в отчёт как «не поддерживается» — со счётчиком
причин, чтобы было видно, что добавлять следующим.

Параметры
---------
  --root DIR        корень сайта (по умолчанию — над папкой tools)
  --store DIR       хранилище (по умолчанию <корень>/external/results)
  --out-dir DIR     куда писать JSON (по умолчанию <корень>/data/results)
  --id ID           только эта запись (можно повторять)
  --year YYYY       только записи этого года
  --major           только важные старты — как галочка «важные» календаря: major или
                    russialoppet у записи, или major: true у её старта в js/starts.js
  --local           только местные — как галочка «местные» calendar.html: region записи
                    равен REGION_KEY страницы или запись из файлов её LOCAL_EVENTS
                    (берётся из calendar.html). У записи дня (parent) — по общей записи.
                    --id, --year, --major, --local можно сочетать
  --split ФАЙЛ[@ДАТА НАЗВАНИЕ]   ручной режим (с одним --id): файл сплитов (можно повторять)
  --res ФАЙЛ[@ДАТА НАЗВАНИЕ]     ручной режим (с одним --id): файл результатов (можно повторять)
  --print ФАЙЛ      разобрать один файл и напечатать JSON (ничего не пишется);
                    --as split|res — какую секцию (по умолчанию split)
  --keep-invalid    не браковать файл, даже если у многих участников (больше MAX_INVALID,
                    половины) данные не сходятся с дистанцией: старты, где законно брать
                    не все КП, или много не прошедших дистанцию. Только с --id (и в ручном
                    режиме); старт запоминает это ("keep_invalid": true) — при повторном
                    разборе файла он тоже не бракуется
  --no-calendar     не писать starters / finishers в calendar-*.js
  --prune           удалить лишние JSON и старты (кроме ручных)
  -n, --dry-run     ничего не записывать
  --workers N       процессов для разбора файлов (по умолчанию — по числу ядер; 1 — без них)
  --report FILE     HTML-отчёт (по умолчанию data/results/convert-results-report.html);
                    пишется после каждого запуска, по всем записям: у записей, которых
                    не было в этом запуске, — состояние с прошлых запусков
                    (external/results/convert-status.json)
  -v, --verbose     печатать каждую запись
  -h, --help        эта справка

Отчёт — две вкладки.
«Календарь»: карта всех записей календаря по годам, клетка — запись, цвет — есть
сплиты / только результаты / не все старты / нужен ручной режим / не разобрано /
нет копии / нет ссылок. Фильтры: префикс id; «Старты» — записи стартов страницы starts-stat.html (её
EXCLUDED_STARTS и CALENDAR_SOURCES, без hidden из js/starts.js; записи дней
многодневки — по общей записи) или один старт; поиск; легенда скрывает категории.
Щелчок по клетке — окно с подробностями: по строке на старт — сделан
автоматически / вручную (программа, групп, стартовало, с результатом, откуда
дата), на старт больше одной ссылки, не разобран (причина), нет копии файла и т.п.
«Отчёт»: только последний запуск — параметры, сколько JSON записано, изменённые
файлы календаря, сводка (состояние секции — самое важное из её стартов), причины,
по которым не разобрано, «похоже, не хватает parent», таблица записей с фильтром.
Прогон: записи, у которых с прошлого запуска ничего не поменялось (строка records.json,
файлы ссылок, сам JSON, код convert_results.py и sync_results.py), пропускаются сразу
(external/results/convert-cache.json; --no-cache — разобрать все). Остальные: проверка
файлов (sha256), разбор изменившихся — в нескольких процессах,
запись JSON, затем starters / finishers (читаются только файлы календаря нужных
записей). Прогресс — в stderr, в конце — время выполнения.

Примеры (из корня сайта):
  python3 tools/convert_results.py -n
  python3 tools/convert_results.py --year 2018 -v
  python3 tools/convert_results.py --print external/results/o-site.spb.ru/_races/2018WN/171014_split.htm
"""

import argparse
import hashlib
import html
import io
import json
import os
import posixpath
import re
import sys
import urllib.parse
from collections import Counter, OrderedDict
from typing import Dict, List, Optional, Set, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sync_results as SR          # noqa: E402  тип файла по сигнатуре, кодировка

FORMAT, VERSION = 'o-maps-results', 3
# Версия разбора — у каждого разборщика своя (поле "converter" старта, рядом "parser"):
# поправили разбор WinOrient — поднимите 'winorient', и заново разберутся только старты
# из WinOrient. Правка общей части (проверка, вид JSON) — поднимите все.
PARSER_VERSIONS = OrderedDict([
    ('sfr', 4),             # SFR (HTML-таблицы, event centre)
    ('sfr-text', 2),        # SFR текстом (<pre>, старые протоколы)
    ('pre-results', 1),     # протокол результатов текстом в <pre> с заголовком колонок (o-site 2004; дни — <h1>)
    ('orgeo-html', 1),      # страница ФСОР rufso.orgeo.ru/result/view/… (HTML)
    ('winorient', 4),       # WinOrient (HTML, <pre>; 4 — эстафета: неполная команда без места; 3 — эстафета: этапы без времени, «п.п. 7.2.6»)
    ('sportorg', 3),        # SportOrg (3 — эстафеты)
    ('printout', 2),        # распечатки сплитов по участникам
    ('rogaine-table', 2),   # программа результатов рогейна
    ('osv', 2),             # OSV (WinSplits)
    ('stations-xlsx', 2),   # выгрузка станций (XLSX)
    ('orgeo', 3),           # JSON и CSV orgeo (3 — эстафеты)
    ('sportorg-pdf', 2),    # SportOrg, сохранённый из браузера в PDF (o-site; 2 — «Субъект РФ», «Контрольное время», комбинация)
    ('official-pdf', 4),    # официальный протокол результатов из Word в PDF (o-site; 2 — «Отставание», «Очки»; 3 — год бывает пуст; 4 — сотые)
    ('excel-pdf', 1),       # протокол результатов из Excel в PDF (o-site, студенческие игры)
    ('sfr-pdf', 4),         # протокол результатов SFR event centre, напечатанный в PDF (2 — o-site 2010, «Штраф»; 3 — эстафета; 4 — «Очки»)
    ('relay-pdf', 3),       # официальный протокол эстафеты в PDF (o-site 2016; 2 — o-site 2013 без года; 3 — 2022: «109.1» с ГР, личные группы в том же файле)
    ('winorient-pdf', 1),   # текст WinOrient, напечатанный из браузера в PDF (kfso.ru 2026; личный и эстафета)
    ('sportorg-relay-pdf', 1),  # эстафета SportOrg из шаблона Word в PDF (Химки 2026)
    ('marked-relay-pdf', 1),    # эстафета, маркированная трасса, из Word в PDF (Кыштым 2024)
    ('stage-relay-pdf', 1), # эстафета в PDF из Excel: строка — этап («Новогодняя эстафета», O-Time 2016–2018)
    ('excel-html', 1),      # протокол результатов WinOrient, сохранённый в HTML из Excel (O-Time 2019)
    ('otime-pdf', 1),       # протокол результатов O-Time в PDF (лыжи марк. трасса 2023, «Времягонки Штраф»)
    ('otime', 1),           # таблица результатов страницы O-Time (HTML от sync_results.ot_event)
    ('reskeep', 2),         # база Reskeep (HTML от sync_results.rk_event); 2 — колонки-перегоны «С→31»
    ('sportident', 4),      # sportident.online (2 — эстафеты с отметками, 3 — отметки без колонок КП, 4 — без повторов таблиц): все группы события (sync_results.py складывает в один HTML)
])
STATUS_VERSION = 4      # вид convert-status.json (3 — у ручных стартов есть файл, rows; 4 — и прочие файлы даты, alt)


def up_to_date(st: dict) -> bool:
    """Старт сделан текущей версией своего разборщика (иначе — разобрать заново)."""
    return st.get('parser') in PARSER_VERSIONS and st.get('converter') == PARSER_VERSIONS[st['parser']]
RES_MODE = False       # разбор для секции res: годятся и протоколы без колонок КП
MAX_INVALID = 0.5          # доля участников с «invalid», начиная с которой файл бракуется (--keep-invalid — не браковать)


# --------------------------------------------------------------------------- #
#  Чтение файлов                                                               #
# --------------------------------------------------------------------------- #

SO_RACE_RE = re.compile(r'\bvar\s+race\s*=\s*')      # данные забега SportOrg
PRINTOUT_MIN = 3        # блоков «Финиш» не меньше — распечатки, а не одна строчка


def sniff(data: bytes) -> str:
    """Тип содержимого по сигнатуре (как в sync_results.py): html, text, rtf, xlsx, pdf …"""
    return SR.sniff(data)


def decode_text(data: bytes) -> str:
    return SR.decode(data)


def _cell(v) -> str:
    import datetime
    if isinstance(v, datetime.time):
        return v.strftime('%H:%M:%S')
    if isinstance(v, datetime.timedelta):
        s = int(v.total_seconds())
        return f'{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}'
    if isinstance(v, datetime.datetime):
        return v.strftime('%H:%M:%S') if v.year < 1901 else v.strftime('%d.%m.%Y %H:%M:%S')
    return str(v)


def rtf_rows(data: bytes) -> Tuple[List[str], str]:
    """Простой разбор RTF: текст, \\par и \\row — новая строка, \\cell — разделитель ячеек."""
    raw = data.decode('latin-1')
    m = re.search(r'\\ansicpg(\d+)', raw)
    cp = 'cp' + (m.group(1) if m else '1251')
    out, stack, skip, uc = [], [], False, 1
    pending = bytearray()

    def flush():
        if pending:
            try:
                out.append(pending.decode(cp, 'replace'))
            except LookupError:
                out.append(pending.decode('cp1251', 'replace'))
            pending.clear()
    i, n = 0, len(raw)
    tok = re.compile(r"\\([a-z]{1,32})(-?\d{1,10})? ?|\\'([0-9a-f]{2})|\\([^a-z])|([{}])|([^\\{}]+)", re.I)
    while i < n:
        mt = tok.match(raw, i)
        if not mt:
            i += 1
            continue
        i = mt.end()
        word, arg, hexc, sym, brace, text = mt.groups()
        if brace == '{':
            stack.append(skip)
            continue
        if brace == '}':
            skip = stack.pop() if stack else False
            continue
        if skip:
            continue
        if hexc:
            pending.append(int(hexc, 16))
            continue
        flush()
        if text:
            out.append(text.replace('\r', '').replace('\n', ''))
        elif sym:
            if sym == '*':
                skip = True
            elif sym in '\\{}':
                out.append(sym)
            elif sym == '~':
                out.append(' ')
        elif word:
            w = word.lower()
            if w in ('fonttbl', 'colortbl', 'stylesheet', 'info', 'pict', 'object', 'header', 'footer',
                     'listtable', 'listoverridetable', 'rsidtbl', 'xmlnstbl', 'themedata', 'datastore'):
                skip = True
            elif w in ('par', 'row', 'line', 'sect', 'page'):
                out.append('\n')
            elif w == 'cell':
                out.append(' | ')
            elif w == 'tab':
                out.append(' ')
            elif w == 'uc':
                uc = int(arg or 1)
            elif w == 'u' and arg:
                v = int(arg)
                out.append(chr(v + 65536 if v < 0 else v))
                # пропускаем замену символа (uc знаков)
                for _ in range(uc):
                    mm = tok.match(raw, i)
                    if mm and (mm.group(3) or (mm.group(6) and len(mm.group(6)) == 1)):
                        i = mm.end()
                    elif mm and mm.group(6):
                        out.append(mm.group(6)[1:])
                        i = mm.end()
    flush()
    txt = ''.join(out)
    return txt.splitlines(), txt


class Unsupported(Exception):
    """Формат или программа пока не разбирается."""


class Invalid(Exception):
    """Протокол разобран, но данные не сходятся."""


# --------------------------------------------------------------------------- #
#  Время                                                                        #
# --------------------------------------------------------------------------- #

TIME_RE = re.compile(r'^(?:(\d{1,2}):)?(\d{1,4}):(\d{2})(?:[.,]\d+)?$')   # у 24-часового рогейна минут бывает 1000+


def seconds(s: str) -> Optional[int]:
    m = TIME_RE.match((s or '').strip())
    if not m:
        return None
    h, mi, se = int(m.group(1) or 0), int(m.group(2)), int(m.group(3))
    if se >= 60:
        return None
    return h * 3600 + mi * 60 + se


STATUS_WORDS = [
    (re.compile(r'сн[яе]т|disq|дискв|п\.?\s*п\.|mp\b|mispunch|не\s*отм', re.I), 'MP'),
    (re.compile(r'сошел|сошёл|dnf|не\s*финиш', re.I), 'DNF'),
    (re.compile(r'не\s*старт|н/?с\b|dns|неявк', re.I), 'DNS'),
    (re.compile(r'в/?к\b|вне\s*конк|nc\b', re.I), 'NC'),
    (re.compile(r'dsq', re.I), 'DSQ'),
]


def first_word(s: Optional[str]) -> str:
    w = (s or '').split()
    return w[0] if w else ''


def status_of(text: str) -> Optional[str]:
    t = re.sub(r'c(?=нят|ош|н/)', 'с', text or '')    # «cнят» с латинской c
    t = re.sub(r'(?i)не\.\s*старт', 'не старт', t)     # «не.старт» (Универсиада 2024)
    for rx, st in STATUS_WORDS:
        if rx.search(t):
            return st
    return None


# --------------------------------------------------------------------------- #
#  Программа-источник                                                           #
# --------------------------------------------------------------------------- #

SOFTWARE = [
    ('sportident.online', re.compile(r'<meta name="generator" content="sportident\.online">|'
                                     r'<title>\s*On-line результаты sportident\.online', re.I)),
    ('Reskeep', re.compile(r'<meta name="generator" content="reskeep\.ru">', re.I)),
    ('O-Time', re.compile(r'<meta name="generator" content="reg\.o-time\.ru">', re.I)),
    ('SFR', re.compile(r'SFR event centre|sportsystem\.ru', re.I)),
    ('WinOrient', re.compile(r'WinOrient', re.I)),
    ('SportOrg', re.compile(r'sportorg', re.I)),
    ('SI-Config', re.compile(r'SI-?Config', re.I)),
    ('OE', re.compile(r'\bOE20\d\d\b|OEvent|OE Software|SportSoftware', re.I)),
    ('MeOS', re.compile(r'\bMeOS\b', re.I)),
    ('Orgeo', re.compile(r'orgeo', re.I)),
    ('O-Time', re.compile(r'o-time', re.I)),
]


def software_of(text: str) -> str:
    """Программа по её отметке в файле, а без отметки — по разметке протокола:
    таблицы class='rezult' — SFR, блоки <pre> с заголовком «№п/п Фамилия» — WinOrient."""
    head = text[:200000]
    for name, rx in SOFTWARE:
        if rx.search(head):
            return name
    if re.search(r"<table[^>]*class\s*=\s*['\"]?rezult", text, re.I):
        return 'SFR'
    if re.search(r'промежуточные времена', text, re.I) and re.search(r'>\s*#\s*1\s*<', text):
        return 'SFR'
    m = next(pre_blocks(text), None)
    if m and re.search(r'№\s*п/п\s+Фамилия', pre_text(m.group(1))):
        return 'WinOrient'
    return ''


# --------------------------------------------------------------------------- #
#  SFR                                                                          #
# --------------------------------------------------------------------------- #

SFR_CTRL_RE = re.compile(r'^#\s*(\d+|F)\s*(?:\(\s*(\d+)?\s*\))?$', re.I)
SFR_MARKED_RE = re.compile(r'\d:\d{2}\s*\[\s*(?:Да|Нет)\s*\]', re.I)
SFR_FREE_CELL_RE = re.compile(r'(?<!\d)(\d{1,4}:\d{2}(?::\d{2})?)\s*\[\s*(\d+)\s*\]')


def cell_text(c: str) -> str:
    """Текст ячейки: строки (<br>) через \n, без тегов."""
    c = re.sub(r'<br\s*/?>', '\n', c, flags=re.I)
    c = html.unescape(re.sub(r'<[^>]+>', '', c)).replace('\xa0', ' ')
    return '\n'.join(' '.join(l.split()) for l in c.split('\n')).strip('\n')


def sfr_tables(text: str) -> List[Tuple[str, List[str], List[List[str]]]]:
    """Таблицы протокола SFR: [(группа, заголовок, строки)], ячейки — текстом.
    Два вида: старый — таблицы class='rezult' с якорем группы <a name> перед ними;
    новый — строка const db = "…" в скрипте: группы через «|||», строки через «||»,
    ячейки через «|»; первая строка группы — «название|подзаголовок», вторая — заголовок."""
    m = re.search(r'\bconst\s+db\s*=\s*"((?:[^"\\]|\\.)*)"', text, re.S)
    if m:
        db = js_string(m.group(1))
        out = []
        for g in db.split('|||'):
            parts = [p for p in g.split('||') if p.strip()]
            if len(parts) < 2:
                continue
            name = cell_text(parts[0].split('|')[0])
            head = [cell_text(h) for h in parts[1].split('|')]
            out.append((name, head, [[cell_text(c) for c in r.split('|')] for r in parts[2:]]))
        return out
    from bs4 import BeautifulSoup
    # <nobr> и <b> в ячейках SFR не закрываются: html.parser держит их открытыми, и на
    # больших протоколах разбор становится квадратичным (1,6 МБ — 20 с). Смысла в них нет
    # <br> как «<br/>»: иначе bs4 ведёт список закрытых пустых тегов, и разбор тоже квадратичный
    text = re.sub(r'<br\s*/?>', '<br/>', re.sub(r'</?(?:nobr|b)\s*>', '', text, flags=re.I), flags=re.I)
    soup = BeautifulSoup(text, 'html.parser')
    out = []
    tables = soup.find_all('table', class_='rezult')
    old = not tables
    if old:     # шаблон 2008 года: таблицы без класса, группа — заголовок <h2> перед таблицей
        tables = [t for t in soup.find_all('table')
                  if t.find('tr') and (any(re.match(r'#\s*\d', c.get_text(' ', strip=True))
                                           for c in t.find('tr').find_all(['td', 'th']))
                                       or RES_MODE and re.search(r'фамилия', t.find('tr').get_text(' ', strip=True),
                                                                 re.I))]
    for table in tables:
        # группа — якорь <a name> перед таблицей (если между ним и таблицей нет другой
        # таблицы — иначе он чужой), а нет такого — заголовок <h2> перед таблицей
        cname = ''
        anchor = None if old else table.find_previous('a', attrs={'name': True})
        if anchor is not None and anchor['name'] != 'uppoint':
            prev_t = table.find_previous('table')
            if prev_t is None or prev_t.find_next('a', attrs={'name': True}) is anchor \
                    or anchor in prev_t.find_all_next('a', attrs={'name': True}):
                cname = anchor['name']
        if not cname:
            h2 = table.find_previous('h2')
            if h2 is not None and not h2.find('a', href=True):
                cname = ' '.join(h2.get_text(' ', strip=True).split())
        rows = table.find_all('tr')
        if not rows:
            continue
        head = [c.get_text(' ', strip=True) for c in rows[0].find_all(['th', 'td'])]
        body = [[cell_text(str(c.decode_contents())) for c in tr.find_all('td')] for tr in rows[1:]]
        out.append((cname, head, body))
    return out


def js_string(body: str) -> str:
    """Строковый литерал JS; недопустимые для JSON последовательности (\\ перед буквой)
    — как в браузере: обратная косая черта отбрасывается."""
    try:
        return json.loads('"' + body + '"')
    except ValueError:
        return re.sub(r'\\(u[0-9a-fA-F]{4}|.)', lambda m: chr(int(m.group(1)[1:], 16)) if m.group(1)[0] == 'u'
                      and len(m.group(1)) == 5 else {'n': '\n', 't': '\t', 'r': '\r'}.get(m.group(1), m.group(1)), body)


def sfr_title(text: str) -> str:
    m = re.search(r'\bconst\s+eventName\s*=\s*"((?:[^"\\]|\\.)*)"', text)
    if m:
        return ' '.join(js_string(m.group(1)).split())
    m = re.search(r'<h[12][^>]*>(.*?)</h[12]>', text, re.S | re.I)
    return ' '.join(cell_text(m.group(1)).split()) if m else ''


def parse_sfr(text: str) -> Tuple[str, List[dict]]:
    """Протокол SFR со сплитами: колонки КП — «#N (код)», последняя «#F(…)» — финиш;
    в ячейке — накопленное время (место) и под ним перегон (место). Рогейн и выбор:
    колонки «#N» без кода, в ячейке — накопленное время [код КП] и перегон;
    порядок у каждого свой."""
    title = sfr_title(text)
    classes = []
    for cname, head, body in sfr_tables(text):
        ctrl_cols, controls, coded = [], [], set()
        for i, h in enumerate(head):
            m = SFR_CTRL_RE.match(h.split('\n')[0].strip())   # под кодом бывает длина перегона
            if not m or m.group(1).upper() == 'F':
                continue
            ctrl_cols.append(i)
            coded.add(bool(m.group(2)))
            controls.append(int(m.group(2)) if m.group(2) else None)
        if not ctrl_cols and not RES_MODE:
            continue                        # служебная таблица или группа без колонок КП
        # часть КП с кодом, часть без («#3 », в ячейке «2:15[87]»): дистанция с участком
        # выбора (порядок там свой у каждого) — хранится как отметки [код, время] в порядке
        # колонок: код из заголовка, а нет его — из ячейки
        mixed = len(coded) > 1
        free = coded == {False} or mixed
        # маркированная трасса (лыжи): «#1 #2 …» без кодов, в ячейке «2:34 [Да]» / «[Нет]» — верно ли
        # отмечено место КП (штраф — в колонке «Штраф»). Порядок общий, кодов нет: controls [null, …]
        if coded == {False} and any(SFR_MARKED_RE.search(raw[i]) for raw in body for i in ctrl_cols
                                    if i < len(raw)):
            free = False
        col = {}
        for i, h in enumerate(head):
            low = h.lower().strip(' _')
            for key, words in (('bib', ('номер', 'нагр', '№')), ('last', ('фамилия', 'участник', 'состав')),
                               ('first', ('имя',)), ('team', ('команда', 'коллектив', 'клуб', 'регион')),
                               ('year', ('г.р', 'год')), ('rank', ('разр', 'квал')),
                               ('time', ('результат',)), ('place', ('место', 'м-то')),
                               ('points', ('итог',)), ('penalty', ('штраф',))):
                if key in col or not any(low.startswith(w) for w in words):
                    continue
                if key == 'bib' and low.startswith('№') and ('п/п' in low or low == '№ п/п'):
                    continue                # № п/п — порядковый номер строки
                col[key] = i
        # голый «№» — номер строки, если есть колонка «Номер» или «Нагр.»
        if 'bib' in col and head[col['bib']].strip(' _') == '№':
            real = next((i for i, h in enumerate(head) if re.match(r'(номер|нагр)', h.lower().strip(' _'))), None)
            if real is not None:
                col['bib'] = real
        # результат в колонке «Время», очки — «Очки», «Баллы», «Сумма», если нет «Итог»
        for key, words in (('time', ('время',)), ('points', ('очки', 'баллы', 'сумма'))):
            if key not in col:
                for i, h in enumerate(head):
                    if h.lower().strip(' _.') in words:
                        col[key] = i
                        break
        # состав команды по колонкам «Участник-1», «Участник-2», …
        members = [i for i, h in enumerate(head) if re.match(r'участник\W*\d', h.lower().strip(' _'))]
        if 'time' not in col or 'last' not in col:
            raise Invalid(f'группа {cname}: нет колонок «Фамилия»/«Результат»: {head[:10]}')
        results = []
        for raw in body:
            if len(raw) < len(head) - 1:
                continue

            def get(key, sep=' '):
                i = col.get(key)
                if i is None or i >= len(raw):
                    return ''
                return sep.join(l for l in raw[i].split('\n') if l.strip())
            # строки ячейки имени: «ФАМИЛИЯ\nИМЯ» (по слову в строке) — один человек, строки
            # «Фамилия Имя» — команда (рогейн), через запятую
            name_lines = [l for l in (raw[col['last']].split('\n') if col['last'] < len(raw) else [])
                          if l.strip()]
            many = len(name_lines) > 1 and all(len(l.split()) > 1 for l in name_lines)
            last, first = get('last', ', ' if many else ' '), get('first')
            if len(members) > 1:
                last = ', '.join(x for x in (' '.join(raw[i].split()) for i in members if i < len(raw))
                                 if x and x != '-')
            r = OrderedDict()
            r['name'] = ' '.join(x for x in (last, first) if x)
            if 'first' in col:
                r['last'], r['first'] = last, first
            year = get('year')
            if re.fullmatch(r'\d{4}', year):
                r['year'] = int(year)
            elif re.fullmatch(r'\d{2}', year):
                r['year'] = int(year) + (1900 if int(year) > 30 else 2000)
            for k in ('team', 'bib', 'rank'):
                if get(k, ', '):
                    r[k] = get(k, ', ')
            t_raw = get('time')
            t = seconds(t_raw)
            st = status_of(t_raw) if t is None else None
            r['status'] = 'OK' if t is not None else (st or 'NR')
            if t is not None and status_of(get('place')) == 'NC':
                r['status'] = 'NC'
            p = get('place')
            r['place'] = int(p) if p.isdigit() else None
            r['time'] = t
            for k in ('points', 'penalty'):
                v = get(k)
                if re.fullmatch(r'-?\d+', v):
                    r[k] = int(v)
            if free:
                punches = []
                for i, code in zip(ctrl_cols, controls):
                    cell = raw[i] if i < len(raw) else ''
                    m = SFR_FREE_CELL_RE.search(cell)
                    if m:
                        punches.append([int(m.group(2)), seconds(m.group(1))])
                    elif code is not None:          # участок с заданным порядком
                        m = re.match(r'(\d{1,4}:\d{2}(?::\d{2})?)', cell.split('\n')[0])
                        if m:
                            punches.append([code, seconds(m.group(1))])
                r['punches'] = punches
            else:
                splits = []
                for i in ctrl_cols:
                    cell = raw[i] if i < len(raw) else ''
                    m = re.match(r'(\d{1,4}:\d{2}(?::\d{2})?)', cell.split('\n')[0])
                    splits.append(seconds(m.group(1)) if m else None)
                r['splits'] = splits
            results.append(r)
        classes.append(OrderedDict([('name', cname), ('controls', None if free else controls),
                                    ('results', results)]))
    if not classes:
        raise Unsupported('SFR: нет таблиц с результатами' if RES_MODE else
                          'SFR: нет таблиц с колонками КП (результаты без сплитов)')
    return title, classes


# --------------------------------------------------------------------------- #
#  WinOrient                                                                    #
# --------------------------------------------------------------------------- #

WO_CTRL_RE = re.compile(r'(\d+)\(\s*(\d+)\s*\)')
# ячейка сплита: время и одна-две скобки — (место) | (код) | (код)(место)
WO_CELL_RE = re.compile(r'(?<![\d:.,])(\d{1,4}:\d{2}(?::\d{2})?)((?:\(\s*\d*\s*\))+)')
WO_TIME_RE = re.compile(r'(?<![\d:.,(])(\d{1,4}:\d{2}(?::\d{2})?)(?![\d(])')
WO_GROUP_RE = re.compile(r'^\s*(.+?)\s*,\s*(\d+)\s*КП\b', re.I | re.M)
WO_LABELS = [
    ('name', re.compile(r'Фамилия,?\s*имя|Фамилия|Участник', re.I)),
    ('team', re.compile(r'Коллектив|Команда|Клуб|Организация|Регион', re.I)),
    ('rank', re.compile(r'Квал|Разр', re.I)),
    ('bib', re.compile(r'Номер|Ном\b', re.I)),
    ('year', re.compile(r'(?<!\S)ГР(?!\S)|Г\.р\.?|Год', re.I)),
    ('time', re.compile(r'Результат|(?<!\S)Время(?!\S)', re.I)),
    ('behind', re.compile(r'Отставан\w*', re.I)),
    ('place', re.compile(r'Место', re.I)),
    ('note', re.compile(r'Прим\w*', re.I)),
    ('points', re.compile(r'Итого', re.I)),
    ('penalty', re.compile(r'Штраф', re.I)),
    ('gross', re.compile(r'(?<!\S)Очки(?!\S)', re.I)),     # очки до штрафа (в JSON — итог из «Итого»)
]
WO_SCORE_NAME_RE = re.compile(r'^([^\W_]{1,4})(?:\s*-|_+)\s*(\S.*)$')


def pre_text(fragment: str) -> str:
    """Текст блока <pre> так, как его видит читатель: без тегов, с разобранными &…;"""
    t = re.sub(r'<br\s*/?>', '\n', fragment, flags=re.I)
    t = html.unescape(re.sub(r'<[^>]+>', '', t))
    return t.replace('\xa0', ' ').replace('\r', '').expandtabs(8)


def pre_blocks(text: str):
    """Блоки <pre>…</pre>; незакрытый последний блок — до конца файла."""
    return re.finditer(r'<pre\b[^>]*>(.*?)(?:</pre>|\Z)', text, re.S | re.I)


def plain_text(fragment: str) -> str:
    t = re.sub(r'<br\s*/?>|</(?:p|div|h\d|tr|li)>', '\n', fragment, flags=re.I)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    return '\n'.join(' '.join(l.split()) for l in t.replace('\xa0', ' ').split('\n'))


def wo_header(line: str) -> Optional[dict]:
    """Позиции колонок по строке заголовка. Нет «Фамилия» — не заголовок; строка,
    начинающаяся с числа, — строка участника («3 Участник 1 МАУ ВЦФКС …»), не заголовок."""
    if not re.search(r'Фамилия|Участник', line, re.I) or re.match(r'\s*\d+\s', line):
        return None
    ctrls = [(int(m.group(1)), int(m.group(2)), m.start(), m.end()) for m in WO_CTRL_RE.finditer(line)]
    bare, fin = False, None
    if not ctrls:
        # старый вариант: номера КП «1 2 … F» без кодов, в ячейках перегоны без скобок
        nums = list(re.finditer(r'(?<!\S)(\d{1,2}|F)(?!\S)', line))
        seq = [m for m in nums if m.group(1) != 'F']
        if len(seq) >= 2 and [int(m.group(1)) for m in seq] == list(range(1, len(seq) + 1)):
            ctrls = [(int(m.group(1)), None, m.start(), m.end()) for m in seq]
            bare = True
            fin = next((m for m in nums if m.group(1) == 'F'), None)
    cut = ctrls[0][2] if ctrls else len(line)
    cols = []
    for key, rx in WO_LABELS:
        m = rx.search(line, 0, cut)
        if m:
            cols.append((m.start(), m.end(), key))
    # прочие слова заголовка («Вып», «Коэф», «№п/п») — свои колонки без вывода, чтобы
    # их значения не склеивались с соседними
    for m in re.finditer(r'\S+', line[:cut]):
        if not any(a <= m.start() < b or m.start() <= a < m.end() for a, b, _ in cols):
            cols.append((m.start(), m.end(), 'x:' + m.group(0)))
    cols.sort()
    if bare:
        # колонки правее «F» (Отставание, Место) — тоже поля участника
        tail_from = fin.end() if fin else ctrls[-1][3]
        for key, rx in WO_LABELS:
            m = rx.search(line, tail_from)
            if m and key not in [c[2] for c in cols]:
                cols.append((m.start(), m.end(), key))
        cols.sort()
    return {'cols': cols, 'ctrls': ctrls, 'line': line, 'bare': bare,
            'fin': (fin.start(), fin.end()) if fin else None}


def wo_shift(line: str, head: dict) -> dict:
    """Строки бывают сдвинуты относительно заголовка на знак-другой: сдвиг — по началу
    имени (первое слово с буквами после номера). Возвращает заголовок, сдвинутый под строку."""
    name_col = next((c for c in head['cols'] if c[2] == 'name'), None)
    m = re.search(r'[^\W\d_]', line)
    if not name_col or not m:
        return head
    d = m.start() - name_col[0]
    if d == 0 or abs(d) > 3:
        return head
    h = dict(head)
    h['cols'] = [(a + d, b + d, k) for a, b, k in head['cols']]
    h['ctrls'] = [(n, c, a + d, b + d) for n, c, a, b in head['ctrls']]
    if head.get('fin'):
        h['fin'] = (head['fin'][0] + d, head['fin'][1] + d)
    return h


def wo_fields(line: str, head: dict) -> Dict[str, str]:
    """Поля строки участника: имя и коллектив — по границам колонок (в них бывают
    пробелы), остальное — словами, каждое к колонке, над серединой которой оно стоит.
    Текст после разрыва в 3+ пробела внутри колонки имени или коллектива — значение
    колонки без заголовка: в поле «info», а не в имя."""
    head = wo_shift(line, head)
    cols = head['cols']
    out: Dict[str, str] = {}
    starts = [c[0] for c in cols] + [10 ** 6]
    split_from = head['ctrls'][0][2] - (6 if head.get('bare') else 4) if head['ctrls'] else len(line)
    first_cell = None if head.get('bare') else WO_CELL_RE.search(line)
    if first_cell:
        split_from = min(split_from, first_cell.start())
    rest_from = 0
    extra = []
    for i, (a, b, key) in enumerate(cols):
        if key in ('name', 'team'):
            seg_end = min(starts[i + 1], split_from)
            # длинное значение соседней колонки (результат 01:23:27) заходит в колонку имени
            t = re.search(r'(?<!\S)\d{1,2}:\d{2}', line[a:split_from])
            if t and a + t.start() < seg_end:
                seg_end = a + t.start()
            # граница внутри слова переносится к началу этого слова
            a = max(a, rest_from)
            while 0 < a < len(line) and not line[a - 1].isspace() and not line[a].isspace():
                a -= 1
            while seg_end < len(line) and seg_end > a and not line[seg_end - 1].isspace() \
                    and not line[seg_end].isspace():
                seg_end -= 1
            seg = line[a:seg_end].strip()
            parts = re.split(r'\s{3,}', seg)
            out[key] = parts[0]
            extra += parts[1:]
            rest_from = max(rest_from, seg_end)
    if extra:
        out['info'] = ' '.join(extra)
    others = [c for c in cols if c[2] not in ('name', 'team') and c[0] >= rest_from - 4]
    tokens = [m for m in re.finditer(r'\S+', line) if rest_from <= m.start() < split_from]
    if head.get('bare') and head.get('fin'):
        # старый вариант: поля и правее колонки «F» (Отставание, Место)
        tokens += [m for m in re.finditer(r'\S+', line) if m.start() > head['fin'][1] + 2]
    for m in tokens:
        if not others:
            continue
        mid = (m.start() + m.end() - 1) / 2
        # колонка, в чьих границах [начало заголовка, начало следующего) середина слова;
        # слово левее первого заголовка — к первой колонке
        key = others[0][2]
        for j, (a, b, k) in enumerate(others):
            nxt = others[j + 1][0] if j + 1 < len(others) else 10 ** 6
            if a - 1 <= mid < nxt - 1:
                key = k
        out[key] = (out.get(key, '') + ' ' + m.group(0)).strip()
    return out


WO_ANYCELL_RE = re.compile(r'(?<!\S)(\S+?)((?:\(\s*\d*\s*\))+)(?=\s|$)')


def wo_cells(line: str) -> List[Tuple[int, int, Optional[int], List[Optional[int]]]]:
    """Ячейки сплитов строки: (начало, конец, секунды, [числа в скобках]). Ячейка с
    испорченным временем («-675:-7( 54)», «332582:38( 36)») — с секундами None."""
    out = []
    for m in WO_ANYCELL_RE.finditer(line):
        if not re.search(r'\d:', m.group(1)) and m.group(1) not in ('-', '--', '---', '-----'):
            continue
        nums = [int(x) if x.strip() else None for x in re.findall(r'\(\s*(\d*)\s*\)', m.group(2))]
        out.append((m.start(), m.end(), seconds(m.group(1)), nums))
    return out


def wo_cum(ln: str, cum: str):
    """Накопленное время по ячейкам: из строки накопленного времени, а нет её — сумма
    перегонов (после испорченного перегона — None)."""
    if cum:
        return wo_cells(cum)
    acc, out = 0, []
    for a, b, sec, nums in wo_cells(ln):
        acc = acc + sec if acc is not None and sec is not None else None
        out.append((a, b, acc, nums))
    return out


def wo_group_name(before: str) -> Tuple[str, Optional[int]]:
    """Группа перед блоком: «Ж10, 10 КП, 0.900 м»; без «N КП» — последняя короткая строка
    текста перед блоком (у эстафет и рогейнов бывает просто «Ж16»)."""
    groups = WO_GROUP_RE.findall(before)
    if groups:
        return groups[-1][0].strip(), int(groups[-1][1])
    lines = [l.strip() for l in before.split('\n') if l.strip()]
    if lines and len(lines[-1]) <= 40 and not re.search(r'\d:\d\d|ПРОТОКОЛ|РЕЗУЛЬТАТ', lines[-1], re.I):
        return lines[-1], None
    return '', None


def wo_codes_header(head: dict, rows: List[Tuple[str, str]]) -> dict:
    """Заголовок «1 2 3 …» без кодов, а в ячейках перегонов код КП: «0:51( 50)» (O-Time 2019, «чистое время»).
    Коды заголовка — самые частые числа в колонках; если числа в колонке у всех разные (это места) или
    скобок нет — заголовок прежний."""
    n = len(head['ctrls'])
    full = [[c[3][0] for c in cells] for cells in (wo_cells(ln) for ln, _ in rows)
            if len(cells) == n and all(c[3] and c[3][0] for c in cells)]
    if len(full) < 3:
        return head
    top = [Counter(col).most_common(1)[0] for col in zip(*full)]
    if sum(k > len(full) / 2 for _, k in top) < 0.8 * n:
        return head
    return dict(head, bare=False, ctrls=[(num, code, a, b) for (num, _, a, b), (code, _) in zip(head['ctrls'], top)])


def parse_winorient(text: str) -> Tuple[str, List[dict]]:
    """Протокол WinOrient со сплитами: группа — строка «Ж10, 10 КП, 0.900 м» перед
    блоком <pre>; в блоке строка заголовка (колонки и КП «N( код)») и по строке
    перегонов на участника, под ней — строка накопленного времени (бывает не всегда).
    В ячейке после времени в скобках — место или код КП (или код и место).
    Что в скобках, решается по всему файлу: коды — если в ячейке два числа («( код)( место)»),
    если число больше числа всех участников файла (место таким быть не может), если
    половина чисел совпадает с кодами КП заголовка по позиции, если чисел меньше
    наименьшего кода заголовка (≥ 20) не больше 5% (у мест на каждом перегоне есть 1, 2, 3)
    или если числа в ячейках перегона и накопленного времени совпадают (≥ 90%: код один,
    а места на перегоне и по сумме разные). Иначе, если с кодами заголовка совпадает
    не больше 10% — места; между — не понять, файл не разбирается. Блок эстафеты («на этапе / команды») и рогейна («Итого») — свой разбор."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(text, 'html.parser')
    heads = [' '.join(h.get_text(' ', strip=True).split()) for h in soup.find_all(['h1', 'h2', 'h3'])]
    heads = [h for h in heads if not WO_GROUP_RE.match(h)]
    title = heads[0] if heads else ''
    if not title and soup.title:
        title = re.sub(r'^\s*WinOrient\s*-\s*', '', soup.title.get_text(' ', strip=True))
    segments = []                           # (группа, число КП, заголовок, вид, строки)
    head, mode = None, 'ind'
    prev_end = 0
    for m in pre_blocks(text):
        cname, kp = wo_group_name(plain_text(text[prev_end:m.start()]))
        prev_end = m.end()
        lines = pre_text(m.group(1)).split('\n')
        seg = None
        for i, ln in enumerate(lines):
            h = wo_header(ln)
            if h:
                head = h
                if re.search(r'ШТРАФ', ln) and re.search(r'\(\s*\d+[A-ZА-Я]\s*\)', ln):
                    raise Unsupported('WinOrient: трейл-ориентирование (ответы, не сплиты)')
                nxt = lines[i + 1] if i + 1 < len(lines) else ''
                mode = 'relay' if re.search(r'на\s+этапе', nxt, re.I) else \
                    'score' if re.search(r'Итого', ln) else 'ind'
                seg = None
                continue
            if head is None:
                continue
            if seg is None:
                seg = (cname, kp, head, mode, [])
                segments.append(seg)
            if mode == 'relay':
                seg[4].append((ln, ''))
                continue
            if not re.match(r'\s*\d+\s+\S', ln) or not re.search(r'[^\W\d_]', ln):
                continue
            nxt = lines[i + 1] if i + 1 < len(lines) else ''
            cum = nxt if not re.search(r'[^\W\d_]', nxt) and wo_cells(nxt) else ''
            seg[4].append((ln, cum))
    segments = [(c, kp, wo_codes_header(h, rows) if md == 'ind' and h.get('bare') else h, md, rows)
                for c, kp, h, md, rows in segments]
    # что в скобках — коды или места: решается по всему файлу
    ind = [s for s in segments if s[3] == 'ind' and not s[2].get('bare') and s[4]]
    total_rows = sum(len(s[4]) for s in ind)
    hdr_codes = [c[1] for s in ind for c in s[2]['ctrls'] if c[1] is not None]
    min_code = min(hdr_codes) if hdr_codes else None
    proof, match, values, below, same = False, [], 0, 0, []
    for cname, kp, h, md, rows in ind:
        codes_hdr = [c[1] for c in h['ctrls']]
        for ln, cum in rows:
            cum_cells = wo_cells(cum) if cum else []
            for k, c in enumerate(wo_cells(ln)):
                if not c[3] or c[3][0] is None:
                    continue
                v = c[3][0]
                values += 1
                # «( код)( место)» — два числа; место на перегоне не больше числа всех
                # участников файла (группа бывает разбита на блоки — поэтому не группы)
                if len(c[3]) > 1 or v > total_rows:
                    proof = True
                if min_code is not None and v < min_code:
                    below += 1
                if k < len(codes_hdr) and codes_hdr[k] is not None:
                    match.append(v == codes_hdr[k])
                # код в ячейке перегона и в ячейке накопленного времени один и тот же, а места
                # на перегоне и по сумме расходятся (у первой ячейки совпадают всегда)
                if k and k < len(cum_cells) and cum_cells[k][3]:
                    same.append(v == cum_cells[k][3][0])
    agree = sum(match) / len(match) if match else 0.0
    # места: на каждом перегоне есть 1, 2, 3 … — малые числа, меньше кодов КП (коды —
    # от 31); если чисел меньше наименьшего кода заголовка почти нет, это коды, даже когда
    # по позиции они с заголовком не совпадают (выбор, рассеивание: КП в заголовке по порядку)
    few_below = min_code is not None and min_code >= 20 and values >= 10 and below <= 0.05 * values
    cum_equal = len(same) >= 20 and sum(same) >= 0.9 * len(same)
    coded = proof or agree >= 0.5 or few_below or cum_equal
    if values and not coded and agree > 0.1 and not RES_MODE:
        raise Unsupported(f'WinOrient: в скобках не понять — места или коды КП '
                          f'(с кодами заголовка совпадает {agree:.0%})')
    classes = []
    for cname, kp, h, md, rows in segments:
        if not rows:
            continue
        if md == 'relay':
            cls = wo_relay_class(rows, h, cname)
            if cls:
                classes.append(cls)
            continue
        if md == 'score':
            classes += wo_score_classes(rows, h, cname)
            continue
        cls = wo_ind_class(rows, h, cname, kp, coded)
        if cls:
            classes.append(cls)
    if not classes:
        raise Unsupported('WinOrient: нет блоков с результатами' if RES_MODE else
                          'WinOrient: протокол без колонок КП (результаты без сплитов)')
    return title, classes


def wo_person(f: Dict[str, str]) -> OrderedDict:
    r = OrderedDict()
    r['name'] = ' '.join(f.get('name', '').split())
    if re.fullmatch(r'\d{4}', f.get('year', '')):
        r['year'] = int(f['year'])
    for k in ('team', 'bib', 'rank', 'info'):
        if f.get(k) and f[k] != '---':
            r[k] = f[k]
    return r


def wo_misplaced(f: Dict[str, str]) -> Optional[str]:
    """Время («00:46:02») в колонке номера, года, разряда, коллектива или места —
    колонки строки не совпадают с заголовком (столбец пропущен, строка сдвинута)."""
    for k in ('bib', 'year', 'rank', 'team', 'place'):
        if re.search(r'\d:\d\d', f.get(k, '')):
            return f'колонки строки не совпадают с заголовком: в поле {k} «{f[k][:20]}»'
    return None


def wo_ind_class(rows, head, cname, kp, coded) -> Optional[dict]:
    if RES_MODE:
        controls = []                       # секция res: сплиты не нужны
    elif head['ctrls']:
        controls = [c[1] for c in head['ctrls']]            # у варианта «1 2 … F» коды null
    elif kp and any(len(wo_cells(ln)) >= kp for ln, cum in rows):
        # старые версии: КП в заголовке нет, их число — в строке группы
        # («М, 13 КП»), коды в протоколе не указаны
        controls = [None] * kp
    else:
        return None                         # группа без сплитов
    n = len(controls)
    use_codes = coded and not head.get('bare') and any(c[3] for ln, cum in rows for c in wo_cells(ln))
    if use_codes:
        # дистанция группы — коды заголовка, если они совпадают с отметками хотя бы одного
        # финишировавшего (у кого отметки другие — лишняя или пропущенная — свои punches);
        # ни у кого не совпадают (выбор, рассеивание) — общей дистанции нет
        ok_codes = [[c[3][0] if c[3] else None for c in wo_cum(ln, cum)] for ln, cum in rows
                    if seconds(first_word(wo_fields(ln, head).get('time')))]
        if not any(c == controls for c in ok_codes):
            controls = None
    results = []
    for ln, cum in rows:
        f = wo_fields(ln, head)
        r = wo_person(f)
        bad = wo_misplaced(f)
        t_raw = f.get('time', '')
        t = seconds(first_word(t_raw))
        r['status'] = 'OK' if t is not None else (status_of(t_raw) or 'NR')
        if t is not None and (status_of(f.get('place', '')) == 'NC' or status_of(f.get('note', '')) == 'NC'):
            r['status'] = 'NC'
        p = f.get('place', '')
        r['place'] = int(p) if p.isdigit() else None
        r['time'] = t
        if controls == []:                  # результаты без сплитов (только для секции res)
            if bad:
                r['invalid'] = bad
            results.append(r)
            continue
        if head.get('bare'):
            # перегоны без скобок под номерами КП и «F»: значения выровнены по правому
            # краю и кончаются на 2 знака правее начала номера колонки; ячейки — от «1»
            hh = wo_shift(ln, head)
            cols_x = [c[2] + 2 for c in hh['ctrls']] + ([hh['fin'][0] + 2] if hh['fin'] else [])
            first_x = hh['ctrls'][0][2] - 3
            legs_by: Dict[int, Optional[int]] = {}
            for tm in WO_TIME_RE.finditer(ln):
                if tm.start() >= first_x and tm.end() <= cols_x[-1] + 2:
                    k = min(range(len(cols_x)), key=lambda j: abs(cols_x[j] - tm.end()))
                    if abs(cols_x[k] - tm.end()) > 1 or k in legs_by:
                        r['invalid'] = 'перегон не под колонкой КП'
                    legs_by[k] = seconds(tm.group(1))
            acc, splits = 0, []
            for k in range(n):
                acc = acc + legs_by[k] if acc is not None and legs_by.get(k) is not None else None
                splits.append(acc)
            r['splits'] = splits
            if bad:
                r['invalid'] = bad
            results.append(r)
            continue
        cells = wo_cum(ln, cum)
        codes = [c[3][0] if c[3] else None for c in cells]
        if use_codes and (controls is None or codes != controls):
            r['punches'] = [[cd, c[2]] for cd, c in zip(codes, cells)]
        elif len(cells) == n:
            r['splits'] = [c[2] for c in cells]
        elif len(cells) == n + 1 and r.get('time') is not None and cells[-1][2] is not None \
                and abs(cells[-1][2] - r['time']) <= 1:
            # колонки финиша в заголовке нет, а в строке есть: последняя ячейка — финиш
            r['splits'] = [c[2] for c in cells[:n]]
        elif not cells:
            r['splits'] = [None] * n            # отметок нет (не стартовал, снят)
        elif len(cells) < n:
            # ячеек меньше, чем КП, а кодов нет: ячейки идут подряд, без пропусков, и какой
            # КП пропущен, не определить. Это свойство протокола (сбой станции, снятый
            # участник), а не ошибка разбора: отметки — по порядку, без кодов
            r['punches'] = [[None, c[2]] for c in cells]
            r['invalid'] = f'ячеек {len(cells)}, КП {n}, кодов КП в ячейках нет — к КП не привязать'
            r['_soft'] = True
        else:
            # ячеек больше, чем КП: строка прочитана неверно
            r['splits'] = [None] * n
            r['invalid'] = f'ячеек {len(cells)}, КП {n} — лишние ячейки'
        if bad:
            r['invalid'] = bad
            r.pop('_soft', None)
        results.append(r)
    return OrderedDict([('name', cname), ('controls', controls), ('results', results)])


def wo_score_classes(rows, head, cname: str) -> List[dict]:
    """Рогейн в WinOrient: «Номер Очки Штраф Итого Результат», в строке — перегоны
    с кодами КП («5:16( 38)»). Группа в начале имени («M  -PolarTeam», «MV__HBM-OK») —
    отделяется, только если так записаны все строки блока; к ней добавляется название
    блока, если оно есть («2 уч-к M»)."""
    names = [' '.join(wo_fields(ln, head).get('name', '').split()) for ln, cum in rows]
    split_cls = all(WO_SCORE_NAME_RE.match(nm) for nm in names)
    by_class: Dict[str, List[dict]] = OrderedDict()
    for (ln, cum), nm in zip(rows, names):
        f = wo_fields(ln, head)
        cls = cname
        if split_cls:
            mm = WO_SCORE_NAME_RE.match(nm)
            cls = f'{cname} {mm.group(1)}' if cname else mm.group(1)
            nm = mm.group(2).strip()
        f['name'] = nm
        r = wo_person(f)
        r.pop('year', None)
        r.pop('rank', None)
        t = seconds(first_word(f.get('time')))
        r['status'] = 'OK' if t is not None else (status_of(f.get('time', '')) or 'NR')
        p = f.get('place', '')
        r['place'] = int(p) if p.isdigit() else None
        r['time'] = t
        for k in ('points', 'penalty'):
            v = re.sub(r'[^\d]', '', f.get(k, ''))
            if v.isdigit():
                r[k] = int(v)
        if r.get('penalty') == 0:
            del r['penalty']
        r['punches'] = [[nums[0] if nums else None, sec] for a, b, sec, nums in wo_cum(ln, '')]
        bad = wo_misplaced(f)
        if bad:
            r['invalid'] = bad
        by_class.setdefault(cls, []).append(r)
    return [OrderedDict([('name', k), ('controls', None), ('results', v)]) for k, v in by_class.items()]


def wo_relay_class(lines, head, cname: str) -> Optional[dict]:
    """Эстафета WinOrient: заголовок «№ Фамилия, имя Коллектив … Время Время …» и под ним
    «на этапе команды»; строка «N» — место команды, под ней по строке на этап (номер
    этапа — порядок строки в команде): время этапа, время команды, место, ячейки
    «перегон( код КП)» — у каждого этапа свой вариант, поэтому отметки (punches)."""
    line0 = head['line']
    times = [mm.start() for mm in re.finditer(r'(?<!\S)Время(?!\S)', line0)]
    cols = [c for c in head['cols'] if c[2] != 'time' and c[0] not in times]
    if times:
        cols.append((times[0], times[0] + 5, 'time'))
    if len(times) > 1:
        cols.append((times[1], times[1] + 5, 'team_time'))
    head = dict(head)
    head['cols'] = sorted(cols)
    results, team, shown = [], [], set()    # shown — этапы, у которых место стоит в колонке «Место»
    team_place, leg = None, 0
    for ln, _ in lines:
        if not ln.strip() or re.search(r'на\s+этапе', ln):
            continue
        tm = re.match(r'^\s*(\d+)\s*$', ln)
        if tm:
            team_place, leg = int(tm.group(1)), 0
            continue
        if not re.search(r'[^\W\d_]', ln):
            continue
        f = wo_fields(ln, head)
        # строка без времени — этап, только если вместо времени статус («п.п. 7.2.6», «снят»)
        word = f.get('time', '')
        if not wo_cells(ln) and not WO_TIME_RE.search(ln) and not rule_status(word) and not status_of(word):
            continue
        leg += 1
        f.pop('bib', None)
        # номер участника (1003, «109 1», «9.1») стоит до имени, колонка «№»
        bm = re.match(r'^\s*(\d+(?:[ .]\d+)?)\s', ln)
        r = wo_person(f)
        if bm:
            r['bib'] = bm.group(1)
        t = seconds(first_word(f.get('time')))
        r['status'] = 'OK' if t is not None else (rule_status(word) or status_of(word) or 'NR')
        if t is not None and status_of(f.get('note', '')) == 'NC':
            r['status'] = 'NC'
        r['place'] = None
        r['time'] = t
        r['leg'] = leg
        r['team_time'] = seconds(first_word(f.get('team_time')))
        p = f.get('place', '')
        r['team_place'] = int(p) if p.isdigit() else team_place
        r['punches'] = [[nums[0] if nums else None, sec] for a, b, sec, nums in wo_cum(ln, '')]
        if leg == 1:
            team = []
        team.append(r)
        results.append(r)
        if p.isdigit():
            shown.add(id(r))
        # команда не закончила эстафету: число над ней — порядковый номер в списке, а не место
        if not p.isdigit() and any(x['status'] not in ('OK', 'NC') for x in team):
            for x in team:
                x['team_place'] = None
    if not results:
        return None
    # колонка «Место» заполнена не у всех команд: где она пуста, а этапов меньше, чем в группе, число над
    # командой — порядковый номер, а не место
    if shown:
        size, team = max(r['leg'] for r in results), []
        for r in results + [None]:
            if r is None or r['leg'] == 1:
                if team and len(team) < size and not any(id(x) in shown for x in team):
                    for x in team:
                        x['team_place'] = None
                team = []
            if r is not None:
                team.append(r)
    return OrderedDict([('name', cname), ('controls', None), ('results', results)])


# --------------------------------------------------------------------------- #
#  SportOrg                                                                     #
# --------------------------------------------------------------------------- #

SO_STATUS = {1: 'OK', 2: 'OK', 3: 'DSQ', 4: 'MP', 5: 'DNF', 8: 'OT', 9: 'DNF', 10: 'NC',
             13: 'DNS', 14: 'DNS', 15: 'DNS', 16: 'OK', 17: 'DSQ'}     # 16 — результат восстановлен
SO_QUAL = {1: 'Iю', 2: 'IIю', 3: 'IIIю', 4: 'I', 5: 'II', 6: 'III', 7: 'КМС', 8: 'МС', 9: 'МСМК'}


def sportorg_race(text: str) -> Optional[dict]:
    m = SO_RACE_RE.search(text)
    if not m:
        return None
    race, _ = json.JSONDecoder().raw_decode(text, m.end())
    if isinstance(race, str):
        import base64
        import gzip
        race = json.loads(gzip.decompress(base64.b64decode(race)).decode('utf-8'))
    return race


def parse_sportorg_relay(race: dict) -> Tuple[str, List[dict]]:
    """Эстафета SportOrg (race_type 3): строка — этап. Номер = этап × 1000 + команда (2051 — команда 51, этап 2);
    время этапа — result_current_msec, команды после этапа — result_relay_msec, place — место команды.
    У каждого этапа своя дистанция, поэтому отметки (punches) — от старта этапа, как в других эстафетах."""
    persons = {p['id']: p for p in race.get('persons') or []}
    orgs = {o['id']: o for o in race.get('organizations') or []}
    by_group: Dict[str, Dict[object, List[Tuple[int, dict, dict]]]] = OrderedDict(
        (g['id'], OrderedDict()) for g in race.get('groups') or [])
    for res in race.get('results') or []:
        p = persons.get(res.get('person_id'))
        if not p or p.get('group_id') not in by_group:
            continue
        bib = int(p.get('bib') or 0)
        leg, team = divmod(bib, 1000)
        # номер не по правилу (меньше 1000) — команда неизвестна: этап сам по себе
        by_group[p['group_id']].setdefault(team if leg else ('?', p['id']), []).append((leg or 1, p, res))
    names = {g['id']: g.get('name') or '' for g in race.get('groups') or []}
    msec = lambda v: round(v / 1000) if isinstance(v, (int, float)) and v > 0 else None
    classes = []
    for gid, teams in by_group.items():
        if not teams:
            continue
        for t in teams.values():
            t.sort(key=lambda x: x[0])

        def place_of(t):
            ps = [x[2].get('place') for x in t]
            return ps[0] if all(isinstance(v, int) and v > 0 and v == ps[0] for v in ps) else None
        rows = []
        for _, t in sorted(teams.items(), key=lambda kv: (place_of(kv[1]) or 10 ** 6, str(kv[0]))):
            clean = True                    # все этапы до этого и он сам зачтены
            place = place_of(t)
            for leg, p, res in t:
                r = OrderedDict()
                last, first = (p.get('surname') or '').strip(), (p.get('name') or '').strip()
                r['name'] = ' '.join(x for x in (last, first) if x)
                r['last'], r['first'] = last, first
                if p.get('year'):
                    r['year'] = int(p['year'])
                org = orgs.get(p.get('organization_id'))
                if org and org.get('name'):
                    r['team'] = org['name']
                if p.get('bib'):
                    r['bib'] = str(p['bib'])
                if p.get('qual'):
                    r['rank'] = SO_QUAL.get(p['qual'], str(p['qual']))
                st = SO_STATUS.get(res.get('status'), 'NR')
                if p.get('is_out_of_competition') and st == 'OK':
                    st = 'NC'
                leg_t = msec(res.get('result_current_msec'))
                if st in ('OK', 'NC') and leg_t is None:
                    st = 'NR'
                clean = clean and st in ('OK', 'NC')
                r['status'] = st
                r['place'] = None
                r['time'] = leg_t if st in ('OK', 'NC') else None
                r['leg'] = leg
                r['team_time'] = msec(res.get('result_relay_msec')) if clean else None
                r['team_place'] = place
                r['punches'] = [[int(x['code']) if str(x['code']).isdigit() else x['code'], round(x['relative_time'] / 1000)]
                                for x in res.get('splits') or [] if x.get('relative_time') is not None
                                # отметка меньше чем за минуту до старта этапа записана как «почти сутки» — она не с этапа
                                and not 86340000 < x['relative_time'] < 86400000]
                rows.append(r)
        if RES_MODE or any(r['punches'] for r in rows):
            classes.append(OrderedDict([('name', names[gid]), ('controls', None), ('results', rows)]))
    if not classes:
        raise Unsupported('SportOrg: в эстафете нет результатов')
    return ' '.join(str((race.get('data') or {}).get('title') or '').split()), classes


def parse_sportorg(text: str) -> Tuple[str, List[dict]]:
    """Протокол SportOrg: данные забега — JSON в странице (var race = …, в новых
    версиях сжатый gzip и base64). Дистанции с кодами КП — race.courses, отметки —
    results[].splits: code, course_index (номер КП в дистанции с 1), is_correct,
    relative_time (мс от старта)."""
    race = sportorg_race(text)
    if race is None:
        raise Unsupported('SportOrg: нет данных забега в странице')
    data = race.get('data') or {}
    settings = race.get('settings') or {}
    if data.get('race_type') == 3:
        return parse_sportorg_relay(race)
    score = settings.get('result_processing_mode') == 'scores'
    title = ' '.join(str(data.get('title') or '').split())
    persons = {p['id']: p for p in race.get('persons') or []}
    groups = {g['id']: g for g in race.get('groups') or []}
    courses = {c['id']: c for c in race.get('courses') or []}
    orgs = {o['id']: o for o in race.get('organizations') or []}
    by_group: Dict[str, List[dict]] = OrderedDict((g['id'], []) for g in race.get('groups') or [])
    for res in race.get('results') or []:
        p = persons.get(res.get('person_id'))
        if p and p.get('group_id') in by_group:
            by_group[p['group_id']].append(res)
    classes = []
    for gid, items in by_group.items():
        if not items:
            continue
        g = groups[gid]
        course = courses.get(g.get('course_id'))
        any_course = bool(g.get('is_any_course')) or score
        controls = None if any_course or not course else [c.get('code') for c in course.get('controls') or []]
        if controls is not None:
            controls = [int(c) if str(c).isdigit() else c for c in controls]
        results = []
        for res in sorted(items, key=lambda x: (x.get('place') or 0) <= 0 and 10 ** 6 or x.get('place')):
            p = persons[res['person_id']]
            r = OrderedDict()
            last, first = (p.get('surname') or '').strip(), (p.get('name') or '').strip()
            r['name'] = ' '.join(x for x in (last, first) if x)
            r['last'], r['first'] = last, first
            if p.get('year'):
                r['year'] = int(p['year'])
            org = orgs.get(p.get('organization_id'))
            if org and org.get('name'):
                r['team'] = org['name']
            if p.get('bib'):
                r['bib'] = str(p['bib'])
            if p.get('qual'):
                r['rank'] = SO_QUAL.get(p['qual'], str(p['qual']))
            st = SO_STATUS.get(res.get('status'), 'NR')
            if p.get('is_out_of_competition') and st == 'OK':
                st = 'NC'
            r['status'] = st
            r['place'] = res.get('place') if isinstance(res.get('place'), int) and res['place'] > 0 else None
            r['time'] = round(res['result_msec'] / 1000) if st in ('OK', 'NC') and res.get('result_msec') else None
            if score:
                r['points'] = res.get('rogaine_score') or res.get('scores') or 0
                if res.get('rogaine_penalty'):
                    r['penalty'] = res['rogaine_penalty']
            sp = res.get('splits') or []
            if controls is None:
                r['punches'] = [[int(x['code']) if str(x['code']).isdigit() else x['code'],
                                 round(x['relative_time'] / 1000)] for x in sp if x.get('relative_time') is not None]
            else:
                splits: List[Optional[int]] = [None] * len(controls)
                for x in sp:
                    ci = x.get('course_index')
                    if x.get('is_correct') and isinstance(ci, int) and 1 <= ci <= len(controls):
                        splits[ci - 1] = round(x['relative_time'] / 1000)
                if st == 'MP' and sp:
                    r['punches'] = [[int(x['code']) if str(x['code']).isdigit() else x['code'],
                                     round(x['relative_time'] / 1000)] for x in sp if x.get('relative_time') is not None]
                else:
                    r['splits'] = splits
            results.append(r)
        if controls is not None and not RES_MODE and not any(
                r.get('splits') and any(v is not None for v in r['splits']) for r in results):
            continue                        # у группы нет ни одной отметки — это не сплиты
        classes.append(OrderedDict([('name', g.get('name') or ''), ('controls', controls), ('results', results)]))
    if not classes:
        raise Unsupported('SportOrg: в данных нет результатов' if RES_MODE else
                          'SportOrg: в данных нет отметок на КП')
    return title, classes


# --------------------------------------------------------------------------- #
#  Распечатки сплитов по участникам                                             #
# --------------------------------------------------------------------------- #

PO_HEAD_RE = re.compile(r'^№\s*(\d+)\s*,\s*(\S+?)\s*-\s*(.+)$')
PO_ROW_RE = re.compile(r'^\d{1,3}\s*[.)]?\s*\(\s*(\d+)\s*\)\s*(?:\d+\s+)?(\d{1,3}:\d{2}:\d{2})\s+(-?\d{1,3}:-?\d{2}(?::-?\d{2})?)?')
PO_START_RE = re.compile(r'^Старт\s*:?\s*(\d{1,2}:\d{2}:\d{2})')
PO_RESULT_RE = re.compile(r'^Результат\s*:?\s*(.*)$')


def is_printout(text: str) -> bool:
    return len(re.findall(r'(?m)^\s*Финиш\s*:?\s*\d', plain_text(text))) >= PRINTOUT_MIN


def parse_printout(text: str) -> Tuple[str, List[dict]]:
    """Распечатки сплитов по участникам (WinOrient «Распечатки» и подобные): на каждого
    блок «№ номер, группа -имя», «Коллектив: …», «Старт: чч:мм:сс», строки КП
    «№ (код) код время-суток перегон [очки]», «Финиш: …», «Результат: …[, набрано очков: N]».
    Порядок КП у каждого свой (рогейн) или не известен — сохраняются отметки:
    время от старта = время суток на КП − время старта (у 24-часовых стартов время
    суток идёт дальше 24:00). Отметка без времени (в протоколе 00:00:00 и отрицательный
    перегон) — время null."""
    lines = [l.strip() for l in plain_text(re.sub(r'<script.*?</script>', '', text, flags=re.S | re.I)).split('\n')]
    lines = [l for l in lines if l]
    m = re.search(r'<title>(.*?)</title>', text, re.S | re.I)
    title = ' '.join(cell_text(m.group(1)).split()) if m else ''
    by_class: Dict[str, List[dict]] = OrderedDict()
    cur = None

    def clock(t):
        h, mi, se = map(int, t.split(':'))
        return h * 3600 + mi * 60 + se

    def close():
        if cur is None:
            return
        r, start, punches = cur['r'], cur['start'], cur['punches']
        if start is None:
            raise Invalid(f'{r["name"]}: нет времени старта')
        r['punches'] = [[code, None if neg or clock(t) < start else clock(t) - start]
                        for code, t, neg in punches]
        by_class.setdefault(cur['class'], []).append(r)
    for ln in lines:
        h = PO_HEAD_RE.match(ln)
        if h:
            close()
            r = OrderedDict([('name', h.group(3).strip()), ('bib', h.group(1))])
            cur = {'r': r, 'class': h.group(2).strip(), 'start': None, 'punches': []}
            continue
        if cur is None:
            continue
        r = cur['r']
        if ln.lower().startswith('коллектив'):
            team = ln.split(':', 1)[1].strip() if ':' in ln else ''
            if team:
                r['team'] = team
        elif PO_START_RE.match(ln):
            cur['start'] = clock(PO_START_RE.match(ln).group(1))
        elif PO_ROW_RE.match(ln):
            m = PO_ROW_RE.match(ln)
            cur['punches'].append((int(m.group(1)), m.group(2), '-' in (m.group(3) or '')))
        elif re.match(r'^\d{1,3}\s*[.)]?\s*\(', ln):
            r['invalid'] = f'строка отметки не разобрана: «{ln[:40]}»'
        elif PO_RESULT_RE.match(ln):
            rest = PO_RESULT_RE.match(ln).group(1)
            tm = re.match(r'\s*:?\s*(\d{1,2}:\d{2}:\d{2})', rest)
            t = seconds(tm.group(1)) if tm else None
            r['status'] = 'OK' if t is not None else (status_of(rest) or 'NR')
            r['place'] = None
            r['time'] = t
            pts = re.search(r'очк\w*\s*:?\s*(-?\d+)', rest, re.I)
            if pts:
                r['points'] = int(pts.group(1))
    close()
    classes = []
    for name, results in by_class.items():
        for r in results:
            r.setdefault('status', 'NR')
            r.setdefault('place', None)
            r.setdefault('time', None)
            r.move_to_end('punches')
        classes.append(OrderedDict([('name', name), ('controls', None), ('results', results)]))
    if not classes:
        raise Unsupported('распечатки: блоков участников не найдено')
    return title, classes


# --------------------------------------------------------------------------- #
#  SFR — текстовые протоколы (SFR-manager, o-site 2007–2008)                    #
# --------------------------------------------------------------------------- #

SFRT_ROW_RE = re.compile(r'^\s{0,6}(\d+)?\s+(\d+)\s+(\S+)\s+(\S+)\s+(.*?)'
                         r'(?:\s{2,}|\s(?=сн|н/с|сош|в/к))'      # слово-статус бывает вплотную к коллективу
                         r'(\d{1,2}:\d{2}(?::\d{2})?(?:\(\s*\d*\s*\))?|сн\S*|н/с|сош\S*|п\.?\s*п\.?|в/к)(?=\s|$)(.*)$', re.I)
SFRT_GROUP_RE = re.compile(r'^\s{2,}(\S[^:]{0,40}?)(?:\s{2,}(\d+)\s*м)?(?:\s+(\d+)\s*кп)?\s*$', re.I)
SFRT_CELL_RE = re.compile(r'(?<![\d:])(\d{1,3}:\d{2}(?::\d{2})?)(?:\[\s*(\d+)\s*\])?')


SFRT_LAP_RE = re.compile(r'^\s{0,6}(\d+)?\s+(\d+)\s+(\S+)\s+(\S+)\s+(.*?)\s+lap:(.*)$')


def text_lines(text: str) -> List[str]:
    """Строки текстового протокола: блоки <pre> страницы или весь текст файла."""
    if re.search(r'<pre\b', text, re.I):
        lines = []
        for m in pre_blocks(text):
            lines += pre_text(m.group(1)).split('\n')
        return lines
    return text.replace('\r', '').expandtabs(8).split('\n')


def is_sfr_text(lines: List[str]) -> bool:
    """Строки «место номер ФАМИЛИЯ ИМЯ … результат» или «… lap: …» (не меньше трёх);
    ячейки вида «2:14( 31)» — это WinOrient, не SFR."""
    if sum(1 for l in lines if re.search(r'\d:\d\d\(\s*\d+\s*\)', l)) >= 3:
        return False
    return sum(1 for l in lines if SFRT_ROW_RE.match(l) or SFRT_LAP_RE.match(l)) >= 3


def parse_sfr_text(lines: List[str], title: str) -> Tuple[str, List[dict]]:
    """Текстовый протокол SFR (SFR-manager): строка группы («Ж10  2000 м  5 кп» или
    «М10С»), строки участников «место номер ФАМИЛИЯ ИМЯ … результат» и сплиты:
      — «перегон[код] перегон[код] …» в той же строке — накопленное время
        складывается из перегонов, коды КП у каждого свои;
      — накопленное время в той же строке и перегоны строкой ниже, без кодов.
    Заголовка колонок нет, поэтому текст между именем и результатом (коллектив,
    а у части протоколов ещё год, разряд, номер) сохраняется как есть в поле info.
    Число КП — по строке группы или по ячейкам первого финишировавшего. Ячейки
    выровнены по правому краю; у кого их меньше (пропуск отметки, снят), они
    привязываются к КП, только если точно стоят под ячейками первого
    финишировавшего, — иначе сплиты пустые с пометкой invalid.
    Ещё вариант (txt, rtf): «место номер ФАМИЛИЯ ИМЯ … lap: накопленные времена,
    последнее — финиш, затем результат», под ней строки «split:» и «speed:»."""
    title = re.sub(r'^SFR-manager\s*-\s*', '', title)
    if sum(1 for l in lines if SFRT_LAP_RE.match(l)) >= 3:
        return title, parse_sfr_laps(lines)
    blocks: List[Tuple[str, Optional[int], List[Tuple[str, str]]]] = []
    for i, ln in enumerate(lines):
        if not ln.strip() or set(ln.strip()) <= set('-='):
            continue
        rm = SFRT_ROW_RE.match(ln)
        if rm:
            if not blocks:
                blocks.append(('', None, []))
            nxt = lines[i + 1] if i + 1 < len(lines) else ''
            legs = nxt if (nxt.strip() and not re.search(r'[^\W\d_]', nxt) and SFRT_CELL_RE.search(nxt)) else ''
            blocks[-1][2].append((ln, legs))
            continue
        if re.match(r'^\s{6,}[^\W\d_]', ln) and re.search(r'\d{1,2}:\d{2}', ln) and blocks and blocks[-1][2]:
            raise Unsupported('SFR (текст): эстафета')     # строки участников команды под строкой команды
        gm = SFRT_GROUP_RE.match(ln)
        if gm and not re.search(r'\d{1,2}:\d{2}', ln):
            blocks.append((gm.group(1).strip(), int(gm.group(3)) if gm.group(3) else None, []))
    classes = []
    for cname, kp, rows in blocks:
        if not rows:
            continue
        parsed = []
        for ln, legs in rows:
            rm = SFRT_ROW_RE.match(ln)
            tail_at = rm.start(7)
            cells = [(c.start() + tail_at, c.end() + tail_at, seconds(c.group(1)), int(c.group(2)) if c.group(2) else None)
                     for c in SFRT_CELL_RE.finditer(rm.group(7))]
            rest = SFRT_CELL_RE.sub(' ', rm.group(7)).strip()
            if rest:
                # после сплитов ещё что-то (результат, место, «снят»): другая раскладка —
                # первое время в строке тогда не результат
                raise Unsupported('SFR (текст): после сплитов в строке есть другие колонки '
                                  f'(«{rest[:20]}») — такая раскладка не поддерживается')
            parsed.append((rm, cells, legs))
        # одно число перед фамилией: место, если у всех строк группы оно одно и идёт 1, 2, 3…;
        # иначе номер участника
        singles = [int(rm.group(2)) for rm, _, _ in parsed if rm.group(1) is None]
        lone_place = len(singles) == len(parsed) and singles == list(range(1, len(parsed) + 1))
        coded = any(c[3] is not None for _, cells, _ in parsed for c in cells)
        # колонки КП — по ячейкам первого финишировавшего
        lead = next((cells for rm, cells, legs in parsed if seconds(re.sub(r'\(.*', '', rm.group(6)))), parsed[0][1])
        n = len(lead)
        if n == 0:
            continue
        if kp and not coded and kp != n:
            raise Invalid(f'группа {cname}: в строке группы {kp} КП, у первого участника {n} ячеек')
        results, codes_ok = [], []
        for rm, cells, legs in parsed:
            r = OrderedDict()
            r['name'] = f'{rm.group(3)} {rm.group(4)}'
            r['last'], r['first'] = rm.group(3), rm.group(4)
            if rm.group(2) and not lone_place:
                r['bib'] = rm.group(2)
            if rm.group(5).strip():
                r['info'] = ' '.join(rm.group(5).split())
            res_raw = rm.group(6)
            t = seconds(re.sub(r'\(.*', '', res_raw))
            r['status'] = 'OK' if t is not None else (status_of(res_raw) or 'NR')
            place_raw = rm.group(2) if lone_place else rm.group(1)
            r['place'] = int(place_raw) if place_raw and t is not None else None
            r['time'] = t
            if coded:
                acc, punches = 0, []
                for a, b, sec, code in cells:
                    acc = acc + sec if acc is not None and sec is not None else None
                    punches.append([code, acc])
                r['punches'] = punches
                if r['status'] == 'OK':
                    codes_ok.append([p[0] for p in punches])
            elif len(cells) == n:
                r['splits'] = [c[2] for c in cells]
            else:
                # ячейки выровнены по правому краю на сетке; сетка строки сдвигается, если
                # поле результата шире («52:29( 2)»). Пропуск привязывается к КП, только
                # если концы всех ячеек строки точно (±1) попадают на концы ячеек первого
                # финишировавшего — иначе какой КП пропущен, не определить
                ends = [b for _, b, _, _ in lead]
                idx = []
                for a, b, sec, code in cells:
                    k = next((j for j, e in enumerate(ends) if abs(e - b) <= 1), None)
                    idx.append(k)
                if None in idx or len(set(idx)) != len(idx):
                    r['splits'] = [None] * n
                    r['invalid'] = f'ячеек {len(cells)}, КП {n} — какой КП пропущен, по протоколу не определить'
                else:
                    splits: List[Optional[int]] = [None] * n
                    for k, c in zip(idx, cells):
                        splits[k] = c[2]
                    r['splits'] = splits
            results.append(r)
        controls: Optional[list] = [None] * n
        if coded:
            # общая дистанция — если у всех финишировавших одни и те же КП
            if codes_ok and all(c == codes_ok[0] for c in codes_ok):
                controls = codes_ok[0]
                for r in results:
                    seq = [p[0] for p in r['punches']]
                    if seq == controls:
                        r['splits'] = [p[1] for p in r.pop('punches')]
            else:
                controls = None
        classes.append(OrderedDict([('name', cname), ('controls', controls), ('results', results)]))
    if not classes:
        raise Unsupported('SFR (текст): строк участников со сплитами не найдено')
    return title, classes


# --------------------------------------------------------------------------- #
#  Протокол результатов текстом в <pre> с заголовком колонок (o-site 2004)      #
# --------------------------------------------------------------------------- #
# Группа — <h2>«МЭ, 13.2км 14кп»</h2>, под ней <pre> с заголовком «№п/п Номер Фамилия, имя Результат
# Место» (ячейки через табуляцию) или «№п/п Фамилия, имя Номер ГР Результат Место Прим» (по
# ширине). Несколько дней в одном файле — <h1> с датой («10 июля 2004г.»): у группы поле day,
# день выбирает make_start по дате старта.

PRE_HEAD_RE = re.compile(r'№\s*п/п.*Фамилия,\s*имя.*Результат\s+Место', re.I)
PRE_MONTHS = {m: i + 1 for i, m in enumerate(('январ', 'феврал', 'март', 'апрел', 'ма', 'июн', 'июл', 'август',
                                              'сентябр', 'октябр', 'ноябр', 'декабр'))}
PRE_DATE_RE = re.compile(r'(\d{1,2})\s+(январ|феврал|март|апрел|ма|июн|июл|август|сентябр|октябр|ноябр|декабр)'
                         r'[а-я]*\s+(\d{4})', re.I)
PRE_ROW_RE = re.compile(r'^\s*(\d+)\s+(?:(\d+)\s+)?([^\W\d_][^\d]*?)\s+(?:(\d+)\s+)?(?:(\d{4})\s+)?'
                        r'(\d{1,2}:\d{2}(?::\d{2})?|снят\S*|сош[её]л\S*|н/?с|не\s*старт\S*|дискв\S*|п\.\s*п\.\S*)'
                        r'(?:\s+(\d+|в/?к))?(?:\s+(\S.*?))?\s*$', re.I)


def is_pre_results(text: str) -> bool:
    return bool(re.search(r'<pre', text, re.I)) and bool(PRE_HEAD_RE.search(cell_text(text)))


def parse_pre_results(text: str) -> Tuple[str, List[dict]]:
    """Протокол результатов текстом (без сплитов) — только для секции res."""
    classes: List[dict] = []
    title, day, cls = '', None, None
    for m in re.finditer(r'<h1[^>]*>(.*?)</h1>|<h2[^>]*>(.*?)</h2>|<pre[^>]*>(.*?)</pre>', text, re.S | re.I):
        if m.group(1) is not None:
            h = ' '.join(cell_text(re.sub(r'<br\s*/?>', ' ', m.group(1), flags=re.I)).split())
            dm = PRE_DATE_RE.search(h)
            day = '%s-%02d-%02d' % (dm.group(3), PRE_MONTHS[dm.group(2).lower()], int(dm.group(1))) if dm else day
            if not title:                   # заголовок — без даты (дней в файле может быть несколько)
                title = ' '.join(PRE_DATE_RE.sub('', h).replace(' г. ', ' ').split()).replace(' г.', '')
            continue
        if m.group(2) is not None:
            name = ' '.join(cell_text(m.group(2)).split())
            name = re.split(r',', name)[0].strip() or name
            cls = OrderedDict([('name', name), ('controls', None), ('results', [])])
            if day:
                cls['day'] = day
            classes.append(cls)
            continue
        body = cell_text(re.sub(r'<b>.*?</b>', '', m.group(3), flags=re.S | re.I)) if cls is not None else ''
        head = PRE_HEAD_RE.search(cell_text(m.group(3)))
        if cls is None or not head:
            continue
        cols = cell_text(m.group(3))
        bib_first = bool(re.search(r'№\s*п/п\s+Номер', cols, re.I))
        for ln in body.splitlines():
            rm = PRE_ROW_RE.match(ln.replace('\t', ' '))
            if not rm:
                continue
            r = OrderedDict()
            name = ' '.join(rm.group(3).split())
            r['name'] = name
            bib = rm.group(2) if bib_first else rm.group(4)
            if bib:
                r['bib'] = bib
            if rm.group(5):
                r['year'] = int(rm.group(5))
            t = seconds(rm.group(6))
            place = rm.group(7) or ''
            r['status'] = ('NC' if status_of(place) == 'NC' else 'OK') if t is not None else \
                (status_of(rm.group(6)) or 'NR')
            r['place'] = int(place) if place.isdigit() and t is not None else None
            r['time'] = t
            cls['results'].append(r)
    classes = [c for c in classes if c['results']]
    if not classes:
        raise Unsupported('протокол текстом (<pre>): участники не найдены')
    if not RES_MODE:
        raise Unsupported('протокол текстом (<pre>): нет времён на КП')
    return title, classes


def parse_sfr_laps(lines: List[str]) -> List[dict]:
    classes = []
    cname, kp, results = '', None, []

    def flush():
        if results:
            n = kp if kp is not None else max(len(r['splits']) for r in results)
            for r in results:
                if len(r['splits']) != n:
                    r['invalid'] = f'отметок {len(r["splits"])}, КП {n}'
            classes.append(OrderedDict([('name', cname), ('controls', [None] * n), ('results', list(results))]))
    for ln in lines:
        lm = SFRT_LAP_RE.match(ln)
        if lm:
            r = OrderedDict()
            r['name'] = f'{lm.group(3)} {lm.group(4)}'
            r['last'], r['first'] = lm.group(3), lm.group(4)
            r['bib'] = lm.group(2)
            if lm.group(5).strip():
                r['info'] = ' '.join(lm.group(5).split())
            # «lap: t1 t2 … tN финиш   результат» — результат отделён двумя и более пробелами
            body = lm.group(6).rstrip()
            parts = re.split(r'\s{3,}', body.strip())
            res_raw = parts[-1] if len(parts) > 1 else ''
            laps = [seconds(x) for x in re.findall(r'\d{1,3}:\d{2}(?::\d{2})?', ' '.join(parts[:-1] if len(parts) > 1 else parts))]
            t = seconds(res_raw) if res_raw else None
            r['status'] = 'OK' if t is not None else (status_of(res_raw or body) or 'NR')
            r['place'] = int(lm.group(1)) if lm.group(1) and t is not None else None
            r['time'] = t
            r['splits'] = laps[:-1] if laps and t is not None and laps[-1] == t else laps
            results.append(r)
            continue
        if re.match(r'^\s+(split|speed):', ln) or not ln.strip():
            continue
        gm = SFRT_GROUP_RE.match(ln)
        if gm and not re.search(r'\d{1,2}:\d{2}', ln):
            flush()
            cname, kp, results = gm.group(1).strip(), int(gm.group(3)) if gm.group(3) else None, []
    flush()
    if not classes:
        raise Unsupported('SFR (текст): строк участников со сплитами не найдено')
    return classes


# --------------------------------------------------------------------------- #
#  OSV — текстовый формат импорта WinSplits                                     #
# --------------------------------------------------------------------------- #

def parse_osv(text: str) -> Tuple[str, List[dict]]:
    """Файл .osv (импорт WinSplits): шапка «Version 1», «@NAME начало,ширина»,
    «@RESULT начало,ширина», «@SPLITS начало» (позиции с 1), строка-заголовок,
    группы «#М10 , 8 КП, 1.770 км», строки участников: имя, результат, перегоны —
    по КП и последний до финиша, каждый в поле из 6 знаков. Накопленное время
    складывается из перегонов; пропущенный перегон — дальше времени нет (null)."""
    lines = text.replace('\r', '').split('\n')
    pos = {}
    for ln in lines[:10]:
        m = re.match(r'@(NAME|RESULT|SPLITS)\s+(\d+)(?:\s*,\s*(\d+))?', ln.strip(), re.I)
        if m:
            pos[m.group(1).upper()] = (int(m.group(2)) - 1, int(m.group(3)) if m.group(3) else None)
    if not {'NAME', 'RESULT', 'SPLITS'} <= set(pos):
        raise Unsupported('OSV: нет шапки @NAME/@RESULT/@SPLITS')
    (ns, nw), (rs, rw), (ss, _) = pos['NAME'], pos['RESULT'], pos['SPLITS']
    body = [l for l in lines if not l.startswith(('@', 'Version'))]
    title = next((l.strip() for l in body if l.strip() and not l.startswith('#')), '')
    classes, cur = [], None
    for ln in body:
        if ln.startswith('#'):
            parts = [p.strip() for p in ln[1:].split(',')]
            m = re.match(r'(\d+)\s*КП', parts[1] if len(parts) > 1 else '', re.I)
            cur = OrderedDict([('name', parts[0]), ('controls', [None] * int(m.group(1)) if m else None),
                               ('results', [])])
            classes.append(cur)
            continue
        if cur is None or not ln.strip() or ln.strip() == title:
            continue
        name = ' '.join(ln[ns:ns + nw].split())
        res_raw = ln[rs:rs + (rw or 8)].strip()
        if not name:
            continue
        n = len(cur['controls']) if cur['controls'] is not None else None
        legs: List[Optional[int]] = []
        tail = ln[ss:]
        k = 0
        while k * 6 < len(tail.rstrip()):
            cell = tail[k * 6:(k + 1) * 6].strip()
            legs.append(seconds(cell) if cell else None)
            k += 1
        t = seconds(res_raw)
        r = OrderedDict([('name', name), ('status', 'OK' if t is not None else (status_of(res_raw) or 'NR')),
                         ('place', None), ('time', t)])
        acc: Optional[int] = 0
        cum = []
        for leg in legs:
            acc = acc + leg if acc is not None and leg is not None else None
            cum.append(acc)
        if n is None:
            n = len(cum) - 1 if cum else 0
            cur['controls'] = [None] * n
        if len(cum) == n + 1:
            r['splits'] = cum[:n]
        elif not cum:
            r['splits'] = [None] * n
        else:
            # перегонов должно быть КП + 1 (последний — до финиша); иначе какого нет
            # (или откуда лишний), не определить
            r['splits'] = [None] * n
            r['invalid'] = f'перегонов {len(cum)}, КП {n} (с финишем должно быть {n + 1})'
        cur['results'].append(r)
    classes = [c for c in classes if c['results']]
    if not classes:
        raise Unsupported('OSV: участников не найдено')
    return title, classes


# --------------------------------------------------------------------------- #
#  Выгрузка станций отметки (XLSX, orgeo.ru)                                    #
# --------------------------------------------------------------------------- #

ST_HEAD = ['place', 'team name', 'time', 'course', 'result', 'start st id']
ST_STATUS = {'OK': 'OK', 'DSQ': 'DSQ', 'DNF': 'DNF', 'DNS': 'DNS', 'MP': 'MP', 'NC': 'NC'}


def xlsx_table(data: bytes) -> List[list]:
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    return [[_cell(v) if v is not None else '' for v in row] for row in wb.worksheets[0].iter_rows(values_only=True)]


def parse_station_xlsx(rows: List[list]) -> Tuple[str, List[dict]]:
    """Выгрузка отметок станций (orgeo.ru, XLSX): заголовок «place, team name, time (или brief), course,
    result, start st id, Start time, st2, time2, …», в строке после стартовой станции —
    тройки «номер станции, время суток, перегон». Последняя — финишная станция.
    Накопленное время — сумма перегонов (время суток дано не везде с секундами).
    Результат (time/brief) может быть чистым — за вычетом нейтрализаций, а отметки —
    без вычета: тогда у участника пометка «время на КП больше результата»."""
    by_course: Dict[str, List[dict]] = OrderedDict()
    for row in rows[1:]:
        cells = [str(v).strip() for v in row]
        if len(cells) < 7 or not cells[1]:
            continue
        place, name, t_raw, course, status = cells[:5]
        trip = cells[7:]
        punches, acc = [], 0
        for k in range(0, len(trip) - 2, 3):
            code, leg = trip[k], trip[k + 2]
            if not code:
                break
            sec = seconds(re.sub(r'^\d{4}-\d\d-\d\d\s+', '', leg))
            acc = acc + sec if acc is not None and sec is not None else None
            punches.append([int(code) if code.isdigit() else code, acc])
        r = OrderedDict()
        r['name'] = ' '.join(name.split())
        st = ST_STATUS.get(status.upper(), 'NR')
        t = seconds(t_raw)
        r['status'] = st if t is not None or st != 'OK' else 'NR'
        r['place'] = int(place) if place.isdigit() and st == 'OK' else None
        r['time'] = t if r['status'] in ('OK', 'NC') else None
        r['punches'] = punches
        by_course.setdefault(course, []).append(r)
    # финишная станция — последняя у всех финишировавших; у остальных она снимается,
    # только если последняя отметка — на ней (у сошедших последняя — обычный КП)
    lasts = {r['punches'][-1][0] for res in by_course.values() for r in res if r['status'] == 'OK' and r['punches']}
    if len(lasts) != 1:
        raise Unsupported(f'XLSX станций: финишная станция не определяется (последние отметки: {sorted(map(str, lasts))[:5]})')
    fin = lasts.pop()
    for res in by_course.values():
        for r in res:
            if r['punches'] and r['punches'][-1][0] == fin:
                r['punches'].pop()
    classes = []
    for course, results in by_course.items():
        seqs = [[p[0] for p in r['punches']] for r in results if r['status'] == 'OK']
        controls = seqs[0] if seqs and all(sq == seqs[0] for sq in seqs) else None
        for r in results:
            if controls is not None and [p[0] for p in r['punches']] == controls:
                r['splits'] = [p[1] for p in r.pop('punches')]
        classes.append(OrderedDict([('name', course), ('controls', controls), ('results', results)]))
    if not classes:
        raise Unsupported('XLSX станций: участников не найдено')
    return '', classes


# --------------------------------------------------------------------------- #
#  Программа результатов рогейна (WRC, ERC, ЧР по рогейну)                       #
# --------------------------------------------------------------------------- #

RG_KEYS = {'place': ('место', 'place'), 'bib': ('номер', 'nr'), 'class': ('группа', 'class'),
           'name': ('название', 'name'), 'team': ('город', 'ctry', 'country', 'страна'),
           'members': ('участники', 'members'), 'tpp': ('время', 'time'), 'result': ('результат', 'result'),
           'course': ('дистанция', 'course')}
RG_CP_RE = re.compile(r'^(?:CP|КП|P|KP)\s*:?\s*(\d+)\s*\|\s*[\d:.]+\s*\|\s*(\d{1,3}:\d{2}:\d{2})')


def is_rogaine_table(text: str) -> bool:
    low = text[:200000].lower()
    return bool(re.search(r'>\s*(участники|members)\s*<', low) and re.search(r'>\s*(дистанция|course)\s*<', low)
                and re.search(r'(?:cp|кп|p)\s*:?\s*\d+\s*<', low))


def parse_rogaine_table(text: str) -> Tuple[str, List[dict]]:
    """Таблица программы результатов рогейна: «Место | Номер | Группа | Название | Город |
    Участники | Время Очки Штраф | Результат | Дистанция» (или Place | NR | Class | Name |
    Ctry | Members | Time Points Penalty | Result | Course). В «Дистанции» — вложенная
    таблица: «Старт | дата | время», затем «КП 11 | время суток | перегон | очки».
    Время от старта — сумма перегонов (у 24-часовых время суток идёт через полночь)."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(text, 'html.parser')
    title = ' '.join(soup.title.get_text(' ', strip=True).split()) if soup.title else ''
    col = None
    by_class: Dict[str, List[dict]] = OrderedDict()
    for tr in soup.find_all('tr'):
        if tr.find_parent('tr') is not None:
            continue                            # строки вложенной таблицы отметок
        cells = tr.find_all(['td', 'th'], recursive=False)
        texts = [c.get_text(' | ', strip=True) for c in cells]
        low = [t.lower().split(' | ')[0] for t in texts]
        if 'members' in low or 'участники' in low:
            col = {}
            for key, words in RG_KEYS.items():
                for i, t in enumerate(low):
                    if t in words and key not in col:
                        col[key] = i
            continue
        if col is None or 'course' not in col or len(cells) <= col['course']:
            continue

        def get(key):
            i = col.get(key)
            return ' '.join(texts[i].replace(' | ', ' ').split()) if i is not None and i < len(texts) else ''
        r = OrderedDict()
        r['name'] = get('name')
        if not r['name']:
            continue
        if get('team'):
            r['team'] = get('team')
        if col.get('members') is not None:
            r['members'] = [m.strip() for m in texts[col['members']].split(' | ') if m.strip()]
        if get('bib'):
            r['bib'] = get('bib')
        tpp = texts[col['tpp']].split(' | ') if col.get('tpp') is not None else []
        t = seconds(tpp[0]) if tpp else None
        r['status'] = 'OK' if t is not None else (status_of(' '.join(tpp)) or 'NR')
        p = get('place')
        r['place'] = int(p) if p.isdigit() else None
        r['time'] = t
        res = get('result')
        if re.fullmatch(r'-?\d+', res):
            r['points'] = int(res)
        if len(tpp) > 2 and re.fullmatch(r'-?\d+', tpp[2].strip()) and int(tpp[2]):
            r['penalty'] = abs(int(tpp[2]))           # штраф — число снятых очков
        punches, acc = [], 0
        for c in cells[col['course']].find_all('td'):
            m = RG_CP_RE.match(c.get_text(' | ', strip=True))
            if m:
                leg = seconds(m.group(2))
                acc = acc + leg if acc is not None and leg is not None else None
                punches.append([int(m.group(1)), acc])
        r['punches'] = punches
        by_class.setdefault(get('class'), []).append(r)
    classes = [OrderedDict([('name', k), ('controls', None), ('results', v)]) for k, v in by_class.items()]
    if not classes:
        raise Unsupported('рогейн: строк команд не найдено')
    return title, classes


# --------------------------------------------------------------------------- #
#  Orgeo (JSON трансляции, полный протокол дня)                                 #
# --------------------------------------------------------------------------- #

OG_STATUS = {'0': 'OK', '1': 'MP', '2': 'OT', '8': 'DNS', '21': 'MP'}   # поле otm; подпись — otm_name
OG_WORDS = [(re.compile(r'не\s*старт', re.I), 'DNS'), (re.compile(r'сош', re.I), 'DNF'),
            (re.compile(r'КВ|контр', re.I), 'OT'), (re.compile(r'дискв', re.I), 'DSQ'),
            (re.compile(r'сня|отмет', re.I), 'MP')]


def is_orgeo(text: str) -> bool:
    head = text[:3000].lstrip()
    return head.startswith('{') and '"event_id"' in head and '"finish"' in text[:200000]


def og_punches(r: dict) -> List[List[Optional[int]]]:
    """Отметки участника: [[код, накопленное время, с]] без финиша. spl бывает двух видов:
    новый — «перегон|код|перегон|код|…|перегон|FIN|» (перегон от предыдущей отметки;
    пустой — отметки нет); старый (2014) — hex: по 14 знаков на отметку, в них время
    суток в секундах (знаки 8–11) и код КП (12–13); время от старта — минус start."""
    spl = (r.get('spl') or '').strip()
    out: List[List[Optional[int]]] = []
    if not spl:
        return out
    if '|' in spl:
        parts = spl.split('|')
        acc: Optional[int] = 0
        for i in range(0, len(parts) - 1, 2):
            leg, code = parts[i].strip(), parts[i + 1].strip()
            if code.upper() == 'FIN':
                break
            sec = seconds(leg)
            if sec is None:
                out.append([int(code) if code.isdigit() else code or None, None])
                continue
            acc = acc + sec if acc is not None else None
            out.append([int(code) if code.isdigit() else code or None, acc])
        return out
    if re.fullmatch(r'[0-9a-fA-F]+', spl) and len(spl) % 14 == 0:
        start = seconds(r.get('start') or '')
        for i in range(0, len(spl), 14):
            ch = spl[i:i + 14]
            tod, code = int(ch[8:12], 16), int(ch[12:14], 16)
            t = (tod - start) % 86400 if start is not None else None
            out.append([code, t])
        return out
    raise Invalid('orgeo: непонятный формат spl: ' + spl[:40])


def og_leg_punches(r: dict, leg_time: Optional[int]) -> List[List[Optional[int]]]:
    """Отметки этапа эстафеты orgeo: spl «перегон|код|…» от старта этапа. Перегон больше времени
    этапа (в протоколах бывают времена суток станции: «11:47:44») — не верен: время этой и
    следующих отметок не известно (null), коды остаются."""
    out: List[List[Optional[int]]] = []
    spl = (r.get('spl') or '').strip()
    if '|' not in spl:
        return og_punches(r) if spl else out
    parts = spl.split('|')
    acc: Optional[int] = 0
    for i in range(0, len(parts) - 1, 2):
        seg, code = parts[i].strip(), parts[i + 1].strip()
        if code.upper() == 'FIN':
            break
        sec = seconds(seg)
        if sec is None or (leg_time is not None and sec > leg_time):
            acc = None
        elif acc is not None:
            acc += sec
        out.append([int(code) if code.isdigit() else code or None, acc])
    return out


def parse_orgeo_relay(d: dict) -> Tuple[str, List[dict]]:
    """Эстафета orgeo (is_relay): в finish по строке на этап — relay (номер команды), lap (этап),
    finish — время команды после этапа, place — место команды, spl — отметки этапа. Время этапа —
    разница с предыдущим этапом команды. Команды по месту, этапы по порядку; place у этапа — null,
    место команды — team_place, отметки (punches) — от старта этапа (как в эстафетах WinOrient)."""
    groups: Dict[str, Dict[str, List[dict]]] = OrderedDict()
    for r in d.get('finish') or []:
        groups.setdefault(str(r.get('dist') or ''), OrderedDict()).setdefault(str(r.get('relay') or ''), []).append(r)
    classes = []
    for gname, teams in groups.items():
        def tkey(item):
            legs = item[1]
            p = next((x.get('place') for x in legs if isinstance(x.get('place'), int)), None)
            ok = all(str(x.get('r_otm') or '0') == '0' for x in legs)
            return (0 if p and ok else 1, p or 0)
        rows = []
        for _, legs in sorted(teams.items(), key=tkey):
            legs = sorted(legs, key=lambda x: int(x.get('lap') or 0) if str(x.get('lap') or '').isdigit() else 0)
            team_ok = all(str(x.get('r_otm') or '0') == '0' for x in legs)
            prev: Optional[int] = 0
            for x in legs:
                o = OrderedDict()
                o['name'] = ' '.join(str(x.get('name') or '').split())
                if re.fullmatch(r'\d{4}', str(x.get('year') or '')):
                    o['year'] = int(x['year'])
                if x.get('team'):
                    o['team'] = ' '.join(str(x['team']).split())
                if x.get('number'):
                    o['bib'] = str(x['number'])
                cum = seconds(x.get('finish') or '')
                otm = str(x.get('otm') if x.get('otm') is not None else '')
                st = OG_STATUS.get(otm) if otm else None
                if st is None or otm != '0' and x.get('otm_name'):
                    st = next((s for rx, s in OG_WORDS if rx.search(x.get('otm_name') or '')), st or 'NR')
                if st == 'OK' and not cum:
                    st = 'NR'
                if not otm and not cum and not (x.get('spl') or '').strip():
                    st = 'DNS'                  # этап не бежали (запасной, команда из двух этапов)
                if st == 'OK' and str(x.get('out_of_competition') or '0') not in ('0', ''):
                    st = 'NC'
                leg_t = cum - prev if st in ('OK', 'NC') and cum and prev is not None and cum >= prev else None
                o['status'] = st
                o['place'] = None
                o['time'] = leg_t
                o['leg'] = int(x['lap']) if str(x.get('lap') or '').isdigit() else None
                o['team_time'] = cum if st in ('OK', 'NC') and cum else None
                p = x.get('place')
                o['team_place'] = p if isinstance(p, int) and p > 0 and team_ok and st != 'DNS' else None
                o['punches'] = og_leg_punches(x, leg_t)
                prev = cum if st in ('OK', 'NC') and cum else None
                rows.append(o)
        classes.append(OrderedDict([('name', gname), ('controls', None), ('results', rows)]))
    if not any(o['time'] is not None for c in classes for o in c['results']):
        raise Unsupported('orgeo: в эстафете нет результатов')
    return '', classes


def parse_orgeo(text: str) -> Tuple[str, List[dict]]:
    """JSON трансляции orgeo: finish — [участники] (полный протокол дня, sync_results.py
    с 18.12.2026). Старый ответ top_mans ({группа: [участники]}, не больше 16 в группе) не
    разбирается. Места в JSON нет — считается по результату среди OK. Дистанция группы —
    самая частая последовательность КП у финишировавших (если она у половины из них и
    больше); у кого отметки другие — punches. Рогейн (has_score) — очки и punches."""
    d = json.loads(text)
    fin = d.get('finish')
    if isinstance(fin, dict) or d.get('dist') == 'top_mans':
        raise Unsupported('orgeo: в JSON трансляции только первые 16 участников группы (top_mans)')
    if not isinstance(fin, list):
        raise Unsupported('orgeo: в JSON нет списка участников')
    if d.get('is_relay'):
        return parse_orgeo_relay(d)
    score = bool(d.get('has_score'))
    groups: Dict[str, List[dict]] = OrderedDict()
    for r in fin:
        groups.setdefault(str(r.get('dist') or ''), []).append(r)
    classes = []
    for gname, items in groups.items():
        rows = []
        for r in items:
            o = OrderedDict()
            o['name'] = ' '.join(str(r.get('name') or '').split())
            if re.fullmatch(r'\d{4}', str(r.get('year') or '')):
                o['year'] = int(r['year'])
            if r.get('team'):
                o['team'] = ' '.join(str(r['team']).split())
            if r.get('number'):
                o['bib'] = str(r['number'])
            t = seconds(r.get('finish') or '')
            otm = str(r.get('otm') if r.get('otm') is not None else '0')
            st = OG_STATUS.get(otm)
            if st is None or otm != '0' and r.get('otm_name'):
                st = next((s for rx, s in OG_WORDS if rx.search(r.get('otm_name') or '')), st or 'NR')
            if st == 'OK' and t is None:
                st = 'DNS' if not r.get('spl') else 'NR'
            if st == 'OK' and str(r.get('out_of_competition') or '0') not in ('0', ''):
                st = 'NC'
            o['status'] = st
            o['place'] = None
            o['time'] = t if st in ('OK', 'NC') else None
            if score:
                for k, key in (('score', 'points'), ('penalty', 'penalty')):
                    v = str(r.get(k) if r.get(k) is not None else '')
                    if re.fullmatch(r'-?\d+', v):
                        o[key] = abs(int(v)) if key == 'penalty' else int(v)
                if o.get('penalty') == 0:
                    del o['penalty']
            if r.get('otm_name') and st not in ('OK', 'MP', 'DNS', 'OT'):
                o['info'] = r['otm_name']
            o['_p'] = og_punches(r)
            rows.append(o)
        # места: по очкам (рогейн), иначе по времени; одинаковый результат — одно место
        ok = [o for o in rows if o['status'] == 'OK' and o['time'] is not None]
        key = (lambda o: (-o.get('points', 0), o['time'])) if score else (lambda o: o['time'])
        ok.sort(key=key)
        for i, o in enumerate(ok):
            o['place'] = ok[i - 1]['place'] if i and key(ok[i - 1]) == key(o) else i + 1
        rank = {id(o): i for i, o in enumerate(ok)}
        rows.sort(key=lambda o: (rank.get(id(o), len(ok)), o['status'] != 'NC', o['name']))
        controls = None
        if not score:
            seqs = Counter(tuple(c for c, _ in o['_p']) for o in ok if o['_p'])
            if seqs:
                seq, n = seqs.most_common(1)[0]
                if n * 2 >= sum(seqs.values()):
                    controls = list(seq)
        for o in rows:
            p = o.pop('_p')
            if controls is not None and [c for c, _ in p] == controls:
                o['splits'] = [t for _, t in p]
            elif controls is not None and not p:
                o['splits'] = [None] * len(controls)
            else:
                o['punches'] = p
        classes.append(OrderedDict([('name', gname), ('controls', controls), ('results', rows)]))
    if not any(o['time'] is not None or o.get('splits') or o.get('punches') for c in classes for o in c['results']):
        raise Unsupported('orgeo: в JSON нет ни результатов, ни отметок (старт не состоялся или данные не загружены)')
    return '', classes


# --------------------------------------------------------------------------- #
#  Orgeo: страница ФСОР rufso.orgeo.ru/result/view/<событие>/s/<день> (HTML)     #
# --------------------------------------------------------------------------- #
# Одна таблица (class table_fin): «П/п, Фамилия имя, №, Год, Квал., Команда, Результат, Отставан, Место, Старт»,
# дальше КП; группа — строка tr_group. Ячейка КП: перегон, отставание, (место) и «кп72», второй строкой —
# накопленное время. Кода нет, если в этой колонке он у всей группы один. В протоколах 2015 года в ячейке
# только перегон и код: «00:01:28 (32)», «(-83)» — КП по выбору. Сплитов может не быть — только результаты.

OGH_TABLE_RE = re.compile(r'<table class="table table_fin.*?</table>', re.S)
OGH_FIXED = 10          # колонок до КП
OGH_OLD_RE = re.compile(r'([\d:]*)\s*\(-?(\d+)\)')


def parse_orgeo_html(text: str) -> Tuple[str, List[dict]]:
    m = OGH_TABLE_RE.search(text)
    if not m:
        raise Unsupported('программа Orgeo: на странице нет таблицы протокола')
    head, _, body = m.group(0).partition('</thead>')
    names = [' '.join(plain_text(x).split()) for x in re.findall(r'<th\b[^>]*>(.*?)</th>', head, re.S)[:OGH_FIXED]]
    if names != ['П/п', 'Фамилия, имя', '№', 'Год', 'Квал.', 'Команда', 'Результат', 'Отставан', 'Место', 'Старт']:
        raise Unsupported('программа Orgeo: незнакомые колонки таблицы')
    hm = re.search(r'<h1[^>]*>(.*?)</h1>', text, re.S)
    title = re.sub(r'^Результаты\s+', '', ' '.join(plain_text(hm.group(1)).split())) if hm else ''
    classes: List[dict] = []
    for tr in re.findall(r'<tr\b.*?</tr>', body, re.S):
        gm = re.match(r"<tr\s+class='tr_group", tr)
        if gm:
            gname = ' '.join(plain_text(re.sub(r'<small>.*?</small>', '', tr, flags=re.S)).split())
            classes.append(OrderedDict([('name', re.sub(r'^Группа\s+', '', gname)), ('controls', None), ('results', [])]))
            continue
        cells = re.findall(r'<td\b[^>]*>(.*?)</td>', tr, re.S)
        if len(cells) < OGH_FIXED or not classes:
            continue
        v = [' '.join(plain_text(x.replace('<br>', ' ')).split()) for x in cells[:OGH_FIXED]]
        o = OrderedDict([('name', v[1])])
        if re.fullmatch(r'\d{4}', v[3]):
            o['year'] = int(v[3])
        for k, x in (('team', v[5]), ('bib', v[2]), ('rank', v[4])):
            if x:
                o[k] = x
        t = seconds(re.sub(r'[,.]\d+$', '', v[6]))
        o['status'] = 'OK' if t is not None else next((s for rx, s in OG_WORDS if rx.search(v[6])), None) \
            or status_of(v[6]) or 'NR'
        o['place'] = int(v[8]) if v[8].isdigit() and t is not None else None
        o['time'] = t
        punches: List[List[Optional[int]]] = []
        acc: Optional[int] = 0
        for c in cells[OGH_FIXED:]:
            parts = [' '.join(plain_text(x).split()) for x in c.split('</div>')]
            old = OGH_OLD_RE.fullmatch(parts[0])
            if old:
                leg = seconds(old.group(1))
                acc = acc + leg if acc is not None and leg is not None else None
                punches.append([int(old.group(2)), acc])
            elif len(parts) > 1 and parts[1]:
                cm = re.search(r'кп(\d+)', parts[0])
                sec = seconds(parts[1].split()[0])      # бывает с лишними сутками: «24:15:15» вместо «15:15»
                punches.append([int(cm.group(1)) if cm else None, sec % 86400 if sec is not None else None])
        if t is not None and punches and punches[-1][1] is not None and punches[-1][1] <= t:
            for x in punches[:-1]:      # больше результата, а дальше снова верно — сбились часы станции на этом КП
                if x[1] is not None and x[1] > t:
                    x[1] = None
        o['_p'] = punches
        classes[-1]['results'].append(o)
    classes = [c for c in classes if c['results']]
    if not classes:
        raise Unsupported('программа Orgeo: в таблице нет участников')
    if not RES_MODE and not any(o['_p'] for c in classes for o in c['results']):
        raise Unsupported('программа Orgeo: на странице только результаты, времён на КП нет')
    for c in classes:
        ok = [o for o in c['results'] if o['status'] == 'OK']
        if not any(o['place'] for o in ok):         # мест в протоколе нет — по времени, как в JSON orgeo
            for i, o in enumerate(sorted(ok, key=lambda o: o['time'])):
                o['place'] = i + 1 if not i or o['time'] != prev['time'] else prev['place']
                prev = o
        seqs = Counter(tuple(k for k, _ in o['_p']) for o in ok if o['_p'])
        if seqs:                                    # дистанция — самая частая последовательность КП
            seq, n = seqs.most_common(1)[0]
            if n * 2 >= sum(seqs.values()):
                c['controls'] = list(seq)
        for o in c['results']:
            p = o.pop('_p')
            if c['controls'] is not None and [k for k, _ in p] == c['controls']:
                o['splits'] = [x for _, x in p]
            elif c['controls'] is not None and not p:
                o['splits'] = [None] * len(c['controls'])
            else:
                o['punches'] = p
    return title, classes


# --------------------------------------------------------------------------- #
#  PDF: протокол SportOrg, распечатанный из браузера                           #
# --------------------------------------------------------------------------- #

SOP_HEAD_RE = re.compile(r'^\s*№\s{2,}Фамилия,\s*имя\b')
SOP_GROUP_RE = re.compile(r'^\s*([^\s,][^,]{0,40}?)(?:\s+Контрольное\s+время\s+\d+\s*мин\w*\.?)?\s*,\s*(?:\d+\s*КП\b|\d+(?:[.,]\d+)?\s*км\b)')
# тот же протокол SportOrg, сохранённый через Word, без подписи программы (kfso.ru 2024: 240315sv-res.pdf)
SOP_WORD_RE = re.compile(r'^\s*№\s{2,}Фамилия,\s*имя\s{2,}Коллектив\s+ГР\s+Разряд\s+Номер\s+Результат\s+Отставание\s+Место\s*$')
SOP_TIME_RE = re.compile(r'^(\d{1,2}:\d{2}:\d{2}|\d{1,4}:\d{2})(?:\s*\(\s*\d+\s*\))?$')
SOP_CELL_RE = re.compile(r'\S+(?: \S+)*')           # ячейка — текст без двух пробелов подряд
SOP_COLS = {'№': 'no', 'фамилия, имя': 'name', 'коллектив': 'team', 'субъект рф': 'team', 'гр': 'year', 'разряд': 'rank',
            'номер': 'bib', 'результат': 'result', 'отставание': 'gap', 'место': 'place',
            'ком. рез-т': 'team_time', 'ком.рез-т': 'team_time'}


def fix_tounicode(page) -> None:
    """Ghostscript 8 (PDFCreator, o-site 2010): у шрифта с /Differences из имён глифов (afii10017 …)
    таблица /ToUnicode неверная — дефис читается как «Ш», тире как «Ф» («ALKOШSTOP», «51Фй»).
    Если все имена в /Differences известны (и среди них кириллица afii), таблица /ToUnicode
    убирается (только в памяти): pypdf берёт буквы по именам глифов, как pdftotext."""
    try:
        from pypdf._codecs.adobe_glyphs import adobe_glyphs
        from pypdf.generic import NameObject
        fonts = page['/Resources']['/Font'].get_object()
    except Exception:
        return
    for f in fonts.values():
        try:
            f = f.get_object()
            enc = f.get('/Encoding')
            enc = enc.get_object() if enc is not None else None
            diffs = [str(x) for x in (enc.get('/Differences') or []) if not isinstance(x, int)] \
                if hasattr(enc, 'get') else []
            if '/ToUnicode' in f and diffs and any(x.startswith('/afii100') for x in diffs) \
                    and all(x in adobe_glyphs for x in diffs):
                del f[NameObject('/ToUnicode')]
        except Exception:
            continue


def pdf_forms_text(reader, page) -> str:
    """Текст страницы, нарисованной формой (Form XObject: Word → PDF, Универсиада 2020): режим layout
    pypdf в формы не заходит — форма читается как отдельная страница (свои ресурсы и рамка)."""
    try:
        import pypdf
        from pypdf.generic import NameObject
        xo = page['/Resources'].get('/XObject')
        xo = xo.get_object() if xo is not None else {}
    except Exception:
        return ''
    out = []
    for k in list(xo.keys()):
        try:
            v = xo[k].get_object()
            if v.get('/Subtype') != '/Form' or '/Resources' not in v:
                continue
            w = pypdf.PageObject(pdf=reader)
            w[NameObject('/Type')] = NameObject('/Page')
            w[NameObject('/Resources')] = v['/Resources']
            w[NameObject('/MediaBox')] = v.get('/BBox') or page.mediabox
            w[NameObject('/Contents')] = xo.raw_get(k)
            out.append(w.extract_text(extraction_mode='layout') or '')
        except Exception:
            continue
    return '\n'.join(out)


def pdf_text(data: bytes) -> str:
    """Текст PDF с сохранением расположения (pypdf, extraction_mode='layout'): колонки таблицы
    стоят на тех же позициях строки, что и заголовки колонок."""
    try:
        import pypdf
    except ImportError:
        raise Unsupported('PDF: нужен pypdf (pip install pypdf)')
    import logging
    logging.getLogger('pypdf').setLevel(logging.ERROR)
    try:
        reader = pypdf.PdfReader(io.BytesIO(data), strict=False)
        pages = []
        for p in reader.pages:
            if '/Contents' not in p:        # пустая страница (Excel): режим layout на ней падает (KeyError)
                continue
            fix_tounicode(p)
            t = p.extract_text(extraction_mode='layout') or ''
            if len(t.split()) < 30:
                t += pdf_forms_text(reader, p)
            pages.append(t)
        # шрифт без таблицы ToUnicode (Ghostscript 8, o-site 2013): pypdf отдаёт имена глифов «/uni041A»
        pages = [re.sub(r'/uni([0-9A-Fa-f]{4})', lambda m: chr(int(m.group(1), 16)), x) for x in pages]
    except TypeError:
        raise Unsupported('PDF: нужен pypdf новее 4.0 (pip install -U pypdf)')
    except Exception as e:                  # битый файл
        raise Unsupported(f'PDF не читается: {type(e).__name__}')
    return '\n'.join(pages)


def is_sportorg_pdf(text: str) -> bool:
    return bool(re.search(r'sportorg', text, re.I)) and any(SOP_HEAD_RE.match(x) for x in text.splitlines())


def sop_cells(line: str) -> List[Tuple[int, str]]:
    return [(m.start(), m.group()) for m in SOP_CELL_RE.finditer(line)]


def sop_header(line: str) -> List[Tuple[int, str]]:
    """Колонки заголовка: [(позиция, ключ)]; КП — код числом, финиш — 'F'."""
    cols = []
    for pos, t in sop_cells(line):
        k = t.strip().lower()
        if k in SOP_COLS:
            cols.append((pos, SOP_COLS[k]))
        elif t.isdigit():
            cols.append((pos, int(t)))
        elif t.upper() == 'F':
            cols.append((pos, 'F'))
        else:                               # неизвестная колонка — своё имя, чтобы не сдвигать соседей
            cols.append((pos, '?' + k))
    if any(k == '?пролог' for _, k in cols):    # комбинация: результат — сумма пролога и финала
        cols = [(p, 'result' if k == '?сумма' else k) for p, k in cols]
    return cols


def sop_split(line: str, cols: List[Tuple[int, str]]) -> List[Tuple[object, str]]:
    """Ячейки строки -> [(колонка, текст)]: колонка — ближайшая по позиции начала (текст в
    ячейках выровнен влево, как заголовки)."""
    out = []
    for pos, t in sop_cells(line):
        best = min(cols, key=lambda c: abs(c[0] - pos))
        if abs(best[0] - pos) > 6:          # не под колонкой — не наша ячейка
            best = max((c for c in cols if c[0] <= pos), key=lambda c: c[0], default=best)
        out.append((best[1], t))
    return out


def sop_time(t: str) -> Optional[int]:
    m = SOP_TIME_RE.match(t.strip())
    return seconds(m.group(1)) if m else None


def parse_sportorg_pdf(text: str) -> Tuple[str, List[dict]]:
    """Протокол SportOrg «со сплитами», сохранённый из браузера в PDF (o-site.spb.ru
    выкладывает такие). Текст берётся с расположением (pdf_text): у каждой группы
    строка «Ж10, 7 КП, 1.8 км», заголовок «№ Фамилия, имя … Место 31 35 … F» (на новой
    странице повторяется). Строка участника: поля и в колонках КП — время перегона (место);
    следующая строка — только времена в колонках КП: накопленное время (место). У снятых
    ячейки после ошибки пустые — поэтому времена привязываются к колонкам по позиции, а не
    по порядку. Без колонок КП (протокол результатов) — только результаты."""
    lines = text.splitlines()
    title = ''
    classes: List[dict] = []
    cls, cols, row, row_times = None, None, None, None
    leg, above = 0, ''

    def close_row():
        nonlocal row, row_times
        if row is None:
            return
        r, legs = row
        cums = row_times or {}
        # какая строка — накопленные: та, где финиш равен результату (иначе вторая)
        if r['time'] is not None and legs.get('F') == r['time'] and cums.get('F') != r['time']:
            legs, cums = cums, legs
        if cls['controls'] is not None:
            splits: List[Optional[int]] = []
            for code in cls['controls']:
                splits.append(cums.get(code))
            if not cums and legs:           # строки накопленных нет — сложить перегоны (без пропусков)
                acc, splits = 0, []
                for code in cls['controls']:
                    if legs.get(code) is None:
                        acc = None
                    acc = acc + legs[code] if acc is not None else None
                    splits.append(acc)
            r['splits'] = splits
        cls['results'].append(r)
        row, row_times = None, None

    for line in lines:
        if not line.strip():
            continue
        prev, above = above, line.strip()
        if re.match(r'\s*\d+\s+лист,\s*всего\s+листов', line):
            # «ЖЕНЩИНЫ», а строкой ниже — «1 лист, всего листов 2  Контрольное время 180 мин, 15 КП, 9,0 км»
            if re.search(r'\d\s*КП\b', line) and RLP_GROUP_RE.match(prev):
                close_row()
                cls = OrderedDict([('name', prev), ('controls', None), ('results', [])])
                classes.append(cls)
                cols = None
            continue
        if re.search(r'ПО\s+SportOrg\s+v|Квалификационный\s+уровень', line):     # под таблицей
            close_row()
            continue
        if SOP_HEAD_RE.match(line):         # заголовок таблицы (и его повтор на новой странице)
            cols = sop_header(line)
            if cls is not None and cls['controls'] is None and cls['results'] == [] and not cls.get('_seen'):
                codes = [c for _, c in cols if isinstance(c, int)]
                cls['controls'] = codes if codes else None
                cls['_coded'] = bool(codes)
            if cls is not None:
                cls['_seen'] = True
            continue
        g = SOP_GROUP_RE.match(line)
        if g and not re.match(r'^\s*\d', line):
            close_row()
            cls = OrderedDict([('name', g.group(1).strip()), ('controls', None), ('results', [])])
            classes.append(cls)
            cols = None
            continue
        if cls is None or cols is None:
            if not title and line.strip() and not classes:
                title = ' '.join(line.split())
            continue
        cells = sop_split(line, cols)
        if not cells:
            continue
        kinds = {k for k, _ in cells}
        times = {k: sop_time(t) for k, t in cells if isinstance(k, int) or k == 'F'}
        relay = any(c == 'team_time' for _, c in cols)
        if relay and kinds == {'no'} and re.fullmatch(r'\d+', cells[0][1]):
            close_row()                         # эстафета: строка «N» — команда, под ней этапы
            leg = 0
            continue
        if relay and cells[0][0] == 'name':
            close_row()
            leg += 1
            f = OrderedDict()
            for k, v in cells:
                if isinstance(k, str) and not k.startswith('?'):
                    f[k] = (f[k] + ' ' + v) if k in f else v
            r = OrderedDict()
            r['name'] = ' '.join(f.get('name', '').split())
            if re.fullmatch(r'\d{4}', f.get('year', '')):
                r['year'] = int(f['year'])
            for k in ('team', 'bib', 'rank'):
                if f.get(k):
                    r[k] = f[k]
            tm = seconds(f.get('result', ''))
            place = f.get('place', '')
            r['status'] = ('NC' if status_of(place) == 'NC' else 'OK') if tm is not None else \
                (rule_status(f.get('result', '')) or status_of(f.get('result', '')) or 'NR')
            r['place'] = None
            r['time'] = tm
            r['leg'] = leg
            r['team_time'] = seconds(f.get('team_time', ''))
            r['team_place'] = int(place) if place.isdigit() else None
            cls['results'].append(r)
            continue
        if cells[0][0] == 'no' and re.fullmatch(r'\d+', cells[0][1]) and 'name' in kinds:
            close_row()
            f = OrderedDict()
            for k, t in cells:
                if isinstance(k, str) and not k.startswith('?') and k != 'F':
                    f[k] = (f[k] + ' ' + t) if k in f else t
            r = OrderedDict()
            r['name'] = ' '.join(f.get('name', '').split())
            ym = re.match(r'(.*\D)((?:19|20)\d\d)$', f.get('team', ''))
            if ym and not f.get('year'):        # длинный коллектив вплотную к году: «Респ. Башкортостан2006»
                f['team'], f['year'] = ym.group(1).strip(), ym.group(2)
            if re.fullmatch(r'\d{4}', f.get('year', '')):
                r['year'] = int(f['year'])
            if f.get('team'):
                r['team'] = f['team']
            if f.get('bib'):
                r['bib'] = f['bib']
            if f.get('rank'):
                r['rank'] = f['rank']
            res, place = f.get('result', ''), f.get('place', '')
            t = seconds(re.sub(r'\s*\(\d+\)$', '', res))       # «01:21:35 (2)» — сумма двух гонок
            st = status_of(place) or ('OK' if t is not None else rule_status(res) or status_of(res) or 'NR')
            if st == 'OK' and t is None:
                st = 'NR'
            if f.get('result') and any(k == '?пролог' for _, k in cols):
                # комбинация: «00:39:32 (1)  00:39:32  п.п.3.13.12.2» — одна гонка из двух не зачтена
                bad = next((x for x in (rule_status(v) for k, v in cells if k in ('?пролог', '?финал')) if x), None)
                st = bad or ('NR' if st == 'OK' and not place.isdigit() else st)
            r['status'] = st
            r['place'] = int(place) if place.isdigit() and st == 'OK' else None
            r['time'] = t if st in ('OK', 'NC') else None
            row, row_times = (r, {k: v for k, v in times.items() if v is not None}), None
            continue
        if row is not None and row_times is None and kinds <= set(times) and \
                all(v is not None for v in times.values()):
            row_times = {k: v for k, v in times.items() if v is not None}
            continue
        if row is not None and row_times is None and kinds <= {'name', 'team'}:
            for k, t in cells:                  # перенос длинного имени или коллектива
                row[0][k] = (row[0].get(k, '') + ' ' + t).strip()
            continue
    close_row()
    out = []
    for c in classes:
        c.pop('_seen', None)
        coded = c.pop('_coded', False)
        if not c['results']:
            continue
        if not coded and not RES_MODE:
            continue
        if coded and not RES_MODE and not any(any(v is not None for v in r.get('splits') or [])
                                              for r in c['results']):
            continue
        if not coded:
            c['controls'] = None
            for r in c['results']:
                r.pop('splits', None)
        out.append(c)
    if not out:
        raise Unsupported('SportOrg (PDF): в протоколе нет результатов' if RES_MODE else
                          'SportOrg (PDF): в протоколе нет времён на КП')
    return title, out


# --------------------------------------------------------------------------- #
#  PDF: официальный протокол из Word (o-site: *_ofrez.pdf, *_resof.pdf)        #
# --------------------------------------------------------------------------- #

OFP_HEAD_RE = re.compile(r'^\s*№\s*(?:п/\s*п?\s+)?Фамилия,\s*имя\b.*Результат', re.I)   # «№п/» + «п» строкой ниже
OFP_GROUP_RE = re.compile(r'^\s*(\S.*?)\s*,\s*\d+\s*КП\b')
OFP_QUAL = r'(?:МСМК|ЗМС|КМС|МС|IIIю|IIю|Iю|III|II|I|б/р|[123]ю)'
OFP_ROW_RE = re.compile(r'^\s*(\d+)\s+(\S.*?)\s+(?:(' + OFP_QUAL + r')\s+)?(\d{1,5})\s+(?:(\d{4})\s+)?(\S.*?)\s*$')   # год бывает пуст
# после результата бывают «Отставание» (+01:24) и «Очки» (100, «*») — Универсиада 2024
# в общем старте время бывает с сотыми («00:53:50,85», Ярославль 2025) — они отбрасываются
OFP_RESULT_RE = re.compile(r'^(\d{1,2}:\d{2}:\d{2})(?:[,.]\d{1,3})?(?:\s*\+\d{1,2}:\d{2}(?::\d{2})?)?(?:\s+(\d+|в/?к))?(?:\s+(?:\d+|\*))?$',
                           re.I)
# Пункт правил вида спорта (приказ Минспорта № 403, 2017) вместо результата в протоколе:
#   3.13.12.2 — нет отметки КП или нарушен порядок: результат аннулирован;
#   5.4.7     — превышено контрольное время;
#   7.2.6     — не стартовал.
RULE_STATUS = {'3.13.12.2': 'MP', '5.4.7': 'OT', '7.2.6': 'DNS',
               '2.6.10': 'MP'}         # прежние правила (протоколы 2016): снят — предположительно


def rule_status(text: str) -> Optional[str]:
    """Статус по ссылке на пункт правил («п.7.2.6», «п.п.3.13.12.2»), иначе None."""
    m = re.search(r'(?<!\d)(\d+(?:\.\d+)+)(?!\d)', text or '')
    return RULE_STATUS.get(m.group(1)) if m else None


def pdf_plain(data: bytes) -> str:
    """Простой текст PDF (pypdf): в протоколах из Word колонки разделены пробелами как есть."""
    try:
        import pypdf
    except ImportError:
        raise Unsupported('PDF: нужен pypdf (pip install pypdf)')
    import logging
    logging.getLogger('pypdf').setLevel(logging.ERROR)
    try:
        reader = pypdf.PdfReader(io.BytesIO(data), strict=False)
        return '\n'.join(p.extract_text() or '' for p in reader.pages)
    except Exception as e:
        raise Unsupported(f'PDF не читается: {type(e).__name__}')


def is_official_pdf(text: str) -> bool:
    return bool(re.search(r'ПРОТОКОЛ\s+(?:ПРЕДВАРИТЕЛЬНЫХ\s+)?РЕЗУЛЬТАТОВ', text)) \
        and any(OFP_HEAD_RE.match(x) for x in text.splitlines())


def ofp_title(lines: List[str]) -> str:
    """Заголовок протокола: строки над «ПРОТОКОЛ РЕЗУЛЬТАТОВ» (до строки с организатором) и строка под ним."""
    title_parts: List[str] = []
    for i, ln in enumerate(lines):
        if re.search(r'ПРОТОКОЛ\s+(?:ПРЕДВАРИТЕЛЬНЫХ\s+)?РЕЗУЛЬТАТОВ', ln):
            j = i - 1
            while j >= 0 and lines[j].strip() and not re.search(r'Комитет|ГАУ|федерация', lines[j], re.I):
                title_parts.insert(0, ' '.join(lines[j].split()))
                j -= 1
            while j >= 0 and not lines[j].strip():
                j -= 1
            while j >= 0 and lines[j].strip() and not re.search(r'Комитет|ГАУ|федерация', lines[j], re.I):
                title_parts.insert(0, ' '.join(lines[j].split()))
                j -= 1
            nxt = next((' '.join(x.split()) for x in lines[i + 1:i + 4] if x.strip()), '')
            if nxt and not re.search(r'судья|секретар', nxt, re.I):   # o-site 2010: под заголовком — судьи
                title_parts.append(nxt)
            break
    return '. '.join(title_parts)


def parse_official_pdf(text: str) -> Tuple[str, List[dict]]:
    """Официальный протокол результатов (Word → PDF): группа «Девочки (до 11 лет), 6 КП, 1,2 км, …»,
    заголовок «№п/п Фамилия, имя Коллектив Квал Номер ГР Результат Место», строки участников.
    Колонки разбираются с конца строки: место, результат (время или пункт правил), год, номер,
    квалификация; что осталось — имя и коллектив: они разделены двумя пробелами, а нет —
    имя — первые два слова. Сплитов нет — только для секции res."""
    lines = text.splitlines()
    title = ofp_title(lines)
    classes: List[dict] = []
    cls = None
    for ln in lines:
        g = OFP_GROUP_RE.match(ln)
        if g and not re.match(r'^\s*\d', ln):
            cls = OrderedDict([('name', g.group(1).strip()), ('controls', None), ('results', [])])
            classes.append(cls)
            continue
        if cls is None or OFP_HEAD_RE.match(ln):
            continue
        m = OFP_ROW_RE.match(ln)
        if not m:
            continue
        mid = m.group(2)
        parts = re.split(r'\s{2,}', mid.strip(), maxsplit=1)
        if len(parts) == 2 and 2 <= len(parts[0].split()) <= 3:
            name, team = parts
        else:
            w = mid.split()
            name, team = ' '.join(w[:2]), ' '.join(w[2:])
        r = OrderedDict()
        r['name'] = name
        if m.group(5):
            r['year'] = int(m.group(5))
        if team.strip():
            r['team'] = ' '.join(team.split())
        r['bib'] = m.group(4)
        if m.group(3):
            r['rank'] = m.group(3)
        res = m.group(6).strip()
        rm = OFP_RESULT_RE.match(res)
        if rm:
            place = rm.group(2) or ''
            r['status'] = 'NC' if status_of(place) == 'NC' else 'OK'
            r['place'] = int(place) if place.isdigit() else None
            r['time'] = seconds(rm.group(1))
        else:
            r['status'] = rule_status(res) or status_of(res) or 'NR'
            r['place'] = None
            r['time'] = None
        cls['results'].append(r)
    classes = [c for c in classes if c['results']]
    if not classes:
        raise Unsupported('официальный протокол (PDF): участники не найдены')
    if not RES_MODE:
        raise Unsupported('официальный протокол (PDF): нет времён на КП')
    return title, classes


# --------------------------------------------------------------------------- #
#  PDF: протокол из Excel (o-site: студенческие игры, Of_res_*.pdf)            #
# --------------------------------------------------------------------------- #
# Группа «Женщины 16 КП  5,2 км», заголовок «№п/п Фамилия, имя  Коллектив  ГР  Квал  Результат
# Отставание Место Очки», номеров нет. Текст — с расположением (pdf_text): имя и коллектив
# разделены широким промежутком.

XLP_HEAD_RE = re.compile(r'^\s*№\s*п/п\s*Фамилия,\s*имя\s+Коллектив\s+ГР\s+Квал\s+Результат', re.I)
XLP_GROUP_RE = re.compile(r'^\s*([^\d\s].*?)\s*,?\s+\d+\s*КП\b')
XLP_QUAL = r'(?:мсмк|змс|кмс|мс|[123]\s?р|[123]\s?ю|б/р|III|II|I)'
XLP_ROW_RE = re.compile(r'^\s*(\d+)\s+(\S.*?)\s+(\d{4})(?:\s+(' + XLP_QUAL + r'))?(?:\s+(\S.*?))?\s*$', re.I)
XLP_RESULT_RE = re.compile(r'^(\d{1,2}:\d{2}:\d{2})(?:\s+\+?\d{1,2}:\d{2}:\d{2})?(?:\s+(\d+|в/?к))?(?:\s+\d+)?$', re.I)
XLP_RANK = {'мсмк': 'МСМК', 'змс': 'ЗМС', 'кмс': 'КМС', 'мс': 'МС', '1р': 'I', '2р': 'II', '3р': 'III',
            '1ю': 'Iю', '2ю': 'IIю', '3ю': 'IIIю', 'б/р': 'б/р'}


def is_excel_pdf(text: str) -> bool:
    return bool(re.search(r'ПРОТОКОЛ\s+РЕЗУЛЬТАТОВ', text)) and any(XLP_HEAD_RE.match(x) for x in text.splitlines())


def parse_excel_pdf(text: str) -> Tuple[str, List[dict]]:
    """Протокол результатов из Excel в PDF. Колонки разбираются с конца строки: место и очки,
    отставание, результат (время или пункт правил), квалификация, год; что осталось — имя
    и коллектив (разделены двумя пробелами, а нет — имя — первые два слова). Сплитов нет —
    только для секции res."""
    lines = text.splitlines()
    title = ofp_title(lines)
    classes: List[dict] = []
    cls = None
    in_head = False                         # шапка страницы: от «ПРОТОКОЛ РЕЗУЛЬТАТОВ» до заголовка колонок
    for ln in lines:
        if re.search(r'ПРОТОКОЛ\s+РЕЗУЛЬТАТОВ', ln):
            in_head = True                  # строка даты «8 февраля 2026 г. …» похожа на строку участника
            continue
        if XLP_HEAD_RE.match(ln):
            in_head = False
            continue
        g = XLP_GROUP_RE.match(ln)
        if g:
            name = g.group(1).strip()
            # группа повторяется на следующей странице — продолжаем её
            cls = next((c for c in classes if c['name'] == name), None)
            if cls is None:
                cls = OrderedDict([('name', name), ('controls', None), ('results', [])])
                classes.append(cls)
            continue
        if in_head:
            continue
        if cls is None:
            continue
        m = XLP_ROW_RE.match(ln)
        if not m:
            continue
        mid = m.group(2)
        parts = re.split(r'\s{2,}', mid.strip(), maxsplit=1)
        if len(parts) == 2 and 2 <= len(parts[0].split()) <= 3:
            name, team = parts
        else:
            w = mid.split()
            name, team = ' '.join(w[:2]), ' '.join(w[2:])
        r = OrderedDict()
        r['name'] = ' '.join(name.split())
        r['year'] = int(m.group(3))
        if team.strip():
            r['team'] = ' '.join(team.split())
        if m.group(4):
            q = re.sub(r'\s+', '', m.group(4)).lower()
            r['rank'] = XLP_RANK.get(q, m.group(4).upper())
        res = ' '.join((m.group(5) or '').split())
        rm = XLP_RESULT_RE.match(res)
        if rm:
            place = rm.group(2) or ''
            r['status'] = 'NC' if status_of(place) == 'NC' else 'OK'
            r['place'] = int(place) if place.isdigit() else None
            r['time'] = seconds(rm.group(1))
        else:
            r['status'] = rule_status(res) or status_of(res) or 'NR'
            r['place'] = None
            r['time'] = None
        cls['results'].append(r)
    classes = [c for c in classes if c['results']]
    if not classes:
        raise Unsupported('протокол из Excel (PDF): участники не найдены')
    if not RES_MODE:
        raise Unsupported('протокол из Excel (PDF): нет времён на КП')
    return title, classes


# --------------------------------------------------------------------------- #
#  PDF: протокол результатов SFR event centre, напечатанный в PDF              #
# --------------------------------------------------------------------------- #
# Группа «Девочки (до 13 лет)  8 кп  1,200 км», заголовок «№ п/п  Номер  Фамилия, Имя  Г.р  Разр.
# Команда  Результат  Место  Отставание». Текст — с расположением (pdf_text): колонки
# разделены широкими промежутками, но не всегда (длинное имя — один пробел до года).

SFP_HEAD_RE = re.compile(r'^\s*№\s*п/п\s+Номер\s+Фамилия,\s*Имя.*Результат', re.I)
SFP_PLAIN = False       # протокол без марки SFR (Сосновый Бор 2026): группа — строкой над заголовком
# o-site 2010 (100207_res_it.pdf, лыжи, маркированная трасса): «Фамилия Имя Г.р. Разр. Команда Штраф
# Результат Место Дельта», группа — отдельной строкой («М21») над заголовком, марки SFR нет
SFP_HEAD2_RE = re.compile(r'^\s*№\s*п/п\s+Номер\s+Фамилия\s+Имя\s+Г\.\s*р\.\s+Разр\.\s+Команда\s+(Штраф\s+)?'
                          r'(?:Результат|Рез-т)', re.I)     # «Рез-т … Место Отставание Очки» — Универсиада 2020
SFP_GROUP_RE = re.compile(r'^\s*([^\d\s№].*?)\s+\d+\s*кп\b', re.I)
SFP_ROW_RE = re.compile(r'^\s*(\d+)\s+(?:(\d+)\s+)?(\S.*?)\s+(\d{4})\s+(?:(' + XLP_QUAL + r')\s+)?(\S.*?)\s*$', re.I)
SFP_TIME_RE = re.compile(r'^(.*?)\s+(\d{1,2}:\d{2}:\d{2})(?:\s+(\d+|в/?к))?(?:\s+\+[\d:]+)?(?:\s+(?:\d+|-|\*))?$', re.I)


# эстафета SFR в PDF (o-site 2021, 210625_res.pdf): «№ п/п Номер Фамилия Имя Г.р. Разр. Команда Этап
# Результат Место Отставание»; строка команды — №, номер, первый этап, результат команды, место;
# ниже — остальные этапы (без № и номера): время этапа, «cнят» или «-» (не бежал)
SFP_RELAY_HEAD_RE = re.compile(r'^\s*№\s*п/п\s+Номер\s+Фамилия\s+Имя\s+Г\.\s*р\.\s+Разр\.\s+Команда\s+Этап\s+Результат',
                               re.I)
SFP_LEG = r'(\d{1,2}:\d{2}:\d{2}|[cс]нят\S*|сош\S*|н/?с|-)'
SFP_RELAY_ROW_RE = re.compile(r'^\s*(?:(\d+)\s+(\d+)\s+)?([^\W\d_][^\d]*?)\s+(\d{4})\s+(?:(' + XLP_QUAL + r')\s+)?'
                              r'(\S.*?)\s{2,}' + SFP_LEG + r'(?:\s+' + SFP_LEG + r')?(?:\s+(\d+|в/?к))?'
                              r'(?:\s+\+[\d:]+)?\s*$', re.I)


def parse_sfr_relay_pdf(text: str) -> Tuple[str, List[dict]]:
    """Эстафета SFR в PDF: строка на этап, как у официального протокола эстафеты (leg, team_time —
    время команды после этапа, team_place — место команды). Сплитов нет — только для секции res."""
    lines = text.splitlines()
    title = ofp_title(lines)
    classes: List[dict] = []
    cls, team = None, None
    for ln in lines:
        g = SFP_GROUP_RE.match(ln)
        if g and not SFP_RELAY_ROW_RE.match(ln):
            name = ' '.join(g.group(1).split())
            cls = next((c for c in classes if c['name'] == name), None)
            if cls is None:
                cls = OrderedDict([('name', name), ('controls', None), ('results', [])])
                classes.append(cls)
            continue
        if cls is None:
            continue
        m = SFP_RELAY_ROW_RE.match(ln)
        if not m:
            continue
        if m.group(1):                          # строка команды — первый этап
            team = {'bib': m.group(2), 'res': m.group(8) or '', 'place': m.group(9) or '', 'rows': [], 'acc': 0}
        if team is None:
            continue
        r = OrderedDict()
        r['name'] = ' '.join(m.group(3).split())
        r['year'] = int(m.group(4))
        r['team'] = ' '.join(m.group(6).split())
        r['bib'] = team['bib']
        if m.group(5):
            q = re.sub(r'\s+', '', m.group(5)).lower()
            r['rank'] = XLP_RANK.get(q, m.group(5).upper())
        leg = m.group(7)
        t = seconds(leg)
        r['status'] = 'OK' if t is not None else ('DNS' if leg == '-' else status_of(leg) or 'NR')
        r['place'] = None
        r['time'] = t
        r['leg'] = len(team['rows']) + 1
        team['acc'] = team['acc'] + t if team['acc'] is not None and t is not None else None
        r['team_time'] = team['acc']
        team_ok = seconds(team['res']) is not None
        r['team_place'] = int(team['place']) if team_ok and team['place'].isdigit() else None
        if status_of(team['place']) == 'NC' and r['status'] == 'OK':
            r['status'] = 'NC'
        team['rows'].append(r)
        cls['results'].append(r)
    classes = [c for c in classes if c['results']]
    if not classes:
        raise Unsupported('эстафета SFR (PDF): участники не найдены')
    if not RES_MODE:
        raise Unsupported('эстафета SFR (PDF): нет времён на КП')
    return title, classes


def is_sfr_pdf(text: str) -> bool:
    global SFP_PLAIN
    lines = text.splitlines()
    marked = bool(re.search(r'SFR event centre|sportsystem\.ru', text, re.I))
    # без марки SFR — тот же заголовок «№ п/п Номер Фамилия, Имя Г.р Команда … Результат Место»
    # (Сосновый Бор, 2026, «Кубок снятия Блокады»): группа строкой над ним
    SFP_PLAIN = not marked and any(SFP_HEAD_RE.match(x) and re.search(r'Г\.?\s*р', x) for x in lines)
    return marked and any(SFP_HEAD_RE.match(x) for x in lines) or SFP_PLAIN \
        or any(SFP_HEAD2_RE.match(x) for x in lines)


def parse_sfr_pdf(text: str) -> Tuple[str, List[dict]]:
    """Протокол результатов SFR event centre в PDF (печать из браузера или «Microsoft Print to PDF»).
    Строка: №, номер, имя, год, разряд, команда, результат (время или «снят»), место, отставание.
    Хвост — время, место, отставание или слово статуса после широкого промежутка. Сплитов
    нет — только для секции res."""
    lines = text.splitlines()
    title = ofp_title(lines)
    classes: List[dict] = []
    cls, prev, fine = None, '', False
    for ln in lines:
        h1 = SFP_HEAD_RE.match(ln)
        if h1 and not (SFP_PLAIN and re.match(r'^\s*(\S{1,20}(?:\s\S{1,20})?)\s*$', prev)):
            continue
        h2 = SFP_HEAD2_RE.match(ln) or h1
        g = SFP_GROUP_RE.match(ln)
        if h2:                          # группа — строка над заголовком
            fine = bool(h2.group(1)) if not h1 else bool(re.search(r'Штраф', ln, re.I))
            g = re.match(r'^\s*(\S{1,20}(?:\s\S{1,20})?)\s*$', prev)
            prev = ''
            if not g:
                continue
        elif ln.strip():
            prev = ln
        if g:
            name = ' '.join(g.group(1).split())
            cls = next((c for c in classes if c['name'] == name), None)
            if cls is None:
                cls = OrderedDict([('name', name), ('controls', None), ('results', [])])
                classes.append(cls)
            continue
        if cls is None:
            continue
        m = SFP_ROW_RE.match(ln)
        if not m:
            continue
        r = OrderedDict()
        r['name'] = ' '.join(m.group(3).split())
        r['year'] = int(m.group(4))
        rest = m.group(6)
        tm = SFP_TIME_RE.match(rest)
        if tm:
            team, res, place = tm.group(1), tm.group(2), tm.group(3) or ''
        else:
            parts = re.split(r'\s{2,}', rest.strip())
            # первое слово статуса после команды («снят»; за ним бывает ещё «в/к»)
            k = next((i for i in range(1, len(parts)) if status_of(parts[i])), None)
            if k is not None:
                team, res = ' '.join(parts[:k]), parts[k]
            else:
                team, res = rest, ''
            place = ''
        if fine:                        # колонка «Штраф» (минуты или «Время Штраф» перед результатом)
            team = re.sub(r'(?:\s+\d{1,2}:\d{2}:\d{2}){1,2}\s*$|\s+\d{1,3}\s*$', '', team)
        if team.strip():
            r['team'] = ' '.join(team.split())
        if m.group(2):
            r['bib'] = m.group(2)
        if m.group(5):
            q = re.sub(r'\s+', '', m.group(5)).lower()
            r['rank'] = XLP_RANK.get(q, m.group(5).upper())
        if tm:
            r['status'] = 'NC' if status_of(place) == 'NC' else 'OK'
            r['place'] = int(place) if place.isdigit() else None
            r['time'] = seconds(res)
        else:
            r['status'] = rule_status(res) or status_of(res) or 'NR'
            r['place'] = None
            r['time'] = None
        cls['results'].append(r)
    classes = [c for c in classes if c['results']]
    if not classes:
        raise Unsupported('SFR (PDF): участники не найдены')
    if not RES_MODE:
        raise Unsupported('SFR (PDF): нет времён на КП')
    return title, classes


# --------------------------------------------------------------------------- #
#  Reskeep: результаты и перегоны из базы (HTML от sync_results.rk_event)       #
# --------------------------------------------------------------------------- #
# Группа — <div class="rk-group" data-name="М">: JSON /results.json/G (results[].result: number,
# name, club-name, time «18:30» или «∞», place — место или «п.п.3.13.12.2», «дискв.») и таблица
# перегонов (строка tr id=номер, колонки «1 (31)» — номер и код КП; перегона на финиш нет).

RK_GROUP_RE = re.compile(r'<div class="rk-group" data-id="[^"]*" data-name="([^"]*)">(.*?)</div>', re.S)
RK_HEAD_RE = re.compile(r'<th[^>]*class="col-header center">\s*(\d+)\s*\((\w+)\)\s*</th>')
# другой вид таблицы (в группе несколько дистанций, напр. 932): колонки — перегоны «С→31», «31→32», …
# (все перегоны всех дистанций группы), у участника заполнены только его перегоны
RK_EDGE_RE = re.compile(r'<th[^>]*class="col-header center">\s*([^<→]+?)\s*→\s*([^<→]+?)\s*</th>')


def rk_route(edges: List[Tuple[str, str]], legs: List[Optional[int]]) -> Optional[List[Tuple[object, int]]]:
    """Путь участника по перегонам «откуда→куда» (заполненные ячейки): от старта (С/S) по цепочке,
    из КП с несколькими перегонами — по порядку колонок. -> [(код КП, накопленное)], без финиша;
    None — цепочка не сходится (не все перегоны пройдены)."""
    mine = [(a, b, t) for (a, b), t in zip(edges, legs) if t is not None]
    if not mine:
        return None
    used = [False] * len(mine)
    cur = next((a for a, _, _ in mine if a.upper() in ('С', 'S', 'СТАРТ', 'START')), None)
    route, acc = [], 0
    while cur is not None:
        j = next((i for i, (a, _, _) in enumerate(mine) if not used[i] and a == cur), None)
        if j is None:
            break
        used[j] = True
        acc += mine[j][2]
        nxt = mine[j][1]
        route.append((int(nxt) if nxt.isdigit() else nxt, acc))
        cur = nxt
    return route if all(used) else None


def parse_reskeep(text: str) -> Tuple[str, List[dict]]:
    tm = re.search(r'<title>(.*?)</title>', text, re.S)
    title = html.unescape(tm.group(1)).strip() if tm else ''
    classes = []
    for gname, body in RK_GROUP_RE.findall(text):
        js = re.search(r'<script type="application/json">(.*?)</script>', body, re.S)
        data = json.loads(js.group(1).replace('<\\/', '</')) if js else {}
        items = [x.get('result') or {} for x in data.get('results') or []]
        if not items:
            continue
        controls = [int(c) if c.isdigit() else c for _, c in RK_HEAD_RE.findall(body)] or None
        edges = RK_EDGE_RE.findall(body) if controls is None else []
        legs: Dict[str, List[Optional[int]]] = {}
        for rid, row in re.findall(r'<tr id="([^"]*)">(.*?)</tr>', body, re.S):
            cells = [cell_text(c) for c in re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)][2:]
            legs[html.unescape(rid)] = [seconds(c) if c else None for c in cells]
        results = []
        for it in items:
            r = OrderedDict()
            r['name'] = ' '.join(str(it.get('name') or '').split())
            if it.get('club-name'):
                r['team'] = ' '.join(str(it['club-name']).split())
            bib = str(it.get('number') or '').strip()
            if bib:
                r['bib'] = bib
            t = seconds(str(it.get('time') or ''))
            place = str(it.get('place') or '').strip()
            if t is not None:
                r['status'] = 'NC' if status_of(place) == 'NC' else 'OK'
                r['place'] = int(place) if place.isdigit() else None
            else:
                r['status'] = rule_status(place) or status_of(place) or 'NR'
                r['place'] = None
            r['time'] = t
            if edges:
                route = rk_route(edges, (legs.get(bib) or []) + [None] * len(edges))
                if route:
                    r['punches'] = [[c, v] for c, v in route]
            elif controls:
                lg = legs.get(bib) or []
                lg = (lg + [None] * len(controls))[:len(controls)]
                # накопленное = сумма перегонов; после пропущенного перегона — неизвестно
                splits: List[Optional[int]] = []
                acc: Optional[int] = 0
                for x in lg:
                    acc = acc + x if acc is not None and x is not None else None
                    splits.append(acc)
                if r['status'] in ('OK', 'NC') or any(v is not None for v in splits):
                    r['splits'] = splits
            results.append(r)
        if edges:
            # дистанция — самая частая последовательность КП у финишировавших (как у orgeo), если она
            # больше чем у половины: у них controls + splits, у остальных (лишние КП) — punches
            seqs = Counter(tuple(c for c, _ in r['punches']) for r in results
                           if r.get('punches') and r['status'] in ('OK', 'NC'))
            top = seqs.most_common(1)
            if top and top[0][1] * 2 > sum(seqs.values()):
                controls = list(top[0][0])
                for r in results:
                    pn = r.get('punches')
                    if pn is not None and tuple(c for c, _ in pn) == tuple(controls):
                        r['splits'] = [v for _, v in r.pop('punches')]
        if (controls or edges) and not RES_MODE and not any(
                any(v is not None for v in r.get('splits') or []) or r.get('punches') for r in results):
            continue                        # у группы нет перегонов — это не сплиты
        classes.append(OrderedDict([('name', html.unescape(gname)), ('controls', controls), ('results', results)]))
    if not classes:
        raise Unsupported('Reskeep: в данных нет результатов' if RES_MODE else 'Reskeep: нет перегонов')
    return title, classes


# --------------------------------------------------------------------------- #
#  O-Time: таблица результатов страницы старта (HTML от sync_results.ot_event)  #
# --------------------------------------------------------------------------- #

OT_DIST_RE = re.compile(r'<div class="ot-dist" data-name="([^"]*)">\n(.*?)\n</div>(?=\n)', re.S)
OT_CELL_RE = re.compile(r'<div class="(rank|rbib|rname|rteam|rres|rank_g|rank_a|rpace)">(.*?)</div>', re.S)
OT_POINTS_RE = re.compile(r'(\d+)\s*-\s*(\d+)\s*=\s*(-?\d+)')
OT_GENDER = {'М': 'Мужчины', 'Ж': 'Женщины', 'МЖ': 'Смешанные'}


def ot_group(cell: str) -> Tuple[str, Optional[int]]:
    """«М21 - 3» -> ('М21', 3): группа и место в ней."""
    m = re.match(r'(.*?)\s*-\s*(\d+)$', cell)
    return (m.group(1).strip(), int(m.group(2))) if m else (cell.strip(' -'), None)


def ot_gender(*groups: str) -> str:
    """Пол по названию группы («М21», «Мужчины», «Ж», «МЖ») -> М | Ж | МЖ | ''."""
    for g in groups:
        m = re.match(r'(МЖ|ЖМ|М|Ж)', g.upper())
        if m:
            return 'МЖ' if len(m.group(1)) == 2 else m.group(1)
    return ''


def ot_times(cell: str) -> Tuple[List[int], Optional['re.Match']]:
    """Времена ячейки «Результаты» (от общего старта и чистое; «*18:57*» — введено вручную) и очки «90-0=90»."""
    pts = OT_POINTS_RE.search(cell)
    out = [seconds(x) for x in SI_TIME_RE.findall(OT_POINTS_RE.sub(' ', cell))]
    return [t for t in out if t is not None], pts


def parse_otime(text: str) -> Tuple[str, List[dict]]:
    """Таблицы дистанций O-Time -> группы: дистанция, а в ней мужчины и женщины отдельно. Название — «Мужчины» /
    «Женщины», как в протоколах сплитов тех же стартов; у дистанции с одной возрастной группой, если есть и
    другие, — группа («М14»); если название у нескольких дистанций одинаковое — с дистанцией («Мужчины 2,7км
    13КП»). Пол — по возрастной группе (колонка «М|Ж» бывает неверной: 2018 год). Возрастная группа участника («М45») — поле group. На странице только
    финишировавшие, порядок строк — по месту. Место — со страницы, а если дистанция общая у мужчин и женщин —
    считается по порядку (равный результат — равное место). Сайт изредка кого-то не показывает: место пропущено."""
    tm = re.search(r'<title>(.*?)</title>', text, re.S)
    title = html.unescape(tm.group(1)).strip() if tm else ''
    found: List[Tuple[str, str, List[OrderedDict]]] = []        # (дистанция, пол, участники)
    for dist, body in OT_DIST_RE.findall(text):
        rows, nums = [], []
        for row in re.findall(r'<div class="results">(.*?)</div>(?=\n|$)', body, re.S):
            f = {k: v for k, v in OT_CELL_RE.findall(row)}
            cells = {k: ' '.join(cell_text(re.sub(r'<br\s*/?>', ' ', v)).split()) for k, v in f.items()}
            times, pts = ot_times(cells.get('rres', ''))
            r = OrderedDict()
            nm = re.match(r'(.*?)(?:\s*\((\d{4})\))?$', cells.get('rname', ''))
            r['name'] = nm.group(1).strip()
            if nm.group(2):
                r['year'] = int(nm.group(2))
            r['team'] = ', '.join(x for x in (' '.join(cell_text(v).split()) for v in
                                              re.split(r'<br\s*/?>', f.get('rteam', ''))) if x)
            if cells.get('rbib') not in (None, '', '0'):
                r['bib'] = cells['rbib']
            gender, _ = ot_group(cells.get('rank_g', ''))
            group, aplace = ot_group(cells.get('rank_a', ''))
            if group and group not in ('М', 'Ж', 'МЖ', *OT_GENDER.values()):
                r['group'] = group
            r['status'] = 'OK' if times or pts else 'NR'
            rank = cells.get('rank', '')
            r['place'] = int(rank) if rank.isdigit() and rank != '0' else None
            r['time'] = times[-1] if times else None
            if pts:
                r['points'] = int(pts.group(3))
                if int(pts.group(2)):
                    r['penalty'] = int(pts.group(2))
            rows.append((ot_gender(group, gender), times, r))
            nums.append(aplace)
        # до 2017 года в «Место» нули, а место на дистанции — в колонке группы («М45 - 17»): номера не повторяются
        known = [x for x in nums if x is not None]
        if not any(r['place'] for _, _, r in rows) and len(set(known)) == len(known):
            for x, (_, _, r) in zip(nums, rows):
                r['place'] = x if r['status'] == 'OK' else None
        # «гонка с выбыванием форы»: времени два — от общего старта и чистое; берётся то, по которому места
        if any(len(t) > 1 for _, t, _ in rows) and all('points' not in r for _, _, r in rows):
            net = [r['time'] for _, _, r in rows if r['time'] is not None]
            gun = [t[0] for _, t, _ in rows if t]
            if net != sorted(net) and gun == sorted(gun):
                for _, t, r in rows:
                    r['time'] = t[0] if t else None
        genders = [g for g in dict.fromkeys(g for g, _, _ in rows) if g]
        for g in genders or ['']:
            part = [r for x, _, r in rows if x == g or (not x and g == (genders or [''])[0])]
            if len(genders) > 1 or not any(r['place'] for r in part):
                if 'points' not in part[0]:
                    part.sort(key=lambda r: r['time'] if r['time'] is not None else 10 ** 9)
                key = lambda r: (r.get('points'), r['time'])
                for i, r in enumerate(part):
                    ok = r['status'] == 'OK'
                    r['place'] = (part[i - 1]['place'] if i and key(part[i - 1]) == key(r) else i + 1) if ok else None
            found.append((html.unescape(dist), g, part))
    if not found:
        raise Unsupported('O-Time: таблицы результатов нет')
    if not RES_MODE:
        raise Unsupported('O-Time: на странице нет времён на КП')
    count = Counter(g for _, g, _ in found)
    names = []
    for dist, g, part in found:                 # короткие дистанции детей: на них только «М14» — это и название
        ages = {r.get('group') for r in part}
        age = next(iter(ages)) if len(ages) == 1 else None
        names.append(age if count[g] > 1 and re.fullmatch(r'[МЖ]{1,2}\d+', age or '') else OT_GENDER.get(g, ''))
    count = Counter(names)
    classes = []
    for name, (dist, g, part) in zip(names, found):
        if count[name] > 1 or not name:
            name = ' '.join(x for x in (name, dist) if x)
        classes.append(OrderedDict([('name', name), ('controls', None), ('results', part)]))
    return title, classes


# PDF O-Time: «Место абс., Ст.№, Фамилия Имя, ГР, Регион, Команда, Время гонки, Штраф, Результат, место среди
# мужчин / женщин, Группа, место в гр.»; перед таблицей — «Дистанция A (10 км)». На стыке страниц строка повторяется.
OTP_HEAD_RE = re.compile(r'^абс\.\s+Ст\.№\s+Фамилия', re.M)
OTP_DIST_RE = re.compile(r'(Дистанция\s+\S+)\s*\([^)]*\)\s*$')
OTP_TIME = r'\d:\d{2}:\d{2}(?:,\d)?'
OTP_ROW_RE = re.compile(r'^(?:(\d+)\s+)?(\d+)\s+([А-ЯЁA-Z][^\W\d_]*(?:[-.\s]+[^\W\d_]+)+)\s+(?:(\d{4})\s+)?(.*?)\s*(?:' + OTP_TIME + r'\s+)?'
                        r'(' + OTP_TIME + r'|Дскв\S*|DNF|DNS|DSQ)\s+(?:(\d+)\s+)?(?:(' + OTP_TIME + r'|Дскв\S*)\s+)?'
                        r'(?:(\d+)\s+)?([МЖ][A-ZА-Я\d]+)(?:\s+(\d+))?\s*$')


def is_otime_pdf(text: str) -> bool:
    return bool(OTP_HEAD_RE.search(text)) and 'Времягонки' in text.replace(' ', '')


def parse_otime_pdf(text: str) -> Tuple[str, List[dict]]:
    """Группы — дистанция, мужчины и женщины отдельно (как у таблицы O-Time); место — среди мужчин / женщин."""
    lines = [' '.join(x.split()) for x in text.splitlines()]
    title = '. '.join(x for x in (next((x for x in lines if re.search(r'соревнован', x, re.I)), ''),
                                  next((x for x in lines if re.match(r'\d{1,2} [а-яё]+ \d{4}', x)), '')) if x)
    groups: Dict[Tuple[str, str], List[OrderedDict]] = OrderedDict()
    dist, seen = '', set()
    for ln in lines:
        dm = OTP_DIST_RE.search(ln)
        if dm:
            dist = dm.group(1)
            continue
        m = OTP_ROW_RE.match(ln)
        if not m or (dist, m.group(2)) in seen:
            continue
        seen.add((dist, m.group(2)))
        res = m.group(8) or m.group(6)
        t = seconds(res.split(',')[0]) if res[:1].isdigit() else None
        group = m.group(10)
        r = OrderedDict([('name', m.group(3))])
        if m.group(4):
            r['year'] = int(m.group(4))
        r['team'] = m.group(5)
        r['bib'] = m.group(2)
        if re.fullmatch(r'[МЖ]\d+', group):
            r['group'] = group
        r['status'] = 'OK' if t is not None else (status_of(res) or 'DSQ')
        r['place'] = int(m.group(9)) if m.group(9) and t is not None else None
        r['time'] = t
        groups.setdefault((dist, group[0]), []).append(r)
    if not groups:
        raise Unsupported('O-Time (PDF): участники не найдены')
    if not RES_MODE:
        raise Unsupported('O-Time (PDF): нет времён на КП')
    return title, [OrderedDict([('name', ('%s %s' % (OT_GENDER[g], d.replace('Дистанция ', ''))).strip()),
                                ('controls', None), ('results', rows)]) for (d, g), rows in groups.items()]


# --------------------------------------------------------------------------- #
#  WinOrient -> Excel -> HTML: таблица результатов                               #
# --------------------------------------------------------------------------- #

EXH_COLS = {'фамилия,имя': 'name', 'коллектив': 'team', 'квал': 'rank', 'номер': 'bib', 'гр': 'year',
            'результат': 'result', 'место': 'place'}
EXH_GROUP_RE = re.compile(r'^([^,\d][^,]{0,30}),\s*\d+\s*КП\b', re.I)


def is_excel_html(text: str) -> bool:
    return bool(re.search(r'Excel\.Sheet', text[:3000])) and \
        bool(re.search(r'>\s*Фамилия,\s*имя\s*<', text)) and not re.search(r'>\s*#\s*1\b', text)


def parse_excel_html(text: str) -> Tuple[str, List[dict]]:
    """Одна таблица: «Мужчины, 16 КП, 2.400 м», строка заголовков, участники. Только результаты."""
    classes: List[dict] = []
    head: List[str] = []
    lead: List[str] = []
    for tr in re.findall(r'<tr\b[^>]*>(.*?)</tr>', text, re.S | re.I):
        cells = [' '.join(cell_text(c).split()) for c in re.findall(r'<td\b[^>]*>(.*?)</td>', tr, re.S | re.I)]
        line = ' '.join(c for c in cells if c)
        if not line:
            continue
        gm = EXH_GROUP_RE.match(line)
        if gm:
            classes.append(OrderedDict([('name', gm.group(1).strip()), ('controls', None), ('results', [])]))
            head = []
            continue
        cols = [EXH_COLS.get(c.lower().replace(' ', ''), '') for c in cells]
        if 'name' in cols and 'result' in cols:
            head = cols
            continue
        if not classes:
            lead.append(line)
            continue
        f = {k: v for k, v in zip(head, cells) if k}
        if not f.get('name') and not f.get('result'):
            continue
        r = OrderedDict([('name', f.get('name', ''))])
        if re.fullmatch(r'\d{4}', f.get('year', '')):
            r['year'] = int(f['year'])
        for k in ('team', 'bib', 'rank'):
            r[k] = f.get(k) if f.get(k) not in ('.', '-') else None
        t = seconds(f.get('result', ''))
        r['status'] = 'OK' if t is not None else (status_of(f.get('result', '')) or 'NR')
        r['place'] = int(f['place']) if f.get('place', '').isdigit() and t is not None else None
        r['time'] = t
        classes[-1]['results'].append(r)
    classes = [c for c in classes if c['results']]
    if not classes:
        raise Unsupported('протокол из Excel (HTML): участники не найдены')
    if not RES_MODE:
        raise Unsupported('протокол из Excel (HTML): нет времён на КП')
    return ' '.join(lead), classes


# --------------------------------------------------------------------------- #
#  PDF из Excel: эстафета, строка — этап («Новогодняя эстафета» 2016–2018)       #
# --------------------------------------------------------------------------- #
# Группа строкой («Ж14», «Ж14 3,2 км 4 КП»), заголовок «Место Ком Этап Имя ГР [Квал.] Команда Время Штраф
# [Место] [Результат]», строка — участник: «1 111 1 Вахитова Анна 2004 1р СДЮСШОР 0:21:58 7 0:48:09» (место,
# номер, этап; результат команды в конце). В протоколах 2016 года место, номер и результат команды — в
# объединённых ячейках: в тексте PDF это отдельные строки («2 49 О-СЕСТРОРЕЦК-4 0:35:52»), и к команде (подряд
# идущие этапы 1, 2 …) они привязываются по времени.

SRP_HEAD_RE = re.compile(r'^\s*Место\s+(?:Номер|Ком|№)\s+Этап\s+(?:Фамилия\s+)?Имя\s+ГР\s', re.I)
SRP_GROUP_RE = re.compile(r'^([МЖ]{1,2}\s?\d{2,3})(?:\s+\d+[.,]\d+\s*км.*)?$')
SRP_NAME = r'[А-ЯЁA-Z][^\W\d_]*(?:[-.\s][^\W\d_]+)*'
SRP_ROW_RE = re.compile(r'^(?:-\s+)?((?:\d{1,3}\s+){0,2}[1-9])\s+(?:(' + SRP_NAME + r')\s+(\d{4})|(' + SRP_NAME.replace(')*', ')') + r'))\s+'
                        r'(?:(МСМК|ЗМС|[кК][мМ][сС]|[мМ][сС]|б/р|[123][юр]?)\s+)?'
                        r'(.*?)\s*(\d:\d{2}:\d{2}|\b(?:DNS|DNF|DSQ|MP)\b)((?:\s+\S+)*)$')
SRP_TEAM_RE = re.compile(r'^(?:\d{1,2}\s+)?(\d{1,3})\s+(?:(\S.*?)\s*)?(\d:\d{2}:\d{2})$')


# Эстафета на маркированной трассе (Word → PDF, Кыштым 2024): группа строкой «ЖЕНЩИНЫ», заголовок «№ Фамилия, имя
# Субъект РФ ГР Разряд Номер Время штраф Результат Ком. рез-т Место», строка — этап, номер = этап×1000 + команда,
# место команды — в каждой строке. Имя, время команды и место бывают перенесены на соседние строки.

MRR_HEAD_RE = re.compile(r'^\s*№\s+Фамилия,\s*имя\s+Субъект\s+РФ\s+ГР\s+Разряд\s+Номер\s+Время\s+штраф\s+Результат\s+Ком\.',
                         re.I)
MRR_TIME = r'\d{1,2}:\d{2}:\d{2}|п\.\s*п\.\s*[\d.]+'
MRR_ROW_RE = re.compile(r'^(.*?)\s*\b(\d{4})\s+(?:(' + OFP_QUAL + r')\s+)?(\d{4,6})\s+(' + MRR_TIME + r')\s+(\d+)\s+('
                        + MRR_TIME + r')(?:\s+(\d{1,2}:\d{2}:\d{2}))?(?:\s+(\d{1,3}))?$')


def is_marked_relay_pdf(text: str) -> bool:
    return any(MRR_HEAD_RE.match(x) for x in text.splitlines())


def parse_marked_relay_pdf(text: str) -> Tuple[str, List[dict]]:
    """Эстафета, маркированная трасса: результат этапа — со штрафом, время команды — нарастающим итогом.
    Место — только у команд, прошедших все этапы. Сплитов нет — только для секции res."""
    lines = [' '.join(re.sub(r'Лист \d+ из \d+', ' ', x).split()) for x in text.splitlines()]
    lines = [x for x in lines if x]
    end = next((i for i, x in enumerate(lines) if re.search(r'ПРОТОКОЛ', x)), 0)
    title = '. '.join(x for x in lines[:end] if not re.search(r'министерств|федерац|администрац|организац|комитет', x, re.I))
    classes: List[dict] = []
    teams: List[Tuple[dict, List[dict]]] = []
    cls, cand, r = None, '', None
    for i, s in enumerate(lines):
        if MRR_HEAD_RE.match(s):
            cls = next((c for c in classes if c['name'] == cand), None)
            if cls is None:
                cls = OrderedDict([('name', cand or 'Без группы'), ('controls', None), ('results', [])])
                classes.append(cls)
            r = None
            continue
        if RLP_GROUP_RE.match(s) and not re.search(r'ЧЕМПИОНАТ|ПЕРВЕНСТВО|КУБОК|ПРОТОКОЛ', s):
            cand, r = s, None
            continue
        if cls is None:
            continue
        m = MRR_ROW_RE.match(s)
        if not m:
            # конец строки этапа, перенесённый ниже: время команды и место
            tm = re.fullmatch(r'(\d{1,2}:\d{2}:\d{2})(?: (\d{1,3}))?', s)
            if r is not None and tm and r['status'] == 'OK' and r['team_time'] is None:
                r['team_time'] = seconds(tm.group(1))
                r['team_place'] = int(tm.group(2)) if tm.group(2) else None
            r = None
            continue
        who = m.group(1).split()
        if i and re.fullmatch(r'[А-ЯЁ][а-яё]+(?:-[А-ЯЁ][а-яё]+)?', lines[i - 1]):
            who.insert(0, lines[i - 1])         # фамилия строкой выше: «Барышникова» / «Светлана Челябинская обл. …»
        r = OrderedDict([('name', ' '.join(who[:2])), ('year', int(m.group(2))), ('team', ' '.join(who[2:])),
                         ('bib', m.group(4))])
        if m.group(3):
            r['rank'] = m.group(3)
        t = seconds(m.group(7))
        r['status'] = 'OK' if t is not None else rule_status(m.group(7)) or 'DSQ'     # пункт правил вместо результата
        r['place'] = None
        r['time'] = t
        num = int(m.group(4)) % 1000
        if not teams or teams[-1][0] is not cls or int(teams[-1][1][-1]['bib']) % 1000 != num:
            teams.append((cls, []))
        team = teams[-1][1]
        r['leg'] = len(team) + 1
        r['team_time'] = seconds(m.group(8) or '') if t is not None and all(x['status'] == 'OK' for x in team) else None
        r['team_place'] = int(m.group(9)) if m.group(9) else None
        team.append(r)
        cls['results'].append(r)
    classes = [c for c in classes if c['results']]
    if not classes:
        raise Unsupported('эстафета, маркированная трасса (PDF): участники не найдены')
    if not RES_MODE:
        raise Unsupported('эстафета, маркированная трасса (PDF): нет времён на КП')
    for c in classes:
        size = max(r['leg'] for r in c['results'])
        for team in (t for k, t in teams if k is c):
            full = len(team) == size and all(x['status'] == 'OK' for x in team)
            place = next((x['team_place'] for x in reversed(team) if x['team_place']), None) if full else None
            for x in team:
                x['team_place'] = place
    return title, classes


def is_stage_relay_pdf(text: str) -> bool:
    return any(SRP_HEAD_RE.match(x) for x in text.splitlines())


def parse_stage_relay_pdf(text: str) -> Tuple[str, List[dict]]:
    """Эстафета, строка — этап. Время команды — из колонки «Результат», а если её при строке нет — сумма
    этапов; в некоторых протоколах к ней прибавлена минута за каждый штраф (что из двух — видно по
    результатам команд в тексте). Места — по времени команды; команда без одного из этапов — без места."""
    lines = [' '.join(x.replace('\xa0', ' ').split()) for x in text.splitlines()]
    title = '. '.join(x.strip(' "') for x in (
        next((x for x in lines if re.search(r'эстафет', x, re.I)), ''),
        next((x for x in lines if re.match(r'\d{1,2} [а-яё]+ \d{4}', x)), '')) if x)
    classes: List[dict] = []
    teams: List[dict] = []                  # {cls, legs, fines, total}
    cls, cand, found, seen, dsq = None, '', {}, Counter(), 0
    for ln in lines:
        gm = SRP_GROUP_RE.match(ln)
        if gm:
            cand = gm.group(1).replace(' ', '')
            continue
        if SRP_HEAD_RE.match(ln):
            if cand:
                cls = next((c for c in classes if c['name'] == cand), None)
                if cls is None:
                    cls = OrderedDict([('name', cand), ('controls', None), ('results', [])])
                    classes.append(cls)
            cand = ''
            continue
        m = SRP_ROW_RE.match(ln)
        if cls is None or not m:
            tm = SRP_TEAM_RE.match(ln)
            if tm:                              # строка команды: номер, название, результат
                found[seconds(tm.group(3))] = (tm.group(1), ' '.join((tm.group(2) or '').split()))
            seen.update(seconds(x) for x in re.findall(r'\d:\d{2}:\d{2}', ln))
            dsq += bool(re.fullmatch(r'(?:-\s+)?\d{1,3}(?:\s+.*)?\s+DSQ', ln))
            continue
        nums, tail = m.group(1).split(), m.group(8).split()
        t = seconds(m.group(7)) if ':' in m.group(7) else None
        r = OrderedDict([('name', m.group(2) or m.group(4))])
        if m.group(3):
            r['year'] = int(m.group(3))
        r['team'] = m.group(6)
        r['bib'] = nums[-2] if len(nums) > 1 else None
        r['rank'] = m.group(5)
        r['status'] = 'OK' if t is not None else m.group(7)
        r['place'] = None
        r['time'] = t
        r['leg'] = int(nums[-1])
        cls['results'].append(r)
        # этап продолжает последнюю команду группы без этого этапа (бывает 1, 1, 2, 2 — равный результат)
        team = next((t for t in reversed(teams[-2:]) if t['cls'] is cls and t['legs'][-1]['leg'] == r['leg'] - 1), None)
        if r['leg'] == 1 or team is None:
            team = {'cls': cls, 'legs': [], 'fines': [], 'total': None}
            teams.append(team)
        team['legs'].append(r)
        team['fines'].append(60 * int(tail[0]) if tail and tail[0].isdigit() else 0)
        if tail and re.fullmatch(r'\d:\d{2}:\d{2}', tail[-1]):
            team['total'] = seconds(tail[-1])
        elif tail and tail[-1] in ('DSQ', 'DNF', 'MP') and t is not None:
            r['status'] = tail[-1]              # снята команда
    classes = [c for c in classes if c['results']]
    if not classes:
        raise Unsupported('эстафета (PDF): участники не найдены')
    if not RES_MODE:
        raise Unsupported('эстафета (PDF): нет времён на КП')
    size = {id(c): max(r['leg'] for r in c['results']) for c in classes}
    full = [t for t in teams if [r['leg'] for r in t['legs']] == list(range(1, size[id(t['cls'])] + 1))
            and all(r['status'] == 'OK' for r in t['legs'])]
    clean = {id(t): sum(r['time'] for r in t['legs']) for t in full}
    fined = sum(seen[clean[id(t)] + sum(t['fines'])] > 0 for t in full) > sum(seen[clean[id(t)]] > 0 for t in full)
    # «55 DSQ» отдельной строкой: какая это команда, видно по тому, что её времени среди результатов нет
    out = [t for t in full if t['total'] is None and not seen[clean[id(t)] + (sum(t['fines']) if fined else 0)]]
    if out and len(out) <= dsq:
        for t in out:
            for r in t['legs']:
                r['status'] = 'DSQ'
        full = [t for t in full if t['legs'][0]['status'] == 'OK']
        clean = {id(t): clean[id(t)] for t in full}
    for t in teams:
        acc = 0
        for r, fine in zip(t['legs'], t['fines']):      # время команды после этапа
            acc = acc + r['time'] + (fine if fined else 0) if acc is not None and r['status'] == 'OK' else None
            r['team_time'] = acc
        if id(t) not in clean:
            continue
        t['time'] = t['legs'][-1]['team_time'] = t['total'] or acc
        bib, name = found.get(t['time'], ('', ''))
        for r in t['legs'] if list(t2.get('time') for t2 in full).count(t['time']) == 1 else ():
            r['bib'] = r['bib'] or bib
            r['team'] = r['team'] or name
    for c in classes:
        done = sorted((t for t in full if t['cls'] is c), key=lambda t: t['time'])
        for i, t in enumerate(done):
            t['legs'][-1]['team_place'] = done[i - 1]['legs'][-1]['team_place'] \
                if i and done[i - 1]['time'] == t['time'] else i + 1
    return title, classes


# --------------------------------------------------------------------------- #
#  PDF: официальный протокол эстафеты (o-site 2016: *_rezCH.pdf, *_rezPERV.pdf) #
# --------------------------------------------------------------------------- #
# «Эстафета ‐ 3 чел.», группа строкой заглавными («ЖЕНЩИНЫ», «Ж 90»), заголовок «№ Фамилия, имя
# Коллектив Квал ГР Время(на этапе) Время(команды) Место Вып», строка из одного числа — команда
# по порядку, затем этапы: номер (команда + этап), имя, коллектив, квал., год, время этапа или
# пункт правил, время команды, место команды.
# o-site 2013 (130601_res.pdf): без колонки «ГР» (года нет), с «Прим»; номер «10.1» (команда.этап);
# группа — строка «Мужчины, 2 х 15 КП, 7.600 м + …» / «Мдо19, 15 КП, 6.700 м»; «НЕ СТАРТ», «СНЯТ».

RLP_HEAD_RE = re.compile(r'^\s*№\s+Фамилия,\s*имя\s+Коллектив\s+Квал\s+(ГР\s+)?Время\s+Время\s+(?:Прим\s+)?Место',
                         re.I)
RLP_QUAL = r'(?:МСМК|ЗМС|КМС|МС|III[юр]?|II[юр]?|I[юр]?|[123][юр]|б/р)'
RLP_ROW_RE = re.compile(r'^\s*(\d{1,4}\.\d|\d{2,6})\s+(\S.*?)\s+(?:(' + RLP_QUAL + r')\s+)?(\d{4}|0)(?:\s+(\S+))?'
                        r'(?:\s+(\d{1,2}:\d{2}:\d{2}))?(?:\s+(\d+|в/?к))?(?:\s+\S+)?\s*$')
# без года (o-site 2013): номер «команда.этап»
RLP_ROW2_RE = re.compile(r'^\s*(\d{1,4}\.\d)\s+(\S.*?)\s+(?:(' + RLP_QUAL + r')\s+)?()(НЕ\s+СТАРТ|\S+)'
                         r'(?:\s+(\d{1,2}:\d{2}:\d{2}))?(?:\s+(\d+|в/?к))?(?:\s+\S+)?\s*$', re.I)
RLP_GROUP2_RE = re.compile(r'^\s*([^,\s][^,]{0,30}),\s*(?:\d+\s*[хx]\s*)?\d+\s*КП\b')
RLP_GROUP3_RE = re.compile(r'^\s*(?:Мужчины|Женщины|Юноши|Девушки|Мальчики|Девочки|Смешанн\w*|Микст|Ветераны)\b[^\d,]{0,20}(?:\d+)?\s*$')
RLP_GROUP_RE = re.compile(r'^\s*([А-ЯЁA-Z][А-ЯЁA-Z]*(?:\s+(?:ДО\s+)?\d+(?:\s+ЛЕТ)?|\s+[А-ЯЁ]+)*)\s*$')


def is_relay_pdf(text: str) -> bool:
    return bool(re.search(r'Эстафет', text, re.I)) and any(RLP_HEAD_RE.match(x) for x in text.splitlines())


def parse_relay_pdf(text: str) -> Tuple[str, List[dict]]:
    """Официальный протокол эстафеты в PDF: результат каждого этапа и команды; места команд —
    из колонки «Место». Сплитов нет — только для секции res."""
    lines = text.splitlines()
    tparts = []
    for ln in lines:
        if RLP_HEAD_RE.match(ln) or re.match(r'\s*Эстафета', ln, re.I) or re.search(r'ПРОТОКОЛ', ln):
            break
        t = ' '.join(ln.split())
        if t and not re.search(r'КОМИТЕТ|ГАУ|РФСОО|федерац|судья', t, re.I):
            tparts.append(t)
    # pypdf (layout) разносит буквы заголовка («П Е Р В Е Н СТ ВО», «СА Н К Т -ПЕТЕРБУГА») — склеить
    title = re.sub(r'(?<![А-ЯЁ])((?:[А-ЯЁ]{1,2} ){2,}[А-ЯЁ]{1,2})(?![А-ЯЁ])', lambda mm: mm.group(1).replace(' ', ''),
                   '. '.join(tparts))
    title = re.sub(r'\b([А-ЯЁ]+) ([А-ЯЁ])\s?-', r'\1\2-', title).replace(' -', '-')
    classes: List[dict] = []
    cls, team, cand, row_re = None, None, '', RLP_ROW_RE
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        hm = RLP_HEAD_RE.match(ln)
        if hm:
            row_re = RLP_ROW_RE if hm.group(1) else RLP_ROW2_RE
            if cand:
                name = ' '.join(cand.split())
                cls = next((c for c in classes if c['name'] == name), None)
                if cls is None:
                    cls = OrderedDict([('name', name), ('controls', None), ('results', [])])
                    classes.append(cls)
            cand, team = '', None
            continue
        if OFP_HEAD_RE.match(ln):           # дальше личный протокол (Фитнес в «50 вёрст» 2022) — не эстафета
            cls, cand, team = None, '', None
            continue
        gm = RLP_GROUP2_RE.match(ln)
        if gm:
            cand = gm.group(1).strip()
            continue
        if RLP_GROUP3_RE.match(ln):         # «Мужчины» / «Женщины» строкой (o-site 2022)
            cand = s
            continue
        if RLP_GROUP_RE.match(ln) and not re.search(r'ЧЕМПИОНАТ|ПЕРВЕНСТВО|КУБОК|ВЕТЕРАН|КОМИТЕТ|ПРОТОКОЛ', s):
            cand = s
            continue
        if cls is None:
            continue
        if re.fullmatch(r'\d{1,3}', s):
            team = []                       # строка команды (номер по порядку)
            continue
        m = row_re.match(ln)
        if not m:
            continue
        mid = m.group(2)
        parts = re.split(r'\s{2,}', mid.strip(), maxsplit=1)
        if len(parts) == 2 and 2 <= len(parts[0].split()) <= 3:
            name, tm = parts
        else:
            w = mid.split()
            name, tm = ' '.join(w[:2]), ' '.join(w[2:])
        if team is None:
            team = []
        r = OrderedDict()
        r['name'] = ' '.join(name.split())
        if m.group(4) and m.group(4) != '0':    # «0» — год не указан
            r['year'] = int(m.group(4))
        if tm.strip():
            r['team'] = ' '.join(tm.split())
        r['bib'] = m.group(1)
        if m.group(3):
            r['rank'] = m.group(3)
        leg_t = seconds(m.group(5) or '')
        w5 = ' '.join((m.group(5) or '').split())
        word = None if leg_t is not None else 'DNS' if not w5 else (rule_status(w5) or status_of(w5) or 'NR')
        r['status'] = word or 'OK'
        r['place'] = None
        r['time'] = leg_t
        r['leg'] = len(team) + 1
        r['team_time'] = seconds(m.group(6) or '') if not any(x['status'] != 'OK' for x in team) and not word else None
        place = m.group(7) or ''
        r['team_place'] = int(place) if place.isdigit() else None
        if status_of(place) == 'NC' and r['status'] == 'OK':
            r['status'] = 'NC'
        team.append(r)
        cls['results'].append(r)
    classes = [c for c in classes if c['results']]
    if not classes:
        raise Unsupported('протокол эстафеты (PDF): участники не найдены')
    if not RES_MODE:
        raise Unsupported('протокол эстафеты (PDF): нет времён на КП')
    return title, classes


# --------------------------------------------------------------------------- #
#  PDF: эстафета SportOrg из шаблона Word (Химки 2026)                          #
# --------------------------------------------------------------------------- #
# «ЖЕНЩИНЫ  15 КП, 4.5 км» (имя группы бывает строкой выше), заголовок «№п/п Фамилия, имя
# Коллектив/Субъект РФ  Квал Номер ГР Результат Ком.рез-т Место», строка из одного числа — команда,
# под ней этапы; место команды — в строке первого этапа. «Непр. отметка» вместо времени команды — этап не
# зачтён. Группы, где у всех «команд» один человек (OpenO), — личные.

SWR_HEAD_RE = re.compile(r'^\s*№\s*п/п\s+Фамилия,\s*имя\s+Коллектив.*\bНомер\s+ГР\s+Результат\s+Ком\.\s*рез', re.I)
SWR_GROUP_RE = re.compile(r'^\s*(.*?)\s*,?\s+\d+\s*КП\b')
SWR_ROW_RE = re.compile(r'^\s+(\S.*?)\s{2,}(\S.*?)\s+(?:(' + RLP_QUAL + r')\s+)?(\d+)\s+(?:(\d{4})\s+)?'
                        r'(\d{1,2}:\d{2}:\d{2}|п\.\s*п\.\s*[\d.]+|[А-Яа-яё]\S*(?: \S+)*)'
                        r'(?:\s+(\d{1,2}:\d{2}:\d{2}|п\.\s*п\.\s*[\d.]+|[А-Яа-яё]\S*(?: \S+)*))?(?:\s+(\d+))?(?:\s+\d+)?\s*$')


def is_sportorg_relay_pdf(text: str) -> bool:
    return any(SWR_HEAD_RE.match(x) for x in text.splitlines())


def parse_sportorg_relay_pdf(text: str) -> Tuple[str, List[dict]]:
    """Эстафета SportOrg (Word → PDF): этапы и команды, без сплитов — только для секции res."""
    lines = text.splitlines()
    tparts: List[str] = []
    for ln in lines:
        if re.search(r'ПРОТОКОЛ', ln):
            break
        t = ' '.join(ln.split())
        if t and not re.search(r'sportorg', t, re.I):
            tparts.append(t)
    classes: List[dict] = []
    teams: Dict[str, List[List[dict]]] = {}
    prev, cand, cls = '', '', None
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        gm = SWR_GROUP_RE.match(' ' + ln)
        if gm:
            cand, cls, prev = gm.group(1).strip() or prev, None, ''
            continue
        if SWR_HEAD_RE.match(ln):
            cls = next((c for c in classes if c['name'] == cand), None)     # группа продолжается на новой странице
            if cls is None:
                cls = OrderedDict([('name', cand or 'Без группы'), ('controls', None), ('results', [])])
                classes.append(cls)
                teams[cls['name']] = []
            continue
        if cls is not None and re.fullmatch(r'\d{1,3}', s):
            teams[cls['name']].append([])
            continue
        m = SWR_ROW_RE.match(ln) if cls is not None else None
        if not m:
            prev = s
            continue
        if not teams[cls['name']]:
            teams[cls['name']].append([])
        team = teams[cls['name']][-1]
        r = OrderedDict([('name', ' '.join(m.group(1).split()))])
        if m.group(5):
            r['year'] = int(m.group(5))
        r['team'] = re.sub(r'\s+-(?=\S)', '-', ' '.join(m.group(2).split()))
        r['bib'] = m.group(4)
        if m.group(3):
            r['rank'] = m.group(3)
        leg_t, sum_t = seconds(m.group(6)), seconds(m.group(7) or '')
        broken = any(x['status'] != 'OK' for x in team)
        word = m.group(6) if leg_t is None else m.group(7) if m.group(7) and sum_t is None and not broken else None
        if broken and leg_t is not None and leg_t > 6 * 3600:
            word = '-'                      # «14:23:49» — время суток: предыдущий этап не финишировал
        r['status'] = 'OK' if word is None else rule_status(word) or ('MP' if re.search(r'непр|отмет', word, re.I) else None) \
            or status_of(word) or 'NR'
        r['place'] = None
        r['time'] = leg_t if word is None else None
        r['leg'] = len(team) + 1
        r['team_time'] = sum_t if word is None and all(x['status'] == 'OK' for x in team) else None
        r['team_place'] = int(m.group(8)) if m.group(8) else None
        team.append(r)
        cls['results'].append(r)
    for c in classes:
        solo = all(len(t) < 2 for t in teams[c['name']])
        for t in teams[c['name']]:
            place = next((r['team_place'] for r in t if r['team_place']), None)
            for r in t:
                r['team_place'] = place
                if solo:                    # личная группа в том же файле
                    r['place'] = place
                    for k in ('leg', 'team_time', 'team_place'):
                        r.pop(k)
    classes = [c for c in classes if c['results']]
    if not classes:
        raise Unsupported('эстафета SportOrg (PDF): участники не найдены')
    if not RES_MODE:
        raise Unsupported('эстафета SportOrg (PDF): нет времён на КП')
    return '. '.join(tparts), classes


# --------------------------------------------------------------------------- #
#  PDF: текст WinOrient, напечатанный из браузера (kfso.ru 2026: 20260220-res.pdf) #
# --------------------------------------------------------------------------- #
# Моноширинный текст: группа «Мужчины, 19 КП, 7.2 км», заголовок «№ Фамилия, имя  Коллектив  Квал ГР
# Номер Штраф Результат Отставан Место Очки», колонки — на тех же местах, что в заголовке.
# Эстафета: «… Номер Результат Ком. рез-т Место», строка из одного числа — команда, номер «2.1» — этап.

WOP_HEAD_RE = re.compile(r'^\s*№\s+(Фамилия,\s*имя\s+)(Коллектив\s+)(Квал\s+)(ГР\s+)Номер\s+(?:(Штраф)\s+)?Результат\b'
                         r'(.*)$', re.I)
WOP_REST_RE = re.compile(r'^\s*(\d{4}\s+)?(\d+(?:\.\d+)?)\s+(\S.*?)\s*$')
WOP_TIME_RE = re.compile(r'^(\d{1,2}:\d{2}:\d{2})(?:\s+(\d{1,2}:\d{2}(?::\d{2})?))?(?:\s+(\d+|в/?к))?(?:\s+\S+)?$', re.I)


def is_winorient_pdf(text: str) -> bool:
    return any(WOP_HEAD_RE.match(x) for x in text.splitlines())


def pdf_blank_pages(data: bytes) -> Tuple[int, int]:
    """(страниц почти без текста, всего страниц)."""
    import pypdf
    try:
        pages = pypdf.PdfReader(io.BytesIO(data), strict=False).pages
        return sum(1 for p in pages if len((p.extract_text() or '').split()) < 5), len(pages)
    except Exception:               # noqa: BLE001  только для текста ошибки
        return 0, 1


def parse_winorient_pdf(text: str) -> Tuple[str, List[dict]]:
    """Протокол результатов (личный или эстафета) — без сплитов, только для секции res."""
    lines = text.splitlines()
    tparts: List[str] = []
    for ln in lines:
        if RLP_GROUP2_RE.match(ln) or WOP_HEAD_RE.match(ln) or re.search(r'РЕЗУЛЬТАТ', ln):
            break
        t = ' '.join(ln.split())
        if t and not re.search(r'федерац|предпринимател|министерств|комитет|учрежден|судья', t, re.I):
            tparts.append(t)
    title = re.sub(r',?\s*номер-код\.?\s+спортивной\s+дисциплины\s+[\dА-Я]+', '', '. '.join(tparts), flags=re.I)
    classes: List[dict] = []
    cand, cls, cols, team = '', None, None, None
    for ln in lines:
        hm = WOP_HEAD_RE.match(ln)
        if hm:
            cols = [hm.start(i) for i in (1, 2, 3, 4)]
            cols[3] -= 1                    # «ГР» стоит над серединой года: «МСМК 1996»
            fine, relay = bool(hm.group(5)), bool(re.search(r'ком\.?\s*рез', hm.group(6), re.I))
            name = cand or 'Без группы'
            cls = next((c for c in classes if c['name'] == name), None)     # группа продолжается на новой странице
            if cls is None:
                cls = OrderedDict([('name', name), ('controls', None), ('results', [])])
                classes.append(cls)
            team = None
            continue
        gm = RLP_GROUP2_RE.match(ln)
        if gm and not re.match(r'\s*\d', ln):
            cand, cls = gm.group(1).strip(), None
            continue
        if cls is None or not ln.strip():
            continue
        if relay and re.fullmatch(r'\s*\d{1,3}\s*', ln):
            team = []
            continue
        m = WOP_REST_RE.match(ln[cols[3]:])
        name = ' '.join(ln[cols[0]:cols[1]].split())
        if not m or len(name.split()) < 2:
            continue
        r = OrderedDict([('name', name)])
        if m.group(1):
            r['year'] = int(m.group(1))
        club, rank = ' '.join(ln[cols[1]:cols[2]].split()), ln[cols[2]:cols[3]].strip()
        if club:
            r['team'] = club
        r['bib'] = m.group(2)
        if rank:
            r['rank'] = rank
        res = m.group(3)
        if fine:                            # «Штраф» — число перед результатом
            res = re.sub(r'^\d+\s+(?=\S)', '', res)
        tm = WOP_TIME_RE.match(res)
        place = (tm.group(3) or '') if tm else ''
        if tm:
            r['status'] = 'NC' if status_of(place) == 'NC' else 'OK'
        else:
            word = re.split(r'\s{2,}', res)[0]
            r['status'] = rule_status(word) or status_of(word) or 'NR'
        r['place'] = int(place) if place.isdigit() and not relay else None
        r['time'] = seconds(tm.group(1)) if tm else None
        if relay:
            if team is None:
                team = []
            r['leg'] = len(team) + 1
            ok = tm and all(x['status'] in ('OK', 'NC') for x in team)
            r['team_time'] = seconds(tm.group(2) or '') if ok else None
            r['team_place'] = int(place) if place.isdigit() else None
            team.append(r)
        cls['results'].append(r)
    classes = [c for c in classes if c['results']]
    if not classes:
        raise Unsupported('WinOrient (PDF): участники не найдены')
    if not RES_MODE:
        raise Unsupported('WinOrient (PDF): нет времён на КП')
    return title, classes


# --------------------------------------------------------------------------- #
#  sportident.online (ol_new): таблицы групп подряд                             #
# --------------------------------------------------------------------------- #

SI_TABLE_RE = re.compile(r"""<table[^>]*class=['"]tb_print['"].*?</table>""", re.S | re.I)
SI_TR_RE = re.compile(r'<tr\b[^>]*>(.*?)</tr>', re.S | re.I)
SI_CELL_RE = re.compile(r'<(t[dh])\b([^>]*)>(.*?)</t[dh]>', re.S | re.I)
SI_COLS = {'№пп': 'no', '№': 'no', 'фамилия,имя': 'name', 'коллектив': 'team', 'квал': 'rank', 'номер': 'bib',
           'гр': 'year', 'старт': 'start', 'чип': 'chip', 'результат': 'result', 'место': 'place', 'прим': 'info'}
SI_STATUS = [(re.compile(r'н\.?\s*старт|не\s*старт', re.I), 'DNS'), (re.compile(r'сош|dnf', re.I), 'DNF'),
             (re.compile(r'dsq|дискв', re.I), 'DSQ'), (re.compile(r'сн[яе]т|mp\b|п\.?\s*п', re.I), 'MP'),
             (re.compile(r'в/?к|nc\b', re.I), 'NC')]
SI_TIME_RE = re.compile(r'(?<![\d:])(\d{1,4}:\d{2}(?::\d{2})?)(?:[.,]\d+)?(?![\d:])')


def si_status(text: str) -> Optional[str]:
    return next((st for rx, st in SI_STATUS if rx.search(text or '')), None)


def si_person(o: OrderedDict, f: Dict[str, str]) -> None:
    name = ' '.join((f.get('name') or '').split())
    o['name'] = '' if name in ('.', '-') else name
    if re.fullmatch(r'\d{4}', f.get('year') or ''):
        o['year'] = int(f['year'])
    team = ' '.join((f.get('team') or '').split())
    if team and team not in ('.', '-'):
        o['team'] = team
    if f.get('rank'):
        o['rank'] = f['rank']


def parse_sportident(text: str) -> Tuple[str, List[dict]]:
    """sportident.online: таблицы групп (class tb_print) подряд. Личная группа: колонки по
    заголовку, КП — колонки th_ol («КП41 / 383м / 0,38км»), в ячейке время перегона (место) и
    под ним накопленное (место) — берётся накопленное; последняя ячейка без заголовка — финиш. Эстафета (колонки «на этапе» / «команды»): строка с одним числом — команда,
    дальше строки этапов «номер.этап»; место команды считается по времени команды на последнем
    этапе среди команд, у которых все этапы в порядке."""
    title, classes, seen = '', [], set()
    for tb in SI_TABLE_RE.findall(text):
        if tb in seen:      # пустая группа: сервер вместо неё отдаёт группу по умолчанию (942: «Фитнес 8» → «Женщины»)
            continue
        seen.add(tb)
        gname, head, ctrls, rows, relay = '', [], [], [], False
        for tr in SI_TR_RE.findall(tb):
            cells = SI_CELL_RE.findall(tr)
            if not cells:
                continue
            tag0, attr0, _ = cells[0]
            if 'name_comp' in attr0:
                title = title or ' '.join(cell_text(cells[0][2]).split())
                continue
            if 'name_grup' in attr0:
                gname = cell_text(cells[0][2]).split(',')[0].strip()
                continue
            if tag0.lower() == 'th':
                for tag, attr, body in cells:
                    t = cell_text(body)
                    if 'th_ol' in attr:
                        m = re.match(r'\s*КП\s*(\d+)', t, re.I)
                        ctrls.append(int(m.group(1)) if m else None)
                    elif t.lower() == 'время' and 'colspan' in attr.lower():
                        head += ['leg', 'cum']      # под ней — «на этапе» и «команды» (вторая строка)
                    elif t.lower() in ('на этапе', 'команды'):
                        relay = True
                    else:
                        head.append(SI_COLS.get(t.lower().replace(' ', ''), '' if t else 'mark'))
                continue
            rows.append([(attr, body) for _, attr, body in cells])
        if not head:
            continue
        cls = si_relay(gname, head, rows) if relay else si_individual(gname, head, ctrls, rows)
        if cls is not None:
            classes.append(cls)
    if not classes:
        raise Unsupported('sportident.online: таблиц групп нет')
    if not any(r['time'] is not None for c in classes for r in c['results']):
        raise Unsupported('sportident.online: результатов ещё нет')
    return title, classes


def si_individual(gname: str, head: List[str], ctrls: List[Optional[int]], rows) -> Optional[dict]:
    out = []
    n = len(head)
    for row in rows:
        if len(row) < n - 1:
            continue
        f = {k: cell_text(b) for k, (_, b) in zip(head, row) if k}
        o = OrderedDict()
        si_person(o, f)
        if f.get('bib'):
            o['bib'] = f['bib']
        t = seconds(f.get('result') or '')
        st = 'OK' if t is not None else si_status(f.get('result')) or si_status(f.get('info')) or 'NR'
        if t is not None and (si_status(f.get('info')) == 'NC' or re.search(r'в/?к', f.get('place') or '', re.I)):
            st = 'NC'
        if t is not None and si_status(f.get('info')) in ('MP', 'DSQ', 'DNF'):
            st = si_status(f.get('info'))
        o['status'] = st
        o['place'] = int(f['place']) if st == 'OK' and (f.get('place') or '').isdigit() else None
        o['time'] = t if st in ('OK', 'NC') else None
        if f.get('info') and st == 'OK':
            o['info'] = f['info']
        if ctrls:
            sp = []
            for attr, body in row[n:n + len(ctrls)]:
                times = SI_TIME_RE.findall(cell_text(body))
                sp.append(seconds(times[-1]) if times else None)
            o['splits'] = sp + [None] * (len(ctrls) - len(sp))
        else:
            # колонок КП в заголовке нет (общий старт, рассеивание): ячейки «перегон(код)» /
            # накопленное, «(fin)» — финиш, «.» — отметки нет
            p = []
            for _, body in row[n:]:
                pm = SI_PUNCH_RE.search(cell_text(body))
                if pm and pm.group(1).lower() != 'fin':
                    p.append([int(pm.group(1)), seconds(pm.group(2))])
            o['_p'] = p
        out.append(o)
    if not out:
        return None
    if ctrls:
        return OrderedDict([('name', gname), ('controls', list(ctrls)), ('results', out)])
    # дистанция — самая частая последовательность КП у финишировавших (если она у половины и
    # больше); у кого отметки другие (рассеивание, ошибки) — punches
    seqs = Counter(tuple(c for c, _ in o['_p']) for o in out if o['status'] == 'OK' and o['_p'])
    controls = None
    if seqs:
        seq, k = seqs.most_common(1)[0]
        if k * 2 >= sum(seqs.values()):
            controls = list(seq)
    for o in out:
        p = o.pop('_p')
        if not p:
            continue
        if controls is not None and [c for c, _ in p] == controls:
            o['splits'] = [t for _, t in p]
        else:
            o['punches'] = p
    return OrderedDict([('name', gname), ('controls', controls), ('results', out)])


SI_PUNCH_RE = re.compile(r'\(\s*(\d+|fin)\s*\)\s*\n\s*(\d{1,4}:\d{2}(?::\d{2})?)', re.I)


def si_relay(gname: str, head: List[str], rows) -> Optional[dict]:
    """Эстафета. После колонок заголовка у этапа бывают ячейки отметок без заголовков:
    «перегон(код КП)» и под ней время от старта команды; «(fin)» — финиш, «.» — отметки нет.
    Отметки — punches [код, время от старта этапа] (как у эстафет orgeo/WinOrient): из времени
    вычитается время команды после прошлого этапа (не известно — время команды минус время
    этапа; и его нет — null). Время этапа —
    разность времени команды с предыдущим этапом (в ячейке «на этапе» бывает мусор), иначе ячейка."""
    teams: List[List[OrderedDict]] = []
    prev: Optional[int] = 0
    for row in rows:
        texts = [cell_text(b) for _, b in row]
        if len(row) == 1:                   # строка команды (номер по порядку, не место)
            teams.append([])
            prev = 0
            continue
        f = {k: v for k, v in zip(head, texts) if k}
        m = re.fullmatch(r'(\d+)\.(\d+)', f.get('no') or texts[1] if len(texts) > 1 else '')
        if not teams:
            teams.append([])
        o = OrderedDict()
        si_person(o, f)
        if m:
            o['bib'] = f.get('no') or m.group(0)
        leg_t, cum = seconds(f.get('leg') or ''), seconds(f.get('cum') or '')
        if cum is not None and prev is not None and cum >= prev and (leg_t is not None or prev):
            leg_t = cum - prev
        elif leg_t is not None and cum is not None and leg_t > cum:
            leg_t = None                    # этап дольше всей команды — мусор в ячейке
        word = si_status(f.get('cum')) or si_status(f.get('leg')) or si_status(f.get('info'))
        if leg_t is not None and word in (None, 'NC'):
            st = word or 'OK'
        elif word:
            st = word
        else:
            st = 'NR' if o['name'] else 'DNS'
        o['status'] = st
        o['place'] = None
        o['time'] = leg_t if st in ('OK', 'NC') else None
        o['leg'] = int(m.group(2)) if m else None
        o['team_time'] = cum if st in ('OK', 'NC') else None
        o['team_place'] = None
        start = prev if prev is not None else (cum - leg_t if cum is not None and leg_t is not None else None)
        punches = []
        for t in texts[len(head):]:
            pm = SI_PUNCH_RE.search(t)
            if not pm or pm.group(1).lower() == 'fin':
                continue
            pt = seconds(pm.group(2))       # время от старта команды
            if pt is not None:
                pt = pt - start if start is not None and pt >= start else None   # -> от старта этапа
            if pt is not None and o['time'] is not None and pt > o['time']:
                pt = None                   # больше времени этапа — мусор (время суток)
            punches.append([int(pm.group(1)), pt])
        if punches:
            o['punches'] = punches
        prev = cum if st in ('OK', 'NC') and cum is not None else None
        teams[-1].append(o)
    teams = [t for t in teams if t]
    ok = [t for t in teams if all(x['status'] == 'OK' for x in t) and t[-1]['team_time'] is not None]
    ok.sort(key=lambda t: t[-1]['team_time'])
    for i, t in enumerate(ok):
        p = ok[i - 1][0]['team_place'] if i and ok[i - 1][-1]['team_time'] == t[-1]['team_time'] else i + 1
        for x in t:
            x['team_place'] = p
    rank = {id(t): i for i, t in enumerate(ok)}
    teams.sort(key=lambda t: rank.get(id(t), len(ok)))
    out = [x for t in teams for x in t]
    if not out:
        return None
    return OrderedDict([('name', gname), ('controls', None), ('results', out)])


PARSERS = {'Orgeo': ('orgeo-html', lambda t: parse_orgeo_html(t)), 'Reskeep': ('reskeep', lambda t: parse_reskeep(t)), 'O-Time': ('otime', lambda t: parse_otime(t)), 'SFR': ('sfr', parse_sfr), 'WinOrient': ('winorient', parse_winorient),
           'SportOrg': ('sportorg', parse_sportorg), 'sportident.online': ('sportident', parse_sportident)}


# --------------------------------------------------------------------------- #
#  Проверка                                                                     #
# --------------------------------------------------------------------------- #

def validate(classes: List[dict]) -> Tuple[List[str], int, int]:
    """Помечает участников, у которых данные не сходятся (поле invalid); возвращает
    список замечаний. Признак неверного разбора — структурные несовпадения (число
    сплитов не равно числу КП, у финишировавшего нет результата): если их больше
    MAX_INVALID от всех участников — файл бракуется (check_invalid; со старта с
    keep_invalid — нет). Порядок времён и места — свойства самих данных: такие участники
    только помечаются. -> (замечания, структурных несовпадений, участников)."""
    problems, total, broken = [], 0, 0
    for c in classes:
        free = c['controls'] is None
        n = 0 if free else len(c['controls'])
        last_time = None
        for r in c['results']:
            total += 1
            why = []
            own = 'punches' in r            # фактические отметки вместо сплитов по дистанции
            soft = r.pop('_soft', False)    # пометка о данных протокола, не о разборе
            if r.get('invalid'):            # разборщик уже пометил — привязать данные не удалось
                problems.append(f'{c["name"]}: {r["name"]} — {r["invalid"]}')
                if not soft:
                    broken += 1
                continue
            if not free and not own and 'splits' in r and len(r['splits']) != n:
                why.append(f'сплитов {len(r.get("splits") or [])}, КП {n}')
                broken += 1
            elif r['status'] == 'OK':
                got = [x[1] for x in r['punches']] if own else r.get('splits') or []
                got = [v for v in got if v is not None]
                if r['time'] is None:
                    why.append('статус OK без результата')
                    broken += 1
                else:
                    if any(b < a for a, b in zip(got, got[1:])):
                        why.append('накопленные времена убывают')
                    if r['time'] < 60:
                        why.append(f'результат {r["time"]} с — меньше минуты')
                    if got and got[-1] > r['time']:
                        why.append(f'время на КП {got[-1]} с больше результата {r["time"]} с')
                    if r.get('team_time') is not None and r['time'] > r['team_time']:
                        why.append(f'время этапа {r["time"]} с больше времени команды {r["team_time"]} с')
                    # места по времени — только при заданной дистанции: в рогейне и выборе
                    # места по очкам, даже если колонки очков в протоколе нет
                    if not free and 'points' not in r and r['place'] is not None \
                            and last_time is not None and r['time'] < last_time:
                        why.append(f'место {r["place"]} при результате лучше, чем у предыдущего')
                    if r['place'] is not None:
                        last_time = r['time']
            if why:
                r['invalid'] = '; '.join(why)
                problems.append(f'{c["name"]}: {r["name"]} — {r["invalid"]}')
    return problems, broken, total


def check_invalid(problems: List[str], broken: int, total: int, keep: bool = False) -> None:
    """Invalid, если структурных несовпадений больше MAX_INVALID от участников (и не keep)."""
    if not keep and total and broken > MAX_INVALID * total:
        more = f' … и ещё {len(problems) - 5}' if len(problems) > 5 else ''
        raise Invalid(f'не разобрано у {broken} из {total}: ' + '; '.join(problems[:5]) + more
                      + ' (если так и должно быть — --keep-invalid)')


def archive_why(data: bytes, fmt: str) -> str:
    """Почему архив не разобран. Протоколы из архивов достаёт sync_results.py (строки records.json — уже файлы
    из архива); сам архив доходит сюда, только если ни одного протокола в нём не узнано."""
    members = SR.zip_members(data) if fmt == 'zip' else SR.rar_members(data, fmt)
    if members is None:
        return f'архив {fmt} не распакован' + ('' if fmt == 'zip' else ' (нужна программа unrar или 7z)')
    members = [y for n, d in members for y in ((SR.zip_members(d) or []) if sniff(d) == 'zip' else [(n, d)])]
    pdfs = [d for _, d in members if sniff(d) == 'pdf']
    scans = sum(1 for d in pdfs if (lambda b: b[1] and b[0] * 2 > b[1])(pdf_blank_pages(d)))
    if scans:
        return 'архив %s: сканы без текста — %d из %d файлов, не разбираются' % (fmt, scans, len(members))
    exts = sorted({os.path.splitext(n)[1].lower() or '?' for n, _ in members})
    return 'архив %s: протоколов не узнано (файлов %d: %s)' % (fmt, len(members), ', '.join(exts))


def parse(data: bytes) -> Tuple[str, str, str, List[dict]]:
    """(разборщик — ключ PARSER_VERSIONS, программа, заголовок, группы). Ошибки — Unsupported, Invalid."""
    fmt = sniff(data)
    if fmt in ('text', 'rtf'):
        text = decode_text(data) if fmt == 'text' else rtf_rows(data)[1]
        if fmt == 'text' and is_orgeo(text):
            title, classes = parse_orgeo(text)
            return 'orgeo', 'Orgeo', title, classes
        if fmt == 'text' and re.match(r'\s*Version\s+\d', text) and '@SPLITS' in text[:400]:
            key, soft, (title, classes) = 'osv', 'OSV (WinSplits)', parse_osv(text)
        else:
            lines = text_lines(text)
            if re.search(r'№\s*п/п\s+Фамилия', text):
                raise Unsupported(f'формат файла {fmt}: WinOrient в текстовом файле не поддерживается')
            if not is_sfr_text(lines):
                raise Unsupported(f'формат файла {fmt}: вид протокола не определён')
            key, soft, (title, classes) = 'sfr-text', 'SFR (текст)', parse_sfr_text(lines, '')
        return key, soft, title, classes
    if fmt == 'xlsx':
        rows = xlsx_table(data)
        head = [str(v).strip().lower() for v in rows[0][:6]] if rows else []
        if len(head) < 6 or head[:2] + head[3:] != ST_HEAD[:2] + ST_HEAD[3:] or head[2] not in ('time', 'brief'):
            raise Unsupported('формат файла xlsx: вид протокола не определён')
        title, classes = parse_station_xlsx(rows)
        return 'stations-xlsx', 'выгрузка станций (XLSX)', title, classes
    if fmt == 'pdf':
        text = pdf_text(data)
        if not text.strip():
            raise Unsupported('PDF без текста (скан): не разбирается')
        if is_sportorg_pdf(text) or any(SOP_WORD_RE.match(x) for x in text.splitlines()):
            title, classes = parse_sportorg_pdf(text)
            return 'sportorg-pdf', 'SportOrg', title, classes
        if is_relay_pdf(text):
            title, classes = parse_relay_pdf(text)
            if is_official_pdf(text):       # в том же файле личные группы (Фитнес в «50 вёрст» 2022)
                try:
                    names = {c['name'] for c in classes}
                    classes += [c for c in parse_official_pdf(text)[1] if c['name'] not in names]
                except Unsupported:
                    pass
            return 'relay-pdf', 'официальный протокол эстафеты', title, classes
        if any(SFP_RELAY_HEAD_RE.match(x) for x in text.splitlines()):
            title, classes = parse_sfr_relay_pdf(text)
            return 'sfr-pdf', 'SFR (эстафета)', title, classes
        if is_sfr_pdf(text):
            title, classes = parse_sfr_pdf(text)
            return 'sfr-pdf', 'SFR', title, classes
        if is_excel_pdf(text):
            title, classes = parse_excel_pdf(text)
            return 'excel-pdf', 'протокол из Excel', title, classes
        plain = pdf_plain(data)
        if is_otime_pdf(plain):
            title, classes = parse_otime_pdf(plain)
            return 'otime-pdf', 'O-Time', title, classes
        if is_sportorg_relay_pdf(plain):
            title, classes = parse_sportorg_relay_pdf(plain)
            return 'sportorg-relay-pdf', 'SportOrg (эстафета, Word)', title, classes
        if is_marked_relay_pdf(plain):
            title, classes = parse_marked_relay_pdf(plain)
            return 'marked-relay-pdf', 'официальный протокол эстафеты (Word)', title, classes
        if is_stage_relay_pdf(plain):
            title, classes = parse_stage_relay_pdf(plain)
            return 'stage-relay-pdf', 'протокол эстафеты (Excel)', title, classes
        if is_official_pdf(plain):
            title, classes = parse_official_pdf(plain)
            return 'official-pdf', 'официальный протокол (Word)', title, classes
        if is_official_pdf(text):           # «№п/» и «п» строкой ниже (Универсиада 2024): только с расположением
            title, classes = parse_official_pdf(text)
            return 'official-pdf', 'официальный протокол (Word)', title, classes
        if is_winorient_pdf(plain):
            title, classes = parse_winorient_pdf(plain)
            return 'winorient-pdf', 'WinOrient (PDF)', title, classes
        blank, total = pdf_blank_pages(data)
        if blank * 2 > total:               # скан, где распознаны только отдельные страницы (список судей)
            raise Unsupported('PDF — скан: страниц без текста %d из %d, не разбирается' % (blank, total))
        raise Unsupported('формат файла pdf: вид протокола не определён (разбираются SportOrg, SFR, '
                          'официальные протоколы из Word (и эстафеты) и протокол из Excel)')
    if fmt in ('zip', 'rar', '7z'):
        raise Unsupported(archive_why(data, fmt))
    if fmt != 'html':
        raise Unsupported(f'формат файла {fmt}')
    text = decode_text(data)
    soft = software_of(text)
    key, parser = PARSERS.get(soft) or ('', None)
    if soft == 'Orgeo' and not OGH_TABLE_RE.search(text):   # только ссылка на orgeo в чужом файле
        key, parser = '', None
    if is_rogaine_table(text):
        key, soft, parser = 'rogaine-table', 'программа результатов рогейна', parse_rogaine_table
    elif is_printout(text):
        key, soft, parser = 'printout', soft or 'распечатки', parse_printout
    elif parser is None and is_excel_html(text):
        key, soft, parser = 'excel-html', 'WinOrient (Excel)', parse_excel_html
    elif parser is None and is_pre_results(text):
        key, soft, parser = 'pre-results', 'протокол текстом', parse_pre_results
    elif parser is None and is_sfr_text(text_lines(text)):
        m = re.search(r'<title>(.*?)</title>', text, re.S | re.I)
        page_title = ' '.join(cell_text(m.group(1)).split()) if m else ''
        key, soft, parser = 'sfr-text', 'SFR (текст)', lambda t: parse_sfr_text(text_lines(t), page_title)
    if parser is None:
        raise Unsupported(f'программа {soft or "не определена"}')
    title, classes = parser(text)
    return key, soft, title, classes



def convert(data: bytes, want: str) -> Tuple[OrderedDict, List[str], int, int]:
    """Секция JSON (software, title, classes), замечания по участникам, число структурных
    несовпадений и участников (для check_invalid). want — split или res: для res годятся
    и протоколы без колонок КП, а сплиты из секции убираются."""
    global RES_MODE
    RES_MODE = want == 'res'
    try:
        key, soft, title, classes = parse(data)
    finally:
        RES_MODE = False
    if want == 'split' and not any(any(v is not None for v in r.get('splits') or [])
                                   or any(t is not None for _, t in r.get('punches') or [])
                                   for c in classes for r in c['results']):
        raise Unsupported(f'{soft or "протокол"}: нет времён на КП')
    if want == 'res':                       # сплиты — в секции split; здесь проверяются только результаты
        for c in classes:
            for r in c['results']:
                r.pop('splits', None)
                r.pop('punches', None)
    problems, broken, total = validate(classes)
    if want == 'res':
        for c in classes:
            c.pop('controls', None)
    compact(classes)
    return OrderedDict([('parser', key), ('converter', PARSER_VERSIONS[key]), ('software', soft), ('title', title),
                        ('classes', classes)]), problems, broken, total


def has_data(r: dict) -> bool:
    return r.get('time') is not None or any(v is not None for v in r.get('splits') or []) \
        or any(t is not None for _, t in r.get('punches') or [])


def compact(classes: List[dict]) -> None:
    """Вид для записи (после проверки): пустые поля (null, "", []) не пишутся; splits из
    одних null — тоже; null внутри splits остаются (место в списке = КП). name — только если
    протокол не дал фамилию и имя раздельно, иначе last и first (name = «last first»).
    Строка без имени, без времени и без отметок (пустой резервный номер) убирается."""
    for c in classes:
        if c.get('controls') is None:
            c.pop('controls', None)
        rows = []
        for r in c['results']:
            if not (r.get('name') or r.get('last') or r.get('first')) and not has_data(r):
                continue
            if r.get('splits') is not None and all(v is None for v in r['splits']):
                del r['splits']
            for k in [k for k, v in r.items() if v is None or v == '' or v == []]:
                del r[k]
            if ('last' in r or 'first' in r) and r.get('name') == ' '.join(
                    x for x in (r.get('last'), r.get('first')) if x):
                del r['name']
            rows.append(r)
        c['results'] = rows


# --------------------------------------------------------------------------- #
#  Файл JSON                                                                    #
# --------------------------------------------------------------------------- #

SECTIONS = ('split', 'res')
SECTION_TITLE = {'split': 'Сплиты', 'res': 'Результаты'}
F_STARTERS, F_FINISHERS = 'starters', 'finishers'


def dump(doc: dict) -> str:
    """JSON: по участнику в строке, без отступов — файл короче и читается глазами."""
    j = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))   # noqa: E731
    out = ['{']
    keys = list(doc)
    for i, k in enumerate(keys):
        comma = ',' if i < len(keys) - 1 else ''
        if k not in SECTIONS:
            out.append(f'{j(k)}:{j(doc[k])}{comma}')
            continue
        out.append(f'{j(k)}:[')
        for si, st in enumerate(doc[k]):
            out.append('{' + ''.join(f'{j(sk)}:{j(sv)},' for sk, sv in st.items() if sk != 'classes'))
            out.append('"classes":[')
            for ci, c in enumerate(st['classes']):
                head = ','.join(f'{j(ck)}:{j(cv)}' for ck, cv in c.items() if ck != 'results')
                out.append(f'{{{head},"results":[')
                for ri, r in enumerate(c['results']):
                    out.append(j(r) + (',' if ri < len(c['results']) - 1 else ''))
                out.append(']}' + (',' if ci < len(st['classes']) - 1 else ''))
            out.append(']}' + (',' if si < len(doc[k]) - 1 else ''))
        out.append(']' + comma)
    out.append('}')
    return '\n'.join(out) + '\n'


def people(st: dict) -> int:
    return sum(len(c['results']) for c in st.get('classes') or [])


def invalid_count(st: dict) -> int:
    return sum(1 for c in st.get('classes') or [] for r in c['results'] if r.get('invalid'))


def started(r: dict) -> bool:
    """Стартовал: всё, кроме «не старт» (DNS) и «результата нет» (NR) без времени и без
    единой отметки — так в протоколах обычно записана неявка."""
    if r.get('status') == 'DNS':
        return False
    if r.get('status') == 'NR' and r.get('time') is None \
            and not any(v is not None for v in r.get('splits') or []) \
            and not any(t is not None for _, t in r.get('punches') or []):
        return False
    return True


def unique_rows(st: dict) -> List[dict]:
    """Строки протокола старта без повторов: та же строка (номер bib, имя, этап эстафеты, время,
    статус) в другой группе («Абсолют», «М_осн» + возрастная) считается один раз. Тот же человек
    с другим временем (вторая дистанция в тот же день) — два старта. Номер без имени — не повтор
    (в рогейне у членов команды один номер). Без номера — каждая строка."""
    out, seen = [], set()
    for c in st.get('classes') or []:
        for r in c['results']:
            bib = r.get('bib')
            if bib not in (None, '') and (r.get('name') or r.get('last')):
                key = (str(bib), r.get('name'), r.get('last'), r.get('first'), r.get('leg'), r.get('time'), r.get('status'))
                if key in seen:
                    continue
                seen.add(key)
            out.append(r)
    return out


def counts(st: dict) -> Tuple[int, int]:
    """(стартовало, с зачётным результатом) в протоколе старта, без повторов (unique_rows). Считаются люди:
    в эстафете, где один человек идёт несколько этапов (2 чел. × 4 этапа), он — один раз."""
    group = {id(r): c.get('name') for c in st.get('classes') or [] for r in c['results']}
    began, done, n, k = set(), set(), 0, 0
    for r in unique_rows(st):
        who = (r.get('name'), r.get('last'), r.get('first'))
        key = (group[id(r)], who, r.get('year'), r.get('team')) if r.get('leg') and any(who) else None
        if started(r) and (key is None or key not in began):
            n += 1
            began.add(key)
        if finished(r) and (key is None or key not in done):
            k += 1
            done.add(key)
    return n, k


def finished(r: dict) -> bool:
    """С результатом: зачётный (OK) или вне конкурса (NC) со временем."""
    return r.get('status') == 'OK' or r.get('status') == 'NC' and r.get('time') is not None


# --------------------------------------------------------------------------- #
#  Записи календаря и их файлы (external/results/records.json)                  #
# --------------------------------------------------------------------------- #

def row_key(row: dict) -> str:
    """Чем строка records.json отличается от других: адрес, а без него — локальный путь."""
    return row.get('url') or row.get('local') or ''


def file_key(row: dict) -> str:
    """Один файл — одна ссылка: локальная копия; день orgeo (JSON и выгрузка) — один."""
    if row.get('source') == 'orgeo' and row.get('orgeo') is not None:
        return 'orgeo:%s:%s' % (row['orgeo'], row.get('day'))
    return row.get('local') or row_key(row)


def orgeo_day(local: Optional[str]) -> Optional[str]:
    """Ключ дня orgeo (как file_key) по имени копии «orgeo.ru/51805/3_2026-06-28.json»; иначе None."""
    m = re.match(r'orgeo\.ru/(\d+)/(\d+)[_.]', local or '')
    return 'orgeo:%s:%s' % m.groups() if m else None


def links(rec: dict, f: str) -> List[dict]:
    """Ссылки секции записи без повторов (одна копия файла — одна ссылка; у дня orgeo
    берётся JSON, а не выгрузка)."""
    out, seen = [], set()
    rows = sorted(rec.get(f) or [], key=lambda r: r.get('source') == 'orgeo' and r.get('format') != 'orgeo-json')
    for row in rows:
        k = file_key(row)
        if k not in seen:
            seen.add(k)
            out.append(row)
    return out


def iso(s) -> Optional[str]:
    return str(s)[:10] if s and re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(s)[:10]) else None


def rec_days(rec: dict) -> Tuple[Optional[str], Optional[str]]:
    d0 = iso(rec.get('date'))
    d1 = iso(rec.get('endDate')) or d0
    return d0, max(d0, d1) if d0 and d1 else d1


NAME_DATES = [
    (re.compile(r'(?<!\d)((?:19|20)\d\d)[._-]?(\d\d)[._-]?(\d\d)(?!\d)'), 'ymd'),
    (re.compile(r'(?<!\d)(\d\d)[._-]?(\d\d)[._-]?((?:19|20)\d\d)(?!\d)'), 'dmy'),
    (re.compile(r'(?<!\d)(\d\d)(\d\d)(\d\d)(?!\d)'), 'six'),
    (re.compile(r'(?<!\d)(\d{1,2})[._-](\d{1,2})[._-](\d\d)(?!\d)'), 'dmy2'),
]


def name_date(name: str, d0: Optional[str], d1: Optional[str]) -> Optional[str]:
    """Дата старта в имени файла (250118_split.htm, Split2_090525.htm, 2017_10_14, 14.10.17):
    у шести цифр пробуются ГГММДД и ДДММГГ. Берётся, только если она одна и входит в даты записи."""
    import datetime
    if not d0:
        return None
    base = posixpath.basename(urllib.parse.unquote(urllib.parse.urlsplit(name).path)) or name
    found = set()

    def add(y, m, d):
        y = int(y)
        y += 2000 if y < 70 else 1900 if y < 100 else 0
        try:
            s = datetime.date(y, int(m), int(d)).isoformat()
        except ValueError:
            return
        if d0 <= s <= (d1 or d0):
            found.add(s)
    for rx, kind in NAME_DATES:
        for m in rx.finditer(base):
            a, b, c = m.groups()
            if kind == 'ymd':
                add(a, b, c)
            elif kind == 'dmy':
                add(c, b, a)
            elif kind == 'six':
                add(a, b, c)
                add(c, b, a)
            else:
                add(c, b, a)
    return found.pop() if len(found) == 1 else None


class Paths:
    def __init__(self, a):
        tools = os.path.dirname(os.path.abspath(__file__))
        self.root = os.path.abspath(a.root or os.path.dirname(tools))
        self.store = os.path.abspath(a.store or os.path.join(self.root, 'external', 'results'))
        self.out = os.path.abspath(a.out_dir or os.path.join(self.root, 'data', 'results'))
        self.head_dates: Dict[str, List[str]] = {}
        ipath = os.path.join(self.store, 'index.json')
        if os.path.exists(ipath):
            with open(ipath, encoding='utf-8') as fh:
                for e in (json.load(fh).get('files') or {}).values():
                    if e.get('path') and e.get('dates'):
                        self.head_dates[e['path']] = e['dates']

    def local(self, row: dict) -> Optional[str]:
        """Файл строки records.json на диске или None. Путь «./docs/…» — от корня сайта; sync_results.py
        пишет такие файлы без «./» («docs/…», «./» — в url)."""
        loc = row.get('local')
        if not loc:
            return None
        path = os.path.join(self.root, loc[2:]) if loc.startswith('./') else os.path.join(self.store, loc)
        if not os.path.isfile(path) and (row.get('url') or '').startswith('./'):
            path = os.path.join(self.root, loc)
        return path if os.path.isfile(path) else None

    def json_path(self, rid: str, rec: dict) -> str:
        m = re.search(r'(\d{4})', str(rec.get('date') or '')) or re.search(r'_(\d{4})\d{4}', rid)
        return os.path.join(self.out, m.group(1) if m else 'other', rid + '.json')

    def rel(self, path: str) -> str:
        return os.path.relpath(path, self.root).replace(os.sep, '/')

    def start_date(self, rec: dict, row: dict) -> Tuple[Optional[str], str]:
        """(дата старта, откуда она): день orgeo; однодневная запись — её дата; дата в имени
        файла; единственная дата заголовка протокола (index.json) в днях записи."""
        d0, d1 = rec_days(rec)
        if row.get('source') == 'orgeo' and iso(row.get('date')):
            return iso(row['date']), 'orgeo'
        if d0 and d0 == d1:
            return d0, 'запись'
        for name in (row.get('url'), row.get('local')):
            d = name_date(name or '', d0, d1)
            if d:
                return d, 'имя файла'
        days = [x for x in self.head_dates.get(row.get('local') or '', []) if d0 and d0 <= x <= (d1 or d0)]
        if len(days) == 1:
            return days[0], 'заголовок'
        return None, ''


def load_doc(path: str) -> Optional[OrderedDict]:
    if not os.path.exists(path):
        return None
    with open(path, encoding='utf-8') as f:
        doc = json.load(f, object_pairs_hook=OrderedDict)
    for k in SECTIONS:                      # файлы первой версии: секция — один протокол
        if isinstance(doc.get(k), dict):
            doc[k] = [doc[k]]
    return doc


def new_doc(rid: str, rec: dict) -> OrderedDict:
    doc = OrderedDict([('format', FORMAT), ('version', VERSION), ('event', rid)])
    for k in ('date', 'endDate', 'name'):
        if rec.get(k):
            doc[k] = rec[k]
    return doc


def put_section(doc: OrderedDict, f: str, starts: Optional[list]) -> OrderedDict:
    """Документ с секцией f (пустая или None — без неё); секции всегда в порядке split, res."""
    out = OrderedDict((k, v) for k, v in doc.items() if k not in SECTIONS)
    for k in SECTIONS:
        v = starts if k == f else doc.get(k)
        if v:
            out[k] = sorted(v, key=start_order)
    return out


def start_order(st: dict):
    return (st.get('date') or '', str(st.get('race') or ''))


def start_id(st: dict) -> Tuple[Optional[str], Optional[str]]:
    return st.get('date'), st.get('race')


def start_label(st: dict) -> str:
    return ' '.join(x for x in (st.get('date') or 'без даты', st.get('race') or '') if x)


SHA: Dict[str, Tuple[int, int, str]] = {}        # путь -> (mtime_ns, размер, sha256[:16]); хранится между запусками
CACHE: Dict[Tuple[str, str], tuple] = {}          # (sha, секция) -> ('ok', тело, замечания, несовп., всего) | ('err', вид, текст)


def file_sha(path: str) -> str:
    st = os.stat(path)
    got = SHA.get(path)
    if got and got[0] == st.st_mtime_ns and got[1] == st.st_size:
        return got[2]
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    sha = h.hexdigest()[:16]
    SHA[path] = (st.st_mtime_ns, st.st_size, sha)
    return sha


def work(job: Tuple[str, str]) -> tuple:
    """Разбор одного файла (в отдельном процессе): (путь, секция) -> результат для CACHE."""
    path, f = job
    try:
        with open(path, 'rb') as fh:
            body, problems, broken, total = convert(fh.read(), f)
        return ('ok', body, problems, broken, total)
    except Unsupported as e:
        return ('err', 'Unsupported', str(e))
    except Invalid as e:
        return ('err', 'Invalid', str(e))
    except Exception as e:      # noqa: BLE001
        return ('err', 'Exception', '%s: %s' % (type(e).__name__, str(e)[:200]))


def get_body(path: str, sha: str, f: str, keep: bool = False) -> Tuple[OrderedDict, List[str]]:
    res = CACHE.get((sha, f))
    if res is None:
        res = CACHE[(sha, f)] = work((path, f))
    if res[0] == 'ok':
        check_invalid(res[2], res[3], res[4], keep)
        return res[1], res[2]
    raise {'Unsupported': Unsupported, 'Invalid': Invalid}.get(res[1], RuntimeError)(res[2])


LEAD_JUNK_RE = re.compile(r'^[\s._*?~\\/\-\ufffd\ue000-\uf8ff]+(?=[^\W_])')   # «_Резерв», «.Ж35», «**Казаков», значок orgeo
TEAM_JUNK_RE = re.compile(r'^[\s._*~\\/\->,;=\ufffd\ue000-\uf8ff]+(?=[^\W_])')   # «.Азимут», «__ЛИЧНО», «>Сестрорецк»
BROKEN_I = '\ufffd?'          # «И» (d0 98) испорчена в источнике: 0x98 нет в cp1251 → «?» (reskeep 817)


def tidy_name(v):
    """Имя участника или группы (у команды — TEAM_JUNK_RE в tidy_names): без мусора в начале (метки организаторов), с починенной «И».
    Остаток должен начинаться с буквы или цифры; имя из одного мусора («.», «???») не трогается."""
    if not isinstance(v, str) or not v:
        return v
    if BROKEN_I in v:
        v = re.sub(r'\ufffd\?(?=[а-яё])', 'И', v)
    return LEAD_JUNK_RE.sub('', v) or v


def tidy_names(st: dict) -> None:
    for c in st.get('classes') or []:
        if c.get('name'):
            c['name'] = tidy_name(c['name'])
        for r in c.get('results') or []:
            for k in ('name', 'last', 'first'):
                if r.get(k):
                    r[k] = tidy_name(r[k])
            t = r.get('team')
            if t and isinstance(t, str):
                t = re.sub(r'\ufffd\?(?=[а-яё])', 'И', t) if BROKEN_I in t else t
                r['team'] = TEAM_JUNK_RE.sub('', t) or t     # «#хэштег», «@ник», кавычки остаются


def make_start(path: str, row: dict, f: str, manual: bool, date: Optional[str], race: Optional[str],
               how: str = '', keep: bool = False) -> Tuple[OrderedDict, List[str]]:
    sha = file_sha(path)
    body, problems = get_body(path, sha, f, keep)
    st = OrderedDict()
    if date:
        st['date'] = date
    if race:
        st['race'] = race
    if manual:
        st['manual'] = True
    if row.get('url'):
        st['source'] = row['url']
    if row.get('local'):
        st['local'] = row['local']
    if how and not manual:
        st['date_from'] = how
    if keep:
        st['keep_invalid'] = True
    st['sha256'] = sha
    days = sorted({c['day'] for c in body.get('classes') or [] if c.get('day')})
    if days:                                    # в файле несколько дней (<h1> с датой): берётся день старта
        if len(days) > 1 and date not in days:
            raise Unsupported('в файле дни %s — укажите дату старта: «ФАЙЛ@ДАТА»' % ', '.join(days))
        body = OrderedDict(body)
        body['classes'] = [OrderedDict((k, v) for k, v in c.items() if k != 'day') for c in body['classes']
                           if c.get('day', date) == date or len(days) == 1]
    st.update(body)
    tidy_names(st)
    for k in [k for k, v in st.items() if k != 'classes' and (v is None or v == '' or v == [])]:
        del st[k]                               # пустые поля не пишутся (title без заголовка)
    return st, problems


# --------------------------------------------------------------------------- #
#  Автоматический режим                                                         #
# --------------------------------------------------------------------------- #

class Item:
    """Строка отчёта о секции записи: старт или ссылка, которую не удалось взять."""
    def __init__(self, state: str, label: str, text: str = '', st: Optional[dict] = None,
                 rows: Optional[list] = None, alt: Optional[list] = None):
        self.state, self.label, self.text, self.st, self.rows = state, label, text, st, rows or []
        self.alt = alt or []        # другие файлы старта, которые автоматика пропустила (для ручного режима)

    def to_dict(self) -> dict:
        """Для отчёта и convert-status.json: без самого протокола — только сводка."""
        d = {'state': self.state, 'label': self.label}
        if self.text:
            d['text'] = self.text
        if self.st is not None:
            s, fin = counts(self.st)
            d['info'] = {'software': self.st.get('software'), 'groups': len(self.st.get('classes') or []),
                         'starters': s, 'finishers': fin, 'invalid': invalid_count(self.st)}
            if self.st.get('date_from') not in (None, 'запись'):
                d['info']['date_from'] = self.st['date_from']
        if self.rows:               # l — local: по нему ручной режим находит файл однозначно
            d['rows'] = [{k: v for k, v in (('k', row_key(r)), ('l', r.get('local')), ('kind', r.get('kind'))) if v}
                         for r in self.rows]
        if self.alt:
            d['alt'] = [{k: v for k, v in (('k', row_key(r)), ('l', r.get('local')), ('kind', r.get('kind'))) if v}
                        for r in self.alt]
        return d


STATE_TITLE = OrderedDict([
    ('auto', 'сделан автоматически'),
    ('manual', 'сделан вручную'),
    ('many', 'ссылок на старт больше одной — нужен ручной режим'),
    ('fail', 'не разобран'),
    ('nofile', 'нет копии файла'),
    ('stale', 'JSON по ссылке, которой в записи больше нет'),
    ('child', 'файл есть у записи дня (parent)'),
    ('online', 'страница, а не протокол — не в счёт'),
    ('none', 'ссылок нет'),
])
PROBLEM_ORDER = ['many', 'fail', 'stale', 'nofile', 'manual', 'auto', 'child', 'online', 'none']


def section_state(items: List[dict]) -> str:
    """Состояние секции для сводки: самое важное из её строк."""
    states = {i['state'] for i in items} or {'none'}
    return next(s for s in PROBLEM_ORDER if s in states)


# Несколько файлов сплитов на старт, и ровно один из них с o-site.spb.ru (остальные —
# reskeep, orgeo и т.п.): берётся файл o-site (решение Triton 18.12.2026). Сайт — по адресу
# ссылки, а без адреса — по пути копии.
PREFER_SPLIT = 'o-site.spb.ru'


def link_site(row: dict) -> str:
    u = row.get('url') or ''
    host = (urllib.parse.urlsplit(u).hostname or '') if u else (row.get('local') or '').split('/')[0]
    host = host.lower()
    return host[4:] if host.startswith('www.') else host


def is_manual(row: dict) -> bool:
    """Файл из external/results/manual: отдельный (source manual) или копия ссылки, скачанная вручную."""
    return row.get('source') == 'manual' or bool(row.get('manual')) or \
        str(row.get('local') or '').startswith('manual/')


def preferred_split(lst: list):
    """(строка, how) файла o-site, если на старт несколько файлов и с o-site ровно один; иначе None."""
    ours = [x for x in lst if link_site(x[0]) == PREFER_SPLIT]
    return ours[0] if len(lst) > 1 and len(ours) == 1 else None


READABLE = ('html', 'text', 'rtf', 'xlsx')     # что вообще разбирается (по sniff); XLS, DOC, ZIP — нет
_PDF_OK: Dict[str, bool] = {}                   # путь -> PDF SportOrg (разбирается) или нет


def readable_pdf(path: str) -> bool:
    """PDF в счёт, только если это протокол SportOrg (другие PDF сплитов не дают). Быстро, без
    разбора: SportOrg печатают из браузера — в метаданных заголовок «… - SportOrg» или браузер
    (Chrome/Skia) как программа; тогда — простой текст последней страницы (подпись «SportOrg»).
    Разбор с расположением колонок (секунды на файл) — потом, в процессах."""
    if path not in _PDF_OK:
        ok = False
        try:
            import pypdf
            import logging
            logging.getLogger('pypdf').setLevel(logging.ERROR)
            reader = pypdf.PdfReader(path, strict=False)
            meta = reader.metadata or {}
            title, creator = str(meta.get('/Title') or ''), str(meta.get('/Creator') or '') + ' ' + \
                str(meta.get('/Producer') or '')
            if 'sportorg' in title.lower():
                ok = True
            elif re.search(r'mozilla|chrome|skia|firefox|safari', creator, re.I) and reader.pages:
                ok = 'sportorg' in (reader.pages[-1].extract_text() or '').lower()
        except Exception:               # noqa: BLE001  нет pypdf, битый файл
            ok = False
        _PDF_OK[path] = ok
    return _PDF_OK[path]


def readable(P: Paths, row: dict) -> bool:
    """Файл ссылки есть и его формат разбирается (без разбора — только по сигнатуре)."""
    path = P.local(row)
    if path is None:
        return False
    try:
        with open(path, 'rb') as fh:
            data = fh.read(8192)
            if data[:2] == b'PK':
                data += fh.read()
    except OSError:
        return False
    kind = sniff(data)
    if kind == 'pdf':
        return readable_pdf(path)
    return kind in READABLE


def race_names(rows: List[dict]) -> List[str]:
    """Названия забегов по именам файлов (без расширения); одинаковые — с номером."""
    out: List[str] = []
    for i, r in enumerate(rows, 1):
        nm = posixpath.splitext(posixpath.basename(r.get('local') or row_key(r)))[0] or 'забег %d' % i
        out.append(nm if nm not in out else '%s (%d)' % (nm, i))
    return out


def people_set(st: dict) -> set:
    return {' '.join(sorted((r.get('name') or ' '.join(x for x in (r.get('last'), r.get('first')) if x)).lower().split()))
            for c in st.get('classes') or [] for r in c['results']} - {''}


def same_people(sts: List[dict]) -> Optional[Tuple[int, int, str]]:
    """Первая пара стартов, у которых больше половины участников общие (от меньшего):
    (i, j, «общих участников N%»), иначе None."""
    sets = [people_set(s) for s in sts]
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            a, b = sets[i], sets[j]
            if a and b and len(a & b) > 0.5 * min(len(a), len(b)):
                return i, j, 'общих участников %d%%' % (100 * len(a & b) // min(len(a), len(b)))
    return None


def same_protocol(sts: List[dict]) -> Optional[Tuple[dict, dict]]:
    """Первая пара стартов с совершенно одинаковым протоколом (те же группы, дистанции,
    участники, времена и сплиты; порядок групп не важен): (лишний, оставляемый). Оставляется прямой файл, а не копия
    из архива, затем файл o-site.spb.ru, затем первый по порядку."""
    # группы — в порядке файла; порядок групп не важен, поэтому сравниваются отсортированные
    keys = [json.dumps(sorted(json.dumps(c, ensure_ascii=False, sort_keys=True) for c in s.get('classes') or []),
                       ensure_ascii=False) for s in sts]
    for i in range(len(sts)):
        for j in range(i + 1, len(sts)):
            if sts[i].get('classes') and keys[i] == keys[j]:
                a, b = sts[i], sts[j]
                rank = lambda x: (from_archive(x), link_site({'url': x.get('source'), 'local': x.get('local')})  # noqa: E731
                                  != PREFER_SPLIT)
                return (b, a) if rank(a) <= rank(b) else (a, b)
    return None


def dup_note(e: dict) -> str:
    """Пометка в отчёте о пропущенном файле (элемент поля duplicates старта)."""
    if e.get('archive'):
        return 'та же копия в архиве %s пропущена' % src_name(e)
    return 'такой же протокол в %s — пропущен' % src_name(e)


def src_name(st: dict) -> str:
    """Короткое имя файла старта: из адреса, иначе из копии."""
    return posixpath.basename(urllib.parse.urlsplit(st.get('source') or '').path or st.get('local') or '') \
        or st.get('local') or '?'


ARCHIVE_RE = re.compile(r'\.(zip|rar|7z)(?:$|[?#])', re.I)


def from_archive(st: dict) -> bool:
    """Старт сделан из файла, распакованного из архива (адрес ссылки — архив)."""
    return bool(ARCHIVE_RE.search(st.get('source') or '')) or '.unpacked/' in (st.get('local') or '')


def file_day(row: dict, near: Optional[str]) -> Optional[str]:
    """День протокола, распакованного из архива: дата в имени файла, не дальше
    15 дней от near. В архиве протоколы всех дней, а ссылка на него стоит в записи каждого дня."""
    import datetime
    if not near or not row.get('local') or not from_archive({'source': row.get('url'), 'local': row.get('local')}):
        return None
    try:
        d = datetime.date.fromisoformat(near)
    except ValueError:
        return None
    a, b = ((d + datetime.timedelta(days=k)).isoformat() for k in (-15, 15))
    return name_date(row['local'], a, b)


def kids_pair(rows: List[dict]) -> bool:
    """Два протокола результатов с одного сайта, «16156.pdf» и «16156k.pdf»: взрослые и дети (O-Time, markir) —
    разные забеги одного дня."""
    stems = sorted((os.path.splitext(r.get('local') or '')[0] for r in rows), key=len)
    return len(stems) == 2 and bool(stems[0]) and stems[1].lower() == stems[0].lower() + 'k'


# Мужчины и женщины в разных файлах — два забега одного старта (решение Triton 31.12.2026)
SEX_RACE = {'M': 'Мужчины', 'W': 'Женщины'}
GROUP_WORDS = [(re.compile(r'\b(муж|юнош|мальч|юниоры|men\b|boys)', re.I), 'm'),
               (re.compile(r'\b(жен|девуш|девоч|юниорк|women\b|girls)', re.I), 'f')]
GROUP_CODE = re.compile(r'(?<![^\W_])Н?([МMЖWДHD])(?=$|[\s_\-,.(]|\d|[А-ЯA-Z](?![^\W_]))')


def group_sex(name):
    """Пол по названию группы: 'm', 'f' или '' (общая, не ясно)."""
    found = {sex for rx, sex in GROUP_WORDS if rx.search(name)}
    if re.search(r'(?<![^\W_])(МЖ|ЖМ|MW|WM|MX)', name):
        return ''
    if not found:
        for m in GROUP_CODE.finditer(name):
            c = m.group(1)
            if c in 'HDД' and not re.match(r'\s?\d\d', name[m.end():]):     # H21, D21; а «D» — дистанция
                continue
            found.add('m' if c in 'МMH' else 'f')
    return found.pop() if len(found) == 1 else ''


def file_name_sex(row: dict) -> Optional[str]:
    """'M' | 'W' по имени файла («velo-zh-sprint.pdf»); не говорит — None."""
    for u in (row.get('url') or row.get('source'), row.get('local')):
        s = SR.sexes_of(u) if u else ()
        if len(s) == 1:
            return next(iter(s))
    return None


def start_sex(st: dict) -> Optional[str]:
    """'M' | 'W', если в протоколе группы одного пола; оба — None. Пол — по названиям групп; если ни одно
    из них его не называет — по имени файла."""
    names = [str(c.get('name') or '').strip() for c in st.get('classes') or [] if c.get('results')]
    got = [{'m': 'M', 'f': 'W'}.get(group_sex(n)) or ('M' if re.match(r'Ю\s?-?\d\d', n) else '') for n in names]
    if not names:
        return None
    if not any(got):
        return file_name_sex({'url': st.get('source'), 'local': st.get('local')})
    return got[0] or None if len(set(got)) == 1 else None


def sex_pair(sts: List[dict]) -> bool:
    """Ровно два протокола: один — только мужские группы, другой — только женские, общих участников нет."""
    return len(sts) == 2 and {start_sex(s) for s in sts} == {'M', 'W'} and not (people_set(sts[0]) & people_set(sts[1]))


RUFSO_VIEW = re.compile(r'https?://rufso\.orgeo\.ru/result/view/(\d+)/s/(\d+)', re.I)


def auto_section(P: Paths, rec: dict, f: str, old: Optional[list], prune: bool, child_files: Dict[str, str],
                 log: List[str], collect: Optional[list] = None, keep_invalid: bool = False) -> Tuple[list, List[Item]]:
    """Автоматический режим для секции f записи: (новый список стартов, строки отчёта).
    Старт — день или забег. На старт ровно одна ссылка — конвертируется; на одну дату
    несколько ссылок (предварительные и окончательные, разные сервисы, пролог и финал) —
    вручную (кроме сплитов, где файл o-site.spb.ru ровно один, — берётся он). Дни orgeo — разные старты, даже в одну дату (номер дня). Если ссылок
    несколько, а у какой-то дату не узнать — вся секция вручную. Ручные старты не трогаются.
    collect — список: только собрать файлы, которые надо разобрать, [(путь, секция)]."""
    old = list(old or [])
    manual = [s for s in old if s.get('manual')]
    manual_dates0 = {s.get('date') for s in manual}
    autos = [s for s in old if not s.get('manual') and s.get('date') not in manual_dates0]
    # у ручного старта — его файл: из отчёта можно скопировать команду (в т.ч. «⧉ сложить»)
    items: List[Item] = [Item('manual', start_label(s), st=s,
                              rows=[{'url': s.get('source'), 'local': s.get('local')}] if s.get('source') or s.get('local')
                              else None) for s in manual]
    manual_dates = {s.get('date') for s in manual}
    rows = []
    for row in links(rec, f):
        k = file_key(row)
        if k in child_files:                # общая запись: этот файл — у записи дня
            items.append(Item('child', '', 'у записи %s' % child_files[k], rows=[row]))
            continue
        if row.get('kind') == 'online':
            # страница онлайн-сервиса (orgeo.ru/live/#/…, соцсети; с копией или без): протокола в ней нет — не в
            # счёт, иначе из-за неё (без даты) вся секция уходила в ручной режим
            items.append(Item('online', '', 'не в счёт', rows=[row]))
            continue
        if row.get('kind') == 'other' and (not row.get('local') or row.get('format') == 'html'):
            if not any(x.get('local') and x.get('kind') != 'other' for x in links(rec, f)):
                items.append(Item('online', '', 'протокола на странице нет', rows=[row]))
            continue                        # страница без протокола (новость, фото, видео) — не в счёт
        rows.append(row)
    # страница ФСОР rufso.orgeo.ru/result/view/<событие>/s/<день> — тот же протокол, что JSON orgeo этого
    # дня: есть JSON в этой же секции — берётся он (в нём все группы и коды КП), страница не в счёт
    og_days = {(str(r.get('orgeo')), str(r.get('day'))) for r in rows if r.get('format') == 'orgeo-json'}
    if og_days:
        rows = [r for r in rows if not (RUFSO_VIEW.match(r.get('url') or '')
                                        and RUFSO_VIEW.match(r['url']).groups() in og_days)]
    # запись одного дня, а архив — на все дни: файлы других дней (дата в имени файла) не в счёт
    d0, d1 = rec_days(rec)
    strangers: List[dict] = []
    if d0 and d0 == d1 and len(rows) > 1:
        far = [r for r in rows if file_day(r, d0) not in (None, d0)]
        if len(far) < len(rows):
            strangers = far
            rows = [r for r in rows if r not in far]
    # старты-кандидаты: (дата, старт) -> строки
    groups: Dict[Tuple[Optional[str], Optional[str]], List[Tuple[dict, str]]] = OrderedDict()
    undated = []
    for row in rows:
        d, how = P.start_date(rec, row)
        if d is None and len(rows) > 1:
            undated.append(row)
            continue
        groups.setdefault((d, None), []).append((row, how))
    if undated:
        items.append(Item('many', 'без даты', 'ссылок %d, у %d дату старта не узнать' % (len(rows), len(undated)),
                          rows=rows))
        groups = OrderedDict()
    # дни orgeo в одну дату — разные старты (номер дня); с чужим файлом в ту же дату — вручную
    plan: Dict[Tuple[Optional[str], Optional[str]], Tuple[dict, str]] = OrderedDict()
    notes: Dict[Tuple[Optional[str], Optional[str]], str] = {}
    alts: Dict[Tuple[Optional[str], Optional[str]], List[dict]] = {}     # пропущенные файлы старта
    race_groups: List[Tuple[Optional[str], List[str], List[dict], str]] = []
    for (d, _), lst in groups.items():
        if d in manual_dates:               # старты этой даты сделаны вручную; остальные файлы даты —
            used = {x for m in manual for x in (m.get('local'), m.get('source')) if x}   # в отчёт: их
            mit = next((i for i in items if i.state == 'manual' and i.st.get('date') == d), None)  # можно взять
            for x in lst:
                if mit and not ({x[0].get('local'), row_key(x[0])} & used) and x[0] not in mit.alt:
                    mit.alt.append(x[0])
            continue
        skipped = []
        # скан (текста в PDF нет) или архив, где не узнано ни одного протокола (внутри одни сканы), рядом с протоколом — не в счёт
        strange = 'пропущены файлы других дней: %s' % ', '.join(
            posixpath.basename(r['local']) for r in strangers) if strangers else ''
        scans = [x for x in lst if x[0].get('kind') == 'unknown' and x[0].get('format') == 'pdf'
                 or x[0].get('kind') in ('other', 'unknown') and x[0].get('format') in ('zip', 'rar', '7z')]
        if f == 'res' and scans and len(scans) < len(lst):
            lst = [x for x in lst if x not in scans]
            skipped = [x[0] for x in scans]
        if f == 'split' and len(lst) > 1:   # сплиты: файлы форматов, которые не разбираются, не в счёт
            ok = [x for x in lst if readable(P, x[0])]
            if ok:
                skipped += [x[0] for x in lst if x not in ok]
                lst = ok
        skip_note = ('пропущены (формат не разбирается): %s' % ', '.join(
            posixpath.basename(r.get('local') or row_key(r)) for r in skipped)) if skipped else ''
        skip_note = '; '.join(x for x in (strange, skip_note) if x)
        skipped += strangers
        # сплиты из базы Reskeep (sync_results собирает их, когда в файле организаторов результатов
        # нет) — запасной источник: есть на старт другой файл сплитов — берётся он
        rk = [x for x in lst if x[0].get('format') == 'reskeep-html'] if f == 'split' else []
        if rk and len(rk) < len(lst):
            lst = [x for x in lst if x not in rk]
            skipped += [x[0] for x in rk]
            skip_note = '; '.join(x for x in (skip_note, 'пропущены сплиты из базы Reskeep (есть другой файл)') if x)
        og = [x for x in lst if x[0].get('source') == 'orgeo' and x[0].get('day') is not None]
        pref = preferred_split(lst) if f == 'split' else None
        sites = {link_site(x[0]) for x in lst}
        man = [x for x in lst if is_manual(x[0])]
        if len(lst) > 1 and len(man) == 1:
            # файл, скачанный вручную (external/results/manual), — главнее всех (решение Triton 19.12.2026)
            plan[(d, None)] = man[0]
            alts[(d, None)] = [x[0] for x in lst if x is not man[0]] + skipped
            notes[(d, None)] = '; '.join(x for x in ('взят файл, скачанный вручную (есть и %s)' % ', '.join(
                sorted({link_site(x[0]) for x in lst if x is not man[0]})), skip_note) if x)
        elif len(lst) == 1:
            plan[(d, None)] = lst[0]
            if skip_note:
                notes[(d, None)] = skip_note
                alts[(d, None)] = skipped
        elif pref is not None:
            plan[(d, None)] = pref
            alts[(d, None)] = [x[0] for x in lst if x is not pref] + skipped
            notes[(d, None)] = '; '.join(x for x in ('взят файл %s (есть и %s)' % (PREFER_SPLIT, ', '.join(
                sorted({link_site(x[0]) for x in lst if x is not pref}))), skip_note) if x)
        elif len(og) == len(lst) and len({x[0].get('day') for x in og}) == len(og):
            for x in og:
                plan[(d, 'день %s' % x[0]['day'])] = x
        elif not og and len(sites) == 1 and (f == 'split' or kids_pair([x[0] for x in lst])):
            # несколько файлов сплитов с одного сайта в один день — разные забеги (дети,
            # лабиринт, ветераны…); название забега — имя файла. Если у файлов окажутся
            # одни и те же участники (два варианта одного протокола) — вручную (same_people)
            names = race_names([x[0] for x in lst])
            for x, nm in zip(lst, names):
                plan[(d, nm)] = x
                notes[(d, nm)] = '; '.join(y for y in ('забег %d из %d (файлы с одного сайта)' % (
                    names.index(nm) + 1, len(lst)), skip_note) if y)
            race_groups.append((d, names, [x[0] for x in lst], 'site'))
        elif all(readable(P, x[0]) for x in lst) or \
                len(lst) <= 4 and any(file_name_sex(x[0]) for x in lst) and all(P.local(x[0]) for x in lst):
            # несколько файлов на старт: разбираются все — если протоколы совершенно одинаковые,
            # это один протокол (берётся один файл); иначе — вручную (см. проверку ниже)
            names = race_names([x[0] for x in lst])
            for x, nm in zip(lst, names):
                plan[(d, nm)] = x
                if skip_note:
                    notes[(d, nm)] = skip_note
            race_groups.append((d, names, [x[0] for x in lst], 'many'))
        else:
            items.append(Item('many', d or 'без даты', 'ссылок на старт %d' % len(lst), rows=[x[0] for x in lst]))
    keep: List[dict] = []
    done_ids = set()

    def prev_of(d: Optional[str], race: Optional[str], row: dict) -> Optional[dict]:
        return next((s for s in autos if start_id(s) == (d, race)), None) or \
            next((s for s in autos if s.get('date') == d and s.get('local') and s.get('local') == row.get('local')), None)

    def fresh(prev: Optional[dict], row: dict, sha: str) -> bool:
        return prev is not None and (prev.get('local') == row.get('local') or prev.get('source') == row.get('url')) \
            and prev.get('sha256') == sha and up_to_date(prev)
    # файлы, которые в прошлый раз оказались копией другого (поле duplicates у старта): если оба
    # файла не менялись, второй не разбирается заново
    known_dup: Dict[Tuple[Optional[str], Optional[str]], dict] = {}
    for (d, race), (row, how) in plan.items():
        path = P.local(row)
        if path is None or not row.get('local'):
            continue
        sha = file_sha(path)
        for s in autos:
            if s.get('date') == d and any(e.get('local') == row['local'] and e.get('sha256') == sha
                                          for e in s.get('duplicates') or []):
                srow = next((r for r, _ in plan.values() if r.get('local') == s.get('local')), None)
                spath = P.local(srow) if srow is not None else None
                if spath is not None and fresh(s, srow, file_sha(spath)):
                    known_dup[(d, race)] = s
    for (d, race), (row, how) in plan.items():
        label = start_label({'date': d, 'race': race})
        if (d, race) in known_dup:
            done_ids.add((d, race))
            continue
        prev = prev_of(d, race, row)
        path = P.local(row)
        if path is None:
            items.append(Item('nofile', label, row.get('kind') or ('копии нет' if not row.get('local')
                                                                     else 'файла нет на диске'), prev, [row]))
            if prev is not None:
                keep.append(prev)
                done_ids.add(start_id(prev))
            continue
        sha = file_sha(path)
        if fresh(prev, row, sha):
            keep.append(prev)
            done_ids.add(start_id(prev))
            items.append(Item('auto', label, notes.get((d, race), ''), st=prev, rows=[row],
                              alt=alts.get((d, race))))
            continue
        if collect is not None:
            if (sha, f) not in CACHE:
                collect.append((path, f, sha))
            continue
        try:
            keep_bad = keep_invalid or bool(prev is not None and prev.get('keep_invalid'))
            st, problems = make_start(path, row, f, False, d, race, how, keep_bad)
        except (Unsupported, Invalid) as e:
            why = ('не поддерживается: %s' if isinstance(e, Unsupported) else 'данные не сходятся: %s') % e
            items.append(Item('fail', label, why, prev, [row]))
            if prev is not None:
                keep.append(prev)
                done_ids.add(start_id(prev))
            continue
        except Exception as e:      # noqa: BLE001
            items.append(Item('fail', label, 'ошибка: %s: %s' % (type(e).__name__, str(e)[:200]), prev, [row]))
            if prev is not None:
                keep.append(prev)
                done_ids.add(start_id(prev))
            continue
        keep.append(st)
        done_ids.add(start_id(st))
        items.append(Item('auto', label, '; '.join(x for x in (notes.get((d, race), ''), (
            'замечаний: %d, например: %s' % (len(problems), problems[0])) if problems else '') if x), st, [row],
            alt=alts.get((d, race))))
    # несколько файлов на одну дату (с одного сайта — забеги; с разных — кандидаты):
    #  * совершенно одинаковые протоколы — один протокол: лишний файл пропускается, предупреждение;
    #  * копия из архива с теми же участниками, что и прямой файл, — пропускается;
    #  * с одного сайта, но участники одни и те же (варианты одного протокола) — вручную;
    #  * с разных сайтов — один старт, только если все файлы оказались одним протоколом.
    for d, names, grows, kind in race_groups:
        locs = [r.get('local') for r in grows]
        known = [(nm, known_dup[(d, nm)]) for nm in names if (d, nm) in known_dup]
        for _, owner in known:              # прежние копии: пометки как в прошлый раз
            for it in items:
                if it.state == 'auto' and it.st is owner:
                    for e in owner.get('duplicates') or []:
                        why = dup_note(e)
                        if why not in it.text:
                            it.text = '; '.join(x for x in (it.text, why) if x)

        def started() -> List[dict]:
            return [x for x in keep if x.get('date') == d and x.get('local') in locs]

        def drop(gone: dict, other: dict, why: str) -> None:
            nonlocal keep, items
            e = OrderedDict((k, gone[k]) for k in ('source', 'local', 'sha256') if gone.get(k))
            if why.startswith('та же копия'):
                e['archive'] = True
            other['duplicates'] = [x for x in other.get('duplicates') or [] if x.get('local') != e.get('local')] + [e]
            keep = [x for x in keep if x is not gone]
            items = [it for it in items if not (it.state == 'auto' and it.st is gone)]
            for it in items:
                if it.state == 'auto' and it.st is other:
                    it.text = '; '.join(x for x in (it.text, why) if x)
        own = {x.get('local') for x in started()}
        for x in started():                 # копии, которых больше нет или которые стали своим стартом
            dl = [e for e in x.get('duplicates') or [] if e.get('local') in locs and e.get('local') not in own]
            if dl:
                x['duplicates'] = dl
            else:
                x.pop('duplicates', None)
        dropped = 0
        warn: List[str] = []                # в лог — только если старт в итоге взят (иначе — вручную)
        while True:                         # одинаковые протоколы
            sts = started()
            pair = same_protocol(sts)
            if pair is None:
                break
            gone, other = pair
            nm = src_name(gone)
            drop(gone, other, dup_note({'source': gone.get('source'), 'local': gone.get('local')}))
            warn.append('предупреждение: %s %s — файлы %s и %s одинаковые, взят %s' % (
                f, d or 'без даты', src_name(other), nm, src_name(other)))
            dropped += 1
        dup, pair_mw = None, False
        if kind == 'site':
            while True:
                sts = started()
                dup = same_people(sts)
                if dup is None:
                    break
                pair2 = (sts[dup[0]], sts[dup[1]])
                arch = [x for x in pair2 if from_archive(x)]
                if len(arch) != 1:
                    break
                drop(arch[0], pair2[0] if pair2[1] is arch[0] else pair2[1],
                     dup_note({'source': arch[0].get('source'), 'local': arch[0].get('local'), 'archive': True}))
                dropped += 1
            ok = dup is None
        else:                               # с разных сайтов: все файлы — один протокол
            left = len(grows) - dropped - len(known)
            pair_mw = left == 2 and sex_pair(started())     # мужчины и женщины — два забега
            ok = pair_mw or left == 1 and len(started()) == 1
        if ok:
            log.extend(warn)
            sts = started()
            for s in sts if pair_mw else ():
                race = SEX_RACE[start_sex(s)]
                if s.get('race') != race:   # после date, как в остальных стартах
                    rest = [(k, v) for k, v in s.items() if k not in ('date', 'race')]
                    s.clear()
                    s.update([('date', d)] if d else [])
                    s['race'] = race
                    s.update(rest)
                for it in items:
                    if it.st is s:
                        it.label = start_label(s)
                        it.text = '; '.join(x for x in ('мужчины и женщины в разных файлах — два забега', it.text) if x)
            if len(sts) == 1:               # остался один файл: это старт дня, а не забег
                if sts[0].get('race') in names:
                    sts[0].pop('race')
                for it in items:
                    if it.st is sts[0]:
                        it.label = start_label(sts[0])
                        it.text = re.sub(r'забег \d+ из \d+ \(файлы с одного сайта\)(; )?', '', it.text)
            continue
        bad = ['%s: %s' % (posixpath.basename(it.rows[0].get('local') or ''), it.text) for it in items
               if it.state == 'fail' and it.rows and it.rows[0].get('local') in locs]
        ids = {(d, nm) for nm in names}
        keep = [x for x in keep if not (x.get('date') == d and x.get('local') in locs)]
        done_ids -= ids
        items = [it for it in items if not (it.state in ('auto', 'fail', 'nofile') and it.rows
                                            and it.rows[0].get('local') in locs)]
        if kind == 'site':
            items.append(Item('many', d or 'без даты', 'файлов %d с одного сайта, но участники одни и те же (%s) — '
                              'похоже на варианты одного протокола' % (len(grows), dup[2]), rows=grows))
        else:
            items.append(Item('many', d or 'без даты', '; '.join(['ссылок на старт %d' % len(grows)] + bad), rows=grows))
    planned = {r.get('local') for r, _ in plan.values() if r.get('local')}
    split_locals = {r.get('local') for r in links(rec, 'split') if r.get('local')} if f == 'res' else set()
    # прежние автоматические старты, которых в плане нет
    for s in autos:
        if start_id(s) in done_ids:
            continue
        if s.get('local') in planned and any(k[0] == s.get('date') for k in plan) \
                and not any(start_id(x) == start_id(s) for x in keep):
            continue                        # тот же файл теперь — старт с другим названием (забег)
        if any(s.get('local') and s.get('local') == r.get('local') or s.get('source') and s.get('source') == r.get('url')
               for r in rows):
            keep.append(s)                  # ссылка на месте (старт стал «вручную» — JSON прежний)
            items.append(Item('auto', start_label(s), 'прежний JSON', s))
        elif s.get('local') in split_locals:
            # файл со сплитами теперь только в секции split (решение Triton 19.12.2026): результаты,
            # сделанные из него прежде, убираются сразу, без --prune
            log.append('удалён старт %s %s: файл со сплитами (%s) теперь только в секции split' % (
                f, start_label(s), s.get('local')))
        elif s.get('local') in child_files or orgeo_day(s.get('local')) in child_files:
            # протокол дня перешёл от общей записи к записи дня (решение Triton 31.12.2026) — сразу, без --prune
            log.append('старт %s %s теперь у записи %s' % (f, start_label(s), child_files.get(s['local']) or child_files[orgeo_day(s['local'])]))
        elif orgeo_day(s.get('local')) and any(orgeo_day(r.get('local')) == orgeo_day(s['local']) for r in rows):
            # тот же день orgeo теперь с другой датой (программа: «День приезда» не в счёт)
            log.append('удалён старт %s %s: у дня orgeo теперь другая дата' % (f, start_label(s)))
        elif prune:
            log.append('удалён старт %s %s: его ссылки в записи больше нет' % (f, start_label(s)))
        else:
            keep.append(s)
            items.append(Item('stale', start_label(s), 'источник: %s' % (s.get('source') or s.get('local')), s))
    if not items and not rows:
        items.append(Item('none', ''))
    return manual + keep, items


# --------------------------------------------------------------------------- #
#  Ручной режим                                                                 #
# --------------------------------------------------------------------------- #

def pick_file(P: Paths, rec: Optional[dict], spec: str) -> Tuple[dict, str]:
    """Файл для ручного режима: путь к файлу на диске или часть адреса / имени файла из
    records.json этой записи (ищется в обеих секциях). -> (строка records.json, путь)."""
    if os.path.isfile(spec):
        path = os.path.abspath(spec)
        if path.startswith(P.store + os.sep):           # как в records.json: от external/results
            loc = os.path.relpath(path, P.store).replace(os.sep, '/')
        elif path.startswith(P.root + os.sep):          # от корня сайта
            loc = './' + P.rel(path)
        else:                                           # вне сайта — только имя файла
            loc = os.path.basename(path)
        return {'local': loc, 'source': 'manual'}, path
    rows, seen = [], set()
    for f in SECTIONS:
        for row in (rec or {}).get(f) or []:
            k = row.get('local') or row_key(row)
            hay = ' '.join(str(row.get(x) or '') for x in ('url', 'local')).lower()
            if spec.lower() in hay and k not in seen:
                seen.add(k)
                rows.append(row)
    if not rows:
        raise SystemExit('«%s»: такого файла нет ни на диске, ни среди ссылок записи' % spec)
    if len(rows) > 1:
        raise SystemExit('«%s» подходит к нескольким ссылкам записи, уточните:\n  ' % spec
                         + '\n  '.join(row_key(r) for r in rows))
    path = P.local(rows[0])
    if path is None:
        raise SystemExit('%s: копии файла нет (local: %s)' % (row_key(rows[0]), rows[0].get('local')))
    return dict(rows[0]), path


def split_spec(spec: str) -> Tuple[str, Optional[str], Optional[str]]:
    """«ФАЙЛ@ГГГГ-ММ-ДД Название» -> (файл, дата, название старта); обе части после @ необязательны.
    «+» или «=» в конце (пометка счёта участников) здесь отрезается — см. count_mark."""
    if '@' not in spec:
        return spec, None, None
    name, tail = spec.rsplit('@', 1)
    m = re.match(r'\s*(\d{4}-\d{2}-\d{2})?\s*(.*?)\s*[+=]?\s*$', tail)
    return name, m.group(1), m.group(2) or None


COUNT_MARKS = {'+': 'sum', '=': 'max'}   # пометка в конце ручного старта -> поле старта


def count_mark(spec: str) -> Optional[str]:
    """Пометка счёта участников в конце «ФАЙЛ@ДАТА Название»: «+» — 'sum' (забеги складываются
    с другими стартами даты с «+»), «=» — 'max' (протоколы одного старта: из стартов даты с «=»
    берётся тот, где стартовало больше); иначе None."""
    t = spec.rstrip()
    return COUNT_MARKS.get(t[-1:]) if '@' in spec else None


def manual(P: Paths, a, records: dict, cal) -> Optional[dict]:
    """Ручной режим: --id ID [--split ФАЙЛ …] [--res ФАЙЛ …]."""
    rid = a.id[0]
    rec = records.get(rid)
    if rec is None:
        raise SystemExit('%s: записи нет в records.json. Положите файл в external/results/manual/%s/ '
                         'и запустите sync_results.py --offline' % (rid, rid))
    path = P.json_path(rid, rec)
    doc = load_doc(path) or new_doc(rid, rec)
    d0, d1 = rec_days(rec)
    for f, specs in (('split', a.split), ('res', a.res)):
        if not specs:
            continue
        starts = list(doc.get(f) or [])
        for spec in specs:
            if spec == '-':
                starts = []
                print('%s: секция %s убрана' % (rid, f))
                continue
            if spec == 'auto':
                starts = [s for s in starts if not s.get('manual')]
                starts, items = auto_section(P, rec, f, starts, False, child_files_of(rid, records, cal), [],
                                             keep_invalid=a.keep_invalid)
                for it in items:
                    print('%s: %s %s — %s %s' % (rid, f, it.label, STATE_TITLE[it.state], it.text))
                continue
            name, date, race = split_spec(spec)
            row, fpath = pick_file(P, rec, name)
            if date is None:
                date, _ = P.start_date(rec, row)
            if date and d0 and not (d0 <= date <= (d1 or d0)):
                print('%s: внимание: дата %s вне дат записи %s..%s' % (rid, date, d0, d1))
            if date is None and d0 != d1:
                print('%s: дату старта для %s не узнать — укажите её: «%s@ГГГГ-ММ-ДД»' % (rid, name, name))
            try:
                st, problems = make_start(fpath, row, f, True, date, race, keep=a.keep_invalid)
                if count_mark(spec):
                    st[count_mark(spec)] = True
            except (Unsupported, Invalid) as e:
                raise SystemExit('%s: %s%s — не разобран: %s' % (
                    rid, row_key(row), ' (копия %s)' % row['local'] if row.get('local') and row.get('local') != row_key(row)
                    else '', e))
            # ручной старт заменяет старт с той же датой и названием и все автоматические
            # старты этой даты (дата теперь — за ручным режимом)
            starts = [s for s in starts if start_id(s) != start_id(st)
                      and not (race is None and not s.get('race') and s.get('date') == date)
                      and not (not s.get('manual') and s.get('date') == date)] + [st]
            print('%s: %s %s%s <- %s (%s, групп %d, участников %d%s)' % (
                rid, f, start_label(st), ' (+ складывать)' if st.get('sum') else ' (= по максимуму)' if st.get('max') else '', row_key(row), st['software'], len(st['classes']), people(st),
                ', замечаний %d' % len(problems) if problems else ''))
            for p in problems[:10]:
                print('   не сходится:', p)
        doc = put_section(doc, f, starts)
    res = write_doc(path, doc, a.dry_run)
    print('%s %s' % (P.rel(path), {'written': 'записан', 'same': 'без изменений', 'removed': 'удалён',
                                   '': 'нет секций — файла нет'}[res]))
    return doc


# --------------------------------------------------------------------------- #
#  Календарь: parent, starters, finishers                                        #
# --------------------------------------------------------------------------- #

ID_RE = re.compile(r"""(?m)^[ \t]*id\s*:\s*['"]([^'"]+)['"]""")
PARENT_RE = re.compile(r"""(?m)^[ \t]*parent\s*:\s*['"]([^'"]+)['"]""")
META_RE = re.compile(r"""(?m)^[ \t]*(date|endDate|name|region)\s*:\s*(?:'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)")""")
START_RE = re.compile(r"""(?m)^[ \t]*start\s*:\s*(\[[^\]\n]*\]|'[^'\n]*'|"[^"\n]*")""")
QUOTED_RE = re.compile(r"""['"]([^'"]+)['"]""")
TYPE_RE = re.compile(r"""(?m)^[ \t]*type\s*:\s*(\[[^\]]*\]|'[^'\n]*'|"[^"\n]*")""")
COUNTS_RE = re.compile(r"""(?m)^[ \t]*starters\s*:""")
FLAG_RE = re.compile(r"""(?m)^[ \t]*(major|russialoppet|cancelled)\s*:\s*([^,\n/]+)""")


JS_TOKEN_RE = re.compile(r"""'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*"|`(?:[^`\\]|\\.)*`|//[^\n]*|/\*.*?(?:\*/|$)""", re.S)


def no_comments(text: str) -> str:
    """Текст JS без комментариев (// и /* */; кавычки-строки не трогаются, переводы строк
    остаются): закомментированные записи и поля не считаются."""
    return JS_TOKEN_RE.sub(lambda m: m.group() if m.group()[0] in '\'"`' else
                           re.sub(r'[^\n]', ' ', m.group()), text)


class Parents:
    """parent записей по тексту calendar-*.js (быстро, без разбора записей): поле относится
    к ближайшему id выше. -> .parent {id: parent}, .children {parent: [id]}; .meta {id: {date,
    endDate, name, start, type, region, major, russialoppet, cancelled, file}} — все записи календаря (для карты в отчёте)."""
    def __init__(self, js: str):
        self.parent: Dict[str, str] = {}
        self.children: Dict[str, List[str]] = {}
        self.meta: Dict[str, dict] = {}
        if not os.path.isdir(js):
            return
        for fn in sorted(os.listdir(js)):
            if not SR.SC.DATA_FILE.fullmatch(fn):
                continue
            with open(os.path.join(js, fn), encoding='utf-8', errors='replace') as fh:
                text = no_comments(fh.read())
            marks = sorted([(m.start(), 'id', m.group(1)) for m in ID_RE.finditer(text)]
                           + [(m.start(), 'parent', m.group(1)) for m in PARENT_RE.finditer(text)]
                   + [(m.start(), 'start', QUOTED_RE.findall(m.group(1))) for m in START_RE.finditer(text)]
                   + [(m.start(), 'type', QUOTED_RE.findall(m.group(1))) for m in TYPE_RE.finditer(text)]
                   + [(m.start(), 'counts', True) for m in COUNTS_RE.finditer(text)]
                   + [(m.start(), m.group(1), m.group(2).strip() not in ('false', '0', "''", '""', 'null'))
                      for m in FLAG_RE.finditer(text)]
                           + [(m.start(), m.group(1), re.sub(r'\\(.)', r'\1', m.group(2) if m.group(2) is not None
                                                             else m.group(3) or ''))
                              for m in META_RE.finditer(text)])
            cur = None
            for _, kind, val in marks:
                if kind == 'id':
                    cur = val
                    self.meta.setdefault(cur, {'file': fn})
                elif kind in ('date', 'endDate', 'name', 'start', 'type', 'region', 'major', 'russialoppet',
                              'cancelled', 'counts'):
                    if cur and kind not in self.meta[cur]:
                        self.meta[cur][kind] = val
                elif cur and cur not in self.parent:
                    self.parent[cur] = val
                    self.children.setdefault(val, []).append(cur)


STARTS_KEY_RE = re.compile(r"""^    ['"]?([A-Za-z0-9_]+)['"]?\s*:\s*\{""", re.M)


def stat_starts(root: str) -> Tuple[Dict[str, str], Set[str]]:
    """Старты страницы starts-stat.html («Старты по годам»): ({код: short}, файлы календарей).
    Берётся из самой страницы и js/starts.js, как считает страница: код из js/starts.js
    без hidden: true, которого нет в EXCLUDED_STARTS (закомментированные строки списка
    не считаются); календари — из CALENDAR_SOURCES. Нет страницы — ({}, пусто)."""
    try:
        with open(os.path.join(root, 'starts-stat.html'), encoding='utf-8') as fh:
            page = fh.read()
        with open(os.path.join(root, 'js', 'starts.js'), encoding='utf-8') as fh:
            sjs = fh.read()
    except OSError:
        return {}, set()

    def js_list(name: str) -> str:
        m = re.search(r'\b%s\s*=\s*\[(.*?)\n\s*\];' % name, page, re.S)
        return re.sub(r'//[^\n]*', '', m.group(1)) if m else ''
    excluded = set(QUOTED_RE.findall(js_list('EXCLUDED_STARTS')))
    files = {posixpath.basename(f.split('?')[0]) for f in re.findall(r"""file\s*:\s*['"]([^'"]+)""",
                                                                      js_list('CALENDAR_SOURCES'))}
    keys = list(STARTS_KEY_RE.finditer(sjs))
    codes: Dict[str, str] = {}
    regions: Dict[str, str] = {}
    for i, m in enumerate(keys):
        body = sjs[m.end():keys[i + 1].start() if i + 1 < len(keys) else len(sjs)]
        if m.group(1) in excluded or re.search(r'^\s*hidden\s*:\s*true', body, re.M):
            continue
        short = re.search(r"""^\s*short\s*:\s*['"]((?:[^'"\\]|\\.)*)['"]""", body, re.M)
        codes[m.group(1)] = re.sub(r'\\(.)', r'\1', short.group(1)) if short else m.group(1)
        reg = re.search(r"""^\s*region\s*:\s*['"](\w+)['"]""", body, re.M)
        regions[m.group(1)] = reg.group(1) if reg else ''
    # одинаковые названия у стартов разных регионов — с суффиксом: «Снежная тропа (SPB)»
    same = Counter(codes.values())
    for c, name in list(codes.items()):
        if same[name] > 1:
            codes[c] = '%s (%s)' % (name, regions.get(c) or c)
    same = Counter(codes.values())          # и регион тот же — код старта
    for c, name in list(codes.items()):
        if same[name] > 1:
            codes[c] = name[:-1] + ', ' + c + ')'       # «Золотые Кольца (MSK, MSK_WEDDING)»
    return codes, files


def local_scope(root: str) -> Tuple[str, Set[str]]:
    """«Местные» — как галочка в calendar.html (js/calendar.js): (REGION_KEY страницы, файлы
    LOCAL_EVENTS). Переменные набора (и раскрытые ...allYearsEvents) переводятся в файлы по
    объявлению «let ИМЯ = [» в js/calendar-*.js."""
    try:
        with open(os.path.join(root, 'calendar.html'), encoding='utf-8') as fh:
            page = fh.read()
    except OSError:
        return '', set()
    m = re.search(r"""\bREGION_KEY\s*=\s*['"]([^'"]+)""", page)
    region = m.group(1) if m else ''
    m = re.search(r'\bLOCAL_EVENTS\s*=\s*new\s+Set\(\s*\[(.*?)\]\s*\)', page, re.S)
    names = re.findall(r'\.\.\.\s*(\w+)', m.group(1)) if m else []
    seen: Set[str] = set()
    while True:                                 # ...allYearsEvents -> его состав
        more = []
        for n in names:
            d = re.search(r'\b(?:const|let|var)\s+%s\s*=\s*\[(.*?)\];' % re.escape(n), page, re.S)
            if d and n not in seen:
                seen.add(n)
                more += re.findall(r'\.\.\.\s*(\w+)', d.group(1))
        if not more:
            break
        names += more
    js = os.path.join(root, 'js')
    files: Set[str] = set()
    for fn in os.listdir(js) if os.path.isdir(js) else []:
        if SR.SC.DATA_FILE.fullmatch(fn):
            with open(os.path.join(js, fn), encoding='utf-8', errors='replace') as fh:
                d = re.search(r'\b(?:const|let|var)\s+(\w+)\s*=\s*\[', fh.read(4000))
            if d and d.group(1) in names:
                files.add(fn)
    return region, files


def scope_filter(root: str, par: 'Parents', major: bool, local: bool):
    """Отбор записей для --major / --local (как галочки «важные» и «местные» календаря;
    запись дня (parent) — по общей записи)."""
    if not (major or local):
        return lambda rid: True
    region, files = local_scope(root) if local else ('', set())
    majors = set()
    if major:
        try:
            with open(os.path.join(root, 'js', 'starts.js'), encoding='utf-8') as fh:
                sjs = fh.read()
        except OSError:
            sjs = ''
        keys = list(STARTS_KEY_RE.finditer(sjs))
        for i, m in enumerate(keys):
            body = sjs[m.end():keys[i + 1].start() if i + 1 < len(keys) else len(sjs)]
            if re.search(r'^\s*major\s*:\s*true', body, re.M):
                majors.add(m.group(1))

    def up(rid: str) -> List[dict]:
        out, seen = [], set()
        while rid and rid not in seen:
            seen.add(rid)
            out.append(par.meta.get(rid) or {})
            rid = par.parent.get(rid)
        return out

    def ok(rid: str) -> bool:
        chain = up(rid)
        if major and not any(m.get('major') or m.get('russialoppet') or set(m.get('start') or []) & majors
                             for m in chain):
            return False
        if local and not any(m.get('region') == region or m.get('file') in files for m in chain):
            return False
        return True
    return ok


class LightCalendar(SR.SC.Calendar):
    """Календарь только из нужных файлов (разбор всех calendar-*.js — секунды)."""
    def __init__(self, src: str, names):
        self.src, self.files = src, {}
        for fn in sorted(set(names)):
            path = os.path.join(src, fn)
            if not (SR.SC.DATA_FILE.fullmatch(fn) and os.path.isfile(path)):
                continue
            cfile = SR.SC.CalFile(path)
            try:
                for st, en in SR.FB.find_records(cfile.text):
                    cfile.recs.append(SR.SC.Rec(cfile, (st, en), SR.FB.parse_fields(cfile.text, st, en)))
            except ValueError as ex:
                cfile.error = str(ex)
                print('!! %s не разобран: %s' % (fn, ex))
            if cfile.recs:
                t, first = cfile.text, cfile.recs[0]
                ls = t.rfind('\n', 0, first.span[0]) + 1
                if not t[ls:first.span[0]].strip():
                    cfile.ind1 = t[ls:first.span[0]]
                if first.flds:
                    k = first.flds[0]['kpos']
                    ls = t.rfind('\n', 0, k) + 1
                    if not t[ls:k].strip():
                        cfile.ind2 = t[ls:k]
            self.files[fn] = cfile
        self.recs = [r for f in self.files.values() for r in f.recs]
        self.byid: Dict[str, list] = {}
        for r in self.recs:
            if r.id:
                self.byid.setdefault(r.id, []).append(r)


def moved_counts(cal, rid: str, kids: List[str]) -> None:
    """Протоколы дней перешли к записям дней (решение Triton 31.12.2026): прежние starters / finishers общей
    записи убираются — иначе участники считались бы дважды. Только если JSON у общей записи нет и у
    каждого её числа есть запись дня со своим числом."""
    def total(v):
        d = v if isinstance(v, int) else js_object(v)
        return sum(d.values()) if isinstance(d, dict) else d
    days = {str(k.get('date')): k for c in kids for k in cal.byid.get(c, []) if k.get(F_STARTERS)}
    for r in cal.byid.get(rid, []):
        old = r.get(F_STARTERS)
        if not old:
            continue
        obj = None if isinstance(old, int) else js_object(old)
        if all(str(k)[:10] in days for k in obj) if isinstance(obj, dict) else \
                old in [total(k.get(F_STARTERS)) for k in days.values()]:
            for k in (F_STARTERS, F_FINISHERS):
                if r.get(k) is not None:
                    r.set(k, None, 'convert_results: числа теперь у записей дней')


def write_counts(P: Paths, records: dict, docs: Dict[str, tuple], dry: bool,
                 moved: Optional[Dict[str, List[str]]] = None) -> List[str]:
    """starters / finishers в записи календаря {id: (starters, finishers)} (section_counts JSON
    записи); читаются только файлы календаря этих записей. -> изменённые файлы."""
    js = os.path.join(P.root, 'js')
    moved = moved or {}
    ids = set(docs) | set(moved) | {c for k in moved.values() for c in k}
    names = {records[rid].get('file') for rid in ids if records.get(rid, {}).get('file')}
    if not names or not os.path.isdir(js):
        return []
    cal = LightCalendar(js, names)
    for rid, sf in docs.items():
        set_counts(cal, rid, sf)
    for rid, kids in moved.items():
        moved_counts(cal, rid, kids)
    return save_calendar(cal, dry)


def child_files_of(rid: str, records: dict, par: Optional[Parents]) -> Dict[str, str]:
    """Файлы записей дней (у которых parent — эта запись): ключ файла -> id записи дня."""
    out: Dict[str, str] = {}
    for cid in (par.children.get(rid, []) if par is not None else []):
        for f in SECTIONS:
            for row in (records.get(cid) or {}).get(f) or []:
                out.setdefault(file_key(row), cid)
                day = file_day(row, (records.get(cid) or {}).get('date'))
                if day:                     # архив на все дни стоит у нескольких дней: файл — у своего
                    out[file_key(row)] = next((c for c in par.children.get(rid, [])
                                               if rec_days(records.get(c) or {}) == (day, day)), out[file_key(row)])
                if row.get('source') == 'orgeo' and row.get('local'):
                    out.setdefault(row['local'], cid)   # по имени файла — прежние старты общей записи
    return out


def count_key(st: dict) -> str:
    """Ключ старта в starters/finishers: дата, а если в день стартов несколько — дата и название;
    дата не известна — «?»."""
    return ' '.join(x for x in (st.get('date') or '?', st.get('race') or '') if x)


COUNTS_VERSION = 5      # правило starters/finishers (section_counts): при смене — пересчёт из готовых JSON
                        # (3 — забеги одной даты: «+» складываются, «=» по максимуму, без пометок — сумма при общих < 10%;
                        # 4 — забеги «Мужчины» и «Женщины» — один старт)


SUM_OVERLAP = 0.1   # забеги одной даты складываются сами, если общих участников меньше (доля)


def max_overlap(sts: List[dict]) -> float:
    """Наибольшая по парам стартов доля общих участников (от меньшего из пары)."""
    sets = [people_set(s) for s in sts]
    return max((len(a & b) / min(len(a), len(b)) for i, a in enumerate(sets) for b in sets[i + 1:]
                if a and b), default=0.0)


def join_sexes(sts: List[dict]) -> List[dict]:
    """Для счёта: забеги «Мужчины» и «Женщины» одной даты — один старт без названия, чтобы его можно было
    сравнить с общим протоколом из другой секции. Сами старты не меняются."""
    out: List[dict] = []
    for st in sts:
        pair = [x for x in sts if x.get('date') == st.get('date') and x.get('race') in SEX_RACE.values()]
        if st not in pair or {x['race'] for x in pair} != set(SEX_RACE.values()) \
                or any(x.get('date') == st.get('date') and not x.get('race') for x in sts):
            out.append(st)
        elif st is pair[0]:
            one = {'date': st.get('date'), 'classes': [c for x in pair for c in x.get('classes') or []]}
            one.update((k, True) for k in COUNT_MARKS.values() if any(x.get(k) for x in pair))
            out.append(one)
    return out


def section_counts(doc: dict) -> Tuple[object, object]:
    """starters, finishers: по каждому старту — из того протокола (split или res), где стартовало больше,
    при равенстве — из split (решение Triton 21.12.2026: в официальные результаты попадают не все,
    например у ЧиП только группы чемпионата и первенства, без ветеранов). Оба числа — из одного файла.
    Один старт — число, несколько — объект {ключ старта: число} (видно, к какому дню относится число)."""
    by: Dict[str, Tuple[int, int]] = OrderedDict()
    order: Dict[str, dict] = {}
    mark: Dict[str, set] = {}          # пометки старта ('sum', 'max') — из любой секции
    for f in ('split', 'res'):
        for st in join_sexes(doc.get(f) or []):
            sid, c = start_id(st), counts(st)
            mark.setdefault(sid, set()).update(k for k in COUNT_MARKS.values() if st.get(k))
            if sid not in by or c[0] > by[sid][0]:
                by[sid], order[sid] = c, st
    if not by:
        return None, None
    sids = sorted(by, key=lambda k: start_order(order[k]))
    # забеги одной даты — части одного старта (ЧиП: чемпионат, первенство, ветераны — разные
    # протоколы), число дня — их сумма (решения Triton 21.12.2026). Вручную: старты с пометкой
    # «+» ("sum": true) складываются между собой, остальные старты даты — отдельно.
    # Старты с пометкой «=» ("max": true) — протоколы одного старта (разные файлы, версии):
    # число дня — из того, где стартовало больше (как split/res одного старта).
    # Автоматически (пометок в дате нет): если у каждой пары общих участников меньше
    # SUM_OVERLAP (от меньшего); пролог и финал (люди те же) остаются отдельно
    keys: Dict[str, str] = {sid: count_key(order[sid]) for sid in sids}
    best: Dict[str, str] = {}          # ключ -> старт с наибольшим числом (для «=»)
    by_date: Dict[object, List[str]] = OrderedDict()
    for sid in sids:
        by_date.setdefault(order[sid].get('date'), []).append(sid)
    for d, group in by_date.items():
        if not d or len(group) < 2:
            continue
        mx = [x for x in group if 'max' in mark[x] and 'sum' not in mark[x]]
        if len(mx) > 1:
            top = max(mx, key=lambda x: by[x][0])
            for x in mx:
                keys[x] = d + ' ='       # временный ключ: берётся одно число — top
            best[d + ' ='] = top
            group = [x for x in group if x not in mx]
        marked = [x for x in group if 'sum' in mark[x]]
        if marked:
            group = marked
        elif mx and len(mx) > 1:
            continue
        elif max_overlap([order[x] for x in group]) >= SUM_OVERLAP:
            continue
        for x in group:
            keys[x] = d
    s, f = OrderedDict(), OrderedDict()
    for sid in sids:
        k = keys[sid]
        if k in best:
            if best[k] != sid:
                continue
            # число дня — дата; если дату заняли забеги с «+» — ключ лучшего старта
            k = k[:-2] if k[:-2] not in keys.values() else count_key(order[sid])
        s[k] = s.get(k, 0) + by[sid][0]
        f[k] = f.get(k, 0) + by[sid][1]
    if len(s) == 1:
        return next(iter(s.values())), next(iter(f.values()))
    return s, f


def js_object(raw) -> Optional[dict]:
    """Объект из значения поля календаря ({'2025-07-02': 212, …}) или None."""
    if isinstance(raw, dict):
        return dict(raw)
    if not isinstance(raw, str) or not raw.strip().startswith('{'):
        return None
    return {k: int(v) for k, v in re.findall(r"""['"]([^'"]*)['"]\s*:\s*(-?\d+)""", raw)}


_calfile_js = SR.SC.CalFile.js


def _js(self, k, v, indent):
    """Объект {строка: число} — в одну строку: {'2025-07-02': 212, '2025-07-03': 198}."""
    if isinstance(v, dict):
        return '{' + ', '.join('%s: %s' % (_calfile_js(self, k, str(kk), indent), _calfile_js(self, k, vv, indent))
                               for kk, vv in v.items()) + '}'
    return _calfile_js(self, k, v, indent)


SR.SC.CalFile.js = _js


def set_counts(cal, rid: str, sf: Optional[tuple]) -> None:
    """Записывает starters / finishers (sf — section_counts JSON записи) в записи календаря с этим
    id (поля «// !» не трогаются). Без JSON поля не удаляются: их могли вписать руками."""
    if not sf:
        return
    s, fin = sf
    if s is None:
        return
    for r in cal.byid.get(rid, []):
        for k, v, why in ((F_STARTERS, s, 'стартовало'), (F_FINISHERS, fin, 'с результатом')):
            old = r.get(k)
            if isinstance(v, dict) and js_object(old) == dict(v):
                continue                    # тот же объект (в файле он записан текстом)
            r.set(k, v, 'convert_results: ' + why)


def save_calendar(cal, dry: bool) -> List[str]:
    changed = []
    for cfile in cal.files.values():
        if not any(r.changes for r in cfile.recs):
            continue
        text = cal.render(cfile)
        if text == cfile.text:
            continue
        err = SR.FB.node_check(text, cfile.eol, cfile.enc)
        if err:
            print('!! %s: node --check не прошёл, файл не записан:\n%s' % (cfile.name, err))
            continue
        changed.append(cfile.name)
        if not dry:
            SR.FB.write_js(cfile.path, text, cfile.enc, cfile.eol)
    blocked = [(r, x) for r in cal.recs for x in r.blocked if x[0] in (F_STARTERS, F_FINISHERS)]
    for r, (k, old, val, why) in blocked:
        print('%s: %s — поле зафиксировано «// !», не изменено (%s -> %s)' % (r.id, k, old, val))
    if changed:
        print('календарь%s: %s' % (' (пробный запуск, не записан)' if dry else '', ', '.join(changed)))
    return changed


SR.SC.ANCHORS[F_STARTERS] = ['split', 'res'] + SR._TAIL
SR.SC.ANCHORS[F_FINISHERS] = [F_STARTERS, 'split', 'res'] + SR._TAIL


def missing_parents(records: dict, par: Optional[Parents]) -> List[str]:
    """Один и тот же файл у двух записей с пересекающимися датами, а parent между ними нет."""
    by_file: Dict[str, set] = {}
    for rid, rec in records.items():
        for f in SECTIONS:
            for row in rec.get(f) or []:
                if row.get('local'):
                    by_file.setdefault(file_key(row), set()).add(rid)
    parent = par.parent if par is not None else {}
    out: Dict[Tuple[str, str], List[str]] = {}
    for k, ids in by_file.items():
        ids = sorted(ids)
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                if parent.get(a) == b or parent.get(b) == a or parent.get(a) and parent.get(a) == parent.get(b):
                    continue
                a0, a1 = rec_days(records[a])
                b0, b1 = rec_days(records[b])
                if a0 and b0 and a0 <= (b1 or b0) and b0 <= (a1 or a0):
                    out.setdefault((a, b), []).append(k)
    return ['%s и %s: общих файлов %d (%s%s)' % (a, b, len(ks), ', '.join(sorted(ks)[:2]), ' …' if len(ks) > 2 else '')
            for (a, b), ks in sorted(out.items())]


# --------------------------------------------------------------------------- #
#  Прогон                                                                       #
# --------------------------------------------------------------------------- #

def write_doc(path: str, doc: Optional[dict], dry: bool) -> str:
    """'written' | 'same' | 'removed' | ''"""
    if doc is None or not any(doc.get(k) for k in SECTIONS):
        if os.path.exists(path):
            if not dry:
                os.remove(path)
            return 'removed'
        return ''
    for k in SECTIONS:                  # и у старых стартов, которые не переразбирались (файл тот же), и у ручных
        for st in doc.get(k) or []:
            tidy_names(st)
    text = dump(doc)
    if os.path.exists(path):
        with open(path, encoding='utf-8') as fh:
            if fh.read() == text:
                return 'same'
    if not dry:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with io.open(path + '.part', 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)
        os.replace(path + '.part', path)
    return 'written'


def load_status(P: Paths) -> Tuple[dict, set]:
    """Состояние записей с прошлых запусков (для отчёта после запуска по одной записи) и
    записи, чьё состояние устарело (сделано прежней STATUS_VERSION). Устаревшее тоже
    отдаётся — отчёт после ручного запуска не теряет остальные записи; кэш его не берёт:
    такая запись при следующем прогоне считается заново, после этого она свежая."""
    path = os.path.join(P.store, STATUS_FILE)
    if os.path.exists(path):
        try:
            with open(path, encoding='utf-8') as fh:
                data = json.load(fh)
            recs = data.get('records') or {}
            if data.get('converter') != STATUS_VERSION:
                return recs, set(recs)
            return recs, set(data.get('stale') or [])
        except (ValueError, OSError):
            pass
    return {}, set()


def save_status(P: Paths, status: dict, stale: set) -> None:
    path = os.path.join(P.store, STATUS_FILE)
    data = {'converter': STATUS_VERSION, 'records': status}
    if stale & set(status):
        data['stale'] = sorted(stale & set(status))
    with io.open(path + '.part', 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(',', ':'))
    os.replace(path + '.part', path)


STATUS_FILE = 'convert-status.json'      # в хранилище (external/results): состояние записей для отчёта
FAILS_FILE = 'convert-fails.json'        # там же: файлы, которые не разобрались, — чтобы не разбирать их каждый раз


def versions_key() -> str:
    return json.dumps(PARSER_VERSIONS, sort_keys=True)


def load_fails(P: Paths) -> None:
    """Неудачи прошлых запусков (не поддерживается / данные не сходятся) -> CACHE, если с тех пор
    не менялась ни одна версия разборщика (PARSER_VERSIONS); иначе всё пробуется заново. Ключ —
    sha256 файла и секция: изменился файл — разбирается заново."""
    try:
        with open(os.path.join(P.store, FAILS_FILE), encoding='utf-8') as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return
    if data.get('versions') != versions_key():
        return
    for k, (cls, msg) in (data.get('fails') or {}).items():
        sha, _, sec = k.partition(':')
        CACHE.setdefault((sha, sec), ('err', cls, msg))


def save_fails(P: Paths) -> None:
    fails = {'%s:%s' % k: [v[1], v[2]] for k, v in CACHE.items()
             if v[0] == 'err' and v[1] in ('Unsupported', 'Invalid')}     # Exception — ошибка скрипта, повторять
    os.makedirs(P.store, exist_ok=True)
    path = os.path.join(P.store, FAILS_FILE)
    with open(path + '.part', 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'versions': versions_key(), 'fails': fails}, fh, ensure_ascii=False, indent=0, sort_keys=True)
    os.replace(path + '.part', path)


CACHE_FILE = 'convert-cache.json'        # там же: отпечатки записей и sha256 файлов между запусками


RULES_VERSION = 12       # правила автоматики (auto_section: выбор файлов, даты, дубли; tidy_names — 5: и в готовых стартах): при смене — все записи заново


def code_key() -> str:
    """Версия правил: RULES_VERSION, версии разборщиков и классификации sync_results. Правка
    кода, не меняющая результата, кэш не сбрасывает (поднимать RULES_VERSION, если меняет)."""
    return 'r%d:%s:clf%s:si%s' % (RULES_VERSION, versions_key(), SR.CLF_VERSION, getattr(SR, 'SI_VERSION', 0))


def load_cache(P: Paths) -> dict:
    """Кэш прошлых запусков: {'records': {id: {'fp': отпечаток, 'counts': [starters, finishers]}}}.
    sha256 файлов (по mtime и размеру) — сразу в SHA. Код скрипта поменялся — отпечатки не годятся."""
    try:
        with open(os.path.join(P.store, CACHE_FILE), encoding='utf-8') as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return {'records': {}}
    for path, v in (data.get('sha') or {}).items():
        SHA.setdefault(path, tuple(v))
    code = str(data.get('code') or '')
    if code != code_key() and not re.fullmatch(r'[0-9a-f]{16}', code):    # прежний вид ключа (хэш файлов) — годится
        return {'records': {}}
    return {'records': data.get('records') or {}}


def save_cache(P: Paths, recs: Dict[str, dict], records: dict) -> None:
    sha = {path: list(v) for path, v in SHA.items() if os.path.isfile(path)}
    data = {'code': code_key(), 'records': {k: v for k, v in recs.items() if k in records}, 'sha': sha}
    os.makedirs(P.store, exist_ok=True)
    path = os.path.join(P.store, CACHE_FILE)
    with open(path + '.part', 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    os.replace(path + '.part', path)


def record_fp(P: Paths, rid: str, rec: dict, records: dict, par: 'Parents') -> str:
    """Отпечаток всего, от чего зависит JSON записи: её строка в records.json и строки записей
    дней, файлы ссылок (mtime и размер), даты заголовков из index.json, сам JSON (его могли
    поправить или удалить руками). Совпал с прошлым — запись не разбирается и не перезаписывается."""
    def stat(path):
        try:
            st = os.stat(path)
            return [st.st_mtime_ns, st.st_size]
        except OSError:
            return None
    files = []
    for f in SECTIONS:
        for row in rec.get(f) or []:
            loc = row.get('local')
            path = P.local(row) if loc else None
            files.append([loc, stat(path) if path else None, P.head_dates.get(loc or '')])
    kids = [[c, records.get(c)] for c in par.children.get(rid, [])]
    data = [rec, kids, files, stat(P.json_path(rid, rec))]
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True, default=str)
                          .encode('utf-8')).hexdigest()[:20]


def run_pool(jobs: List[tuple], workers: int, prog_label: str) -> None:
    """Разбор файлов jobs [(путь, секция, sha)] — в workers процессах; результаты — в CACHE."""
    uniq = list(OrderedDict(((sha, f), (path, f)) for path, f, sha in jobs).items())
    if not uniq:
        return
    prog = SR.OG.Progress(len(uniq))
    done = 0
    if workers > 1 and len(uniq) >= 8:
        import concurrent.futures as cf
        with cf.ProcessPoolExecutor(min(workers, len(uniq))) as pool:
            futs = {pool.submit(work, job): key for key, job in uniq}
            for fut in cf.as_completed(futs):
                try:
                    CACHE[futs[fut]] = fut.result()
                except Exception as e:      # noqa: BLE001  процесс упал
                    CACHE[futs[fut]] = ('err', 'Exception', '%s: %s' % (type(e).__name__, e))
                done += 1
                prog.update(done, prog_label)
    else:
        for key, job in uniq:
            CACHE[key] = work(job)
            done += 1
            prog.update(done, prog_label)


def main(argv=None) -> int:
    import time
    t0 = time.time()
    try:
        return _main(argv)
    finally:
        sys.stdout.flush()
        print('Время: %s' % SR.OG.duration(time.time() - t0), file=sys.stderr)


def _main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Сплиты и результаты в единый формат JSON (data/results).',
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument('--root', help='корень сайта (по умолчанию — над папкой tools)')
    ap.add_argument('--store', help='хранилище протоколов (по умолчанию <корень>/external/results)')
    ap.add_argument('--out-dir', help='куда писать JSON (по умолчанию <корень>/data/results)')
    ap.add_argument('--id', action='append', help='только эта запись (можно повторять)')
    ap.add_argument('--year', help='только записи этого года')
    ap.add_argument('--major', action='store_true', help='только важные старты (как галочка «важные» календаря)')
    ap.add_argument('--local', action='store_true', help='только местные старты (как галочка «местные» calendar.html)')
    ap.add_argument('--split', action='append', metavar='ФАЙЛ', help='ручной режим: файл сплитов (можно повторять)')
    ap.add_argument('--res', action='append', metavar='ФАЙЛ', help='ручной режим: файл результатов (можно повторять)')
    ap.add_argument('--print', dest='show', metavar='ФАЙЛ', help='разобрать один файл и напечатать JSON')
    ap.add_argument('--as', dest='want', choices=SECTIONS, default='split', help='для --print: split или res')
    ap.add_argument('--keep-invalid', action='store_true',
                    help='не браковать файл, даже если у многих участников данные не сходятся с дистанцией '
                         '(только с --id; старт запоминает это: "keep_invalid": true)')
    ap.add_argument('--no-calendar', action='store_true', help='не писать starters/finishers в calendar-*.js')
    ap.add_argument('--workers', type=int, default=os.cpu_count() or 1,
                    help='процессов для разбора файлов (по умолчанию — по числу ядер; 1 — без них)')
    ap.add_argument('--no-cache', action='store_true',
                    help='разобрать все записи заново, даже если с прошлого запуска ничего не поменялось')
    ap.add_argument('--prune', action='store_true', help='удалить лишние JSON и старты (кроме ручных)')
    ap.add_argument('-n', '--dry-run', action='store_true', help='ничего не записывать')
    ap.add_argument('--report', help='HTML-отчёт (по умолчанию data/results/convert-results-report.html)')
    ap.add_argument('-v', '--verbose', action='store_true')
    a = ap.parse_args(argv)
    P = Paths(a)

    if a.show:
        st, problems = make_start(a.show, {'local': a.show}, a.want, False, None, None, keep=a.keep_invalid)
        sys.stdout.write(dump(OrderedDict([(a.want, [st])])))
        for p in problems:
            print('не сходится:', p, file=sys.stderr)
        return 0

    rpath = os.path.join(P.store, 'records.json')
    if not os.path.exists(rpath):
        print('нет %s — сначала запустите tools/sync_results.py' % rpath, file=sys.stderr)
        return 2
    with open(rpath, encoding='utf-8') as fh:
        records = json.load(fh)
    par = Parents(os.path.join(P.root, 'js'))
    # все протоколы общей записи перешли к записям дней — в records.json её больше нет, а прежний JSON и
    # числа участников остались: такая запись тоже обрабатывается (JSON и числа убираются)
    for rid, kids in par.children.items():
        m = par.meta.get(rid)
        if m and rid not in records and any(k in records for k in kids):
            rec = dict({k: m[k] for k in ('date', 'endDate', 'name', 'file') if m.get(k)}, res=[], split=[])
            if m.get('counts') or os.path.exists(P.json_path(rid, rec)):
                records[rid] = rec
    status, stale = load_status(P)
    status = {k: v for k, v in status.items() if k in records}
    docs: Dict[str, tuple] = {}                 # starters / finishers записей этого запуска — для календаря

    if a.keep_invalid and not a.id:
        ap.error('--keep-invalid — только вместе с --id')
    if a.split or a.res:
        if not a.id or len(a.id) != 1:
            ap.error('--split и --res — только вместе с одним --id')
        doc = manual(P, a, records, par)
        rid = a.id[0]
        rec = records[rid]
        kids = child_files_of(rid, records, par)
        st = {}
        for f in SECTIONS:                      # состояние для отчёта (ничего не меняет)
            _, items = auto_section(P, rec, f, (doc or {}).get(f), False, kids, [])
            st[f] = [i.to_dict() for i in items]
        status[rid] = st
        stale.discard(rid)
        if doc:
            docs[rid] = section_counts(doc)
        whole = False
        extra: List[str] = []
        n_out: Counter = Counter()
    else:
        recs = sorted(records.items(), key=lambda kv: (str(kv[1].get('date') or ''), kv[0]))
        whole = not (a.id or a.year or a.major or a.local)
        if a.id:
            recs = [kv for kv in recs if kv[0] in set(a.id)]
            for rid in set(a.id) - {k for k, _ in recs}:
                print('%s: записи нет в records.json (у неё нет ссылок на протоколы)' % rid)
        if a.year:
            recs = [kv for kv in recs if str(kv[1].get('date') or '').startswith(a.year)]
        if a.major or a.local:
            ok = scope_filter(P.root, par, a.major, a.local)
            recs = [kv for kv in recs if ok(kv[0])]

        def prepared(rid, rec):
            old = load_doc(P.json_path(rid, rec)) or OrderedDict()
            doc = new_doc(rid, rec)             # дата и название — из календаря, как сейчас
            for k in SECTIONS:
                if old.get(k):
                    doc[k] = old[k]
            return doc

        recs_all = recs                         # все записи этого запуска (после --id/--year/--major/--local)
        # 0. записи, у которых с прошлого запуска ничего не поменялось (ни строка records.json, ни файлы,
        #    ни JSON, ни код скрипта), не разбираются и не перезаписываются; starters / finishers — из кэша
        cache = load_cache(P)
        cached = cache['records']
        use_cache = not (a.no_cache or a.prune or a.keep_invalid)
        fps = {rid: record_fp(P, rid, rec, records, par) for rid, rec in recs}
        same = set()
        if use_cache:
            same = {rid for rid, _ in recs if rid in status and rid not in stale and (cached.get(rid) or {}).get('fp') == fps[rid]}
            for rid in same:
                sf = cached[rid].get('counts')
                if cached[rid].get('cv') != COUNTS_VERSION:     # правило счёта поменялось — по готовому JSON
                    doc = load_doc(P.json_path(rid, records[rid]))
                    sf = section_counts(doc) if doc else None
                    sf = list(sf) if sf and sf[0] is not None else None
                    cached[rid] = dict(cached[rid], counts=sf, cv=COUNTS_VERSION)
                if sf:
                    docs[rid] = tuple(sf)
            recs = [kv for kv in recs if kv[0] not in same]
            if same:
                print('без изменений с прошлого запуска: %d записей из %d (ключ --no-cache — разобрать все)' % (
                    len(same), len(recs_all)), file=sys.stderr)
        load_fails(P)
        # 1. какие файлы надо разобрать (изменились или новые)
        jobs: List[tuple] = []
        prog = SR.OG.Progress(len(recs))
        for i, (rid, rec) in enumerate(recs, 1):
            doc = prepared(rid, rec)
            kids = child_files_of(rid, records, par)
            for f in SECTIONS:
                auto_section(P, rec, f, doc.get(f), a.prune, kids, [], collect=jobs)
            prog.update(i, 'проверка файлов')
        # 2. разбор — в нескольких процессах
        run_pool(jobs, a.workers, 'разбор')
        save_fails(P)
        # 3. запись JSON
        n_out = Counter()
        prog = SR.OG.Progress(len(recs))
        lines = []
        for i, (rid, rec) in enumerate(recs, 1):
            path = P.json_path(rid, rec)
            doc = prepared(rid, rec)
            log: List[str] = []
            st = {}
            kids = child_files_of(rid, records, par)
            items_all = {}
            for f in SECTIONS:
                starts, items = auto_section(P, rec, f, doc.get(f), a.prune, kids, log, keep_invalid=a.keep_invalid)
                doc = put_section(doc, f, starts)
                st[f] = [it.to_dict() for it in items]
                items_all[f] = items
            status[rid] = st
            stale.discard(rid)
            res = write_doc(path, doc, a.dry_run)
            n_out[res] += 1
            sf = section_counts(doc) if res in ('written', 'same') else None
            if sf:
                docs[rid] = sf
            cached[rid] = {'fp': record_fp(P, rid, rec, records, par), 'counts': list(sf) if sf and sf[0] is not None else None,
                           'cv': COUNTS_VERSION}
            if a.verbose or res in ('written', 'removed') or log:
                what = {'written': 'записан', 'removed': 'удалён', 'same': 'без изменений', '': 'нет JSON'}[res]
                lines.append('%s: %s %s%s' % (rid, P.rel(path), what, ''.join('; ' + x for x in log)))
            if a.verbose:
                for f in SECTIONS:
                    for it in items_all[f]:
                        lines.append('   %s %s: %s %s' % (f, it.label, STATE_TITLE[it.state], it.text))
            prog.update(i, 'запись JSON')
        for ln in lines:
            print(ln)
        if not a.dry_run:
            save_cache(P, cached, records)
        n_out['same'] += sum(1 for rid in same if os.path.exists(P.json_path(rid, records[rid])))
        recs = recs_all

        # лишние файлы: записей, которых нет в records.json (только при прогоне по всему календарю)
        extra = []
        if whole and os.path.isdir(P.out):
            known = {P.json_path(rid, rec) for rid, rec in records.items()}
            for root, _, files in os.walk(P.out):
                for fn in files:
                    p = os.path.join(root, fn)
                    if fn.endswith('.json') and p not in known:
                        extra.append(p)
        for p in sorted(extra):
            doc = load_doc(p) or {}
            has_manual = any(s.get('manual') for k in SECTIONS for s in doc.get(k) or [])
            if a.prune and not has_manual and not a.dry_run:
                os.remove(p)
                print('удалён лишний %s' % P.rel(p))
            else:
                print('лишний %s (записи нет в records.json%s)' % (
                    P.rel(p), ', есть ручные старты' if has_manual else '; удаляется ключом --prune'))

    # общие записи, у которых протоколы дней перешли к записям дней, а своего JSON больше нет
    moved = {} if a.split or a.res else {
        rid: par.children[rid] for rid, _ in recs
        if rid in par.children and rid not in docs and par.meta.get(rid, {}).get('counts')
        and child_files_of(rid, records, par)}
    changed = [] if a.no_calendar else write_counts(P, records, docs, a.dry_run, moved)
    if not a.dry_run:
        save_status(P, status, stale)
    if not (a.split or a.res):
        mine = {rid: status[rid] for rid, _ in recs}
        summary = Counter((f, section_state(st[f])) for st in mine.values() for f in SECTIONS)
        print('convert_results.py%s: записей %d; JSON записано %d, без изменений %d, удалено %d' % (
            ' (пробный запуск)' if a.dry_run else '', len(mine), n_out['written'], n_out['same'], n_out['removed']))
        for f in SECTIONS:
            print('  %s: ' % SECTION_TITLE[f] + ', '.join('%s %d' % (STATE_TITLE[s], summary[(f, s)])
                                                           for s in STATE_TITLE if summary[(f, s)]))
    report = a.report or os.path.join(P.out, 'convert-results-report.html')
    run = {'ids': [a.id[0]] if (a.split or a.res) else [rid for rid, _ in recs],
           'mode': 'manual' if (a.split or a.res) else 'all' if whole else 'part',
           'args': ' '.join(sys.argv[1:]), 'major': a.major, 'local': a.local}
    run.update(n_out)
    write_report(report, P, records, status, extra, missing_parents(records, par), changed, a.dry_run,
                 whole or len(status) >= len(records), par.meta, run, par.parent)
    print('отчёт:', report)
    return 0


# --------------------------------------------------------------------------- #
#  HTML-отчёт                                                                   #
# --------------------------------------------------------------------------- #

def h(s) -> str:
    return html.escape(str(s if s is not None else ''))


def rows_html(rows: list) -> str:
    items = []
    for r in rows:
        k = r.get('k') or ''
        label = h(k if len(k) < 90 else '…' + k[-87:])
        extra = ' <i>(%s)</i>' % h(r['kind']) if r.get('kind') else ''
        items.append('<li><a href="%s">%s</a>%s</li>' % (h(k), label, extra) if k.startswith('http')
                     else '<li>%s%s</li>' % (label, extra))
    return '<ul>%s</ul>' % ''.join(items) if items else ''


def cell_html(items: List[dict]) -> str:
    if not items or all(i['state'] == 'none' for i in items):
        return '<span class="st none">%s</span>' % h(STATE_TITLE['none'])
    out = []
    for it in items:
        line = '<div class="it"><span class="st %s">%s</span> %s' % (
            it['state'], h(STATE_TITLE.get(it['state'], it['state'])), '<b>%s</b>' % h(it['label']) if it.get('label') else '')
        inf = it.get('info')
        if inf:
            line += '<div class="sec">%s · групп %d · стартовало %d · с результатом %d%s%s</div>' % (
                h(inf.get('software')), inf.get('groups', 0), inf.get('starters', 0), inf.get('finishers', 0),
                ' · <b>invalid %d</b>' % inf['invalid'] if inf.get('invalid') else '',
                ' · дата: %s' % h(inf['date_from']) if inf.get('date_from') else '')
        if it.get('text'):
            line += '<div class="why">%s</div>' % h(it['text'])
        line += rows_html(it.get('rows') or [])
        out.append(line + '</div>')
    return ''.join(out)


CATS = OrderedDict([          # категория записи на карте: (подпись, цвет)
    ('split', ('есть сплиты', '#1e8a46')),
    ('split-part', ('есть сплиты, но не все старты', '#7cc98f')),
    ('res', ('только результаты', '#2f6fd0')),
    ('res-part', ('результаты, но не все старты', '#8fb4ec')),
    ('many', ('нужен ручной режим', '#f0a030')),
    ('fail', ('не разобрано', '#e0524f')),
    ('nofile', ('нет копии файла', '#a9a9a9')),
    ('none', ('нет ссылок на протоколы', '#e8e8e8')),
])


def record_cat(st: Optional[dict]) -> str:
    if not st:
        return 'none'
    items = [i for f in SECTIONS for i in st[f]]
    has = {f: any(i.get('info') for i in st[f]) for f in SECTIONS}
    problem = any(i['state'] in ('many', 'fail', 'stale') for i in items)
    if has['split'] or has['res']:
        return ('split' if has['split'] else 'res') + ('-part' if problem else '')
    states = {i['state'] for i in items}
    for s in ('many', 'fail', 'nofile'):
        if s in states:
            return s
    return 'nofile' if 'child' in states else 'none'


def write_report(path: str, P: Paths, records: dict, status: Dict[str, Dict[str, List[dict]]],
                 extra: List[str], no_parent: List[str], changed: List[str], dry: bool, complete: bool,
                 meta: Optional[Dict[str, dict]] = None, run: Optional[dict] = None,
                 parents: Optional[Dict[str, str]] = None) -> None:
    """Две вкладки: «Календарь» — карта всех записей (состояние из convert-status.json, щелчок — окно
    с подробностями); «Отчёт» — что сделал последний запуск (run: ids, mode, written/same/removed)."""
    import datetime
    run = run or {}
    status = {rid: st for rid, st in status.items() if rid in records}
    ids = [rid for rid in (run.get('ids') or []) if rid in status]
    mine = {rid: status[rid] for rid in ids}
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')

    allrec = dict(meta or {})
    for rid, rec in records.items():
        if meta and rid not in meta:        # записи нет в календаре (удалена или закомментирована)
            continue
        m = allrec.setdefault(rid, {})
        for k in ('date', 'endDate', 'name'):
            if rec.get(k) and not m.get(k):
                m[k] = rec[k]
    parents = parents or {}
    # отменённые старты (cancelled: true у записи или её общей записи) в отчёт не попадают

    def cancelled(rid: str) -> bool:
        seen = set()
        while rid and rid not in seen:
            seen.add(rid)
            if (allrec.get(rid) or {}).get('cancelled'):
                return True
            rid = parents.get(rid)
        return False
    gone = {rid for rid in allrec if cancelled(rid)}
    allrec = {rid: m for rid, m in allrec.items() if rid not in gone}
    mine = {rid: st for rid, st in mine.items() if rid not in gone}
    status = {rid: st for rid, st in status.items() if rid not in gone}
    import types
    view = types.SimpleNamespace(meta=allrec, parent=parents)
    is_major, is_local = scope_filter(P.root, view, True, False), scope_filter(P.root, view, False, True)
    # ---- вкладка «Отчёт»: только записи этого запуска ----
    summary = Counter((f, section_state(st[f])) for st in mine.values() for f in SECTIONS)
    rows_by_year: Dict[str, List[str]] = OrderedDict()
    for rid in sorted(mine, key=lambda r: (str(records[r].get('date') or ''), r), reverse=True):
        st, rec = mine[rid], records[rid]
        year = str(rec.get('date') or '')[:4] or '—'
        states = {i['state'] for f in SECTIONS for i in st[f]} or {'none'}
        cls = ' '.join(sorted('s-' + x for x in states))
        if any(sum(1 for i in st[f] if i.get('info')) > 1 for f in SECTIONS):
            cls += ' s-days'
        jp = P.json_path(rid, rec)
        d0, d1 = rec_days(rec)
        rows_by_year.setdefault(year, []).append(
            '<tr class="%s" data-ml="%d"><td><a href="#" class="op" data-id="%s"><b>%s</b></a><br><small>%s%s</small>%s</td>'
            '<td>%s</td><td>%s</td><td>%s</td></tr>' % (
                cls, (1 if is_major(rid) else 0) + (2 if is_local(rid) else 0), h(rid), h(rid), h(d0), ' … ' + h(d1) if d1 and d1 != d0 else '',
                '<br><small>%s</small>' % h(P.rel(jp)) if os.path.exists(jp) else '',
                h(rec.get('name')), cell_html(st['split']), cell_html(st['res'])))
    sumrows = ''.join('<tr><td>%s</td>%s</tr>' % (
        h(STATE_TITLE[s]), ''.join('<td>%d</td>' % summary[(f, s)] for f in SECTIONS))
        for s in STATE_TITLE if any(summary[(f, s)] for f in SECTIONS))
    why = Counter((f, re.sub(r'\d+', 'N', ': '.join(i.get('text', '').split(': ')[:2]))[:110])
                  for st in mine.values() for f in SECTIONS for i in st[f] if i['state'] == 'fail')
    rep = []
    mode = {'manual': 'ручной режим', 'all': 'весь календарь', 'part': 'часть календаря'}.get(run.get('mode'), '')
    counts_ = '' if run.get('mode') == 'manual' else ' · JSON записано %d, без изменений %d, удалено %d' % (
        run.get('written', 0), run.get('same', 0), run.get('removed', 0))
    rep.append('<p><b>%s</b>%s · %s · записей: %d%s</p>' % (
        h(now), ' (пробный запуск)' if dry else '', h(mode), len(mine), counts_))
    if run.get('args'):
        rep.append('<p class="sec">Параметры: <code>%s</code></p>' % h(run['args']))
    rep.append('<p>Календарь: %s</p>' % (h(', '.join(changed)) if changed else 'без изменений'))
    if sumrows:
        rep.append('<h3>Сводка</h3><p class="sec">Состояние секции записи — самое важное из её стартов.</p>'
                   '<table><tr><th></th><th>Сплиты</th><th>Результаты</th></tr>%s</table>' % sumrows)
    if why:
        rep.append('<h3>Не разобрано, по причинам</h3><table>' + ''.join(
            '<tr><td>%s</td><td>%s</td><td>%d</td></tr>' % (h(SECTION_TITLE[f]), h(t), n)
            for (f, t), n in why.most_common()) + '</table>')
    if no_parent:
        rep.append(('<h3>Похоже, не хватает parent (%d)</h3><p class="sec">Один файл у записей с пересекающимися '
                    'датами, а parent между ними нет. Бывает и у совмещённых стартов — тогда всё верно.</p>'
                    '<ul>%s</ul>') % (len(no_parent), ''.join('<li>%s</li>' % h(x) for x in no_parent)))
    if extra:
        rep.append('<h3>Лишние JSON (записи нет в records.json)</h3><ul>%s</ul>' % ''.join(
            '<li>%s</li>' % h(P.rel(p)) for p in extra))
    if rows_by_year:
        opts = ''.join('<option value="%s">%s</option>' % (s, h(STATE_TITLE[s])) for s in STATE_TITLE)
        opts += '<option value="days">несколько стартов</option>'
        rep.append('<h3>Записи</h3><p>Показать: <select id="flt"><option value="">все записи</option>%s</select></p>'
                   % opts)
        rep.append(''.join('<h2>%s</h2><table class="t"><tr><th>Запись</th><th>Название</th><th>Сплиты</th>'
                           '<th>Результаты</th></tr>%s</table>' % (h(y), ''.join(r))
                           for y, r in rows_by_year.items()))

    # ---- вкладка «Календарь»: все записи календаря (и без ссылок на протоколы) ----
    # фильтр «Старты»: как на starts-stat.html; запись дня (parent) — старты общей записи
    codes, cal_files = stat_starts(P.root)

    def rec_starts(rid: str) -> List[str]:
        own = rid
        while own in parents and parents[own] in allrec and own != parents[own]:
            own = parents[own]
        m = allrec.get(own) or {}
        if m.get('file') not in cal_files:
            return []
        return [c for c in m.get('start') or [] if c in codes]
    def rec_sport(rid: str) -> str:
        """Вид для фильтра «Виды» — как переключатель диаграммы посещаемости (js/attendance-chart.js):
        SKI — лыжи, VELO — вело, MULTI — только во «все», остальное (и без type) — бег;
        у записи без type — по общей записи (parent)."""
        own, seen = rid, set()
        types = (allrec.get(own) or {}).get('type') or []
        while not types and own in parents and own not in seen:
            seen.add(own)
            own = parents[own]
            types = (allrec.get(own) or {}).get('type') or []
        return 'multi' if 'MULTI' in types else 'ski' if 'SKI' in types else 'velo' if 'VELO' in types else 'run'
    data = []
    used: Counter = Counter()
    for rid, m in sorted(allrec.items(), key=lambda kv: (str(kv[1].get('date') or ''), kv[0])):
        st = status.get(rid)
        y = re.search(r'_(\d{4})', rid)
        d = m.get('date') if re.match(r'\d{4}', str(m.get('date') or '')) else (y.group(1) if y else '')
        jp = ''
        if rid in records:
            p = P.json_path(rid, records[rid])
            jp = P.rel(p) if os.path.exists(p) else ''
        sc = rec_starts(rid)
        used.update(sc)
        data.append([rid, d, m.get('endDate') or '', m.get('name') or '', record_cat(st),
                     {f: st[f] for f in SECTIONS} if st else 0, jp, sc,
                     (1 if is_major(rid) else 0) + (2 if is_local(rid) else 0), rec_sport(rid)])
    note = '' if complete else ('<p class="why">На карте состояние %d записей из %d: остальные ещё ни разу не '
                                'обрабатывались — запустите скрипт без --id и --year.</p>' % (len(status), len(records)))
    js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    by_days = sum(1 for st in status.values() if any(sum(1 for i in st[f] if i.get('info')) > 1 for f in SECTIONS))
    head = '%s · записей с протоколами: %d · с несколькими стартами: %d · JSON: data/results/&lt;год&gt;/&lt;id&gt;.json' % (
        h(now), len(status), by_days)
    page = REPORT_PAGE
    for k, v in (('@@CSSCATS@@', ''.join('.c-%s{background:%s}' % (k, v[1]) for k, v in CATS.items())),
                 ('@@HEAD@@', head), ('@@NOTE@@', note), ('@@REPORT@@', '\n'.join(rep)),
                 ('@@CATS@@', js([[k, v[0], v[1]] for k, v in CATS.items()])),
                 ('@@STARTS@@', js([[c, codes[c]] for c, _ in used.most_common()])),
                 ('@@STATES@@', js(STATE_TITLE)), ('@@SECTIONS@@', js(SECTION_TITLE)),
                 ('@@MAJ@@', js(bool(run.get('major')))), ('@@LOC@@', js(bool(run.get('local')))),
                 ('@@DATA@@', js(data))):
        page = page.replace(k, v)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(page)


REPORT_PAGE = r"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><title>Сплиты и результаты в JSON</title>
<style>
body{font:14px/1.4 system-ui,sans-serif;margin:16px;color:#222}
h1{margin:0 0 8px}
table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:4px 6px;vertical-align:top;text-align:left}
.t td:nth-child(3),.t td:nth-child(4){width:34%}
.tabs{border-bottom:1px solid #bbb;margin:8px 0 12px}
.tabs button{font:inherit;border:1px solid #bbb;border-bottom:none;background:#f2f2f2;padding:5px 16px;margin-right:4px;
 cursor:pointer;border-radius:4px 4px 0 0;position:relative;top:1px}
.tabs button.on{background:#fff;font-weight:bold}
.tab{display:none}.tab.on{display:block}
.st{display:inline-block;padding:0 6px;border-radius:3px;font-size:12px}
.auto{background:#d8f5d8}.manual{background:#cfe6ff}.many{background:#ffe3b3}.child{background:#eef}
.fail{background:#ffc9c9}.nofile{background:#eee}.stale{background:#f3d4f3}.none{color:#999}
.it+.it{margin-top:4px;border-top:1px dotted #ddd;padding-top:4px}
.sec,.why{font-size:12px;color:#555}.why{color:#a33}ul{margin:2px 0 0 16px;padding:0;font-size:12px;word-break:break-all}
#ctl{margin:8px 0}#ctl label{margin-left:8px}#leg{margin:6px 0 10px}.lg{display:inline-block;margin:0 12px 4px 0;cursor:pointer;user-select:none}
.lg i{display:inline-block;width:12px;height:12px;margin-right:4px;vertical-align:-1px;border-radius:2px}
.lg.off{opacity:.35;text-decoration:line-through}
.yr{display:flex;align-items:flex-start;margin:2px 0}
.yh{width:200px;flex:none;font-size:12px;line-height:18px;display:flex;align-items:center}.yl{width:76px;flex:none}
.yh span{color:#888}.bar{display:flex;height:6px;width:110px;background:#f4f4f4}.bar i{display:block;height:6px}
.cells{display:flex;flex-wrap:wrap;gap:2px;padding-top:4px;margin-left:6px}.c{display:block;width:10px;height:10px;border-radius:2px;cursor:pointer}
.c:hover{outline:2px solid #000}
.c.seen{background-image:linear-gradient(45deg,transparent 40%,rgba(0,0,0,.75) 40%,rgba(0,0,0,.75) 60%,transparent 60%),linear-gradient(-45deg,transparent 40%,rgba(0,0,0,.75) 40%,rgba(0,0,0,.75) 60%,transparent 60%)}
#unseen{margin-left:8px;font-size:12px;cursor:pointer}.c-none{background:#e8e8e8}
dialog{max-width:760px;width:90vw;border:1px solid #888;border-radius:6px;padding:14px 18px}
dialog::backdrop{background:rgba(0,0,0,.35)}
dialog h2{margin:0 0 2px;font-size:18px}dialog h3{margin:12px 0 4px;font-size:15px}
.sxb{font-size:12px;padding:0 5px;margin-left:3px;cursor:pointer;border:1px solid #bbb;border-radius:3px;background:#f6f6f6;color:#888}
.sxb.on[data-s=M]{background:#cfe6ff;border-color:#4a90d9;color:#000}.sxb.on[data-s=W]{background:#ffd9e6;border-color:#d96a94;color:#000}
.cp{font-size:12px;padding:0 4px;margin-left:4px;cursor:pointer;border:1px solid #bbb;border-radius:3px;background:#f6f6f6}
#dx{float:right;font-size:20px;border:none;background:none;cursor:pointer;line-height:1}
.cat{display:inline-block;width:12px;height:12px;border-radius:2px;vertical-align:-1px;margin-right:4px}
@@CSSCATS@@
</style></head><body>
<h1>Сплиты и результаты в JSON</h1>
<div class="tabs"><button data-t="cal" class="on">Календарь</button><button data-t="rep">Отчёт</button></div>
<div id="cal" class="tab on">
<p class="sec">@@HEAD@@</p>
@@NOTE@@
<div id="ctl">Виды: <select id="sport"><option value="">все</option></select>
 Старты: <select id="sts"><option value="">все записи</option><option value="*">все старты (как на starts-stat.html)</option></select>
 Поиск: <input id="q" placeholder="название или id" size="24">
 <label title="как галочки календаря; запись дня — по общей записи"><input type="checkbox" id="onlyMaj"> важные</label>
 <label title="как галочки календаря; запись дня — по общей записи"><input type="checkbox" id="onlyLoc"> местные</label>
 <span id="tot"></span> <button id="unseen" title="клетки, которые вы открывали, перечёркнуты (запоминается в браузере)">снять отметки</button></div>
<div id="leg"></div>
<div id="map"></div>
<p class="sec">Клетка — запись календаря (по дате). Щелчок — окно с подробностями.
Щелчок по легенде — скрыть или показать категорию.</p>
</div>
<div id="rep" class="tab">
@@REPORT@@
</div>
<dialog id="dlg"><button id="dx" title="Закрыть">×</button><div id="db"></div></dialog>
<script>
var CATS=@@CATS@@, STARTS=@@STARTS@@, ST=@@STATES@@, SEC=@@SECTIONS@@, D=@@DATA@@;
var off={}, title={}, byId={};
CATS.forEach(function(c){title[c[0]]=c[1]});
D.forEach(function(r){byId[r[0]]=r});
function e(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;')}
function tab(t){var b=document.querySelector('.tabs button[data-t="'+t+'"]');if(!b)return;
 document.querySelectorAll('.tabs button').forEach(function(x){x.classList.toggle('on',x===b)});
 document.querySelectorAll('.tab').forEach(function(x){x.classList.toggle('on',x.id===t)})}
document.querySelector('.tabs').addEventListener('click',function(ev){var b=ev.target.closest('button');if(!b)return;
 tab(b.dataset.t);save()});
var fl=document.getElementById('flt'),maj=document.getElementById('onlyMaj'),loc=document.getElementById('onlyLoc');
maj.checked=@@MAJ@@;loc.checked=@@LOC@@;
function mlOk(f){return !(maj.checked&&!(f&1)||loc.checked&&!(f&2))}
function rflt(){var v=fl?fl.value:'';document.querySelectorAll('#rep tr[data-ml]').forEach(function(tr){
 tr.style.display=!v||tr.classList.contains('s-'+v)?'':'none'})}
if(fl)fl.addEventListener('change',function(){rflt();save()});
[maj,loc].forEach(function(x){x.addEventListener('change',draw)});
// виды — как на диаграмме посещаемости: несколько видов (MULTI) — только во «все»
var SPORTS=[['run','бег'],['velo','вело'],['ski','лыжи']],spc={};D.forEach(function(r){spc[r[9]]=(spc[r[9]]||0)+1});
var ps=document.getElementById('sport');ps.options[0].textContent='все ('+D.length+')';SPORTS.forEach(function(x){
 var o=document.createElement('option');o.value=x[0];o.textContent=x[1]+' ('+(spc[x[0]]||0)+')';ps.appendChild(o)});
var ss=document.getElementById('sts');
// список стартов: по алфавиту; только старты, у которых есть записи при галочках «важные»/«местные» и виде
function fillStarts(){var v=ss.value,cnt={},all=0;
 D.forEach(function(r){if(!mlOk(r[8])||!r[7].length||ps.value&&r[9]!==ps.value)return;all++;r[7].forEach(function(c){cnt[c]=(cnt[c]||0)+1})});
 while(ss.options.length>2)ss.remove(2);
 ss.options[1].textContent='все старты (как на starts-stat.html) ('+all+')';
 STARTS.filter(function(c){return cnt[c[0]]}).sort(function(a,b){return a[1].localeCompare(b[1],'ru')}).forEach(function(c){
  var o=document.createElement('option');o.value=c[0];o.textContent=c[1]+' ('+cnt[c[0]]+')';ss.appendChild(o)});
 ss.value=[].some.call(ss.options,function(o){return o.value===v})?v:''}
fillStarts();
function draw(){
 fillStarts();
 var p=ps.value,sv=ss.value,q=document.getElementById('q').value.trim().toLowerCase(),by={},cnt={},n=0;
 D.forEach(function(r){
  if(p&&r[9]!==p)return;
  if(!mlOk(r[8]))return;
  if(sv&&(sv==='*'?!r[7].length:r[7].indexOf(sv)<0))return;
  if(q&&(r[0]+' '+r[3]).toLowerCase().indexOf(q)<0)return;
  cnt[r[4]]=(cnt[r[4]]||0)+1;n++;
  if(off[r[4]])return;
  var y=r[1].slice(0,4)||'—';(by[y]=by[y]||[]).push(r)});
 var leg='';CATS.forEach(function(c){leg+='<span class="lg'+(off[c[0]]?' off':'')+'" data-c="'+c[0]+'"><i class="c-'+c[0]+'"></i>'+c[1]+' <b>'+(cnt[c[0]]||0)+'</b></span>'});
 document.getElementById('leg').innerHTML=leg;
 document.getElementById('tot').textContent='записей: '+n;
 var html='';Object.keys(by).sort(function(a,b){return a==='—'?1:b==='—'?-1:a<b?1:a>b?-1:0}).forEach(function(y){
  var rs=by[y],c={};rs.forEach(function(r){c[r[4]]=(c[r[4]]||0)+1});
  var bar='';CATS.forEach(function(k){if(c[k[0]])bar+='<i class="c-'+k[0]+'" style="width:'+(100*c[k[0]]/rs.length)+'%" title="'+k[1]+': '+c[k[0]]+'"></i>'});
  var cells='';rs.forEach(function(r){cells+='<a class="c c-'+r[4]+(seen[r[0]]?' seen':'')+'" data-id="'+e(r[0])+'" title="'+e(r[0]+'  '+r[1]+(r[2]&&r[2]!==r[1]?' … '+r[2]:'')+'\n'+r[3]+'\n'+title[r[4]])+'"></a>'});
  html+='<div class="yr"><div class="yh"><div class="yl"><b>'+y+'</b> <span>'+rs.length+'</span></div><div class="bar">'+bar+'</div></div><div class="cells">'+cells+'</div></div>'});
 document.getElementById('map').innerHTML=html;save()}
// состояние страницы (вкладка, фильтры, открытая запись) — в адресе после #: ссылку можно сохранить,
// после обновления страницы всё на месте
var dlgId='',ready=false;
// открытые клетки перечёркиваются крест-накрест; список — в localStorage (живёт и после нового отчёта)
var SEEN_KEY='convert-report-seen',seen={};
try{seen=JSON.parse(localStorage.getItem(SEEN_KEY)||'{}')||{}}catch(x){seen={}}
function markSeen(id){if(seen[id])return;seen[id]=1;
 try{localStorage.setItem(SEEN_KEY,JSON.stringify(seen))}catch(x){}
 [].forEach.call(document.querySelectorAll('#map .c'),function(c){if(c.dataset.id===id)c.classList.add('seen')})}
function save(){if(!ready)return;var s=new URLSearchParams(),t=document.querySelector('.tabs button.on');
 if(t&&t.dataset.t!=='cal')s.set('tab',t.dataset.t);
 if(ps.value)s.set('sport',ps.value);if(ss.value)s.set('start',ss.value);
 var q=document.getElementById('q').value.trim();if(q)s.set('q',q);
 s.set('maj',maj.checked?1:0);s.set('loc',loc.checked?1:0);
 var o=Object.keys(off).filter(function(k){return off[k]});if(o.length)s.set('off',o.join(','));
 if(fl&&fl.value)s.set('flt',fl.value);if(dlgId)s.set('id',dlgId);
 var h='#'+s.toString();if(location.hash===h)return;
 try{history.replaceState(null,'',h)}catch(x){location.replace(h)}}
function setSel(el,v){if(v!=null&&[].some.call(el.options,function(o){return o.value===v}))el.value=v}
function load(){var s=new URLSearchParams(location.hash.slice(1));if(!location.hash.slice(1))return;
 if(s.has('maj'))maj.checked=s.get('maj')==='1';if(s.has('loc'))loc.checked=s.get('loc')==='1';
 fillStarts();setSel(ps,s.get('sport'));setSel(ss,s.get('start'));document.getElementById('q').value=s.get('q')||'';
 off={};(s.get('off')||'').split(',').forEach(function(k){if(k)off[k]=true});
 if(fl){setSel(fl,s.get('flt'));rflt()}
 if(s.get('tab'))tab(s.get('tab'));
 dlgId=byId[s.get('id')]?s.get('id'):''}
function cmd(id,f,it,r){var spec=r.l||r.k||'';
 if(it.label&&/^\d{4}-\d\d-\d\d/.test(it.label))spec+='@'+it.label;
 return 'python tools/convert_results.py --id '+id+' --'+f+' "'+spec.replace(/"/g,'\\"')+'"'}
function copyText(t,btn){var was=btn.textContent;function ok(){btn.textContent='✓';setTimeout(function(){btn.textContent=was},1500)}
 if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(t).then(ok,function(){old(t)});else old(t);
 function old(t){var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();
  try{document.execCommand('copy');ok()}catch(e){prompt('Скопируйте команду:',t)}document.body.removeChild(a)}}
// «⧉ сложить» / «⧉ максимум»: одна команда ручного режима для нескольких файлов с пометкой
// «+» (забеги — участники складываются в число дня) или «=» (протоколы одного старта — число
// из того, где стартовало больше). Берутся файлы, отмеченные галочкой в окне (обе секции,
// каждый — со своим --split/--res); без отметок — все файлы секции кнопки
function sumBox(it,r){return ' <input type="checkbox" class="sm" title="взять в команду «⧉ сложить» / «⧉ максимум»" data-k="'+e(r.l||r.k||'')+'" data-d="'+e(it.label||'')+'">'}
// «⧉ М и Ж»: мужчины и женщины в разных файлах — два забега одного старта. У файла кнопки «М» и «Ж»:
// нажаты по подписи старта или имени файла (как FILE_M / FILE_W в sync_results.py), можно поправить
var FM=/(^|[-_ .])(m|men|muzh[a-zа-яё]*|муж[a-zа-яё]*|м)(?=$|[-_ .])/i,FW=/(^|[-_ .])(w|women|zh|zhen[a-zа-яё]*|жен[a-zа-яё]*|ж)(?=$|[-_ .])/i;
function fname(k){var n=k.split(/[?#]/)[0].split('/').pop();try{n=decodeURIComponent(n)}catch(x){}return n.replace(/\.[^.]*$/,'')}
function sexOf(it,r){var l=it.label||'';if(/ Мужчины$/.test(l))return 'M';if(/ Женщины$/.test(l))return 'W';
 var n=fname(r.k||r.l||''),m=FM.test(n),w=FW.test(n);return m===w?'':m?'M':'W'}
function sexBox(it,r,list){var s=sexOf(it,r);
 if(!s&&list.length===2){var o=sexOf(it,list[list[0]===r?1:0]);s=o==='M'?'W':o==='W'?'M':''}   // пара «klassika» и «m-klassika»
 return ' <span class="sxs" data-k="'+e(r.l||r.k||'')+'" data-d="'+e(it.label||'')+'">'+[['M','М','мужчины'],['W','Ж','женщины']].map(function(x){
  return '<button class="sxb'+(s===x[0]?' on':'')+'" data-s="'+x[0]+'" title="в этом файле — '+x[2]+' (для команды «⧉ М и Ж»)">'+x[1]+'</button>'}).join('')+'</span>'}
function sexCmd(id,f){var specs=[],n={},seenK={},has={};
 [].forEach.call(document.querySelectorAll('#db .sx[data-f="'+f+'"] .sxs'),function(b){
  var on=b.querySelector('.on'),k=b.dataset.k;if(!on||!k||seenK[k])return;seenK[k]=1;
  var m=/^\d{4}-\d\d-\d\d/.exec(b.dataset.d),d=m?m[0]:'',nm=on.dataset.s==='M'?'Мужчины':'Женщины',u=d+nm;
  has[d]=has[d]||{};has[d][nm]=1;n[u]=(n[u]||0)+1;if(n[u]>1)n.bad=1;
  specs.push(' --'+f+' "'+(k+'@'+(d?d+' ':'')+nm+'+').replace(/"/g,'\\"')+'"')});
 if(n.bad)return {err:'на дату нужны один М и один Ж'};
 if(!specs.length||Object.keys(has).some(function(d){return !has[d]['Мужчины']||!has[d]['Женщины']}))return {err:'отметьте М и Ж у файлов'};
 return {c:'python tools/convert_results.py --id '+id+specs.join('')}}
function sumCmd(id,f,mk){var all=[].slice.call(document.querySelectorAll('#db .sm')),
  bs=all.filter(function(b){return b.checked}),used={},seenK={},specs=[],lab={};
 if(bs.length<2)bs=all.filter(function(b){return b.closest('.sx').dataset.f===f});
 // один файл в двух стартах — берётся подпись с названием забега
 bs.forEach(function(b){var k=b.closest('.sx').dataset.f+' '+b.dataset.k;
  if(b.dataset.k&&(!lab[k]||/^\d{4}-\d\d-\d\d$/.test(lab[k])))lab[k]=b.dataset.d||''});
 bs.forEach(function(b){var g=b.closest('.sx').dataset.f,k=b.dataset.k;if(!k||seenK[g+' '+k])return;seenK[g+' '+k]=1;
  var m=/^(\d{4}-\d\d-\d\d)\s*(.*)$/.exec(lab[g+' '+k]),d=m?m[1]:'',nm=m&&m[2]?m[2]:'',u=g+' '+d+' ';
  if(!nm||used[u+nm])nm=decodeURIComponent(k.split(/[?#]/)[0].split('/').pop()).replace(/\.[^.]*$/,'')||'забег';
  var base=nm,i=2;while(used[u+nm])nm=base+' '+(i++);used[u+nm]=1;
  specs.push(' --'+g+' "'+(k+'@'+(d?d+' ':'')+nm+mk).replace(/"/g,'\\"')+'"')});
 return specs.length<2?'':'python tools/convert_results.py --id '+id+specs.join('')}
function nFiles(list){return (list||[]).reduce(function(n,it){return n+(it.rows||[]).length+(it.alt||[]).length},0)}
function items(list,id,f){
 if(!list||!list.length||list.every(function(i){return i.state==='none'}))return '<span class="st none">'+e(ST.none)+'</span>';
 var many=nFiles(list)>1;
 return list.map(function(it){
  var s='<div class="it"><span class="st '+it.state+'">'+e(ST[it.state]||it.state)+'</span>'+(it.label?' <b>'+e(it.label)+'</b>':'');
  var nf=it.info;
  if(nf)s+='<div class="sec">'+e(nf.software)+' · групп '+(nf.groups||0)+' · стартовало '+(nf.starters||0)+' · с результатом '+(nf.finishers||0)
   +(nf.invalid?' · <b>invalid '+nf.invalid+'</b>':'')+(nf.date_from?' · дата: '+e(nf.date_from):'')+'</div>';
  if(it.text)s+='<div class="why">'+e(it.text)+'</div>';
  if(it.rows&&it.rows.length)s+='<ul>'+it.rows.map(function(r){var k=r.k||'',l=e(k.length<90?k:'…'+k.slice(-87));
   var c=cmd(id,f,it,r);
   if(r.l&&/\.(zip|rar|7z)([?#]|$)/i.test(k))l+=' → '+e(r.l.split('/').pop());
   return '<li>'+(/^http/.test(k)?'<a href="'+e(k)+'" target="_blank">'+l+'</a>':l)+(r.kind?' <i>('+e(r.kind)+')</i>':'')
    +' <button class="cp" title="Скопировать команду ручного режима:\n'+e(c)+'" data-c="'+e(c)+'">⧉ вручную</button>'+(many?sexBox(it,r,it.rows):'')+sumBox(it,r)+'</li>'}).join('')+'</ul>';
  if(it.alt&&it.alt.length)s+='<div class="sec">пропущены (можно взять вручную):</div><ul>'+it.alt.map(function(r){var k=r.k||'',l=e(k.length<90?k:'…'+k.slice(-87));
   var c=cmd(id,f,it,r);
   return '<li>'+(/^http/.test(k)?'<a href="'+e(k)+'" target="_blank">'+l+'</a>':l)+(r.kind?' <i>('+e(r.kind)+')</i>':'')
    +' <button class="cp" title="Скопировать команду ручного режима:\n'+e(c)+'" data-c="'+e(c)+'">⧉ вручную</button>'+(many?sexBox(it,r,[]):'')+sumBox(it,r)+'</li>'}).join('')+'</ul>';
  return s+'</div>'}).join('')}
function show(id){var r=byId[id];if(!r)return;dlgId=id;save();markSeen(id);
 var s='<h2>'+e(r[3]||r[0])+'</h2><div class="sec">'+e(r[0])+' · '+e(r[1])+(r[2]&&r[2]!==r[1]?' … '+e(r[2]):'')+'</div>'
  +'<p><span class="cat c-'+r[4]+'"></span>'+e(title[r[4]])+(r[6]?' · <code>'+e(r[6])+'</code>':'')+'</p>';
 if(!r[5])s+='<p class="sec">'+(r[4]==='none'?'В records.json у записи нет ссылок на протоколы.':'Запись ещё не обрабатывалась.')+'</p>';
 else Object.keys(SEC).forEach(function(f){var base='python tools/convert_results.py --id '+r[0]+' --'+f+' ';
  s+='<h3>'+e(SEC[f])+' <button class="cp" title="Скопировать команду: секцию — снова в автоматический режим (ручные старты секции убираются)\n'+e(base+'auto')+'" data-c="'+e(base+'auto')+'">⧉ авто</button>'
   +' <button class="cp" title="Скопировать команду: убрать секцию из JSON\n'+e(base+'-')+'" data-c="'+e(base+'-')+'">⧉ убрать</button>'
   +(nFiles(r[5][f])<2?'':' <button class="cp mw" data-f="'+f+'" title="Скопировать команду: мужчины и женщины в разных файлах — два забега одного старта '
   +'(файлы не сливаются, число участников дня — сумма). Берутся файлы с нажатой кнопкой «М» или «Ж»">⧉ М и Ж</button>'
   +' <button class="cp sum" data-f="'+f+'" title="Скопировать команду: разобрать файлы как отдельные забеги и сложить их участников (пометка «+»). '
   +'Берутся файлы, отмеченные галочкой (в обеих секциях), без отметок — все файлы секции. Названия забегов — из подписи или имени файла, их можно поправить в команде">⧉ сложить</button>'
   +' <button class="cp mx" data-f="'+f+'" title="Скопировать команду: разобрать все эти файлы, но считать их протоколами одного старта: '
   +'число участников — из того, где стартовало больше (пометка «=»). Берутся файлы, отмеченные галочкой (в обеих секциях), без отметок — все файлы секции">⧉ максимум</button>')+'</h3>'
   +'<div class="sx" data-f="'+f+'">'+items(r[5][f],r[0],f)+'</div>'});
 document.getElementById('db').innerHTML=s;var d=document.getElementById('dlg');
 if(d.showModal){if(!d.open)d.showModal()}else d.setAttribute('open','')}
document.getElementById('db').addEventListener('click',function(ev){
 var x=ev.target.closest('.sxb');
 if(x){var on=x.classList.contains('on');[].forEach.call(x.parentNode.children,function(y){y.classList.remove('on')});if(!on)x.classList.add('on');return}
 var b=ev.target.closest('.cp');if(!b)return;
 if(b.classList.contains('mw')){var r=sexCmd(dlgId,b.dataset.f);if(r.c)copyText(r.c,b);
  else{var w0='⧉ М и Ж';b.textContent=r.err;setTimeout(function(){b.textContent=w0},2500)}return}
 if(b.classList.contains('sum')||b.classList.contains('mx')){var c=sumCmd(dlgId,b.dataset.f,b.classList.contains('sum')?'+':'=');
  if(!c){var was=b.textContent;b.textContent='нужно ≥2 файлов';setTimeout(function(){b.textContent=was},1500);return}
  copyText(c,b)}else copyText(b.dataset.c,b)});
document.getElementById('dx').addEventListener('click',function(){document.getElementById('dlg').close()});
document.getElementById('dlg').addEventListener('close',function(){dlgId='';save()});
document.getElementById('dlg').addEventListener('click',function(ev){if(ev.target===this)this.close()});
document.getElementById('leg').addEventListener('click',function(ev){var t=ev.target.closest('.lg');if(!t)return;
 off[t.dataset.c]=!off[t.dataset.c];draw()});
document.getElementById('unseen').addEventListener('click',function(){seen={};
 try{localStorage.removeItem(SEEN_KEY)}catch(x){}
 [].forEach.call(document.querySelectorAll('#map .seen'),function(c){c.classList.remove('seen')})});
ps.addEventListener('change',draw);ss.addEventListener('change',draw);document.getElementById('q').addEventListener('input',draw);
document.getElementById('map').addEventListener('click',function(ev){var t=ev.target.closest('.c');if(t)show(t.dataset.id)});
document.getElementById('rep').addEventListener('click',function(ev){var t=ev.target.closest('.op');if(!t)return;
 ev.preventDefault();show(t.dataset.id)});
load();draw();ready=true;save();if(dlgId)show(dlgId);
window.addEventListener('hashchange',function(){ready=false;load();draw();ready=true;
 var d=document.getElementById('dlg');if(dlgId)show(dlgId);else if(d.open)d.close()});
</script>
</body></html>
"""


if __name__ == '__main__':
    sys.exit(main())
