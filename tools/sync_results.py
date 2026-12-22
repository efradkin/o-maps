#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sync_results.py — ссылки на результаты и сплиты в записях календаря O-Maps
(js/calendar-*.js) и локальные копии этих файлов.

Что делает
----------
1. Наводит порядок в полях записи:
     res    — ссылки на РЕЗУЛЬТАТЫ (в строке участника — финишное время, отставание);
     split  — ссылки на СПЛИТЫ (в строке участника — времена по контрольным пунктам).
   Чем является файл, решает его СОДЕРЖИМОЕ, а не имя и не подпись ссылки: файл
   скачивается и разбирается (см. «Как отличаются сплиты от результатов»).
   Сплиты, записанные в res, переносятся в split, результаты из split — в res.
2. Ищет новые ссылки на результаты и сплиты:
     osite    страница о-сайта race.php?id=<o_site>;
     link     страницы соревнований из поля link;
     otime    страница старта reg.o-time.ru/race/<N> по полю o_time (только
              ориентирование: calendar-ski.js и записи с type SK_RACE, RUN не
              берутся). Протоколы с неё (/result/N.htm, Ns.htm, N.pdf …) пишутся в
              res и split, если там ещё нет протокола с другого сайта. Нет у записи
              протокола результатов — берётся таблица результатов со страницы: все
              дистанции складываются в один файл (только локальная копия, в res
              адрес не пишется: ссылка строится сайтом по полю o_time);
     reskeep  файл протокола reskeep.ru по номерам из поля reskeep (только
              локальная копия: в split адрес не пишется, ссылка на Reskeep и так
              строится сайтом по полю reskeep).
3. Скачивает файлы в локальное хранилище external/results. Календарь при этом
   не распухает: локальные пути в записи не пишутся, а собираются в указатель
   external/results/records.json (см. ниже).
4. Подхватывает файлы, скачанные вручную (external/results/manual, см. ниже).
5. orgeo: для записей с событием orgeo.ru — в поле orgeo (номер или псевдоним)
   или ссылкой в reg, link, res (на любую вкладку страницы события: event/41230, event/info/41230, event/participants/41230,
   live/#/41230/2, или по псевдониму: event/blacksea2025) скачивает
   онлайн-результаты каждого дня — JSON трансляции (результаты и сплиты) и
   Excel-выгрузку — в external/results/orgeo.ru/<номер события>/<день>_<дата>.json
   и .xlsx или .csv (дата — из программы на странице события; если её там нет, имя без
   даты).
   JSON дня — ПОЛНЫЙ протокол (с 18.12.2026). Ответ
   online/finish/<N>?s=<день>&d=top_mans&api=json — это «лучшие»: в каждой группе
   не больше 16 участников (так orgeo строит общую страницу Live). Отдельной
   пометки о неполноте в нём нет, признак — только "dist": "top_mans" и
   "finish" в виде {группа: [участники]}. Поэтому top_mans нужен лишь для списка
   групп, а все участники со сплитами (поле spl) берутся запросом
   online/finish/<N>?s=<день>&d=<группа>&dist_names=["Г1","Г2",…]&api=json (так
   Live загружает страницу группы); ответ: "dist": "<первая группа>", "finish":
   [все участники перечисленных групп]. Длинный список групп делится на части
   (ORGEO_FULL_QUERY), части склеиваются в один JSON. Файл сохраняется под
   прежним адресом top_mans в описи (поле full: true), формат — "orgeo-json",
   как раньше. Если полный протокол не получен, файл дня не меняется (ошибка в
   описи, повтор в следующий раз). Скачанные раньше файлы top_mans перекачиваются
   один раз (по "dist": "top_mans" в файле), даже у старых событий.
   Проверено на событии 42437 (13.04.2025): top_mans — 223 участника, полный —
   327 (OPEN: 16 и 42), как на вкладке «Участники» и в выгрузке.
   Выгрузка excel_finish у orgeo на деле бывает CSV (cp1251, «;»). Она тоже полная,
   с колонкой «Сплиты» (как spl), и сохраняется как <день>_<дата>.csv (раньше
   отбрасывалась как «не Excel»; такие дни перекачиваются один раз,
   ORGEO_XLS_VERSION). По сравнению с JSON в CSV нет года рождения, кода статуса и
   времени снятых, зато есть шапка протокола (название, место, дата). Запасная
   копия на случай, если orgeo изменит запрос полного протокола. В календарь ссылки orgeo не пишутся: страница события и так в записи.
   Если на странице события есть вкладка «Live» (orgeo.ru/live/#/…) или в
   JSON дня есть финишировавшие участники, в запись пишется orgeo_live (см.
   ниже). Для этого страницы событий orgeo читаются и у будущих стартов
   области (только ради вкладки «Live»): за LIVE_AHEAD_DAYS (14) дней до
   старта — раз в сутки, раньше — раз в LIVE_FAR_TTL (7) дней; когда Live
   появилась, страница больше не перечитывается. Ссылка появляется у нас вслед
   за появлением трансляции на orgeo.
   День привязывается к записи по дате из программы, без неё — по дате
   обновления результатов. Перекачиваются первые 30 дней после старта (первые
   3 дня — при каждом запуске, потом раз в сутки).

Хранилище (external/results, каталог /external уже в .gitignore)
----------------------------------------------------------------
Файл лежит по адресу, с которого скачан: <сайт>/<путь на сайте>. Поэтому
  * один файл, нужный нескольким записям календаря, хранится один раз;
  * у записи может быть сколько угодно файлов — это просто массив путей;
  * путь не зависит от id записи, даты и порядка запусков: повторный запуск
    ничего не переименовывает, а докачивает недостающее.
Архив (zip, rar, 7z) сохраняется как есть, а протоколы из него распаковываются
рядом, в каталог <имя архива>.unpacked/; в указатель попадают распакованные
протоколы. Одинаковые по содержимому файлы с разных адресов
(o-site и reskeep) хранятся один раз. Протокол, найденный на странице, но не
подошедший ни одной записи (другая дата), тоже остаётся в хранилище — в описи
у него пустой список records.
external/results/index.json — опись хранилища: для каждого адреса — локальный
путь, вид (split | res | mixed | other | online | unknown | dead), формат, уверенность,
причина решения, заголовок протокола, даты из заголовка, sha256, размер, дата
проверки и id записей календаря, которые на него ссылаются. Это и кэш: то, что
уже скачано и проверено, заново не запрашивается.

external/results/records.json — указатель для анализа: по id записи — её файлы.
Пересобирается целиком при каждом запуске, по всему календарю (не только по
области), руками его не правят:
  "SPB_20250118_1": {"date": "2025-01-18", "endDate": "2025-01-19", "name": "ЧиП СПб",
    "file": "calendar-2025.js",
    "res":   [{"url": "https://…/250118_of_res.pdf", "local": "o-site.spb.ru/…/250118_of_res.pdf",
               "source": "res", "format": "pdf"}],
    "split": [{"url": "https://…/250118_split.htm", "local": "…", "source": "split", "format": "sfr-html"},
              {"url": "https://reskeep.ru/…?id=752", "local": "…", "source": "reskeep", …},
              {"local": "manual/SPB_20250118_1/split/day1.pdf", "source": "manual", …}]}
  local — путь от external/results (у архивов — распакованные протоколы, у ссылок
  на файлы сайта './docs/…' — путь от корня сайта); null — копии нет (ссылка
  недоступна, онлайн-сервис, соцсеть). Если вид файла не совпадает с полем
  записи (сплиты в res до переноса, «не протокол»), у него стоит "kind".
В dry-run указатель отражает календарь как он есть, а не как станет.

Файлы, скачанные вручную
------------------------
Если сайт не отдаёт файл скрипту (Яндекс.Диск, Google, вход по паролю) или файл
прислали в Telegram, скачайте его сами и положите в
    external/results/manual/<id записи>/          — вид определит скрипт;
    external/results/manual/<id записи>/split/    — это сплиты;
    external/results/manual/<id записи>/res/      — это результаты.
Файл остаётся там, куда положен; внутри можно заводить любые подпапки, годятся
любые форматы, архивы распаковываются рядом. Больше ничего делать не нужно:
папка manual просматривается при каждом запуске с любыми ключами (сеть не
нужна, хватит --offline), файл разбирается и попадает в records.json этой
записи. В calendar-*.js ничего не пишется.
Если имя файла совпадает с именем файла в одной из ссылок res/split этой
записи (регистр не важен), файл считается копией этой ссылки: скрипт её больше
не скачивает и не называет недоступной, вид ссылки (сплиты/результаты, перенос
между res и split) определяется по ручному файлу, а в records.json у ссылки
стоит local на ручной файл и "manual": true. Иначе файл идёт в records.json
отдельной строкой с "source": "manual" (так будет с файлами с Яндекс.Диска и
Google: в их адресах имени файла нет). Ссылку для сайта, если её ещё нет,
впишите в res/split как обычно.
Без подпапки res/split вид определяется по содержимому, а если файл не
читается (скан, картинка) — по слову split/сплит в имени, иначе res (такие
файлы — в отчёте). Папка с id, которого нет в календаре, — в отчёте.
Файлы из manual скрипт не переименовывает и не удаляет.

Как отличаются сплиты от результатов
------------------------------------
Файл превращается в строки (html-таблицы и <pre>, pdf, xls/xlsx, docx, csv/txt;
архивы — по вложенным файлам) и по ним считается:
  * сколько времён (мм:сс, ч:мм:сс) в строке участника: в результатах 1–3,
    в сплитах — по числу КП;
  * колонки КП в шапке: «#1 (31)» (SFR), «1( 31)» (WinOrient);
  * ячейки «время(место)» — «1:35(  1)» (WinOrient);
  * слова «сплиты», «промежуточные времена» в заголовке.
SportOrg (данные в JSON внутри страницы) и IOF XML определяются по наличию
отсечек (splits / SplitTime). Стартовые протоколы и страницы без строк с
временами — не протоколы (вид other): такие ссылки никуда не переносятся, а
выводятся в отчёт. Уверенность решения: high, medium, low. Существующая ссылка
переносится из res в split только при high и medium (low — в «Проверить
вручную»), а из split в res — при любой: в split остаётся только то, что по
содержимому точно сплиты. Ссылка из res, содержимое которой проверить нельзя
(не разобран, недоступен, онлайн-сервис), переносится в split, если её называет
сплитами имя файла (split/сплит) или подпись — на странице соревнований
(о-сайт, link) или комментарий при ссылке в записи («'…', // сплиты»):
исторически почти всё записано в res.

Куда записывается файл (res или split):
  * содержимое распознано — по нему, что бы ни было в подписи: подпись
    «Сплиты», а внутри таблица без колонок КП — это res;
  * архив, в котором есть и результаты, и сплиты, — в оба поля;
  * страница SportOrg с шаблоном «результаты» (по умолчанию показывает
    результаты, а сплиты — по галочке в настройках или по адресу с
    ?s_splits=1), если у участников есть отсечки, — в оба поля: в res обычный
    адрес, в split — с ?s_splits=1. Файл при этом один: переключатели вида
    SportOrg (?s_splits=1, ?all_splits=1, ?ranking=1 …) скрипт при сравнении
    адресов и скачивании не учитывает;
  * не распознано (скан, PDF со шрифтом без кодировки, онлайн-сервис) — в split,
    только если ссылка прямо называет его сплитами: подпись на странице
    («сплиты», «split», «промежуточные времена») или имя файла («…_split.htm»,
    «сплиты….pdf»); иначе в res. Подпись и имя — лишь предположение: если
    содержимое распознано, решает оно. Ссылку, которую вы сами записали в
    split, скрипт из-за нераспознанного содержимого не трогает.
Если файл прочитать нечем (нет pypdf, скан, PDF со шрифтом без кодировки — текст
есть, но буквы и цифры в нём подменены, rar без распаковщика), вид берётся из
подписи/имени ссылки и помечается как неуверенный. Так же со ссылкой на
странице, подпись которой прямо называет файл результатами или сплитами
(«Результаты 1-го дня»), а содержимое не распознано: файл берётся по подписи,
если это документ (pdf, xls, doc…), а не html-страница, и не стартовый
протокол. В «Проверить вручную» такие случаи идут, только если есть что
проверять: файл читается, но времён в нём нет, или подпись не говорит ни
«результаты», ни «сплиты» («Протокол»). Скачанные документы хранятся в любом
случае, даже «не протоколы».
Соцсети и файлообменники (vk, t.me, Яндекс.Диск, Google Docs) не скачиваются;
онлайн-сервисы (orgeo, o-time), где данные подгружаются скриптом, получают
вид online. И те и другие остаются там, где записаны. Исключение —
sportident.online/ol_new/?id=N (и /ol/): страница сервера по одной группе;
скачиваются все группы события (&g=M из кнопок) и складываются в один HTML
(si_event), свежий старт (до FRESH_EVENT_DAYS) — раз в сутки заново.

Серии: одна страница — несколько записей, один файл — несколько записей
------------------------------------------------------------------------
У страницы о-сайта (или сайта из link) может быть несколько записей календаря
(все записи с этим o_site / этой ссылкой, как в sync_calendar.py). Найденный на
странице файл раскладывается по записям так (первое, что сработало):
  0. файл отбрасывается, только если против него говорит содержимое: в
     заголовке протокола есть даты, и ни одна не входит в даты записей
     страницы; или в подписи ссылки явно другой год («Результаты 2024»).
     Дата протокола, у которой день и месяц совпадают с днём записи, а год
     отличается на 1 («15.03.2024» в протоколе старта 15.03.2025), считается
     опечаткой — файл берётся, случай идёт в «Проверить вручную»;
  1. дата в имени файла («250118_split.htm», «Split2_090525.htm», «20140107_rez.htm»;
     у шести и восьми цифр пробуются оба порядка — год впереди и год в конце —
     и берётся прочтение, попадающее в даты записей) или в подписи
     ссылки («29.03», «29 марта») -> запись, в даты которой она входит; из
     нескольких — самая короткая (день серии важнее «зонтика» на всю неделю).
     Дата в имени, не входящая в даты записей, не в счёт (бывают опечатки:
     «240112_prot.zip» на странице старта 12.01.2025) — решают остальные признаки;
  2. «1-го дня», «день 2» -> N-й день: от первого дня «зонтика» (если он есть),
     иначе N-я по порядку дата записей серии;
  3. «3 этап», «этап 3» -> запись с этим номером в названии («ККП #3», «№3»);
  4. дата в заголовке самого протокола (после скачивания);
  5. без указаний: запись одна -> ей; есть «зонтик» (многодневная запись,
     накрывающая остальные) -> ему (сумма дней, общий протокол); серия короче
     14 дней -> всем её записям (с пометкой в отчёте); иначе -> в «Проверить
     вручную», никуда не пишется.
После проверки п. 0, но прежде остальных: ссылка уже стоит в одной из записей страницы — она
её и остаётся; «пара» к ссылке из записи (тот же каталог и то же имя, кроме
хвоста split/spl/res/r/s: nano_podkust_2025_5_.htm -> nano_podkust_2025_5_spl.htm,
BA25_r.htm -> BA25_s.htm) идёт в ту же запись — и для страниц из link тоже.
Несколько равноправных записей на одну дату: выбирается та, у которой больше
общих слов с подписью ссылки (название, fmt), иначе файл идёт всем (с пометкой).
В строке отчёта в квадратных скобках — записи этой страницы и их даты; файл,
взятый вопреки дате в имени, попадает в «Проверить вручную».
Страницы из link проверяются строже (сайт серии обычно хранит все годы): файл
берётся, только если его дата (в имени, подписи или заголовке протокола)
попадает в даты записи, либо у страницы одна запись и видно, что файл этого
года: он лежит «внутри» страницы (https://site/starts/x-2025/ ->
https://site/starts/x-2025/results.html), или год записи стоит в адресе файла
(https://hardrogaine.ru/2025/HR_Swamp_results.htm), или в адресе самой страницы
(https://hardadventure.ru/swamp2025), а в адресе файла другого года нет. Дата в
имени не совпала — нужна подходящая дата в самом протоколе.

Что меняется в записях
----------------------
  * res, split: ссылки переносятся между полями и добавляются новые; сам скрипт
    ссылок не удаляет (недоступные — в отчёт; убирается только повтор одной и
    той же ссылки в поле). Архив, в котором есть и результаты, и сплиты,
    записывается в оба поля. Оставшиеся ссылки сохраняют порядок, перенесённые
    и новые встают за ними.
  * Комментарии внутри массивов («'…men.pdf', // мужчины») остаются при своих
    ссылках и переезжают вместе с ними; закомментированная строка массива
    («// '…' // недоступна») остаётся на месте.
  * orgeo_live — у записи есть Live-трансляция orgeo (см. п. 5 выше), и у
    будущих стартов тоже, ещё без результатов: true, если Live есть у всех
    событий поля orgeo (сайт строит ссылку orgeo.ru/live/#/<номер или
    псевдоним> по полю orgeo; Live открывается и по псевдониму); иначе номер
    (псевдоним) или массив событий (событие лежит ссылкой в reg/link или Live
    только у части событий). Решается по хранилищу, поэтому работает и с
    --offline. Поле только ставится, но не снимается; из прежнего массива
    уходят только события, на которые запись больше не ссылается (например,
    неверно узнанный номер псевдонима). «// !» и «// orgeo_live: true» соблюдаются.
    Номер события по псевдониму (он нужен для JSON и Excel трансляции) берётся
    из ссылок «Заявиться», «Участники» или логотипа события на его странице;
    страницы, где он был узнан прежним способом («самый частый номер на
    странице»), перечитываются один раз; если номер изменился, файлы старого
    номера отвязываются от записей (строка в «Проверить вручную»).
  * Локальные пути в запись не пишутся — они в records.json. Если файл с
    сайта потом исчез (404), локальная копия и её вид остаются, а ссылка
    попадает в отчёт с пометкой «локальная копия есть».
  * Ссылки на файлы самого сайта ('./docs/1969/x.pdf') разбираются на месте,
    копия им не нужна.
  * Обрабатываются только прошедшие старты из выбранной области (у будущих —
    только orgeo_live).
  * «// !» после поля (или строкой «// ! res, split» в записи) — поле не
    трогается; закомментированная ссылка («// res: '…'») заново не вписывается.
  * tools/sync_results_overrides.json (необязательный) — ручные решения:
        {"https://site/file.htm": "split",      вид: split | res | mixed | other
         "https://site/page.htm": "skip"}       не предлагать эту ссылку вообще
    Ключ — адрес как в календаре (http/https и www не различаются).
Правка файлов — как в sync_calendar.py: на месте, с сохранением кодировки и
переводов строк, с проверкой node --check; повторный запуск ничего не меняет.

Область (как в sync_calendar.py)
--------------------------------
  без ключей     старты, прошедшие за последние 45 дней (и будущие — только
                 orgeo_live);
  --fresh N      то же за N дней;
  --year Y       старты года Y (можно повторять и задавать диапазон 2010-2019);
  --all          вся история (первый запуск: долго, но можно прерывать —
                 скачанное остаётся в хранилище, индекс сохраняется по ходу);
  --id ID        только эти записи (можно повторять) — для проверки.

Ключи
-----
  --src DIR         каталог с calendar-*.js или корень сайта (по умолчанию js)
  --root DIR        корень сайта, от него пишутся локальные пути
                    (по умолчанию — каталог над --src)
  --store DIR       хранилище относительно --root (по умолчанию external/results)
  --only LIST       только эти источники: res,osite,link,otime,reskeep,orgeo
  --skip LIST       пропустить источники (res — существующие ссылки записи)
  -n, --dry-run     не менять calendar-*.js; файлы при этом скачиваются, индекс
                    обновляется (это кэш), так что следующий запуск будет быстрым
  --offline         без сети: только то, что уже есть в хранилище и индексе
                    (например, после правки правил или overrides)
  Повторные запросы. По умолчанию скачанные файлы не перекачиваются, а
  страница соревнования перечитывается при каждом запуске в день старта и ещё
  2 дня (HOT_EVENT_DAYS: протоколы и сплиты выкладывают в течение дня), потом
  раз в сутки до 30 дней после старта, потом — ещё одно, итоговое чтение, и
  больше она не запрашивается. Это можно сдвинуть в обе стороны:
  --refresh         заново запросить всё: страницы и файлы области
  --no-refresh      ничего уже прочитанного не перечитывать, даже страницы
                    недавних стартов: запрашивается только то, чего ещё нет в
                    хранилище, и то, что в прошлый раз не скачалось
  --retry-errors    повторить адреса, которые в прошлый раз не скачались с
                    ответом «нет файла» (404 и т. п.; по умолчанию — не раньше
                    чем через 7 дней; сбои связи повторяются и без ключа)
  --keep-records    не пересобирать records.json (так его запускает
                    sync_calendar.py -n: календарь там правится на копии и не
                    записывается, а указатель должен отвечать записанному)
  --hubs            если ссылка из res ведёт не на протокол, а на страницу со
                    ссылками на протоколы, — взять протоколы с неё (по тем же
                    строгим правилам, что и для link)
  --workers N       параллельных загрузок (по умолчанию 8); к одному сайту
                    запросы всё равно идут не чаще, чем позволяет --sleep
  --sleep SEC       пауза между запросами к одному сайту (по умолчанию 0.5)
  --timeout SEC     таймаут запроса (по умолчанию 20). Сайт, не ответивший
                    два раза подряд, до конца запуска пропускается (его ссылки
                    повторяются при следующем запуске)
  -v, --verbose     подробный отчёт: отброшенные ссылки, список неразобранных
                    файлов
  --full-report     в отчёте — все изменённые записи: было -> стало и почему
                    (длинно; сами изменения видны и в diff calendar-*.js)
  --out [FILE]      дублировать отчёт в файл (по умолчанию sync_results_out.txt)

Как идёт прогон
---------------
Этапы (номер и число загрузок печатаются: «Этап 2/3: страницы — загрузить 120»,
внутри этапа — полоса с «прошло / осталось»):
  1. ссылки записей — файлы из res, split и reskeep;
  2. страницы — о-сайт (o_site), страницы из link и O-Time (o_time);
  3. найденные файлы — ссылки, найденные на этих страницах;
  4–5. с --hubs — страницы-списки из res и файлы с них;
  потом orgeo и последним — таблицы O-Time (записям без протокола результатов).
Общего прогноза нет: сколько файлов качать на этапе 3, становится известно
только после этапа 2. Затем — отчёт: что изменится в записях и что проверить.

Первый полный проход (--all) — это несколько тысяч страниц и файлов, в основном
с о-сайта, с паузой между запросами к одному сайту: рассчитывайте на часы. Его
можно прерывать (Ctrl+C) и запускать снова или идти по годам (--year): скачанное
остаётся в хранилище, повторно не запрашивается.

Проверка самого скрипта без интернета — tools/test_sync_results.py (что именно
проверяется — в его шапке). Запускать после установки и после правок.

Обычно запускается из sync_calendar.py (шаг results) — на той же временной копии
calendar-*.js, после шагов сайтов, с той же областью (без ключей — с окном
45 дней). Отдельно его стоит запускать для своих ключей (--offline, --refresh,
--hubs, --id и т. п.).

Скрипт заменяет fetch_splits.py: тот определял сплиты по слову в ссылке и писал
в split локальный путь. Вместе их запускать не нужно.

Зависимости: только стандартная библиотека. Необязательные — для чтения
форматов: pypdf (или pdfminer.six, или программа pdftotext) — PDF; xlrd — xls;
openpyxl — xlsx; rarfile или программы unrar / 7z — rar и 7z. Чего не хватает,
скрипт пишет в конце отчёта.

Примеры (из корня репозитория)
------------------------------
  python tools/sync_results.py --year 2025 -n -v --out   # что изменится за 2025 год
  python tools/sync_results.py --year 2025               # то же с записью
  python tools/sync_results.py --all -n --out            # первый полный проход
  python tools/sync_results.py                           # регулярный запуск
  python tools/sync_results.py --id SPB_20250118_1 -n -v # одна запись
  python tools/sync_results.py --all --offline           # пересчитать по хранилищу
  python tools/sync_results.py --year 2025 --no-refresh  # докачать то, что не удалось
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import hashlib
import html
import io
import json
import os
import posixpath
import re
import shutil
import ssl
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import warnings
import zipfile
from html.parser import HTMLParser

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
sys.dont_write_bytecode = True
import fill_ogps as OG          # noqa: E402  токены слов, прогресс, Tee
import fill_bulletins as FB     # noqa: E402  запись calendar-*.js, node --check
import sync_calendar as SC      # noqa: E402  разбор и правка записей календаря

SFR_JS_CLF = 7                  # с этой версии читаются SFR event centre (таблица в JS) и сжатый SportOrg
CLF_VERSION = 10                # версия правил классификации: при смене файлы хранилища пересматриваются
# Какие файлы затронула смена версии: множество форматов (fmt в описи) или условие на запись описи;
# остальные файлы при пересмотре не разбираются заново, им только ставится новая версия (пересмотр
# всего хранилища — около часа). Версии, которой здесь нет, касается всё хранилище.
CLF_CHANGES = {
    8: {'sportorg-html'},       # стартовый протокол SportOrg (результатов нет) — «не протокол»
    # «Время Штраф Результат» (Сосновый Бор 2026): время + штраф = результат — не сплиты
    9: lambda e: e.get('kind') == 'split' and 'складываются в результат' in str(e.get('why') or ''),
    # SportOrg: пустой "results" бывает и в скрипте страницы с результатами — это не стартовый протокол
    10: lambda e: e.get('fmt') == 'sportorg-html' and e.get('kind') in ('other', 'online'),
}
F_RES, F_SPLIT = 'res', 'split'
MANUAL = 'manual'               # подкаталог хранилища для файлов, скачанных вручную
SOURCES = ['res', 'osite', 'link', 'otime', 'reskeep', 'orgeo']
FRESH_DEFAULT = 45
SERIES_DAYS = SC.SERIES_DAYS    # серия длиннее — файл без указаний никому не пишется
OSITE_RACE = 'https://o-site.spb.ru/race.php?id='
RESKEEP_FILE = 'https://reskeep.ru/event/download/results-file?id=%s'
OVERRIDES = os.path.join(TOOLS, 'sync_results_overrides.json')
USER_AGENT = 'Mozilla/5.0 (o-maps.spb.ru sync_results)'
MAX_SIZE = 64 * 1024 * 1024
PAGE_TTL_FRESH, ERROR_TTL = 1, 7     # дней
LIVE_AHEAD_DAYS = 14            # будущие старты ближе этого: страница orgeo (вкладка Live) — раз в сутки,
LIVE_FAR_TTL = 7                # дальше — раз в столько дней; после появления Live не перечитывается
FRESH_EVENT_DAYS = 30           # столько дней после старта на странице ещё появляются протоколы
HOT_EVENT_DAYS = 3              # день старта и ещё 2 дня: страницы и онлайн-результаты — при каждом запуске

# сюда не ходим: по содержимому не понять, сплиты это или результаты
SOCIAL = ('vk.com', 'vk.ru', 'vkvideo.ru', 't.me', 'telegram.me', 'youtube.com', 'youtu.be',
          'rutube.ru', 'facebook.com', 'instagram.com', 'disk.yandex.ru', 'disk.yandex.com',
          'yadi.sk', 'docs.google.com', 'drive.google.com', 'cloud.mail.ru', 'dropbox.com',
          'strava.com')
# у этих сайтов в link — справка, а не страница соревнований: протоколов там не ищем
NOT_EVENT_PAGES = ('wikipedia.org', 'wikimedia.org', 'yandex.ru/maps', 'maps.google', 'google.com/maps')
# онлайн-сервисы: страница без строк протокола — это приложение, а не «не протокол»
ONLINE = ('orgeo.ru', 'sportident.online', 'o-time.ru', 'liveresultat.orientering.se',
          'eventor.orienteering.org', 'eventor.orienteering.sport', 'obasen.orientering.se')
PROTO_EXT = {'htm', 'html', 'shtml', 'mht', 'pdf', 'xls', 'xlsx', 'doc', 'docx', 'rtf', 'txt',
             'csv', 'xml', 'zip', 'rar', '7z'}
BINARY_EXT = {'pdf', 'xls', 'xlsx', 'doc', 'docx', 'zip', 'rar', '7z'}
KIND_RU = {'split': 'сплиты', 'res': 'результаты', 'mixed': 'результаты и сплиты',
           'other': 'не протокол', 'online': 'онлайн-сервис', 'unknown': 'не разобран',
           'dead': 'недоступен'}

# куда вставлять новые поля существующей записи (первое найденное, как в sync_calendar)
_TAIL = ['bulletin', 'endReg', 'reg', 'o_site', 'link', 'coord', 'fmt', 'type', 'place', 'name']
SC.ANCHORS[F_RES] = _TAIL
SC.ANCHORS[F_SPLIT] = [F_RES] + _TAIL
F_LIVE = 'orgeo_live'
SC.ANCHORS[F_LIVE] = ['orgeo', 'o_reg', 'reg', 'link', F_SPLIT, F_RES] + _TAIL

# openpyxl предупреждает о мелочах оформления в чужих xlsx («Print area cannot be set…») — на
# разбор не влияет, а полосу прогресса ломает. Фильтр глобальный: файлы читаются в нескольких потоках.
warnings.filterwarnings('ignore', category=UserWarning, module=r'openpyxl(\.|$)')

MISSING_TOOLS = set()           # чего не хватило для чтения файлов (в конец отчёта)


class Links:
    """Новое значение res/split: ссылки вместе с их комментариями. В массивах календаря
    комментарии встречаются часто («'…men.pdf', // мужчины», «// '…' // недоступна») — при
    правке они остаются при своих ссылках, а не теряются.
    entries: ['item', адрес, комментарий в той же строке] | ['note', отдельная строка-комментарий]."""

    def __init__(self, entries):
        self.entries = entries

    @property
    def urls(self):
        return [e[1] for e in self.entries if e[0] == 'item']

    @property
    def value(self):
        return SC.compact_values(self.urls)

    @staticmethod
    def parse(raw):
        out, i, n = [], 0, len(raw or '')
        while i < n:
            c = raw[i]
            if c in '\'"':
                j = FB._skip_string(raw, i)
                out.append(['item', re.sub(r'\\(.)', r'\1', raw[i + 1:j - 1]), ''])
                i = j
                continue
            j = FB._skip_comment(raw, i)
            if j != i:
                text = raw[i:j].strip()
                before = raw[raw.rfind('\n', 0, i) + 1:i]
                if out and out[-1][0] == 'item' and re.search(r'[\'"]', before) and not out[-1][2]:
                    out[-1][2] = text
                else:
                    out.append(['note', text])
                i = j
                continue
            i += 1
        return out

    def js(self, cfile, key, indent):
        items = [e for e in self.entries if e[0] == 'item']
        if not any(e[0] == 'note' or e[2] for e in self.entries):
            return _calfile_js(cfile, key, self.value, indent)
        child = indent + (cfile.ind2[len(cfile.ind1):] or '    ')
        lines, k = [], 0
        for e in self.entries:
            if e[0] == 'note':
                lines.append(child + e[1])
            else:
                k += 1
                lines.append(child + _calfile_js(cfile, key, e[1], child) + (',' if k < len(items) else '')
                             + (' ' + e[2] if e[2] else ''))
        return '[\n' + '\n'.join(lines) + '\n' + indent + ']'


_calfile_js = SC.CalFile.js


def _js(self, k, v, indent):
    return v.js(self, k, indent) if isinstance(v, Links) else _calfile_js(self, k, v, indent)


SC.CalFile.js = _js


# ------------------------------------------------------------------- адреса

def host_of(url):
    try:
        h = (urllib.parse.urlsplit(url).hostname or '').lower()
    except ValueError:
        return ''
    return h[4:] if h.startswith('www.') else h


def host_in(url, hosts):
    h = host_of(url)
    return any(h == x or h.endswith('.' + x) for x in hosts)


def is_local(u):
    return not re.match(r'(?i)https?://', u or '')


VIEW_PARAMS = ('s_splits', 'all_splits', 'ranking', 'by_course', 'scores', 'penalty_time', 'speed')


def strip_view(u):
    """Адрес без переключателей вида страницы SportOrg (?s_splits=1 и т. п.): файл на сервере тот же."""
    try:
        p = urllib.parse.urlsplit(u)
    except ValueError:
        return u
    if not p.query:
        return u
    q = [x for x in p.query.split('&') if x and x.split('=', 1)[0] not in VIEW_PARAMS]
    return urllib.parse.urlunsplit(p._replace(query='&'.join(q)))


def split_view(u):
    """Адрес страницы SportOrg, открывающей сплиты: …html?s_splits=1."""
    base = strip_view(u)
    return base + ('&' if urllib.parse.urlsplit(base).query else '?') + 's_splits=1'


def lkey(u):
    """Ключ ссылки в календаре: как ukey, но «…html» и «…html?s_splits=1» — разные ссылки."""
    k = ukey(u)
    return k + '|s_splits' if not is_local(u) and re.search(r'[?&]s_splits=1(?:&|$)', u) else k


def ukey(u):
    """Ключ адреса (и файла): без схемы и www, путь раскодирован; без переключателей вида SportOrg;
    фрагмент — только если это маршрут приложения (orgeo.ru/live/#/40659/1) или лист таблицы."""
    u = (u or '').strip()
    if is_local(u):
        return 'local:' + posixpath.normpath(u.replace('\\', '/'))
    u = strip_view(u)
    try:
        p = urllib.parse.urlsplit(u)
    except ValueError:
        return u
    path = urllib.parse.unquote(p.path).rstrip('/')
    frag = p.fragment if re.match(r'[/!]|gid=', p.fragment or '') else ''
    return host_of(u) + path + ('?' + p.query if p.query else '') + ('#' + frag if frag else '')


def fetch_form(u):
    """Адрес для запроса: без фрагмента, кириллица в домене и пути закодирована."""
    p = urllib.parse.urlsplit(u.strip())
    host = p.hostname or ''
    try:
        host = host.encode('idna').decode('ascii')
    except UnicodeError:
        pass
    netloc = host + (':%d' % p.port if p.port else '')
    path = urllib.parse.quote(p.path, safe="/%:@!$&'()*+,;=~-._")
    query = urllib.parse.quote(p.query, safe="/%:@!$&'()*+,;=~-._?[]")
    return urllib.parse.urlunsplit((p.scheme, netloc, path, query, ''))


def url_ext(u):
    name = posixpath.basename(urllib.parse.unquote(urllib.parse.urlsplit(u).path))
    ext = posixpath.splitext(name)[1].lstrip('.').lower()
    return ext if ext in PROTO_EXT else ''


def _seg(s, limit=80):
    s = re.sub(r'[<>:"|?*\\\x00-\x1f]', '_', s).strip(' .') or '_'
    if len(s) > limit:
        stem, ext = posixpath.splitext(s)
        s = stem[:limit - len(ext) - 9] + '~' + hashlib.sha1(s.encode('utf-8')).hexdigest()[:8] + ext
    return s


def local_rel(url, ext):
    """Путь файла в хранилище по его адресу: <сайт>/<путь>[_<запрос>].<расширение>."""
    p = urllib.parse.urlsplit(url)
    m = re.match(r'/web/\d+[a-z_]*/(https?:/.+)', p.path + ('?' + p.query if p.query else ''))
    if host_of(url) == 'web.archive.org' and m:
        inner = re.sub(r'^(https?:/)(?!/)', r'\1/', m.group(1))
        return 'web.archive.org/' + local_rel(inner, ext)
    parts = [x for x in urllib.parse.unquote(p.path).split('/') if x and x not in ('.', '..')]
    if not parts or p.path.endswith('/'):
        parts.append('index')
    stem, e = posixpath.splitext(parts[-1])
    if not re.fullmatch(r'\.[A-Za-z0-9]{1,5}', e) or e.lower() in ('.php', '.asp', '.aspx', '.cgi', '.jsp', '.pl', '.do'):
        stem, e = parts[-1], ''
    if p.query:
        stem += '_' + re.sub(r'[^\w.-]+', '-', urllib.parse.unquote(p.query)).strip('-')[:60]
    parts[-1] = stem + (e or ('.' + ext if ext else ''))
    rel = '/'.join([_seg(host_of(url) or 'nohost')] + [_seg(x) for x in parts])
    if len(rel) > 200:
        rel = '/'.join([_seg(host_of(url)), hashlib.sha1(url.encode('utf-8')).hexdigest()[:10] + '_'
                        + _seg(parts[-1], 60)])
    return rel


# ------------------------------------------------------------------- сеть

# sportident.online/ol_new/?id=N (и старый /ol/): страница сервера, одна группа на страницу
# (&g=M, список групп — в кнопках), без g — «6 лидеров». Скачиваются все группы события и
# складываются в один HTML (таблицы tb_print подряд); по нему — вид и разбор (convert_results.py).
SI_OL_RE = re.compile(r'^(https?)://(?:www\.)?sportident\.online/(ol(?:_new)?)/?\?(?:[^#]*&)?id=(\d+)', re.I)
SI_TABLE_RE = re.compile(r"""<table[^>]*class=['"]tb_print['"].*?</table>""", re.S | re.I)
SI_VERSION = 2          # смена — события sportident.online скачиваются заново (2 — /ol/ через /ol_new/)


SI_WORKERS = 4         # групп одного события параллельно (пауза на сайт в Net всё равно соблюдается)
_SI_DONE = {}           # событие -> Resp за этот запуск: ссылки на разные группы одного события качаются один раз
_SI_LOCK = threading.Lock()


def si_event(net, url):
    """Все группы события sportident.online одним HTML -> Resp (как net.get). Не скачалась хоть
    одна группа — ошибка (неполный протокол не сохраняется, в другой раз — заново)."""
    m = SI_OL_RE.match(url)
    base = '%s://sportident.online/%s/?id=%s' % (m.group(1).lower(), m.group(2).lower(), m.group(3))
    key = m.group(3)                        # http и https, /ol/ и /ol_new/ — одно событие
    with _SI_LOCK:
        lock = _SI_DONE.setdefault(key, threading.Lock())
    with lock:                              # вторая ссылка того же события ждёт первую и берёт её результат
        got = _SI_DONE.get(key + '#resp')
        if got is None:
            got = _si_fetch(net, base, m.group(3))
            if m.group(2).lower() == 'ol' and (not got.ok or b'tb_print' not in got.data):
                # старый вид /ol/ устроен иначе; то же событие открывается и в /ol_new/
                alt = _si_fetch(net, base.replace('/ol/', '/ol_new/'), m.group(3))
                if alt.ok and b'tb_print' in alt.data:
                    got = alt
            _SI_DONE[key + '#resp'] = got
    return Resp(url, status=got.status, data=got.data, final=got.final, charset=got.charset, error=got.error)


def _si_fetch(net, base, eid):
    r0 = net.get(base)
    if not r0.ok:
        return Resp(base, status=r0.status, error=r0.error)
    text = decode(r0.data, r0.charset)
    groups = list(dict.fromkeys(re.findall(r"""href=['"]\?id=%s&(?:amp;)?g=(\d+)['"]""" % eid, text)))
    names = dict(re.findall(r"""href=['"]\?id=%s&(?:amp;)?g=(\d+)['"][^>]*>([^<]*)<""" % eid, text))
    with cf.ThreadPoolExecutor(SI_WORKERS) as pool:
        res = list(pool.map(lambda g: net.get('%s&g=%s' % (base, g)), groups))
    tables = []
    for g, r in zip(groups, res):
        if not r.ok:
            return Resp(base, status=r.status, error='группа g=%s: %s' % (g, r.error or 'HTTP %s' % r.status))
        page_g = decode(r.data, r.charset)
        shown = re.findall(r"""class=['"]name_grup['"][^>]*>(.*?)</td""", page_g, re.S | re.I)
        shown = [re.sub(r'<[^>]+>', '', x).strip() for x in shown]
        if names.get(g, '').strip() and shown and names[g].strip() not in shown:
            continue                # пустая группа: сервер отдаёт вместо неё группу по умолчанию (942: «Фитнес 8»)
        tables += [t for t in SI_TABLE_RE.findall(page_g) if t not in tables]
    if not groups:                          # страница без списка групп — какая есть
        tables = SI_TABLE_RE.findall(text)
    tm = re.search(r'<title>(.*?)</title>', text, re.S | re.I)
    page = ('<!DOCTYPE html>\n<html><head><meta charset="utf-8">\n'
            '<meta name="generator" content="sportident.online">\n<title>%s</title></head><body>\n'
            '<!-- %s, групп %d -->\n%s\n</body></html>\n') % (
        tm.group(1).strip() if tm else 'sportident.online', base, len(groups), '\n'.join(tables))
    return Resp(base, status=200, data=page.encode('utf-8'), final=base, charset='utf-8')


def si_kind(url, data, v):
    """Событие sportident.online, где есть и группы без отметок (эстафета, фитнес): по счёту строк
    выходит «результаты», но колонки КП есть — это сплиты."""
    if SI_OL_RE.match(url or '') and v['kind'] == 'res' and \
            re.search(rb"""<th[^>]*class=['"][^'"]*\bth_ol\b""", data):
        v['kind'], v['why'] = 'split', v['why'] + '; sportident.online: есть колонки КП'
    return v


# reskeep.ru: файл results-file?id=N — то, что загрузили организаторы. Бывает, что это стартовый
# протокол, а результаты и сплиты Reskeep хранит у себя в базе: группы — вкладки на странице
# события (/event/get?id=N, href="#G"), результаты группы — /results.json/G (JSON), перегоны —
# таблица /analysis/splits/all?eventId=N&groupIds=G (колонки «1 (31)» — номер и код КП, в ячейках
# перегоны, перегона на финиш нет). Если в файле нет результатов, всё это складывается в один
# HTML (meta generator reskeep.ru, данные групп — JSON в <script>, таблицы перегонов как есть);
# по нему — вид и разбор (convert_results.py, parse_reskeep).
RK_FILE_RE = re.compile(r'^https?://(?:www\.)?reskeep\.ru/event/download/results-file\?id=(\d+)', re.I)
RK_VERSION = 1          # смена — файлы Reskeep без результатов скачиваются заново
RK_RECHECK_DAYS = 7     # файл Reskeep без результатов (стартовый протокол) — перепроверять раз в столько дней
RK_MONTHS = {m: i for i, m in enumerate(('jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct',
                                         'nov', 'dec'), 1)}


def rk_event(net, url):
    """Файл Reskeep -> Resp. Есть в файле результаты — он как есть; нет (стартовый протокол, пусто) —
    результаты и перегоны из базы Reskeep одним HTML. Не скачалась хоть одна группа — ошибка
    (неполный протокол не сохраняется, в другой раз — заново)."""
    r = net.get(url)
    if r.ok:
        try:
            v = analyse(r.data, 'results-file.html', r.charset)
        except Exception:                   # noqa: BLE001  сбой разбора — пробуем базу
            v = {'kind': 'unknown'}
        if v['kind'] in ('res', 'split', 'mixed'):
            return r
    eid = RK_FILE_RE.match(url).group(1)
    base = 'https://reskeep.ru'
    page = net.get('%s/event/get?id=%s' % (base, eid))
    if not page.ok:
        return r if r.ok else page
    text = decode(page.data, page.charset)
    groups = list(dict.fromkeys(re.findall(
        r'<a[^>]*href="#(\d+)"[^>]*data-href="/results\.json/\1"[^>]*>\s*([^<]*?)\s*</a>', text)))
    parts, total = [], 0
    for gid, gname in groups:
        rj = net.get('%s/results.json/%s' % (base, gid))
        if not rj.ok:
            return Resp(url, status=rj.status, error='Reskeep, группа %s: %s' % (gid, rj.error or 'HTTP %s' % rj.status))
        try:
            data = json.loads(decode(rj.data, rj.charset or 'utf-8'))
        except ValueError:
            return Resp(url, status=200, error='Reskeep, группа %s: не JSON' % gid)
        n = len(data.get('results') or [])
        total += n
        table = ''
        if n:
            sp = net.get('%s/analysis/splits/all?eventId=%s&groupIds=%s' % (base, eid, gid))
            if not sp.ok:
                return Resp(url, status=sp.status, error='Reskeep, сплиты группы %s: %s' % (
                    gid, sp.error or 'HTTP %s' % sp.status))
            m = re.search(r'<table id="myTable".*?</table>', decode(sp.data, sp.charset), re.S)
            table = m.group(0) if m else ''
        parts.append('<div class="rk-group" data-id="%s" data-name="%s">\n<script type="application/json">%s'
                     '</script>\n%s\n</div>' % (gid, html.escape(gname, quote=True),
                                                 json.dumps(data, ensure_ascii=False).replace('</', '<\\/'), table))
    if not total:
        return r if r.ok else Resp(url, status=200, error='Reskeep: в базе нет результатов')
    tm = re.search(r'<div class="header-text">\s*<div>(.*?)</div>', text, re.S)
    title = html.unescape(re.sub(r'<[^>]+>', '', tm.group(1))).strip() if tm else 'Reskeep %s' % eid
    dm = re.search(r'>\s*([A-Z][a-z]{2})[a-z]*\.? (\d{1,2}), (\d{4})\s*<', text)
    day = ('%s-%02d-%02d' % (dm.group(3), RK_MONTHS.get(dm.group(1).lower(), 0), int(dm.group(2)))
           if dm and RK_MONTHS.get(dm.group(1).lower()) else '')
    out = ('<!DOCTYPE html>\n<html><head><meta charset="utf-8">\n<meta name="generator" content="reskeep.ru">\n'
           '<meta name="date" content="%s">\n<title>%s</title></head><body>\n<!-- %s/event/get?id=%s, групп %d, '
           'результатов %d (в файле организаторов результатов нет) -->\n%s\n</body></html>\n') % (
        day, html.escape(title), base, eid, len(groups), total, '\n'.join(parts))
    return Resp(url, status=200, data=out.encode('utf-8'), final=url, charset='utf-8')


# reg.o-time.ru: страница старта /race/N (N — поле o_time). На ней бывают ссылки на протоколы
# (/result/N….htm, .pdf — в списке «Официальные протоколы» и кнопками) и таблица результатов из базы
# O-Time: одна дистанция на страницу, остальные — в списке «Дистанция» (race.php?…&dist=…). Файлы
# пишутся в res/split записи, как файлы о-сайта. Таблица — запасные результаты, когда протокола
# результатов у записи нет: все дистанции складываются в один HTML (meta generator reg.o-time.ru,
# строки таблиц как есть, без кнопок); по нему — вид и разбор (convert_results.py, parse_otime).
OT_RACE = 'https://reg.o-time.ru/race/%d'
OT_RACE_RE = re.compile(r'^https?://(?:www\.)?reg\.o-time\.ru/race/(\d+)/?$', re.I)
OT_FILE_RE = re.compile(r'^https?://(?:www\.)?reg\.o-time\.ru/result/', re.I)
OT_VERSION = 1          # смена — таблицы O-Time скачиваются заново
OT_EXT = {'htm', 'html', 'pdf', 'xls', 'xlsx', 'doc', 'docx', 'rtf', 'zip', 'rar'}
OT_NOT_FOOT = ('SK_RACE', 'RUN')            # гонки, а не ориентирование: протоколы не собираются
OT_ROW_RE = re.compile(r'<div class="results[12]"[^>]*>(.*?)<div class="mmm"', re.S)
OT_TOTAL_RE = re.compile(r'Всего финишеров\s*<b>\s*(\d+)', re.I)


def ot_files(text, base):
    """Протоколы со страницы старта O-Time: [dict(url, label, hint)]. Имя файла начинается с номера
    старта: N.htm — результаты, Ns.htm — сплиты, Nk.pdf — детские группы, Ni.htm — распечатки чипов
    (не протокол, пропускаются), N.jpg — контрольная карта."""
    m = OT_RACE_RE.match(base)
    out, seen = [], set()
    for tag, href, label in re.findall(
            r"""<(a|option)\b[^>]*?\b(?:href|value)\s*=\s*["']([^"']*/result/[^"']+)["'][^>]*>(.*?)</\1>""", text, re.S | re.I):
        url = urllib.parse.urljoin(base, html.unescape(href).strip()).split('#')[0]
        name = posixpath.basename(urllib.parse.urlsplit(url).path)
        stem, ext = posixpath.splitext(name)
        if not OT_FILE_RE.match(url) or ext[1:].lower() not in OT_EXT or (m and not stem.startswith(m.group(1))):
            continue
        tail = re.sub(r'^\d+', '', stem).lower()
        if tail == 'i' or ukey(url) in seen:
            continue
        label = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', label)).split())
        seen.add(ukey(url))
        out.append(dict(url=url.replace(' ', '%20'), label=label[:120] or name,
                        hint='split' if tail == 's' or says_split(label, url) else 'res'))
    return out


def ot_event(net, url):
    """Таблица результатов старта O-Time (все дистанции) одним HTML -> Resp. Таблицы нет — страница как
    есть. Не скачалась хоть одна дистанция — ошибка (неполный протокол не сохраняется)."""
    r = net.get(url)
    if not r.ok:
        return r
    text = decode(r.data, r.charset)
    if not OT_ROW_RE.search(text):
        return r
    m = re.search(r'<select[^>]*\bname="dist".*?</select>', text, re.S | re.I)
    dists = [(html.unescape(v).split('#')[0], bool(sel), ' '.join(html.unescape(name).split()))
             for v, sel, name in re.findall(r'<option value="([^"]*)"\s*(selected)?\s*>([^<]*)</option>',
                                            m.group(0) if m else '', re.I)]
    dists = [d for d in dists if d[2]]
    if not any(sel for _, sel, _ in dists):
        dists = [(u, i == 0, n) for i, (u, _, n) in enumerate(dists)] or [(url, True, '')]
    parts, count = [], 0
    for u, sel, name in dists:
        page = text
        if not sel:
            q = net.get(urllib.parse.urljoin(url, u))
            if not q.ok:
                return Resp(url, status=q.status, error='O-Time, дистанция «%s»: %s' % (name, q.error or 'HTTP %s' % q.status))
            page = decode(q.data, q.charset)
        rows = OT_ROW_RE.findall(page)
        count += len(rows)
        parts.append('<div class="ot-dist" data-name="%s">\n%s\n</div>' % (
            html.escape(name, quote=True), '\n'.join('<div class="results">%s</div>' % ' '.join(x.split()) for x in rows)))
    tm = re.search(r'<div class="logonameback3mobile">(.*?)</div>', text, re.S)
    title = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', tm.group(1) if tm else '')).split()) or 'O-Time'
    dm = D_NUM.search(title)
    total = OT_TOTAL_RE.search(text)
    out = ('<!DOCTYPE html>\n<html><head><meta charset="utf-8">\n<meta name="generator" content="reg.o-time.ru">\n'
           '<meta name="date" content="%s">\n<meta name="finishers" content="%s">\n<title>%s</title></head><body>\n'
           '<!-- %s, дистанций %d, строк %d -->\n%s\n</body></html>\n') % (
        '%s-%02d-%02d' % (dm.group(3), int(dm.group(2)), int(dm.group(1))) if dm else '',
        total.group(1) if total else '', html.escape(title), url, len(dists), count, '\n'.join(parts))
    return Resp(url, status=200, data=out.encode('utf-8'), final=url, charset='utf-8')


def ot_verdict(text):
    """Вид HTML, собранного ot_event: всегда результаты (отсечек в базе O-Time нет)."""
    if not re.search(r'<meta name="generator" content="reg\.o-time\.ru">', text[:400]):
        return None
    n = text.count('<div class="results">')
    m = re.search(r'<meta name="finishers" content="(\d+)">', text)
    tm = re.search(r'<title>(.*?)</title>', text, re.S)
    dm = re.search(r'<meta name="date" content="(\d{4}-\d{2}-\d{2})">', text)
    return verdict('res', 'otime-html', 'high', 'O-Time (база): результатов %d%s' % (
        n, ', а на странице «Всего финишеров %s»' % m.group(1) if m and int(m.group(1)) != n else ''), n=n,
        title=html.unescape(tm.group(1)).strip()[:160] if tm else '', dates=[dm.group(1)] if dm else [])


def clf_affects(e):
    """Затрагивают ли правила новее версии файла (e['clf']) его формат (CLF_CHANGES)."""
    try:
        c = int(e.get('clf') or 0)
    except (TypeError, ValueError):
        c = 0
    for v in range(c + 1, CLF_VERSION + 1):
        ch = CLF_CHANGES.get(v)
        if ch is None or (ch(e) if callable(ch) else e.get('fmt') in ch):
            return True
    return c > CLF_VERSION              # файл от более новой версии скрипта — разобрать заново


def rk_verdict(text):
    """Вид HTML, собранного rk_event: перегоны есть — сплиты, иначе результаты."""
    if not re.search(r'<meta name="generator" content="reskeep\.ru">', text[:400]):
        return None
    n = 0
    for m in re.finditer(r'<script type="application/json">(.*?)</script>', text, re.S):
        try:
            n += len(json.loads(m.group(1).replace('<\\/', '</')).get('results') or [])
        except ValueError:
            pass
    legs = len(re.findall(r'<td[^>]*class="center">\d{1,3}:\d{2}</td>', text))
    tm = re.search(r'<title>(.*?)</title>', text, re.S)
    dm = re.search(r'<meta name="date" content="(\d{4}-\d{2}-\d{2})">', text)
    return verdict('split' if legs else 'res', 'reskeep-html', 'high',
                   'Reskeep (база): результатов %d, перегонов %d' % (n, legs), n=n,
                   title=html.unescape(tm.group(1)).strip()[:160] if tm else '',
                   dates=[dm.group(1)] if dm else [])


class Resp:
    def __init__(self, url, status=0, data=b'', final=None, charset='', error=''):
        self.url, self.status, self.data = url, status, data
        self.final, self.charset, self.error = final or url, charset or '', error

    @property
    def ok(self):
        return self.status == 200 and not self.error


class Net:
    """Загрузка с повторами и паузой на сайт (потокобезопасно). Исключений не бросает."""

    DOWN_AFTER = 2          # столько сбоев связи подряд — сайт до конца запуска считается лежащим
    # sportident.online часто рвёт соединение, но тут же отвечает снова: два сбоя подряд для него —
    # не повод пропускать сайт до конца запуска (20.12.2026 так пропущено 124 ссылки)
    # (reg.o-time.ru рвёт частые запросы — ему ещё и пауза не меньше DELAY_HOST)
    DOWN_AFTER_HOST = {'sportident.online': 8, 'reg.o-time.ru': 8}
    DELAY_HOST = {'reg.o-time.ru': 1.2}

    def __init__(self, timeout=20, retries=2, delay=0.5, offline=False):
        self.timeout, self.retries, self.delay, self.offline = timeout, retries, delay, offline
        self.lock, self.hosts = threading.Lock(), {}
        self.count = 0
        self.stats = {}         # сайт -> {'n': запросов, 't': секунд, 'fail': сбоев связи, 'skip': пропущено}
        self.insecure = ssl.create_default_context()
        self.insecure.check_hostname = False
        self.insecure.verify_mode = ssl.CERT_NONE
        self.extra = None       # системные корни + промежуточные сертификаты (reskeep.ru)
        if os.path.exists(SC.EXTRA_CA):
            try:
                self.extra = ssl.create_default_context()
                self.extra.load_verify_locations(SC.EXTRA_CA)
            except (OSError, ssl.SSLError):
                self.extra = None

    def _wait(self, host):
        with self.lock:
            st = self.hosts.setdefault(host, {'lock': threading.Lock(), 'next': 0.0})
        with st['lock']:
            pause = st['next'] - time.time()
            if pause > 0:
                time.sleep(pause)
            st['next'] = time.time() + max(self.delay, self.DELAY_HOST.get(host, 0))

    def _stat(self, host):
        return self.stats.setdefault(host, {'n': 0, 't': 0.0, 'fail': 0, 'skip': 0, 'row': 0})

    def get(self, url):
        if self.offline:
            return Resp(url, error='нет сети (--offline)')
        host = host_of(url)
        target, last, code = fetch_form(url), '', 0
        tries = self.retries + 1
        attempt = 0
        while attempt < tries:
            with self.lock:
                st = self._stat(host)
                if st['row'] >= self.DOWN_AFTER_HOST.get(host, self.DOWN_AFTER):
                    st['skip'] += 1         # сайт не отвечает: не ждать таймаута на каждой ссылке
                    return Resp(url, error='сайт не отвечает, в этом запуске пропущен')
            self._wait(host)
            t0 = time.time()
            ok_conn = True
            try:
                r = self._once(url, target)
                return r
            except urllib.error.HTTPError as ex:
                if ex.code in (400, 401, 403, 404, 410):
                    return Resp(url, status=ex.code, error='HTTP %d' % ex.code)
                last, code = 'HTTP %d' % ex.code, ex.code
            except Exception as ex:                    # сеть, таймаут, сертификат
                last = '%s: %s' % (type(ex).__name__, ex)
                ok_conn = False
                if 'timed out' in last.lower() or isinstance(ex, TimeoutError):
                    tries = min(tries, 2)              # таймаут — повторить не больше одного раза
            finally:
                with self.lock:
                    st = self._stat(host)
                    st['n'] += 1
                    st['t'] += time.time() - t0
                    self.count += 1
                    if ok_conn:
                        st['row'] = 0
                    else:
                        st['fail'] += 1
                        st['row'] += 1
            attempt += 1
            if attempt < tries:
                time.sleep(1.5 * attempt)
        return Resp(url, status=code, error=last or 'ошибка загрузки')   # status — код последней HTTP-ошибки (5xx)

    def slow_hosts(self, top=8):
        """Сайты, на которые ушло больше всего времени: [(сайт, запросов, секунд, сбоев, пропущено)]."""
        rows = [(h, s['n'], s['t'], s['fail'], s['skip']) for h, s in self.stats.items()]
        return sorted(rows, key=lambda x: -x[2])[:top]

    def _open(self, req):
        try:
            return urllib.request.urlopen(req, timeout=self.timeout)
        except urllib.error.URLError as ex:
            if not isinstance(getattr(ex, 'reason', None), ssl.SSLError):
                raise
            # неполная цепочка сертификатов: сначала с extra_ca.pem, потом без проверки
            if self.extra is not None:
                try:
                    return urllib.request.urlopen(req, timeout=self.timeout, context=self.extra)
                except urllib.error.URLError as ex2:
                    if not isinstance(getattr(ex2, 'reason', None), ssl.SSLError):
                        raise
            return urllib.request.urlopen(req, timeout=self.timeout, context=self.insecure)

    def _once(self, url, target):
        req = urllib.request.Request(target, headers={'User-Agent': USER_AGENT,
                                                      'Accept-Language': 'ru-RU,ru;q=0.9'})
        with self._open(req) as resp:
            data = resp.read(MAX_SIZE + 1)
            if len(data) > MAX_SIZE:
                return Resp(url, status=resp.status, error='файл больше %d МБ' % (MAX_SIZE >> 20))
            return Resp(url, status=resp.status, data=data, final=resp.geturl(),
                        charset=resp.headers.get_content_charset() or '')


# ------------------------------------------------------------------- чтение форматов

META_CHARSET = re.compile(rb'charset\s*=\s*["\']?\s*([\w-]+)', re.I)


def decode(data, charset=''):
    """Текст из байтов: BOM -> строгий utf-8 -> объявленная кодировка -> cp1251."""
    if data[:3] == b'\xef\xbb\xbf':
        return data[3:].decode('utf-8', 'replace')
    if data[:2] in (b'\xff\xfe', b'\xfe\xff'):
        return data.decode('utf-16', 'replace')
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError:
        pass
    m = META_CHARSET.search(data[:4000])
    for enc in (charset, m.group(1).decode('ascii', 'ignore') if m else '', 'cp1251'):
        if not enc or enc.lower() in ('utf-8', 'utf8'):
            continue
        enc = 'cp1251' if enc.lower() in ('windows', 'win-1251', 'cp-1251') else enc
        try:
            return data.decode(enc)
        except (UnicodeDecodeError, LookupError):
            continue
    return data.decode('cp1251', 'replace')


def sniff(data):
    """Тип содержимого по сигнатуре: pdf, xlsx, docx, zip, ole, rar, 7z, xml, html, rtf, text."""
    if data[:5] == b'%PDF-':
        return 'pdf'
    if data[:4] == b'PK\x03\x04':
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                names = z.namelist()
        except Exception:
            return 'zip'
        if any(n.startswith('xl/') for n in names):
            return 'xlsx'
        if any(n.startswith('word/') for n in names):
            return 'docx'
        return 'zip'
    if data[:8] == b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1':
        return 'ole'
    if data[:4] == b'Rar!':
        return 'rar'
    if data[:6] == b'7z\xbc\xaf\x27\x1c':
        return '7z'
    if data[:5] == b'{\\rtf':
        return 'rtf'
    if data[:3] == b'\xff\xd8\xff' or data[:8] == b'\x89PNG\r\n\x1a\n' or data[:4] in (b'GIF8', b'RIFF', b'II*\x00', b'MM\x00*'):
        return 'image'
    head = data[:3000].lstrip(b'\xef\xbb\xbf \t\r\n').lower()
    if head.startswith(b'<?xml') and b'<html' not in head:
        return 'xml'
    if re.search(rb'<(?:!doctype html|html|head|body|table|pre|title|meta|div|p)\b', head):
        return 'html'
    return 'text'


class _Rows(HTMLParser):
    """HTML -> строки текста: строка таблицы (<tr>) — одна строка, <pre> — по переводам строк,
    остальное — по блочным тегам. Заодно ссылки (href, подпись) и заголовки."""
    BLOCK = {'br', 'p', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'hr', 'center', 'ul', 'ol',
             'blockquote', 'dt', 'dd', 'title', 'caption', 'section', 'article', 'header'}
    HEAD = {'h1', 'h2', 'h3', 'title', 'caption'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows, self.buf, self.tables = [], [], []
        self.skip = self.pre = 0
        self.heads, self.head = [], None
        self.links, self.a = [], None

    def _flush(self):
        text, self.buf = ''.join(self.buf), []
        for line in text.split('\n'):
            if line.strip():
                self.rows.append(line.rstrip())

    def _emit(self, t):
        cells, t['row'] = t['row'], None
        text = ' \t '.join(' '.join(c.split()) for c in cells).strip()
        if text.replace('\t', '').strip():
            self.rows.append(text)

    def _in_row(self):
        return bool(self.tables) and self.tables[-1]['row'] is not None

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style'):
            self.skip += 1
            return
        if tag == 'a':
            self.a = [dict(attrs).get('href'), []]
        elif tag == 'img' and self.a is not None:
            d = dict(attrs)
            self.a[1].append(' %s %s ' % (d.get('alt') or '', d.get('title') or ''))
        elif tag == 'table':
            self._flush()
            self.tables.append({'row': None})
        elif tag == 'tr':
            self._flush()
            if not self.tables:
                self.tables.append({'row': None})
            if self.tables[-1]['row'] is not None:
                self._emit(self.tables[-1])
            self.tables[-1]['row'] = ['']
        elif tag in ('td', 'th'):
            if self._in_row():
                self.tables[-1]['row'].append('')
        elif tag == 'pre':
            self._flush()
            self.pre += 1
        elif tag in self.BLOCK:
            self._text('\n')
        if tag in self.HEAD:
            self.head = []

    def handle_endtag(self, tag):
        if tag in ('script', 'style'):
            self.skip = max(0, self.skip - 1)
        elif tag == 'a' and self.a is not None:
            href, parts = self.a
            self.a = None
            if href:
                self.links.append((href, ' '.join(''.join(parts).split())))
        elif tag == 'table':
            if self.tables:
                t = self.tables.pop()
                if t['row'] is not None:
                    self._emit(t)
        elif tag == 'tr':
            if self._in_row():
                self._emit(self.tables[-1])
        elif tag == 'pre':
            self.pre = max(0, self.pre - 1)
            self._flush()
        elif tag in self.BLOCK:
            self._text('\n')
        if tag in self.HEAD and self.head is not None:
            h = ' '.join(''.join(self.head).split())
            if h:
                self.heads.append(h)
            self.head = None

    def _text(self, s):
        if self._in_row():
            self.tables[-1]['row'][-1] += ' ' if s == '\n' else s
        else:
            self.buf.append(s)

    def handle_data(self, data):
        if self.skip:
            return
        if self.head is not None:
            self.head.append(data)
        if self.a is not None:
            self.a[1].append(data)
        self._text(data if self.pre else re.sub(r'\s+', ' ', data))

    def done(self):
        while self.tables:
            t = self.tables.pop()
            if t['row'] is not None:
                self._emit(t)
        self._flush()
        return self


def html_rows(text):
    p = _Rows()
    try:
        p.feed(text)
        p.close()
    except Exception:           # кривая разметка — берём то, что успели разобрать
        pass
    return p.done()


def pdf_rows(data, pages=12):
    """Строки первых страниц PDF: pypdf -> pdfminer -> pdftotext; None — прочитать нечем."""
    try:
        import pypdf
        import logging
        logging.getLogger('pypdf').setLevel(logging.ERROR)
        reader = pypdf.PdfReader(io.BytesIO(data), strict=False)
        out = []
        for i, page in enumerate(reader.pages):
            if i >= pages:
                break
            out += (page.extract_text() or '').splitlines()
        return out
    except ImportError:
        pass
    except Exception:
        return []
    try:
        from pdfminer.high_level import extract_text
        return (extract_text(io.BytesIO(data), maxpages=pages) or '').splitlines()
    except ImportError:
        pass
    except Exception:
        return []
    exe = shutil.which('pdftotext')
    if exe:
        try:
            r = subprocess.run([exe, '-layout', '-l', str(pages), '-', '-'], input=data,
                               capture_output=True, timeout=120)
            return r.stdout.decode('utf-8', 'replace').splitlines()
        except Exception:
            return []
    MISSING_TOOLS.add('PDF: pip install pypdf')
    return None


def _cell(v):
    if v is None:
        return ''
    if isinstance(v, dt.datetime):
        return v.strftime('%d.%m.%Y %H:%M:%S') if v.year > 1900 else v.strftime('%H:%M:%S')
    if isinstance(v, dt.time):
        return v.strftime('%H:%M:%S')
    if isinstance(v, dt.timedelta):
        s = int(v.total_seconds())
        return '%d:%02d:%02d' % (s // 3600, s % 3600 // 60, s % 60)
    if isinstance(v, dt.date):
        return v.strftime('%d.%m.%Y')
    if isinstance(v, float) and v == int(v):
        return str(int(v))
    return str(v)


def xlsx_rows(data, limit=4000):
    try:
        import openpyxl
    except ImportError:
        MISSING_TOOLS.add('xlsx: pip install openpyxl')
        return None
    out = []
    try:
        wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        for ws in wb.worksheets[:6]:
            for row in ws.iter_rows(values_only=True):
                out.append(' \t '.join(_cell(v) for v in row))
                if len(out) >= limit:
                    return out
    except Exception:
        pass
    return out


def xls_rows(data, limit=4000):
    try:
        import xlrd
    except ImportError:
        MISSING_TOOLS.add('xls: pip install xlrd')
        return None
    out = []
    try:
        wb = xlrd.open_workbook(file_contents=data)
        for sh in wb.sheets()[:6]:
            for i in range(min(sh.nrows, limit)):
                cells = []
                for c in sh.row(i):
                    if c.ctype == xlrd.XL_CELL_DATE:
                        try:
                            y, mo, d, h, mi, s = xlrd.xldate_as_tuple(c.value, wb.datemode)
                            cells.append('%d:%02d:%02d' % (h, mi, s) if not y else
                                         '%02d.%02d.%04d %d:%02d:%02d' % (d, mo, y, h, mi, s))
                        except Exception:
                            cells.append(str(c.value))
                    else:
                        cells.append(_cell(c.value))
                out.append(' \t '.join(cells))
                if len(out) >= limit:
                    return out
    except Exception:
        pass
    return out


def docx_rows(data):
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            xml = z.read('word/document.xml').decode('utf-8', 'replace')
    except Exception:
        return []
    out = []
    for tr in re.split(r'</w:tr>|</w:p>(?![^<]*(?:<(?!w:tr\b)[^<]*)*</w:tc>)', xml):
        text = ' '.join(html.unescape(x) for x in re.findall(r'<w:t(?:\s[^>]*)?>([^<]*)</w:t>', tr))
        if text.strip():
            out.append(text)
    return out


def zip_members(data):
    """[(имя, байты)] файлов zip (русские имена в cp866 — как пишет Windows)."""
    out = []
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for info in z.infolist():
                if info.is_dir() or info.file_size > MAX_SIZE or '__MACOSX' in info.filename:
                    continue
                name = info.filename
                if not info.flag_bits & 0x800:
                    try:
                        name = name.encode('cp437').decode('cp866')
                    except (UnicodeEncodeError, UnicodeDecodeError):
                        pass
                try:
                    out.append((name, z.read(info)))
                except Exception:
                    continue
    except Exception:
        return None
    return out


def rar_members(data, kind):
    """[(имя, байты)] из rar/7z: rarfile -> unrar / 7z; None — распаковать нечем."""
    if kind == 'rar':
        try:
            import rarfile
            with rarfile.RarFile(io.BytesIO(data)) as z:
                return [(i.filename, z.read(i)) for i in z.infolist()
                        if not i.isdir() and i.file_size <= MAX_SIZE]
        except ImportError:
            pass
        except Exception:
            pass
    tools = [x for x in (('unrar', ['x', '-y', '-inul']) if kind == 'rar' else None,
                         ('7z', ['x', '-y', '-bd']), ('7zz', ['x', '-y', '-bd']),
                         ('unar', ['-q', '-f'])) if x and shutil.which(x[0])]
    if not tools:
        MISSING_TOOLS.add('%s: pip install rarfile + программа unrar, либо 7z в PATH' % kind)
        return None
    tmp = tempfile.mkdtemp(prefix='sync_results_')
    try:
        src = os.path.join(tmp, 'archive.' + kind)
        with open(src, 'wb') as f:
            f.write(data)
        dst = os.path.join(tmp, 'out')
        os.mkdir(dst)
        for exe, args in tools:
            cmd = ([exe] + args + [src, dst + os.sep] if exe == 'unrar' else
                   [exe] + args + ['-o' + dst, src] if exe.startswith('7z') else
                   [exe] + args + ['-o', dst, src])
            try:
                subprocess.run(cmd, capture_output=True, timeout=300)
            except Exception:
                continue
            found = []
            for base, _, files in os.walk(dst):
                for fn in files:
                    p = os.path.join(base, fn)
                    if os.path.getsize(p) <= MAX_SIZE:
                        with open(p, 'rb') as f:
                            found.append((os.path.relpath(p, dst).replace(os.sep, '/'), f.read()))
            if found:
                return found
        return []
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ------------------------------------------------------------------- сплиты или результаты

TIME = re.compile(r'(?<![\d:.,])\d{1,3}:[0-5]\d(?::[0-5]\d)?(?![\d:])')
HEAD_SFR = re.compile(r'#\s*\d{1,2}\s*\(\s*\d{1,3}\s*\)')                    # «#1 (31)»
HEAD_WO = re.compile(r'(?<![\d:(#])\b\d{1,2} ?\(\s*\d{2,3}\s*\)')            # «1( 31)»
CELL_PLACE = re.compile(r'\d:[0-5]\d\s*\(\s*\d{1,3}\s*\)')                   # «1:35(  1)»
W_SPLIT = re.compile(r'сплит|split|промежуточн', re.I)
W_RES = re.compile(r'результат|протокол|итог|result|rezult|сумм[аы]\b|зач[её]т', re.I)
W_START = re.compile(r'стартов\w*\s+(?:протокол|список|списк)|протокол\w*\s+старта|start\s*-?\s*list|'
                     r'старт-?лист|список\s+участник|списки\s+участник', re.I)
READABLE = re.compile(r'протокол|результат|фамилия|команд|коллектив|групп|дистанц|соревнован|место|старт|'
                      r'финиш|судья|секретар|положени|бюллетен|участник|results?\b|name|club|place|class', re.I)
W_SUM = re.compile(r'сумм|многодневн|общий\s+зач[её]т|эстафет|relay|overall|total', re.I)
D_RANGE = re.compile(r'(?<![\d.])(\d{1,2})\s*[-–—]\s*(\d{1,2})\.(\d{1,2})\.(\d{4}|\d{2})(?!\d|\.\d)')
D_NUM = re.compile(r'(?<![\d.])(\d{1,2})\.(\d{1,2})\.(\d{4}|\d{2})(?!\d|\.\d)')
D_ISO = re.compile(r'(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)')
_MON = (r'(январ|феврал|март|апрел|ма[йя]|июн|июл|август|сентябр|октябр|ноябр|декабр|'
        r'jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-zа-яё]*')
D_TXT = re.compile(r'(?<!\d)(\d{1,2})(?:\s*[-–—]\s*(\d{1,2}))?\s+' + _MON + r'\.?,?\s+(\d{4})', re.I)
D_TXT_EN = re.compile(_MON + r'\.?\s+(\d{1,2})(?:\s*[-–—]\s*(\d{1,2}))?,?\s+(\d{4})', re.I)


def _date(y, m, d):
    y = int(y)
    if y < 100:
        y += 2000 if y <= (dt.date.today().year + 1) % 100 else 1900
    try:
        return dt.date(y, int(m), int(d))
    except ValueError:
        return None


def text_dates(text):
    """Даты из заголовка протокола -> отсортированный список ISO-строк."""
    out = set()
    for a, b, m, y in D_RANGE.findall(text):
        out.update((_date(y, m, a), _date(y, m, b)))
    for d, m, y in D_NUM.findall(text):
        out.add(_date(y, m, d))
    for y, m, d in D_ISO.findall(text):
        out.add(_date(y, m, d))
    for a, b, mon, y in D_TXT.findall(text):
        mo = SC.month(mon)
        if mo:
            out.update((_date(y, mo, a), _date(y, mo, b) if b else None))
    for mon, a, b, y in D_TXT_EN.findall(text):
        mo = SC.month(mon)
        if mo:
            out.update((_date(y, mo, a), _date(y, mo, b) if b else None))
    today = dt.date.today()
    return sorted(d.isoformat() for d in out if d and dt.date(1950, 1, 1) <= d <= today)


def verdict(kind, fmt, conf, why, **kw):
    v = dict(kind=kind, fmt=fmt, conf=conf, why=why, title='', dates=[], n=0, members=[])
    v.update(kw)
    return v


def secs(t):
    p = [int(x) for x in t.split(':')]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]


def legs_add_up(row):
    """Строка — сплиты: времена по КП складываются в результат (перегоны) или растут к нему
    (нарастающим итогом). Результат — последнее время строки; недостающий перегон «последний КП —
    финиш» допускается (до 10%% результата). Нужно хотя бы два перегона."""
    ts = [secs(x) for x in TIME.findall(row)]
    if len(ts) < 3:
        return False
    *legs, res = ts
    if res <= 0 or any(x <= 0 for x in legs):
        return False
    total = sum(legs)
    if total <= res and res - total <= max(0.1 * res, 5):
        return True
    return all(a < b for a, b in zip(legs, legs[1:])) and legs[-1] <= res and res - legs[-1] <= max(0.1 * res, 5)


LABEL_DATE = re.compile(r'(?<![\d.])(\d{1,2})\.(\d{1,2})(?:\.(\d{4}|\d{2}))?\.?(?!\d)')
DAYS_HEAD = re.compile(r'(?:\d\s*[-‑]?\s*(?:й\s*)?(?:день|этап|day|stage)\b.*){2,}', re.I | re.S)


PERSON_ROW = re.compile(r'\s*\d{1,4}\s+\D')       # «1 Иванова Евгения … 19.12.1996 МС 0:27:58 1»


def head_dates(heads, rows, first):
    """Даты события из заголовка протокола. В строках участников бывают даты рождения («1 Иванова
    Евгения … 19.12.1996 МС 0:27:58 1»), их не берём: строки с временами ниже первой строки
    участника и строки «номер, фамилия, дата». Шапку ищем в первых 80 строках: из PDF она иногда
    приходит не первой, а после таблицы. Если дат всё равно много или они разбросаны по годам —
    это даты рождения (участники без номера и времени): дату события по ним не узнать, даты нет."""
    top = [r for i, r in enumerate(rows[:80]) if r.strip()
           and (not TIME.search(r) or i < first < len(rows))
           and not (PERSON_ROW.match(r) and D_NUM.search(r))]
    days = text_dates((' '.join(heads[:6]) + ' ' + ' '.join(top))[:4000])
    if len(days) > 4 or (days and (dt.date.fromisoformat(days[-1]) - dt.date.fromisoformat(days[0])).days > 60):
        return []       # много дат или разброс по годам — это список участников, а не шапка
    return days


def judge_rows(rows, heads, fmt):
    """Сплиты или результаты — по строкам протокола."""
    counts = [len(TIME.findall(r)) for r in rows]
    data = [c for c in counts if c]
    n = len(data)
    first = next((i for i, r in enumerate(rows) if counts[i] and re.match(r'\s*\d+[\s.|]', r)), len(rows))
    lead = [r for r in rows if r.strip()][:8]     # заголовок: из PDF он иногда приходит не первым
    top = ' '.join(heads[:6]) + ' ' + ' '.join(rows[:min(max(first, 3), 25)]) + ' ' + ' '.join(lead)
    top = top[:4000]
    title = max(heads[:3], key=len) if heads else next((r.strip() for r in rows if r.strip()), '')
    title = ' '.join(title.replace('\t', ' ').split())[:160]
    body = '\n'.join(rows)
    m_head = len(HEAD_SFR.findall(body)) + len(HEAD_WO.findall(body))
    m_cell = len(CELL_PLACE.findall(body))
    words = bool(W_SPLIT.search(top))
    kw = dict(title=title, dates=head_dates(heads, rows, first), n=n)
    if W_START.search(top) and not re.search(r'результат|result', top, re.I):
        return verdict('other', fmt, 'high', 'стартовый протокол или список участников', **kw)
    if n < 3:
        if fmt in ('pdf', 'doc', 'docx', 'rtf', 'xls', 'xlsx') and not READABLE.search(body):
            # в PDF бывает текстовый слой со шрифтом без кодировки: буквы и цифры подменены,
            # читается только глазами — вид такого файла по содержимому не определить
            return verdict('unknown', fmt, 'low', 'текст не читается (шрифт без кодировки или скан)', **kw)
        return verdict('other', fmt, 'medium', 'строк с временами: %d — на протокол не похоже' % n, **kw)
    med = statistics.median(data)
    hi = sum(1 for c in data if c >= 5) / n
    stat = 'строк %d, времён в строке (медиана) %g, строк с 5+ временами %d%%, колонок КП %d, ' \
           'ячеек «время(место)» %d' % (n, med, round(hi * 100), m_head, m_cell)
    kw['why'] = stat
    strong = m_head >= 4 or (m_cell >= 12 and m_cell / n >= 4)
    if strong and (hi >= 0.3 or med >= 3):
        return verdict('split', fmt, 'high', **kw)
    # времена по КП складываются в результат — сплиты, даже без колонок КП в шапке (простой текст
    # 2000-х: «8:52 5:32 3:33 6:26 2:22 27:00»), и для коротких дистанций с 2–3 КП. Не для сумм
    # многодневок и эстафет: там этапы тоже складываются в итог
    adds = sum(1 for r in rows if legs_add_up(r))
    multi = sum(1 for c in data if c >= 3)
    # и не для колонки «Штраф»: «Время Штраф Результат» — время + штраф = результат (Сосновый Бор 2026)
    if multi and adds >= max(3, 0.5 * multi) and not (W_SUM.search(top) or DAYS_HEAD.search(top)
                                                      or re.search(r'штраф', top, re.I)):
        kw['why'] = stat + '; в %d строках из %d времена по КП складываются в результат' % (adds, multi)
        return verdict('split', fmt, 'high', **kw)
    if hi >= 0.5 and med >= 5:
        if words:
            return verdict('split', fmt, 'high', **kw)
        if W_SUM.search(top):
            kw['why'] = stat + '; в заголовке сумма/эстафета — скорее результаты'
            return verdict('res', fmt, 'low', **kw)
        return verdict('split', fmt, 'medium', **kw)
    if words and hi >= 0.3:
        return verdict('split', fmt, 'medium', **kw)
    if hi <= 0.15 and med < 5:
        if words or strong:
            kw['why'] = stat + '; в заголовке сплиты, но в строках одно время'
            return verdict('res', fmt, 'low', **kw)
        return verdict('res', fmt, 'high' if med <= 3 else 'medium', **kw)
    kw['why'] = stat + '; смешанная картина'
    return verdict('res', fmt, 'low', **kw)


SFR_DB = re.compile(r'\b(?:const|var|let)\s+db\s*=\s*"((?:[^"\\]|\\.)*)"')
SFR_NAME = re.compile(r'\b(?:const|var|let)\s+eventName\s*=\s*"((?:[^"\\]|\\.)*)"')


def _js_str(s):
    try:
        return json.loads('"%s"' % s)
    except ValueError:
        return s.replace('\\"', '"')


def sfr_db(text):
    """SFR event centre (2026-): таблицы рисует JavaScript из строки db — «группа|||…»: группы через
    «|||», строки через «||», ячейки через «|». Разбираем её в строки и судим как обычный протокол."""
    if not (re.search(r'SFR event centre|sportsystem\.ru', text, re.I) or re.search(r"\bdb\.split\(\s*['\"]\|\|\|", text)):
        return None                         # подписи SFR бывает нет — тогда узнаём по разбору db.split('|||')
    m = SFR_DB.search(text)
    if not m:
        return None
    db = _js_str(m.group(1))
    heads, rows = [], []
    nm = SFR_NAME.search(text)
    if nm:
        heads.append(' '.join(html.unescape(_js_str(nm.group(1))).split()))
    for g in db.split('|||'):
        parts = [x for x in g.split('||') if x.strip()]
        if not parts:
            continue
        rows.append(parts[0].split('|')[0])                       # название группы
        for r in parts[1:]:
            cells = [' '.join(html.unescape(re.sub(r'<br\s*/?>|<[^>]+>', ' ', c)).split()) for c in r.split('|')]
            rows.append(' \t '.join(cells))
    if not rows:
        return None
    return judge_rows(rows, heads, 'sfr-js')


SPORTORG_PACKED = re.compile(r'\bvar\s+race\s*=\s*["\']([A-Za-z0-9+/=\s]{100,})["\']')


def sportorg_packed(text):
    """SportOrg (2026-): данные забега сжаты — var race = "H4sI…" (gzip + base64), страница
    распаковывает их в браузере. Распаковываем сами и считаем участников и отсечки."""
    m = SPORTORG_PACKED.search(text)
    if not m or not re.search(r'sportorg', text, re.I):
        return None
    try:
        import base64
        import gzip
        race = json.loads(gzip.decompress(base64.b64decode(re.sub(r'\s', '', m.group(1)))).decode('utf-8'))
        results = race.get('results') or []
        info = race.get('data') or {}
    except Exception:
        return verdict('unknown', 'sportorg-html', 'low', 'SportOrg: сжатые данные не распакованы')
    n = len(results)
    if not n:                                # стартовый протокол (Start List): участники есть, результатов нет
        return verdict('other', 'sportorg-html', 'high', 'SportOrg (сжатый): стартовый протокол, результатов нет',
                       title=' '.join(str(info.get('title') or '').split())[:160])
    sp = sum(1 for r in results if isinstance(r, dict) and r.get('splits'))
    toggle = 's_splits=1' in text            # шаблон «результаты»: сплиты — по галочке или ?s_splits=1
    kind = ('mixed' if toggle else 'split') if sp else 'res'
    why = ('SportOrg (сжатый): результатов %d, с отсечками %d' % (n, sp) +
           ('; по умолчанию — результаты, сплиты — по адресу с ?s_splits=1' if toggle and sp else ''))
    title = ' '.join(str(info.get('title') or '').split())[:160]
    return verdict(kind, 'sportorg-html', 'high' if n else 'low', why, n=n, title=title,
                   dates=text_dates(str(info.get('start_datetime') or '')))


def analyse(data, name='', charset='', depth=0):
    """Вид файла по содержимому. members — протоколы архива: [(имя, байты, вердикт)]."""
    if not data:
        return verdict('dead', '', 'high', 'пустой файл')
    kind = sniff(data)
    ext = posixpath.splitext(name)[1].lstrip('.').lower()
    if kind == 'image':
        return verdict('unknown', 'image', 'low', 'изображение (скан протокола?)')
    if kind == 'pdf':
        rows = pdf_rows(data)
        if rows is None:
            return verdict('unknown', 'pdf', 'low', 'нечем прочитать PDF')
        if sum(len(r.strip()) for r in rows) < 200:
            return verdict('unknown', 'pdf', 'low', 'PDF без текстового слоя (скан)')
        return judge_rows(rows, [], 'pdf')
    if kind == 'xlsx':
        rows = xlsx_rows(data)
        return (verdict('unknown', 'xlsx', 'low', 'нечем прочитать xlsx') if rows is None
                else judge_rows(rows, [], 'xlsx'))
    if kind == 'docx':
        return judge_rows(docx_rows(data), [], 'docx')
    if kind == 'ole':
        if ext == 'doc':
            return verdict('unknown', 'doc', 'low', 'формат .doc не читается')
        rows = xls_rows(data)
        if rows is None:
            return verdict('unknown', 'xls', 'low', 'нечем прочитать xls')
        if not rows:
            return verdict('unknown', 'xls' if ext != 'doc' else 'doc', 'low', 'файл не прочитан как xls')
        return judge_rows(rows, [], 'xls')
    if kind == 'rtf':
        text = re.sub(r"\\'[0-9a-f]{2}|\\[a-z]+-?\d* ?|[{}]", ' ', data.decode('latin-1'))
        return judge_rows(text.splitlines(), [], 'rtf')
    if kind in ('zip', 'rar', '7z'):
        if depth:
            return verdict('unknown', kind, 'low', 'архив в архиве')
        members = zip_members(data) if kind == 'zip' else rar_members(data, kind)
        if members is None:
            return verdict('unknown', kind, 'low', 'архив не распакован')
        found = []
        for mname, mdata in members:
            mext = posixpath.splitext(mname)[1].lstrip('.').lower()
            if mext not in PROTO_EXT or mext in ('zip', 'rar', '7z'):
                continue
            v = analyse(mdata, mname, depth=1)
            if v['kind'] in ('res', 'split'):
                found.append((mname, mdata, v))
        kinds = {v['kind'] for _, _, v in found}
        if not kinds:
            return verdict('other', kind, 'medium', 'в архиве (%d файлов) нет протоколов' % len(members))
        agg = 'mixed' if len(kinds) == 2 else kinds.pop()
        conf = min((v['conf'] for _, _, v in found), key=['low', 'medium', 'high'].index)
        dates = sorted({d for _, _, v in found for d in v['dates']})
        return verdict(agg, kind, conf, 'в архиве: ' + ', '.join(
            '%s — %s' % (posixpath.basename(m), KIND_RU[v['kind']]) for m, _, v in found[:8]),
            members=found, dates=dates, n=sum(v['n'] for _, _, v in found),
            title=found[0][2]['title'])
    text = decode(data, charset)
    if kind == 'xml':
        if re.search(r'<ResultList\b', text):
            n = len(re.findall(r'<PersonResult\b', text))
            sp = len(re.findall(r'<SplitTime\b', text))
            return verdict('split' if sp else 'res', 'iof-xml', 'high',
                           'IOF XML: участников %d, отсечек %d' % (n, sp), n=n,
                           dates=text_dates(' '.join(re.findall(r'<Date>([^<]+)</Date>', text)[:3])))
        return verdict('other', 'xml', 'medium', 'XML, но не список результатов IOF')
    if kind == 'html':
        own = rk_verdict(text) or ot_verdict(text)
        if own:
            return own
        packed = sportorg_packed(text)
        if packed:
            return packed
        if re.search(r'\bvar\s+race\s*=\s*\{', text) and re.search(r'sportorg|"persons"\s*:', text, re.I):
            sp = len(re.findall(r'"splits"\s*:\s*\[\s*\{', text))
            n = len(re.findall(r'"bib"\s*:', text))
            tm = re.search(r'<title>(.*?)</title>', text, re.S | re.I)
            if re.search(r'"results"\s*:\s*\[\s*\]', text) and not re.search(r'"results"\s*:\s*\[\s*\{', text):
                # стартовый протокол (Start List, напр. reskeep id=892): участники есть, результатов нет
                return verdict('other', 'sportorg-html', 'high', 'SportOrg: стартовый протокол, результатов нет',
                               n=n, title=' '.join(html.unescape(tm.group(1)).split())[:160] if tm else '')
            toggle = 's_splits=1' in text            # шаблон «результаты»: сплиты — по галочке или ?s_splits=1
            kind = ('mixed' if toggle else 'split') if sp else 'res'
            why = ('SportOrg: участников с отсечками %d' % sp +
                   ('; по умолчанию — результаты, сплиты — по адресу с ?s_splits=1' if toggle and sp else ''))
            return verdict(kind, 'sportorg-html', 'high', why, n=n,
                           title=' '.join(html.unescape(tm.group(1)).split())[:160] if tm else '',
                           dates=text_dates(' '.join(re.findall(r'"start_datetime"\s*:\s*"([^"]+)"', text)[:1])))
        sfr = sfr_db(text)
        if sfr:
            return sfr
        p = html_rows(text)
        fmt = ('sfr-html' if re.search(r'SFR event centre|sportsystem\.ru', text[:6000], re.I) else
               'winorient-html' if re.search(r'WinOrient', text[:6000], re.I) else
               'excel-html' if re.search(r'Excel\.Sheet|schemas-microsoft-com:office:excel', text[:3000]) else
               'html')
        return judge_rows(p.rows, p.heads, fmt)
    return judge_rows(text.splitlines(), [], ext if ext in ('csv', 'txt') else 'text')


# ------------------------------------------------------------------- ссылки на страницах

L_SKIP = re.compile(r'стартов|start\s*-?\s*list|старт-?лист|видео|video|заявк|бюллет|положени|онлайн|'
                    r'on-?line|\blive\b|\bкарт|схем|суд[еь]й|справк|техническ|информац|фото|'
                    r'трансляц|\bgps\b|регистрац|участник|мандат|добраться|форум|условия', re.I)
H_SPLIT = re.compile(r'(?:^|[^a-z])(?:splits?|spl|splity?)(?=[^a-z]|$)', re.I)
H_RES = re.compile(r'(?:^|[^a-z])(?:res|rez|results?|rezult\w*|resof|ofres|sum|itog\w*|prot\w*|'
                   r'final\w*)(?=[^a-z]|$)', re.I)
H_SKIP = re.compile(r'start|info|bul|byl|map|judges|regions|polo[zg]|video|entry|zayav', re.I)


KEY_TAIL = re.compile(r'(?:[_\-.\s]*(?:splits?|spl|res|rez|results?|itog|prot)|(?<=[\d_\-.])[rs])?[_\-.\s]*$', re.I)


def pair_key(url):
    """Ключ «пары» файлов одного старта: каталог + имя без хвоста split/spl/res/r/s и расширения.
    nano_podkust_2025_5_.htm и nano_podkust_2025_5_spl.htm, BA25_r.htm и BA25_s.htm, vmb25r.htm и
    vmb25s.htm дают один ключ."""
    if is_local(url):
        return None
    p = urllib.parse.urlsplit(url)
    path = urllib.parse.unquote(p.path)
    d, name = posixpath.split(path)
    stem = KEY_TAIL.sub('', posixpath.splitext(name)[0]).lower()
    if len(stem) < 3:
        return None
    return host_of(url) + d.lower() + '/' + stem + ('?' + p.query if p.query else '')


ORGEO_ID = re.compile(r'orgeo\.ru/(?:event/(?:view/)?|live/#/|online/finish/|event/export\?event_id=)(\d+)', re.I)
ORGEO_EVENT = 'https://orgeo.ru/event/%s'
ORGEO_LIVE_LINK = re.compile(r'/live/#/[\w-]+', re.I)     # вкладка «Live» на странице события
# номер самого события на его странице: «Заявиться», «Участники», логотип события (как в sync_calendar.py);
# на странице бывают ссылки и на другие события, поэтому «самый частый номер» — только запасной вариант
ORGEO_OWN_ID = re.compile(r'/claim/create/event_id/(\d+)|/event/participants/(\d+)|files/event/logo/(\d+)_', re.I)
ORGEO_ID_VERSION = 2            # страницы, где номер узнан прежним способом, перечитываются один раз
ORGEO_PAGE_ID = re.compile(r'(?:live/#/|event_id=|event/(?:info|participants|registration|startlist|results|'
                           r'distances|protocols)/)(\d+)', re.I)


def orgeo_refs(url):
    """События orgeo в ссылке: номер или псевдоним («41230», «blacksea2025») — с любой вкладки страницы
    события (event/41230, event/info/41230, event/participants/41230, live/#/41230/2, export?event_id=…)."""
    out = [m for m in ORGEO_ID.findall(url or '')]
    ref = SC.orgeo_ref(url or '')
    if ref:
        out.append(ref)
    return list(dict.fromkeys(out))
ORGEO_ONLINE = 'https://orgeo.ru/online/finish/%d?s=%d&d=top_mans&api=json'
ORGEO_EXCEL = 'https://orgeo.ru/event/export?event_id=%d&sub_id=%d&format=excel_finish'
# Полный протокол дня: ответ top_mans («лучшие», не больше 16 в группе) даёт только список групп,
# а все участники со сплитами приходят по запросу групп списком (как во вкладке Live при входе в группу):
# d=<группа>&dist_names=["Г1","Г2",…] -> "finish": [все участники этих групп], "dist": "<группа из d>".
ORGEO_FULL = 'https://orgeo.ru/online/finish/%d?s=%d&d=%s&dist_names=%s&api=json'
# одна группа, как её запрашивает страница Live: так отдаются и эстафеты, у которых top_mans и
# запрос нескольких групп отвечают ошибкой 500 (событие 20753, день 1); группы — из CSV-выгрузки дня
ORGEO_GROUP = 'https://orgeo.ru/online/finish/%d?s=%d&d=%s&dist_names=%%5B%%5D&api=json'
ORGEO_XLS_VERSION = 2           # выгрузки, отброшенные прежде как «не Excel» (CSV), перекачиваются один раз
ORGEO_FULL_QUERY = 3000         # длина закодированного списка групп в одном запросе; больше — несколько запросов
ORGEO_MAX_DAYS = 10             # без программы события — дни подряд до первого пустого, не больше
ORGEO_LEAD_EMPTY = 2            # сколько пустых дней в начале пробовать: без программы — дни 1 и 2; если все дни
                                # программы пустые — ещё один сверх неё (у 33534 день 1 пустой, протокол — в дне 2,
                                # хотя на странице события второго дня не видно)
ORGEO_DAY = re.compile(r'(\d{2})\.(\d{2})\.(\d{4})\s*\(\s*[А-Яа-яЁё]{2}\s*\)\s*(?:\d{1,2}:\d{2})?\s*[-–—]\s*(.+)')


def orgeo_program(text):
    """Программа события orgeo: [{date, title}] по порядку дней («03.07.2025 (Чт) 10:00 - Кросс-Выбор»)."""
    rows = html_rows(text).rows
    start = next((i for i, x in enumerate(rows) if re.search(r'Программа', x)), 0)
    out = []
    for x in rows[start:]:
        m = ORGEO_DAY.search(x)
        if m:
            d = _date(m.group(3), m.group(2), m.group(1))
            if d:
                out.append(dict(date=d.isoformat(), title=' '.join(m.group(4).split())[:120]))
    return out


def orgeo_parse(data):
    """JSON трансляции orgeo -> {entries, finished, with_splits, relay, updated} или None."""
    try:
        obj = json.loads(decode(data))
    except ValueError:
        return None
    if not isinstance(obj, dict) or 'finish' not in obj:
        return None
    fin = obj.get('finish') or []
    people = [p for g in (fin.values() if isinstance(fin, dict) else [fin]) for p in (g or [])
              if isinstance(p, dict)]
    done = [p for p in people if p.get('finish') and str(p.get('otm') or '0') == '0']
    days = {}
    for p in done:
        d = str(p.get('udate') or '')[:10]
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', d):
            days[d] = days.get(d, 0) + 1
    return dict(entries=len(people), finished=len(done), with_splits=sum(1 for p in done if p.get('spl')),
                relay=bool(obj.get('is_relay')), updated=sorted(days, key=lambda x: -days[x]))


def orgeo_dists(data):
    """Группы в JSON трансляции orgeo (ключи «finish» у top_mans, иначе поле dist участников) по порядку."""
    try:
        obj = json.loads(decode(data))
    except ValueError:
        return []
    fin = obj.get('finish') if isinstance(obj, dict) else None
    if isinstance(fin, dict):
        return [str(k) for k in fin]
    if isinstance(fin, list):
        return list(dict.fromkeys(str(p.get('dist')) for p in fin if isinstance(p, dict) and p.get('dist')))
    return []


def orgeo_is_top(data):
    """JSON трансляции orgeo — «лучшие» (d=top_mans, не больше 16 в группе), а не полный протокол."""
    try:
        obj = json.loads(decode(data))
    except ValueError:
        return False
    return isinstance(obj, dict) and obj.get('dist') == 'top_mans'


def orgeo_full_urls(n, s, dists):
    """Адреса полного протокола дня: группы списком в dist_names, длинный список — частями."""
    q = lambda x: urllib.parse.quote(x, safe='')
    parts, cur = [], []
    for d in dists:
        if cur and len(q(json.dumps(cur + [d], ensure_ascii=False, separators=(",", ":")))) > ORGEO_FULL_QUERY:
            parts.append(cur)
            cur = []
        cur.append(d)
    if cur:
        parts.append(cur)
    return [ORGEO_FULL % (n, s, q(p[0]), q(json.dumps(p, ensure_ascii=False, separators=(",", ":")))) for p in parts]


def orgeo_csv(data):
    """Выгрузка orgeo в CSV: строки с «;», в шапке таблицы «Группа» и «Результат»."""
    text = decode(data[:20000])
    rows = [x for x in text.splitlines()[:40] if x.count(';') >= 5]
    return len(rows) >= 2 and any(re.search(r'Групп', x) and re.search(r'Результат', x) for x in rows)


def orgeo_csv_groups(data):
    """Группы из CSV-выгрузки orgeo (колонка «Группа») по порядку."""
    lines = decode(data).splitlines()
    out, col = [], None
    for ln in lines:
        cells = [c.strip() for c in ln.split(';')]
        if col is None:
            col = next((i for i, c in enumerate(cells) if c.lower() == 'группа'), None)
            continue
        if col < len(cells) and cells[col] and cells[col] not in out:
            out.append(cells[col])
    return out


def url_years(url):
    """Годы в адресе: «/2025/», «swamp2025», «x-2025.htm» (но не даты вроде 20250816)."""
    p = urllib.parse.urlsplit(url)
    text = urllib.parse.unquote(p.path + ('?' + p.query if p.query else ''))
    return {int(y) for y in re.findall(r'(?<!\d)((?:19[5-9]|20[0-4])\d)(?!\d)', text)}


def says_split(label, url):
    """Ссылка сама называет файл сплитами: в подписи («Сплиты», «split», «промежуточные времена»)
    или в имени файла («250118_split.htm», «сплиты_2день.pdf»)."""
    stem = posixpath.splitext(posixpath.basename(urllib.parse.unquote(urllib.parse.urlsplit(url).path)))[0]
    # «видеосплиты», «видео-сплиты», «видео сплиты», «video splits» — это видео с дистанции, не сплиты
    label = re.sub(r'видео\s*[-‑–—]?\s*сплит\w*|video\s*[-‑–—]?\s*splits?', ' ', label or '', flags=re.I)
    return bool(W_SPLIT.search(label) or H_SPLIT.search(stem) or re.search(r'сплит', stem, re.I))


def page_candidates(text, base):
    """Ссылки на результаты и сплиты со страницы: [dict(url, label, hint)] без повторов.
    hint — что это по подписи/имени: split | res."""
    p = html_rows(text)
    out, seen = [], set()
    for href, label in p.links:
        href = html.unescape(href or '').strip()
        if not href or href.startswith(('#', 'javascript:', 'mailto:', 'tel:')):
            continue
        url = urllib.parse.urljoin(base, href).split('#')[0] if '#/' not in href else \
            urllib.parse.urljoin(base, href)
        m = re.search(r'/(https?://.+)$', urllib.parse.urlsplit(url).path)    # о-сайт: «…/_races/X/https://vk.com/…»
        if m and host_of(url) != 'web.archive.org':
            url = m.group(1)
        if not re.match(r'https?://', url):
            continue
        name = posixpath.basename(urllib.parse.unquote(urllib.parse.urlsplit(url).path)).lower()
        stem = posixpath.splitext(name)[0]
        by_label = bool(W_SPLIT.search(label) or W_RES.search(label))
        by_name = bool(url_ext(url) and (H_SPLIT.search(stem) or H_RES.search(stem)) and not H_SKIP.search(stem))
        if L_SKIP.search(label) or not (by_label or by_name):
            continue
        if 'race.php' in url or 'archive.php' in url:
            continue
        hint = 'split' if says_split(label, url) else 'res'
        k = ukey(url)
        if k in seen:
            continue
        seen.add(k)
        out.append(dict(url=url.replace(' ', '%20'), label=label[:120], hint=hint))
    return out


# ------------------------------------------------------------------- хранилище

class Store:
    """external/results: файлы по адресам + index.json (опись и кэш)."""

    def __init__(self, root, rel):
        self.root, self.rel = root, rel.replace('\\', '/').strip('/')
        self.dir = os.path.join(root, *self.rel.split('/'))
        self.index = os.path.join(self.dir, 'index.json')
        self.files, self.pages = {}, {}
        self.dirty = 0
        if os.path.exists(self.index):
            try:
                with open(self.index, encoding='utf-8') as f:
                    d = json.load(f)
                self.files, self.pages = d.get('files', {}), d.get('pages', {})
            except (OSError, ValueError) as ex:
                sys.exit('Не читается %s: %s (исправьте или удалите файл)' % (self.index, ex))
        self.by_sha = {e['sha256']: e['path'] for e in self.files.values()
                       if e.get('sha256') and e.get('path')}
        self.owner = {}                     # путь -> адрес, для которого он заведён
        for k, e in sorted(self.files.items()):
            if e.get('path') and not e.get('shared'):
                self.owner.setdefault(e['path'].casefold(), k)

    def abs(self, rel):
        return os.path.join(self.dir, *rel.split('/'))

    def ref(self, rel):
        return './' + self.rel + '/' + rel

    def has(self, rel):
        return bool(rel) and os.path.isfile(self.abs(rel))

    def read(self, rel):
        with open(self.abs(rel), 'rb') as f:
            return f.read()

    def write(self, rel, data):
        path = self.abs(rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + '.part', 'wb') as f:
            f.write(data)
        os.replace(path + '.part', path)

    def place(self, key, url, data, ext):
        """Сохранить файл адреса; -> (путь в хранилище, sha256). Одинаковое содержимое — один файл."""
        sha = hashlib.sha256(data).hexdigest()
        old = self.files.get(key, {}).get('path')
        if sha in self.by_sha and self.has(self.by_sha[sha]):
            return self.by_sha[sha], sha
        rel = old if old and self.owner.get(old.casefold()) == key else local_rel(url, ext)
        if self.owner.get(rel.casefold(), key) != key:      # другой адрес уже занял этот путь
            stem, e = posixpath.splitext(rel)
            rel = stem + '~' + hashlib.sha1(key.encode('utf-8')).hexdigest()[:6] + e
        self.write(rel, data)
        self.owner[rel.casefold()] = key
        self.by_sha[sha] = rel
        return rel, sha

    def save(self, force=False):
        if not self.dirty and not force:
            return
        os.makedirs(self.dir, exist_ok=True)
        tmp = self.index + '.part'
        with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
            json.dump({'version': 1, 'updated': dt.date.today().isoformat(),
                       'files': self.files, 'pages': self.pages}, f,
                      ensure_ascii=False, indent=1, sort_keys=True)
        os.replace(tmp, self.index)
        self.dirty = 0


def days_since(iso):
    try:
        return (dt.date.today() - dt.date.fromisoformat(iso)).days
    except (TypeError, ValueError):
        return 10 ** 6


# ------------------------------------------------------------------- работа

class Report:
    def __init__(self):
        self.manual, self.dead, self.unknown, self.other = [], [], [], []
        self.dropped, self.blocked, self.errors, self.verdicts = [], [], [], []

    @staticmethod
    def add(lst, s):
        if s not in lst:
            lst.append(s)


class Job:
    def __init__(self, a, cal, store, net, scope, sources, overrides):
        self.a, self.cal, self.store, self.net = a, cal, store, net
        self.scope, self.sources, self.over = scope, sources, overrides
        self.rep = Report()
        self.today = dt.date.today()
        ids = set(a.id or [])
        self.recs = [r for r in cal.recs if self.in_scope(r, ids)]
        # будущие старты области: для них только проверяется, появилась ли на странице события
        # orgeo вкладка Live (поле orgeo_live), результаты не ищутся
        self.upcoming = [r for r in cal.recs if r.d0 and self.today < r.d0
                         and r.get('cancelled') is not True
                         and (r.id in ids if ids else self.scope.hits(r.d0, r.d1))]
        self.cands = {}          # id(запись) -> [(кандидат, поле, откуда, пометка)]
        self.fetched = set()
        self.moved = self.added = 0
        self.live_set = 0        # записей, где поставлен orgeo_live
        self.live_recs = []
        self.manual, self.records = {}, {}
        self.orgeo_by_id = {}
        self.covered = {}        # ukey(адрес) -> (ключ ручного файла в описи, вид из подпапки или None)
        self.labels = None       # ukey(адрес) -> подписи ссылки на прочитанных страницах
        self.reclassified = 0
        self.stage = 0
        found = bool({'osite', 'link', 'otime'} & set(sources))
        self.stages = 1 + (2 if found else 0) + (2 if found and a.hubs else 0) + (2 if 'orgeo' in sources else 0) \
            + (1 if 'otime' in sources else 0)

    def step(self, label, count, what='загрузить'):
        """Заголовок этапа в stderr: «Этап 2/3: страницы — загрузить 120»."""
        self.stage += 1
        print('Этап %d/%d: %s — %s' % (self.stage, self.stages, label,
                                        '%s %d' % (what, count) if count else 'загружать нечего'),
              file=sys.stderr, flush=True)
        return 'этап %d/%d, %s' % (self.stage, self.stages, label)

    def in_scope(self, r, ids):
        if ids:
            return r.id in ids
        if r.get('cancelled') is True:
            return False
        if not r.d0:                        # запись без даты (только year): лишь при --all
            return self.scope.kind == 'all'
        return r.d0 <= self.today and self.scope.hits(r.d0, r.d1)

    # --- существующие значения полей

    @staticmethod
    def urls(r, field):
        v = r.get(field)
        if isinstance(v, Links):
            return v.urls
        return [u for u in SC.aslist(v) if isinstance(u, str) and u.strip()]

    @staticmethod
    def entries(r, field):
        """Ссылки поля записи с комментариями (как в файле)."""
        f = r.by.get(field)
        return Links.parse(r.cf.text[f['vstart']:f['vend']]) if f else []

    @staticmethod
    def trailing(r, field):
        """Комментарий после значения-строки в той же строке («res: '…', // пояснение»), кроме «// !»."""
        f = r.by.get(field)
        if not f or not isinstance(r.v.get(field), str):
            return ''
        t = r.cf.text
        end = t.find('\n', f['vend'])
        m = re.match(r'\s*,?\s*(//(?!\s*!).*)', t[f['vend']:len(t) if end < 0 else end])
        return m.group(1).strip() if m else ''

    def rejected(self, r):
        """Закомментированные в записи ссылки res/split («// res: '…'» и строки-комментарии
        внутри массива) — заново не вписываются."""
        out = set()
        for k in (F_RES, F_SPLIT):
            for v in r.rejected.get(k, []):
                out.update(ukey(u) for u in SC.aslist(v) if isinstance(u, str))
            for e in self.entries(r, k):
                if e[0] == 'note':
                    out.update(ukey(u) for u in re.findall(r'[\'"]((?:https?://|\.{0,2}/)[^\'"]+)[\'"]', e[1]))
        return out

    # --- загрузка и классификация адресов

    def entry(self, url):
        return self.store.files.get(ukey(url))

    def need_file(self, url):
        if is_local(url) or host_in(url, SOCIAL) or ukey(url) in self.covered:
            return False
        k = ukey(url)
        if k in self.fetched:
            return False
        e = self.store.files.get(k)
        if e is None:
            return True
        if self.a.refresh:
            return True
        if SI_OL_RE.match(url):
            if e.get('si') != SI_VERSION:
                return True                              # раньше бралась одна страница (группа или «6 лидеров»)
            last = max(e.get('dates') or [''])
            if e.get('path') and last and days_since(last) <= FRESH_EVENT_DAYS and days_since(e.get('checked')) >= 1:
                return True                              # свежий старт: протокол ещё дополняется
            if not e.get('path') and e.get('kind') != 'dead' and days_since(e.get('checked')) >= 7:
                return True                              # результатов ещё не было (старт впереди)
        if RK_FILE_RE.match(url) and e.get('kind') in ('other', 'unknown'):
            if e.get('rk') != RK_VERSION:
                return True                              # раньше брался только загруженный файл (стартовый протокол)
            if days_since(e.get('checked')) >= RK_RECHECK_DAYS:
                return True                              # результаты в базе Reskeep появляются после старта
        if OT_RACE_RE.match(url) and e.get('kind') != 'dead' and not e.get('error'):
            if e.get('ot') != OT_VERSION:
                return True                              # раньше сохранялась одна страница (первая дистанция)
            last = max(e.get('dates') or [''])
            if e.get('path') and last and days_since(last) <= FRESH_EVENT_DAYS and days_since(e.get('checked')) >= 1:
                return True                              # свежий старт: таблица ещё дополняется
        if e.get('kind') == 'dead' or e.get('error'):
            if e.get('error_status', e.get('status')) not in (400, 401, 403, 404, 410):
                return True                              # сбой связи, а не «файла нет»
            return self.a.retry_errors or days_since(e.get('checked')) >= ERROR_TTL
        if e.get('path') and not self.store.has(e['path']):
            return True                                  # файл из хранилища пропал
        if (e.get('kind') == 'other' and not e.get('path') and (e.get('clf') or 0) < 8
                and not str(e.get('fmt', '')).endswith('html')):
            return True                                  # прежние правила не сохраняли такие файлы
        if e.get('kind') in ('other', 'online') and not e.get('path') and e.get('fmt') == 'sportorg-html' \
                and (e.get('clf') or 0) < 10:
            return True                                  # результаты SportOrg были приняты за стартовый протокол
        if (e.get('kind') == 'other' and not e.get('path') and (e.get('clf') or 0) < SFR_JS_CLF
                and str(e.get('fmt', '')).endswith('html')):
            return True                                  # новый формат SFR (таблица в JS) раньше не читался
        return False

    def fetch_files(self, urls, label):
        todo = [u for u in dict.fromkeys(urls) if self.need_file(u)]
        todo = list({ukey(u): u for u in todo}.values())
        if self.net.offline:
            todo = []
        label = self.step(label, len(todo))
        if not todo:
            return
        prog = OG.Progress(len(todo))
        done = 0

        def one(u):
            r = (si_event(self.net, u) if SI_OL_RE.match(u) else rk_event(self.net, u) if RK_FILE_RE.match(u)
                 else ot_event(self.net, u) if OT_RACE_RE.match(u) else self.net.get(u))
            if not r.ok:
                return u, r, None
            name = posixpath.basename(urllib.parse.urlsplit(r.final).path)
            try:
                return u, r, si_kind(u, r.data, analyse(r.data, name, r.charset))
            except Exception as ex:                      # сбой разбора не должен ронять прогон
                return u, r, verdict('unknown', '', 'low', 'сбой разбора: %s: %s' % (type(ex).__name__, ex))
        with cf.ThreadPoolExecutor(max(1, self.a.workers)) as pool:
            for i in range(0, len(todo), 48):
                for u, r, v in pool.map(one, todo[i:i + 48]):
                    self.keep(u, r, v)
                    done += 1
                    prog.update(done, label)
                self.store.save()

    def keep(self, url, r, v):
        """Результат загрузки -> запись индекса (и файл в хранилище)."""
        k = ukey(url)
        self.fetched.add(k)
        old = self.store.files.get(k, {})
        e = dict(url=url, checked=self.today.isoformat(), clf=CLF_VERSION)
        if SI_OL_RE.match(url):
            e['si'] = SI_VERSION
        if RK_FILE_RE.match(url):
            e['rk'] = RK_VERSION
        if OT_RACE_RE.match(url):
            e['ot'] = OT_VERSION
        if v is None:
            if old.get('path') and self.store.has(old['path']):
                # сбой связи или файл с сайта убрали: локальная копия и её вид остаются
                old.update(error=r.error or 'HTTP %s' % r.status, error_status=r.status, checked=e['checked'])
                self.store.files[k] = old
            else:
                e.update(kind='dead', why=r.error or 'HTTP %s' % r.status, status=r.status)
                self.store.files[k] = e
            self.store.dirty += 1
            return
        if url_ext(url) in BINARY_EXT and sniff(r.data) in ('html', 'text'):
            v = verdict('dead', '', 'high', 'вместо файла .%s сайт отдал html-страницу' % url_ext(url))
        if (v['kind'] == 'other' and host_in(url, ONLINE)) or (
                v['kind'] == 'other' and v['fmt'].endswith('html') and not url_ext(url)
                and len(re.findall(rb'<script\b', r.data)) >= 8 and v['n'] == 0):
            v = verdict('online', v['fmt'], 'medium', 'страница онлайн-сервиса: строк протокола в ней нет',
                        title=v['title'])
        e.update(kind=v['kind'], fmt=v['fmt'], conf=v['conf'], why=v['why'], title=v['title'],
                 dates=v['dates'], rows=v['n'], status=r.status, size=len(r.data))
        if r.final and ukey(r.final) != k:
            e['final'] = r.final
        if v['kind'] in ('res', 'split', 'mixed', 'unknown') or (v['kind'] == 'other' and sniff(r.data) != 'html'):
            ext = url_ext(url) or url_ext(r.final) or {'ole': 'xls', 'text': 'txt', 'image': 'img'}.get(
                sniff(r.data), sniff(r.data))
            rel, sha = self.store.place(k, strip_view(url), r.data, ext)
            if old.get('sha256') and old['sha256'] != sha:
                e['changed'] = self.today.isoformat()
            e.update(path=rel, sha256=sha)
            if self.store.owner.get(rel.casefold()) != k:
                e['shared'] = True                       # то же содержимое уже лежит по другому адресу
            members = []
            for mname, mdata, mv in v['members']:
                mrel = rel + '.unpacked/' + '/'.join(_seg(x) for x in mname.split('/') if x not in ('', '.', '..'))
                self.store.write(mrel, mdata)
                members.append(dict(name=mname, path=mrel, kind=mv['kind'], fmt=mv['fmt'], conf=mv['conf'],
                                    why=mv['why'], title=mv['title'], dates=mv['dates'], rows=mv['n']))
            if members:
                e['members'] = members
        else:
            e['sha256'] = hashlib.sha256(r.data).hexdigest()
        self.store.files[k] = e
        self.store.dirty += 1

    def reclassify(self):
        """Файлы хранилища, разобранные прежней версией правил, — пересмотреть без сети."""
        todo = [(k, e) for k, e in self.store.files.items()
                if e.get('path') and not k.startswith('manual:') and e.get('fmt') != 'orgeo-json'
                and self.store.has(e['path'])
                and (e.get('clf') != CLF_VERSION or str(e.get('why', '')).startswith('нечем'))]
        stamped = 0
        for k, e in todo:
            if not clf_affects(e) and not str(e.get('why', '')).startswith('нечем'):
                e['clf'] = CLF_VERSION      # формат файла смена правил не затронула
                stamped += 1
        if stamped:
            self.store.dirty += 1
        todo = [(k, e) for k, e in todo if e.get('clf') != CLF_VERSION or str(e.get('why', '')).startswith('нечем')]
        if not todo:
            return
        print('Пересмотр хранилища по новым правилам, без сети — файлов %d' % len(todo), file=sys.stderr, flush=True)
        prog = OG.Progress(len(todo))
        for n, (k, e) in enumerate(todo, 1):
            prog.update(n, 'пересмотр хранилища')
            if n % 200 == 0:
                self.store.save()
            before = (e.get('kind'), e.get('why'))
            data = self.store.read(e['path'])
            v = si_kind(e.get('url'), data, analyse(data, posixpath.basename(e['path'])))
            e.update(kind=v['kind'], fmt=v['fmt'], conf=v['conf'], why=v['why'], title=v['title'],
                     dates=v['dates'], rows=v['n'], clf=CLF_VERSION)
            if v['members']:
                e['members'] = [dict(name=m, path=e['path'] + '.unpacked/' + '/'.join(
                    _seg(x) for x in m.split('/') if x not in ('', '.', '..')), kind=mv['kind'],
                    fmt=mv['fmt'], conf=mv['conf'], why=mv['why'], title=mv['title'],
                    dates=mv['dates'], rows=mv['n']) for m, _, mv in v['members']]
                for (m, mdata, _), md in zip(v['members'], e['members']):
                    if not self.store.has(md['path']):
                        self.store.write(md['path'], mdata)
            self.store.dirty += 1           # и новая версия правил: второй раз не пересматривать
            if before != (e['kind'], e['why']):
                self.reclassified += 1

    def local_entry(self, url):
        """Ссылка на файл сайта ('./docs/1969/x.pdf') — вид по содержимому, без копии."""
        k = ukey(url)
        e = self.store.files.get(k)
        path = os.path.normpath(os.path.join(self.store.root, url))
        stamp = int(os.path.getmtime(path)) if os.path.isfile(path) else None
        if e and not clf_affects(e) and e.get('mtime') == stamp and not self.a.refresh:
            return e
        if not os.path.isfile(path):
            why = ('похоже, в адресе пропущено https://' if re.match(r'[\w.-]+\.[a-zа-я]{2,}/', url, re.I)
                   else 'файла нет в каталоге сайта')
            e = dict(url=url, kind='dead', why=why, checked=self.today.isoformat(), clf=CLF_VERSION)
        else:
            with open(path, 'rb') as f:
                data = f.read()
            v = analyse(data, os.path.basename(path))
            e = dict(url=url, kind=v['kind'], fmt=v['fmt'], conf=v['conf'], why=v['why'], title=v['title'],
                     dates=v['dates'], rows=v['n'], checked=self.today.isoformat(), clf=CLF_VERSION,
                     local=True, mtime=stamp)
        self.store.files[k] = e
        self.store.dirty += 1
        return e

    def kind(self, url):
        """(вид, уверенность, запись индекса) адреса с учётом ручных решений."""
        k = ukey(url)
        if k in self.covered:               # скачано вручную: вид — по ручному файлу
            mk, forced = self.covered[k]
            e = self.store.files.get(mk)
            if forced:
                return forced, 'high', e
            if k in self.over and self.over[k] != 'skip':
                return self.over[k], 'high', e
            return e.get('kind'), e.get('conf', 'low'), e
        e = self.local_entry(url) if is_local(url) else self.store.files.get(k)
        if k in self.over and self.over[k] != 'skip':
            return self.over[k], 'high', e
        if host_in(url, SOCIAL):
            return 'online', 'high', e
        if e is None:
            return None, None, None
        return e.get('kind'), e.get('conf', 'low'), e

    # --- страницы

    def need_page(self, url, last_day):
        """Перечитать ли страницу. last_day — последний день стартов страницы (или None).
        Пока со старта не прошло FRESH_EVENT_DAYS, протоколы и сплиты на странице ещё
        появляются — она перечитывается раз в сутки, а первые HOT_EVENT_DAYS дней — при каждом запуске. После этого страница читается ещё один,
        последний раз (если прошлое чтение было раньше) и дальше не запрашивается вовсе —
        только с --refresh."""
        if self.net.offline:
            return False
        p = self.store.pages.get(ukey(url))
        if p is None or self.a.refresh:
            return True
        age = days_since(p.get('checked'))
        if p.get('error'):
            if p.get('status') not in (400, 401, 403, 404, 410):
                return True
            return self.a.retry_errors or age >= ERROR_TTL
        if self.a.no_refresh or last_day is None:
            return False
        if self.today < last_day + dt.timedelta(days=HOT_EVENT_DAYS):
            return True                     # первые дни: протоколы и сплиты выкладывают в течение дня
        closes = last_day + dt.timedelta(days=FRESH_EVENT_DAYS)
        try:
            read = dt.date.fromisoformat(p.get('checked'))
        except (TypeError, ValueError):
            return True
        if read > closes:
            return False                    # прочитана уже после того, как всё было выложено
        if self.today > closes:
            return True                     # последнее, итоговое чтение
        return age >= PAGE_TTL_FRESH

    def need_live_page(self, url, first_day):
        """Перечитать ли страницу события orgeo будущего старта (ради вкладки Live): ближе
        LIVE_AHEAD_DAYS дней до старта — раз в сутки, раньше — раз в LIVE_FAR_TTL дней; страница,
        где Live уже есть, больше не читается (до старта — только с --refresh)."""
        if self.net.offline:
            return False
        p = self.store.pages.get(ukey(url))
        if p is None or self.a.refresh:
            return True
        age = days_since(p.get('checked'))
        if p.get('error'):
            if p.get('status') not in (400, 401, 403, 404, 410):
                return True
            return self.a.retry_errors or age >= ERROR_TTL
        if self.a.no_refresh or p.get('live'):
            return False
        near = first_day <= self.today + dt.timedelta(days=LIVE_AHEAD_DAYS)
        return age >= (PAGE_TTL_FRESH if near else LIVE_FAR_TTL)

    def fetch_pages(self, pages, label):
        """pages: {url: последний день стартов страницы}. Кандидаты страницы — в индекс."""
        todo = [u for u, last in pages.items() if self.need_page(u, last)]
        label = self.step(label, len(todo))
        if not todo:
            return
        prog = OG.Progress(len(todo))

        def one(u):
            r = self.net.get(u)
            if not r.ok:
                return u, dict(url=u, checked=self.today.isoformat(), status=r.status,
                               error=r.error or 'HTTP %s' % r.status)
            if sniff(r.data) != 'html':
                return u, dict(url=u, checked=self.today.isoformat(), cands=[], note='не html')
            text = decode(r.data, r.charset or ('cp1251' if 'o-site' in u else ''))
            return u, dict(url=u, checked=self.today.isoformat(),
                           cands=ot_files(text, u) if OT_RACE_RE.match(u) else page_candidates(text, r.final))
        with cf.ThreadPoolExecutor(max(1, self.a.workers)) as pool:
            for n, (u, p) in enumerate(pool.map(one, todo), 1):
                old = self.store.pages.get(ukey(u), {})
                if p.get('error') and old.get('cands'):
                    p['cands'] = old['cands']            # временный сбой: прежний список остаётся
                self.store.pages[ukey(u)] = p
                self.store.dirty += 1
                prog.update(n, label)
                if n % 50 == 0:
                    self.store.save()
        self.store.save()

    def page_cands(self, url):
        p = self.store.pages.get(ukey(url))
        if p is None:
            return None
        if p.get('error'):
            Report.add(self.rep.errors, 'страница %s: %s' % (url, p['error']))
        return [c for c in p.get('cands', []) if self.over.get(ukey(c['url'])) != 'skip']

    # --- раскладка файлов страницы по записям

    DAY_RE = re.compile(r'(?<!\d)(\d{1,2})\s*-?\s*(?:й|ой|ий|ый|го|ого|му)?\s*(?:день|дня|дню|дне)(?![а-яё])'
                        r'|(?<![а-яё])день\s*№?\s*(\d{1,2})|\bday\s*(\d{1,2})|(?<!\d)(\d{1,2})\s*(?:st|nd|rd|th)?\s+day\b', re.I)
    STAGE_RE = re.compile(r'(?<!\d)(\d{1,2})\s*-?\s*(?:й|ой|ий|ый|го|ого)?\s*(?:этап[а-яё]*|тура?)(?![а-яё])'
                          r'|(?<![а-яё])(?:этап[а-яё]*|тура?)\s*№?\s*(\d{1,2})(?!\d)'
                          r'|[#№]\s*(\d{1,2})(?!\d)', re.I)

    @staticmethod
    def _one(regex, text):
        vals = {int(next(x for x in g if x)) for g in regex.findall(text or '')}
        return vals.pop() if len(vals) == 1 else None

    @staticmethod
    def name_dates(url):
        """Даты из имени файла — все разумные прочтения: «250118_split.htm» (ГГММДД), «Split2_090525.htm»
        (ДДММГГ), «20140107_rez.htm» (ГГГГММДД), «09052025.htm» (ДДММГГГГ), «25011819_sum.htm» (18–19).
        Какое прочтение верное, решают даты записей: берётся то, что в них попадает."""
        stem = posixpath.splitext(posixpath.basename(urllib.parse.unquote(urllib.parse.urlsplit(url).path)))[0]
        out = []
        for tok in re.findall(r'(?<!\d)\d{6}(?:\d{2})?(?!\d)', stem):
            if len(tok) == 8:
                if tok[:2] in ('19', '20'):
                    out.append(_date(tok[:4], tok[4:6], tok[6:]))           # ГГГГММДД
                if tok[4:6] in ('19', '20'):
                    out.append(_date(tok[4:], tok[2:4], tok[:2]))           # ДДММГГГГ
                d = _date(tok[:2], tok[2:4], tok[4:6])                      # ГГММДД + второй день
                if d and int(tok[6:]) > d.day:
                    out += [d, _date(tok[:2], tok[2:4], tok[6:])]
            else:
                out.append(_date(tok[:2], tok[2:4], tok[4:]))               # ГГММДД
                out.append(_date(tok[4:], tok[2:4], tok[:2]))               # ДДММГГ
        today = dt.date.today()
        return list(dict.fromkeys(d for d in out if d and dt.date(1990, 1, 1) <= d <= today))

    def label_dates(self, label, group):
        """«29.03», «29 марта» в подписи -> даты (год — из записей группы)."""
        tail = re.sub(r'\d{1,2}[:.]\d{2}\s*(?:ч|час)', ' ', label or '')
        found, exact = set(), []
        for d, m, y in LABEL_DATE.findall(tail):    # «11.09», «11.09.», «11.09.2025», «11.09.25»
            if y:
                day = _date(y, m, d)
                if day:
                    exact.append(day)
                continue
            found.add((int(m), int(d)))
        for d, mon in FB.DATE_TXT_RE.findall(tail):
            mo = SC.month(mon)
            if mo:
                found.add((mo, int(d)))
        out = list(exact)
        for mo, d in found:
            for y in sorted({r.d0.year for r in group if r.d0} | {r.d1.year for r in group if r.d1}):
                try:
                    out.append(dt.date(y, mo, d))
                except ValueError:
                    pass
        return out

    def best(self, hits, label):
        """Из записей, подходящих по дате, — самые короткие; при равенстве — по словам подписи."""
        if not hits:
            return [], ''
        span = min((r.d1 - r.d0).days for r in hits)
        hits = [r for r in hits if (r.d1 - r.d0).days == span]
        if len(hits) == 1:
            return hits, ''
        lt = OG.toks(label or '')
        score = [(len(lt & OG.toks('%s %s' % (r.get('name') or '', r.get('fmt') or ''))), r) for r in hits]
        top = max(s for s, _ in score)
        if top and sum(1 for s, _ in score if s == top) == 1:
            return [r for s, r in score if s == top], ''
        return hits, 'несколько записей на эту дату'

    def attribute(self, c, group, strict=False):
        """Записи группы для файла страницы -> ([записи], способ, пометка | причина отказа)."""
        dated = [r for r in group if r.d0]
        if not dated:
            return [], '', 'у записей нет дат'
        cover = lambda days: [r for r in dated if all(r.d0 <= d <= r.d1 for d in days)]
        fmt_days = lambda days: ', '.join(d.strftime('%d.%m.%Y') for d in days)
        # ссылка уже стоит в одной из записей страницы — её запись, проверять больше нечего
        k = ukey(c['url'])
        hits = [r for r in dated if any(ukey(u) == k for f in (F_RES, F_SPLIT) for u in self.urls(r, f))]
        if len(hits) == 1:
            return hits, 'ссылка уже в записи', ''
        # 0. дата в имени файла попадает в даты записей — содержимое не проверяем (в протоколе бывают
        #    даты рождения участников, и шапку не всегда удаётся прочитать)
        days = self.name_dates(c['url'])
        hits = [r for d in days for r in cover([d])]
        if hits:
            recs, flag = self.best(list(dict.fromkeys(hits)), c['label'])
            return recs, 'дата в имени файла', flag
        # 0а. отказ — только по содержимому: даты в заголовке протокола есть, и ни одна не в датах записей;
        #    и по явно другому году в подписи («Результаты 2024» на странице старта 2025 года)
        e = self.entry(c['url'])
        content = [dt.date.fromisoformat(d) for d in (e or {}).get('dates', [])]
        # дата намного (больше 2 лет) раньше записей — скорее дата рождения участника (протокол без
        # даты в шапке, ЧиП с полными датами рождения), а не дата события: её не считаем
        content = [d for d in content if (min(r.d0 for r in dated) - d).days <= 730]
        typo = ''
        if content and not any(cover([d]) for d in content):
            # опечатка в годе (протокол сделан по прошлогоднему шаблону): день и месяц совпадают с днём
            # записи, год отличается на 1 — «15.03.2024» в протоколе старта 15.03.2025
            fixed = []
            for d in content:
                for dy in (1, -1):
                    try:
                        d2 = d.replace(year=d.year + dy)
                    except ValueError:
                        continue
                    if cover([d2]):
                        fixed.append(d2)
            if not fixed:
                return [], '', 'дата в протоколе %s вне дат записей' % fmt_days(content)
            typo = 'в протоколе %s — видимо, опечатка в годе' % fmt_days(content)
            content = fixed
        years = {int(y) for y in re.findall(r'(?<!\d)((?:19|20)\d\d)(?!\d)', c['label'] or '')}
        own = {y for r in dated for y in range(r.d0.year, r.d1.year + 1)}
        if years and not years & own:
            return [], '', 'в подписи год %s, а у записей — %s' % (
                ', '.join(map(str, sorted(years))), ', '.join(map(str, sorted(own))))
        # 0б. «пара» ссылки из записи (сплиты к уже записанным результатам: …_5_.htm -> …_5_spl.htm) —
        #     та же запись
        pk = pair_key(c['url'])
        if pk:
            hits = [r for r in dated if any(pair_key(u) == pk for f in (F_RES, F_SPLIT) for u in self.urls(r, f))]
            if len(hits) == 1:
                return hits, 'пара к ссылке в записи', typo
        # 1. дата в имени файла не попала в даты записей (см. шаг 0) — имя не в счёт (бывают опечатки:
        #    «240112_prot.zip» на странице старта 12.01.2025), решают другие признаки
        name_off = self.name_dates(c['url'])
        days = self.label_dates(c['label'], dated)
        hits = [r for d in days for r in cover([d])]
        if hits:
            recs, flag = self.best(list(dict.fromkeys(hits)), c['label'])
            return recs, 'дата в подписи', '; '.join(x for x in (flag, typo) if x)
        umbrella = [r for r in dated if r.d1 > r.d0 and sum(1 for x in dated if r.d0 <= x.d0 and x.d1 <= r.d1) > 1]
        # 2. день N (на сайте серии «1 день» есть в каждом году — там не годится)
        n = None if strict else self._one(self.DAY_RE, c['label'])
        if n:
            if umbrella:
                day = min(umbrella, key=lambda r: r.d0).d0 + dt.timedelta(days=n - 1)
            else:
                days = sorted({r.d0 + dt.timedelta(days=i) for r in dated
                               for i in range(min((r.d1 - r.d0).days, 30) + 1)})
                day = days[n - 1] if n <= len(days) else None
            hits = cover([day]) if day else []
            if hits:
                recs, flag = self.best(hits, c['label'])
                return recs, 'день %d' % n, flag
            return [], '', 'дню %d нет записи' % n
        # 3. этап N
        n = None if strict else self._one(self.STAGE_RE, c['label'])
        if n and len(dated) > 1:
            hits = [r for r in dated if self._one(self.STAGE_RE, r.get('name') or '') == n]
            if len(hits) == 1:
                return hits, 'этап %d' % n, ''
        # 4. дата в заголовке протокола (вне дат записей — отказ уже был выше)
        if content:
            hits = cover(content) or [r for d in content for r in cover([d])]
            recs, flag = self.best(list(dict.fromkeys(hits)), c['label'])
            flag = '; '.join(x for x in (flag, 'дата в имени файла %s не совпала' % fmt_days(name_off)
                                         if name_off else '', typo) if x)
            return recs, 'дата в протоколе', flag
        if strict:                          # сайт серии: без подтверждения датой не берём
            if name_off:
                return [], '', 'дата в имени файла %s вне дат записей, в протоколе даты нет' % fmt_days(name_off)
            return [], '', 'нет даты'
        # 5. без указаний
        off = 'дата в имени файла %s не совпала, в протоколе даты нет' % fmt_days(name_off) if name_off else ''
        if len(dated) == 1:
            return dated, 'единственная запись страницы', off
        if umbrella:
            return [max(umbrella, key=lambda r: (r.d1 - r.d0).days)], 'общий файл -> многодневная запись', off
        if (max(r.d1 for r in dated) - min(r.d0 for r in dated)).days < SERIES_DAYS:
            return dated, 'общий файл', '; '.join(x for x in ('записан всем записям страницы — проверьте', off) if x)
        return [], '', 'серия из %d записей, по ссылке не понять, чей файл' % len(dated)

    def discover(self):
        """Кандидаты со страниц o_site, link и O-Time (o_time)."""
        groups = {}                         # (источник, адрес страницы) -> записи (вся группа, не только область)
        if 'osite' in self.sources:
            for r in self.cal.recs:
                o = r.get('o_site')
                if isinstance(o, str) and o.strip():
                    groups.setdefault(('osite', OSITE_RACE + urllib.parse.quote(o.strip(), safe='')), []).append(r)
        if 'link' in self.sources:
            for r in self.cal.recs:
                for u in self.urls(r, 'link'):
                    if (is_local(u) or host_in(u, SOCIAL) or url_ext(u) in BINARY_EXT or 'o-site.spb.ru/race.php' in u
                            or any(x in u.lower() for x in NOT_EVENT_PAGES)):
                        continue
                    groups.setdefault(('link', u), []).append(r)
        if 'otime' in self.sources:
            for r in self.cal.recs:
                for u in self.otime_urls(r):
                    groups.setdefault(('otime', u), []).append(r)
        mine = set(map(id, self.recs))
        active = {}
        for (src, page), recs in groups.items():
            mineg = [r for r in recs if id(r) in mine]
            if not mineg:
                continue
            if src in ('link', 'otime') and all(self.urls(r, F_RES) and self.urls(r, F_SPLIT) for r in mineg):
                continue                    # у записей уже есть и результаты, и сплиты
            active[(src, page)] = recs
        last = lambda recs: max((r.d1 for r in recs if r.d1), default=None)
        self.fetch_pages({page: last(recs) for (_, page), recs in active.items()}, 'страницы')
        plan = []
        for (src, page), recs in active.items():
            for c in self.page_cands(page) or []:
                if src == 'link' and host_of(c['url']) != host_of(page) and not url_ext(c['url']):
                    continue
                plan.append((src, page, recs, c))
        self.fetch_files([c['url'] for _, _, _, c in plan], 'найденные файлы')
        if self.a.hubs:
            plan += self.hubs()
        for src, page, recs, c in plan:
            self.assign(src, page, recs, c, mine)

    def hubs(self):
        """Ссылка из res ведёт на страницу со списком протоколов — взять протоколы с неё."""
        pages = {}
        for r in self.recs:
            for u in self.urls(r, F_RES):
                kind, _, e = self.kind(u)
                if kind == 'other' and (e or {}).get('fmt', '').endswith('html') and not host_in(u, SOCIAL):
                    pages.setdefault(u, []).append(r)
        self.fetch_pages({u: max((r.d1 for r in rs if r.d1), default=None) for u, rs in pages.items()},
                         'страницы-списки')
        plan = []
        for u, recs in pages.items():
            for c in self.page_cands(u) or []:
                if host_of(c['url']) == host_of(u) or url_ext(c['url']):
                    plan.append(('link', u, recs, c))
        self.fetch_files([c['url'] for _, _, _, c in plan], 'файлы со страниц-списков')
        return plan

    @staticmethod
    def group_text(recs):
        """Записи страницы для отчёта: «SPB_20250102_1 02.01–06.01.2025» или «7 записей 16.06–20.06.2026»."""
        dated = sorted((r for r in recs if r.d0), key=lambda r: (r.d0, r.id or ''))
        span = lambda a, b: (a.strftime('%d.%m.%Y') if a == b else
                             '%s–%s' % (a.strftime('%d.%m'), b.strftime('%d.%m.%Y')))
        if not dated:
            return ', '.join(r.id or '?' for r in recs[:3]) + ' (без дат)'
        if len(dated) <= 3:
            return ', '.join('%s %s' % (r.id, span(r.d0, r.d1)) for r in dated)
        return '%d записей %s' % (len(dated), span(min(r.d0 for r in dated), max(r.d1 for r in dated)))

    def assign(self, src, page, recs, c, mine):
        kind, conf, e = self.kind(c['url'])
        tag = '%s [%s] «%s» %s' % ('о-сайт ' + urllib.parse.unquote(page.split('id=', 1)[-1]) if src == 'osite'
                                   else 'O-Time ' + page if src == 'otime' else 'страница ' + page, self.group_text(recs), c['label'], c['url'])
        if kind is None:
            return
        by_label = bool(W_SPLIT.search(c['label']) or W_RES.search(c['label']))
        trust = (kind == 'other' and by_label and not str((e or {}).get('fmt', '')).endswith('html')
                 and not (e or {}).get('why', '').startswith('стартовый'))
        if kind == 'dead' or (kind == 'other' and not trust):
            Report.add(self.rep.dropped, '%s: %s (%s)' % (tag, KIND_RU[kind], (e or {}).get('why', '')))
            return
        strict = src == 'link'
        if src == 'otime' and len(recs) == 1:   # файлы страницы O-Time — этого старта
            got, how, note = recs, 'страница старта', ''
        else:
            got, how, note = self.attribute(c, recs, strict=strict)
        if not got and strict and note == 'нет даты':
            # без даты со страницы из link берём файл, только если у страницы одна запись и понятно, что
            # файл этого года: он лежит «внутри» страницы, или год записи стоит в адресе файла, или в адресе
            # страницы («…/swamp2025»), а в адресе файла другого года нет
            one = [r for r in recs if r.d0]
            if len(one) == 1:
                r0 = one[0]
                own = set(range(r0.d0.year, r0.d1.year + 1))
                base = urllib.parse.urlsplit(page).path.rstrip('/')
                child = base.count('/') >= 1 and urllib.parse.urlsplit(c['url']).path.startswith(base + '/') \
                    and host_of(c['url']) == host_of(page)
                fy, py = url_years(c['url']), url_years(page)
                if child and not fy - own:
                    got, how, note = one, 'файл страницы единственной записи', ''
                elif fy and fy <= own:
                    got, how, note = one, 'год %s в адресе файла' % ', '.join(map(str, sorted(fy))), ''
                elif not fy and py and py <= own:
                    got, how, note = one, 'страница этого года (%s)' % ', '.join(map(str, sorted(py))), ''
        if not got:
            if note.startswith('серия'):
                Report.add(self.rep.manual, '%s: %s — не записано' % (tag, note))
            else:
                Report.add(self.rep.dropped, '%s: %s' % (tag, note))
            return
        if kind in ('res', 'split', 'mixed'):
            field = kind                    # содержимое распознано — решает оно, что бы ни было в подписи
            if conf == 'low':
                note = (note + '; ' if note else '') + 'по содержимому не вполне уверенно (%s)' % (e or {}).get('why', '')
        else:                               # не распознано: сплиты — только если так названы в подписи или имени
            field = 'split' if says_split(c['label'], c['url']) else 'res'
            explicit = says_split(c['label'], c['url']) or re.search(r'результат|result|rezult', c['label'], re.I)
            # проверять вручную есть что, только если подпись и содержимое спорят («Результаты», а файл
            # читается и времён в нём нет) или подпись ничего не говорит («Протокол»), а файл не прочитать
            if kind == 'other' or (kind == 'unknown' and not explicit):
                note = (note + '; ' if note else '') + 'по содержимому не распознан (%s), записан в %s по подписи ' \
                    '«%s»' % ((e or {}).get('why', ''), field, c['label'])
        for r in got:
            if src == 'otime' and any(not OT_FILE_RE.match(u) and not host_in(u, SOCIAL) for u in self.urls(r, field)):
                Report.add(self.rep.dropped, '%s: у %s в %s уже есть протокол с другого сайта' % (tag, r.id, field))
                continue
            if id(r) in mine:
                self.cands.setdefault(id(r), []).append((c, field, how + ', ' + tag, note))

    # --- O-Time

    def otime_urls(self, r):
        """Страницы стартов O-Time записи (поле o_time) — только ориентирование: лыжные гонки и забеги
        (calendar-ski.js, type SK_RACE или RUN) не берутся."""
        if r.cf.name == 'calendar-ski.js' or set(SC.aslist(r.get('type'))) & set(OT_NOT_FOOT):
            return []
        return [OT_RACE % n for n in SC.otime_ids(r.get('o_time'))]

    def otime_needed(self, rows):
        """Нужна ли таблица O-Time: копии протокола результатов нет, и не потому, что он ещё не скачивался или
        сайт сейчас не ответил (тогда протокол скачается в другой раз)."""
        for x in rows:
            if not x.get('kind') and not x.get('local'):
                return False
            e = self.entry(x['url']) if x.get('url') else None
            if x.get('local') or (e and e.get('kind') == 'dead' and not is_local(x['url'])
                                  and e.get('status') not in (200, 400, 401, 403, 404, 410)):
                return False
        return True

    def otime_tables(self):
        """Таблицы результатов O-Time — для записей, у которых своей копии протокола результатов нет."""
        self.orgeo_by_id = self.orgeo_rows()
        urls = []
        for r in self.recs:
            for u in self.otime_urls(r):
                e = self.entry(u)
                if e and not e.get('path') and e.get('kind') != 'dead' and not self.a.refresh and r.d1:
                    # таблицы на странице не было: у недавнего старта проверять раз в сутки, у старого — нет
                    if (self.today - r.d1).days <= FRESH_EVENT_DAYS and days_since(e.get('checked')) >= 1:
                        del self.store.files[ukey(u)]
                    else:
                        continue
                if self.otime_needed([x for x in self.record_files(r, self.a.dry_run)[F_RES] if x.get('source') != 'otime']):
                    urls.append(u)
        self.fetch_files(urls, 'таблицы O-Time')

    # --- reskeep

    def reskeep_urls(self, r):
        return [RESKEEP_FILE % int(x) for x in SC.aslist(r.get('reskeep'))
                if isinstance(x, (int, float)) or (isinstance(x, str) and x.isdigit())]

    # --- итог по записи

    def apply(self, r):
        res, split = self.urls(r, F_RES), self.urls(r, F_SPLIT)
        if not (res or split or self.cands.get(id(r))):
            return
        new = {F_RES: [], F_SPLIT: []}
        why = []

        def put(field, u):
            if lkey(u) not in {lkey(x) for x in new[field]}:
                new[field].append(u)
        if 'res' in self.sources:
            # оставшиеся в поле ссылки сохраняют порядок, перенесённые встают за ними
            stay, come = {F_RES: [], F_SPLIT: []}, {F_RES: [], F_SPLIT: []}
            notes_here = {ukey(e[1]): e[2] for e in self.entries(r, F_RES) if e[0] == 'item' and e[2]}
            if self.trailing(r, F_RES):
                notes_here.setdefault(ukey(r.v[F_RES]), self.trailing(r, F_RES))
            for field, other in ((F_RES, F_SPLIT), (F_SPLIT, F_RES)):
                for u in self.urls(r, field):
                    kind, conf, e = self.kind(u)
                    info = (e or {}).get('why', '')
                    target = [field]
                    if kind == ('split' if field == F_RES else 'res'):
                        # в split — только то, что по содержимому точно сплиты; результаты из split уходят
                        # в res при любой уверенности, сплиты из res в split — при уверенной
                        if conf in ('high', 'medium') or kind == 'res':
                            target = [other]
                            why.append('%s: %s -> %s (%s)' % (u, field, other, info))
                        else:
                            Report.add(self.rep.manual, '%s: %s в поле %s похоже на «%s», но уверенности нет (%s)' % (
                                r.head(), u, field, KIND_RU[kind], info))
                    elif kind == 'mixed':
                        target = [F_RES, F_SPLIT]
                        if self.variant(u, other) not in self.urls(r, other):
                            why.append('%s: %s -> в оба поля' % (u, 'страница SportOrg: результаты, сплиты — '
                                       'с ?s_splits=1' if self.toggle(u) else 'в архиве и результаты, и сплиты'))
                    elif kind == 'other':
                        Report.add(self.rep.other, '%s: %s в поле %s — %s' % (r.head(), u, field, info))
                    if field == F_RES and kind in ('unknown', 'online', 'dead') and ukey(u) not in self.over:
                        # исторически почти всё записано в res: содержимое не проверить, а имя файла или
                        # подпись ссылки (на странице соревнований, комментарий в записи) говорит «сплиты»
                        label = self.label_of(u, notes_here.get(ukey(u), ''))
                        if says_split(label, u):
                            target = [F_SPLIT]
                            why.append('%s: res -> split по %s (содержимое: %s)' % (
                                u, 'подписи «%s»' % label if W_SPLIT.search(label) else 'имени файла',
                                KIND_RU[kind]))
                    if kind == 'dead':
                        Report.add(self.rep.dead, '%s: %s — %s' % (r.head(), u, info))
                    elif e and e.get('error'):
                        Report.add(self.rep.dead, '%s: %s — %s (локальная копия есть)' % (r.head(), u, e['error']))
                    elif kind == 'unknown':
                        Report.add(self.rep.unknown, '%s: %s — %s' % (r.head(), u, info))
                    for t in target:
                        (stay if t == field else come)[t].append(self.variant(u, t))
            for f in (F_RES, F_SPLIT):
                for u in stay[f] + come[f]:
                    put(f, u)
                if len(new[f]) < len({lkey(u) for u in stay[f]}) or len(stay[f]) > len({lkey(u) for u in stay[f]}):
                    why.append('убран повтор ссылки в %s' % f)
        else:
            new = {F_RES: list(res), F_SPLIT: list(split)}
        rejected = self.rejected(r)
        have = {lkey(u) for f in new for u in new[f]}
        def order(item):                    # по дате в имени файла (если она в датах записи), иначе — как на странице
            i, (c, *_) = item
            d = [x for x in self.name_dates(c['url']) if r.d0 and r.d0 <= x <= r.d1]
            return (d[0] if d else dt.date.max, i)
        for _, (c, field, how, note) in sorted(enumerate(self.cands.get(id(r), [])), key=order):
            k = ukey(c['url'])
            fields = [F_RES, F_SPLIT] if field == 'mixed' else [F_RES if field == 'res' else F_SPLIT]
            if k in rejected:
                Report.add(self.rep.blocked, '%s: %s — закомментирована в записи' % (r.head(), c['url']))
                continue
            if lkey(c['url']) in have:
                continue
            for f in fields:
                put(f, self.variant(c['url'], f))
            have.add(lkey(c['url']))
            why.append('+ %s: %s' % ('/'.join(fields), how))
            if note:
                Report.add(self.rep.manual, '%s: + %s — %s' % (r.head(), c['url'], note))
        changes = {}
        odd = [f for f in (F_RES, F_SPLIT) if isinstance(r.get(f), SC.Raw) or any(
            not isinstance(x, str) for x in SC.aslist(r.get(f)))]
        if odd:                             # значение — не строка и не массив строк: не трогаем
            Report.add(self.rep.manual, '%s: поле %s записано необычно, запись пропущена' % (r.head(), ', '.join(odd)))
            return
        had = {f: self.entries(r, f) for f in (F_RES, F_SPLIT)}
        notes = {ukey(e[1]): e[2] for f in had for e in had[f] if e[0] == 'item' and e[2]}
        for f in (F_RES, F_SPLIT):          # «res: '…', // пояснение» — пояснение уходит вместе со ссылкой
            if self.trailing(r, f):
                notes.setdefault(ukey(r.v[f]), self.trailing(r, f))
        for f in (F_RES, F_SPLIT):
            old = self.urls(r, f)
            if [lkey(u) for u in old] == [lkey(u) for u in new[f]]:
                continue
            want, seen, ent = {lkey(u) for u in new[f]}, set(), []
            for e in had[f]:                # оставшиеся ссылки — на своих местах и со своими комментариями
                if e[0] == 'note':
                    ent.append(e)
                elif lkey(e[1]) in want and lkey(e[1]) not in seen:
                    seen.add(lkey(e[1]))
                    ent.append(e)
            for u in new[f]:                # пришедшие из другого поля приносят комментарий с собой
                if lkey(u) not in seen:
                    seen.add(lkey(u))
                    ent.append(['item', u, notes.get(ukey(u), '')])
            changes[f] = Links(ent) if ent else None
        if any(r.locked(f) for f in changes):
            Report.add(self.rep.blocked, '%s: поле зафиксировано «// !», не изменено: %s' % (
                r.head(), '; '.join(why)))
            changes, new = {}, {F_RES: res, F_SPLIT: split}
        done = False
        for f in (F_RES, F_SPLIT):
            if f in changes:                # мимо Rec.set: значение — Links, «// !» проверен выше
                old = r.v.get(f)
                r.changes[f] = changes[f]
                r.log.append((f, old, changes[f].value if changes[f] else None, '; '.join(why)))
                done = True
        if done:
            self.moved += sum(1 for w in why if ' -> ' in w and not w.startswith('+'))
            self.added += sum(1 for w in why if w.startswith('+'))

    def local_files(self, e):
        """Протоколы записи индекса: [(путь от хранилища, вид, формат)]; у архива — вложенные."""
        if not e or not e.get('path') or not self.store.has(e['path']):
            return []
        if e.get('members'):
            return [(m['path'], m['kind'], m['fmt']) for m in e['members'] if self.store.has(m['path'])]
        return [(e['path'], e.get('kind'), e.get('fmt', ''))]

    # --- файлы, скачанные вручную

    def scan_manual(self):
        """external/results/manual/<id>/… -> записи индекса с ключом 'manual:<путь>'."""
        root = os.path.join(self.store.dir, MANUAL)
        found = {}
        if os.path.isdir(root):
            for base, dirs, files in os.walk(root):
                dirs[:] = sorted(d for d in dirs if not d.endswith('.unpacked'))
                for fn in sorted(files):
                    full = os.path.join(base, fn)
                    rel = os.path.relpath(full, self.store.dir).replace(os.sep, '/')
                    if rel.count('/') < 2 or fn.startswith('.') or fn.endswith(('.part', '~')):
                        continue
                    found['manual:' + rel] = (rel, rel.split('/')[1], full)
        for k in [k for k in self.store.files if k.startswith('manual:') and k not in found]:
            del self.store.files[k]            # файл убрали из manual
            self.store.dirty += 1
        ids = {r.id for r in self.cal.recs}
        for k, (rel, rid, full) in sorted(found.items()):
            if rid not in ids:
                Report.add(self.rep.manual, '%s: записи %s нет в календаре — файл не учтён' % (rel, rid))
                continue
            st = os.stat(full)
            stamp = [int(st.st_mtime), st.st_size]
            e = self.store.files.get(k)
            if not (e and e.get('stamp') == stamp and not clf_affects(e)
                    and not str(e.get('why', '')).startswith('нечем')):
                with open(full, 'rb') as f:
                    data = f.read()
                v = analyse(data, posixpath.basename(rel))
                e = dict(path=rel, stamp=stamp, clf=CLF_VERSION, kind=v['kind'], fmt=v['fmt'], conf=v['conf'],
                         why=v['why'], title=v['title'], dates=v['dates'], rows=v['n'],
                         sha256=hashlib.sha256(data).hexdigest(), checked=self.today.isoformat(), manual=True)
                members = []
                for mname, mdata, mv in v['members']:
                    mrel = rel + '.unpacked/' + '/'.join(_seg(x) for x in mname.split('/') if x not in ('', '.', '..'))
                    self.store.write(mrel, mdata)
                    members.append(dict(name=mname, path=mrel, kind=mv['kind'], fmt=mv['fmt'], conf=mv['conf'],
                                        why=mv['why'], title=mv['title'], dates=mv['dates'], rows=mv['n']))
                if members:
                    e['members'] = members
                self.store.files[k] = e
                self.store.dirty += 1
            parts = rel.split('/')
            forced = parts[2].lower() if len(parts) > 3 and parts[2].lower() in ('res', 'split') else None
            url = self.manual_match(rid, posixpath.basename(rel))
            if url:                         # копия ссылки записи, которую скрипту не отдали
                self.covered[ukey(url)] = (k, forced)
                continue
            for path, kind, fmt in self.local_files(e):
                # со сплитами — это сплиты (решение Triton 19.12.2026: из сплитов результаты не делаются)
                want = forced or (kind if kind in ('res', 'split') else 'split' if kind == 'mixed' else None)
                if want is None:
                    want = 'split' if re.search(r'split|сплит', path, re.I) else 'res'
                    Report.add(self.rep.manual, '%s — %s; считаю это «%s» по имени файла (положите '
                               'в подпапку res/ или split/, чтобы указать явно)' % (
                                   path, e.get('why') or KIND_RU.get(kind, kind), KIND_RU[want]))
                self.manual.setdefault(rid, []).append(dict(local=path, kind=kind, format=fmt, field=want))

    def toggle(self, url):
        """Страница SportOrg с шаблоном «результаты», где сплиты включаются адресом ?s_splits=1."""
        e = self.entry(url)
        return bool(e and e.get('kind') == 'mixed' and e.get('fmt') == 'sportorg-html')

    def variant(self, url, field):
        """Ссылка для поля: у такой страницы SportOrg в split — адрес с ?s_splits=1, в res — без него."""
        if not self.toggle(url):
            return url
        return split_view(url) if field == F_SPLIT else strip_view(url)

    def label_of(self, url, note=''):
        """Подписи ссылки: на прочитанных страницах соревнований и комментарий при ней в записи."""
        if self.labels is None:
            self.labels = {}
            for p in self.store.pages.values():
                for c in p.get('cands', []):
                    self.labels.setdefault(ukey(c['url']), []).append(c.get('label', ''))
        return ' '.join(self.labels.get(ukey(url), []) + [note.lstrip('/ ')])

    def manual_match(self, rid, name):
        """Ссылка из res/split записи rid с тем же именем файла, что у ручного файла (без учёта
        регистра); только если такая ссылка одна."""
        name = name.lower()
        hits = set()
        for r in self.cal.recs:
            if r.id != rid:
                continue
            for f in (F_RES, F_SPLIT):
                for u in SC.aslist(r.v.get(f)):
                    if isinstance(u, str) and not is_local(u):
                        base = posixpath.basename(urllib.parse.unquote(urllib.parse.urlsplit(u).path)).lower()
                        if base and base == name:
                            hits.add(u)
        return hits.pop() if len(hits) == 1 else None

    # --- указатель records.json

    def record_files(self, r, dry):
        """Файлы записи для records.json: {res: [...], split: [...]}."""
        item = {F_RES: [], F_SPLIT: []}
        if dry:                                 # календарь как он есть, без правок этого запуска
            vals = {f: r.v.get(f) for f in (F_RES, F_SPLIT)}
        else:
            vals = {f: r.get(f) for f in (F_RES, F_SPLIT)}
        sources = []
        for f in (F_RES, F_SPLIT):
            v = vals[f]
            urls = v.urls if isinstance(v, Links) else [u for u in SC.aslist(v) if isinstance(u, str) and u.strip()]
            sources += [(f, u) for u in urls]
        sources += [('reskeep', u) for u in self.reskeep_urls(r)]
        for src, u in sources:
            kind, _, e = self.kind(u)
            if is_local(u):
                files = [(posixpath.normpath(u), kind, (e or {}).get('fmt', ''))] if kind not in (None, 'dead') else []
            else:
                files = self.local_files(e)
                cov = self.covered.get(ukey(u))
                if cov and cov[1]:          # подпапка res/ или split/ задаёт вид явно
                    files = [(p, cov[1], fmt) for p, _, fmt in files]
            if not files:
                if src == 'reskeep':
                    continue                    # ссылка на Reskeep и так строится по номеру
                row = dict(url=u, local=None, source=src)
                if kind != src:
                    row['kind'] = kind
                item[src].append(row)
                continue
            for path, fk, fmt in files:
                if src == 'reskeep' and fk == 'other':
                    continue                    # у Reskeep бывает стартовый протокол вместо результатов
                # файл с отсечками на КП (и страница SportOrg, где данные забега со сплитами) — только
                # сплиты: результаты из сплитов не делаются (решение Triton 19.12.2026, по содержимому)
                if fk == 'mixed':
                    item[F_SPLIT].append(dict(url=self.variant(u, F_SPLIT) if fmt == 'sportorg-html' else u,
                                              local=path, source=src, format=fmt))
                    continue
                field = fk if fk in (F_RES, F_SPLIT) else (src if src in (F_RES, F_SPLIT) else F_RES)
                row = dict(url=u, local=path, source=src, format=fmt)
                if ukey(u) in self.covered:
                    row['manual'] = True
                if fk != field:
                    row['kind'] = fk
                item[field].append(row)
        for f in (F_RES, F_SPLIT):
            item[f] += [dict(x) for x in self.orgeo_by_id.get(r.id, {}).get(f, [])]
        for m in self.manual.get(r.id, []):
            row = dict(local=m['local'], source='manual', format=m['format'])
            if m['kind'] != m['field']:
                row['kind'] = m['kind']
            item[m['field']].append(row)
        # таблица результатов из базы O-Time — запасная: когда копии протокола результатов нет
        if self.otime_needed(item[F_RES]):
            for u in self.otime_urls(r):
                for path, fk, fmt in self.local_files(self.entry(u)):
                    if fk == 'res':
                        item[F_RES].append(dict(url=u, local=path, source='otime', format=fmt))
        for f in (F_RES, F_SPLIT):
            seen, rows = set(), []
            for row in item[f]:
                # один и тот же файл с двух адресов (о-сайт и reskeep) — одна строка, первая
                key = ('local', row['local']) if row.get('local') else ('url', row.get('url'))
                if key not in seen:
                    seen.add(key)
                    rows.append({k: v for k, v in row.items() if v is not None or k == 'local'})
            item[f] = rows
        return item

    # --- orgeo: онлайн-результаты (только локальные копии, в календарь не пишутся)

    def orgeo_groups(self):
        """{номер события orgeo: [записи]} по полю orgeo и ссылкам reg, link, res, split всего календаря."""
        groups = {}
        for r in self.cal.recs:
            ids = {str(x) for x in SC.orgeo_refs_value(r.get('orgeo'))}
            for f in ('reg', 'link', F_RES, F_SPLIT):
                for u in SC.aslist(r.get(f)):
                    if isinstance(u, str):
                        ids.update(orgeo_refs(u))
            for n in ids:
                groups.setdefault(n, []).append(r)
        return groups

    def orgeo_due(self, key, day):
        """Перекачивать ли файл orgeo: как страницы соревнований — первые FRESH_EVENT_DAYS дней после
        старта раз в сутки (первые HOT_EVENT_DAYS дней — при каждом запуске), потом последний раз, дальше никогда (кроме --refresh)."""
        e = self.store.files.get(key)
        if e is None or self.a.refresh:
            return True
        if e.get('kind') == 'dead' or e.get('error'):
            return e.get('error_status', e.get('status')) not in (400, 401, 403, 404, 410) or \
                self.a.retry_errors or days_since(e.get('checked')) >= ERROR_TTL
        if e.get('path') and not self.store.has(e['path']):
            return True
        if e.get('kind') == 'other' and not e.get('path') and 'не Excel' in str(e.get('why', '')) \
                and (e.get('xv') or 0) < ORGEO_XLS_VERSION:
            return True             # CSV-выгрузка раньше не сохранялась — скачать один раз
        if e.get('fmt') == 'orgeo-json' and e.get('path') and not e.get('full'):
            try:
                with open(self.store.abs(e['path']), 'rb') as f:
                    if orgeo_is_top(f.read()):
                        return True         # скачан прежде «лучших» (top_mans) — перекачать один раз полностью
            except OSError:
                return True
        if self.a.no_refresh or day is None:
            return False
        if self.today < day + dt.timedelta(days=HOT_EVENT_DAYS):
            return True                     # первые дни — при каждом запуске
        closes = day + dt.timedelta(days=FRESH_EVENT_DAYS)
        try:
            read = dt.date.fromisoformat(e.get('checked'))
        except (TypeError, ValueError):
            return True
        if read > closes:
            return False
        return self.today > closes or days_since(e.get('checked')) >= PAGE_TTL_FRESH

    def orgeo(self):
        """Онлайн-результаты orgeo.ru для записей со ссылкой на событие orgeo: JSON трансляции
        (результаты и сплиты) и Excel-выгрузка каждого дня -> external/results/orgeo.ru/<N>/."""
        groups = self.orgeo_groups()
        mine = set(map(id, self.recs))
        soon = set(map(id, self.upcoming))
        refs = {n: recs for n, recs in groups.items() if any(id(r) in mine for r in recs)}
        last = lambda recs: max((r.d1 for r in recs if r.d1), default=None)
        # страницы событий прошедших стартов и (только ради вкладки Live) будущих
        pages = {ORGEO_EVENT % n: last(recs) for n, recs in refs.items()}
        ahead = {}
        for n, recs in groups.items():
            u = ORGEO_EVENT % n
            if u not in pages and any(id(r) in soon for r in recs):
                ahead[u] = min(r.d0 for r in recs if id(r) in soon)
        def stale_id(u):                # псевдоним, номер которого узнан прежним способом
            p = self.store.pages.get(ukey(u))
            return (not self.net.offline and p is not None and not p.get('error')
                    and p.get('idv') != ORGEO_ID_VERSION and not u.rstrip('/').rsplit('/', 1)[-1].isdigit())
        todo = [u for u, d in pages.items() if self.need_page(u, d) or stale_id(u)] + \
            [u for u, d in ahead.items() if self.need_live_page(u, d) or stale_id(u)]
        label = self.step('orgeo: страницы событий', len(todo))
        if todo:
            prog = OG.Progress(len(todo))

            def page(u):
                r = self.net.get(u)
                if not r.ok:
                    return u, dict(url=u, checked=self.today.isoformat(), status=r.status,
                                   error=r.error or 'HTTP %s' % r.status)
                text = decode(r.data, r.charset)
                own = ORGEO_OWN_ID.search(text)
                found = ORGEO_PAGE_ID.findall(text)
                num = (next(g for g in own.groups() if g) if own else
                       max(set(found), key=found.count) if found else None)
                return u, dict(url=u, checked=self.today.isoformat(), program=orgeo_program(text), event=num,
                               idv=ORGEO_ID_VERSION, live=bool(ORGEO_LIVE_LINK.search(text)))
            with cf.ThreadPoolExecutor(max(1, self.a.workers)) as pool:
                for k, (u, p) in enumerate(pool.map(page, todo), 1):
                    old = self.store.pages.get(ukey(u), {})
                    if p.get('error') and old.get('program'):
                        p['program'] = old['program']
                    if p.get('error') and old.get('event'):
                        p['event'] = old['event']
                    if p.get('error') and old.get('live'):
                        p['live'] = old['live']
                    if (p.get('event') and old.get('event') and str(p['event']) != str(old['event'])
                            and not str(u).rstrip('/').rsplit('/', 1)[-1].isdigit()):
                        # псевдоним: номер был узнан неверно — дни чужого события больше не относятся к записям
                        for e in self.store.files.values():
                            if e.get('fmt') == 'orgeo-json' and str(e.get('orgeo')) == str(old['event']) \
                                    and e.get('assigned'):
                                e['assigned'] = []
                        Report.add(self.rep.manual, 'orgeo: номер события %s был %s, теперь %s — файлы %s '
                                   'отвязаны от записей' % (u, old['event'], p['event'], old['event']))
                    self.store.pages[ukey(u)] = p
                    self.store.dirty += 1
                    prog.update(k, label)
            self.store.save()
        # номер события: у числовой ссылки — он сам, у псевдонима — со страницы события
        events = {}
        for ref, recs in refs.items():
            page = self.store.pages.get(ukey(ORGEO_EVENT % ref), {})
            num = ref if str(ref).isdigit() else page.get('event')
            if not num:
                Report.add(self.rep.manual, 'orgeo: у события «%s» (%s) не удалось узнать номер' % (
                    ref, self.group_text(recs)))
                continue
            ev = events.setdefault(int(num), [[], []])
            ev[0] += [r for r in recs if r not in ev[0]]
            if page.get('program') and not ev[1]:
                ev[1] = page['program']
        # дни: по программе события, без программы — подряд до первого пустого (пустой день 1 — пробуется и день 2; все дни программы пустые — ещё один день)
        plan = [(n, recs, prog_days) for n, (recs, prog_days) in sorted(events.items())]
        label = self.step('orgeo: дни событий', len(plan) if not self.net.offline else 0, 'проверить событий')
        prog = OG.Progress(max(1, len(plan)))

        def event(item):
            n, recs, prog_days = item
            out = []
            seen = False                            # уже был день с участниками
            for s in range(1, ORGEO_MAX_DAYS + 1):
                in_prog = s <= len(prog_days)
                # по программе — все её дни; если все пустые, ещё ORGEO_LEAD_EMPTY - 1 день сверх программы
                # (у 33534 в программе один день, а протокол — в дне 2)
                if prog_days and not in_prog and (seen or s > len(prog_days) + ORGEO_LEAD_EMPTY - 1):
                    break
                day = dt.date.fromisoformat(prog_days[s - 1]['date']) if in_prog else last(recs)
                jurl, xurl = ORGEO_ONLINE % (n, s), ORGEO_EXCEL % (n, s)
                je = self.store.files.get(ukey(jurl))
                if self.orgeo_due(ukey(jurl), day):
                    got = self.orgeo_get(n, s)
                    out.append((n, s, got))
                    if got.ok:
                        info = orgeo_parse(got.data)
                        nonempty = bool(info and info['entries'])
                    else:
                        nonempty = bool(je and je.get('path'))
                        if not nonempty and not in_prog:
                            break                   # сбой — остальные дни в следующий раз
                else:
                    nonempty = bool(je and je.get('path'))
                if not nonempty:
                    if not in_prog and (seen or s >= len(prog_days) + ORGEO_LEAD_EMPTY):
                        break                       # дней больше нет
                    continue
                seen = True
                if self.orgeo_due(ukey(xurl), day):
                    out.append((n, -s, self.net.get(xurl)))
            return out
        if not self.net.offline:
            with cf.ThreadPoolExecutor(max(1, self.a.workers)) as pool:
                for k, results in enumerate(pool.map(event, plan), 1):
                    for n, s, r in results:
                        if r is not None:
                            self.orgeo_keep(n, s, r)
                    prog.update(k, label)
                    if k % 20 == 0:
                        self.store.save()
        # привязка дней к записям и имена файлов (с датой из программы)
        for n, recs, prog_days in plan:
            self.orgeo_assign(n, recs, prog_days)
        self.store.save()

    def orgeo_get(self, n, s):
        """Полный протокол дня s события n: top_mans (список групп), затем все участники групп
        (orgeo_full_urls). Ответ — под адресом top_mans (ключ описи прежний). Несколько частей
        склеиваются в один JSON: шапка первой части, «finish» — все участники по порядку. Если полный
        протокол не получен, ответ — ошибка (top_mans протоколом не сохраняется)."""
        jurl = ORGEO_ONLINE % (n, s)
        top = self.net.get(jurl)
        if not top.ok:
            if top.status and top.status >= 500:
                return self.orgeo_by_groups(n, s, top)
            return top
        dists = orgeo_dists(top.data)
        if not dists:
            return top                      # участников нет — сохранять нечего, хватит top_mans
        objs = []
        for u in orgeo_full_urls(n, s, dists):
            r = self.net.get(u)
            if not r.ok:
                return Resp(jurl, status=r.status, error='полный протокол: %s' % (r.error or 'HTTP %s' % r.status))
            try:
                obj = json.loads(decode(r.data))
            except ValueError:
                obj = None
            if not isinstance(obj, dict) or not isinstance(obj.get('finish'), list):
                return Resp(jurl, error='полный протокол: ответ orgeo не похож на JSON групп')
            objs.append((obj, r.data))
        if len(objs) == 1:
            data = objs[0][1]
        else:
            head = objs[0][0]
            head['finish'] = [p for o, _ in objs for p in o['finish']]
            data = json.dumps(head, ensure_ascii=False).encode('utf-8')
        full, short = orgeo_parse(data), orgeo_parse(top.data)
        if not full or (short and full['entries'] < short['entries']):
            return Resp(jurl, error='полный протокол: участников меньше, чем в top_mans')
        return Resp(jurl, status=200, data=data)

    def orgeo_by_groups(self, n, s, top):
        """top_mans отвечает ошибкой сервера (так у эстафет): список групп — из CSV-выгрузки дня,
        каждая группа — отдельным запросом (ORGEO_GROUP), «finish» склеиваются. Не вышло — ошибка top."""
        x = self.net.get(ORGEO_EXCEL % (n, s))
        groups = orgeo_csv_groups(x.data) if x.ok and orgeo_csv(x.data) else []
        if not groups:
            return top
        q = urllib.parse.quote
        head, people = None, []
        for g in groups:
            r = self.net.get(ORGEO_GROUP % (n, s, q(g)))
            if not r.ok:
                return Resp(top.url, status=r.status, error='группа %s: %s' % (g, r.error or 'HTTP %s' % r.status))
            try:
                obj = json.loads(decode(r.data))
            except ValueError:
                obj = None
            if not isinstance(obj, dict) or not isinstance(obj.get('finish'), list):
                return Resp(top.url, error='группа %s: ответ orgeo не похож на JSON группы' % g)
            if head is None:
                head = obj
            people += obj['finish']
        head['finish'] = people
        head['dist'] = groups[0]
        return Resp(top.url, status=200, data=json.dumps(head, ensure_ascii=False).encode('utf-8'))

    def orgeo_keep(self, n, s, r):
        """Ответ orgeo -> файл в хранилище и запись описи. s < 0 — Excel-выгрузка дня -s."""
        excel = s < 0
        s = abs(s)
        url = (ORGEO_EXCEL if excel else ORGEO_ONLINE) % (n, s)
        k = ukey(url)
        old = self.store.files.get(k, {})
        e = dict(url=url, checked=self.today.isoformat(), clf=CLF_VERSION, orgeo=n, day=s)
        if not r.ok:
            if old.get('path') and self.store.has(old['path']):
                old.update(error=r.error or 'HTTP %s' % r.status, error_status=r.status, checked=e['checked'])
                self.store.files[k] = old
            else:
                e.update(kind='dead', why=r.error or 'HTTP %s' % r.status, status=r.status)
                self.store.files[k] = e
            self.store.dirty += 1
            return
        if excel:
            kind = sniff(r.data)
            # «Excel»-выгрузка orgeo бывает и CSV (cp1251, «;»): тоже полный протокол со сплитами
            ext = {'xlsx': 'xlsx', 'ole': 'xls'}.get(kind) or ('csv' if kind == 'text' and orgeo_csv(r.data) else '')
            if not ext:
                e.update(kind='other', why='выгрузка orgeo — не Excel и не CSV (%s)' % kind, xv=ORGEO_XLS_VERSION)
                self.store.files[k] = e
                self.store.dirty += 1
                return
            v = analyse(r.data, 'x.' + ext)
            e.update(kind=v['kind'], fmt=v['fmt'], conf=v['conf'], why=v['why'], rows=v['n'], ext=ext)
        else:
            info = orgeo_parse(r.data)
            if info is None:
                e.update(kind='other', why='ответ orgeo — не JSON трансляции')
                self.store.files[k] = e
                self.store.dirty += 1
                return
            if not info['entries']:
                e.update(kind='other', why='в трансляции дня нет участников')
                self.store.files[k] = e
                self.store.dirty += 1
                return
            full = not orgeo_is_top(r.data)
            e.update(kind='mixed' if info['with_splits'] else 'res', fmt='orgeo-json', conf='high', ext='json',
                     why='orgeo: %s, участников %d, финишировали %d, со сплитами %d%s' % (
                         'полный протокол' if full else 'только лучшие (top_mans)',
                         info['entries'], info['finished'], info['with_splits'], ', эстафета' if info['relay'] else ''),
                     full=full,
                     rows=info['finished'], relay=info['relay'], updated=info['updated'],
                     with_splits=info['with_splits'])
        sha = hashlib.sha256(r.data).hexdigest()
        rel = old.get('path') if old.get('path') and self.store.has(old['path']) else \
            'orgeo.ru/%d/%d.%s' % (n, s, e['ext'])
        if old.get('sha256') != sha or not self.store.has(rel):
            self.store.write(rel, r.data)
        if old.get('sha256') and old['sha256'] != sha:
            e['changed'] = self.today.isoformat()
        for f in ('assigned', 'day_date'):
            if f in old:
                e[f] = old[f]
        e.update(path=rel, sha256=sha, size=len(r.data))
        self.store.files[k] = e
        self.store.dirty += 1

    def orgeo_assign(self, n, recs, prog_days):
        """Дни события -> записи календаря; имена файлов <день>_<дата>.<расширение>."""
        dated = [r for r in recs if r.d0]
        days = sorted({e['day'] for e in self.store.files.values()
                       if e.get('orgeo') == n and e.get('path') and e.get('fmt') == 'orgeo-json'})
        for s in days:
            jk = ukey(ORGEO_ONLINE % (n, s))
            j = self.store.files[jk]
            x = self.store.files.get(ukey(ORGEO_EXCEL % (n, s)))
            date = dt.date.fromisoformat(prog_days[s - 1]['date']) if s <= len(prog_days) else None
            hits, how = [], ''
            if date:
                hits, how = [r for r in dated if r.d0 <= date <= r.d1], 'дата дня в программе события'
            else:
                upd = [dt.date.fromisoformat(d) for d in (j.get('updated') or [])]
                for d in upd[:1] + [x - dt.timedelta(days=1) for x in upd[:1]]:
                    hits = [r for r in dated if r.d0 <= d <= r.d1]
                    if hits:
                        how = 'дата обновления результатов'
                        break
            if not hits and len(dated) == 1 and len(days) == 1:
                hits, how = dated, 'единственная запись и единственный день'
            if hits:
                span = min((r.d1 - r.d0).days for r in hits)
                hits = [r for r in hits if (r.d1 - r.d0).days == span]
            ids = sorted({r.id for r in hits})
            if not ids:
                Report.add(self.rep.manual, 'orgeo %d, день %d (%s): не понять, к какой записи (%s) — в '
                           'records.json не попал' % (n, s, date or 'даты в программе нет', self.group_text(recs)))
            elif len(hits) > 1:
                Report.add(self.rep.manual, 'orgeo %d, день %d: подходит несколько записей %s — файл отнесён ко всем' % (
                    n, s, ', '.join(ids)))
            # имя с датой — только если дата из программы
            for e in (j, x):
                if not e or not e.get('path') or not self.store.has(e['path']):
                    continue
                want = 'orgeo.ru/%d/%d%s.%s' % (n, s, '_' + date.isoformat() if date else '', e.get('ext') or
                                                 posixpath.splitext(e['path'])[1].lstrip('.'))
                if want != e['path']:
                    os.makedirs(os.path.dirname(self.store.abs(want)), exist_ok=True)
                    os.replace(self.store.abs(e['path']), self.store.abs(want))
                    e['path'] = want
                    self.store.dirty += 1
                if e.get('assigned') != ids or e.get('day_date') != (date.isoformat() if date else None):
                    e['assigned'], e['day_date'] = ids, date.isoformat() if date else None
                    e['how'] = how
                    self.store.dirty += 1
            # CSV-выгрузка (excel_finish) — запасная копия: сплиты в ней одной строкой в колонке «Сплиты»,
            # по счёту времён она всегда «результаты»; вид дня решает JSON — сверять не с чем
            csv = x is not None and str(x.get('path') or '').lower().endswith('.csv')
            if x and not csv and x.get('kind') in ('res', 'split') and j.get('kind') in ('res', 'mixed'):
                if (x['kind'] == 'split') != (j['kind'] == 'mixed'):
                    Report.add(self.rep.manual, 'orgeo %d, день %d: в JSON %s, а Excel распознан как «%s»' % (
                        n, s, 'сплиты есть' if j['kind'] == 'mixed' else 'сплитов нет', KIND_RU[x['kind']]))

    def orgeo_live(self):
        """orgeo_live — у записи есть Live-трансляция orgeo: на странице события есть вкладка «Live»
        (orgeo.ru/live/#/…; у будущих стартов — как только она появилась, ещё без результатов) или
        JSON дня с финишировавшими участниками отнесён к записи. true — если Live есть у всех событий
        поля orgeo записи (сайт строит ссылку orgeo.ru/live/#/<номер или псевдоним> по полю orgeo;
        Live открывается и по псевдониму, номер для этого не нужен), иначе номер (псевдоним) или массив
        (событие лежит ссылкой в reg/link или Live только у части событий). Новых запросов нет: по
        страницам и файлам, прочитанным в этом и прошлых запусках. Поле только ставится и дополняется,
        не снимается; «// !» и закомментированное значение соблюдаются."""
        def num(ref):                   # номер события: у псевдонима — со страницы события
            ref = str(ref).strip()
            if ref.isdigit():
                return ref
            ev = self.store.pages.get(ukey(ORGEO_EVENT % ref), {}).get('event')
            return str(ev) if ev else None
        live = {}                       # id(запись) -> {событие: номер или псевдоним, как в записи}
        refs_of = {}                    # id(запись) -> {номер события: ссылка записи на него}
        recs = self.recs + [r for r in self.upcoming if r not in self.recs]
        mine = set(map(id, recs))
        for ref, group in self.orgeo_groups().items():
            n = num(ref)
            for r in group:
                if id(r) in mine and n:
                    refs_of.setdefault(id(r), {})[n] = str(ref)
            if self.store.pages.get(ukey(ORGEO_EVENT % ref), {}).get('live'):
                for r in group:
                    if id(r) in mine:
                        live.setdefault(id(r), set()).add(str(ref))
        by_id = {}
        for r in recs:
            if r.id:
                by_id.setdefault(r.id, []).append(r)
        for e in self.store.files.values():
            if e.get('fmt') == 'orgeo-json' and e.get('path') and e.get('rows'):
                for rid in e.get('assigned') or []:
                    for r in by_id.get(rid, []):
                        ref = refs_of.get(id(r), {}).get(str(e['orgeo']))
                        if ref:                 # только события, на которые запись ссылается сейчас
                            live.setdefault(id(r), set()).add(ref)
        n = 0
        self.live_recs = []
        key = lambda x: (0, int(x)) if str(x).isdigit() else (1, str(x))
        for r in recs:
            if id(r) not in live:
                continue
            own = {str(x) for x in SC.orgeo_refs_value(r.get('orgeo'))}
            cur = r.get(F_LIVE)
            have = set(own) if cur is True else {str(x) for x in SC.aslist(cur)} if cur else set()
            mine_refs = refs_of.get(id(r), {})
            # прежние значения — только события, на которые запись ссылается сейчас (неверно узнанный
            # раньше номер псевдонима уходит)
            have = {x for x in have if x in own or x in mine_refs.values() or num(x) in mine_refs}
            refs = have | live[id(r)]
            own_nums = {num(o) for o in own} - {None}
            if own and own <= refs and all(num(x) in own_nums for x in refs - own):
                val = True
            else:
                vals = [int(x) if x.isdigit() else x for x in sorted(refs, key=key)]
                val = vals[0] if len(vals) == 1 else vals
            if val == cur or (cur is True and val is True):
                continue
            if r.set(F_LIVE, val, 'orgeo: Live-трансляция (%s)' % ', '.join(sorted(live[id(r)], key=key))):
                n += 1
                self.live_recs.append(r)
            elif any(x[0] == F_LIVE for x in r.blocked):
                Report.add(self.rep.blocked, '%s: orgeo_live — поле зафиксировано «// !» или значение '
                           'закомментировано, не изменено' % r.head())
        self.live_set = n

    def orgeo_rows(self):
        """Строки records.json для файлов orgeo: {id записи: {res: [...], split: [...]}}."""
        out = {}
        for e in self.store.files.values():
            if not e.get('orgeo') or not e.get('path') or not e.get('assigned') or not self.store.has(e['path']):
                continue
            jk = ukey(ORGEO_ONLINE % (e['orgeo'], e['day']))
            splits = self.store.files.get(jk, {}).get('kind') == 'mixed'
            row = dict(local=e['path'], source='orgeo', format=e.get('fmt') or e.get('ext', ''),
                       orgeo=e['orgeo'], day=e['day'])
            if e.get('day_date'):
                row['date'] = e['day_date']
            if self.store.files.get(jk, {}).get('relay'):
                row['relay'] = True
            for rid in e['assigned']:
                item = out.setdefault(rid, {F_RES: [], F_SPLIT: []})
                # день со сплитами — только сплиты; без сплитов (только финиш) — результаты
                item[F_SPLIT if splits else F_RES].append(dict(row))
        return out

    def write_records(self, dry):
        """external/results/records.json: по id записи — файлы результатов и сплитов."""
        out = {}
        self.orgeo_by_id = self.orgeo_rows()
        for r in self.cal.recs:
            if not r.id:
                continue
            item = self.record_files(r, dry)
            if not (item[F_RES] or item[F_SPLIT]):
                continue
            if r.id in out:                     # повторяющийся id: файлы записей вместе
                for f in (F_RES, F_SPLIT):
                    out[r.id][f] += item[f]
                continue
            head = {k: r.get(k) for k in ('date', 'endDate', 'year', 'name') if isinstance(r.get(k), (str, int))}
            out[r.id] = dict(head, file=r.cf.name, **item)
        self.records = out
        if getattr(self.a, 'keep_records', False):  # прогон на копии из sync_calendar.py -n
            return
        os.makedirs(self.store.dir, exist_ok=True)
        path = os.path.join(self.store.dir, 'records.json')
        with open(path + '.part', 'w', encoding='utf-8', newline='\n') as f:
            json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
        os.replace(path + '.part', path)

    # --- весь прогон

    def run(self):
        self.reclassify()
        self.scan_manual()
        urls = []
        if 'res' in self.sources:
            for r in self.recs:
                urls += [u for f in (F_RES, F_SPLIT) for u in self.urls(r, f)]
        if 'reskeep' in self.sources:
            for r in self.recs:
                urls += self.reskeep_urls(r)
        self.fetch_files(urls, 'ссылки записей')
        if {'osite', 'link', 'otime'} & set(self.sources):
            self.discover()
        if 'orgeo' in self.sources:
            self.orgeo()
            self.orgeo_live()
        for r in self.recs:
            self.apply(r)
        if 'otime' in self.sources:
            self.otime_tables()
        # опись: какие записи ссылаются на файл (по всему календарю, с учётом правок)
        refs = {}
        for r in self.cal.recs:
            for f in (F_RES, F_SPLIT):
                for u in self.urls(r, f):
                    refs.setdefault(ukey(u), set()).add(r.id)
            for u in self.reskeep_urls(r) + self.otime_urls(r):
                refs.setdefault(ukey(u), set()).add(r.id)
        for k, e in self.store.files.items():
            if k.startswith('manual:'):
                ids = [k.split('/')[1]]
            elif e.get('orgeo'):
                ids = e.get('assigned') or []
            else:
                ids = sorted(x for x in refs.get(k, ()) if x)
            if e.get('records', []) != ids:
                e['records'] = ids
                self.store.dirty += 1
        self.write_records(self.a.dry_run)
        self.store.save()


# ------------------------------------------------------------------- отчёт

def print_report(job, changed_files, dry):
    rep, cal = job.rep, job.cal
    upd = [r for r in cal.recs if any(k in (F_RES, F_SPLIT) for k, *_ in r.log)]
    kinds = {}
    for e in job.store.files.values():
        kinds[e.get('kind')] = kinds.get(e.get('kind'), 0) + 1
    print('\nЗаписей в области: %d%s; запросов к сайтам: %d' % (
        len(job.recs), ' (и будущих — только orgeo_live: %d)' % len(job.upcoming) if job.upcoming else '',
        job.net.count))
    og = [e for e in job.store.files.values() if e.get('fmt') == 'orgeo-json' and e.get('path')]
    if og:
        print('orgeo (только локальные копии): событий %d, дней %d, со сплитами %d, привязано к записям %d' % (
            len({e['orgeo'] for e in og}), len(og), sum(1 for e in og if e.get('kind') == 'mixed'),
            sum(1 for e in og if e.get('assigned'))))
    nman = sum(len(v) for v in job.manual.values())
    if nman or job.covered:
        print('Файлы, скачанные вручную (manual): копий ссылок записей %d, отдельных файлов %d' % (
            len(job.covered), nman))
    print('В описи хранилища: ' + (', '.join('%s — %d' % (KIND_RU.get(k, k), n) for k, n in sorted(
        kinds.items(), key=lambda x: -x[1])) or 'пусто'))
    has_res = lambda r: bool(job.urls(r, F_RES))
    has_split = lambda r: bool(job.urls(r, F_SPLIT) or r.get('reskeep'))
    done = job.recs
    print('Записи области: с результатами %d, со сплитами (split или reskeep) %d, с тем и другим %d, '
          'без ссылок %d' % (
              sum(1 for r in done if has_res(r)), sum(1 for r in done if has_split(r)),
              sum(1 for r in done if has_res(r) and has_split(r)),
              sum(1 for r in done if not has_res(r) and not has_split(r))))
    print('\n%s записи: %d (переносов между res и split: %d, новых ссылок: %d)' % (
        'Будут обновлены' if dry else 'Обновлены', len(upd), job.moved, job.added))
    if job.live_set:
        print('orgeo_live: %s в %d записях (Live-трансляция orgeo)' % (
            'будет поставлено' if dry else 'поставлено', job.live_set))
        if job.a.full_report or job.a.verbose:
            for r in job.live_recs:
                for k, old, new, why in r.log:
                    if k == F_LIVE:
                        print('  %s — %s' % (r.head(), why))
    show = lambda v: '—' if v is None else SC.short(v, 220)
    for r in (upd if job.a.full_report else []):
        print('  ' + r.head())
        reasons = []
        for k, old, new, why in r.log:
            if k in (F_RES, F_SPLIT):
                print('      %s: %s\n      %s-> %s' % (k, show(old), ' ' * len(k), show(new)))
                reasons += [w for w in why.split('; ') if w and w not in reasons]
        for w in reasons:
            print('        · ' + w)
    sections = [
        ('Проверить вручную', rep.manual, True),
        ('В res/split стоит не протокол (ссылка оставлена как есть)', rep.other, True),
        ('Недоступные ссылки (оставлены как есть)', rep.dead, True),
        ('Не разобраны (оставлены как есть)', rep.unknown, job.a.verbose),
        ('Не изменено из-за «// !» и закомментированных ссылок', rep.blocked, True),
        ('Ошибки загрузки страниц', rep.errors, True),
        ('Найдено на страницах, но не взято', rep.dropped, job.a.verbose),
    ]
    if upd and not job.a.full_report:
        print('  (список изменений по записям — с --full-report)')
    for title, items, show in sections:
        if not items:
            continue
        print('\n%s: %d' % (title, len(items)))
        if show:
            for s in items:
                print('  ' + s)
        else:
            reasons = {}
            for x in items:
                w = x.rsplit(' — ', 1)[-1] if title.startswith('Не разобраны') else ''
                reasons[w] = reasons.get(w, 0) + 1
            for w, n in sorted(reasons.items(), key=lambda x: -x[1]):
                if w:
                    print('  %s: %d' % (w, n))
            print('  (список — с -v)')
    if MISSING_TOOLS:
        print('\nЧасть файлов прочитать нечем — установите и запустите ещё раз (можно с --offline:\n'
              'скачанные, но не разобранные файлы пересматриваются при каждом запуске):')
        for s in sorted(MISSING_TOOLS):
            print('  ' + s)
    slow = [x for x in job.net.slow_hosts() if x[2] >= 30 or x[4]]
    if slow:
        print('\nДольше всего ждали сайтов (запросов, время, сбоев связи, пропущено после сбоев):')
        for h, n, t, fail, skip in slow:
            print('  %-32s %5d  %s  %d  %d' % (h, n, OG.duration(t), fail, skip))
    verb = 'Будут изменены' if dry else 'Изменены'
    print('\n%s файлы (%d): %s' % (verb, len(changed_files), ', '.join(changed_files) or '—'))
    print('Хранилище: %s (опись — index.json, указатель по записям — records.json: %d записей%s)' % (
        job.store.dir, len(job.records),
        ', не перезаписан' if getattr(job.a, 'keep_records', False) else ''))


# ------------------------------------------------------------------- запуск

def load_overrides():
    if not os.path.exists(OVERRIDES):
        return {}
    try:
        with open(OVERRIDES, encoding='utf-8') as f:
            raw = json.load(f)
    except (OSError, ValueError) as ex:
        sys.exit('Не читается %s: %s' % (OVERRIDES, ex))
    out = {}
    for u, v in raw.items():
        if v not in ('split', 'res', 'mixed', 'other', 'skip'):
            sys.exit('%s: для %s задано «%s», а нужно split, res, mixed, other или skip' % (OVERRIDES, u, v))
        out[ukey(u)] = v
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description='Ссылки на результаты и сплиты в calendar-*.js и их '
                                             'локальные копии (подробности — в шапке файла).')
    ap.add_argument('--src', default='js', help='каталог с calendar-*.js или корень сайта (по умолч. js)')
    ap.add_argument('--root', help='корень сайта (по умолч. — каталог над --src)')
    ap.add_argument('--store', default='external/results', help='хранилище относительно --root')
    ap.add_argument('--fresh', nargs='?', type=int, const=FRESH_DEFAULT, metavar='N',
                    help='старты за последние N дней (по умолч. %d)' % FRESH_DEFAULT)
    ap.add_argument('--year', action='append', default=[], metavar='Y', help='старты года Y (YYYY или YYYY-YYYY)')
    ap.add_argument('--all', action='store_true', help='вся история')
    ap.add_argument('--id', action='append', metavar='ID', help='только эти записи')
    ap.add_argument('--only', help='только эти источники: ' + ','.join(SOURCES))
    ap.add_argument('--skip', help='пропустить источники')
    ap.add_argument('-n', '--dry-run', action='store_true', help='не менять calendar-*.js')
    ap.add_argument('--offline', action='store_true', help='без сети, только хранилище')
    ap.add_argument('--refresh', action='store_true', help='заново запросить страницы и файлы')
    ap.add_argument('--retry-errors', action='store_true', help='повторить несостоявшиеся загрузки')
    ap.add_argument('--no-refresh', action='store_true',
                    help='ничего прочитанного не перечитывать: только новое и несостоявшееся')
    ap.add_argument('--keep-records', action='store_true',
                    help='не пересобирать records.json (для sync_calendar.py -n)')
    ap.add_argument('--hubs', action='store_true', help='брать протоколы со страниц-списков из res')
    ap.add_argument('--workers', type=int, default=8, help='параллельных загрузок (по умолч. 8)')
    ap.add_argument('--sleep', type=float, default=0.5, metavar='SEC',
                    help='пауза между запросами к одному сайту (по умолч. 0.5)')
    ap.add_argument('--timeout', type=float, default=20, metavar='SEC', help='таймаут запроса (по умолч. 20)')
    ap.add_argument('-v', '--verbose', action='store_true', help='подробный отчёт')
    ap.add_argument('--full-report', action='store_true',
                    help='перечислить в отчёте все изменённые записи с причинами')
    ap.add_argument('--out', nargs='?', const='sync_results_out.txt', metavar='FILE',
                    help='дублировать отчёт в файл (по умолч. sync_results_out.txt)')
    a = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(errors='replace')
    if a.out:
        sys.stdout = OG.Tee(sys.stdout, a.out)
    if sum(bool(x) for x in (a.fresh is not None, a.year, a.all)) > 1:
        ap.error('--fresh, --year и --all взаимоисключающие')
    if a.refresh and a.no_refresh:
        ap.error('--refresh и --no-refresh взаимоисключающие')
    try:
        years = SC.parse_years(a.year)
    except ValueError as ex:
        ap.error('--year: ожидается YYYY или YYYY-YYYY, получено %s' % ex)
    if a.all or a.id:
        scope = SC.Scope('all')
    elif years:
        scope = SC.Scope('years', years=years)
    else:
        n = FRESH_DEFAULT if a.fresh is None else a.fresh
        scope = SC.Scope('fresh', since=dt.date.today() - dt.timedelta(days=max(n, 0)))
    sources = list(SOURCES)
    if a.only:
        sources = [s.strip() for s in a.only.split(',') if s.strip()]
    if a.skip:
        sources = [s for s in sources if s not in {x.strip() for x in a.skip.split(',')}]
    bad = [s for s in sources if s not in SOURCES]
    if bad:
        ap.error('неизвестные источники: %s (есть: %s)' % (', '.join(bad), ','.join(SOURCES)))
    src = FB.resolve_src(a.src)
    root = a.root or os.path.dirname(os.path.abspath(src))
    t0 = time.time()
    print('Область: %s; источники: %s%s%s' % (
        'записи ' + ', '.join(a.id) if a.id else
        'прошедшие старты с %s' % scope.since if scope.kind == 'fresh' else scope, ', '.join(sources),
        ' (dry-run)' if a.dry_run else '', ' (offline)' if a.offline else ''))

    cal = SC.Calendar(src)
    for cfile in cal.files.values():
        if cfile.error:
            print('!! %s не разобран: %s' % (cfile.name, cfile.error))
    store = Store(root, a.store)
    net = Net(timeout=a.timeout, delay=a.sleep, offline=a.offline)
    job = Job(a, cal, store, net, scope, sources, load_overrides())
    try:
        job.run()
    except KeyboardInterrupt:
        store.save(force=True)
        print('\nПрервано. Скачанное сохранено в %s, календарь не менялся.' % store.dir)
        return 130

    changed = []
    for cfile in cal.files.values():
        if not any(r.changes for r in cfile.recs):
            continue
        text = cal.render(cfile)
        if text == cfile.text:
            continue
        err = FB.node_check(text, cfile.eol, cfile.enc)
        if err:
            print('\n!! %s: node --check не прошёл, файл не записан:\n%s' % (cfile.name, err))
            continue
        changed.append(cfile.name)
        if not a.dry_run:
            FB.write_js(cfile.path, text, cfile.enc, cfile.eol)
    print_report(job, changed, a.dry_run)
    if not shutil.which('node'):
        print('(node не найден — проверка синтаксиса пропущена)')
    print('Время: %s' % OG.duration(time.time() - t0), file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
