let events2016 = [
    {
        id: 'SPB_20160103_1',
        date: '2016-01-03',
        endDate: '2016-01-10',
        place: 'Цвелодубово, ДОЛ Голубое озеро',
        name: 'УТС Цвелодубово',
        type: 'VELO',
        o_site: '160103-10',
        bulletin: 'https://o-site.spb.ru/_races/160103-10/16010310_info1_UTS.html',
        map: 'tsvelodubovo_winter_2003'
    },
    {
        id: 'SPB_20160109_1',
        date: '2016-01-09',
        name: 'Рождественские старты',
        place: 'Цвелодубово, ДОЛ Голубое озеро',
        reg: 'http://sportident.ru/entry/event_info.php?id=1524',
        res: [
            'https://o-site.spb.ru/_races/160109-10/160109_cvel_rez.htm',
            'https://o-site.spb.ru/_races/160109-10/16010910_cvel_summ.htm',
            'https://o-site.spb.ru/_races/160109-10/160110_cvel_rez.htm'
        ],
        split: 'https://o-site.spb.ru/_races/160109-10/160110_cvel_split.htm',
        owner: 'NW',
        o_site: '160109-10',
        bulletin: 'https://o-site.spb.ru/_races/160109-10/16010910_info3.html',
        endDate: '2016-01-10',
        map: 'tsvelodubovo_winter_2003',
        maps: [
            'https://o-site.spb.ru/_races/160109-10/160109_cvel_map.jpg'
        ]
    },
    {
        id: 'SPB_20160110_1',
        date: '2016-01-10',
        name: 'Рождественский рогейн. 1 этап Кубка Всеволожского района по рогейну',
        place: 'Лемболово',
        fmt: '4',
        type: 'ROGAINE',
        res: [
            'https://o-site.spb.ru/_races/160110/160110_res.html',
            'https://o-site.spb.ru/_races/160110/VR_2016.pdf',
            'https://o-site.spb.ru/_races/160110/VR_rating1.pdf'
        ],
        split: 'https://o-site.spb.ru/_races/160110/160110_split.html',
        o_site: '160110',
        map: 'melnichny_ruchej_rogaine_2016'
    },
    {
        id: 'SPB_20160116_1',
        date: '2016-01-16',
        name: 'Горный кросс-50',
        place: 'Орехово',
        map: 'lembolovo_orekhovo_peski_gk_2026',
        type: 'ROGAINE',
        res: 'https://o-site.spb.ru/_races/160116/160116R_res.pdf',
        split: 'https://o-site.spb.ru/_races/160116/160116R_split.htm',
        start: 'GORNY_CROSS',
        o_site: '160116'
    },
    {
        id: 'SPB_20160123_1',
        date: '2016-01-23',
        endDate: '2016-01-24',
        place: 'Кузьмоловский',
        name: 'XXXVII Зимние соревнования на приз газеты Всеволожские вести',
        type: 'SKI',
        res: ['https://o-site.spb.ru/_races/16012324/160123_res1.html', 'https://o-site.spb.ru/_races/16012324/160124_respr.htm'],
        split: ['https://o-site.spb.ru/_races/16012324/160123_spl1.htm', 'https://o-site.spb.ru/_races/16012324/160124_spl1.htm'],
        video: 'https://www.youtube.com/watch?v=VLLKlFkLhDs',
        start: 'VSEV_VESTI',
        o_site: '16012324',
        bulletin: 'https://o-site.spb.ru/_races/16012324/16012324_info.pdf'
    },
    {
        id: 'SPB_20160128_1',
        date: '2016-01-28',
        endDate: '2016-01-31',
        name: 'Зимний GRANDPRIX среди ветеранов (КИРИШИ)',
        place: 'База отдыха "Мечта", Будогощь',
        type: 'SKI',
        fmt: 'маркированная трасса 0830203811я, комбинация 0830223811я, спринт 0830133811я',
        coord: [59.278816, 32.380589],
        orgeo: 2421,
        endReg: '2016-01-27 23:00'
    },
    {
        id: 'SPB_20160129_1',
        date: '2016-01-29',
        endDate: '2016-01-31',
        place: 'Будогощь',
        fmt: 'маркированная трасса 0830203811я, комбинация 0830223811я, спринт 0830133811я',
        name: 'Чемпионат и п-во Ленинградской обл. по ориентированию на лыжах',
        type: 'SKI',
        coord: [59.278816, 32.380589],
        start: 'LO_CHAMP',
        orgeo: 2420,
        // reg: 'https://orgeo.ru',
        endReg: '2016-01-27 23:00',
        res: [
            'https://o-site.spb.ru/_races/16012931/160129_res.htm',
            'https://o-site.spb.ru/_races/16012931/16012931_kom.xls',
            'https://o-site.spb.ru/_races/16012931/16012931_summa_.pdf',
            'https://o-site.spb.ru/_races/16012931/160130_res.htm',
            'https://o-site.spb.ru/_races/16012931/160131_res.pdf'
        ],
        o_site: '16012931',
        bulletin: 'https://o-site.spb.ru/_races/16012931/16012931_info2.htm',
        map: 'budogosch_svetloe_winter_2024'
    },
    {
        id: 'SPB_20160213_1',
        date: '2016-02-13',
        place: 'Орехово',
        name: 'Чемпионат и Первенство СПб, спринт',
        start: 'SPB_CHAMP',
        type: 'SKI',
        o_reg: 559,
        res: ['https://o-site.spb.ru/_races/160213/160213_res.htm', 'https://o-site.spb.ru/_races/160213/160213_itogres.pdf'],
        split: 'https://o-site.spb.ru/_races/160213/160213_split.htm',
        o_site: '160213',
        bulletin: 'https://o-site.spb.ru/_races/160213/160213_info%203.pdf'
    },
    {
        id: 'SPB_20160214_1',
        date: '2016-02-14',
        place: 'Орехово',
        name: 'Чемпионат и Первенство СПб, масс-старт',
        start: 'SPB_CHAMP',
        type: 'SKI',
        o_reg: 560,
        res: ['https://o-site.spb.ru/_races/160214/160214_res.htm', 'https://o-site.spb.ru/_races/160214/160214_itogres.pdf'],
        split: 'https://o-site.spb.ru/_races/160214/160214_split.htm',
        o_site: '160214',
        bulletin: 'https://o-site.spb.ru/_races/160214/160214_info3.pdf'
    },
    {
        id: 'SPB_20160214_2',
        date: '2016-02-14',
        place: 'Дюны',
        name: 'Кубок Белых Ночей 2015/16, 6 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/151107wn/160214_res.htm',
        split: 'http://o-site.spb.ru/_races/151107wn/160214_split.htm',
        o_site: '151107wn',
        map: 'sestroretsk_tamozhennaya_doroga_2021'
    },
    {
        id: 'SPB_20160215_1',
        date: '2016-02-15',
        place: 'Орехово',
        name: 'IV зимняя Универсиада СПб',
        type: 'SKI',
        res: ['https://o-site.spb.ru/_races/160215_st/160215_res.htm', 'https://o-site.spb.ru/_races/160215_st/160215_res_com.xls'],
        split: 'https://o-site.spb.ru/_races/160215_st/160215_split.htm',
        info: 'Спортсмены, не представившие все необходимые документы в мандатную комиссию, не будут включены в стартовые протоколы и допущены к соревнованиям.',
        o_site: '160215_st',
        bulletin: 'https://o-site.spb.ru/_races/160215_st/160215_info3.pdf'
    },
    {
        id: 'SPB_20160221_1',
        date: '2016-02-21',
        place: 'Сосновка',
        coord: [59.730087, 30.397814],
        name: 'Кубок СПб, Снежная Тропа, 4 этап',
        start: 'SNOW_WAY',
        res: ['https://o-site.spb.ru/_races/160221_st/160221_res.htm', 'https://o-site.spb.ru/_races/160221_st/160221_2itogrez.pdf'],
        split: 'https://o-site.spb.ru/_races/160221_st/160221_split.htm',
        photo: 'http://vk.com/fotografiruy_vse?z=photo-42649628_403107330%2Falbum-42649628_228558137%2Frev',
        o_site: '160221_st',
        orgeo: 2327,
        orgeo_live: true,
        map: 'sosnovka_2014',
        bulletin: 'https://o-site.spb.ru/_races/160221_st/160221_info3.pdf',
        o_gps: 900
    },
    {
        id: 'SPB_20160222_1',
        date: '2016-02-22',
        place: 'Рахья',
        name: 'Всеволожская тропа, 1 этап',
        start: 'VSEVOLOZHSK_WAY',
        o_site: '160222',
        bulletin: 'https://o-site.spb.ru/_races/160222/161211_info.pdf',
        split: 'http://o-site.spb.ru/_races/160222/160222_split.htm',
        map: 'rakhja_south_2007'
    },
    {
        id: 'SPB_20160223_1',
        date: '2016-02-23',
        name: 'Новогодняя Эстафета',
        type: 'SKI',
        o_site: '160223'
    },
    {
        id: 'SPB_20160223_2',
        date: '2016-02-23',
        name: 'Соревнования ко Дню Защитника Отечества',
        place: 'ГБОУ СОШ № 188',
        res: 'https://o-site.spb.ru/_races/160223spr/160223_res.htm',
        split: 'https://o-site.spb.ru/_races/160223spr/160223_split.htm',
        fmt: 'спринт',
        o_site: '160223spr',
        bulletin: 'https://o-site.spb.ru/_races/160223spr/160223_info.pdf'
    },
    {
        id: 'SPB_20160228_1',
        date: '2016-02-28',
        name: 'Чемпионат и Первенство Санкт-Петербурга, лыжная гонка – маркированная трасса',
        start: 'SPB_CHAMP',
        place: 'Ильичёво, Болотная станция',
        type: 'SKI',
        coord: [59.730087, 30.397814],
        res: [
            'https://o-site.spb.ru/_races/160228/160228_res.htm',
            'https://o-site.spb.ru/_races/160228/160228_veterany.pdf',
            'https://o-site.spb.ru/_races/160228/160228_itog.pdf'
        ],
        split: 'https://o-site.spb.ru/_races/160228/160228_split.htm',
        o_site: '160228',
        orgeo: 2327,
        orgeo_live: true,
        bulletin: 'https://o-site.spb.ru/_races/160228/160228_info_31.pdf',
        maps: [
            'https://o-site.spb.ru/_races/160228/Map10000_MT.gif',
            'https://o-site.spb.ru/_races/160228/Map7500_MT1.gif'
        ]
    },
    {
        id: 'SPB_20160306_1',
        date: '2016-03-06',
        name: 'Чемпионат и Первенство Санкт-Петербурга, лыжная гонка - классика',
        start: 'SPB_CHAMP',
        place: 'Ильичёво, Болотная станция',
        type: 'SKI',
        coord: [59.730087, 30.397814],
        reg: 'http://o-reg.spb.ru/',
        res: [
            'https://o-site.spb.ru/_races/160306/160306_res.htm',
            'https://o-site.spb.ru/_races/160306/160306_VETERANY.pdf',
            'https://o-site.spb.ru/_races/160306/160306_itog.pdf'
        ],
        split: 'https://o-site.spb.ru/_races/160306/160306_split.htm',
        o_site: '160306',
        bulletin: 'https://o-site.spb.ru/_races/160306/160306_info3.pdf'
    },
    {
        id: 'SPB_20160306_2',
        date: '2016-03-06',
        place: 'Всеволожск',
        name: 'Всеволожская тропа, 2 этап',
        start: 'VSEVOLOZHSK_WAY',
        o_site: '160222',
        bulletin: 'https://o-site.spb.ru/_races/160222/161211_info.pdf',
        split: 'http://o-site.spb.ru/_races/160222/160306_split.htm'
    },
    {
        id: 'SPB_20160307_1',
        date: '2016-03-07',
        place: 'Голубая Дача',
        name: 'Кубок Белых Ночей 2015/16, 7 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/151107wn/160307_res.htm',
        split: 'http://o-site.spb.ru/_races/151107wn/160307_split.htm',
        o_site: '151107wn',
        map: 'orovo_2019'
    },
    {
        id: 'SPB_20160308_1',
        date: '2016-03-08',
        name: 'Чемпионат и Первенство Санкт-Петербурга, лыжная гонка - лонг',
        start: 'SPB_CHAMP',
        place: 'Ильичёво, Болотная станция',
        type: 'SKI',
        coord: [59.730087, 30.397814],
        reg: 'http://o-reg.spb.ru/',
        res: [
            'https://o-site.spb.ru/_races/160308/160308_res.htm',
            'https://o-site.spb.ru/_races/160308/160308_veterany.pdf',
            'https://o-site.spb.ru/_races/160308/160308_itogres.pdf'
        ],
        split: 'https://o-site.spb.ru/_races/160308/160308_split.htm',
        o_site: '160308',
        o_gps: {
            'М': 923,
            'Ж': 924,
            'М15': 925
        },
        bulletin: 'https://o-site.spb.ru/_races/160308/160308_info_3.pdf'
    },
    {
        id: 'SPB_20160311_1',
        date: '2016-03-11',
        endDate: '2016-03-13',
        name: 'Sprint Camp',
        place: 'СПб',
        res: 'https://o-site.spb.ru/_races/16031113/16031113_itog.pdf',
        split: [
            'https://o-site.spb.ru/_races/16031113/160311_split.htm',
            'https://o-site.spb.ru/_races/16031113/160312_split1.htm',
            'https://o-site.spb.ru/_races/16031113/160312_split2.htm',
            'https://o-site.spb.ru/_races/16031113/160313_split.htm'
        ],
        info: 'серия тренировочных стартов в дисциплине "спринт"',
        o_site: '16031113'
    },
    {
        id: 'SPB_20160312_1',
        date: '2016-03-12',
        place: 'Охта-парк',
        name: 'Кубок Белых Ночей 2015/16, 8 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/151107wn/160312_res.htm',
        split: 'http://o-site.spb.ru/_races/151107wn/160312_split.htm',
        o_site: '151107wn',
        map: 'toksovo_okhta_park_2008'
    },
    {
        id: 'SPB_20160313_1',
        date: '2016-03-13',
        place: 'Павловск, Отдельный парк',
        coord: [59.730087, 30.397814],
        name: 'Кубок СПб, Снежная Тропа, 5 этап',
        start: 'SNOW_WAY',
        o_reg: 570,
        res: [
            'https://orgeo.ru/online/2327?s=5',
            'https://o-site.spb.ru/_races/160313_ST/160313_itogrez.pdf',
            'https://o-site.spb.ru/_races/160313_ST/160313_res.htm'
        ],
        split: 'https://o-site.spb.ru/_races/160313_ST/160313_split.htm',
        info: 'Соревнования проводятся 13 марта 2016 года в Отдельном (Нижнем) парке г.Пушкина. Старт и финиш находятся в восточной части парка вблизи прохода под железной дорогой из пос. Тярлево в парк.',
        o_site: '160313_ST',
        map: 'pushkin_nizhny_2019',
        bulletin: 'https://o-site.spb.ru/_races/160313_ST/160313_info3.pdf',
        o_gps: 932
    },
    {
        id: 'SPB_20160320_1',
        date: '2016-03-20',
        place: 'Сярьги',
        name: 'Weekly Orient, 6 этап',
        start: 'WEEKLY_ORIENT',
        o_site: '150908',
        bulletin: 'http://white-o-nights.ru/wo-8leg/',
        split: 'http://white-o-nights.ru/wp-content/uploads/2016/03/fiinal1.htm',
        map: 'toksovo_okhta_park_2008'
    },
    {
        id: 'SPB_20160326_1',
        date: '2016-03-26',
        name: 'Весенние капели',
        o_site: '160326',
        split: 'https://o-site.spb.ru/_races/160326/160326_res.htm'
    },
    {
        id: 'SPB_20160401_3',
        date: '2016-04-01',
        name: 'Летний Кубок СПб и ЛО',
        info: 'Многоэтапные лично-командные соревнования по спортивному ориентированию «Кубок Санкт-Петербурга и Ленинградской области» проводятся Федерациями спортивного ориентирования Санкт-Петербурга и Ленинградской области с целью развития клубного движения и выявления сильнейших спортсменов-ориентировщиков и сильнейших клубов спортивного ориентирования СПб и ЛО. 1 этап 17.04 «Сосновоборские Дюны», 2-й день, средняя дистанция. Сосновый Бор. Рейтинг. 2 этап 21.05 Чемпионат и Первенство СПб, спринт. Политехнический парк. Рейтинг. 3 этап 29.05 Чемпионат и Первенство СПб, лонг. Симагино. Рейтинг. 4 этап 18.09 Чемпионат и Первенство ЛО, лонг. Петяярви. Рейтинг. 5 этап 25.09 Чемпионат и Первенство СПб, марафон. Яппиля. Рейтинг. 6 этап 01.10 Чемпионат и Первенство СПб, эстафета. Цвелодубово. Рейтинг. 7 этап 16.10 Финал Кубка, средняя дистанция. Выборг. Рейтинг.',
        o_site: 'SPb_LO_Cup_2016',
        // endDate: '2016-10-31'
    },
    {
        id: 'SPB_20160402_1',
        date: '2016-04-02',
        place: 'Дюны',
        name: 'Тренировка от Стрекозаек',
        start: 'STREKOZAIKI',
        o_reg: 580,
        res: 'https://o-site.spb.ru/_races/160402_Streko/160402_res.htm',
        split: 'https://o-site.spb.ru/_races/160402_Streko/160402_split.htm',
        o_site: '160402_Streko',
        bulletin: 'https://o-site.spb.ru/_races/160402_Streko/160402_info.htm'
    },
    {
        id: 'SPB_20160403_1',
        date: '2016-04-03',
        name: 'Весенние капели',
        place: 'Лехтуси',
        o_site: '160326',
        split: 'https://o-site.spb.ru/_races/160326/160403_res.htm',
        map: 'lehtusi_valkijarvi_2016',
        maps: './original_maps/starts/other/lehtusi_2016_04_03_omaps.webp'
    },
    {
        id: 'SPB_20160409_1',
        date: '2016-04-09',
        place: 'карьер Красная Горка',
        split: 'http://o-site.spb.ru/_races/151107wn/160409_split.htm',
        name: 'Кубок Белых Ночей, 9 этап',
        start: 'KBN',
        video: 'https://www.youtube.com/watch?v=37LPeJWQleY',
        map: 'krasnaja_gorka_2016'
    },
    {
        id: 'SPB_20160409_2',
        date: '2016-04-09',
        place: 'ул Рубинштейна',
        name: 'Sprint Tour SPb 2016, 1 этап',
        start: 'SPRINT_TOUR',
        map: '5_uglov_2015',
        o_site: '160409',
        bulletin: 'https://o-site.spb.ru/_races/160409/161008_info.pdf',
        photo: 'https://vk.ru/album-92124592_230362297',
        res: 'https://reg.o-time.ru/race/16067',
        maps: './original_maps/starts/other/rubinshteina_2016_04_09_omaps.webp'
    },
    {
        id: 'SPB_20160410_1',
        date: '2016-04-10',
        place: 'Кузьмоловский',
        name: 'Всеволожская тропа, 3 этап',
        start: 'VSEVOLOZHSK_WAY',
        o_site: '160222',
        bulletin: 'https://o-site.spb.ru/_races/160222/161211_info.pdf',
        split: 'http://o-site.spb.ru/_races/160222/160410_split.htm'
    },
    {
        id: 'SPB_20160412_1',
        date: '2016-04-12',
        place: 'Всеволожск',
        name: 'Weekly Orient, 7 этап',
        start: 'WEEKLY_ORIENT',
        o_site: '150908',
        bulletin: 'http://white-o-nights.ru/wo-8leg/',
        split: 'http://white-o-nights.ru/wp-content/uploads/2016/04/weekly-orient-7-%D1%8D%D1%82%D0%B0%D0%BF-%D1%81%D0%BF%D0%BB%D0%B8%D1%82%D1%8B.htm'
    },
    {
        id: 'SPB_20160417_1',
        date: '2016-04-13',
        place: 'Кронштадт',
        name: 'Sprint Tour SPb 2016, 2 этап',
        start: 'SPRINT_TOUR',
        photo: 'https://vk.ru/album-92124592_230604141',
        o_site: '160409',
        bulletin: 'https://o-site.spb.ru/_races/160409/161008_info.pdf',
        res: 'https://reg.o-time.ru/race/16068',
        map: 'kronshtadt_sobor_2014',
        maps: './original_maps/starts/st/kronshtadt_2016_04_13_st_omaps.webp'
    },
    {
        id: 'SPB_20160414_1',
        date: '2016-04-14',
        place: 'Карабсельки',
        name: 'Кузьмоловские старты, 1 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '160414_KS',
        bulletin: 'https://o-site.spb.ru/_races/160414_KS/161006_info.pdf',
        split: 'https://o-site.spb.ru/_races/160414_KS/160414_res.htm'
    },
    {
        id: 'SPB_20160416_1',
        date: '2016-04-16',
        place: 'Санкт-Петербург, Московский район, стадион гимназии 526, ул. Фрунзе 13',
        name: 'Train for brain',
        reg: 'http://karpelson-asya.timepad.ru/event/295854/',
        info: 'Спортивный праздник с лабиринтами и детскими забегами',
        o_site: '160416'
    },
    {
        id: 'SPB_20160416_2',
        date: '2016-04-16',
        place: 'Эколого-биологический центр, Крестовский пр 19',
        name: 'Вечер встречи ориентировщиков, награждение по итогам зимнего сезона',
        info: 'Время проведения: 18:30-20:30 В программе: 1. Награждение призеров 5-ти дней зимнего чемпионата, список призёров 2. награждение по сумме 5-ти дней в основных детских, юношеских и юниорских группах: ранг по итогам 5 стартов, 3. Награждение призеров Снежной Тропы (13 марта), 4. Награждение тренеров благодарностями Спорткомитета по итогам 2015/16 гг, 5. Культурная программа, слайдшоу, 6. Короткое сообщение по итогам зимнего сезона, 7. Награждение лучших судей. Проходит при поддержке: Санкт-Петербургского городского Дворца творчества юных Компании «RedFox»',
        o_site: '160416FSO'
    },
    {
        id: 'SPB_20160416_3',
        date: '2016-04-16',
        endDate: '2016-04-17',
        name: 'Сосновоборские Дюны',
        start: 'SOSNOVOBORSKY_DUNY',
        place: 'форт Красная горка',
        res: [
            'https://o-site.spb.ru/_races/16041617/160416_res.htm',
            'https://o-site.spb.ru/_races/16041617/160416-17_itog.rar',
            'https://o-site.spb.ru/_races/16041617/160417_res.htm'
        ],
        split: ['https://o-site.spb.ru/_races/16041617/160416_split.htm', 'https://o-site.spb.ru/_races/16041617/160417_split.htm'],
        o_site: '16041617',
        bulletin: 'https://o-site.spb.ru/_races/16041617/16041617_info3.pdf',
        map: 'fort_krasnaja_gorka_2012'
    },
    {
        id: 'SPB_20160416_4',
        date: '2016-04-16',
        place: 'Суоранда',
        name: 'Яркий Кубок 2016, 1 этап',
        res: 'https://o-site.spb.ru/_races/2016YC/160416_res_official.pdf',
        split: 'http://www.o-site.spb.ru/_races/2016YC/160416_split.htm',
        o_site: '2016YC',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#220',
        start: 'YM_CUP',
        map: 'orovo_2019'
    },
    {
        id: 'SPB_20160419_1',
        date: '2016-04-19',
        place: 'Осиновая Роща',
        name: 'Weekly Orient, 8 этап',
        start: 'WEEKLY_ORIENT',
        o_reg: 586,
        res: 'http://white-o-nights.ru/wp-content/uploads/2015/08/Weekly-Orient-1-%D1%8D%D1%82%D0%B0%D0%BF-%D1%80.htm',
        o_site: '150908',
        bulletin: 'http://white-o-nights.ru/wo-8leg/',
        map: 'osinovaja_roscha_2018'
    },
    {
        id: 'SPB_20160420_1',
        date: '2016-04-20',
        place: 'Школа №645',
        name: 'Спортивное ориентирование - в школу, Пушкинский р-н',
        res: ['https://o-site.spb.ru/_races/160420/160420_res_lab.pdf', 'https://o-site.spb.ru/_races/160420/160420_res.xls'],
        split: 'https://o-site.spb.ru/_races/160420/160420_split.htm',
        photo: 'http://yadi.sk/d/t1heyoD3rGitG',
        video: 'https://www.youtube.com/watch?v=0qdrmgTm21E',
        info: 'Проект Федерации Спортивного Ориентирования Санкт-Петербурга, направленный на популяризацию спортивного ориентирования среди школьников. Проходит при поддержке: Комитета по молодежной политике и взаимодействию с общественными организациями Санкт-Петербурга и ОАО "Фацер"',
        o_site: '160420',
        map: 'pushkin_school_645',
        start: 'SCHOOL'
    },
    {
        id: 'SPB_20160420_2',
        date: '2016-04-20',
        place: 'гимназия №92',
        name: 'Sprint Tour SPb 2016, 3 этап',
        start: 'SPRINT_TOUR',
        o_site: '160409',
        bulletin: 'https://o-site.spb.ru/_races/160409/161008_info.pdf',
        res: 'https://reg.o-time.ru/race/16069'
    },
    {
        id: 'SPB_20160421_1',
        date: '2016-04-21',
        place: 'Куялово',
        name: 'Кузьмоловские старты, 2 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '160414_KS',
        bulletin: 'https://o-site.spb.ru/_races/160414_KS/161006_info.pdf',
        map: 'kujalovo_2012'
    },
    {
        id: 'SPB_20160424_1',
        date: '2016-04-24',
        name: 'Чемпионат и Первенство СПб по вело-О, классика',
        place: 'Токсово',
        type: 'VELO',
        o_reg: 579,
        res: ['https://o-site.spb.ru/_races/160425/20160424_klass_perv.pdf', 'https://o-site.spb.ru/_races/160425/20160424_klass_chemp.pdf'],
        split: 'http://100x24.ru/2016/docs/20160424_spl2.htm',
        photo: 'https://o-site.spb.ru/_races/160425/https://goo.gl/photos/ns6eb7Ra1RuSvu2Z6',
        o_site: '160425',
        bulletin: 'http://100x24.ru/2016/docs/20160424_info2.htm',
        start: ['100x24','SPB_CHAMP']
    },
    {
        id: 'SPB_20160424_2',
        date: '2016-04-24',
        name: 'Чемпионат и Первенство СПб по вело-О, спринт',
        place: 'Токсово',
        type: 'VELO',
        o_reg: 578,
        res: ['https://o-site.spb.ru/_races/160424/20160424_spr_perv.pdf', 'https://o-site.spb.ru/_races/160424/20160424_spr_chemp.pdf'],
        split: 'http://100x24.ru/2016/docs/20160424_spl1.htm',
        photo: 'https://o-site.spb.ru/_races/160424/https://goo.gl/photos/ns6eb7Ra1RuSvu2Z6',
        o_site: '160424',
        bulletin: 'http://100x24.ru/2016/docs/20160424_info2.htm',
        start: ['100x24','SPB_CHAMP']
    },
    {
        id: 'SPB_20160424_3',
        date: '2016-04-24',
        place: 'Матокса',
        name: 'Кубок Белых Ночей 2015/16, 10 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/151107wn/160424_res.htm',
        split: 'http://o-site.spb.ru/_races/151107wn/160424_split.htm',
        o_site: '151107wn',
        map: 'garbolovo_sirkkajarvi'
    },
    {
        id: 'SPB_20160426_1',
        date: '2016-04-26',
        place: 'Пушкин, Красносельское шоссе 67',
        name: 'Царскосельский Азимут',
        res: 'https://o-site.spb.ru/_races/160406/160426_res.htm',
        split: 'https://o-site.spb.ru/_races/160406/160426_split.htm',
        o_site: '160406'
    },
    {
        id: 'SPB_20160427_1',
        date: '2016-04-27',
        place: 'шк №559, гимназия №114',
        name: 'Спортивное ориентирование - в школу, Выборгский р-н',
        res: ['https://o-site.spb.ru/_races/160427/160427_res_lab.htm', 'https://o-site.spb.ru/_races/160427/160427_res.htm'],
        split: 'https://o-site.spb.ru/_races/160427/160427_split.htm',
        photo: 'http://yadi.sk/d/ldFfi1Zerrcjd',
        info: 'Проект Федерации Спортивного Ориентирования Санкт-Петербурга, направленный на популяризацию спортивного ориентирования среди школьников. Проходит при поддержке: Комитета по молодежной политике и взаимодействию с общественными организациями Санкт-Петербурга и ОАО "Фацер"',
        owner: 'VYBORG',
        o_site: '160427',
        map: 'school_559_2016',
        start: 'SCHOOL'
    },
    {
        id: 'SPB_20160427_2',
        date: '2016-04-27',
        place: 'Московский р-н',
        name: 'Sprint Tour SPb 2016, 4 этап',
        start: 'SPRINT_TOUR',
        o_site: '160409',
        bulletin: 'https://o-site.spb.ru/_races/160409/161008_info.pdf',
        res: 'https://reg.o-time.ru/race/16070'
    },
    {
        id: 'SPB_20160429_1',
        date: '2016-04-29',
        endDate: '2016-05-06',
        name: 'УТС в Зеркальном',
        place: 'Зеркальный',
        res: ['https://o-site.spb.ru/_races/16050106/160501_res.htm', 'https://o-site.spb.ru/_races/16050106/160503_res.htm'],
        split: ['https://o-site.spb.ru/_races/16050106/160501_split.htm', 'https://o-site.spb.ru/_races/16050106/160503_split.htm'],
        info: 'Фотографии',
        o_site: '16050106'
    },
    {
        id: 'SPB_20160501_1',
        date: '2016-05-01',
        name: 'Горный кросс-51',
        place: 'Луга, Шалово',
        map: 'luga_omchino_gk_2023',
        type: 'ROGAINE',
        fmt: '6, 3',
        link: 'http://gornycross.narod.ru',
        res: 'https://o-site.spb.ru/_races/160501R/160501R_res.pdf',
        split: 'https://o-site.spb.ru/_races/160501R/160501R_split.htm',
        video: 'https://www.youtube.com/watch?v=i8o4hl-1sBA',
        start: 'GORNY_CROSS',
        o_site: '160501R',
        bulletin: 'https://o-site.spb.ru/_races/160501R/160501R_info.pdf'
    },
    {
        id: 'SPB_20160501_2',
        date: '2016-05-01',
        endDate: '2016-05-03',
        name: 'Чемпионат и Первенство Ленинградской области',
        start: 'LO_CHAMP',
        res: 'http://o-time.ru/images/all/w16/footo010516.htm',
        video: 'https://www.youtube.com/watch?v=94YVIw1CBSw',
        o_site: '16050103',
        bulletin: 'https://o-site.spb.ru/_races/16050103/16050103_info.pdf'
    },
    {
        id: 'SPB_20160507_1',
        date: '2016-05-07',
        place: 'Осельки',
        name: 'Кубок Белых Ночей 2015/16, 11 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/151107wn/160507_res.htm',
        split: 'http://o-site.spb.ru/_races/151107wn/160507_split.htm',
        o_site: '151107wn',
        map: 'oselki_2015'
    },
    {
        id: 'SPB_20160508_1',
        date: '2016-05-08',
        place: 'Борисово',
        name: 'Яркий Кубок 2016, 2 этап',
        o_site: '2016YC',
        split: 'http://www.o-site.spb.ru/_races/2016YC/160508_split.htm',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#221',
        start: 'YM_CUP',
        map: 'michurinskoe_2022'
    },
    {
        id: 'SPB_20160509_1',
        date: '2016-05-09',
        place: 'Лемболово',
        name: 'Открытые городские соревнования, посвящённые Дню Победы',
        o_reg: 602,
        res: 'https://o-site.spb.ru/_races/160509_Az/160509_res.htm',
        split: 'https://o-site.spb.ru/_races/160509_Az/160509_split.htm',
        o_site: '160509_Az',
        bulletin: 'https://o-site.spb.ru/_races/160509_Az/160509_info2.htm',
        map: 'lembolovo_2024',
        owner: 'AZIMUT'
    },
    {
        id: 'SPB_20160511_1',
        date: '2016-05-11',
        place: 'Петропавловская крепость',
        name: 'Всемирный День Ориентирования, Петропавловская Крепость',
        o_reg: 603,
        res: ['https://o-site.spb.ru/_races/160411/160511_res_quest.htm', 'https://o-site.spb.ru/_races/160411/160511_res.htm'],
        split: 'https://o-site.spb.ru/_races/160411/160511_split.htm',
        photo: 'https://o-site.spb.ru/_races/160411/160511_res_quest.htm',
        info: 'Международный день ориентирования (World Orienteering Day) Открытый городской военно-спортивный праздник, посвященный 71-й годовщине Победы в Великой Отечественной Войне.',
        video: 'http://vimeo.com/167345355',
        o_site: '160411',
        bulletin: 'https://o-site.spb.ru/_races/160411/160511_info2.pdf'
    },
    {
        id: 'SPB_20160512_1',
        date: '2016-05-12',
        place: 'Осельки',
        name: 'Кузьмоловские старты, 3 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '160414_KS',
        bulletin: 'https://o-site.spb.ru/_races/160414_KS/161006_info.pdf',
        split: 'https://o-site.spb.ru/_races/160414_KS/160512_split.htm',
        map: 'oselki_2015'
    },
    {
        id: 'SPB_20160514_1',
        date: '2016-05-14',
        place: 'Всеволожск',
        name: 'Кубок Всеволожского района по рогейну, 2 этап',
        type: 'ROGAINE',
        reg: 'http://sport-orient.ru/products/sorevnovaniya-po-rogeynu/kvr-2016-vtoroy-etap',
        res: 'https://o-site.spb.ru/_races/160514/160514_res.htm',
        split: 'https://o-site.spb.ru/_races/160514/160514_split.htm',
        fmt: '4',
        o_site: '160514',
        bulletin: 'https://o-site.spb.ru/_races/160514/160514_info2.pdf'
    },
    {
        id: 'SPB_20160514_2',
        date: '2016-05-14',
        name: 'Весенний Марш-бросок',
        place: 'Лемболово',
        type: 'TOURISM',
        video: 'https://www.youtube.com/watch?v=PboTL9iikB4',
        start: 'MB',
        map: 'lembolovo_mb_2016',
        maps: [
            'https://kandid.ru/maps16/VMB2016.jpg'
        ],
        res: 'https://kandid.ru/?p=5_2016',
        split: 'https://kandid.ru/vmb2016s.html',
        photo: 'https://vk.com/album-29327859_227394935',
        bulletin: 'https://kandid.ru/oldrules/vmb2016.pdf',
    },
    {
        id: 'SPB_20160514_3',
        date: '2016-05-14',
        place: 'Матокса',
        name: 'Кубок Белых Ночей 2015/16, 12 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/151107wn/160514_res.htm',
        split: 'http://o-site.spb.ru/_races/151107wn/160514_split.htm',
        o_site: '151107wn',
        map: 'garbolovo_sirkkajarvi'
    },
    {
        id: 'SPB_20160515_1',
        date: '2016-05-15',
        place: 'Ильичёво',
        name: 'Памяти друзей',
        o_reg: 605,
        res: ['https://o-site.spb.ru/_races/160515/160515_res.htm', 'https://o-site.spb.ru/_races/160515/160515_res_kids.htm'],
        split: ['https://o-site.spb.ru/_races/160515/160515_split.htm', 'https://o-site.spb.ru/_races/160515/160515_split_kids.htm'],
        o_site: '160515',
        bulletin: 'https://o-site.spb.ru/_races/160515/160515_info3.htm',
        owner: 'AZIMUT',
        map: 'ilychevo_2016'
    },
    {
        id: 'SPB_20160515_2',
        date: '2016-05-15',
        place: 'Будогощь',
        coord: [59.320827, 32.40831],
        name: 'Соревнования памяти Ю.А.Березюка',
        res: 'https://o-site.spb.ru/_races/160515_B/160515_res.pdf',
        split: 'https://o-site.spb.ru/_races/160515_B/160515_split.htm',
        o_site: '160515_B',
        orgeo: 2705,
        bulletin: 'https://o-site.spb.ru/_races/160515_B/160515_info2.pdf',
        owner: 'EGRV_SRG',
        endReg: '2016-05-10 00:00'
    },
    {
        id: 'SPB_20160518_1',
        date: '2016-05-18',
        place: 'школа №495',
        name: 'Спортивное ориентирование - в школу, Московский р-н',
        start: 'SCHOOL',
        res: ['https://o-site.spb.ru/_races/160518/160518_res_lab.htm', 'https://o-site.spb.ru/_races/160518/160518_res.htm'],
        split: 'https://o-site.spb.ru/_races/160518/160518_split.htm',
        photo: 'https://o-site.spb.ru/_races/160518/160518_res_foto.htm',
        info: 'Проект Федерации Спортивного Ориентирования Санкт-Петербурга, направленный на популяризацию спортивного ориентирования среди школьников. Проходит при поддержке: Комитета по молодежной политике и взаимодействию с общественными организациями Санкт-Петербурга и ОАО "Фацер"',
        o_site: '160518'
    },
    {
        id: 'SPB_20160518_2',
        date: '2016-05-18',
        place: 'ул Замшина',
        name: 'Sprint Tour SPb 2016, 6 этап',
        start: 'SPRINT_TOUR',
        o_site: '160409',
        bulletin: 'https://o-site.spb.ru/_races/160409/161008_info.pdf',
        res: 'https://reg.o-time.ru/race/16072'
    },
    {
        id: 'SPB_20160519_1',
        date: '2016-05-19',
        place: 'Токсово, Охта-парк',
        name: 'Кузьмоловские старты, 4 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '160414_KS',
        bulletin: 'https://o-site.spb.ru/_races/160414_KS/161006_info.pdf',
        split: 'https://o-site.spb.ru/_races/160414_KS/160519_split.htm'
    },
    {
        id: 'SPB_20160521_1',
        date: '2016-05-21',
        place: 'Парк Политехнического Университета',
        name: '58-й летний Чемпионат и Первенство СПб, спринт',
        start: 'SPB_CHAMP',
        res: [
            'https://o-site.spb.ru/_races/160521/160521_res_prv.pdf',
            'https://o-site.spb.ru/_races/160521/160521_res_vet.pdf',
            'https://o-site.spb.ru/_races/160521/160521_res_ch.pdf'
        ],
        split: 'https://o-site.spb.ru/_races/160521/160521_split_.htm',
        photo: 'http://yadi.sk/d/hkJV8vtss2VZM',
        o_site: '160521',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#222',
        bulletin: 'https://o-site.spb.ru/_races/160521/160521_info2-3.htm',
        reskeep: 256,
        map: 'politekh_2022',
        o_gps: {
            'М': 1127,
            'Ж': 1128
        }
    },
    {
        id: 'SPB_20160521_2',
        date: '2016-05-21',
        place: 'Токсово',
        fmt: 'спринт',
        name: 'Чемпионат и первенство ЛО по вело, спринт',
        start: 'LO_CHAMP',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/20160521v/ResultList.htm',
        split: 'https://o-site.spb.ru/_races/20160521v/ResultList_spl.htm',
        info: 'Чемпионат и первенство по ориентированию в дисциплине велокросс, спринт.',
        o_site: '20160521v',
        bulletin: 'https://o-site.spb.ru/_races/20160521v/160521v_info.html'
    },
    {
        id: 'SPB_20160521_3',
        date: '2016-05-21',
        endDate: '2016-05-22',
        name: 'TrailAdventure + Ночной Рогейн',
        place: 'Заходское',
        type: 'ROGAINE',
        res: 'https://o-site.spb.ru/_races/160423/TA210516_res.htm',
        split: 'https://o-site.spb.ru/_races/160423/TA210516_split.htm',
        video: 'https://www.youtube.com/watch?v=dqkLuHNkbiw',
        o_site: '160423',
        bulletin: 'https://o-site.spb.ru/_races/160423/TANR210516.pdf'
    },
    {
        id: 'SPB_20160521_4',
        date: '2016-05-21',
        place: 'оз Вуокса',
        name: 'Весенний водный рогейн',
        type: 'ROGAINE',
        fmt: '18, 16, 8',
        link: 'http://www.multsport.ru',
        map: 'vuoksa_rogaine_2019',
        owner: 'MULTSPORT'
    },
    {
        id: 'SPB_20160522_1',
        date: '2016-05-22',
        name: 'Российский Азимут ЛО',
        place: 'Лесколово, Выборг',
        reg: 'http://o-reg.spb.ru',
        split: ['https://o-site.spb.ru/_races/160522_LO/160522_res1.htm', 'https://o-site.spb.ru/_races/160522_LO/160522_res2.htm'],
        video: 'https://www.youtube.com/watch?v=fh3Gmjc_HS0',
        owner: 'SFSO_LO',
        o_site: '160522_LO',
        o_gps: {
            'М': 1125,
            'Ж': 1126,
            'М16': 1141,
            'Ж16': 1140
        }
    },
    {
        id: 'SPB_20160522_2',
        date: '2016-05-22',
        name: 'Российский Азимут СПб',
        place: 'Пискаревский парк',
        o_reg: 610,
        owner: 'SFSO_SPB',
        o_site: '160522',
        bulletin: 'https://o-site.spb.ru/_races/160522/160522_info1_spb.pdf',
        map: 'piskarevsky_2012'
    },
    {
        id: 'SPB_20160525_1',
        date: '2016-05-25',
        name: 'Sprint Tour SPb 2016, 7 этап',
        place: 'Нарвская',
        start: 'SPRINT_TOUR',
        map: 'narvskaya_2016',
        res: 'https://reg.o-time.ru/race/16073'
    },
    {
        id: 'SPB_20160526_1',
        date: '2016-05-26',
        place: 'Токсово',
        name: 'Кузьмоловские старты, 5 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '160414_KS',
        bulletin: 'https://o-site.spb.ru/_races/160414_KS/161006_info.pdf',
        split: 'https://o-site.spb.ru/_races/160414_KS/160526_split.htm'
    },
    {
        id: 'SPB_20160528_1',
        date: '2016-05-28',
        name: 'Горный кросс-52',
        place: 'Кузнечное',
        map: 'kuznechnoe_2009',
        type: 'ROGAINE',
        fmt: '24, 8, 3',
        link: 'http://gornycross.narod.ru',
        res: 'https://o-site.spb.ru/_races/260528R/160528R_res.pdf',
        split: 'https://o-site.spb.ru/_races/260528R/160528R_split.htm',
        video: 'https://www.youtube.com/watch?v=IjY_bhTJSgI',
        start: 'GORNY_CROSS',
        o_site: '260528R',
        bulletin: 'https://o-site.spb.ru/_races/260528R/160528R_info.pdf'
    },
    {
        id: 'SPB_20160528_2',
        date: '2016-05-28',
        name: 'Кубок Белых Ночей - 2015/16',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/151107wn/160528_res.htm',
        split: 'http://o-site.spb.ru/_races/151107wn/160528_split.htm',
        o_site: '151107wn',
        map: 'garbolovo_sirkkajarvi'
    },
    {
        id: 'SPB_20160528_4',
        date: '2016-05-28',
        place: 'Мельниково',
        name: 'BikeAdventure',
        type: ['ROGAINE', 'VELO'],
        link: 'https://vk.com/bikeadventure',
        res: [
            'https://www.bikeadventure.ru/arhiv/arhiv-2016-1.php',
            'https://www.bikeadventure.ru/upload/files/arhiv-2016-1/BA2016r.htm'
        ],
        photo: [
            'https://vk.com/album-30311715_230913976',
            'https://www.bikeadventure.ru/photo-gallery/?PAGE_NAME=section&SECTION_ID=33'
        ],
        video: 'https://www.youtube.com/watch?v=RC114NyDPPA',
        map: 'melnikovo_ba_2016',
        start: 'BA',
        maps: [
            'https://www.bikeadventure.ru/upload/files/arhiv-2016-1/BA2016_karta.png'
        ],
        split: 'https://www.bikeadventure.ru/upload/files/arhiv-2016-1/BA2016s.htm',
        bulletin: 'https://www.bikeadventure.ru/upload/files/arhiv-2016-1/BA2016_polojenie.pdf',
    },
    {
        id: 'SPB_20160529_1',
        date: '2016-05-29',
        place: 'Симагино',
        name: '58-й летний Чемпионат и Первенство СПб, лонг',
        start: 'SPB_CHAMP',
        res: [
            'https://o-site.spb.ru/_races/160529/160529_res_perv.pdf',
            'https://o-site.spb.ru/_races/160529/160529_res_vet.pdf',
            'https://o-site.spb.ru/_races/160529/160529_res_champ.pdf'
        ],
        split: 'https://o-site.spb.ru/_races/160529/160529_split.htm',
        o_site: '160529',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#223',
        reskeep: 244,
        bulletin: 'https://o-site.spb.ru/_races/160529/160529_info2.pdf',
        o_gps: {
            'М': 1150,
            'Ж': 1151
        },
        map: 'ilychevo-simagino_2015'
    },
    {
        id: 'SPB_20160529_2',
        date: '2016-05-29',
        place: 'Лемболово',
        name: 'Слингорогейн',
        type: 'ROGAINE',
        video: 'https://www.youtube.com/watch?v=s1qIQFxYzyQ'
    },
    {
        id: 'SPB_20160601_1',
        date: '2016-06-01',
        place: 'Пискаревский парк',
        name: 'Sprint Tour SPb 2016, 8 этап',
        start: 'SPRINT_TOUR',
        o_site: '160409',
        bulletin: 'https://o-site.spb.ru/_races/160409/161008_info.pdf',
        res: 'https://reg.o-time.ru/race/16074',
        map: 'piskarevsky_2012'
    },
    {
        id: 'SPB_20160602_1',
        date: '2016-06-02',
        place: 'Медное оз',
        name: 'Кузьмоловские старты, 6 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '160414_KS',
        bulletin: 'https://o-site.spb.ru/_races/160414_KS/161006_info.pdf',
        split: 'https://o-site.spb.ru/_races/160414_KS/160602_res.htm',
        map: 'pastorskoe_mednoe_2009'
    },
    {
        id: 'SPB_20160604_1',
        date: '2016-06-04',
        endDate: '2016-06-05',
        name: 'Выборгская тройка',
        start: 'VYBORGSKY_TROIKA',
        place: 'Выборг',
        res: [
            'https://o-site.spb.ru/_races/16060405VT/160605_res.pdf',
            'https://o-site.spb.ru/_races/16060405VT/160604_rez.htm',
            'https://o-site.spb.ru/_races/16060405VT/160604-05_sum.htm',
            'https://o-site.spb.ru/_races/16060405VT/160605_night_rez.htm',
            'https://o-site.spb.ru/_races/16060405VT/160605_day_rez.htm'
        ],
        split: [
            'https://o-site.spb.ru/_races/16060405VT/160604_split.htm',
            'https://o-site.spb.ru/_races/16060405VT/160605_night_split.htm',
            'https://o-site.spb.ru/_races/16060405VT/160605_day_split.htm'
        ],
        video: 'https://www.youtube.com/watch?v=Xe47MvA0hBc',
        owner: ['VYBORG','NW'],
        o_site: '16060405VT',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#224',
        o_gps: {
            '4-М': 1178,
            '4-Ж': 1179,
            '5-М': 1180,
            '5-Ж': 1181,
            '4-М16': 1185
        }
    },
    {
        id: 'SPB_20160608_1',
        date: '2016-06-08',
        name: 'Sprint Tour SPb 2016, 9 этап',
        place: 'Оккервиль',
        start: 'SPRINT_TOUR',
        map: 'school_332_2013',
        o_site: '160409',
        bulletin: 'https://o-site.spb.ru/_races/160409/161008_info.pdf',
        res: 'https://reg.o-time.ru/race/16075'
    },
    {
        id: 'SPB_20160609_1',
        date: '2016-06-09',
        endDate: '2016-06-13',
        place: 'Койриноя',
        name: 'Red Fox Adventure Race',
        type: 'MULTI',
        start: 'RFAR',
        region: 'KARELIA'
    },
    {
        id: 'SPB_20160610_1',
        date: '2016-06-10',
        endDate: '2016-06-12',
        name: 'Чемпионат Прибалтики',
        place: 'Пыльва, Эстония',
        region: 'ESTONIA',
        o_site: '16061012'
    },
{
        id: 'SPB_20160610_2',
        date: '2016-06-10',
        endDate: '2016-06-16',
        name: 'Фестиваль «Белые Ночи»',
        place: 'Первомайское',
        res: ['https://o-site.spb.ru/_races/16061016/16061016_res-official.zip', 'https://o-site.spb.ru/_races/16061016/summ-3.pdf'],
        split: [
            'https://o-site.spb.ru/_races/16061016/160610_split.htm',
            'https://o-site.spb.ru/_races/16061016/160611_split.htm',
            'https://o-site.spb.ru/_races/16061016/160612_split.htm',
            'https://o-site.spb.ru/_races/16061016/160613bond_split.htm',
            'https://o-site.spb.ru/_races/16061016/160613v_split.htm',
            'https://o-site.spb.ru/_races/16061016/160613s_split.htm',
            'https://o-site.spb.ru/_races/16061016/160614_split.htm',
            'https://o-site.spb.ru/_races/16061016/160615_split.htm',
            'https://o-site.spb.ru/_races/16061016/160616_split.htm'
        ],
        start: ['WN','YM'],
        o_site: '16061016',
        bulletin: 'https://o-site.spb.ru/_races/16061016/16061016_info.pdf',
        map: ['wn_2016_06_12', 'ym_2016_06_13', 'ym_2016_06_14', 'ym_2016_06_15', 'ym_2016_pervomayskoe_klassika2']
    },
    {
        id: 'SPB_20160613_1',
        date: '2016-06-13',
        place: 'Первомайское',
        name: 'Яркий Кубок 2016, 3 этап',
        o_site: '2016YC',
        split: 'http://www.o-site.spb.ru/_races/2016YC/160613s_split.htm',
        start: 'YM_CUP',
        map: 'pervomayskoe_2021'
    },
    {
        id: 'SPB_20160617_1',
        date: '2016-06-17',
        endDate: '2016-06-19',
        place: 'Первомайское',
        name: 'Невский Азимут',
        o_reg: 609,
        res: [
            'https://o-site.spb.ru/_races/16061719_/160617_res_.htm',
            'https://o-site.spb.ru/_races/16061719_/160618_res.htm',
            'https://o-site.spb.ru/_races/16061719_/160619_res_gand.htm',
            'https://o-site.spb.ru/_races/16061719_/160619_res_ut.htm'
        ],
        split: ['https://o-site.spb.ru/_races/16061719_/160617_split_.htm', 'https://o-site.spb.ru/_races/16061719_/160618_split.htm'],
        start: 'NA',
        o_site: '16061719_',
        bulletin: 'https://o-site.spb.ru/_races/16061719_/16061719_info1_2.htm',
        map: ['na_2016_06_17', 'na_2016_pervomayskoe', 'na_2016_06_19']
    },
    {
        id: 'SPB_20160628_1',
        date: '2016-06-28',
        place: 'Ржевский л/п',
        name: 'Ржевская тропа здоровья, 1 этап',
        res: 'http://www.o-site.spb.ru/_races/160628/160628_res.htm',
        o_site: '160628',
        bulletin: 'https://o-site.spb.ru/_races/160628/160824_info.pdf',
        map: 'rzhevsky_2024'
    },
    {
        id: 'SPB_20160702_1',
        date: '2016-07-02',
        endDate: '2016-07-03',
        place: 'Сосново',
        name: 'Чемпионат России по рогейну',
        type: 'ROGAINE',
        reg: 'http://sport-orient.ru/products/sorevnovaniya-po-sportivnomu-orientirovaniyu/championat-rossii-po-rogeynu-v-sosnovo-13-07-2016',
        info: 'Формат соревнований: - 24 часа бегом – чемпионат России. - 8 часов бегом – открытое первенство Санкт-Петербурга. - 6 часов на велосипеде – 3 этап кубка Всеволожского района. Победители: MO (абс.): Олег Калинин, Константин Соловьёв («Волга-Урал») — 239; WO: Анна Бурлинова, Наталья Зимина; XO: Юрий Агафонцев, Анастасия Галитарова. Команд — 94, участников — 205.',
        start: 'RRC',
        o_site: '16070203',
        bulletin: [
            // 'https://www.multsport.ru/starts/rus-run-rogaine-2016/bulletin-1.html'
            // 'https://www.multsport.ru/images/rogRus16/bulletin-2.pdf'
            // 'https://www.multsport.ru/starts/rus-run-rogaine-2016/technical-information.html'
            'http://www.multsport.ru/starts/rus-run-rogaine-2016/bulletin-2.html'
        ],
        map: 'zaporozhskoe_2016',
        link: [
            'https://www.multsport.ru/starts/rus-run-rogaine-2016/',
            'https://rogaining.ru/news/rrc2016-bulletin1',
            'https://rogaining.ru/news/rrc2016-results',
            'https://rogaining.ru/news/rrc2016-region-team-results',
            'https://www.multsport.ru/news/13-russian-championship-rogaining-results.html'
            // 'http://sport-orient.ru/wp-content/uploads/2016/03/Bulletin----1-Championship-of-Russia-2016-.pdf' // недоступна
        ],
        res: [
            'https://www.multsport.ru/images/rogRus16/Rezult-24.pdf',
            'https://www.multsport.ru/starts/rus-run-rogaine-2016/results.html',
            'https://www.multsport.ru/images/rogRus16/Rezult-8.pdf',
            'https://www.multsport.ru/images/rogRus16/Rezult-6.pdf'
        ],
        split: 'https://www.multsport.ru/images/rogRus16/split.htm',
        maps: ['https://www.multsport.ru/images/rogRus16/map.jpg'],
        photo: [
            'https://vk.com/album-8292013_234426312',
            'https://vk.com/album156678794_233524022'
        ],
        gps: 'https://sembruk.github.io/rrc_run2016/results.html',
        coord: [60.534233, 30.354958],
        planner: ['DMNTV_P','KUOKNN_A'],
        fmt: '24, 8, 6 вело'
    },
    {
        id: 'SPB_20160703_1',
        date: '2016-07-03',
        place: 'Мельничный ручей',
        name: 'Яркий Кубок 2016, 4 этап',
        o_site: '2016YC',
        split: 'http://www.o-site.spb.ru/_races/2016YC/160703_split.htm',
        start: 'YM_CUP',
        map: 'vsevolozhsk_zhdanovskie_oz_2014'
    },
    {
        id: 'SPB_20160708_1',
        date: '2016-07-08',
        place: 'Ржевский л/п',
        name: 'Ржевская тропа здоровья, 2 этап',
        res: 'https://www.o-site.spb.ru/_races/160628/160708_res.htm',
        o_site: '160628',
        bulletin: 'https://o-site.spb.ru/_races/160628/160824_info.pdf',
        map: 'rzhevsky_2024'
    },
    {
        id: 'SPB_20160709_1',
        date: '2016-07-09',
        endDate: '2016-07-10',
        place: 'Барышево',
        name: 'Летнее первенство клуба Белые Ночи',
        res: [
            'https://o-site.spb.ru/_races/16071011/160709_res.htm',
            'https://o-site.spb.ru/_races/16071011/160710_res.htm',
            'https://o-site.spb.ru/_races/16071011/160710_summ.htm'
        ],
        split: ['https://o-site.spb.ru/_races/16071011/160709_split.htm', 'https://o-site.spb.ru/_races/16071011/160710_split.htm'],
        map: 'baryshevo_2015',
        start: 'WN',
        o_site: '16071011',
        bulletin: 'https://o-site.spb.ru/_races/16071011/16070910_info.pdf'
    },
    {
        id: 'SPB_20160709_2',
        date: '2016-07-09',
        place: 'Всеволожский район',
        name: 'Велорогейн «100 за 24» - 3 этап кубка Всеволожского района',
        start: '100x24',
        type: 'ROGAINE',
        fmt: '3-4',
        link: 'http://gornycross.narod.ru'
    },
    {
        id: 'SPB_20160723_1',
        date: '2016-07-23',
        name: 'Велорогейн 100x24, 4 этап кубка Всеволожского района',
        place: 'Орехово',
        type: 'ROGAINE',
        o_reg: 615,
        bulletin: 'http://100x24.ru/2016/docs/20160709_bull.htm',
        o_site: '160709',
        start: '100x24',
        maps: [
            'https://100x24.ru/2016/maps/100x24_2016_mtbo.png'
        ]
    },
    {
        id: 'SPB_20160723_2',
        date: '2016-07-23',
        place: 'Ильичёво, Болотная станция',
        name: 'Открытая тренировка №2',
        o_reg: 622,
        res: 'https://o-site.spb.ru/_races/160716_tren/160723_res.htm',
        split: 'https://o-site.spb.ru/_races/160716_tren/160723_split.htm',
        o_site: '160716_tren',
        bulletin: 'https://o-site.spb.ru/_races/160716_tren/160723_info.htm',
        map: 'bolotnaya_station_2019'
    },
    {
        id: 'SPB_20160723_3',
        date: '2016-07-23',
        place: 'Ленинградская обл.',
        name: 'MatrasOFF Race',
        type: 'MULTI',
        fmt: '9 часов бег и вело',
        link: 'www.multsport.ru',
        owner: 'MULTSPORT'
    },
    {
        id: 'SPB_20160730_1',
        date: '2016-07-30',
        place: 'Моторное, Воробьёвы оз',
        name: 'RedFox мультирогейн, RedFox мульти-kids',
        start: 'RFAR',
        type: ['MULTI', 'ROGAINE'],
        o_reg: 620,
        res: [
            'https://adventure-race.redfox.ru/archive/archive_2016/',
            'https://o-site.spb.ru/_races/160731/160730_res.htm',
            'https://o-site.spb.ru/_races/160731/160730_res_kids_.htm'
        ],
        split: ['https://o-site.spb.ru/_races/160731/160730_split.htm', 'https://o-site.spb.ru/_races/160731/160730_split_kids_.htm'],
        photo: 'http://new.vk.com/album-33130354_234334134',
        video: ['https://www.youtube.com/watch?v=E11GBoQ_QXE','https://www.youtube.com/watch?v=Y7DoWN7Uz_A'],
        info: 'Рогейн в мультиспортивном формате. Участникам предлагаются следующие форматы: «MR-4» мультирогейн в формате 4 часа, «MR-2» мультирогейн в формате 2 часа, «Kids 9-11» (дети от 9 до 11 лет), «Kids 12-14» (дети от 12 до 14 лет).',
        fmt: '4, 2',
        o_site: '160731',
        map: 'pitkaranta_rfar_2016'
    },
    {
        id: 'SPB_20160730_2',
        date: '2016-07-30',
        endDate: '2016-07-31',
        name: 'Фестиваль Ладожский ориентир',
        place: 'Мичуринское',
        res: [
            'https://o-site.spb.ru/_races/16073031/20160730_rez.htm',
            'https://o-site.spb.ru/_races/16073031/20160731_rez.htm',
            'https://o-site.spb.ru/_races/16073031/2016073031_sum.htm'
        ],
        split: ['https://o-site.spb.ru/_races/16073031/20160730_spl.htm', 'https://o-site.spb.ru/_races/16073031/20160731_spl.htm'],
        info: 'Открытые соревнования по спортивному ориентированию в рамках Фестиваля неолимпийских и национальных видов спорта Ленинградской области «Ладожский ориентир» с участием соотечественников, проживающих за рубежом.',
        o_site: '16073031',
        bulletin: 'https://o-site.spb.ru/_races/16073031/16073031_info.pdf'
    },
    {
        id: 'SPB_20160731_1',
        date: '2016-07-31',
        place: 'Воробьёво оз',
        name: 'Летний Кубок клуба Белые Ночи',
        o_reg: 623,
        res: 'https://o-site.spb.ru/_races/160731_WN/160731_res.htm',
        split: 'https://o-site.spb.ru/_races/160731_WN/160731_split.htm',
        info: 'Соревнования проводятся по НОВОЙ КАРТЕ!',
        map: 'vorobjevo_2024',
        start: 'WN',
        o_site: '160731_WN',
        bulletin: 'https://o-site.spb.ru/_races/160731_WN/160731_info.pdf'
    },
    {
        id: 'SPB_20160806_1',
        date: '2016-08-06',
        endDate: '2016-08-07',
        name: 'MatrasOFF Race',
        type: ['MULTI', 'ROGAINE'],
        reg: 'http://www.multsport.ru/starts/matrasoff-race-2016/registration.html',
        fmt: '8',
        owner: 'MULTSPORT',
        o_site: '160807'
    },
    {
        id: 'SPB_20160813_1',
        date: '2016-08-13',
        place: 'Токсово',
        name: '4 этап Кубка Всеволожского района',
        type: 'ROGAINE',
        fmt: '3-4',
        link: 'www.multsport.ru'
    },
    {
        id: 'SPB_20160815_1',
        date: '2016-08-15',
        name: 'Соревнования ветеранов',
        place: 'Токсово, Зубровник',
        reg: 'http://o-reg.spb.ru',
        o_site: '160815',
        bulletin: 'https://o-site.spb.ru/_races/160815/160815_info.pdf',
        split: 'https://o-site.spb.ru/_races/160815/160815_split.htm'
    },
    {
        id: 'SPB_20160824_1',
        date: '2016-08-24',
        name: 'Ржевская тропа здоровья, 4 этап',
        place: 'СК Арена',
        res: 'https://o-site.spb.ru/_races/160628/160824_res.pdf',
        o_site: '160628',
        bulletin: 'https://o-site.spb.ru/_races/160628/160824_info.pdf'
    },
    {
        id: 'SPB_20160820_1',
        date: '2016-08-20',
        place: 'Яппиля',
        name: 'Яркий Кубок 2016, 5 этап',
        o_site: '2016YC',
        split: 'http://www.o-site.spb.ru/_races/2016YC/160820_split.htm',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#226',
        start: 'YM_CUP'
    },
    {
        id: 'SPB_20160821_1',
        date: '2016-08-21',
        place: 'Яппиля',
        name: 'Яркий Кубок 2016, 6 этап',
        o_site: '2016YC',
        split: 'http://www.o-site.spb.ru/_races/2016YC/160821_split.htm',
        start: 'YM_CUP'
    },
    {
        id: 'SPB_20160827_1',
        date: '2016-08-27',
        name: 'History Race',
        type: 'ROGAINE',
        reg: 'http://x-race.info/calendar/67459/request/',
        res: 'https://o-site.spb.ru/_races/160827/HR2016_res.pdf',
        o_site: '160827',
        o_gps: 1354
    },
    {
        id: 'SPB_20160827_2',
        date: '2016-08-27',
        place: 'Токсово, оз Светлое',
        name: 'Зелёный змей',
        res: 'https://o-site.spb.ru/_races/160827_ZZ/160827_res.htm',
        info: 'Ориентирование в заданном направлении по спец. условиям',
        start: 'GS',
        o_site: '160827_ZZ',
        bulletin: 'https://o-site.spb.ru/_races/160827_ZZ/160827_info.htm',
        map: 'gs_2016_08_27'
    },
    {
        id: 'SPB_20160828_1',
        date: '2016-08-28',
        place: 'Васкелово',
        name: 'Памяти Димы Фатидинова',
        o_reg: 627,
        res: 'https://o-site.spb.ru/_races/160828_/160828_res.htm',
        split: 'https://o-site.spb.ru/_races/160828_/160828_split.htm',
        o_site: '160828_',
        bulletin: 'https://o-site.spb.ru/_races/160828_/160828_info.PDF'
    },
    {
        id: 'SPB_20160831_1',
        date: '2016-08-31',
        place: 'Серебряный пруд',
        name: 'Sprint Tour SPb 2016, 10 этап',
        start: 'SPRINT_TOUR',
        o_site: '160409',
        bulletin: 'https://o-site.spb.ru/_races/160409/161008_info.pdf',
        res: 'https://reg.o-time.ru/race/16076',
        map: 'serebrjany_prud_2016'
    },
    {
        id: 'SPB_20160901_1',
        date: '2016-09-01',
        place: 'Кузьмолово',
        name: 'Кузьмоловские старты, 7 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '160414_KS',
        bulletin: 'https://o-site.spb.ru/_races/160414_KS/161006_info.pdf',
        split: 'https://o-site.spb.ru/_races/160414_KS/160901_res.htm'
    },
    {
        id: 'SPB_20160903_1',
        date: '2016-09-03',
        place: 'оз Хепоярви',
        name: 'Яркий Кубок 2016, 7 этап',
        res: 'https://o-site.spb.ru/_races/2016YC/160903_res_official.zip',
        split: 'http://www.o-site.spb.ru/_races/2016YC/160903_split.htm',
        o_site: '2016YC',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#227',
        start: 'YM_CUP'
    },
    {
        id: 'SPB_20160904_1',
        date: '2016-09-04',
        name: 'Открытый старт в Вартемягах',
        place: 'Вартемяги',
        reg: 'http://o-reg.spb.ru/',
        o_site: '160904_tren',
        bulletin: 'https://o-site.spb.ru/_races/160904_tren/160904_info.pdf',
        split: 'https://o-site.spb.ru/_races/160904_tren/160904_split.htm'
    },
    {
        id: 'SPB_20160907_1',
        date: '2016-09-07',
        place: 'Удельная',
        name: 'Sprint Tour SPb 2016, 11 этап',
        start: 'SPRINT_TOUR',
        o_site: '160409',
        bulletin: 'https://o-site.spb.ru/_races/160409/161008_info.pdf',
        res: 'https://reg.o-time.ru/race/16077',
        map: 'udelnaya_2015'
    },
    {
        id: 'SPB_20160908_1',
        date: '2016-09-08',
        place: 'Токсово, Малиновая гора',
        name: 'Кузьмоловские старты, 8 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '160414_KS',
        bulletin: 'https://o-site.spb.ru/_races/160414_KS/161006_info.pdf',
        split: 'https://o-site.spb.ru/_races/160414_KS/160908_split.htm',
        map: 'toksovo_malinovaya_gora_2013'
    },
    {
        id: 'SPB_20160911_1',
        date: '2016-09-11',
        place: 'Журавки, Симагино',
        name: 'Классика Белых Ночей',
        o_reg: 633,
        res: ['https://o-site.spb.ru/_races/160911_T/160911_res.htm', 'https://o-site.spb.ru/_races/160911_T/160911_res_osn.htm'],
        split: 'https://o-site.spb.ru/_races/160911_T/160911_split.htm',
        info: '7-е традиционные соревнования "Классика Белых Ночей" на призы компании "Триколор"',
        owner: 'WN',
        o_site: '160911_T',
        bulletin: 'https://o-site.spb.ru/_races/160911_T/160911_info.pdf'
    },
    {
        id: 'SPB_20160914_1',
        date: '2016-09-14',
        place: 'Муринский ручей',
        name: 'Sprint Tour SPb 2016, 12 этап',
        start: 'SPRINT_TOUR',
        o_site: '160409',
        bulletin: 'https://o-site.spb.ru/_races/160409/161008_info.pdf',
        res: 'https://reg.o-time.ru/race/16078'
    },
    {
        id: 'SPB_20160915_1',
        date: '2016-09-15',
        place: 'Вартемяги',
        name: 'Кузьмоловские старты, 9 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '160414_KS',
        bulletin: 'https://o-site.spb.ru/_races/160414_KS/161006_info.pdf',
        split: 'https://o-site.spb.ru/_races/160414_KS/160915_split.htm'
    },
    {
        id: 'SPB_20160917_1',
        date: '2016-09-17',
        place: 'Петяярви',
        name: 'Чемпионат и Первенство ЛО, эстафета',
        start: 'LO_CHAMP',
        o_reg: 636,
        res: [
            'https://o-site.spb.ru/_races/160917/160917_res.htm',
            'https://o-site.spb.ru/_races/160917/160917_res_prv_.pdf',
            'https://o-site.spb.ru/_races/160917/160917_res_ch_.pdf'
        ],
        fmt: 'эстафета 2х',
        o_site: '160917',
        bulletin: 'http://o-site.spb.ru/_races/160918/16091718_info_.pdf'
    },
    {
        id: 'SPB_20160917_2',
        date: '2016-09-17',
        name: 'Чемпионат и первенство по спортивному ориентированию - спорт глухих',
        place: 'Пухтолова гора',
        res: ['https://o-site.spb.ru/_races/160917_gl/160917_klas.pdf', 'https://o-site.spb.ru/_races/160917_gl/160917_sprint%20(1).pdf'],
        split: ['https://o-site.spb.ru/_races/160917_gl/160917_SPLIT_KL.htm', 'https://o-site.spb.ru/_races/160917_gl/160917_SPLIT_SPRINT.htm'],
        info: '17 сентября 2016 г. в урочище Пухтолова гора пройдет Чемпионат и первенство по спортивному ориентированию - спорт глухих. В программе дисциплины "спринт" с 11:00 и "классика" с 13:30. Для младших школьников будет подготовлен "лабиринт на местности". Приглашаются все желающие, которые могут стартовать по желанию на дистанциях классики А, В, С, ДТР через 45 мин. после основных групп. Предварительная заявка через o-reg.spb.ru до 13 сентября включительно.',
        o_site: '160917_gl',
        map: 'pukhtolova_gora_2009'
    },
    {
        id: 'SPB_20160918_1',
        date: '2016-09-18',
        place: 'Петяярви',
        name: 'Чемпионат и Первенство ЛО, классика',
        start: 'LO_CHAMP',
        o_reg: 637,
        res: [
            'https://o-site.spb.ru/_races/160918/160918_res_.htm',
            'https://o-site.spb.ru/_races/160918/160918_res_prv_.pdf',
            'https://o-site.spb.ru/_races/160918/160918_res_ch_.pdf'
        ],
        split: 'https://o-site.spb.ru/_races/160918/160918_split.htm',
        o_site: '160918',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#228',
        bulletin: 'https://o-site.spb.ru/_races/160918/16091718_info_.pdf'
    },
    {
        id: 'SPB_20160921_1',
        date: '2016-09-21',
        place: 'Выборгский ДДЮТ',
        name: 'Sprint Tour SPb 2016, 13 этап',
        start: 'SPRINT_TOUR',
        o_site: '160409',
        bulletin: 'https://o-site.spb.ru/_races/160409/161008_info.pdf',
        res: 'https://reg.o-time.ru/race/16079',
        map: 'vyborgsky_ddjut_2017'
    },
    {
        id: 'SPB_20160922_1',
        date: '2016-09-22',
        place: 'Вартемяги (юг)',
        name: 'Кузьмоловские старты, 10 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '160414_KS',
        bulletin: 'https://o-site.spb.ru/_races/160414_KS/161006_info.pdf'
    },
    {
        id: 'SPB_20160924_1',
        date: '2016-09-24',
        name: 'Лемболовский Мемориал',
        place: 'Лемболово',
        o_site: '16092425',
        map: 'lembolovo_2024'
    },
    {
        id: 'SPB_20160924_2',
        date: '2016-09-24',
        place: 'Васкелово',
        name: 'Чемпионат СПб среди студентов ВУЗов',
        start: 'SPB_CHAMP',
        o_reg: 640,
        res: ['https://o-site.spb.ru/_races/160924_V/160924_rez.htm', 'https://o-site.spb.ru/_races/160924_V/160924_res_com.xls'],
        split: 'https://o-site.spb.ru/_races/160924_V/160924_splits.htm',
        info: 'Внимание участников!!! Все, кто не прошел мандатную комиссию, будут стартовать вне протоколов Чемпионата ВУЗов на общих основаниях. Чтобы участвовать в Чемпионате ВУЗов лично, необходимы медицинский допуск, страховка и документ, подтверждающий принадлежность к ВУЗу. Чтобы быть в командном зачете - дополнительно заявка, оформленная в соответствии с положением.',
        o_site: '160924_V',
        bulletin: 'https://o-site.spb.ru/_races/160924_V/160924_info.pdf'
    },
    {
        id: 'SPB_20160926_1',
        date: '2016-09-24', // !
        endDate: '2016-09-26', // !
        name: 'Старты в Зеркальном',
        place: 'Зеркальный',
        res: [
            'https://o-site.spb.ru/_races/160924-26/160924_res.htm',
            'https://o-site.spb.ru/_races/160924-26/160924_resvyb.pdf',
            'https://o-site.spb.ru/_races/160924-26/160926_res.htm',
            'https://o-site.spb.ru/_races/160924-26/160926_resspr.pdf'
        ],
        split: ['https://o-site.spb.ru/_races/160924-26/160924_split.htm', 'https://o-site.spb.ru/_races/160924-26/160926_split.htm'],
        o_site: '160924-26',
        map: 'zerkalny_2002',
        o_gps: {
            '24': 1404,
            '26': 1414
        }
    },
    {
        id: 'SPB_20160924_3',
        date: '2016-09-24',
        place: 'Боровинка',
        name: 'Осенний марш-бросок',
        type: 'TOURISM',
        start: 'MB',
        map: 'borovinka_2012',
        maps: [
            'https://kandid.ru/maps16/OMB2016.jpg'
        ],
        res: 'https://kandid.ru/?p=5_2016a',
        split: 'https://kandid.ru/omb2016s.html',
        photo: 'https://vk.com/album-29327859_235197141',
        bulletin: 'https://kandid.ru/oldrules/omb2016.pdf',
    },
    {
        id: 'SPB_20160924_4',
        date: '2016-09-24',
        place: 'Коломна',
        name: 'Sprint Tour SPb 2016, 14 этап',
        start: 'SPRINT_TOUR',
        o_site: '160409',
        bulletin: 'https://o-site.spb.ru/_races/160409/161008_info.pdf',
        res: 'https://reg.o-time.ru/race/16080',
        map: 'kolomensky_island_2023'
    },
    {
        id: 'SPB_20160925_1',
        date: '2016-09-25',
        place: 'Яппиля',
        coord: [60.223824, 29.182177],
        name: '58-й летний Чемпионат и Первенство СПб, марафон',
        start: 'SPB_CHAMP',
        res: [
            'https://o-site.spb.ru/_races/160925/160925_res.htm',
            'https://o-site.spb.ru/_races/160925/160925_res_vet.pdf',
            'https://o-site.spb.ru/_races/160925/160925_res_perv.pdf',
            'https://o-site.spb.ru/_races/160925/160925_res_champ.pdf'
        ],
        split: 'https://o-site.spb.ru/_races/160925/160925_split.htm',
        o_site: '160925',
        orgeo: 3443,
        reskeep: 237,
        bulletin: 'https://o-site.spb.ru/_races/160925/160925_info3.pdf',
        o_gps: {
            'М': 1395,
            'Ж': 1396,
            'ALL': 1397
        }
    },
    {
        id: 'SPB_20160928_1',
        date: '2016-09-28',
        place: 'ГБОУ СОШ № 303, ГБОУ СОШ № 296',
        name: 'Спортивное ориентирование - в школу, Фрунзенский р-н',
        res: ['https://o-site.spb.ru/_races/160928/160928_res_lab.htm', 'https://o-site.spb.ru/_races/160928/160928_res.htm'],
        split: ['https://o-site.spb.ru/_races/160928/160928_split_lab.htm', 'https://o-site.spb.ru/_races/160928/160928_split.htm'],
        photo: 'https://o-site.spb.ru/_races/160928/161028_res_foto.htm',
        info: 'Проект Федерации Спортивного Ориентирования Санкт-Петербурга, направленный на популяризацию спортивного ориентирования среди школьников. Проходит при поддержке: Комитета по молодежной политике и взаимодействию с общественными организациями Санкт-Петербурга и ОАО "Фацер"',
        o_site: '160928',
        map: 'school_303_2016',
        start: 'SCHOOL'
    },
    {
        id: 'SPB_20160511_2',
        date: '2016-09-28',
        place: 'Нарвская',
        name: 'Sprint Tour SPb 2016, 5 этап',
        start: 'SPRINT_TOUR',
        o_site: '160409',
        bulletin: 'https://o-site.spb.ru/_races/160409/161008_info.pdf',
        res: 'https://reg.o-time.ru/race/16071',
        map: 'narvskaya_2025'
    },
    {
        id: 'SPB_20160929_1',
        date: '2016-09-29',
        place: 'Кавголово',
        name: 'Кузьмоловские старты, 11 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '160414_KS',
        bulletin: 'https://o-site.spb.ru/_races/160414_KS/161006_info.pdf',
        split: 'https://o-site.spb.ru/_races/160414_KS/160929_res.htm'
    },
    {
        id: 'SPB_20161001_1',
        date: '2016-10-01',
        place: 'Цвелодубово',
        name: '58-й летний Чемпионат и Первенство СПб, эстафета',
        start: 'SPB_CHAMP',
        o_site: '160904',
        res: [
            'https://o-site.spb.ru/_races/160904/161001_rezPERV.pdf',
            'https://o-site.spb.ru/_races/160904/161001_VETER.pdf',
            'https://o-site.spb.ru/_races/160904/161001_rezCH.pdf'
        ]
    },
    {
        id: 'SPB_20161001_2',
        date: '2016-10-01',
        place: 'парк Малиновка',
        name: 'Благотворительный старт «Мир Вашему дому»',
        o_site: '161001v',
        bulletin: 'https://o-site.spb.ru/_races/161001v/161001_info1.pdf',
        map: 'malinovka_2003'
    },
    {
        id: 'SPB_20161001_4',
        date: '2016-10-01',
        place: 'Ягодное',
        name: 'BikeAdventure',
        type: ['ROGAINE', 'VELO'],
        link: 'https://vk.com/bikeadventure',
        res: [
            'https://www.bikeadventure.ru/arhiv/arhiv-2016-2.php',
            'https://www.bikeadventure.ru/upload/files/arhiv-2016-2/BAL2016r.htm'
        ],
        photo: [
            'https://vk.com/album-30311715_235765199',
            'https://www.bikeadventure.ru/photo-gallery/?PAGE_NAME=section&SECTION_ID=34'
        ],
        video: 'https://www.youtube.com/watch?v=2rKJbFJohLc',
        map: 'yagodnoe_ba_2016',
        start: 'BA',
        maps: [
            'https://www.bikeadventure.ru/upload/files/arhiv-2016-2/bal2016.png'
        ],
        split: 'https://www.bikeadventure.ru/upload/files/arhiv-2016-2/BAL2016s.htm',
        bulletin: 'https://www.bikeadventure.ru/upload/files/arhiv-2016-2/Pologenie_BAL_01.10.2016.pdf',
    },
    {
        id: 'SPB_20161002_1',
        date: '2016-10-02',
        place: 'Петяярви',
        name: '58-й летний Чемпионат и Первенство СПб, классика',
        start: 'SPB_CHAMP',
        o_reg: 644,
        res: [
            'https://o-site.spb.ru/_races/161002/161002_res.htm',
            'https://o-site.spb.ru/_races/161002/161002_res_prv.pdf',
            'https://o-site.spb.ru/_races/161002/161002_res_vet.pdf',
            'https://o-site.spb.ru/_races/161002/161002_res_Ch.pdf'
        ],
        split: 'https://o-site.spb.ru/_races/161002/161002_split.htm',
        o_site: '161002',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#229',
        bulletin: 'https://o-site.spb.ru/_races/161002/161002_info2.pdf',
        reskeep: 223,
        o_gps: 1426
    },
    {
        id: 'SPB_20161006_1',
        date: '2016-10-06',
        place: 'Токсово',
        name: 'Кузьмоловские старты, 12 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '160414_KS',
        bulletin: 'https://o-site.spb.ru/_races/160414_KS/161006_info.pdf',
        split: 'https://o-site.spb.ru/_races/160414_KS/161006_res.htm'
    },
    {
        id: 'SPB_20161008_1',
        date: '2016-10-08',
        // endDate: '2016-10-09',
        place: 'Ягодное, оз Берестовое',
        coord: [60.969749, 30.138672],
        name: '45-е ночные соревнования памяти Анатолия Окинчица',
        res: 'https://o-site.spb.ru/_races/16100809_Ok/161008_res.htm',
        split: 'https://o-site.spb.ru/_races/16100809_Ok/161008_split.htm',
        video: 'https://www.youtube.com/watch?v=MrbF5BCPIbY',
        start: 'OKINCHITSA',
        o_site: '16100809_Ok',
        orgeo: 3526,
        orgeo_live: true
    },
    {
        id: 'SPB_20161008_3',
        date: '2016-10-08',
        place: 'Чкаловская',
        name: 'Sprint Tour SPb 2016, 15 этап',
        start: 'SPRINT_TOUR',
        res: 'https://reg.o-time.ru/race/16081',
        split: 'https://o-site.spb.ru/_races/160409/161008_res.htm',
        o_site: '160409',
        bulletin: 'https://o-site.spb.ru/_races/160409/161008_info.pdf',
        map: 'chkalovskaya_2021'
    },
    {
        id: 'SPB_20161009_1',
        date: '2016-10-09',
        place: 'Пухтолова гора',
        name: 'Чемпионат и Первенство СПб по велоориентированию, лонг',
        start: 'SPB_CHAMP',
        type: 'VELO',
        res: [
            'https://o-site.spb.ru/_races/161009_velo/161009_res.htm',
            'https://o-site.spb.ru/_races/161009_velo/161009_resperv.pdf',
            'https://o-site.spb.ru/_races/161009_velo/161092_rescham.pdf'
        ],
        split: 'https://o-site.spb.ru/_races/161009_velo/161009_split.htm',
        photo: 'http://fotki.yandex.ru/users/apatenkov/album/518631/',
        o_site: '161009_velo',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#230',
        bulletin: 'https://o-site.spb.ru/_races/161009_velo/161009_info2.pdf',
        map: 'pukhtolova_gora_velo_2025'
    },
    {
        id: 'SPB_20161009_2',
        date: '2016-10-09',
        place: 'садоводство "Топограф"',
        name: 'Кубок Белых Ночей 2016/17, 1 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/2017WN/161009_res.htm',
        split: 'http://o-site.spb.ru/_races/2017WN/161009_split.htm',
        o_site: '2017WN'
    },
    {
        id: 'SPB_20161012_1',
        date: '2016-10-12',
        place: 'ГБОУ СОШ №490',
        name: 'Спортивное ориентирование - в школу, Красногвардейский р-н',
        res: ['https://o-site.spb.ru/_races/161012/161012_res_lab.htm', 'https://o-site.spb.ru/_races/161012/161012_res.htm'],
        split: 'https://o-site.spb.ru/_races/161012/161012_split.htm',
        photo: 'https://o-site.spb.ru/_races/161012/161012_res_foto.htm',
        info: 'Проект Федерации Спортивного Ориентирования Санкт-Петербурга, направленный на популяризацию спортивного ориентирования среди школьников. Проходит при поддержке: Комитета по молодежной политике и взаимодействию с общественными организациями Санкт-Петербурга и ОАО "Фацер"',
        o_site: '161012',
        map: 'school_490_2016',
        start: 'SCHOOL'
    },
    {
        id: 'SPB_20161012_2',
        date: '2016-10-12',
        place: 'Кузмоловский',
        name: 'Старт памяти одноклубника Коли Иванова',
        res: 'https://o-site.spb.ru/_races/161012_PPK/161012_rez.htm',
        split: 'https://o-site.spb.ru/_races/161012_PPK/161012_split.htm',
        o_site: '161012_PPK',
        bulletin: 'https://o-site.spb.ru/_races/161012_PPK/161012_info1.pdf'
    },
    {
        id: 'SPB_20161013_1',
        date: '2016-10-13',
        name: 'Первенство учащихся Калининского района по парковому ориентированию',
        place: 'Пионерский парк',
        reg: 'http://o-reg.spb.ru/',
        split: 'https://o-site.spb.ru/_races/161013/161013_res.pdf',
        o_site: '161013',
        map: 'sakharova_2015'
    },
    {
        id: 'SPB_20161015_1',
        date: '2016-10-15',
        endDate: '2016-10-16',
        name: 'Золотая осень: Финал Кубка СПб и Лен. области',
        place: 'Красный Холм',
        res: ['https://o-site.spb.ru/_races/16101516/15102016_ofres.pdf', 'https://o-site.spb.ru/_races/16101516/16102016_ofres.pdf'],
        split: ['https://o-site.spb.ru/_races/16101516/161015_SPLIT.htm', 'https://o-site.spb.ru/_races/16101516/161016_SPLIT.htm'],
        video: 'https://www.youtube.com/watch?v=PZosqAlsbaw',
        owner: 'VYBORG',
        o_site: '16101516',
        bulletin: 'https://o-site.spb.ru/_races/16101516/16101516_info.pdf',
        map: 'paltsevo_2015'
    },
    {
        id: 'SPB_20161016_1',
        date: '2016-10-16',
        place: 'Всеволожск',
        name: 'ХХ соревнования Памяти Димы Лисового',
        res: 'https://o-site.spb.ru/_races/161016_D/161016_res.htm',
        o_site: '161016_D'
    },
    {
        id: 'SPB_20161019_1',
        date: '2016-10-19',
        name: 'Соревнования школьников Выборгского района Осенний спринт',
        place: 'Озерки',
        reg: 'http://o-reg.spb.ru/',
        res: 'https://o-site.spb.ru/_races/161019/161019_Res.htm',
        split: 'https://o-site.spb.ru/_races/161019/161019_Split.htm',
        o_site: '161019'
    },
    {
        id: 'SPB_20161019_2',
        date: '2016-10-19',
        place: 'школа №150, Светлановский пр, 38-2',
        name: 'Спортивное ориентирование - в школу, Калининский р-н',
        res: ['https://o-site.spb.ru/_races/161019s/161019_res_lab.htm', 'https://o-site.spb.ru/_races/161019s/161019_res.htm'],
        split: ['https://o-site.spb.ru/_races/161019s/161019_split_lab.htm', 'https://o-site.spb.ru/_races/161019s/161019_split.htm'],
        photo: 'https://o-site.spb.ru/_races/161019s/161019_res_foto.htm',
        info: 'Проект Федерации Спортивного Ориентирования Санкт-Петербурга, направленный на популяризацию спортивного ориентирования среди школьников. Проходит при поддержке: Комитета по молодежной политике и взаимодействию с общественными организациями Санкт-Петербурга и ОАО "Фацер"',
        o_site: '161019s',
        map: 'school_150_2016',
        start: 'SCHOOL'
    },
    {
        id: 'SPB_20161020_1',
        date: '2016-10-20',
        name: 'Открытое первенство ЦДЮТТ ОХТА',
        place: 'ЦДЮТТ ОХТА',
        res: 'https://o-site.spb.ru/_races/161020/161020_res.htm',
        split: 'https://o-site.spb.ru/_races/161020/161020_split.htm',
        o_site: '161020',
        bulletin: 'https://o-site.spb.ru/_races/161020/161020_info.pdf'
    },
    {
        id: 'SPB_20161022_1',
        date: '2016-10-22',
        place: 'Рощино, Озерки',
        name: 'Петербургская осень',
        o_reg: 653,
        res: 'https://o-site.spb.ru/_races/161022_/161022_res.htm',
        split: 'https://o-site.spb.ru/_races/161022_/161022_split.htm',
        info: 'Традиционный осенний старт КСО "Азимут" - открытое первенство КСО "Азимут".',
        o_site: '161022_',
        bulletin: 'https://o-site.spb.ru/_races/161022_/161022_info.htm',
        start: 'SPB_AUTUMN'
    },
    {
        id: 'SPB_20161023_1',
        date: '2016-10-23',
        place: 'Песочный',
        name: 'Первенство СДЮСШОР Курортного р-на памяти Зои Викторовны Пятаковой',
        o_reg: 654,
        res: 'https://o-site.spb.ru/_races/161023/161023_res.htm',
        split: 'https://o-site.spb.ru/_races/161023/161023_split.htm',
        o_site: '161023',
        bulletin: 'https://o-site.spb.ru/_races/161023/161023_info2.htm',
        map: 'pesochnaya_2005'
    },
    {
        id: 'SPB_20161023_2',
        date: '2016-10-23',
        name: 'Яркий Кубок 2016',
        place: 'Мичуринское',
        res: 'https://o-site.spb.ru/_races/2016YC/161023_res.pdf',
        split: 'http://www.o-site.spb.ru/_races/2016YC/161023_split.htm',
        o_site: '2016YC',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#231',
        start: 'YM_CUP',
        o_gps: {
            'М': 1475,
            'Ж': 1476,
            'ALL': 1474
        }
    },
    {
        id: 'SPB_20161029_1',
        date: '2016-10-29',
        name: 'Хэлоуин-Рэйс',
        place: 'Полежаевский парк',
        res: 'https://o-site.spb.ru/_races/161029/161029_res.htm',
        o_site: '161029',
        bulletin: 'https://o-site.spb.ru/_races/161029/161029_info.pdf',
        map: 'polezhaevsky_2015'
    },
    {
        id: 'SPB_20161029_2',
        date: '2016-10-29',
        name: 'Золотые кольца (Свадебные)',
        place: 'Кузьмолово',
        fmt: 'командный выбор',
        res: ['https://o-site.spb.ru/_races/161029/161029_res.htm', 'https://o-site.spb.ru/_races/161029_/161029_res.pdf'],
        split: 'https://o-site.spb.ru/_races/161029_/161029_split.pdf',
        o_site: '161029_',
        o_reg: 657,
        bulletin: 'https://o-site.spb.ru/_races/161029_/161029_info.htm',
        start: 'WEDDING'
    },
    {
        id: 'SPB_20161030_1',
        date: '2016-10-30',
        place: 'Гарболово',
        fmt: '4',
        name: '6 этап Кубка Всеволожского района по рогейну',
        type: 'ROGAINE',
        reg: 'http://reg.o-time.ru/start.php?event=16143',
        res: 'https://o-site.spb.ru/_races/160910_rogain/161030_res.htm',
        split: 'https://o-site.spb.ru/_races/160910_rogain/161030_split.htm',
        o_site: '160910_rogain',
        bulletin: 'https://o-site.spb.ru/_races/160910_rogain/161030_info.pdf'
    },
    {
        id: 'SPB_20161030_2',
        date: '2016-10-30',
        place: 'Малиновая гора',
        name: 'Цикл стартов МаТрёшка, 1 этап',
        start: 'MATRESHKA',
        res: 'https://o-site.spb.ru/_races/161105/161030_rez_mat.htm',
        o_site: '161105',
        map: 'toksovo_malinovaya_gora_2013'
    },
    {
        id: 'SPB_20161104_1',
        date: '2016-11-04',
        place: 'Лемболово',
        name: 'Осенний марафон',
        o_reg: 658,
        res: 'https://o-site.spb.ru/_races/161104_/161104_res.htm',
        split: 'https://o-site.spb.ru/_races/161104_/161104_split.htm',
        info: 'Традиционные праздничные ноябрьские соревнования на удлинённой дистанции, проводимые КСО "Азимут".',
        o_site: '161104_',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#232',
        bulletin: 'https://o-site.spb.ru/_races/161104_/161104_info.pdf',
        map: 'lembolovo_2024',
        start: 'AUTUMN_MARATHON'
    },
    {
        id: 'SPB_20161105_1',
        date: '2016-11-05',
        place: 'Охта-парк',
        name: 'Цикл стартов МаТрёшка, 2 этап',
        start: 'MATRESHKA',
        res: ['https://o-site.spb.ru/_races/161105/161105matr_rez.htm', 'https://o-site.spb.ru/_races/161105/161105_summ.pdf'],
        o_site: '161105',
        map: 'toksovo_okhta_park_2008'
    },
    {
        id: 'SPB_20161106_1',
        date: '2016-11-06',
        name: 'Соревнования в память о 7 ноября. Открытое первенство Всеволожского района',
        place: 'Орово',
        reg: 'http://sport-orient.ru/products/sorevnovaniya-po-sportivnomu-orientirovaniyu/7-noyabrya',
        res: 'https://o-site.spb.ru/_races/161106/161106_res.htm',
        split: 'https://o-site.spb.ru/_races/161106/161106_split.htm',
        owner: 'SFSO_LO',
        o_site: '161106',
        bulletin: 'https://o-site.spb.ru/_races/161106/161106_info.pdf',
        map: 'orovo_north_2016'
    },
/*
    {
        id: 'SPB_20161110_1',
        date: '2016-11-10',
        endDate: '2016-11-12',
        name: 'Межрегиональный семинар по трейл-Ориентированию',
        type: 'TRAIL_O',
        res: 'https://o-site.spb.ru/_races/161111/161112_res.pdf',
        o_site: '161111',
        bulletin: 'https://o-site.spb.ru/_races/161111/16111012_seminar_info.pdf'
    },
*/
    {
        id: 'SPB_20161112_1',
        date: '2016-11-12',
        name: 'Горный кросс-54',
        place: 'Зеленогорск',
        map: 'zelenogorsk_gk_2009',
        type: 'ROGAINE',
        res: 'https://o-site.spb.ru/_races/161112R/161112R_res-1.pdf',
        split: 'https://o-site.spb.ru/_races/161112R/161112R_split.htm',
        fmt: '7(6), 3',
        link: 'http://gornycross.narod.ru',
        video: 'https://www.youtube.com/watch?v=3v-7bAmZ-mA',
        start: 'GORNY_CROSS',
        o_site: '161112R',
        bulletin: 'https://o-site.spb.ru/_races/161112R/161112R_info.pdf'
    },
    {
        id: 'SPB_20161112_2',
        date: '2016-11-12',
        place: 'Парк Екатерингоф',
        name: 'Трейл-О Питер 2016',
        info: 'Проводится в рамках Межрегионального семинара по точному ориентированию (трейл-Ориентированию) «Точное ориентирование - адаптивная физкультура без границ»',
        type: 'TRAIL_O',
        o_site: '161112',
        map: 'ekateringof_2021'
    },
    {
        id: 'SPB_20161119_1',
        date: '2016-11-19',
        name: 'Тренировочный маркир в Сосновке',
        place: 'Сосновка',
        info: 'Тренировочный старт для новичков на маркированной трассе в Сосновке.',
        o_site: '161119_nov',
        bulletin: 'https://o-site.spb.ru/_races/161119_nov/161119_info.pdf',
        map: 'sosnovka_2014'
    },
    {
        id: 'SPB_20161120_1',
        date: '2016-11-20',
        place: 'Сестрорецкие дюны',
        name: 'Тренировочный маркир от клуба NordWest',
        res: ['https://o-site.spb.ru/_races/161120/161120_rezshtr.htm', 'https://o-site.spb.ru/_races/161120/161120_rez.htm'],
        info: 'Тренировочный старт на маркированной дистанции.',
        o_site: '161120',
        bulletin: 'https://o-site.spb.ru/_races/161120/161120_marNW_info.pdf',
        maps: [
            'https://o-site.spb.ru/_races/161120/161120_km.pdf',
            'https://o-site.spb.ru/_races/161120/161120_shemdist.pdf'
        ],
        owner: 'NW',
        map: 'solnechnoe_djuny_2007'
    },
    {
        id: 'SPB_20161126_1',
        date: '2016-11-26',
        place: 'СОШ № 188',
        name: 'День Матери',
        res: 'https://o-site.spb.ru/_races/161126/161126_rez.pdf',
        split: 'https://o-site.spb.ru/_races/161126/161126_split.htm',
        o_site: '161126',
        bulletin: 'https://o-site.spb.ru/_races/161126/161126_info3.pdf'
    },
    {
        id: 'SPB_20161126_2',
        date: '2016-11-26',
        place: 'Воейково',
        name: 'Кубок Белых Ночей 2016/17, 2 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/2017WN/161126_res.htm',
        split: 'http://o-site.spb.ru/_races/2017WN/161126_split.htm',
        o_site: '2017WN',
        map: 'voejkovo_2009'
    },
    {
        id: 'SPB_20161127_1',
        date: '2016-11-27',
        place: 'Шуваловский парк',
        fmt: 'выбор', // !
        coord: [60.00499, 30.392418],
        name: 'Снежная тропа 2016/2017, 3 этап',
        start: 'SNOW_WAY',
        res: ['https://o-site.spb.ru/_races/161127_tropa/161127_res.htm', 'https://o-site.spb.ru/_races/161127_tropa/161127_res.pdf'],
        split: 'https://o-site.spb.ru/_races/161127_tropa/161127_split.htm',
        o_site: '161127_tropa',
        orgeo: 3693,
        orgeo_live: true,
        o_gps: 1584,
        bulletin: 'https://o-site.spb.ru/_races/161127_tropa/161127_info3.pdf'
    },
    {
        id: 'SPB_20161201_1',
        date: '2016-12-01',
        name: 'Ночные старты',
        place: 'Шуваловский парк',
        reg: 'http://reg.o-time.ru/list_future.php',
        o_site: '161110',
        bulletin: 'https://o-site.spb.ru/_races/161110/161201_info.pdf',
        split: 'https://o-site.spb.ru/_races/161110/161201_res.htm',
        map: 'shuvalovsky_1999'
    },
    {
        id: 'SPB_20161202_1',
        date: '2016-12-02',
        place: 'шк №204',
        name: 'Соревнования по спортивному ориентированию',
        type: 'INDOOR',
        video: 'https://www.youtube.com/watch?v=2IcfW-fsl6A'
    },
    {
        id: 'SPB_20161203_1',
        date: '2016-12-03',
        place: 'Эколого-биологический центр, Крестовский пр 19',
        name: 'Вечер встречи ориентировщиков',
        info: 'Традиционный вечер встречи по итогам летнего сезона 2016. Организатор: Федерация спортивного ориентирования Санкт-Петербурга Проходит при поддержке: Санкт-Петербургского городского Дворца творчества юных Компании RedFox Сети магазинов «Спортивная Линия» Экипировочного центра «ОХТА» Экипировочного центра «Mass Sport» Кондитерской фабрики "Вереск" В программе: Награждение за 1 этап Снежной Тропы, Награждение (дипломами) за летний Чемпионат и Первенство СПб 2016 (кроссовые и велосипедные дисциплины), Награждение по итогам летнего Кубка СПб и ЛО в личном и клубном зачётах. Список призёров Место проведения: Эколого-биологический центр на Крестовском острове, Крестовский пр. 19 Начало вечера: в 17:00 Все пришедшие на вечер участники награждения и гости смогут принять участие в лотерее, в которой будут разыграны призы от спонсоров. Внимание! С собой необходимо иметь сменную обувь или бахилы!',
        o_site: '161119'
    },
    {
        id: 'SPB_20161203_2',
        date: '2016-12-03',
        name: 'Тренировка FoxTeam, 1 этап',
        res: 'http://o-site.spb.ru/_races/161229_trenir/161203_rez.htm',
        split: 'http://o-site.spb.ru/_races/161229_trenir/161203_split.htm',
        o_site: '161229_trenir',
        bulletin: 'https://o-site.spb.ru/_races/161229_trenir/161229-Info1.pdf'
    },
    {
        id: 'SPB_20161204_1',
        date: '2016-12-04',
        place: 'Сосновка',
        name: 'Ориентир НатАлка',
        o_reg: 665,
        res: 'https://o-site.spb.ru/_races/2016_Orientir/161204_res.htm',
        split: 'https://o-site.spb.ru/_races/2016_Orientir/161204_split.htm',
        info: 'Традиционный тренировочный старт, проводимый КСО "Азимут"',
        o_site: '2016_Orientir',
        bulletin: 'https://o-site.spb.ru/_races/2016_Orientir/161204_info2.htm',
        map: 'sosnovka_2014',
        start: 'NATALKA',
        maps: [
            'https://o-site.spb.ru/_races/2016_Orientir/161204_dist_.All.jpg'
        ]
    },
    {
        id: 'SPB_20161210_1',
        date: '2016-12-10',
        place: 'Аничков дворец, Невский пр., 39 литер А',
        name: 'Региональный судейский семинар',
        info: 'региональный семинар по повышению квалификации спортивных судей по спортивному ориентированию 2-й, 3-й категорий, подготовке юных судей.',
        o_site: '161210',
        bulletin: 'https://o-site.spb.ru/_races/161210/1612_seminar_info.pdf',
        // endDate: '2016-12-18'
    },
    {
        id: 'SPB_20161210_2',
        date: '2016-12-10',
        place: 'Ильичёво',
        name: 'Кубок Белых Ночей 2016/17, 3 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/2017WN/161210_res.htm',
        split: 'http://o-site.spb.ru/_races/2017WN/161210_split.htm',
        o_site: '2017WN',
        map: 'ilychevo_2016'
    },
    {
        id: 'SPB_20161211_1',
        date: '2016-12-11',
        place: 'Кузьмолово',
        name: 'Всеволожская тропа, 5 этап',
        start: 'VSEVOLOZHSK_WAY',
        reg: 'http://o-reg.spb.ru',
        res: 'https://o-site.spb.ru/_races/160222/161211_res.htm',
        split: ['http://o-site.spb.ru/_races/160222/160222_split.htm', 'https://o-site.spb.ru/_races/160222/161211_split.htm'],
        map: 'rakhja_south_2007',
        o_site: '160222',
        bulletin: 'https://o-site.spb.ru/_races/160222/161211_info.pdf'
    },
    {
        id: 'SPB_20161217_1',
        date: '2016-12-17',
        name: 'Тренировка FoxTeam, 2 этап',
        res: 'http://o-site.spb.ru/_races/161229_trenir/161217_rez.htm',
        split: 'http://o-site.spb.ru/_races/161229_trenir/161217_split.htm',
        o_site: '161229_trenir',
        bulletin: 'https://o-site.spb.ru/_races/161229_trenir/161229-Info1.pdf'
    },
    {
        id: 'SPB_20161218_1',
        date: '2016-12-18',
        place: 'Сосновка',
        coord: [60.00499, 30.392418],
        name: 'Снежная тропа 2016 Финальный этап',
        start: 'SNOW_WAY',
        o_reg: 666,
        res: ['https://o-site.spb.ru/_races/161218_ST/161218_res.htm', 'https://o-site.spb.ru/_races/161218_ST/161218_rez.pdf'],
        split: 'https://o-site.spb.ru/_races/161218_ST/161218_split.htm',
        info: '18 декабря 2016 г. состоится финальный этап Кубка Санкт-Петербурга "СНЕЖНАЯ ТРОПА - 2016". Соревнования пройдут в южной части парка "Сосновка". Размещение участников в школе № 534 (Светлановский пр., 31). В программе спринтерская дистанция в заданном направлении.',
        o_site: '161218_ST',
        map: 'sosnovka_2014',
        bulletin: 'https://o-site.spb.ru/_races/161218_ST/161218_info3.pdf',
        o_gps: 1623
    },
    {
        id: 'SPB_20161225_1',
        date: '2016-12-25',
        place: 'Сертолово',
        name: 'Новогодняя Эстафета',
        type: 'SKI',
        res: ['http://markir.spb.ru/results/2017.pdf', 'http://markir.spb.ru/results/2017k.pdf'],
        o_site: '161225',
        bulletin: 'http://markir.spb.ru/Info2017_2.html',
        map: 'sertolovo_2016'
    },
    {
        id: 'SPB_20161229_1',
        date: '2016-12-29',
        place: 'Муринский парк',
        name: 'Тренировка FoxTeam',
        o_reg: 673,
        res: 'https://o-site.spb.ru/_races/161229_trenir/161229_rez.htm',
        split: 'https://o-site.spb.ru/_races/161229_trenir/161229_split.htm',
        o_site: '161229_trenir',
        bulletin: 'https://o-site.spb.ru/_races/161229_trenir/161229-Info1.pdf'
    }
];
