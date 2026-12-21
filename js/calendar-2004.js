let events2004 = [
    {
        id: 'SPB_20040201_2',
        date: '2004-02-01',
        place: 'Павловск',
        name: 'Снежная Тропа',
        start: 'SNOW_WAY',
        map: 'pavlovsk_2012',
        maps: './original_maps/starts/other/pavlovsk_2004_02_01_omaps.webp'
    },
    {
        id: 'SPB_20040424_1',
        date: '2004-04-24',
        place: 'Пискаревский л/п',
        fmt: 'классическая',
        name: 'Открытие летнего сезона по вело-О',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/040424/rezults.htm',
        info: 'Соревнования открывают начало летнего сезона по вело-ориентированию. В программе личные соревнования заданного направления на классической дистанции.',
        o_site: '040424',
        map: 'piskarevsky_1996'
    },
    {
        id: 'SPB_20040425_1',
        date: '2004-04-25',
        place: 'Разметелево',
        name: '1 этап Кубка Яркого Мира',
        res: 'https://o-site.spb.ru/_races/040425/rezults.htm',
        info: 'Первый этап пройдет по новой карте, составленной Виктором Рыловым в 2004г.',
        fmt: '1 этап Кубка',
        start: 'YM_CUP',
        o_site: '040425',
        map: 'razmetelevo_2004'
    },
    {
        id: 'SPB_20040501_1',
        date: '2004-05-01',
        place: 'Верхний Петергофский (Пролетарский) л/п',
        fmt: 'спринт',
        name: 'Парк Тур I по вело-О',
        type: 'VELO',
        o_site: '00000003'
    },
    {
        id: 'SPB_20040510_1',
        date: '2004-05-10',
        place: 'Кирхгоф',
        name: 'П-во Комитета по образованию СПб',
        map: 'tuutari_2004'
    },
    {
        id: 'SPB_20040605_1',
        date: '2004-06-05',
        endDate: '2004-06-06',
        place: 'Кузьмолово',
        name: 'Чемпионат СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_FOOT'],
        res: 'https://o-site.spb.ru/_races/040606/sprint.zip',
        info: 'Возрастные группы: Спринт: МЖ12, МЖ14, МЖ16, МЖ18, МЖ20, МЖ21Е, МЖ21К, МЖ40, МЖ50 МЖ60; МЖ open (ребенок + родитель, ребенок + тренер, новички).',
        fmt: 'эстафета, спринт',
        o_site: '040606',
        maps: [
            './original_maps/starts/other/kuzmolovo_2004_06_05_omaps.webp',
            './original_maps/starts/other/kuzmolovo_2004_06_06_omaps.webp'
        ]
    },
    {
        id: 'SPB_20040605_2',
        date: '2004-06-05',
        place: 'Кузьмолово',
        name: 'Чемпионат СПб, эстафеты',
        start: ['SPB_CHAMP','SPB_CHAMP_FOOT'],
        res: 'https://o-site.spb.ru/_races/040605/relay.zip',
        info: 'Чемпионат СПб, эстафеты',
        fmt: 'эстафеты',
        o_site: '040605'
    },
    {
        id: 'SPB_20040611_1',
        date: '2004-06-11',
        endDate: '2004-06-13',
        place: 'Орехово',
        name: 'Невский Азимут',
        fmt: 'многодневка',
        start: 'NA',
        o_site: '040611_NA',
        map: ['orekhovo_rakitinskoe_2004','orekhovo_vetrennoe_2004','orekhovo_borkovo_2004']
    },
    {
        id: 'SPB_20040612_1',
        date: '2004-06-12',
        endDate: '2004-06-13',
        place: 'Зеркальный',
        name: 'Red Fox Adventure Race',
        type: 'MULTI',
        res: 'https://o-site.spb.ru/_races/00000012/results.htm',
        info: 'второе издание летнего чемпионата СПб по приключенческим гонкам',
        start: 'RFAR',
        o_site: '00000012'
    },
    {
        id: 'SPB_20040614_1',
        date: '2004-06-14',
        endDate: '2004-06-16',
        place: 'Снегирёвка',
        name: 'Яркий Мир - 2004',
        res: ['https://o-site.spb.ru/_races/040614_YM/YM_results.zip','./files/2004/040614-16s.htm'],
        info: 'традиционная многодневка',
        fmt: 'многодневка',
        start: 'YM',
        o_site: '040614_YM',
        map: ['snegirevka_2004','ym_2004_06_14']
    },
    {
        id: 'SPB_20040617_1',
        date: '2004-06-17',
        endDate: '2004-06-20',
        place: 'Первомайское',
        name: 'Белые Ночи',
        info: 'Старейшая питерская многодневка. Новый район, новые карты. К сожалению, проходит в одни сроки с финской эстафетой Jukola',
        fmt: 'многодневка',
        start: 'WN',
        o_site: '040618_WN',
        map: ['wn_2004_06_19','wn_2004_06_20','pervomayskoe_2004']
    },
    {
        id: 'SPB_20040622_1',
        date: '2004-06-22',
        endDate: '2004-06-24',
        place: 'Кузнечное',
        name: 'Карельские скалы',
        res: 'https://o-site.spb.ru/_races/040622_KS/results.rar',
        info: 'Обычно одна из самых интересных с точки зрения местности и карт многодневок. В этом году снова новый район. Специальная страничка, посвящённая этим соревнованиям: http://ski-o-spb.narod.ru/ks/',
        fmt: 'многодневка',
        start: 'KS',
        o_site: '040622_KS',
        map: ['ks_2004_06_22', 'ks_2004_06_23', 'ks_2004_06_24']
    },
    {
        id: 'SPB_20040703_1',
        date: '2004-07-03',
        place: 'Кавголово',
        name: 'Гонка ориентировщиков',
        type: 'VELO',
        info: 'Мужская дистанция 26 км ( 5 кругов по лыжной трассе ). Женская дистанция 10.4 км ( 2 круга).',
        o_site: '040703',
        split: 'https://o-site.spb.ru/_races/040703/O-Gonka.html',
        map: 'kavgolovo_2004'
    },
    {
        id: 'SPB_20040704_1',
        date: '2004-07-04',
        place: '67км',
        name: '3 этап Кубка Яркого Мира',
        res: 'https://o-site.spb.ru/_races/040704/YM_etap_3.zip',
        start: 'YM_CUP',
        o_site: '040704',
        maps: './original_maps/starts/other/orekhovo_2004_06_04_omaps.webp'
    },
    {
        id: 'SPB_20040710_1',
        date: '2004-07-10',
        endDate: '2004-07-11',
        place: '69км, Пухтолова гора',
        name: 'Чемпионат СПб по MTB-O',
        start: ['SPB_CHAMP','SPB_CHAMP_MTBO'],
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/040710/ChempSPbMTBO.html',
        starters: {'2004-07-10': 45, '2004-07-11': 42},
        finishers: {'2004-07-10': 43, '2004-07-11': 40},
        info: 'Чемпионат Санкт-Петербурга по ориентированию на велосипедах (МТВ-О). Возрастные группы: МЖ14, МЭ, ЖЭ, МЖ40, МЖ-Новички',
        o_site: '040710',
        map: 'pukhtolova_gora_velo_2009'
    },
    {
        id: 'SPB_20040731_1',
        date: '2004-07-31',
        endDate: '2004-08-01',
        place: 'Рощино-Ильичёво-Зеленогорск',
        fmt: '60км или 120км',
        name: 'Три-О-Тлон',
        start: 'TRI_O_TLON',
        type: 'MULTI',
        res: 'https://o-site.spb.ru/_races/tri-o-tlon-2004/results.htm',
        photo: 'http://o-site.spb.ru/gallery.php?id=gallery_TOT2004',
        info: '3-я традиционная мультиспортивная гонка. Участники: команды двойки любого пола. Дистанции: длинная (120км) и техническая (60км).',
        o_site: 'tri-o-tlon-2004'
    },
    {
        id: 'SPB_20040815_1',
        date: '2004-08-15',
        place: 'Токсово, оз Хепоярви',
        name: 'Чемпионат Санкт-Петербурга по MTBO',
        start: ['SPB_CHAMP','SPB_CHAMP_MTBO'],
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/040815/ChempSPbMTBO-klas2.htm',
        starters: 32,
        finishers: 31,
        fmt: 'заданное направление, классическая дистанция',
        o_site: '040815'
    },
    {
        id: 'SPB_20040905_1',
        date: '2004-09-05',
        place: '69км, Чёрный лес',
        name: 'Кубок Яркий Мир, 4 этап',
        info: 'Возрастные группы: МЖ 10 12 14 16 40 50 60 Ж21 М21а М21б',
        fmt: 'средняя дистанция',
        start: 'YM_CUP',
        o_site: '040905',
        split: 'https://o-site.spb.ru/_races/040905/4e-split.zip',
        map: 'sosnovo_black_forest_1986'
    },
    {
        id: 'SPB_20040911_1',
        date: '2004-09-11',
        endDate: '2004-09-12',
        place: 'оз Пасторское',
        name: 'Чемпионат СПБ, классика и средняя',
        start: ['SPB_CHAMP','SPB_CHAMP_FOOT'],
        res: 'https://o-site.spb.ru/_races/040911/resuts_2days.zip',
        info: 'Группы – Первенство - МЖ12,14,16,18,20,40,50,60,21К; Чемпионат – МЖ 21Е',
        o_site: '040911',
        map: 'pastorskoe_mednoe_2009'
    },
    {
        id: 'SPB_20040919_1',
        date: '2004-09-19',
        place: 'Орехово',
        name: 'Фестиваль ВЕЛОПИТЕР-2004',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/040919/mtb-o_VeloPiter.zip',
        fmt: 'выбор',
        o_site: '040919'
    },
    {
        id: 'SPB_20040924_1',
        date: '2004-09-24',
        endDate: '2004-09-28',
        place: 'Зеркальный, Яппиля',
        name: 'Надежда Европы',
        res: 'https://o-site.spb.ru/_races/040924/results_yapilya.rar',
        info: 'традиционные соревнования по спортивному ориентированию для юных спортсменов Надежда Европы, а также соревнования на приз клуба Mile-sport и марафон На холмах Яппиля',
        start: 'EUROPEAN_HOPE',
        o_site: '040924'
    },
    {
        id: 'SPB_20040925_1',
        date: '2004-09-25',
        place: 'Яппиля',
        name: 'Первенство клуба MILE-SPORT',
        res: 'https://o-site.spb.ru/_races/040925/040925.zip',
        info: 'Соревнования личные. Спринт. Старт раздельный. Соревнования проводятся по группам: МЖ10, МЖ12, МЖ14, МЖ16, МЖ18-20,МЖ21, МЖ40',
        o_site: '040925'
    },
    {
        id: 'SPB_20040925_2',
        date: '2004-09-25',
        place: 'Кузнечное',
        name: 'Осенний марш-бросок',
        type: 'TOURISM',
        start: 'MB',
        map: 'kuznechnoe_mb_2004',
        maps: [
            'https://kandid.ru/maps04/p1.jpg',
            'https://kandid.ru/maps04/p2.jpg',
            'https://kandid.ru/maps04/p3.jpg'
        ],
        res: 'https://kandid.ru/?p=5_2004',
        photo: 'https://kandid.ru/?p=4_10',
    },
    {
        id: 'SPB_20040926_1',
        date: '2004-09-26',
        name: 'Марафон На Холмах Яппиля',
        place: 'Яппиля',
        info: 'Удлиненная дистанция, общий старт. электронная отметка «SFR –system».',
        o_site: '040926'
    },
    {
        id: 'SPB_20041003_1', date: '2004-10-03', name: 'Кубок Аничкова дворца', o_site: '041003'
    },
    {
        id: 'SPB_20041003_2',
        date: '2004-10-03',
        name: 'Кубок Яркого Мира-2004, финал',
        info: 'Традиционные соревнования по спортивному ориентированию. Группы МЖ 10,12,14,16,40,50,60; Ж21; М21а,М21б; группа 7-8 лет. Электронная отметка «SFR –system».',
        start: 'YM_CUP',
        o_site: '041003_YM'
    },
    {
        id: 'SPB_20041009_1',
        date: '2004-10-09',
        name: 'XXXIII Соревнования по ночному ориентированию памяти А. Окинчица',
        info: 'Традиционные (33-й выпуск) ночные командные соревнования по ориентированию памяти А. Окинчица',
        start: 'OKINCHITSA',
        o_site: '041009'
    },
    {
        id: 'SPB_20041016_1',
        date: '2004-10-16',
        name: 'Критериум – 18',
        info: 'Соревнование заключается в поочерёдном прохождении небольших дистанций, рассчитанных на прохождение победителем петли за 24-26 минут. Количество петель для мужчин – 4, для женщин – 3. Интервал старта на петли – 40 минут',
        o_site: '00000028'
    },
    {
        id: 'SPB_20041017_1',
        date: '2004-10-17',
        name: '6-этапные эстафеты',
        place: 'Зеленогорск, Дружинное оз',
        info: 'юношеская шестиэтапная эстафета «Jun-80»: участники 1989 – 1994 г.р., не менее двух девушек; сумма возрастов шести участников команды не более 80 лет. смешанная шестиэтапная эстафета «Mix-21»: участники не моложе 1991 г.р.',
        o_site: '041017',
        maps: './original_maps/starts/other/zelik_2004_10_17_omaps.webp',
        map: 'zelenogorsk_druzhinnoe_2002'
    },
    {
        id: 'SPB_20041024_1',
        date: '2004-10-24',
        name: 'Чемпионат СПб, удлинённая дистанция',
        start: ['SPB_CHAMP','SPB_CHAMP_FOOT'],
        info: 'удлиненная дистанция с общего старта с рассеиванием',
        o_site: '041024'
    },
    {
        id: 'SPB_20041030_1',
        date: '2004-10-30',
        place: 'Голубая Дача',
        name: 'Кубок Стоматолога',
        res: 'https://o-site.spb.ru/_races/041030/041030_results.htm',
        starters: 14,
        finishers: 14,
        info: 'Кросс 3-5 км (не стандартный круг, а проще)+ориентирование в заданном направлении (спринт 6км ). Группа Ж -дистанция короче Начало старта в 12.00. Старт раздельный',
        o_site: '041030',
        map: 'golubaya_dacha_1998'
    },
    {
        id: 'SPB_20041031_1',
        date: '2004-10-31',
        place: 'Сосновка',
        name: 'Снежная Тропа, 1 этап',
        start: 'SNOW_WAY',
        res: 'https://o-site.spb.ru/_races/041031/results_etap1.zip',
        info: 'Ориентирование по выбору. Старт общий по группам',
        fmt: 'парковое ориентирование',
        o_site: '041031',
        map: 'sosnovka_2004',
        maps: './original_maps/starts/other/sosnovka_2004_10_31_omaps.webp'
    },
    {
        id: 'SPB_20041114_1',
        date: '2004-11-14',
        place: 'Зеленогорск',
        name: 'Ориентир-19',
        fmt: 'группа АМ — 12,5 км, 17 КП',
        start: 'ORIENTIR',
        res: 'http://gornycross.narod.ru/gk-arch.xls'
    },
    {
        id: 'SPB_20041128_1',
        date: '2004-11-28',
        place: 'Осиновая Роща',
        name: 'Снежная Тропа, 2 этап',
        start: 'SNOW_WAY',
        res: 'https://o-site.spb.ru/_races/041128/results_etap2.zip',
        info: '2 этап Кубка Санкт-Петербурга по парковому ориентированию',
        o_site: '041128',
        map: 'osinovaja_roscha_2018',
        maps: './original_maps/starts/other/osinovaja_roscha_2004_11_28_omaps.webp'
    },
    {
        id: 'SPB_20041226_1',
        date: '2004-12-26',
        place: 'Кузьмолово',
        name: 'Новогодние Эстафеты',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/041226/NY_relay_res.zip',
        info: 'соревнования по ориентированию на маркированной трассе',
        o_site: '041226'
    }
];
