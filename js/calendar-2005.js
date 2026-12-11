let events2005 = [
    {
        id: 'SPB_20050104_1',
        date: '2005-01-04', // !
        place: 'Лемболово',
        name: 'Горный кросс-1',
        type: 'SKI',
        fmt: 'заданное направление: 5 и 10 км вдоль лыжных трасс, длинная дистанция без подготовленной лыжни (группа А — 20 км, 16 КП)',
        info: 'Соревнования по лыжному ориентированию КСО «Азимут» на базе ЛМЗ, первый старт серии «Горный кросс».',
        res: ['http://gornycross.narod.ru/protocol-GC-1.html','https://o-site.spb.ru/_races/050104/gorny_cross_res.htm'],
        bulletin: 'https://o-site.spb.ru/_races/050104/gorny_cross.htm',
        o_site: '050104',
        start: 'GORNY_CROSS',
        owner: ['GORNY_CROSS','AZIMUT']
    },
    {
        id: 'SPB_20050108_1',
        date: '2005-01-08',
        endDate: '2005-01-09',
        place: 'Ильичёво',
        name: 'Рождественские Старты',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/050109/results.zip',
        split: 'https://o-site.spb.ru/_races/050109/results.zip',
        fmt: 'заданное направление',
        owner: 'NW',
        o_site: '050109'
    },
    {
        id: 'SPB_20050122_1',
        date: '2005-01-22',
        endDate: '2005-01-23',
        place: 'Семиозерье',
        name: 'Кросс-марафон',
        map: 'polyany_2005'
    },
    {
        id: 'SPB_20050123_1',
        date: '2005-01-23',
        place: 'Шуваловский парк',
        name: 'Снежная Тропа, 3 этап',
        start: 'SNOW_WAY',
        res: 'https://o-site.spb.ru/_races/050123/tropa_3et_res.zip',
        o_site: '050123',
        map: 'shuvalovsky_1999'
    },
    {
        id: 'SPB_20050130_1',
        date: '2005-01-30',
        place: 'Кузьмолово',
        name: 'Кубок СПб. Маркир',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/050130/spb_cup.zip',
        fmt: 'маркир',
        o_site: '050130'
    },
    {
        id: 'SPB_20050205_1',
        date: '2005-02-05',
        endDate: '2005-02-06',
        place: 'Карельский перешеек',
        fmt: '10км, 50км, 100км',
        name: 'WINTER EXTREME 2005. 2d Edition',
        type: 'MULTI',
        o_site: '050206_WE'
    },
    {
        id: 'SPB_20050206_1',
        date: '2005-02-06',
        place: 'парк Зверинец, Гатчина',
        name: 'Снежная Тропа, 4 этап',
        start: 'SNOW_WAY',
        res: 'https://o-site.spb.ru/_races/050206_tr/tropa_4et_res.htm',
        o_site: '050206_tr',
        map: 'gatchina_zverinets_2005'
    },
    {
        id: 'SPB_20050223_1',
        date: '2005-02-23',
        place: 'Кузьмолово',
        name: 'Пер-во клуба Гольфстрим. Выбор',
        type: 'SKI',
        fmt: 'выбор',
        owner: 'GOLFSTREAM',
        o_site: '050223'
    },
    {
        id: 'SPB_20050227_1',
        date: '2005-02-27',
        name: 'Зимний Чемпионат СПб, эстафеты',
        start: 'SPB_CHAMP',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/050227/relay.htm',
        o_site: '050227'
    },
    {
        id: 'SPB_20050306_1',
        date: '2005-03-06',
        place: 'Кузьмолово',
        name: 'Чемпионат СПб, маркир + Первенство КНО',
        start: 'SPB_CHAMP',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/050306/050306.htm',
        fmt: 'маркир',
        o_site: '050306'
    },
    {
        id: 'SPB_20050307_1',
        date: '2005-03-07',
        place: 'Всеволожск, Румболовский парк',
        name: 'Кубок Яркого Мира, 1 этап',
        res: 'https://o-site.spb.ru/_races/050307/1e-predv.htm',
        fmt: 'выбор с раздельного старта',
        start: 'YM_CUP',
        o_site: '050307',
        map: 'vsevolozhsk_rumbolovo_2001',
        maps: './original_maps/starts/other/vsevolozhsk_rumbolovo_2005_03_07_omaps.webp'
    },
    {
        id: 'SPB_20050308_1',
        date: '2005-03-08',
        place: 'Кузьмолово',
        name: 'Пер-во клуба Гольфстрим. Заданка',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/050308/050308.htm',
        fmt: 'заданное направление',
        owner: 'GOLFSTREAM',
        o_site: '050308'
    },
    {
        id: 'SPB_20050308_2',
        date: '2005-03-08',
        place: 'Кузьмолово',
        name: 'Зимнее пер-во ВУЗов',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/050308_VUZ/VUZ_results.htm',
        fmt: 'заданное направление',
        o_site: '050308_VUZ'
    },
    {
        id: 'SPB_20050320_1',
        date: '2005-03-20',
        place: 'Зеленогорск',
        fmt: '5 - 25 км',
        map: 'zelenogorsk_gk_2009',
        name: 'Горный кросс-2',
        type: 'SKI',
        info: 'Соревнования по лыжному ориентированию: группа А — 25 км, 21 КП, около 40 участников.',
        res: 'https://o-site.spb.ru/_races/050320_GK/GK-2_results.htm',
        start: 'GORNY_CROSS',
        o_site: '050320_GK'
    },
    {
        id: 'SPB_20050320_2',
        date: '2005-03-20',
        place: 'Кузьмолово',
        name: 'Чемпионат СПБ, классика',
        start: 'SPB_CHAMP',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/050320/20_03_2005.htm',
        o_site: '050320'
    },
    {
        id: 'SPB_20050409_1',
        date: '2005-04-09',
        endDate: '2005-04-10',
        place: 'Сосновый Бор',
        name: 'Сосновоборские дюны',
        start: 'SOSNOVOBORSKY_DUNY',
        res: 'https://o-site.spb.ru/_races/050410/sosnbor_res.zip',
        o_site: '050410',
        map: 'sosnovij_bor_2004',
        maps: './original_maps/starts/other/sosnovy_bor_2005_04_09_omaps.webp'
    },
    {
        id: 'SPB_20050417_1',
        date: '2005-04-17',
        place: 'Голубая Дача',
        name: 'Открытие летнего сезона',
        res: 'https://o-site.spb.ru/_races/050417/050417.zip',
        o_site: '050417',
        map: 'golubaya_dacha_2005'
    },
    {
        id: 'SPB_20050423_1',
        date: '2005-04-23',
        place: 'Удельный парк',
        name: 'Открытие сезона МТБ-О',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/050423/velootkr2005.htm',
        o_site: '050423',
        map: 'udelny_2004'
    },
    {
        id: 'SPB_20050423_2',
        date: '2005-04-23',
        place: 'Кузьмолово',
        name: 'Эстафеты 2х2, 1 этап',
        res: 'https://o-site.spb.ru/_races/050507/2x2_res.zip',
        fmt: 'эстафеты',
        o_site: '050507',
        start: '2x2'
    },
    {
        id: 'SPB_20050424_1',
        date: '2005-04-24',
        place: 'Кузьмолово',
        name: 'Кубок Яркого Мира, 2 этап',
        res: 'https://o-site.spb.ru/_races/050424/YM_et2res.zip',
        split: 'https://o-site.spb.ru/_races/050424/YM_et2res.zip',
        start: 'YM_CUP',
        o_site: '050424',
        maps: './original_maps/starts/other/kuzmolovo_kym_2005_04_05_omaps.webp'
    },
    {
        id: 'SPB_20050430_1',
        date: '2005-04-30',
        place: 'Полежаевский парк',
        name: 'МТБ-О Парк Тур, 1 этап',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/050430_MTB/FINISHvelo30_04_05.htm',
        o_site: '050430_MTB',
        map: 'polezhaevsky_2001'
    },
    {
        id: 'SPB_20050430_2',
        date: '2005-04-30',
        endDate: '2005-05-02',
        place: 'Кириши',
        name: 'на призы КиришиНефтеОргСинтез',
        res: 'https://o-site.spb.ru/_races/050430/kirishi_res.zip',
        o_site: '050430'
    },
    {
        id: 'SPB_20050430_3',
        date: '2005-04-30',
        place: 'Кузьмолово',
        name: 'Эстафеты 2х2, 2 этап',
        res: 'https://o-site.spb.ru/_races/050507/2x2_res.zip',
        fmt: 'эстафеты',
        o_site: '050507',
        start: '2x2'
    },
    {
        id: 'SPB_20050501_1',
        date: '2005-05-01',
        endDate: '2005-05-02',
        place: 'Петяярви',
        name: 'Кубок Яркого Мира, 3-4-й этапы',
        res: 'https://o-site.spb.ru/_races/050501/34YMres.zip',
        split: 'https://o-site.spb.ru/_races/050501/34YMres.zip',
        start: 'YM_CUP',
        o_site: '050501'
    },
    {
        id: 'SPB_20050507_1',
        date: '2005-05-07',
        place: 'Кузьмолово',
        name: 'Эстафеты 2х2, 3 этап',
        res: 'https://o-site.spb.ru/_races/050507/2x2_res.zip',
        fmt: 'эстафеты',
        o_site: '050507',
        map: '2x2_2005_05_07',
        start: '2x2'
    },
    {
        id: 'SPB_20050508_1',
        date: '2005-05-08',
        place: 'Пухтола гора',
        name: 'Первенство КО, день1',
        res: 'https://o-site.spb.ru/_races/050508/KO_080505_res.zip',
        o_site: '050508',
        map: 'pukhtolova_gora_2009'
    },
    {
        id: 'SPB_20050509_1',
        date: '2005-05-09',
        place: 'Шуваловский парк',
        name: 'МТБ-О Парк Тур, 2 этап',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/050509/pt2.htm',
        o_site: '050509',
        map: 'shuvalovsky_park_velo_2021'
    },
    {
        id: 'SPB_20050510_1',
        date: '2005-05-10',
        place: 'Кузьмолово',
        name: 'Эстафеты 2х2, финал',
        res: 'https://o-site.spb.ru/_races/050507/2x2_res.zip',
        info: '<a href="./docs/2x2/2005_kuzmolovo_2x2_itogi_omaps.pdf">Итоги и результаты</a> всего цикла, <a href="./docs/2x2/2005_kuzmolovo_2x2_photos_omaps.pdf">буклет</a>.',
        fmt: 'эстафеты',
        o_site: '050507',
        map: '2x2_2005_05_10',
        start: '2x2'
    },
    {
        id: 'SPB_20050515_1',
        date: '2005-05-15',
        place: 'Орехово',
        name: 'Кубок СПб',
        res: 'https://o-site.spb.ru/_races/050515/050515_res.zip',
        o_site: '050515',
        map: 'orekhovo_rakitinskoe_2004'
    },
    {
        id: 'SPB_20050515_2',
        date: '2005-05-15',
        place: 'Зеленогорск',
        name: 'Кубок СПб по МТБ-О',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/050515_MTB/MTBOSPbClCup.htm',
        o_site: '050515_MTB'
    },
    {
        id: 'SPB_20050521_1',
        date: '2005-05-21',
        endDate: '2005-05-22',
        place: 'Петяярви',
        name: 'Открытый Кубок СДЮШОР',
        res: 'https://o-site.spb.ru/_races/050521/05052122.zip',
        o_site: '050521'
    },
    {
        id: 'SPB_20050521_2',
        date: '2005-05-21',
        name: 'BikeAdventure',
        place: 'Громово',
        type: ['ROGAINE', 'VELO'],
        link: 'https://vk.com/bikeadventure',
        res: [
            'https://www.bikeadventure.ru/arhiv/arhiv-2005-1.php',
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-1/res_05.html',
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-1/res_05.xls'
        ],
        start: 'BA',
        maps: [
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-1/46_2005.jpg',
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-1/45_2005.jpg',
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-1/44_2005.jpg',
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-1/29_2005.jpg',
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-1/14_2005.jpg',
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-1/13_2005.jpg',
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-1/04_2005.jpg',
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-1/06_2005.jpg',
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-1/17_2005.jpg',
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-1/30_2005.jpg',
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-1/31_2005.jpg'
        ],
    },
    {
        id: 'SPB_20050522_1',
        date: '2005-05-22',
        place: 'Зеленогорск, оз Щучье',
        name: 'Первенство КО, день2',
        res: 'https://o-site.spb.ru/_races/050522/050522_ko_res.zip',
        o_site: '050522',
        map: 'zelenogorsk_schuchye_2005'
    },
    {
        id: 'SPB_20050528_1',
        date: '2005-05-28',
        endDate: '2005-05-29',
        name: 'Чемпионат СПб, спринт и средняя дистанция',
        place: 'Ильичёво',
        start: 'SPB_CHAMP',
        res: 'https://o-site.spb.ru/_races/05052829/05052829.zip',
        o_site: '05052829',
        map: 'ilychevo_2005'
    },
    {
        id: 'SPB_20050604_1',
        date: '2005-06-04',
        endDate: '2005-06-05',
        place: 'Каннельярви',
        name: 'Чемпионат СПб, эстафеты и классика',
        start: 'SPB_CHAMP',
        res: 'https://o-site.spb.ru/_races/05060405/05060405.zip',
        o_site: '05060405',
        map: 'kanneljarvi_bystrjanka_2006',
        maps: ['./original_maps/starts/other/kanneliarvi_istok_2005_06_04_omaps.webp','./original_maps/starts/other/kanneliarvi_istok_2005_06_05_omaps.webp']
    },
    {
        id: 'SPB_20050610_1',
        date: '2005-06-10',
        endDate: '2005-06-12',
        place: 'Орехово',
        name: 'Невский Азимут 2005',
        res: 'https://o-site.spb.ru/_races/050610/na2005.rar',
        split: 'https://o-site.spb.ru/_races/050610/na2005.rar',
        start: 'NA',
        o_site: '050610',
        map: ['orekhovo_vetrennoe_2004','orekhovo_borkovo_2004']
    },
    {
        id: 'SPB_20050611_1',
        date: '2005-06-11',
        endDate: '2005-06-12',
        place: 'Лемболово',
        fmt: '50-100 км',
        name: 'RedFox 2005',
        type: 'MULTI',
        res: 'http://www.adventureraces.ru/objects/2005-6-15/22052_1.xls',
        start: 'RFAR',
        o_site: '050611'
    },
    {
        id: 'SPB_20050613_1',
        date: '2005-06-13',
        endDate: '2005-06-15',
        place: '67км',
        name: 'Яркий Мир 2005',
        res: 'https://o-site.spb.ru/_races/050613/result_ym_2005.rar',
        split: 'https://o-site.spb.ru/_races/050613/result_ym_2005.rar',
        start: 'YM',
        o_site: '050613'
    },
    {
        id: 'SPB_20050617_1',
        date: '2005-06-17',
        endDate: '2005-06-19',
        place: 'Кузнечное',
        name: 'Белые Ночи',
        res: 'https://o-site.spb.ru/_races/050517/WN.zip',
        split: 'https://o-site.spb.ru/_races/050517/WN.zip',
        fmt: 'многодневка',
        start: ['WN','YM'],
        o_site: '050517',
        map: ['wn_2005_06_18', 'wn_2005_06_19']
    },
    {
        id: 'SPB_20050620_1',
        date: '2005-06-20',
        endDate: '2005-06-22',
        place: 'Кузнечное',
        name: 'Карельские Скалы',
        res: 'https://o-site.spb.ru/_races/050620/KS_res.zip',
        split: 'https://o-site.spb.ru/_races/050620/KS_res.zip',
        fmt: 'сумма 3-х дней',
        start: 'KS',
        o_site: '050620',
        map: ['ks_2005_06_20','ks_2005_06_21','ks_2005_06_22']
    },
    {
        id: 'SPB_20050702_1',
        date: '2005-07-02',
        place: 'Токсово',
        fmt: 'эстафеты 2х',
        name: 'Чемпионат и первенство MTBO SPb Club',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/050702/Results.htm',
        o_site: '050702'
    },
    {
        id: 'SPB_20050703_1',
        date: '2005-07-03',
        place: 'Медное оз',
        name: 'Кубок Яркого Мира, 6 этап',
        res: 'https://o-site.spb.ru/_races/050703_ym/ym_et6_res.zip',
        start: 'YM_CUP',
        o_site: '050703_ym',
        map: 'mednoe_rfar_2006'
    },
    {
        id: 'SPB_20050716_1',
        date: '2005-07-16',
        place: 'Кавголово, Орлиная гора',
        name: 'Гонка ориентировщиков',
        type: 'VELO',
        fmt: 'по кругам',
        o_site: '050716',
        split: 'https://o-site.spb.ru/_races/050716/gonkaO2005res.htm',
        map: 'orlinaya_gora_2004'
    },
    {
        id: 'SPB_20050717_1',
        date: '2005-07-17',
        place: 'Токсово, СКА',
        fmt: '14км',
        name: 'Пробег Хепоярви',
        res: 'https://o-site.spb.ru/_races/050717/050717_res.zip',
        o_site: '050717'
    },
    {
        id: 'SPB_20050723_1',
        date: '2005-07-23',
        endDate: '2005-07-24',
        place: 'Васкелово, Силанде',
        name: 'МТБ-О Чемпионат СПб',
        start: 'SPB_CHAMP',
        type: 'VELO',
        o_site: '05072324_mtbo',
        map: 'silande_velo_2005'
    },
    {
        id: 'SPB_20050724_1',
        date: '2005-07-24',
        place: 'Орехово',
        map: 'lembolovo_orekhovo_peski_gk_2026',
        name: 'Горный кросс-3',
        type: 'ROGAINE',
        fmt: '3',
        info: 'Первый рогейн серии «Горный кросс».',
        res: 'https://o-site.spb.ru/_races/050724_gk/050724_res.zip',
        start: 'GORNY_CROSS',
        o_site: '050724_gk'
    },
    {
        id: 'SPB_20050730_1',
        date: '2005-07-30',
        endDate: '2005-07-31',
        place: 'Цвелодубово',
        name: 'Три-О-Тлон 2005',
        start: 'TRI_O_TLON',
        type: 'MULTI',
        res: 'https://o-site.spb.ru/_races/tri-o-tlon-2005/TOT2005_res.htm',
        split: 'https://o-site.spb.ru/_races/tri-o-tlon-2005/TOT2005_split.htm',
        publish: 'https://o-site.spb.ru/race.php?id=tri-o-tlon-2005',
        photo: 'http://o-site.spb.ru/photos.php?page=2',
        o_site: 'tri-o-tlon-2005',
        maps: [
            'https://o-site.spb.ru/_races/tri-o-tlon-2005/trek_winners.jpg'
        ]
    },
    {
        id: 'SPB_20050806_1',
        date: '2005-08-06',
        endDate: '2005-08-07',
        place: 'Кузнечное',
        name: 'Кубок Яркого Мира, 7-8-й этапы',
        start: 'YM_CUP',
        o_site: '050806ym',
        split: 'https://o-site.spb.ru/_races/050806ym/ym_et7et8_res.zip',
        maps: './original_maps/starts/other/kuznechnoe_kym_2005_08_07_omaps.webp'
    },
    {
        id: 'SPB_20050821_1',
        date: '2005-08-21',
        name: 'Открытое пер-во MTB-O SPb Club',
        place: 'Лемболово',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/050821mtb/050821mtb_res.htm',
        o_site: '050821mtb',
        map: 'lembolovo_russia_2007'
    },
    {
        id: 'SPB_20050904_1',
        date: '2005-09-04',
        place: '69км',
        name: 'Кубок Яркого Мира, 9 этап',
        res: 'https://o-site.spb.ru/_races/050904_ym/ym_et9_res.zip',
        start: 'YM_CUP',
        o_site: '050904_ym'
    },
    {
        id: 'SPB_20050910_1',
        date: '2005-09-10',
        place: 'Орехово',
        name: 'Пер-во КСО Азимут среди ветеранов',
        res: 'https://o-site.spb.ru/_races/050910_Az/050910_res.zip',
        logo: 'azimut.gif',
        o_site: '050910_Az',
        map: 'orekhovo_rakitinskoe_2004'
    },
    {
        id: 'SPB_20050911_1',
        date: '2005-09-11',
        place: 'Сосново, 69км',
        name: 'Кубок СПб, эстафета одного участника',
        res: 'https://o-site.spb.ru/_races/050911_SPbCup/050911_res.zip',
        o_site: '050911_SPbCup'
    },
    {
        id: 'SPB_20050917_1',
        date: '2005-09-17',
        place: '67км',
        name: 'Краски Осени',
        o_site: '050917_az',
        split: 'https://o-site.spb.ru/_races/050917_az/050917_res.zip'
    },
    {
        id: 'SPB_20050918_1',
        date: '2005-09-18',
        place: 'Осиновая Роща',
        name: 'Первенство КО, эстафеты',
        res: 'https://o-site.spb.ru/_races/050918/050918_res.zip',
        o_site: '050918',
        map: 'osinovaja_roscha_2018'
    },
    {
        id: 'SPB_20050922_1',
        date: '2005-09-22',
        endDate: '2005-09-25',
        place: 'Красная Поляна, Сочи',
        region: 'KRASNODAR',
        name: 'Salomon Pro Race',
        o_site: 'SPR2005',
        split: 'https://o-site.spb.ru/_races/SPR2005/SPR_res.zip'
    },
    {
        id: 'SPB_20050924_1',
        date: '2005-09-24',
        place: 'Песочная',
        name: 'Ночное пер-во КСО АЗИМУТ',
        res: 'https://o-site.spb.ru/_races/050924_AzNight/050924_res.zip',
        logo: 'azimut.gif',
        o_site: '050924_AzNight',
        map: 'pesochnaya_2005'
    },
    {
        id: 'SPB_20050924_2',
        date: '2005-09-24',
        place: 'Мюллюпельто',
        name: 'Осенний марш-бросок',
        type: 'TOURISM',
        split: 'https://kandid.ru/?p=5_2005',
        start: 'MB',
        map: 'myllypelto_mb_2005',
        maps: [
            'https://kandid.ru/maps05/mbmap_2005.jpg'
        ],
        photo: 'https://kandid.ru/?p=4_11',
    },
    {
        id: 'SPB_20050925_1',
        date: '2005-09-25',
        place: 'Токсово, Охта-парк',
        fmt: 'выбор',
        name: 'Кубок СДЮШОР №2, Чемпионат ВУЗов',
        o_site: '050925',
        map: 'toksovo_okhta_park_2001'
    },
    {
        id: 'SPB_20050929_1',
        date: '2005-09-29',
        endDate: '2005-10-03',
        place: 'Зеркальный',
        name: 'Надежды Европы',
        start: 'EUROPEAN_HOPE',
        o_site: '05092903'
    },
    {
        id: 'SPB_20051001_1',
        date: '2005-10-01',
        place: 'Яппиля, оз Плетневое',
        fmt: 'спринт',
        name: 'приз Mile-sport',
        res: 'https://o-site.spb.ru/_races/051001/051001_res.zip',
        o_site: '051001'
    },
    {
        id: 'SPB_20051002_1',
        date: '2005-10-02',
        place: 'Яппиля, оз Тарасовское',
        name: 'марафон На холмах Яппиля',
        res: 'https://o-site.spb.ru/_races/051002/051002_res.zip',
        o_site: '051002',
        map: 'tarasovskoe_2000'
    },
    {
        id: 'SPB_20051002_2',
        date: '2005-10-02',
        place: 'Можайская',
        fmt: 'средняя дистанция, заданное направление',
        name: 'МТБО Закрытие сезона 2005',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/051002_MTB/Zakritie2005rez.htm',
        o_site: '051002_MTB'
    },
    {
        id: 'SPB_20051007_1',
        date: '2005-10-07',
        endDate: '2005-10-09',
        place: 'Будогощь, Кириши',
        name: 'Кубок СЗФО',
        res: 'https://o-site.spb.ru/_races/05100709_Kirishi/05100709.zip',
        split: 'https://o-site.spb.ru/_races/05100709_Kirishi/05100709.zip',
        o_site: '05100709_Kirishi'
    },
    {
        id: 'SPB_20051008_1',
        date: '2005-10-08',
        // endDate: '2005-10-09',
        place: 'Колосково',
        name: 'XXXIV Соревнования по ночному ориентированию памяти А. Окинчица',
        res: 'https://o-site.spb.ru/_races/051008/051008_res.htm',
        start: 'OKINCHITSA',
        o_site: '051008',
        map: 'koloskovo_1998'
    },
    {
        id: 'SPB_20051015_1',
        date: '2005-10-15',
        place: 'оз Пасторское',
        name: 'Чемпионат СПБ, марафон',
        start: 'SPB_CHAMP',
        res: 'https://o-site.spb.ru/_races/051015_mar/051015_res.zip',
        o_site: '051015_mar',
        map: 'pastorskoe_mednoe_2009'
    },
    {
        id: 'SPB_20051015_2',
        date: '2005-10-15',
        name: 'BikeAdventure',
        place: 'Заходское',
        type: ['ROGAINE', 'VELO'],
        link: 'https://vk.com/bikeadventure',
        res: [
            'https://www.bikeadventure.ru/arhiv/arhiv-2005-2.php',
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-2/res_05_oct.html'
        ],
        start: 'BA',
        map: 'zahodskoe_ba_2005',
        maps: [
            'https://www.bikeadventure.ru/upload/files/arhiv-2005-2/oct_05.jpg'
        ],
    },
    {
        id: 'SPB_20051016_1',
        date: '2005-10-16',
        place: 'оз Банное, Гарболово',
        name: 'Кубок Яркого Мира, Финал',
        res: 'https://o-site.spb.ru/_races/051016/051016_res.zip',
        start: 'YM_CUP',
        o_site: '051016',
        map: 'vaskelovo_bannoe_2006'
    },
    {
        id: 'SPB_20051022_1',
        date: '2005-10-22',
        place: 'Зеленогорск, Чёрные оз',
        name: 'Критериум',
        res: 'https://o-site.spb.ru/_races/051022/051022_res.zip',
        o_site: '051022',
        map: 'na_2003_zelik_1'
    },
    {
        id: 'SPB_20051022_2',
        date: '2005-10-22',
        endDate: '2005-10-23',
        place: 'Выборг, Кировские дачи',
        name: 'Пер-во ЛО среди учащихся',
        start: 'LO_CHAMP',
        res: 'https://o-site.spb.ru/_races/05102223/05102223_res.zip',
        o_site: '05102223',
        map: 'kirovskie_dachi_2014'
    },
    {
        id: 'SPB_20051023_1',
        date: '2005-10-23',
        place: 'Комарово, оз Щучье',
        name: 'Финал Кубка ФСО СПб',
        res: 'https://o-site.spb.ru/_races/051023/051023_res.zip',
        o_site: '051023',
        map: 'zelenogorsk_leninskoe_2008'
    },
    {
        id: 'SPB_20051029_1',
        date: '2005-10-29',
        place: 'Орехово',
        name: 'Ночные Эстафеты',
        res: 'https://o-site.spb.ru/_races/051029/051029_res.zip',
        o_site: '051029',
        map: 'orekhovo_rakitinskoe_2004'
    },
    {
        id: 'SPB_20051029_2',
        date: '2005-10-29',
        place: 'Лемболово',
        name: 'Золотые Кольца (Свадебные)',
        start: 'WEDDING',
        o_site: '051029_zk',
        map: 'lembolovo_2002'
    },
    {
        id: 'SPB_20051030_1',
        date: '2005-10-30',
        place: 'Орехово',
        name: 'Шестиэтапные эстафеты',
        o_site: '051030',
        map: 'orekhovo_rakitinskoe_2004'
    },
    {
        id: 'SPB_20051104_1',
        date: '2005-11-04',
        endDate: '2005-11-06',
        place: 'Орехово',
        map: 'lembolovo_orekhovo_peski_gk_2026',
        name: 'Горный кросс-4',
        type: 'ROGAINE',
        fmt: '24, 8, 3',
        info: 'I открытый Кубок Санкт-Петербурга по рогейну, около 150 участников. Победители в формате 24 часа — команда «Лучик» (С. Ященко, С. Юткин, Москва).',
        res: ['http://gornycross.narod.ru/rez-gk4-24h.htm','http://gornycross.narod.ru/rez-gk4-8h.htm','http://gornycross.narod.ru/rez-gk4-3h.htm'],
        start: 'GORNY_CROSS',
        o_site: '05110406'
    },
    {
        id: 'SPB_20051104_2',
        date: '2005-11-04',
        place: 'Лемболово',
        name: 'Осенний Марафон',
        res: 'https://o-site.spb.ru/_races/051104/051104_res.zip',
        o_site: '051104',
        map: 'lembolovo_2002',
        start: 'AUTUMN_MARATHON'
    },
    {
        id: 'SPB_20051105_1',
        date: '2005-11-05',
        place: 'Черные оз, Зеленогорск',
        name: '1 этап Кубка центра Ладога',
        res: 'https://o-site.spb.ru/_races/051105/051105_res.zip',
        o_site: '051105',
        map: 'na_2003_zelik_1'
    },
    {
        id: 'SPB_20051113_1',
        date: '2005-11-13',
        place: 'Удельный парк',
        name: 'Снежная тропа, 1 этап',
        start: 'SNOW_WAY',
        res: 'https://o-site.spb.ru/_races/051113/051113_res.zip',
        o_site: '051113',
        map: 'udelny_2004'
    },
    {
        id: 'SPB_20051127_1',
        date: '2005-11-27',
        place: 'Петродворец',
        name: 'Снежная Тропа, 2 этап',
        start: 'SNOW_WAY',
        res: 'https://o-site.spb.ru/_races/051127/051127_res.zip',
        o_site: '051127'
    },
    {
        id: 'SPB_20051211_1',
        date: '2005-12-11',
        place: 'Бернгардовка',
        name: 'Снежная Тропа, 3 этап',
        start: 'SNOW_WAY',
        res: 'https://o-site.spb.ru/_races/051211/051211_res.zip',
        o_site: '051211',
        map: 'berngardovka_1991'
    },
    {
        id: 'SPB_20051225_1',
        date: '2005-12-25',
        place: 'Токсово',
        name: 'Новогодняя эстафета',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/051225/051225_res.zip',
        o_site: '051225'
    },
];
