let events2015 = [
    {
        id: 'SPB_20150106_1',
        date: '2015-01-06',
        place: 'Финляндия',
        region: 'FINLAND',
        name: 'Loppiais Rogaining',
        type: 'ROGAINE',
        fmt: '8',
        link: 'http://loppiaisrogaining.wordpress.com/'
    },
    {
        id: 'SPB_20150109_1',
        date: '2015-01-09',
        endDate: '2015-01-10',
        place: 'Цвелодубово',
        name: 'Рождественские старты',
        type: 'SKI',
        reg: 'http://sportident.ru/entry/',
        res: [
            'https://o-site.spb.ru/_races/15010910/20150109_rez.htm',
            'https://o-site.spb.ru/_races/15010910/20150110_rez.htm',
            'https://o-site.spb.ru/_races/15010910/2015010910_sum.htm'
        ],
        split: ['https://o-site.spb.ru/_races/15010910/20150109_spl.htm', 'https://o-site.spb.ru/_races/15010910/20150110_spl.htm'],
        owner: 'NW',
        o_site: '15010910',
        bulletin: 'https://o-site.spb.ru/_races/15010910/15010910_byl2.htm'
    },
    {
        id: 'SPB_20150111_1',
        date: '2015-01-11',
        name: 'Рождественский рогейн',
        place: 'Токсово',
        type: 'ROGAINE',
        reg: 'http://www.multsport.ru/starts/christmas-rogaine-2015/registration.html',
        res: 'https://o-site.spb.ru/_races/150111/150111_res.htm',
        split: 'https://o-site.spb.ru/_races/150111/150111_split.htm',
        fmt: '5, 3',
        owner: 'MULTSPORT',
        o_site: '150111'
    },
    {
        id: 'SPB_20150117_1',
        date: '2015-01-17',
        name: 'Горный кросс-45',
        place: 'Орехово',
        map: 'lembolovo_orekhovo_peski_gk_2026',
        type: 'ROGAINE',
        res: 'https://o-site.spb.ru/_races/150117/150117_res.pdf',
        split: 'https://o-site.spb.ru/_races/150117/150117_split.htm',
        fmt: '6, 5, 3',
        start: 'GORNY_CROSS',
        o_site: '150117',
        bulletin: 'https://o-site.spb.ru/_races/150117/150117_info2.pdf'
    },
    {
        id: 'SPB_20150117_2',
        date: '2015-01-17',
        endDate: '2015-01-18',
        place: 'Кузьмоловский',
        name: 'Кубок Ленинградской области. Соревнования на приз газеты Всеволожские вести',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/15011718/150117_res.html',
        split: ['https://o-site.spb.ru/_races/15011718/150117_res1.html', 'https://o-site.spb.ru/_races/15011718/150118_res1.html'],
        start: 'VSEV_VESTI',
        o_site: '15011718'
    },
    {
        id: 'SPB_20150125_1',
        date: '2015-01-25',
        name: 'Кубок Санкт-Петербурга по ориентированию на лыжах',
        type: 'SKI',
        reg: 'http://o-reg.spb.ru/',
        res: ['https://o-site.spb.ru/_races/150124-25/150124_res.pdf', 'https://o-site.spb.ru/_races/150124-25/150125_res.pdf'],
        split: 'https://o-site.spb.ru/_races/150124-25/150125_split.htm',
        o_site: '150124-25',
        bulletin: 'https://o-site.spb.ru/_races/150124-25/150125_info4MT.htm',
        maps: [
            'https://o-site.spb.ru/_races/150124-25/150125_map.pdf',
            'https://o-site.spb.ru/_races/150124-25/150125_sxema_D.gif'
        ]
    },
    {
        id: 'SPB_20150201_1',
        date: '2015-02-01',
        place: 'Поляны',
        name: 'Университетский маркир',
        type: 'SKI',
        o_reg: 445,
        res: 'https://o-site.spb.ru/_races/150201/150201_res.htm',
        split: 'https://o-site.spb.ru/_races/150201/150201_split.htm',
        o_site: '150201',
        bulletin: 'https://o-site.spb.ru/_races/150201/150201_info3.pdf',
        maps: [
            'https://o-site.spb.ru/_races/150201/um-2015_ABC.JPG',
            'https://o-site.spb.ru/_races/150201/um-2015_DEFG.JPG'
        ]
    },
    {
        id: 'SPB_20150207_1',
        date: '2015-02-07',
        name: 'Мемориал Андрея Волкова',
        place: 'Зеркальный',
        type: 'SKI',
        o_reg: 447,
        res: [
            'https://o-site.spb.ru/_races/150207/150207_res.pdf',
            'https://o-site.spb.ru/_races/150207/150207_res_d.pdf',
            'https://o-site.spb.ru/_races/150207/150207_res.htm'
        ],
        split: 'https://o-site.spb.ru/_races/150207/150207_split.htm',
        fmt: 'маркированная дистанция с проколами',
        start: 'VOLKOV_A',
        o_site: '150207',
        bulletin: 'https://o-site.spb.ru/_races/150207/150207_info3.htm',
        map: 'volkov_2015_02_07',
        maps: [
            'https://o-site.spb.ru/_races/150207/150207_dis_ABCD.pdf',
            'https://o-site.spb.ru/_races/150207/150207_dis_EFG.pdf'
        ]
    },
    {
        id: 'SPB_20150208_1',
        date: '2015-02-08',
        name: 'Чемпионат и Первенство СПб на лыжах, классика',
        type: 'SKI',
        start: 'SPB_CHAMP',
        place: 'Зеркальный',
        reg: 'http://o-reg.spb.ru/',
        res: ['https://o-site.spb.ru/_races/150208/150208_res2.pdf', 'https://o-site.spb.ru/_races/150208/150208_res.htm'],
        split: 'https://o-site.spb.ru/_races/150208/150208_split.htm',
        o_site: '150208',
        bulletin: 'https://o-site.spb.ru/_races/150208/150208_info2.pdf'
    },
    {
        id: 'SPB_20150210_1',
        date: '2015-02-10',
        name: 'Февральская смена в Зеркальном',
        type: 'SKI',
        place: 'Зеркальный',
        o_site: '150202-10',
        bulletin: 'https://o-site.spb.ru/_races/150202-10/150202-11_info1.pdf'
    },
    {
        id: 'SPB_20150213_1',
        date: '2015-02-13',
        endDate: '2015-02-15',
        place: 'Будогощь',
        fmt: 'маркированная трасса, классика, спринт',
        name: 'Чемпионат и первенство Ленинградской обл. по ориентированию на лыжах',
        type: 'SKI',
        coord: [59.278816, 32.380589],
        start: 'LO_CHAMP',
        res: [
            'https://o-site.spb.ru/_races/15021315_LO/150213_res.htm',
            'https://o-site.spb.ru/_races/15021315_LO/15021315_com.xls',
            'https://o-site.spb.ru/_races/15021315_LO/150214_res.htm',
            'https://o-site.spb.ru/_races/15021315_LO/150215_res.htm'
        ],
        split: [
            'https://o-site.spb.ru/_races/15021315_LO/150213_split.htm',
            'https://o-site.spb.ru/_races/15021315_LO/150214_split.htm',
            'https://o-site.spb.ru/_races/15021315_LO/150215_split.htm'
        ],
        o_site: '15021315_LO',
        orgeo: 1469,
        bulletin: 'https://o-site.spb.ru/_races/15021315_LO/15021315_info.pdf',
        endReg: '2015-02-12 22:00'
    },
    {
        id: 'SPB_20150214_1',
        date: '2015-02-14',
        place: 'Юкки',
        name: 'Новогодняя эстафета, Чемпионат и первенство СПб на лыжах, эстафета',
        type: 'SKI',
        start: 'SPB_CHAMP',
        res: ['http://markir.spb.ru/results/skio140215nyr.htm', 'http://markir.spb.ru/results/skio140215nyr_k.pdf'],
        split: 'https://o-site.spb.ru/_races/150214/150214_split.htm',
        info: 'Традиционный старт "Новогодняя эстафета", в рамках которой проводится Чемпионат и первенство СПб на лыжах (эстафета на маркированной трассе).',
        o_site: '150214'
    },
    {
        id: 'SPB_20150215_1',
        date: '2015-02-15',
        place: 'Ильичёво',
        name: 'Чемпионат и Первенство СПб на лыжах, маркир',
        type: 'SKI',
        start: 'SPB_CHAMP',
        res: 'https://o-site.spb.ru/_races/150215/150215_res2.pdf',
        split: 'https://o-site.spb.ru/_races/150215/150215_split.htm',
        o_site: '150215',
        maps: [
            'https://o-site.spb.ru/_races/150215/150215_dist_DE.pdf',
            'https://o-site.spb.ru/_races/150215/150215_dist_ABC.pdf'
        ],
        map: 'zelenogorsk_chernye_winter'
    },
    {
        id: 'SPB_20150221_1',
        date: '2015-02-21',
        place: 'Ильичёво',
        name: 'Чемпионат и первенство СПб на лыжах, спринт',
        type: 'SKI',
        start: 'SPB_CHAMP',
        reg: 'http://o-reg.spb.ru',
        res: ['https://o-site.spb.ru/_races/150221/150221-2_res.pdf', 'https://o-site.spb.ru/_races/150221/150221_res.htm'],
        split: 'https://o-site.spb.ru/_races/150221/150221_split.htm',
        o_site: '150221',
        bulletin: 'https://o-site.spb.ru/_races/150221/15022123_info3.htm',
        map: 'zelenogorsk_chernye_winter'
    },
    {
        id: 'SPB_20150223_1',
        date: '2015-02-23',
        place: 'Ильичёво',
        name: 'Чемпионат и первенство СПб на лыжах, лонг',
        type: 'SKI',
        start: 'SPB_CHAMP',
        reg: 'http://o-reg.spb.ru',
        res: ['https://o-site.spb.ru/_races/150223/150223-2_res.pdf', 'https://o-site.spb.ru/_races/150223/150223_res.htm'],
        split: 'https://o-site.spb.ru/_races/150223/150223_split.htm',
        o_site: '150223',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#207',
        o_gps: {
            'М': 409,
            'Ж': 410
        },
        bulletin: 'https://o-site.spb.ru/_races/150223/150223_info3.htm',
        map: 'zelenogorsk_chernye_winter'
    },
    {
        id: 'SPB_20150301_1',
        date: '2015-03-01',
        name: 'Лыжный рогейн 100Х24',
        place: 'Семиозерье',
        type: 'ROGAINE',
        res: 'http://www.100x24.ru/2015/results/100x24_20150301.htm',
        o_site: '150301r',
        start: '100x24',
        maps: [
            'https://100x24.ru/2015/maps/100x24_2015.gif'
        ]
    },
    {
        id: 'SPB_20150301_2',
        date: '2015-03-01',
        place: 'Сестрорецкие Дюны',
        name: 'Открытая тренировка Белых Ночей',
        reg: 'http://o-reg.spb.ru',
        owner: 'WN',
        o_site: '150301_BN',
        bulletin: 'https://o-site.spb.ru/_races/150301_BN/150301_info1.htm',
        map: 'sestroretsk_tamozhennaya_doroga_2021'
    },
    {
        id: 'SPB_20150301_3',
        date: '2015-03-01',
        name: 'Снежная Тропа, 3 этап',
        start: 'SNOW_WAY',
        o_site: '150301'
    },
    {
        id: 'SPB_20150309_1',
        date: '2015-03-09',
        place: 'Ильичёво, Болотная станция',
        type: 'SKI',
        name: 'Чемпионат СПб среди ВУЗов - Приз закрытия зимнего сезона',
        start: 'SPB_CHAMP',
        reg: 'http://o-reg.spb.ru/',
        res: [
            'https://o-site.spb.ru/_races/150309_St/150309_res.htm',
            'https://o-site.spb.ru/_races/150309_St/150309_res1.htm',
            'https://o-site.spb.ru/_races/150309_St/150309_res_stud.xls'
        ],
        split: 'https://o-site.spb.ru/_races/150309_St/150309_split.htm',
        o_site: '150309_St',
        bulletin: 'https://o-site.spb.ru/_races/150309_St/150309_info3.htm',
        map: 'zelenogorsk_chernye_winter'
    },
    {
        id: 'SPB_20150309_2',
        date: '2015-03-09',
        place: 'Голубая Дача',
        name: 'Кубок Белых Ночей 2014/15, 6 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/WNC2015/150309_res_.htm',
        split: 'http://o-site.spb.ru/_races/WNC2015/150309_split_.htm',
        o_site: 'WNC2015',
        map: 'orovo_2019'
    },
    {
        id: 'SPB_20150311_1',
        date: '2015-03-11',
        place: 'Павловск',
        name: 'Царскосельский азимут 2015',
        res: 'https://o-site.spb.ru/_races/150311/150311_res.htm',
        o_site: '150311',
        bulletin: 'https://o-site.spb.ru/_races/150311/150311_info1.htm',
        map: 'pavlovsk_2012'
    },
    {
        id: 'SPB_20150315_1',
        date: '2015-03-15',
        place: 'Охта-парк',
        name: 'Кубок Белых Ночей 2014/15, 7 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/WNC2015/150315_res.htm',
        split: 'http://o-site.spb.ru/_races/WNC2015/150315_split.htm',
        o_site: 'WNC2015',
        map: 'toksovo_okhta_park_2008'
    },
    {
        id: 'SPB_20150321_1',
        date: '2015-03-21',
        place: 'Эстония, Таллинн',
        region: 'ESTONIA',
        name: 'XT Winter rogaine',
        type: 'ROGAINE',
        fmt: '4',
        link: 'http://www.xtsport.ee/'
    },
    {
        id: 'SPB_20150329_1',
        date: '2015-03-29',
        name: 'Тренировка команды Кузьмолово',
        place: 'Токсово, Зубровник',
        owner: 'KUZMOLOVO',
        reg: 'http://o-reg.spb.ru/',
        o_site: '150329',
        bulletin: 'https://o-site.spb.ru/_races/150329/150329_info.pdf'
    },
    {
        id: 'SPB_20150329_2',
        date: '2015-03-29',
        place: 'Финляндия, Турку',
        region: 'FINLAND',
        name: 'Turku Rogaining Wintersprint',
        type: 'ROGAINE',
        link: 'http://www.ivk.fi/rogaining/'
    },
    {
        id: 'SPB_20150401_2',
        date: '2015-04-01',
        name: 'Летний Кубок СПб и ЛО',
        o_reg: 472,
        info: 'Многоэтапные лично-командные соревнования по спортивному ориентированию «Кубок Санкт-Петербурга и Ленинградской области» проводятся Федерациями спортивного ориентирования Санкт-Петербурга и Ленинградской области с целью развития клубного движения и выявления сильнейших спортсменов-ориентировщиков и сильнейших клубов спортивного ориентирования СПб и ЛО. 1 этап 26.04 «Сосновоборские Дюны», 2-й день, средняя дистанция. Сосновый Бор. Рейтинг 2 этап 16.05 Чемпионат и Первенство СПб, спринт. Токсово. Рейтинг 3 этап 07.06 Чемпионат и Первенство СПб, лонг. Ягодное. Рейтинг 4 этап 06.09 Чемпионат и Первенство СПб, марафон. Ильичёво. Рейтинг 5 этап 03.10 Чемпионат и Первенство СПб, эстафета. Васкелово. Рейтинг 6 этап 04.10 Чемпионат и Первенство СПб, средняя дистанция. Петяярви. Рейтинг 7 этап 25.10 Финал Кубка, средняя дистанция. Выборг. Рейтинг',
        o_site: 'SPb_LO_Cup_2015',
        // endDate: '2015-10-31'
    },
    {
        id: 'SPB_20150404_1',
        date: '2015-04-04',
        place: 'Невский лесопарк',
        name: 'Тренировка от Стрекозаек',
        start: 'STREKOZAIKI',
        reg: 'http://o-reg.spb.ru/',
        res: 'https://o-site.spb.ru/_races/150404_Str/150404_res.htm',
        split: 'https://o-site.spb.ru/_races/150404_Str/150404_resAB.htm',
        o_site: '150404_Str',
        bulletin: 'https://o-site.spb.ru/_races/150404_Str/150404_info.htm',
        map: 'nevsky_2007'
    },
    {
        id: 'SPB_20150405_1',
        date: '2015-04-05',
        place: 'ФМЛ №239, ул Кирочная, 8',
        name: 'Соревнования по спортивному ориентированию в закрытых помещениях «Лабиринты разума»',
        res: 'https://o-site.spb.ru/_races/150405_LR/150405_res.pdf',
        info: 'Соревнования по спортивному ориентированию в закрытых помещениях',
        o_site: '150405_LR',
        bulletin: 'https://o-site.spb.ru/_races/150405_LR/150405_info.pdf',
        map: 'fml_239_2015'
    },
    {
        id: 'SPB_20150408_1',
        date: '2015-04-08',
        place: 'Кронштадт',
        name: 'Sprint Tour SPb 2015, 1 этап',
        start: 'SPRINT_TOUR',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf',
        res: 'https://reg.o-time.ru/race/15023',
        map: 'kronshtadt_sobor_2014',
        maps: './original_maps/starts/st/kronshtadt_2015_04_08_st_omaps.gif'
    },
    {
        id: 'SPB_20150409_1',
        date: '2015-04-09',
        place: 'Карабсельки (север)',
        name: 'Кузьмоловские старты, 1 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf'
    },
    {
        id: 'SPB_20150411_1',
        date: '2015-04-11',
        place: '103-я высота',
        name: 'Кубок Белых Ночей 2014/15, 8 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/WNC2015/150411_res.htm',
        split: 'http://o-site.spb.ru/_races/WNC2015/150411_split.htm',
        o_site: 'WNC2015'
    },
    {
        id: 'SPB_20150412_1',
        date: '2015-04-12',
        place: 'Кузьмоловский',
        name: 'Соревнования',
        video: [
            'https://www.youtube.com/watch?v=mjla5TbWPL0',
            'https://www.youtube.com/watch?v=ITaxUNbdQgI',
            'https://www.youtube.com/watch?v=XcfqVfjDirI',
            'https://www.youtube.com/watch?v=CSHpx7fqh1U',
            'https://www.youtube.com/watch?v=Jrp3qedNQcA'
        ]
    },
    {
        id: 'SPB_20150415_1',
        date: '2015-04-15',
        place: 'Выборгский р-н, ВИФК',
        name: 'Sprint Tour SPb 2015, 2 этап',
        start: 'SPRINT_TOUR',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf',
        res: 'https://reg.o-time.ru/race/15024',
        map: 'vyborgskaya_2015'
    },
    {
        id: 'SPB_20150416_1',
        date: '2015-04-16',
        place: 'Медное озеро',
        name: 'Кузьмоловские старты, 2 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf',
        split: 'https://o-site.spb.ru/_races/150409/150416_res.htm',
        map: 'pastorskoe_mednoe_2009'
    },
    {
        id: 'SPB_20150419_1',
        date: '2015-04-19',
        place: 'Лейпясуо',
        name: 'Тренировочный старт О-Выборга',
        owner: 'VYBORG',
        map: 'leypjasuo_2014',
        o_site: '150419_Vyb',
        bulletin: 'https://o-site.spb.ru/_races/150419_Vyb/150419Vyb_info.pdf'
    },
    {
        id: 'SPB_20150419_2',
        date: '2015-04-19',
        place: 'Пушкин, Нижний парк',
        name: 'Спартакиада семейных команд',
        video: 'https://www.youtube.com/watch?v=aOoIIw8OdWI',
        map: 'pushkin_nizhny_2019'
    },
    {
        id: 'SPB_20150422_1',
        date: '2015-04-22',
        place: 'Пушкин, школы №№ 606 и 406',
        name: 'Спортивное ориентирование - в школу, Пушкинский р-н',
        res: ['https://o-site.spb.ru/_races/150422/150422_res_lab.htm', 'https://o-site.spb.ru/_races/150422/150422_res_.htm'],
        split: 'https://o-site.spb.ru/_races/150422/150422_split_.htm',
        photo: 'https://o-site.spb.ru/_races/150422/150422_res_foto.htm',
        video: 'https://www.youtube.com/watch?v=bYdFw1LQXkE',
        info: 'Проект Федерации Спортивного Ориентирования Санкт-Петербурга, направленный на популяризацию спортивного ориентирования среди школьников. Проходит при поддержке: Комитета по молодежной политике и взаимодействию с общественными организациями Санкт-Петербурга и ОАО "Фацер"',
        o_site: '150422',
        map: 'school_606_2015',
        start: 'SCHOOL'
    },
    {
        id: 'SPB_20150422_2',
        date: '2015-04-22',
        place: 'шк №175',
        name: 'Sprint Tour SPb 2015, 3 этап',
        photo: 'https://vk.ru/album-92124592_214480868',
        start: 'SPRINT_TOUR',
        res: 'https://reg.o-time.ru/race/15025',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf'
    },
    {
        id: 'SPB_20150423_1',
        date: '2015-04-23',
        place: 'Кузьмолово',
        name: 'Кузьмоловские старты, 3 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf',
        split: 'https://o-site.spb.ru/_races/150409/150423_res.htm'
    },
    {
        id: 'SPB_20150426_1',
        date: '2015-04-26',
        place: 'Сосновый бор',
        name: 'Сосновоборские дюны - 2015',
        start: 'SOSNOVOBORSKY_DUNY',
        o_reg: 468,
        res: ['https://o-site.spb.ru/_races/15042526_sb/15042526_res.zip', 'https://o-site.spb.ru/_races/15042526_sb/150426_res.htm'],
        split: 'https://o-site.spb.ru/_races/15042526_sb/150426_split.htm',
        photo: 'https://o-site.spb.ru/_races/15042526_sb/ https://yadi.sk/d/X2q92aRUgGVm9',
        info: 'ТРАДИЦИОННЫЕ СОРЕВНОВАНИЯ «СОСНОВОБОРСКИЕ ДЮНЫ - 2015» Многоэтапный кубок ЛО-СПб по спортивному ориентированию бегом,1 этап.',
        o_site: '15042526_sb',
        bulletin: 'https://o-site.spb.ru/_races/15042526_sb/15042526_info2.pdf'
    },
    {
        id: 'SPB_20150430_1',
        date: '2015-04-30',
        name: 'Открытое Первенство СДЮСШОР№2',
        place: 'Тарасовская',
        res: 'https://o-site.spb.ru/_races/150419_SD/150430_res.htm',
        split: 'https://o-site.spb.ru/_races/150419_SD/150430_split.htm',
        info: 'По дистанциям: - группы МЖ до 9, МЖ до 11, МЖ до 13 - Заданное направление с ниткой. - МЖ до 15 -- МЖ до 17 - заданное, классика Соревнования состоятся в районе ж.д. ст. Тарасовская',
        o_site: '150419_SD',
        owner: 'ANCHKV',
        map: 'tarasovskoe_2000'
    },
    {
        id: 'SPB_20150501_1',
        date: '2015-05-01',
        place: 'Шалово',
        name: 'Рогейн Горный кросс-46',
        start: 'GORNY_CROSS',
        type: 'ROGAINE',
        res: 'https://o-site.spb.ru/_races/150501R/150501R_res.pdf',
        split: 'https://o-site.spb.ru/_races/150501R/150501R_split.htm',
        fmt: '5(4), 2',
        o_site: '150501R',
        bulletin: 'https://o-site.spb.ru/_races/150501R/150501R_info.pdf',
        map: 'luga_shalovo_lm_2023'
    },
    {
        id: 'SPB_20150501_2',
        date: '2015-05-01',
        endDate: '2015-05-03',
        place: 'Ильичёво-Рощино',
        name: 'Чемпионат и первенство Ленинградской обл. Маёвка-2015',
        start: 'LO_CHAMP',
        reg: 'http://o-reg.spb.ru/',
        res: [
            'https://o-site.spb.ru/_races/15050103_LO/150501_res_r.htm',
            'https://o-site.spb.ru/_races/15050103_LO/150502_res.htm',
            'https://o-site.spb.ru/_races/15050103_LO/15050203_res_r.htm',
            'https://o-site.spb.ru/_races/15050103_LO/150503_res.htm'
        ],
        split: [
            'https://o-site.spb.ru/_races/15050103_LO/150501_split.htm',
            'https://o-site.spb.ru/_races/15050103_LO/150502_split.htm',
            'https://o-site.spb.ru/_races/15050103_LO/150503_split.htm'
        ],
        info: 'Открытый Чемпионат Ленинградской области по спортивному ориентированию Открытое Первенство Ленинградской области по спортивному ориентированию Открытые соревнования «Маёвка 2015»',
        o_site: '15050103_LO',
        bulletin: 'https://o-site.spb.ru/_races/15050103_LO/15050103_info2.pdf'
    },
    {
        id: 'SPB_20150502_1',
        date: '2015-05-02',
        name: 'Первоцветы Яппиля',
        place: 'Яппиля',
        reg: 'http://o-reg.spb.ru/',
        res: 'https://o-site.spb.ru/_races/150502_zerkal/150502_res.htm',
        split: 'https://o-site.spb.ru/_races/150502_zerkal/150502_split.htm',
        info: 'Тренировочные соревнования.',
        o_site: '150502_zerkal',
        bulletin: 'https://o-site.spb.ru/_races/150502_zerkal/150502_info3.htm'
    },
    {
        id: 'SPB_20150502_2',
        date: '2015-05-02',
        place: 'Финляндия, Päijänne Tavastia',
        region: 'FINLAND',
        name: 'Salpaus-Rogaining',
        type: 'ROGAINE',
        fmt: '12, 6',
        link: 'http://rogaine.wordpress.com/'
    },
    {
        id: 'SPB_20150502_3',
        date: '2015-05-02',
        place: 'Латвия',
        region: 'LATVIA',
        name: 'Rezekne rogain',
        type: 'ROGAINE',
        fmt: '12, 6',
        link: 'http://rogaining.lv'
    },
    {
        id: 'SPB_20150503_1',
        date: '2015-05-03',
        name: 'Учебно-тренировочный сбор в ЗЦ «Зеркальный»',
        place: 'Зеркальный',
        o_site: '150427-0503',
        bulletin: 'https://o-site.spb.ru/_races/150427-0503/150427_info11.pdf'
    },
    {
        id: 'SPB_20150504_1',
        date: '2015-05-04',
        place: 'Кронштадт',
        name: 'Соревнования, посвящённые 70-летию Победы. Кронштадт',
        o_reg: 478,
        res: ['https://o-site.spb.ru/_races/150504/150504_res_signed.pdf', 'https://o-site.spb.ru/_races/150504/150504_res_lab.htm'],
        split: 'https://o-site.spb.ru/_races/150504/150504_split.htm',
        photo: 'https://o-site.spb.ru/_races/150504/150504_res_foto.htm',
        info: 'Соревнования организует ФСО СПб в рамках праздника, приуроченного 70-летию Победы, организуемого "Комитетом по молодёжной политике и взаимодействию с общественными организациями Санкт-Петербурга" В спортивной части программы праздника: - городской спринт (по карте 2015г, автор Виктор Добрецов), - ориентирование в лабиринте, - военно-патриотический квест.',
        o_site: '150504',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#211',
        map: 'kronshtadt_2019',
        maps: './original_maps/starts/other/kronshtadt_2019_05_04_m_omaps.webp'
    },
    {
        id: 'SPB_20150506_1',
        date: '2015-05-06',
        place: 'Сосновка',
        name: 'Sprint Tour SPb 2015, 4 этап',
        photo: 'https://vk.ru/album-92124592_215056782',
        start: 'SPRINT_TOUR',
        res: 'https://reg.o-time.ru/race/15026',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf',
        map: 'sosnovka_mototrek_2015'
    },
    {
        id: 'SPB_20150509_1',
        date: '2015-05-09',
        place: 'Лемболово',
        name: 'Открытые городские соревнования ДЕНЬ ПОБЕДЫ',
        reg: 'http://o-reg.spb.ru/',
        res: 'https://o-site.spb.ru/_races/150509/150509_res_r.htm',
        split: 'https://o-site.spb.ru/_races/150509/150509_split.htm',
        info: 'Открытые городские соревнования "День Победы" - открытие летнего ссезона. На соревнованиях возможно выполнение массовых разрядов.',
        o_site: '150509',
        bulletin: 'https://o-site.spb.ru/_races/150509/150509_info.htm',
        map: 'lembolovo_2024',
        owner: 'AZIMUT'
    },
    {
        id: 'SPB_20150510_1',
        date: '2015-05-10',
        place: 'Всеволожск',
        name: 'Кубок Всеволожского района, 1 этап',
        type: 'ROGAINE',
        fmt: '4',
        link: 'http://o-site.spb.ru/news.php',
        map: 'vsevolozhsk_2015'
    },
    {
        id: 'SPB_20150510_2',
        date: '2015-05-10',
        place: 'Петяярви',
        name: 'Яркий Кубок 2015, 1 этап',
        o_site: '2015CupYM',
        split: 'http://www.o-site.spb.ru/_races/2015CupYM/150510_split.htm',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#212',
        start: 'YM_CUP'
    },
    {
        id: 'SPB_20150511_1',
        date: '2015-05-11',
        place: 'Баболовский парк',
        name: 'Баболовский Микс',
        res: ['https://o-site.spb.ru/_races/150511/150511_res_masstart.pdf', 'https://o-site.spb.ru/_races/150511/150511_res_sprint.pdf'],
        o_site: '150511',
        bulletin: 'https://o-site.spb.ru/_races/150511/150511_info2.htm',
        map: 'pushkin_babolovsky_2019',
        map: 'pushkin_babolovsky_2019'
    },
    {
        id: 'SPB_20150511_2',
        date: '2015-05-11',
        place: 'Токсово',
        name: 'Яркий Кубок 2015, 2 этап',
        res: 'https://o-site.spb.ru/_races/2015CupYM/150511_res_official.pdf',
        split: 'http://www.o-site.spb.ru/_races/2015CupYM/150511_split.htm',
        o_site: '2015CupYM',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#213',
        start: 'YM_CUP'
    },
    {
        id: 'SPB_20150513_1',
        date: '2015-05-13',
        place: 'Манеж Алексеева',
        name: 'Sprint Tour SPb 2015, 5 этап',
        start: 'SPRINT_TOUR',
        photo: 'https://vk.ru/album-92124592_215387133',
        map: 'manezh_alekseeva_2015',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf',
        res: 'https://reg.o-time.ru/race/15027'
    },
    {
        id: 'SPB_20150514_1',
        date: '2015-05-14',
        place: 'Митрополичий сад Александро-Невской Лавры',
        name: 'Спортивное ориентирование - в школу, (Центральный р-н)',
        res: ['https://o-site.spb.ru/_races/150514/150514_res_lab.htm', 'https://o-site.spb.ru/_races/150514/150514_res.htm'],
        split: 'https://o-site.spb.ru/_races/150514/150514_split.htm',
        photo: 'https://o-site.spb.ru/_races/150514/150514_res_foto.htm',
        info: 'Проект Федерации Спортивного Ориентирования Санкт-Петербурга, направленный на популяризацию спортивного ориентирования среди школьников. Проходит при поддержке: Комитета по молодежной политике и взаимодействию с общественными организациями Санкт-Петербурга и ОАО "Фацер"',
        o_site: '150514',
        map: 'lavra_2015',
        start: 'SCHOOL'
    },
    {
        id: 'SPB_20150514_2',
        date: '2015-05-14',
        place: 'Кузьмолово, полигон (зона Z)',
        name: 'Кузьмоловские старты, 4 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf',
        split: 'https://o-site.spb.ru/_races/150409/150514_res.htm'
    },
    {
        id: 'SPB_20150515_1',
        date: '2015-05-15',
        name: 'Открытые соревнования школьников Выборгского р-на СПб',
        place: 'шк №468',
        o_reg: 489,
        res: 'https://o-site.spb.ru/_races/150515/150515_res.htm',
        split: 'https://o-site.spb.ru/_races/150515/150515_split.htm',
        o_site: '150515'
    },
    {
        id: 'SPB_20150516_1',
        date: '2015-05-16',
        name: 'Весенний водный рогейн',
        type: 'ROGAINE',
        reg: 'http://www.multsport.ru/starts/canoe-rogaine-2015/registration.html',
        video: 'https://www.youtube.com/watch?v=drg5qeThb9g',
        owner: 'MULTSPORT',
        o_site: '150616_VR'
    },
    {
        id: 'SPB_20150516_2',
        date: '2015-05-16',
        place: 'УТЦ Кавголово',
        name: 'Чемпионат и Первенство СПб, спринт',
        start: 'SPB_CHAMP',
        o_reg: 487,
        res: 'https://o-site.spb.ru/_races/150516/150516_itogrez.pdf',
        split: 'https://o-site.spb.ru/_races/150516/150516_split.htm',
        video: 'https://www.youtube.com/watch?v=_d2QYPpX-W0',
        o_site: '150516',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#214',
        reskeep: 257,
        bulletin: 'https://o-site.spb.ru/_races/150516/150516_info4.html',
        o_gps: {
            'М': 512,
            'Ж': 514,
            'ALL': 513
        },
        map: 'kavgolovo_utts_2023'
    },
    {
        id: 'SPB_20150516_3',
        date: '2015-05-16',
        place: 'Токсово, Орлиная гора',
        name: 'Чемпионат и первенство ЛО по вело, спринт',
        start: 'LO_CHAMP',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/150516v/ResultList.htm',
        split: 'https://o-site.spb.ru/_races/150516v/ResultList1.htm',
        info: 'Открытый Чемпионат и первенство Ленинградской области по ориентированию на велосипедах. Спринт.',
        o_site: '150516v',
        bulletin: 'https://o-site.spb.ru/_races/150516v/150516v_info.html',
        map: 'orlinaya_gora_2004'
    },
    {
        id: 'SPB_20150517_1',
        date: '2015-05-17',
        name: 'Российский Азимут ЛО',
        place: 'Всеволожск, Южный',
        owner: 'SFSO_LO',
        o_site: '150517_LO',
        bulletin: 'https://o-site.spb.ru/_races/150517_LO/150517_LO_info.pdf',
        split: 'https://o-site.spb.ru/_races/150517_LO/150517_LO_split.htm'
    },
    {
        id: 'SPB_20150517_2',
        date: '2015-05-17',
        place: 'Пискаревский парк',
        name: 'Российский Азимут СПб',
        reg: 'http://o-reg.spb.ru/',
        info: 'Прием заявок в системе o-reg.spb.ru до 15:00 15 мая',
        owner: 'SFSO_SPB',
        o_site: '150517_RA_SPb',
        bulletin: 'https://o-site.spb.ru/_races/150517_RA_SPb/150517_infoRA.htm',
        split: 'https://o-site.spb.ru/_races/150517_RA_SPb/20150517_split.htm',
        map: 'piskarevsky_2012'
    },
    {
        id: 'SPB_20150520_1',
        date: '2015-05-20',
        place: 'ГБОУ CОШ №98, ул Софьи Ковалевской, 16-6',
        name: 'Спортивное ориентирование - в школу, Калининский р-н',
        res: ['https://o-site.spb.ru/_races/150520/150520_res_lab.htm', 'https://o-site.spb.ru/_races/150520/150520_res.htm'],
        split: 'https://o-site.spb.ru/_races/150520/150520_split.htm',
        photo: 'https://o-site.spb.ru/_races/150520/150520_res_foto.htm',
        info: 'Проект Федерации Спортивного Ориентирования Санкт-Петербурга, направленный на популяризацию спортивного ориентирования среди школьников. Проходит при поддержке: Комитета по молодежной политике и взаимодействию с общественными организациями Санкт-Петербурга и ОАО "Фацер"',
        o_site: '150520',
        map: 'school_98_2015',
        start: 'SCHOOL'
    },
    {
        id: 'SPB_20150521_1',
        date: '2015-05-20',
        place: 'парк ак.Сахарова',
        name: 'Sprint Tour SPb 2015, 6 этап',
        start: 'SPRINT_TOUR',
        photo: 'https://vk.ru/album-92124592_215741529',
        res: 'https://reg.o-time.ru/race/15028',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf'
    },
    {
        id: 'SPB_20150521_2',
        date: '2015-05-21',
        place: 'Токсово',
        name: 'Кузьмоловские старты, 5 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf',
        split: 'https://o-site.spb.ru/_races/150409/150521_res.htm'
    },
    {
        id: 'SPB_20150523_1',
        date: '2015-05-23',
        endDate: '2015-05-24',
        place: 'Выборг',
        name: 'Выборгская Тройка',
        start: 'VYBORGSKY_TROIKA',
        reg: 'http://sportident.ru/entry/grup_info.php?g=13927&id=1160',
        res: [
            'https://o-site.spb.ru/_races/15052324/150523_sprint_rez.htm',
            'https://o-site.spb.ru/_races/15052324/150523_night_rez.htm',
            'https://o-site.spb.ru/_races/15052324/150523_24_summa.htm',
            'https://o-site.spb.ru/_races/15052324/150524_rez.htm'
        ],
        split: [
            'https://o-site.spb.ru/_races/15052324/150523_sprint_split.htm',
            'https://o-site.spb.ru/_races/15052324/150523_night_split.htm',
            'https://o-site.spb.ru/_races/15052324/150524_split.htm'
        ],
        video: ['https://www.youtube.com/watch?v=rwDALxi7LAA','https://www.youtube.com/watch?v=Jss4k8Z8Tls'],
        owner: ['VYBORG','NW'],
        o_site: '15052324'
    },
    {
        id: 'SPB_20150523_2',
        date: '2015-05-23',
        place: 'Кутузовское, Отрадное оз',
        name: 'BikeAdventure',
        type: ['ROGAINE', 'VELO'],
        link: 'https://vk.com/bikeadventure',
        res: [
            'https://www.bikeadventure.ru/arhiv/arhiv-2015-1.php',
            'https://www.bikeadventure.ru/upload/files/arhiv-2015-1/ba_2015_r.htm'
        ],
        photo: [
            'https://vk.com/album-30311715_215508127',
            'https://www.bikeadventure.ru/photo-gallery/?PAGE_NAME=section&SECTION_ID=31'
        ],
        map: 'otradnoe_ba_2015',
        start: 'BA',
        maps: [
            'https://www.bikeadventure.ru/upload/files/arhiv-2015-1/ba2015_1.png',
            'https://www.bikeadventure.ru/upload/files/arhiv-2015-1/ba2015_2.png',
            'https://www.bikeadventure.ru/upload/files/arhiv-2015-1/ba2015_3.png',
            'https://www.bikeadventure.ru/upload/files/arhiv-2015-1/ba2015_leg_1.png'
        ],
        split: 'https://www.bikeadventure.ru/upload/files/arhiv-2015-1/ba_2015_s.htm',
        bulletin: 'https://www.bikeadventure.ru/upload/files/arhiv-2015-1/%D0%9F%D0%BE%D0%BB%D0%BE%D0%B6%D0%B5%D0%BD%D0%B8%D0%B5%20BikeAdventure%202015.docx',
    },
    {
        id: 'SPB_20150524_1',
        date: '2015-05-24',
        place: 'Лемболово',
        name: 'Слингорогейн',
        type: 'ROGAINE',
        video: ['https://www.youtube.com/watch?v=X6Uqse_T99M','https://www.youtube.com/watch?v=utaVbBDK6bk']
    },
    {
        id: 'SPB_20150527_1',
        date: '2015-05-27',
        place: 'шк №2',
        name: 'Sprint Tour SPb 2015, 7 этап',
        start: 'SPRINT_TOUR',
        photo: 'https://vk.ru/album-92124592_216010954',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf',
        res: 'https://reg.o-time.ru/race/15029'
    },
    {
        id: 'SPB_20150528_1',
        date: '2015-05-28',
        place: 'Вартемяги',
        name: 'Кузьмоловские старты, 6 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf',
        split: 'https://o-site.spb.ru/_races/150409/150528_res.htm'
    },
    {
        id: 'SPB_20150530_1',
        date: '2015-05-30',
        place: 'Облучье',
        coord: [59.304283, 32.222488],
        name: 'Соревнования памяти Юрия Березюка',
        orgeo: 1755,
        // reg: 'https://orgeo.ru',
        endReg: '2015-05-28 23:50',
        res: 'https://o-site.spb.ru/_races/150530_Bud/150530_res.htm',
        split: 'https://o-site.spb.ru/_races/150530_Bud/150530_split.htm',
        o_site: '150530_Bud',
        bulletin: 'https://o-site.spb.ru/_races/150530_Bud/150530_info.pdf',
        owner: 'EGRV_SRG'
    },
    {
        id: 'SPB_20150530_2',
        date: '2015-05-30',
        place: 'Зеленогорск',
        name: 'Чемпионат и Первенство СПб по вело-О, лонг',
        start: 'SPB_CHAMP',
        type: 'VELO',
        o_reg: 493,
        res: 'https://o-site.spb.ru/_races/150530/150530_prot.pdf',
        split: 'http://100x24.ru/2015/results/20150530_split.htm',
        o_site: '150530',
        bulletin: 'https://o-site.spb.ru/_races/150530/150530_info2.htm'
    },
    {
        id: 'SPB_20150530_3',
        date: '2015-05-30',
        endDate: '2015-05-31',
        place: 'Тукумс, Латвия',
        region: 'LATVIA',
        name: 'Чемпионат Прибалтики',
        o_site: '15053031'
    },
    {
        id: 'SPB_20150530_4',
        date: '2015-05-30',
        place: 'Осельки',
        name: 'Кубок Белых Ночей 2014/15, 9 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/WNC2015/150530_res.htm',
        split: 'http://o-site.spb.ru/_races/WNC2015/150530_split.htm',
        o_site: 'WNC2015',
        map: 'oselki_2015'
    },
    {
        id: 'SPB_20150530_5',
        date: '2015-05-30',
        place: 'Калинино',
        name: 'Весенний марш-бросок',
        type: 'TOURISM',
        start: 'MB',
        map: 'kalinino_2015',
        maps: [
            'https://kandid.ru/maps15/vmb_1.png',
            'https://kandid.ru/maps15/vmb_2.png',
            'https://kandid.ru/maps15/vmb_3.png'
        ],
        res: 'https://kandid.ru/?p=5_2015',
        split: 'https://kandid.ru/vmb2015s.html',
        photo: [
            'https://kandid.ru/?p=4_25',
            'https://vk.com/album-29327859_210617349'
        ],
        bulletin: 'https://kandid.ru/oldrules/vmb2015.pdf',
    },
    {
        id: 'SPB_20150531_1',
        date: '2015-05-31',
        place: 'Зеленогорск, Чёрные оз',
        name: 'Памяти друзей',
        reg: 'http://o-reg.spb.ru',
        res: 'https://o-site.spb.ru/_races/150531_Az/150531_res.htm',
        split: 'https://o-site.spb.ru/_races/150531_Az/150531_split.htm',
        o_site: '150531_Az',
        bulletin: 'https://o-site.spb.ru/_races/150531_Az/150531_info.htm',
        owner: 'AZIMUT',
        map: 'zelenogorsk_chernye_2023'
    },
    {
        id: 'SPB_20150603_1',
        date: '2015-06-03',
        place: 'Новоорловский л/п',
        name: 'Sprint Tour SPb 2015, 8 этап',
        start: 'SPRINT_TOUR',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf',
        res: 'https://reg.o-time.ru/race/15030',
        map: 'novoorlovsky_2015'
    },
    {
        id: 'SPB_20150604_1',
        date: '2015-06-04',
        place: 'Токсово',
        name: 'Кузьмоловские старты, 7 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf',
        split: 'https://o-site.spb.ru/_races/150409/150604_res.htm'
    },
    {
        id: 'SPB_20150606_1',
        date: '2015-06-06',
        place: 'Кузнечное',
        map: 'kuznechnoe_2009',
        name: 'Горный кросс-47',
        type: 'ROGAINE',
        res: 'https://o-site.spb.ru/_races/150606GK/150606R_res.pdf',
        split: 'https://o-site.spb.ru/_races/150606GK/150606R_split.htm',
        fmt: '24, 6',
        start: 'GORNY_CROSS',
        o_site: '150606GK',
        bulletin: 'https://o-site.spb.ru/_races/150606GK/GK150606_info2.pdf'
    },
    {
        id: 'SPB_20150606_2',
        date: '2015-06-06',
        place: 'Мичуринское',
        name: 'Памяти Сергея Кузнецова',
        o_gps: {
            'М':531,
            'Ж':532
        },
        res: 'https://o-site.spb.ru/_races/150606/150606_res_correct.htm',
        split: 'https://o-site.spb.ru/_races/150606/150606_splits.htm',
        o_site: '150606',
        bulletin: 'https://o-site.spb.ru/_races/150606/150606_info3.pdf'
    },
    {
        id: 'SPB_20150607_1',
        date: '2015-06-07',
        place: 'Мичуринское',
        name: 'Чемпионат и Первенство СПб, лонг',
        res: ['https://o-site.spb.ru/_races/150607/150607_offical_res.pdf', 'https://o-site.spb.ru/_races/150607/150607_res.htm'],
        split: 'https://o-site.spb.ru/_races/150607/150607_split.htm',
        o_site: '150607',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#215',
        o_gps: {
            'М':533,
            'Ж':534
        },
        bulletin: 'https://o-site.spb.ru/_races/150607/150607_info3.pdf',
        map: 'psk_2015_06_07',
        start: ['KZNTSVA','SPB_CHAMP'],
        reskeep: 245
    },
    {
        id: 'SPB_20150611_1',
        date: '2015-06-11',
        place: 'Кажма, северная Онега',
        region: 'KARELIA',
        name: 'Red Fox Adventure Race',
        video: ['https://www.youtube.com/watch?v=8gIyoNa8EKo','https://www.youtube.com/watch?v=4wQqO4_TBv4'],
        type: 'MULTI',
        start: 'RFAR',
        map: 'onega_kazhma_rfar_2015'
    },
    {
        id: 'SPB_20150612_1',
        date: '2015-06-12',
        endDate: '2015-06-14',
        place: 'Мичуринское',
        name: 'Невский Азимут',
        reg: 'http://o-reg.spb.ru/',
        res: [
            'https://o-site.spb.ru/_races/15061215_NA/150612_res.htm',
            'https://o-site.spb.ru/_races/15061215_NA/150613_res.htm',
            'https://o-site.spb.ru/_races/15061215_NA/150614_res_G.htm',
            'https://o-site.spb.ru/_races/15061215_NA/150614_res_Ut.htm'
        ],
        split: [
            'https://o-site.spb.ru/_races/15061215_NA/150612_split.htm',
            'https://o-site.spb.ru/_races/15061215_NA/150613_split.htm',
            'https://o-site.spb.ru/_races/15061215_NA/150614_split_G.htm',
            'https://o-site.spb.ru/_races/15061215_NA/150614_split_Ut.htm'
        ],
        start: 'NA',
        o_site: '15061215_NA',
        bulletin: 'https://o-site.spb.ru/_races/15061215_NA/15061214_info1_.htm',
        map: ['na_2015_06_12', 'na_2015_dolgoe', 'na_2015_06_14'],
        o_gps: 544
    },
    {
        id: 'SPB_20150616_1',
        date: '2015-06-16',
        endDate: '2015-06-21',
        name: 'Фестиваль «Белые Ночи»',
        place: 'Мичуринское',
        res: ['https://o-site.spb.ru/_races/15061621/15061621_res-official.zip', 'https://o-site.spb.ru/_races/15061621/15061621_summ.zip'],
        split: [
            'https://o-site.spb.ru/_races/15061621/150616_split.htm',
            'https://o-site.spb.ru/_races/15061621/150617_split1.htm',
            'https://o-site.spb.ru/_races/15061621/150617_split2.htm',
            'https://o-site.spb.ru/_races/15061621/150618_split.htm',
            'https://o-site.spb.ru/_races/15061621/150619_split.htm',
            'https://o-site.spb.ru/_races/15061621/150620_split.htm',
            'https://o-site.spb.ru/_races/15061621/150621_split.htm'
        ],
        start: ['WN','YM'],
        o_site: '15061621',
        bulletin: 'https://o-site.spb.ru/_races/15061621/15061621_info.pdf',
        map: ['ym_2015_06_16', 'ym_2015_yagodnoe_long', 'ym_2015_06_18', 'wn_2015_06_19', 'wn_2015_06_20', 'wn_2015_06_21']
    },
    {
        id: 'SPB_20150620_1',
        date: '2015-06-20',
        place: 'Мичуринское',
        name: 'Чемпионат и первенство ЛО по вело, классика',
        start: 'LO_CHAMP',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/150620v/ResultList.htm',
        split: 'https://o-site.spb.ru/_races/150620v/ResultList1.htm',
        info: 'Открытый Чемпионат и первенство Ленинградской области по ориентированию на велосипедах. Классика.',
        o_site: '150620v'
    },
    {
        id: 'SPB_20150704_1',
        date: '2015-07-04',
        place: 'Лемболово',
        name: 'Trail-8',
        info: 'Трейловый забег',
        o_site: '150704',
        o_gps: 568
    },
    {
        id: 'SPB_20150704_2',
        date: '2015-07-04',
        name: 'Кубок Белых Ночей - 2014/15',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/WNC2015/150704_res.htm',
        split: 'http://o-site.spb.ru/_races/WNC2015/150704_split.htm',
        o_site: 'WNC2015',
        map: 'garbolovo_sirkkajarvi'
    },
    {
        id: 'SPB_20150704_3',
        date: '2015-07-04',
        place: 'Орехово - Пятиречье - Запорожское',
        name: 'Приключенческая гонка MatrasOFF Race',
        reg: 'http://www.multsport.ru/starts/matrasoff-race-2015/registration.html',
        owner: 'MULTSPORT',
        o_site: '15070405'
    },
    {
        id: 'SPB_20150705_1',
        date: '2015-07-05',
        place: 'Цвелодубово',
        name: 'Яркий Кубок 2015, 3 этап',
        o_site: '2015CupYM',
        split: 'http://www.o-site.spb.ru/_races/2015CupYM/150705_split.htm',
        start: 'YM_CUP'
    },
    {
        id: 'SPB_20150711_1',
        date: '2015-07-11',
        endDate: '2015-07-12',
        place: 'Смоляное',
        name: 'Летнее первенство Белых Ночей',
        res: [
            'https://o-site.spb.ru/_races/15071112/150711_res.htm',
            'https://o-site.spb.ru/_races/15071112/15071112_res.htm',
            'https://o-site.spb.ru/_races/15071112/150712_res.htm'
        ],
        split: ['https://o-site.spb.ru/_races/15071112/150711_split.htm', 'https://o-site.spb.ru/_races/15071112/150712_split.htm'],
        map: 'smoljanoe_2015',
        owner: 'WN',
        o_site: '15071112',
        bulletin: 'https://o-site.spb.ru/_races/15071112/15071112_info.pdf'
    },
    {
        id: 'SPB_20150718_1',
        date: '2015-07-18',
        name: 'Тренировочный старт О-Выборга №1',
        place: 'Верхне-Черкасово',
        res: 'https://o-site.spb.ru/_races/150718/150718_res.htm',
        split: 'https://o-site.spb.ru/_races/150718/150718_split.htm',
        owner: 'VYBORG',
        o_site: '150718',
        bulletin: 'https://o-site.spb.ru/_races/150718/150718_info.pdf',
        map: 'verkchne_cherkasovo_2015'
    },
    {
        id: 'SPB_20150725_1',
        date: '2015-07-25',
        place: 'Красный Холм',
        name: 'Тренировочный старт О-Выборга №2',
        reg: 'http://o-reg.spb.ru',
        res: 'https://o-site.spb.ru/_races/150725_tr/150725_res.htm',
        split: 'https://o-site.spb.ru/_races/150725_tr/150725_split.htm',
        owner: 'VYBORG',
        o_site: '150725_tr',
        bulletin: 'https://o-site.spb.ru/_races/150725_tr/150725_info.pdf',
        map: 'paltsevo_2015'
    },
    {
        id: 'SPB_20150726_1',
        date: '2015-07-26',
        place: 'Токсово-Рапполово-Охта парк',
        fmt: '4',
        name: '2 этап кубка Всеволожского района по рогейну',
        type: 'ROGAINE',
        reg: 'http://www.x-race.info/calendar/54796/request/',
        res: ['https://o-site.spb.ru/_races/150726/150726_res.htm', 'https://o-site.spb.ru/_races/150726/150726_res_abs.htm'],
        split: 'https://o-site.spb.ru/_races/150726/150726_split.htm',
        o_site: '150726',
        bulletin: 'http://www.multsport.ru/images/rog2cupVs/2Cup_Vsevolozhsk_district_Rogaining.pdf'
    },
    {
        id: 'SPB_20150801_1',
        date: '2015-08-01',
        place: 'Первомайское',
        name: 'RedFox мультирогейн, RedFox мульти-kids',
        start: 'RFAR',
        type: ['MULTI', 'ROGAINE'],
        o_reg: 498,
        res: ['https://o-site.spb.ru/_races/150801/150801_res.htm', 'https://o-site.spb.ru/_races/150801/150801_res_kids.htm'],
        split: ['https://o-site.spb.ru/_races/150801/150801_split.htm', 'https://o-site.spb.ru/_races/150801/150801_split_kids.htm'],
        info: 'Рогейн в мультиспортивном формате. Участникам предлагаются следующие форматы: «MR-6» мультирогейн в формате 6 часов, «MR-3» мультирогейн в формате 3 часа, «Kids 9-11» (дети от 9 до 11 лет), «Kids 12-14» (дети от 12 до 14 лет).',
        fmt: '6, 3',
        o_site: '150801',
        map: 'pervomajskoe_2015'
    },
    {
        id: 'SPB_20150808_1',
        date: '2015-08-08',
        endDate: '2015-08-09',
        place: 'Каменногорск',
        name: 'Чемпионат России по рогейну на велосипедах',
        type: ['ROGAINE','VELO'],
        reg: 'http://x-race.info/calendar/48512/request/',
        res: [
            'https://web.archive.org/web/20160402114407id_/http://www.piterhappening.ru/docs/Results_velo2015_final.pdf',
            // 'http://piterhappening.ru/docs/Results_velo2015_final.pdf' // недоступна
            'https://rogaining.ru/news/rogaine-news/results-events'
        ],
        split: ['https://o-site.spb.ru/_races/150809/150808_split.htm', 'https://web.archive.org/web/20160730220217/http://piterhappening.ru/docs/150808_split.htm'],
        info: '24 часа Велосипедный рогейн — Чемпионат России. Одновременно проводятся рогейны в двух альтернативных форматах: 9 часов Велосипедный рогейн - «Питер Хэппининг 2015» 9 часов Беговой рогейн - «Питер Хэппининг 2015». Победители: Владимир Левченко, Илья Строганов (MDK - Russia Adventure Team) – 330, 22:02:44; 2. Нагаев А., Колганов Е. (Chasing Daylight) 330; СО: Барышникова Н., Кашин Д., Розанов П. (Беличий отряд) 295; ЖО: Сафина М., Миронова И. (Полный X-Race) 217. Команд — 34, участников — 70.',
        start: 'RRC',
        o_site: '150809',
        bulletin: [
            // 'https://web.archive.org/web/20160806141039/http://x-race.info/calendar/48512/regulations/'
            // 'https://web.archive.org/web/20160204214314/http://piterhappening.ru/velo2015_information.html'
            // 'https://web.archive.org/web/20160730163630/http://piterhappening.ru/docs/Information_bulleten_2.doc'
            'http://x-race.info/calendar/48512/regulations/'
        ],
        link: [
            'https://web.archive.org/web/20160204203719/http://piterhappening.ru/velo2015_map.html',
            'https://rogaining.ru/news/rogaine-news/results-events/rrc2015-bike'
            // 'http://piterhappening.ru/' // недоступна
            // 'https://drive.google.com/file/d/0B71owoPsi_fiQW9YanhhbzVnVTg/view' // недоступна
            // 'https://www.facebook.com/media/set/?set=a.414644988735957.1073741894.262182410648883&type=3' // недоступна
            // 'http://x-race.info/calendar/48512/request_list/' // недоступна
        ],
        photo: [
            'https://web.archive.org/web/20160204214241/http://piterhappening.ru/velo2015_foto.html',
            'https://vk.com/album2903677_219224177'
            // 'http://adventureraces.ru/photo/?id_of_section=11&id_of_photogallery=74' // недоступна
            // 'https://plus.google.com/photos/118168096519803259968/albums/6181414038839235329' // недоступна
        ],
        coord: [60.9526, 29.1303],
        fmt: '24 вело, 9'
    },
    {
        id: 'SPB_20150809_1',
        date: '2015-08-09',
        name: 'Памяти Димы Фатидинова',
        place: 'Лемболово',
        reg: 'http://o-reg.spb.ru/',
        o_site: '150809_110',
        bulletin: 'https://o-site.spb.ru/_races/150809_110/150809_info2.pdf',
        split: 'https://o-site.spb.ru/_races/150809_110/150809_res.htm',
        map: 'lembolovo_2024'
    },
    {
        id: 'SPB_20150815_1',
        date: '2015-08-15',
        place: 'оз Воробьево',
        name: 'Яркий Кубок 2015, 4 этап',
        o_site: '2015CupYM',
        split: 'http://www.o-site.spb.ru/_races/2015CupYM/150815_split.htm',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#216',
        start: 'YM_CUP',
        map: 'vorobjevo_2024'
    },
    {
        id: 'SPB_20150816_1',
        date: '2015-08-16',
        place: 'Зеленогорск',
        name: 'Велорогейн 100x24',
        type: 'ROGAINE',
        reg: 'http://www.o-reg.spb.ru/',
        res: 'http://100x24.ru/2015/results/20150816_res.htm',
        split: 'http://100x24.ru/2015/results/20150816_split.htm',
        bulletin: 'http://100x24.ru/2015/docs/20150816_bull.htm',
        o_site: '150816_velo',
        start: '100x24',
        maps: [
            'https://100x24.ru/2015/maps/100x24_2015_mtbo.gif'
        ]
    },
    {
        id: 'SPB_20150816_2',
        date: '2015-08-16',
        place: 'оз Воробьево',
        name: 'Яркий Кубок 2015, 5 этап',
        o_site: '2015CupYM',
        split: 'http://www.o-site.spb.ru/_races/2015CupYM/150816_split.htm',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#217',
        start: 'YM_CUP',
        map: 'vorobjevo_2024'
    },
    {
        id: 'SPB_20150823_1',
        date: '2015-08-23',
        place: 'Комарово',
        name: 'Зелёный Змей',
        res: 'https://o-site.spb.ru/_races/150823_zz/150823_res.htm',
        info: 'Традиционный тренировочный старт КСО "Азимут" - ориентирование по спец. условиям.',
        start: 'GS',
        o_site: '150823_zz',
        bulletin: 'https://o-site.spb.ru/_races/150823_zz/150823_info.htm'
    },
    {
        id: 'SPB_20150823_2',
        date: '2015-08-23',
        place: 'Лемболово',
        name: 'Чемпионат и Первенство СПб по вело-О, классика',
        start: 'SPB_CHAMP',
        type: 'VELO',
        reg: 'http://o-reg.spb.ru',
        res: 'http://www.multsport.ru/news/results-mtbo-lemb15.html',
        owner: 'MULTSPORT',
        o_site: '150823_velo',
        bulletin: 'https://o-site.spb.ru/_races/150823_velo/150823_info.htm',
        map: 'lembolovo_velo_2023'
    },
    {
        id: 'SPB_20150829_1',
        date: '2015-08-29',
        name: 'History Race',
        type: 'ROGAINE',
        reg: 'http://www.x-race.info/calendar/54860/request/',
        res: ['https://o-site.spb.ru/_races/150829/150829_res.pdf', 'https://o-site.spb.ru/_races/150829/150829_split.rar'],
        o_site: '150829'
    },
    {
        id: 'SPB_20150830_1',
        date: '2015-08-30',
        place: 'Кузьмоловский',
        name: 'Яркий Кубок 2015, 6 этап',
        o_site: '2015CupYM',
        split: 'http://www.o-site.spb.ru/_races/2015CupYM/150830_split.htm',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#218',
        start: 'YM_CUP'
    },
    {
        id: 'SPB_20150902_1',
        date: '2015-09-02',
        place: 'Ломоносовская',
        name: 'Sprint Tour SPb 2015, 9 этап',
        start: 'SPRINT_TOUR',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf',
        res: 'https://reg.o-time.ru/race/15031',
        map: 'lomonosovskaya_2015'
    },
    {
        id: 'SPB_20150903_1',
        date: '2015-09-03',
        place: 'Кавголово',
        name: 'Кузьмоловские старты, 8 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf',
        split: 'https://o-site.spb.ru/_races/150409/150903_res.htm'
    },
    {
        id: 'SPB_20150905_1',
        date: '2015-09-05',
        place: 'Псковская обл., Печорский р-н',
        region: 'PSKOV',
        name: 'Чемпионат СЗФО по рогейну',
        type: 'ROGAINE',
        o_site: '150905_rog',
        bulletin: 'https://o-site.spb.ru/_races/150905_rog/150905_info.pdf'
    },
    {
        id: 'SPB_20150906_1',
        date: '2015-09-06',
        place: 'Ильичёво, Болотная станция',
        name: 'Чемпионат и Первенство СПб, марафон',
        start: 'SPB_CHAMP',
        reg: 'http://o-reg.spb.ru',
        res: [
            'https://o-site.spb.ru/_races/150906/150906_res.htm',
            'https://o-site.spb.ru/_races/150906/150906_resPrv.pdf',
            'https://o-site.spb.ru/_races/150906/150906_resCh.pdf'
        ],
        split: 'https://o-site.spb.ru/_races/150906/150906_split.htm',
        o_gps: {
            'МЭ': 657,
            'ЖЭ': 658
        },
        o_site: '150906',
        bulletin: 'https://o-site.spb.ru/_races/150906/150906_info3.pdf',
        reskeep: 238,
        map: 'ilychevo-simagino_2015'
    },
    {
        id: 'SPB_20150908_1',
        date: '2015-09-08',
        place: 'Лехтуси',
        name: 'Weekly Orient, 1 этап',
        start: 'WEEKLY_ORIENT',
        o_site: '150908',
        bulletin: 'http://white-o-nights.ru/wo-8leg/',
        split: 'http://white-o-nights.ru/wp-content/uploads/2015/08/Weekly-Orient-1-%D1%8D%D1%82%D0%B0%D0%BF-%D1%81.htm',
        map: 'lehtusi_valkijarvi_2016'
    },
    {
        id: 'SPB_20150909_1',
        date: '2015-09-09',
        place: 'Школа №339, ул Дыбенко 12-2',
        name: 'Спортивное ориентирование - в школу, Невский р-н',
        start: 'SCHOOL',
        res: ['https://o-site.spb.ru/_races/150909/150909_res_lab.htm', 'https://o-site.spb.ru/_races/150909/150909_res.htm'],
        split: 'https://o-site.spb.ru/_races/150909/150909_split.htm',
        photo: 'https://o-site.spb.ru/_races/150909/150909_res_foto.htm',
        info: 'Проект Федерации Спортивного Ориентирования Санкт-Петербурга, направленный на популяризацию спортивного ориентирования среди школьников. Проходит при поддержке: Комитета по молодежной политике и взаимодействию с общественными организациями Санкт-Петербурга и ОАО "Фацер"',
        o_site: '150909'
    },
    {
        id: 'SPB_20150909_2',
        date: '2015-09-09',
        place: 'Удельный парк',
        name: 'Sprint Tour SPb 2015, 10 этап',
        start: 'SPRINT_TOUR',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf',
        res: 'https://reg.o-time.ru/race/15032',
        map: 'udelnaya_2015'
    },
    {
        id: 'SPB_20150910_1',
        date: '2015-09-10',
        place: 'Токсово, оз Хепоярви',
        name: 'Кузьмоловские старты, 9 этап',
        start: 'KUZMOLOVSKY_STARTS',
        res: 'https://o-site.spb.ru/_races/150409/150910_split.htm',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf'
    },
    {
        id: 'SPB_20150912_1',
        date: '2015-09-12',
        place: 'Молодежное',
        map: 'molodezhnoe_gk_2024',
        name: 'Горный кросс-48',
        type: 'ROGAINE',
        res: 'https://o-site.spb.ru/_races/150912R/150912R_res.pdf',
        split: 'https://o-site.spb.ru/_races/150912R/150912R_split.htm',
        fmt: '5(4), 2',
        start: 'GORNY_CROSS',
        o_site: '150912R',
        bulletin: 'https://o-site.spb.ru/_races/150912R/150912_info.pdf'
    },
    {
        id: 'SPB_20150913_1',
        date: '2015-09-13',
        name: 'Чемпионат и Первенство Ленинградской области',
        start: 'LO_CHAMP',
        place: 'Токсово',
        reg: 'http://o-reg.spb.ru/',
        res: ['https://o-site.spb.ru/_races/15091213/20150912_rez.htm', 'https://o-site.spb.ru/_races/15091213/20150913_rez.htm'],
        split: 'https://o-site.spb.ru/_races/15091213/20150913_split.htm',
        o_site: '15091213',
        bulletin: 'https://o-site.spb.ru/_races/15091213/15091213_info.pdf'
    },
    {
        id: 'SPB_20150915_1',
        date: '2015-09-15',
        place: 'Осельки',
        name: 'Weekly Orient, 2 этап',
        start: 'WEEKLY_ORIENT',
        o_site: '150908',
        bulletin: 'http://white-o-nights.ru/wo-8leg/',
        split: 'http://white-o-nights.ru/wp-content/uploads/2015/08/Weekly-Orient-2-%D1%8D%D1%82%D0%B0%D0%BF-%D1%81.htm',
        map: 'oselki_2015'
    },
    {
        id: 'SPB_20150916_1',
        date: '2015-09-16',
        place: 'шк №158',
        name: 'Sprint Tour SPb 2015, 11 этап',
        start: 'SPRINT_TOUR',
        photo: 'https://vk.ru/album-92124592_220682762',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf',
        res: 'https://reg.o-time.ru/race/15033'
    },
    {
        id: 'SPB_20150917_1',
        date: '2015-09-17',
        place: 'Токсово, Каменная дорога',
        name: 'Кузьмоловские старты, 10 этап',
        start: 'KUZMOLOVSKY_STARTS',
        res: 'https://o-site.spb.ru/_races/150409/150917_split.htm',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf'
    },
    {
        id: 'SPB_20150919_1',
        date: '2015-09-19',
        place: 'Краснофллотск, форт Красная Горка',
        name: 'Чемпионат и Первенство СПб по вело-О, спринт',
        start: 'SPB_CHAMP',
        type: 'VELO',
        reg: 'http://o-reg.spb.ru',
        res: 'https://o-site.spb.ru/_races/150919_velo/20150919_res.htm',
        split: 'https://o-site.spb.ru/_races/150919_velo/20150919_split.htm',
        o_site: '150919_velo',
        bulletin: 'https://o-site.spb.ru/_races/150919_velo/150919_info-2.pdf',
        map: 'krasna_gorka_velo_2022'
    },
    {
        id: 'SPB_20150919_3',
        date: '2015-09-19',
        place: 'Красная горка',
        name: 'BikeAdventure',
        type: ['ROGAINE', 'VELO'],
        link: 'https://vk.com/bikeadventure',
        res: [
            'https://www.bikeadventure.ru/arhiv/arhiv-2015-2.php',
            'https://www.bikeadventure.ru/upload/files/arhiv-2015-2/bal2015_r.htm'
        ],
        photo: [
            'https://vk.com/album-30311715_216614758',
            'https://www.bikeadventure.ru/photo-gallery/?PAGE_NAME=section&SECTION_ID=32'
        ],
        map: 'krasna_gorka_ba_2015',
        start: 'BA',
        maps: [
            'https://www.bikeadventure.ru/upload/files/arhiv-2015-2/bal-2015.png'
        ],
        split: 'https://www.bikeadventure.ru/upload/files/arhiv-2015-2/bal2015_s.htm',
        bulletin: 'https://www.bikeadventure.ru/upload/files/arhiv-2015-2/%D0%9F%D0%BE%D0%BB%D0%BE%D0%B6%D0%B5%D0%BD%D0%B8%D0%B5%20BikeAdventureLite%202015.docx',
    },
    {
        id: 'SPB_20150920_1',
        date: '2015-09-20',
        place: 'ур Воронцово (Симагино)',
        fmt: 'классическая 60-80 мин.',
        name: 'Классика Белых Ночей',
        res: 'https://o-site.spb.ru/_races/150920T/150920_res.htm',
        split: 'https://o-site.spb.ru/_races/150920T/150920_split.htm',
        owner: 'WN',
        o_site: '150920T',
        bulletin: 'https://o-site.spb.ru/_races/150920T/150920_info.pdf'
    },
    {
        id: 'SPB_20150920_2',
        date: '2015-09-20',
        place: 'Пухтолова гора',
        name: 'Чемпионат и Первенство СПб среди инвалидов по слуху',
        start: 'SPB_CHAMP',
        reg: 'http://o-reg.spb.ru/',
        res: ['https://o-site.spb.ru/_races/15091920_slep/150919_res.htm', 'https://o-site.spb.ru/_races/15091920_slep/150920_res.htm'],
        split: 'https://o-site.spb.ru/_races/15091920_slep/150920_split.htm',
        info: 'Проводятся личные соревнования в заданном направлении. 19 сентября 2015 г. - спринт (до 25 мин.) 20 сентября 2015 г. - классика (35 -60 мин.)',
        o_site: '15091920_slep',
        bulletin: 'https://o-site.spb.ru/_races/15091920_slep/150919_info3.htm',
        map: 'pukhtolova_gora_2009'
    },
    {
        id: 'SPB_20150922_1',
        date: '2015-09-22',
        place: 'Голубая Дача',
        name: 'Weekly Orient, 3 этап',
        start: 'WEEKLY_ORIENT',
        o_site: '150908',
        bulletin: 'http://white-o-nights.ru/wo-8leg/',
        split: 'http://white-o-nights.ru/wp-content/uploads/2015/08/Weekly-Orient-3-%D1%8D%D1%82%D0%B0%D0%BF-%D1%81.htm',
        map: 'orovo_2019'
    },
    {
        id: 'SPB_20150923_1',
        date: '2015-09-23',
        place: 'Выборгский р-н',
        name: 'Sprint Tour SPb 2015, 12 этап',
        start: 'SPRINT_TOUR',
        photo: 'https://vk.ru/album-92124592_220935768',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf',
        res: 'https://reg.o-time.ru/race/15034',
        map: 'ozerki_2013',
        maps: './original_maps/starts/other/ozerki_st_2015_09_23_omaps.webp'
    },
    {
        id: 'SPB_20150924_1',
        date: '2015-09-24',
        place: 'Токсово',
        name: 'Кузьмоловские старты, 11 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf',
        split: 'https://o-site.spb.ru/_races/150409/150924_res.htm'
    },
    {
        id: 'SPB_20150925_1',
        date: '2015-09-25',
        endDate: '2015-09-28',
        name: 'Старты в Зеркальном',
        place: 'Зеркальный',
        res: 'https://o-site.spb.ru/_races/150925-27/150926_res.htm',
        split: 'https://o-site.spb.ru/_races/150925-27/150926_split.htm',
        o_site: '150925-27',
        bulletin: 'https://o-site.spb.ru/_races/150925-27/ZERK_info1.pdf',
        map: 'zerkalny_2002'
    },
    {
        id: 'SPB_20150926_1',
        date: '2015-09-26',
        place: 'Лемболово',
        name: 'Золотые кольца (Свадебные)',
        reg: 'http://o-reg.spb.ru/',
        info: '41-е открытые ежегодные соревнования семейных пар по спортивному ориентированию',
        start: 'WEDDING',
        o_site: '150926_ZK',
        bulletin: 'https://o-site.spb.ru/_races/150926_ZK/150926_info.htm',
        split: ['https://o-site.spb.ru/_races/150926_ZK/150926_res.xls', 'https://o-site.spb.ru/_races/150926_ZK/150926_split.xls'],
        map: 'lembolovo_2024'
    },
    {
        id: 'SPB_20150926_2',
        date: '2015-09-26',
        name: 'Лемболовский Мемориал',
        place: 'Лемболово',
        o_site: '15092627lm',
        map: 'lembolovo_2024'
    },
    {
        id: 'SPB_20150926_3',
        date: '2015-09-26',
        place: 'Пальцево',
        name: 'Осенний марш-бросок',
        type: 'TOURISM',
        start: 'MB',
        map: 'paltsevo_mb_2015',
        maps: [
            'https://kandid.ru/maps15/omb_1.png',
            'https://kandid.ru/maps15/omb_2.png'
        ],
        res: 'https://kandid.ru/?p=5_2015a',
        split: 'https://kandid.ru/omb2015s.html',
        photo: [
            'https://kandid.ru/?p=4_26',
            'https://vk.com/album-29327859_219717743'
        ],
        bulletin: 'https://kandid.ru/oldrules/omb2015.pdf',
    },
    {
        id: 'SPB_20150927_1',
        date: '2015-09-27',
        place: 'Яппиля',
        name: 'Марафон на холмах Яппиля',
        res: 'https://o-site.spb.ru/_races/150927/150927_res.htm',
        split: 'https://o-site.spb.ru/_races/150927/150927_split.htm',
        o_site: '150927',
        o_gps: {
            'М': 703,
            'Ж': 704
        },
        bulletin: 'https://o-site.spb.ru/_races/150927/150927_info2.pdf'
    },
    {
        id: 'SPB_20150929_1',
        date: '2015-09-29',
        place: 'Голубая Дача',
        name: 'Weekly Orient, 4 этап',
        start: 'WEEKLY_ORIENT',
        o_site: '150908',
        bulletin: 'http://white-o-nights.ru/wo-8leg/',
        split: 'http://white-o-nights.ru/wp-content/uploads/2015/09/Weekly_orient_4_leg_split.htm',
        map: 'orovo_2019'
    },
    {
        id: 'SPB_20150930_1',
        date: '2015-09-30',
        place: 'ГБОУ CОШ №149, ул Черкасова, 4-2',
        name: 'Спортивное ориентирование - в школу, Калининский р-н',
        res: ['https://o-site.spb.ru/_races/150930/150930_res_lab.htm', 'https://o-site.spb.ru/_races/150930/150930_res.htm'],
        split: 'https://o-site.spb.ru/_races/150930/150930_split.htm',
        photo: 'https://o-site.spb.ru/_races/150930/150930_res_foto.htm',
        info: 'Проект Федерации Спортивного Ориентирования Санкт-Петербурга, направленный на популяризацию спортивного ориентирования среди школьников. Проходит при поддержке: Комитета по молодежной политике и взаимодействию с общественными организациями Санкт-Петербурга и ОАО "Фацер"',
        o_site: '150930',
        map: 'school_149_2022',
        start: 'SCHOOL'
    },
    {
        id: 'SPB_20151001_1',
        date: '2015-10-01',
        place: 'Юкки',
        name: 'Кузьмоловские старты, 12 этап',
        start: 'KUZMOLOVSKY_STARTS',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf',
        split: 'https://o-site.spb.ru/_races/150409/151001_res.htm'
    },
/*
    {
        id: 'SPB_20151002_1',
        date: '2015-10-02',
        name: 'тест1',
        place: 'тест',
        coord: [59.875996, 29.873159],
        reg: 'https://orgeo.ru/event/2279'
    },
*/
    {
        id: 'SPB_20151003_1',
        date: '2015-10-03',
        place: 'Стеклянный (Васкелово)',
        name: 'Чемпионат и Первенство СПб, эстафета',
        start: 'SPB_CHAMP',
        o_reg: 530,
        res: [
            'https://o-site.spb.ru/_races/151003/151003_res.htm',
            'https://o-site.spb.ru/_races/151003/151003perv.pdf',
            'https://o-site.spb.ru/_races/151003/151003chemp.pdf'
        ],
        split: 'https://o-site.spb.ru/_races/151003/151003_split.htm',
        o_site: '151003',
        bulletin: 'https://o-site.spb.ru/_races/151003/151003_info3.pdf',
        reskeep: 233
    },
    {
        id: 'SPB_20151004_1',
        date: '2015-10-04',
        place: 'Петровское/Петяярви',
        name: 'Чемпионат и Первенство СПб, средняя дистанция',
        start: 'SPB_CHAMP',
        res: ['https://o-site.spb.ru/_races/151004/151004_res_champ.pdf', 'https://o-site.spb.ru/_races/151004/151004_res_perv.pdf'],
        split: 'https://o-site.spb.ru/_races/151004/151004_split.htm',
        o_site: '151004',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#219',
        bulletin: 'https://o-site.spb.ru/_races/151004/151004_info2.pdf',
        reskeep: 224
    },
    {
        id: 'SPB_20151007_1',
        date: '2015-10-07',
        place: 'шк №482, ул. Федора Абрамова, 6',
        name: 'Спортивное ориентирование - в школу, Выборгский р-н',
        res: [
            'https://o-site.spb.ru/_races/151007/151007_res_foto.htm',
            'https://o-site.spb.ru/_races/151007/151007_res.htm',
            'https://o-site.spb.ru/_races/151007/151007_res_lab.htm'
        ],
        split: 'https://o-site.spb.ru/_races/151007/151007_split.htm',
        photo: 'https://o-site.spb.ru/_races/151007/151007_res_foto.htm',
        info: 'Проект Федерации Спортивного Ориентирования Санкт-Петербурга, направленный на популяризацию спортивного ориентирования среди школьников. Проходит при поддержке: Комитета по молодежной политике и взаимодействию с общественными организациями Санкт-Петербурга и ОАО "Фацер"',
        o_site: '151007',
        map: 'school_482_2021',
        start: 'SCHOOL'
    },
    {
        id: 'SPB_20151008_1',
        date: '2015-10-08',
        place: 'Кавголово',
        name: 'Кузьмоловские старты, 13 этап',
        start: 'KUZMOLOVSKY_STARTS',
        res: 'https://o-site.spb.ru/_races/150409/151008_split.htm',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf'
    },
    {
        id: 'SPB_20151010_1',
        date: '2015-10-10',
        // endDate: '2015-10-11',
        place: 'Яппиля',
        name: 'Мемориал Анатолия Окинчица',
        res: 'http://www.touristclub.ru/files/Results2015.htm',
        split: 'http://www.touristclub.ru/files/SPLITS2015.htm',
        info: '44-е НОЧНЫЕ СОРЕВНОВАНИЯ ПО СПОРТИВНОМУ ОРИЕНТИРОВАНИЮ ТУРИСТОВ САНКТ-ПЕТЕРБУРГА И ЛЕНИНГРАДСКОЙ ОБЛАСТИ ПАМЯТИ АНАТОЛИЯ ОКИНЧИЦА',
        start: 'OKINCHITSA',
        o_site: '15101011'
    },
    {
        id: 'SPB_20151010_2',
        date: '2015-10-10',
        place: 'Покровский о-в',
        name: 'Sprint Tour SPb 2015, 13 этап',
        start: 'SPRINT_TOUR',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf',
        res: 'https://reg.o-time.ru/race/15035',
        map: 'pokrovsky_island_2014'
    },
    {
        id: 'SPB_20151014_1',
        date: '2015-10-14',
        name: 'Старт памяти одноклубника Коли Иванова',
        place: 'Осиновая роща',
        res: 'https://o-site.spb.ru/_races/151014_PPKI/151014_rezPPK.htm',
        split: 'https://o-site.spb.ru/_races/151014_PPKI/151014_splitPPK.htm',
        o_site: '151014_PPKI',
        bulletin: 'https://o-site.spb.ru/_races/151014_PPKI/151014_infoSPK.html',
        map: 'osinovaja_roscha_2013'
    },
    {
        id: 'SPB_20151015_1',
        date: '2015-10-15',
        place: 'Токсово',
        name: 'Кузьмоловские старты, 14 этап',
        start: 'KUZMOLOVSKY_STARTS',
        res: 'https://o-site.spb.ru/_races/150409/151015_split.htm',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf'
    },
    {
        id: 'SPB_20151017_1',
        date: '2015-10-17',
        name: 'Золотая осень',
        place: 'Гвардейское',
        res: 'https://o-site.spb.ru/_races/151017/151017_ZO_res.htm',
        split: 'https://o-site.spb.ru/_races/151017/151017_ZO_split.htm',
        owner: 'VYBORG',
        o_site: '151017',
        bulletin: 'https://o-site.spb.ru/_races/151017/151017_info2.pdf',
        map: 'gvardeyskoe_2004'
    },
    {
        id: 'SPB_20151017_2',
        date: '2015-10-17',
        place: 'Зеленогорск, Чёрные озёра',
        name: 'Ч-т СПб среди ВУЗов - Петербургская осень',
        start: 'SPB_AUTUMN',
        reg: 'http://o-reg.spb.ru/',
        res: [
            'https://o-site.spb.ru/_races/151017_Az/151017_res_st.xls',
            'https://o-site.spb.ru/_races/151017_Az/151017_res.htm',
            'https://o-site.spb.ru/_races/151017_Az/151017_res_st.htm'
        ],
        split: ['https://o-site.spb.ru/_races/151017_Az/151017_split.htm', 'https://o-site.spb.ru/_races/151017_Az/151017_split_st.htm'],
        o_site: '151017_Az'
    },
    {
        id: 'SPB_20151017_3',
        date: '2015-10-17',
        place: 'Лемболово-Орехово',
        name: 'Рогейн',
        type: 'ROGAINE',
        fmt: '8, 6',
        link: 'http://www.multsport.ru/'
    },
    {
        id: 'SPB_20151017_4',
        date: '2015-10-17',
        place: 'Петроградский р-н',
        name: 'Sprint Tour SPb 2015, 14 этап',
        start: 'SPRINT_TOUR',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf',
        res: 'https://reg.o-time.ru/race/15036'
    },
    {
        id: 'SPB_20151018_1',
        date: '2015-10-18',
        place: 'Песочный',
        name: 'Открытое пер-во СДЮСШОР Курортного района, посв.памяти З.В.Пятаковой',
        res: 'https://o-site.spb.ru/_races/151018/151018_res.htm',
        split: 'https://o-site.spb.ru/_races/151018/151018_split.htm',
        fmt: 'выбор 25 мин. с первым заданным КП.',
        o_site: '151018',
        map: 'pesochnaya_2005'
    },
    {
        id: 'SPB_20151018_2',
        date: '2015-10-18',
        name: 'Соревнования памяти Димы Лисового',
        res: 'https://o-site.spb.ru/_races/151018_S/151018_res.htm',
        split: 'https://o-site.spb.ru/_races/151018_S/151018_split.htm',
        o_site: '151018_S'
    },
    {
        id: 'SPB_20151018_3',
        date: '2015-10-18',
        name: 'Яркий Кубок 2015',
        place: 'Первомайское',
        o_site: '2015CupYM',
        split: 'http://www.o-site.spb.ru/_races/2015CupYM/151018_split.htm',
        start: 'YM_CUP',
        map: 'pervomayskoe_2021'
    },
    {
        id: 'SPB_20151021_1',
        date: '2015-10-21',
        place: 'шк №141, ул Коммуны 32-4',
        name: 'Спортивное ориентирование - в школу, Красногвардейский р-н',
        res: ['https://o-site.spb.ru/_races/151021/151021_res_lab.htm', 'https://o-site.spb.ru/_races/151021/151021_res.htm'],
        split: 'https://o-site.spb.ru/_races/151021/151021_split.htm',
        photo: 'https://o-site.spb.ru/_races/151021/151021_res_foto.xls',
        info: 'Проект Федерации Спортивного Ориентирования Санкт-Петербурга, направленный на популяризацию спортивного ориентирования среди школьников. Проходит при поддержке: Комитета по молодежной политике и взаимодействию с общественными организациями Санкт-Петербурга и ОАО "Фацер"',
        o_site: '151021',
        map: 'school_141_2015',
        start: 'SCHOOL'
    },
    {
        id: 'SPB_20151022_1',
        date: '2015-10-22',
        place: 'Токсово',
        name: 'Кузьмоловские старты, 15 этап',
        start: 'KUZMOLOVSKY_STARTS',
        res: 'https://o-site.spb.ru/_races/150409/151022_split.htm',
        split: 'https://o-site.spb.ru/_races/150409/151022_res.htm',
        o_site: '150409',
        bulletin: 'https://o-site.spb.ru/_races/150409/151022_info.pdf'
    },
    {
        id: 'SPB_20151024_1',
        date: '2015-10-24',
        endDate: '2015-10-25',
        place: 'Выборг',
        name: 'Осенние скалы',
        res: 'https://o-site.spb.ru/_races/15102425/15102425_res_official_no_stamp.zip',
        split: ['https://o-site.spb.ru/_races/15102425/151024_split.htm', 'https://o-site.spb.ru/_races/15102425/151025_split.htm'],
        video: 'https://www.youtube.com/watch?v=gugzOn5M-08',
        o_site: '15102425',
        bulletin: 'https://o-site.spb.ru/_races/15102425/15102425_info.pdf'
    },
    {
        id: 'SPB_20151027_1',
        date: '2015-10-27',
        place: 'Сярьги',
        name: 'Weekly Orient, 5 этап',
        start: 'WEEKLY_ORIENT',
        o_site: '150908',
        bulletin: 'http://white-o-nights.ru/wo-8leg/',
        split: 'http://white-o-nights.ru/wp-content/uploads/2015/09/Weekly_Orient_5_leg_split.htm',
        map: 'toksovo_okhta_park_2008'
    },
/*
    {
        id: 'SPB_20151028_1',
        date: '2015-10-28',
        name: 'Тест Эстафета',
        place: 'тест',
        coord: [59.875996, 29.873159],
        reg: 'https://orgeo.ru/event/2287'
    },
*/
    {
        id: 'SPB_20151101_1',
        date: '2015-11-01',
        place: 'Токсово, база СКА',
        name: 'Кубок Всеволожского района по рогейну, 3 этап',
        type: 'ROGAINE',
        res: ['https://o-site.spb.ru/_races/150510/151101_res.htm', 'https://o-site.spb.ru/_races/150510/2015VR_rating3.pdf'],
        split: 'https://o-site.spb.ru/_races/150510/151101_split.htm',
        o_site: '150510'
    },
    {
        id: 'SPB_20151104_1',
        date: '2015-11-04',
        place: 'Орехово',
        name: 'Осенний марафон',
        reg: 'http://o-reg.spb.ru/',
        res: 'https://o-site.spb.ru/_races/151104_OM/151104_res.htm',
        split: 'https://o-site.spb.ru/_races/151104_OM/151104_split.htm',
        info: 'Традиционные праздничные ноябрьские соревнования на удлинённой дистанции',
        o_site: '151104_OM',
        bulletin: 'https://o-site.spb.ru/_races/151104_OM/151104_info.htm',
        start: 'AUTUMN_MARATHON'
    },
    {
        id: 'SPB_20151107_1',
        date: '2015-11-07',
        place: 'Голубая Дача',
        name: 'Кубок Белых Ночей 2015/16, 1 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/151107wn/151107_res.htm',
        split: 'http://o-site.spb.ru/_races/151107wn/151107_split.htm',
        o_site: '151107wn',
        map: 'orovo_2019'
    },
    {
        id: 'SPB_20151107_2',
        date: '2015-11-07',
        name: 'Ночной Рогейн',
        place: 'Яппиля',
        type: 'ROGAINE',
        res: 'https://o-site.spb.ru/_races/151107/151107_res.htm',
        o_site: '151107',
        bulletin: 'https://o-site.spb.ru/_races/151107/151212_info.pdf'
    },
    {
        id: 'SPB_20151108_1',
        date: '2015-11-08',
        name: 'Открытый старт в Орехово',
        place: 'Орехово',
        fmt: '2-9 км',
        reg: 'http://o-reg.spb.ru/',
        o_site: '151108',
        bulletin: 'https://o-site.spb.ru/_races/151108/151108_info.pdf',
        split: ['https://o-site.spb.ru/_races/151108/151108_res.htm', 'https://o-site.spb.ru/_races/151108/151108_split.htm']
    },
    {
        id: 'SPB_20151114_1',
        date: '2015-11-14',
        name: 'Горный кросс-49, финал',
        place: 'Зеленогорск',
        map: 'zelenogorsk_gk_2009',
        type: 'ROGAINE',
        res: ['https://o-site.spb.ru/_races/151114R/151114R_res.pdf', 'https://o-site.spb.ru/_races/151114R/151114R_res.zip'],
        split: 'https://o-site.spb.ru/_races/151114R/151114R_split.htm',
        fmt: '7(6), 3',
        link: 'http://gornycross.narod.ru',
        start: 'GORNY_CROSS',
        o_site: '151114R',
        bulletin: 'https://o-site.spb.ru/_races/151114R/151114R_info.pdf'
    },
    {
        id: 'SPB_20151114_2',
        date: '2015-11-14',
        place: '103-я высота',
        name: 'Кубок Белых Ночей 2015/16, 2 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/151107wn/151114_res.htm',
        split: 'http://o-site.spb.ru/_races/151107wn/151114_split.htm',
        o_site: '151107wn'
    },
    {
        id: 'SPB_20151115_1',
        date: '2015-11-15',
        place: 'Токсово',
        name: 'Маркир-110%',
        res: 'https://o-site.spb.ru/_races/151115/151115_rezshtr.htm',
        start: 'MARKIR_110',
        o_site: '151115',
        bulletin: 'https://o-site.spb.ru/_races/151115/151115_info.pdf',
        maps: [
            'https://o-site.spb.ru/_races/151115/151115_map.jpg'
        ]
    },
    {
        id: 'SPB_20151118_1',
        date: '2015-11-18',
        place: 'ДТДиМ Колпинского р-на',
        name: ' П-во Колпинского р-на по ориентированию в закрытых помещениях',
        type: 'INDOOR',
        video: 'https://www.youtube.com/watch?v=-bbjjfDE_t0'
    },
    {
        id: 'SPB_20151118_2',
        date: '2015-11-18',
        place: 'Калининский р-н',
        name: 'Sprint Tour SPb 2015, 15 этап',
        start: 'SPRINT_TOUR',
        o_site: '150408',
        bulletin: 'https://o-site.spb.ru/_races/150408/151118_info.pdf',
        res: 'https://reg.o-time.ru/race/15037'
    },
    {
        id: 'SPB_20151121_1',
        date: '2015-11-21',
        place: 'Эколого-биологический центр, Крестовский пр, 19',
        name: 'Вечер встречи ориентировщиков',
        info: 'Традиционный вечер встречи по итогам летнего сезона 2015. Организатор: Федерация спортивного ориентирования Санкт-Петербурга Проходит при поддержке: Санкт-Петербургского городского Дворца творчества юных Сети магазинов «Спортивная Линия» Экипировочного центра «ОХТА» Экипировочного центра «Mass Sport» В программе: Награждение (дипломами) за летний Чемпионат и Первенство СПб 2015, Награждение по итогам летнего Кубка СПб и ЛО в личном и клубном зачётах. Список призёров в личном зачёте Кубка. Место проведения: Эколого-биологический центр на Крестовском острове, Крестовский пр. 19 Начало вечера: в 17:00 Все пришедшие на вечер участники награждения и гости смогут принять участие в лотерее, в которой будут разыграны призы от спонсоров. Внимание! С собой необходимо иметь сменную обувь или бахилы!',
        o_site: '151121'
    },
    {
        id: 'SPB_20151121_2',
        date: '2015-11-21',
        place: 'Токсово, парк Зубровник',
        name: 'Открытое Первенство поселка Кузьмоловский',
        reg: 'http://o-reg.spb.ru/',
        fmt: 'свободный старт',
        owner: 'SFSO_LO',
        o_site: '151121_K',
        bulletin: 'https://o-site.spb.ru/_races/151121_K/151121_info.pdf',
        split: ['https://o-site.spb.ru/_races/151121_K/151121_res.pdf', 'https://o-site.spb.ru/_races/151121_K/151121_split.htm']
    },
    {
        id: 'SPB_20151122_1',
        date: '2015-11-22',
        place: 'Сосновая поляна',
        fmt: 'спринт до 25 мин', // !
        coord: [59.730087, 30.397814],
        name: 'Кубок Санкт-Петербурга «СНЕЖНАЯ ТРОПА 2015/2016», 1 этап',
        start: 'SNOW_WAY',
        res: ['https://o-site.spb.ru/_races/151122_ST/151122_res.htm', 'https://o-site.spb.ru/_races/151122_ST/151122_itogrez.pdf'],
        split: 'https://o-site.spb.ru/_races/151122_ST/151122_split.htm',
        bulletin: 'https://o-site.spb.ru/_races/151122_ST/151122_info4.htm',
        o_site: '151122_ST',
        orgeo: 2327,
        orgeo_live: true,
        o_gps: 780
    },
    {
        id: 'SPB_20151128_1',
        date: '2015-11-28',
        place: 'ГБОУ СОШ №188, ул Стасовой, 4',
        name: 'День Матери',
        res: ['https://o-site.spb.ru/_races/151128/151128_res_.htm', 'https://o-site.spb.ru/_races/151128/151128_res.pdf'],
        split: 'https://o-site.spb.ru/_races/151128/151128_split_.htm',
        info: 'Участники: 1. МЖ 10 – «мальчики/девочки 2005 г.р. и младше»; 2. МЖ 12 –«мальчики/ девочки 2003-2004 г.р.; 3. МЖ 14 – «юноши/девушки 2001-2002 г.р.»; 4. МЖ 16 – «юноши/девушки 1999-2000 г.р.» 5. МЖ Взрослые – «родители» 6. Семейный зачёт (семейные старты)',
        o_site: '151128',
        bulletin: 'https://o-site.spb.ru/_races/151128/151128_info3.pdf',
        map: 'school_188_2016'
    },
    {
        id: 'SPB_20151128_2',
        date: '2015-11-28',
        endDate: '2015-11-29',
        name: 'Всероссийский судейский семинар',
        o_site: '15112829',
        bulletin: 'https://o-site.spb.ru/_races/15112829/151128info2.pdf'
    },
    {
        id: 'SPB_20151128_3',
        date: '2015-11-28',
        place: 'Ильичёво',
        name: 'Кубок Белых Ночей 2015/16, 3 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/151107wn/151128_res.htm',
        split: 'http://o-site.spb.ru/_races/151107wn/151128_split.htm',
        o_site: '151107wn',
        map: 'ilychevo_2016'
    },
/*
    {
        id: 'SPB_20151201_1',
        date: '2015-12-01',
        name: 'Первенство Бани',
        place: 'тест',
        coord: [59.875996, 29.873159],
        reg: 'https://orgeo.ru/event/2356'
    },
*/
    {
        id: 'SPB_20151205_1',
        date: '2015-12-05',
        place: 'Сосновка',
        name: 'Ориентир НатАлка',
        res: 'https://o-site.spb.ru/_races/151205/151205_res.htm',
        split: 'https://o-site.spb.ru/_races/151205/151205_split.htm',
        info: 'Серия тренировочных стартов, проводимых КСО "Азимут".',
        o_site: '151205',
        bulletin: 'https://o-site.spb.ru/_races/151205/151205_info.htm',
        map: 'sosnovka_2014',
        start: 'NATALKA',
        o_gps: 803,
        maps: [
            'https://o-site.spb.ru/_races/151205/151205_dist_.All.jpg'
        ]
    },
    {
        id: 'SPB_20151206_1',
        date: '2015-12-06',
        place: 'Петродворец',
        coord: [59.730087, 30.397814],
        name: 'Кубок Санкт-Петербурга «СНЕЖНАЯ ТРОПА 2015/2016», 2 этап',
        start: 'SNOW_WAY',
        o_reg: 546,
        res: ['https://o-site.spb.ru/_races/151206_ST/151206_res.htm', 'https://o-site.spb.ru/_races/151206_ST/151206_itogrez.pdf'],
        split: 'https://o-site.spb.ru/_races/151206_ST/151206_split.htm',
        bulletin: 'https://o-site.spb.ru/_races/151206_ST/151206_info3.pdf',
        video: ['http://www.northernwind.spb.ru/online/video/','https://www.youtube.com/watch?v=bdkxYzB_1qI','https://www.youtube.com/watch?v=jA06apPgSf8'],
        o_site: '151206_ST',
        o_gps: 797
    },
    {
        id: 'SPB_20151212_1',
        date: '2015-12-12',
        name: 'Ночной Рогейн TrailAdventure',
        place: 'Каннельярви',
        type: 'ROGAINE',
        res: 'https://o-site.spb.ru/_races/151107/TANR12122015r.htm',
        split: 'https://o-site.spb.ru/_races/151107/TANR12122015s.htm',
        o_site: '151107',
        bulletin: 'https://o-site.spb.ru/_races/151107/151212_info.pdf'
    },
    {
        id: 'SPB_20151212_2',
        date: '2015-12-12',
        place: 'Матокса',
        name: 'Кубок Белых Ночей 2015/16, 4 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/151107wn/151212_res.htm',
        split: 'http://o-site.spb.ru/_races/151107wn/151212_split.htm',
        o_site: '151107wn',
        map: 'garbolovo_sirkkajarvi'
    },
    {
        id: 'SPB_20151213_1',
        date: '2015-12-13',
        place: 'Колтуши',
        fmt: 'классика',
        name: 'Всеволожская тропа 2015, 5 этап',
        start: 'VSEVOLOZHSK_WAY',
        reg: 'http://o-reg.spb.ru/',
        res: 'https://o-site.spb.ru/_races/150223_VT/151213_res.htm',
        split: 'https://o-site.spb.ru/_races/150223_VT/151213_split.htm',
        bulletin: 'https://o-site.spb.ru/_races/150223_VT/151213_info.pdf',
        info: '5 этап многоэтапных соревнований Всеволожского района по спортивному ориентированию',
        o_site: '150223_VT',
        o_gps: 811,
        map: 'koltushi_2009',
        maps: './original_maps/starts/other/koltushi_2015_12_13_omaps.webp'
    },
    {
        id: 'SPB_20151213_2',
        date: '2015-12-13',
        place: 'Петяярви',
        name: 'Рогейн-44',
        type: 'ROGAINE',
        o_reg: 550,
        res: 'https://o-site.spb.ru/_races/151213/151213_res.htm',
        split: 'https://o-site.spb.ru/_races/151213/151213_split.htm',
        info: 'Тренировочный старт в формате спринт-рогейна',
        o_site: '151213'
    },
    {
        id: 'SPB_20151219_1',
        date: '2015-12-19',
        place: 'Лехтуси',
        name: 'Кубок Белых Ночей 2015/16, 5 этап',
        start: 'KBN',
        res: 'http://o-site.spb.ru/_races/151107wn/151219_res.htm',
        split: 'http://o-site.spb.ru/_races/151107wn/151219_split.htm',
        o_site: '151107wn',
        map: 'lehtusi_valkijarvi_2016'
    },
    {
        id: 'SPB_20151220_1',
        date: '2015-12-20',
        place: 'Пискаревский парк',
        coord: [59.730087, 30.397814],
        name: 'Кубок СПб, Снежная Тропа 2015/2016, 3 этап, Финал 2015 года',
        start: 'SNOW_WAY',
        res: [
            'https://orgeo.ru/online/2327?s=3',
            'https://o-site.spb.ru/_races/151220_ST/20151220_itogres.pdf',
            'https://o-site.spb.ru/_races/151220_ST/151220_res.htm'
        ],
        split: 'https://o-site.spb.ru/_races/151220_ST/151220_split.htm',
        bulletin: 'https://o-site.spb.ru/_races/151220_ST/151220_info_3.pdf',
        info: 'Вид программы: Ориентирование по выбору с обязательным первым КП.',
        video: 'http://www.northernwind.spb.ru/online/video/',
        o_site: '151220_ST',
        orgeo: 2327,
        orgeo_live: true,
        map: 'piskarevsky_2012',
        o_gps: 815
    },
    {
        id: 'SPB_20151220_2',
        date: '2015-12-20',
        place: 'Всеволожск, Румболовский парк',
        name: 'Приз Деда Мороза',
        reg: 'http://o-reg.spb.ru/',
        res: 'https://o-site.spb.ru/_races/151220_PDM/151220_res.htm',
        split: 'https://o-site.spb.ru/_races/151220_PDM/151220_split.htm',
        photo: 'https://o-site.spb.ru/_races/151220_PDM/151220_priz_foto.JPG',
        o_site: '151220_PDM',
        map: 'vsevolozhsk_rumbolovo_2014'
    }
];
