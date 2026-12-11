let events2012 = [
    {
        id: 'SPB_20120103_1',
        date: '2012-01-03',
        endDate: '2012-01-09',
        place: 'Мичуринское, б/о Мечта',
        name: 'Зимний УТС в «Мечте»',
        type: 'SKI',
        res: ['https://o-site.spb.ru/_races/12010309/120107_res.html', 'https://o-site.spb.ru/_races/12010309/120108_res.htm'],
        video: 'https://www.youtube.com/watch?v=GS7svQdT-DE',
        info: 'Сбор в Мичуринском 03-09.01.2012 г. Кубок Ленинградской области по спортивному ориентированию на лыжах. Кубок «Центра «Ладога»',
        o_site: '12010309',
        bulletin: 'https://o-site.spb.ru/_races/12010309/2012010708_info.html'
    },
    {
        id: 'SPB_20120115_1',
        date: '2012-01-15',
        place: ' Кузьмоловский',
        name: 'На приз газеты Всеволожские Вести',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/120115/120115_RES.htm',
        split: 'https://o-site.spb.ru/_races/120115/120115_SPLIT.htm',
        video: 'https://www.youtube.com/watch?v=nFDmj7o-u0A',
        start: 'VSEV_VESTI',
        o_site: '120115'
    },
    {
        id: 'SPB_20120121_1',
        date: '2012-01-21',
        name: 'Горный кросс-29',
        place: 'Орехово',
        map: 'lembolovo_orekhovo_peski_gk_2026',
        type: 'ROGAINE',
        res: 'https://o-site.spb.ru/_races/120121/120121_res.xls',
        split: 'https://o-site.spb.ru/_races/120121/120121_split.htm',
        start: 'GORNY_CROSS',
        o_site: '120121'
    },
    {
        id: 'SPB_20120121_2',
        date: '2012-01-21',
        endDate: '2012-01-22',
        name: 'Зимнее Первенство п. Кузьмоловский',
        type: 'SKI',
        place: 'Кузьмоловский',
        res: 'https://o-site.spb.ru/_races/12012122/120122_res.htm',
        owner: 'SFSO_LO',
        o_site: '12012122',
        bulletin: 'https://o-site.spb.ru/_races/12012122/12012122_info.pdf'
    },
    {
        id: 'SPB_20120122_1',
        date: '2012-01-22',
        place: 'Павловский парк',
        name: 'Снежная Тропа, 3 этап',
        start: 'SNOW_WAY',
        res: ['https://o-site.spb.ru/_races/120122/120122_res.htm', 'https://o-site.spb.ru/_races/120122/120122_res.pdf'],
        split: 'https://o-site.spb.ru/_races/120122/120122_split.htm',
        o_site: '120122',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#94',
        bulletin: 'https://o-site.spb.ru/_races/120122/120122_info3.htm',
        map: 'pavlovsk_2012'
    },
    {
        id: 'SPB_20120129_1',
        date: '2012-01-29',
        place: 'Кузьмоловский',
        name: 'Пер-во СПб среди обучающихся по лыжному ориентированию',
        start: 'SPB_CHAMP',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/120129/120129_res.pdf',
        split: 'https://o-site.spb.ru/_races/120129/120129_split.htm',
        o_site: '120129',
        bulletin: 'https://o-site.spb.ru/_races/120129/120129_info3.htm'
    },
    {
        id: 'SPB_20120201_1',
        date: '2012-02-01', // ???
        name: 'Кубок СПб по ориентированию среди учащихся с нарушением слуха',
        place: 'ДДЮТ Выборгского р-она',
        type: 'INDOOR',
        video: 'https://www.youtube.com/watch?v=hPYDw2RULsU'
    },
    {
        id: 'SPB_20120208_1',
        date: '2012-02-08',
        endDate: '2012-02-12',
        name: 'Всероссийские соревнования среди ветеранов',
        type: 'SKI',
        place: 'Будогощь',
        res: 'https://o-site.spb.ru/_races/12020912/12020812vet_res.zip',
        info: 'Всероссийские соревнования среди ветеранов по спортивному ориентированию на лыжах',
        o_site: '12020912',
        bulletin: 'http://www.o-site.spb.ru/_races/12020812/12020812_info3.htm'
    },
    {
        id: 'SPB_20120208_2',
        date: '2012-02-08',
        endDate: '2012-02-12',
        name: 'Чемпионат и П-во СЗФО',
        type: 'SKI',
        place: 'Будогощь',
        res: 'https://o-site.spb.ru/_races/12020812/12020812_res.zip',
        o_site: '12020812',
        bulletin: 'https://o-site.spb.ru/_races/12020812/12020812_info3.htm'
    },
    {
        id: 'SPB_20120209_1',
        date: '2012-02-09',
        endDate: '2012-02-10',
        place: 'база ВИФК, Токсово',
        name: 'Зимняя Универсиада',
        type: 'SKI',
        res: [
            'https://o-site.spb.ru/_races/12020910/120209_res.pdf',
            'https://o-site.spb.ru/_races/12020910/12020910_res_team.pdf',
            'https://o-site.spb.ru/_races/12020910/120210_res.pdf'
        ],
        split: ['https://o-site.spb.ru/_races/12020910/120209_split.htm', 'https://o-site.spb.ru/_races/12020910/120210_split.htm'],
        info: 'Вторая зимняя Универсиада Санкт-Петербурга по спортивному ориентированию на лыжах. Допускаются только команды ВУЗов (полные и неполные). Максимальные составы 5 М + 5 Ж.',
        o_site: '12020910',
        bulletin: 'https://o-site.spb.ru/_races/12020910/12020910_info3.htm',
        map: 'toksovo_vifk_winter_2023',
        maps: [
            'https://o-site.spb.ru/_races/12020910/120209_mapAll.gif'
        ]
    },
    {
        id: 'SPB_20120211_1',
        date: '2012-02-11',
        name: 'Невский Лабиринт',
        place: 'ГОУ СОШ №512, ул Народная, 44',
        publish: 'https://o-site.spb.ru/race.php?id=120211',
        res: 'https://o-site.spb.ru/_races/120211/120211_res.htm',
        split: 'https://o-site.spb.ru/_races/120211/120211_split.htm',
        info: 'ОТКРЫТОЕ ПЕРВЕНСТВО НЕВСКОГО РАЙОНА САНКТ-ПЕТЕРБУРГА СРЕДИ ОБУЧАЮЩИХСЯ по СПОРТИВНОМУ ОРИЕНТИРОВАНИЮ В УСЛОВИЯХ ЗАКРЫТОГО ПОМЕЩЕНИЯ',
        o_site: '120211',
        bulletin: 'https://o-site.spb.ru/_races/120211/120211_info.htm'
    },
    {
        id: 'SPB_20120212_1',
        date: '2012-02-12',
        place: 'база ВИФК, Токсово',
        name: 'Открытая тренировка на ВИФКе',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/120212/120212_res.htm',
        split: 'https://o-site.spb.ru/_races/120212/120212_split.htm',
        o_site: '120212',
        bulletin: 'https://o-site.spb.ru/_races/120212/20120212_info.htm',
        map: 'toksovo_vifk_winter_2023'
    },
    {
        id: 'SPB_20120219_1',
        date: '2012-02-19',
        place: 'Рощино',
        name: 'Зимний Чемпионат и Первенство СПб, спринт',
        start: 'SPB_CHAMP',
        type: 'SKI',
        res: [
            'https://o-site.spb.ru/_races/120219/120219_res.htm',
            'https://o-site.spb.ru/_races/120219/120219_res_p.pdf',
            'https://o-site.spb.ru/_races/120219/120219_res_1p.pdf'
        ],
        split: 'https://o-site.spb.ru/_races/120219/120219_split.htm',
        o_site: '120219',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#95',
        bulletin: 'https://o-site.spb.ru/_races/120219/120219_info2.htm'
    },
    {
        id: 'SPB_20120222_1',
        date: '2012-02-22',
        endDate: '2012-03-05',
        name: 'УТС в ЗЦ «Зеркальный»',
        place: 'Зеркальный',
        type: 'SKI',
        info: 'УТС в ЗЦ «Зеркальный» УТС ОТМЕНЁН.',
        cancelled: true,
        o_site: '120222',
        bulletin: 'https://o-site.spb.ru/_races/120222/120222_info1.htm'
    },
    {
        id: 'SPB_20120226_1',
        date: '2012-02-26',
        place: 'Зеркальный',
        name: 'Зимний Чемпионат и Первенство СПб, Маркированная дистанция',
        start: 'SPB_CHAMP',
        type: 'SKI',
        res: ['https://o-site.spb.ru/_races/120226_1/120226_RES.htm', 'https://o-site.spb.ru/_races/120226_1/120226_res.pdf'],
        split: 'https://o-site.spb.ru/_races/120226_1/120226_SPLIT.htm',
        o_site: '120226_1',
        bulletin: 'https://o-site.spb.ru/_races/120226_1/120226_info3.htm',
        maps: [
            'https://o-site.spb.ru/_races/120226_1/120226_map.gif',
            'https://o-site.spb.ru/_races/120226_1/120226_shema_dist.gif'
        ]
    },
    {
        id: 'SPB_20120308_1',
        date: '2012-03-08',
        place: 'ЗЦ Зеркальный',
        name: 'Зимний Чемпионат и Первенство СПб, ЛОНГ',
        start: 'SPB_CHAMP',
        type: 'SKI',
        res: ['https://o-site.spb.ru/_races/120308/120308_res.htm', 'https://o-site.spb.ru/_races/120308/120308_res.pdf'],
        split: 'https://o-site.spb.ru/_races/120308/120308_split.htm',
        o_site: '120308',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#96',
        bulletin: 'https://o-site.spb.ru/_races/120308/120308_info3_1.htm'
    },
    {
        id: 'SPB_20120309_1',
        date: '2012-03-09',
        endDate: '2012-03-10',
        place: 'Лемболово',
        name: 'Чемпионат России по лыжному рогейну',
        info: '<a href="https://100x24.ru/2012/docs/100x24_nat.htm">Интервью</a>. Победители: МО: Игорь Клепча, Геннадий Некрасов (Red Fox, СПб) – 286 из 290, 23:30:48; СО: Наталья Абрамова, Андрей Шведов (Garmin-Ориента Ski) – 284; ЖО: Наталия Лукьянец, Наталья Зимина (Blondie) – 187. Команд — 38, участников — 79.',
        type: ['ROGAINE','SKI'],
        fmt: '24, 6',
        start: 'RRC',
        o_site: '12030910',
        rg: {
            '6': 'https://rogaine.ru/routegadget/rg2/#61',
            '24': 'https://rogaine.ru/routegadget/rg2/#60'
        },
        bulletin: [
            // 'https://100x24.ru/2012/docs/20120309_bull.htm'
            // 'https://100x24.ru/2012/docs/20120309_bull_add2.htm'
            'http://100x24.ru/2012/docs/20120309_bull_add1.htm'
        ],
        map: 'lembolovo_michurinskoe_rrc_2012',
        link: [
            'https://100x24.ru/',
            'https://100x24.ru/2012/docs/100x24_nat.htm',
            'https://web.archive.org/web/20230206171533/https://www.adventureraces.ru/articles/?id_article_full=136&id_race=915',
            'https://rogaining.ru/news/rogaine-news/results-events/344-2rsrc'
        ],
        res: [
            'https://100x24.ru/2012/results/100x24_2012_res_24h.htm',
            'https://100x24.ru/2012/results/100x24_results_6h.htm',
            'https://100x24.ru/results.htm'
        ],
        split: 'https://100x24.ru/2012/results/100x24_2012_split_24h.htm',
        maps: ['https://100x24.ru/2012/maps/100x24_2012.gif'],
        // photo: 'https://picasaweb.google.com/apatenkov/100x242012' // недоступна
        coord: [60.383, 30.218]
    },
    {
        id: 'SPB_20120310_1',
        date: '2012-03-10',
        place: 'Зеркальный',
        name: 'Зимний Чемпионат и Первенство СПб, классика',
        start: 'SPB_CHAMP',
        type: 'SKI',
        res: ['https://o-site.spb.ru/_races/120310/120310_RES.htm', 'https://o-site.spb.ru/_races/120310/120310_res.pdf'],
        split: 'https://o-site.spb.ru/_races/120310/120310_SPLIT.htm',
        o_site: '120310',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#97',
        bulletin: 'https://o-site.spb.ru/_races/120310/120310_info3.htm'
    },
    {
        id: 'SPB_20120314_1',
        date: '2012-03-14',
        place: 'Пушкин, Нижний парк',
        name: 'Царскосельский Азимут',
        res: ['https://o-site.spb.ru/_races/120314/120314_res.htm', 'https://o-site.spb.ru/_races/120314/120314_split.htm'],
        o_site: '120314',
        bulletin: 'https://o-site.spb.ru/_races/120314/120314_info.htm',
        map: 'pushkin_nizhny_2019'
    },
    {
        id: 'SPB_20120317_1',
        date: '2012-03-17',
        place: 'ПКиО Колпино, Чухонка',
        name: 'Весенняя Капель',
        res: 'https://o-site.spb.ru/_races/120317/120317_res.htm',
        o_site: '120317',
        bulletin: 'https://o-site.spb.ru/_races/120317/120317_info.htm',
        map: 'kolpino_chuhonka_2020'
    },
    {
        id: 'SPB_20120318_1',
        date: '2012-03-18',
        place: 'Токсово, Малиновая Гора',
        name: 'Чемпионат и Первенство СПб, эстафета',
        type: 'SKI',
        start: 'SPB_CHAMP',
        res: ['https://o-site.spb.ru/_races/120318/120318_res.htm', 'https://o-site.spb.ru/_races/120318/120318_res.pdf'],
        split: 'https://o-site.spb.ru/_races/120318/120318_split.htm',
        photo: 'https://www.markir.spb.ru/photos/2012/2012.htm',
        video: 'https://www.youtube.com/watch?v=nYf_-WZoB1U',
        o_site: '120318',
        bulletin: 'https://o-site.spb.ru/_races/120318/120318_info.htm',
        map: 'toksovo_malinovaya_gora_1997',
        maps: [
            'https://o-site.spb.ru/_races/120318/120318_map.gif',
            'https://o-site.spb.ru/_races/120318/120318_shemadist.gif'
        ]
    },
    {
        id: 'SPB_20120325_1',
        date: '2012-03-25',
        name: 'Ориентир-1',
        res: 'http://o-site.spb.ru/_races/120325_Or/120325_res_.htm',
        split: 'http://o-site.spb.ru/_races/120325_Or/120325_split_.htm',
        o_site: '120325_Or',
        bulletin: 'https://o-site.spb.ru/_races/120325_Or/121125_info.htm',
        start: 'ORIENTIR'
    },
    {
        id: 'SPB_20120401_1',
        date: '2012-04-01',
        place: 'Сертолово',
        name: '1 этап Кубка СПб по рогейну',
        type: 'ROGAINE',
        o_site: '120401',
        rg: 'https://rogaine.ru/routegadget/rg2/#62',
        bulletin: 'http://rogaining.spb.ru/index.php?option=com_content&view=article&id=232&Itemid=354'
    },
    {
        id: 'SPB_20120401_2',
        date: '2012-04-01',
        name: 'Летний Кубок СПб и ЛО',
        info: 'Многоэтапные лично-командные соревнования по спортивному ориентированию «Кубок Санкт-Петербурга и Ленинградской области» проводятся Федерациями спортивного ориентирования Санкт-Петербурга и Ленинградской области с целью развития клубного движения и выявления сильнейших спортсменов-ориентировщиков и сильнейших клубов спортивного ориентирования СПб и ЛО. 1 этап 22.04 «Сосновоборские Дюны», 2-й день средняя дистанция. рейтинг 2 этап 01.05 Чемпионат и первенство ЛО лонг. рейтинг 3 этап 03.06 54-й Чемпионат и первенство СПб, эстафета. рейтинг 4 этап 10.06 54-й Чемпионат и первенство СПб, лонг рейтинг 5 этап 09.09 54-й Чемпионат и первенство СПб, масс-старт. рейтинг 6 этап 07.10 54-й Чемпионат и первенство СПб средняя дистанция. рейтинг 7 этап 21.10 «Золотая Осень», 2-й день средняя дистанция. рейтинг',
        o_site: 'SPb_LO_Cup_2012',
        // endDate: '2012-10-31'
    },
    {
        id: 'SPB_20120407_1',
        date: '2012-04-07',
        place: 'Невский лесопарк',
        fmt: 'А - по памяти, В - выбор, взрослый новичок',
        name: 'Тренировка от Стрекозаек',
        start: 'STREKOZAIKI',
        res: 'http://nat-crusta.livejournal.com/112321.html',
        photo: 'http://fotki.yandex.ru/users/skandysnail/album/129089/',
        o_site: '120407_Str',
        bulletin: 'https://o-site.spb.ru/_races/120407_Str/120407_info.htm',
        map: 'nevsky_2007'
    },
    {
        id: 'SPB_20120408_1',
        date: '2012-04-08',
        name: 'Всеволожская тропа 2012, 5 этап',
        start: 'VSEVOLOZHSK_WAY',
        place: 'Кузьмоловский',
        res: 'https://o-site.spb.ru/_races/120408_tropa/120408_res.htm',
        split: 'https://o-site.spb.ru/_races/120408_tropa/120408_split.htm',
        info: 'ПОДРОБНАЯ ИНФОРМАЦИЯ О ВРЕМЕНИ И МЕСТЕ ПРОВЕДЕНИЯ ПОЯВИТСЯ В ЧЕТВЕРГ. ЗАЯВКИ БУДУТ ПРИНИМАТЬСЯ ДО 24:00 ПЯТНИЦЫ 06 АПРЕЛЯ.',
        o_site: '120408_tropa',
        bulletin: 'https://o-site.spb.ru/_races/120408_tropa/120408_info.pdf'
    },
    {
        id: 'SPB_20120412_1',
        date: '2012-04-12',
        name: 'Апрельское Ориентшоу',
        place: 'ГБОУ ДОД ДТДиМ Колпино',
        res: 'https://o-site.spb.ru/_races/120412/120412_res.pdf',
        o_site: '120412',
        bulletin: 'https://o-site.spb.ru/_races/120412/120412_info.pdf'
    },
    {
        id: 'SPB_20120419_1',
        date: '2012-04-19',
        name: 'Кубок команды 110%, 1 этап',
        o_site: '121025',
        bulletin: 'https://o-site.spb.ru/_races/121025/121025_info.pdf',
        split: 'http://o-site.spb.ru/_races/121025/120419_res.htm',
        start: 'CUP_110'
    },
    {
        id: 'SPB_20120420_1',
        date: '2012-04-20',
        name: 'Открытое п-во 495 шк. Моск.р-на по ориентированию в закрытых помещениях',
        place: 'шк №495',
        o_site: '120420_zp',
        bulletin: 'http://o-site.spb.ru/misc/120420_info.htm'
    },
    {
        id: 'SPB_20120421_1',
        date: '2012-04-21',
        name: 'Открытое пер-во Калининского р-на, 1 этап. Городской спринт',
        place: 'шк №175',
        fmt: 'городской спринт, заданное направление',
        o_site: '120421',
        bulletin: 'https://o-site.spb.ru/_races/120421/120421_info2.htm'
    },
    {
        id: 'SPB_20120421_2',
        date: '2012-04-21',
        endDate: '2012-04-22',
        place: 'Сосновый Бор',
        name: 'Сосновоборские Дюны',
        start: 'SOSNOVOBORSKY_DUNY',
        res: [
            'https://o-site.spb.ru/_races/12042122/120421_res.htm',
            'https://o-site.spb.ru/_races/12042122/120422_res.htm',
            'https://o-site.spb.ru/_races/12042122/120422_summ.htm'
        ],
        split: ['https://o-site.spb.ru/_races/12042122/120421_split.htm', 'https://o-site.spb.ru/_races/12042122/120422_split1.htm'],
        o_site: '12042122',
        rg: {
            '21': 'https://o-site.spb.ru/cgi-bin/rg2.php#99',
            '22': 'https://o-site.spb.ru/cgi-bin/rg2.php#100'
        },
        bulletin: 'https://o-site.spb.ru/_races/12042122/12042122_info2.htm'
    },
    {
        id: 'SPB_20120425_1',
        date: '2012-04-25',
        name: 'Ориентир-2',
        res: 'http://o-site.spb.ru/_races/120325_Or/120425_res.htm',
        o_site: '120325_Or',
        bulletin: 'https://o-site.spb.ru/_races/120325_Or/121125_info.htm',
        start: 'ORIENTIR'
    },
    {
        id: 'SPB_20120426_1',
        date: '2012-04-26',
        place: 'Колпино, парк Детский пляж',
        name: 'Командная Эстафета, Колпино',
        res: 'https://o-site.spb.ru/_races/120426/120426_res.pdf',
        o_site: '120426',
        bulletin: 'https://o-site.spb.ru/_races/120426/120426_info.htm',
        map: 'kolpino_nikolsky_skver_2019'
    },
    {
        id: 'SPB_20120426_2',
        date: '2012-04-26',
        name: 'Кубок команды 110%, 2 этап',
        res: 'http://o-site.spb.ru/_races/12101825/120426_res.htm',
        o_site: '121025',
        bulletin: 'https://o-site.spb.ru/_races/121025/121025_info.pdf',
        start: 'CUP_110'
    },
    {
        id: 'SPB_20120429_1',
        date: '2012-04-29',
        endDate: '2012-05-01',
        place: 'Цвелодубово',
        name: 'Чемпионат и Первенство ЛО, Майская Многодневка',
        start: 'LO_CHAMP',
        res: 'https://o-site.spb.ru/_races/12042901/12042901_res.zip',
        split: [
            'http://moscompass.ru/news/2012/20120429split_Cvel.htm',
            'http://moscompass.ru/news/2012/20120430split_fin.htm',
            'http://moscompass.ru/news/2012/20120501split_Cve.htm'
        ],
        video: 'https://www.youtube.com/watch?v=OCvA6n1Spoc',
        info: 'КАРТЫ ДЛЯ СОРЕВНОВАНИЙ ПОДГОТОВЛЕНЫ В 2011 г. Членам многодетных семей и малообеспеченным гражданам при предъявлении соответствующих документов предоставляется скидка на стартовый взнос в размере 50%.',
        o_site: '12042901',
        rg: {
            '29': 'https://o-site.spb.ru/cgi-bin/rg2.php#101',
            '30 полуфинал': 'https://o-site.spb.ru/cgi-bin/rg2.php#102',
            '30 финал': 'https://o-site.spb.ru/cgi-bin/rg2.php#103',
            '01': 'https://o-site.spb.ru/cgi-bin/rg2.php#104'
        },
        bulletin: 'https://o-site.spb.ru/_races/12042901/12042901_info.pdf'
    },
    {
        id: 'SPB_20120506_1',
        date: '2012-05-06',
        place: 'Суоранда',
        name: 'Кубок Яркого Мира 2012, 1 этап',
        res: 'https://o-site.spb.ru/_races/2012CupYM/120506_res_official.pdf',
        split: 'http://www.o-site.spb.ru/_races/2012CupYM/120506_split.htm',
        o_site: '2012CupYM',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#105',
        start: 'YM_CUP',
        map: 'suoranda_2006'
    },
    {
        id: 'SPB_20120507_1',
        date: '2012-05-07',
        place: 'Дюны-Солнечное',
        name: 'Кубок Яркого Мира 2012, 2 этап',
        o_site: '2012CupYM',
        split: 'http://www.o-site.spb.ru/_races/2012CupYM/120507_split.htm',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#106',
        start: 'YM_CUP'
    },
    {
        id: 'SPB_20120508_1',
        date: '2012-05-08',
        place: 'Токсово',
        name: '2 этап Кубка СПб по рогейну',
        type: 'ROGAINE',
        o_site: '120508_r'
    },
    {
        id: 'SPB_20120508_2',
        date: '2012-05-08',
        place: 'Колпино, парк Чухонка',
        name: 'Открытая тренировка в Колпино',
        res: 'https://o-site.spb.ru/_races/120508/120508_res.pdf',
        o_site: '120508',
        bulletin: 'https://o-site.spb.ru/_races/120508/120508_info.pdf',
        map: 'kolpino_chuhonka_2020'
    },
    {
        id: 'SPB_20120509_1',
        date: '2012-05-09',
        place: 'Токсово, оз Светлое',
        name: 'Соревнования, посвящённые Дню Победы',
        res: 'https://o-site.spb.ru/_races/120509_Az/120509_res_.htm',
        split: 'https://o-site.spb.ru/_races/120509_Az/120509_split_.htm',
        o_site: '120509_Az',
        bulletin: 'https://o-site.spb.ru/_races/120509_Az/120509_info.htm',
        owner: 'AZIMUT'
    },
    {
        id: 'SPB_20120512_1',
        date: '2012-05-12',
        place: 'Рощино',
        name: 'Весенний марш-бросок',
        type: 'TOURISM',
        start: 'MB',
        map: 'roschino_mb_2012',
        maps: [
            'https://kandid.ru/maps12/map_vmb12.jpg'
        ],
        res: [
            'https://kandid.ru/?p=5_2012',
            'https://kandid.ru/vmb2012.pdf'
        ],
        split: [
            'https://kandid.ru/vmb2012s.html',
            'https://kandid.ru/vmb2012i.html'
        ],
        photo: 'https://kandid.ru/?p=4_20',
    },
    {
        id: 'SPB_20120513_1',
        date: '2012-05-13',
        place: 'Лемболово',
        name: 'Памяти друзей',
        res: 'https://o-site.spb.ru/_races/120513_Az/120513_res.htm',
        split: 'https://o-site.spb.ru/_races/120513_Az/120513_split.htm',
        o_site: '120513_Az',
        bulletin: 'https://o-site.spb.ru/_races/120513_Az/120513_info.htm',
        map: 'lembolovo_2002',
        owner: 'AZIMUT'
    },
    {
        id: 'SPB_20120516_1',
        date: '2012-05-16',
        name: 'Ориентир-3',
        res: 'http://o-site.spb.ru/_races/120325_Or/120516_res.xls',
        split: 'http://o-site.spb.ru/_races/120325_Or/120516_split.htm',
        o_site: '120325_Or',
        bulletin: 'https://o-site.spb.ru/_races/120325_Or/121125_info.htm',
        start: 'ORIENTIR'
    },
    {
        id: 'SPB_20120517_1',
        date: '2012-05-17',
        endDate: '2012-05-18',
        place: 'Дюны',
        name: 'Чемпионат и Первенство СПб среди инвалидов по слуху',
        start: 'SPB_CHAMP',
        res: [
            'https://o-site.spb.ru/_races/12051718/120517_res.htm',
            'https://o-site.spb.ru/_races/12051718/12051718_res.htm',
            'https://o-site.spb.ru/_races/12051718/120518_res.htm'
        ],
        o_site: '12051718',
        bulletin: 'https://o-site.spb.ru/_races/12051718/12051718_info2.htm',
        map: 'solnechnoe_djuny_2007'
    },
    {
        id: 'SPB_20120517_2',
        date: '2012-05-17',
        name: 'Кубок команды 110%, 3 этап',
        o_site: '121025',
        bulletin: 'https://o-site.spb.ru/_races/121025/121025_info.pdf',
        split: 'http://o-site.spb.ru/_races/121025/120517_res.htm',
        start: 'CUP_110'
    },
    {
        id: 'SPB_20120519_1',
        date: '2012-05-19',
        place: 'Выборг, Интендантская гора',
        name: 'Первенство г. Выборга',
        res: 'https://o-site.spb.ru/_races/120519/120519_res.pdf',
        split: 'https://o-site.spb.ru/_races/120519/120519_split.htm',
        video: 'https://www.youtube.com/watch?v=jgAHPeAbOeg',
        owner: 'VYBORG',
        o_site: '120519'
    },
    {
        id: 'SPB_20120519_2',
        date: '2012-05-19',
        place: 'Токсово',
        fmt: 'средняя',
        name: 'Чемпионат Ленинградской области по велоориентированию',
        start: 'LO_CHAMP',
        type: 'VELO',
        o_site: '120519_velo',
        split: ['https://o-site.spb.ru/_races/120519_velo/120519_res.htm', 'https://o-site.spb.ru/_races/120519_velo/120519_split.htm']
    },
    {
        id: 'SPB_20120519_4',
        date: '2012-05-19',
        place: 'Санкт-Петербург',
        name: 'Бегущий город. День в городе',
        fmt: '8(6), 4(3)',
        link: 'runcity.org/ru',
        type: 'ROGAINE'
    },
    {
        id: 'SPB_20120519_3',
        date: '2012-05-19',
        place: 'Каменка, Александровское оз',
        name: 'BikeAdventure',
        type: ['ROGAINE', 'VELO'],
        link: 'https://vk.com/bikeadventure',
        res: [
            'https://www.bikeadventure.ru/arhiv/arhiv-2012-1.php',
            'https://www.bikeadventure.ru/upload/files/arhiv-2012-1/ba2012.html'
        ],
        map: 'kamenka_ba_2012',
        start: 'BA',
        info: 'Бобочинский полигон.',
        maps: [
            'https://www.bikeadventure.ru/upload/files/arhiv-2012-1/map_ba12.jpg'
        ],
        split: [
            'https://www.bikeadventure.ru/upload/files/arhiv-2012-1/ba2012s.html',
            'https://www.bikeadventure.ru/upload/files/arhiv-2012-1/ba2012i.html'
        ],
        photo: 'https://www.bikeadventure.ru/photo-gallery/?PAGE_NAME=section&SECTION_ID=3',
    },
    {
        id: 'SPB_20120520_1',
        date: '2012-05-20',
        place: 'Колтуши',
        name: 'Российский Азимут ЛО',
        res: ['https://o-site.spb.ru/_races/2012_RA-LO/120520-lo_res.zip', 'https://o-site.spb.ru/_races/2012_RA-LO/120520-lo_res_official.pdf'],
        split: 'https://o-site.spb.ru/_races/2012_RA-LO/120520-lo-split.htm',
        video: 'https://www.youtube.com/watch?v=CMSe0LC4dG8',
        owner: 'SFSO_LO',
        o_site: '2012_RA-LO',
        map: 'koltushi_2009'
    },
    {
        id: 'SPB_20120520_2',
        date: '2012-05-20',
        place: 'Удельный парк',
        name: 'Российский Азимут СПб',
        res: 'https://o-site.spb.ru/_races/120520/120520_fam.htm',
        split: 'https://o-site.spb.ru/_races/120520/120520_split.htm',
        owner: 'SFSO_SPB',
        o_site: '120520',
        bulletin: 'https://o-site.spb.ru/_races/120520/120520_info1.htm',
        map: 'udelny_2009'
    },
    {
        id: 'SPB_20120523_1',
        date: '2012-05-23',
        name: 'Ориентир-4',
        res: 'http://o-site.spb.ru/_races/120325_Or/120523_res.htm',
        split: 'http://o-site.spb.ru/_races/120325_Or/120523_split.htm',
        o_site: '120325_Or',
        bulletin: 'https://o-site.spb.ru/_races/120325_Or/121125_info.htm',
        start: 'ORIENTIR'
    },
    {
        id: 'SPB_20120524_1',
        date: '2012-05-24',
        name: 'Кубок команды 110%, 4 этап',
        o_site: '121025',
        bulletin: 'https://o-site.spb.ru/_races/121025/121025_info.pdf',
        split: 'http://o-site.spb.ru/_races/121025/120524_res.htm',
        start: 'CUP_110'
    },
    {
        id: 'SPB_20120525_1',
        date: '2012-05-25',
        endDate: '2012-05-27',
        place: 'Сигулда, Латвия',
        region: 'LATVIA',
        name: 'Чемпионат Прибалтики',
        o_site: '12052527'
    },
    {
        id: 'SPB_20120526_1',
        date: '2012-05-26',
        endDate: '2012-05-27',
        place: 'Рощино-Каннельярви',
        name: 'Горный кросс-30',
        type: 'ROGAINE',
        res: 'https://o-site.spb.ru/_races/12052627/12052627_res.pdf',
        split: 'https://o-site.spb.ru/_races/12052627/12052627_split-after-correction.htm',
        info: 'Чемпионат Санкт-Петербурга по рогейну/Горный Кросс - 30',
        start: 'GORNY_CROSS',
        o_site: '12052627',
        bulletin: 'https://o-site.spb.ru/_races/12052627/12052627_info.pdf'
    },
    {
        id: 'SPB_20120527_1',
        date: '2012-05-27',
        name: 'Первенство СПб среди обучающихся',
        start: 'SPB_CHAMP',
        place: 'Пухтола гора',
        res: ['https://o-site.spb.ru/_races/120527/120527_res.htm', 'https://o-site.spb.ru/_races/120527/120527_res.pdf'],
        split: 'https://o-site.spb.ru/_races/120527/120527_split.htm',
        o_site: '120527',
        bulletin: 'https://o-site.spb.ru/_races/120527/120527_info3.htm',
        map: 'pukhtolova_gora_2009'
    },
    {
        id: 'SPB_20120530_1',
        date: '2012-05-30',
        name: 'Ориентир-5',
        res: 'http://o-site.spb.ru/_races/120325_Or/120530_res.htm',
        split: 'http://o-site.spb.ru/_races/120325_Or/120530_split.htm',
        o_site: '120325_Or',
        bulletin: 'https://o-site.spb.ru/_races/120325_Or/121125_info.htm',
        start: 'ORIENTIR'
    },
    {
        id: 'SPB_20120531_1',
        date: '2012-05-31',
        name: 'Кубок команды 110%, 5 этап',
        o_site: '121025',
        bulletin: 'https://o-site.spb.ru/_races/121025/121025_info.pdf',
        split: 'http://o-site.spb.ru/_races/121025/120531_res.htm',
        start: 'CUP_110'
    },
    {
        id: 'SPB_20120602_1',
        date: '2012-06-02',
        place: 'парк Ново-Знаменка',
        name: 'Чемпионат и Первенство СПб, спринт',
        start: 'SPB_CHAMP',
        res: [
            'https://o-site.spb.ru/_races/120602/120602_res1.htm',
            'https://o-site.spb.ru/_races/120602/120602_res_fin_.pdf',
            'https://o-site.spb.ru/_races/120602/120602_res_.pdf',
            'https://o-site.spb.ru/_races/120602/120602_res2.htm',
            'https://o-site.spb.ru/_races/120602/120602_summa.pdf'
        ],
        split: ['https://o-site.spb.ru/_races/120602/120602_split_1.htm', 'https://o-site.spb.ru/_races/120602/120602_split_2.htm'],
        o_site: '120602',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#108',
        bulletin: 'https://o-site.spb.ru/_races/120602/120602_info3.htm',
        reskeep: 260
    },
    {
        id: 'SPB_20120603_1',
        date: '2012-06-03',
        place: 'Токсово',
        name: 'Чемпионат и Первенство СПб, эстафета',
        start: 'SPB_CHAMP',
        res: ['https://o-site.spb.ru/_races/120603/120603_res.htm', 'https://o-site.spb.ru/_races/120603/120603_res.pdf'],
        split: 'https://o-site.spb.ru/_races/120603/120603_split.htm',
        o_site: '120603',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#107',
        bulletin: 'https://o-site.spb.ru/_races/120603/120603_info2.pdf',
        reskeep: 234
    },
    {
        id: 'SPB_20120607_1',
        date: '2012-06-07',
        name: 'Кубок команды 110%, 6 этап',
        o_site: '121025',
        bulletin: 'https://o-site.spb.ru/_races/121025/121025_info.pdf',
        split: 'http://o-site.spb.ru/_races/121025/120607_res.htm',
        start: 'CUP_110'
    },
    {
        id: 'SPB_20120610_1',
        date: '2012-06-10',
        place: 'Лемболово',
        name: 'Чемпионат и Первенство СПб, лонг',
        start: 'SPB_CHAMP',
        res: ['https://o-site.spb.ru/_races/120610/120610_res.htm', 'https://o-site.spb.ru/_races/120610/120610_res.pdf'],
        split: 'https://o-site.spb.ru/_races/120610/120610_split.htm',
        o_site: '120610',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#109',
        bulletin: 'https://o-site.spb.ru/_races/120610/120610_info3.pdf',
        reskeep: 248,
        map: 'lembolovo_2002',
        maps: './original_maps/starts/other/lembolovo_2012_06_10_omaps.webp'
    },
    {
        id: 'SPB_20120610_2',
        date: '2012-06-10',
        endDate: '2012-06-12',
        place: 'Белое море',
        name: 'Red Fox Adventure Race',
        type: 'MULTI',
        start: 'RFAR',
        region: 'KARELIA'
    },
    {
        id: 'SPB_20120615_1',
        date: '2012-06-15',
        endDate: '2012-06-17',
        place: 'Первомайское',
        name: 'Невский Азимут',
        res: [
            'https://o-site.spb.ru/_races/12061517_NA/120615_res.htm',
            'https://o-site.spb.ru/_races/12061517_NA/120616_res.htm',
            'https://o-site.spb.ru/_races/12061517_NA/120617_res_gand.htm',
            'https://o-site.spb.ru/_races/12061517_NA/120617_res_ut.htm'
        ],
        split: ['https://o-site.spb.ru/_races/12061517_NA/120615_split.htm', 'https://o-site.spb.ru/_races/12061517_NA/120616_split.htm'],
        info: 'XXII многодневные соревнования «Невский Азимут»',
        start: 'NA',
        o_site: '12061517_NA',
        bulletin: 'https://o-site.spb.ru/_races/12061517_NA/12061517_info.htm',
        map: ['na_2012_06_15_pervomayskoe', 'na_2012_pervomayskoe']
    },
    {
        id: 'SPB_20120619_1',
        date: '2012-06-19',
        endDate: '2012-06-24',
        place: 'Первомайское',
        name: 'Фестиваль «Белые Ночи-2012»',
        res: ['https://o-site.spb.ru/_races/12061924/fest-res-official.zip', 'https://o-site.spb.ru/_races/12061924/fest-summ.zip'],
        split: [
            'https://o-site.spb.ru/_races/12061924/fest-1day.htm',
            'https://o-site.spb.ru/_races/12061924/fest-2day.htm',
            'https://o-site.spb.ru/_races/12061924/fest-3day.htm',
            'https://o-site.spb.ru/_races/12061924/fest-4day.htm',
            'https://o-site.spb.ru/_races/12061924/fest-5day.htm',
            'https://o-site.spb.ru/_races/12061924/fest-6day.htm'
        ],
        start: ['WN','YM'],
        o_site: '12061924',
        rg: {
            '19': 'https://o-site.spb.ru/cgi-bin/rg2.php#110',
            '20': 'https://o-site.spb.ru/cgi-bin/rg2.php#111',
            '21': 'https://o-site.spb.ru/cgi-bin/rg2.php#112',
            '22': 'https://o-site.spb.ru/cgi-bin/rg2.php#113',
            '23': 'https://o-site.spb.ru/cgi-bin/rg2.php#114',
            '24': 'https://o-site.spb.ru/cgi-bin/rg2.php#115'
        },
        bulletin: 'https://o-site.spb.ru/_races/12061924/12061924_info.pdf',
        map: ['ym_2012_06_19', 'ym_2012_pervomayskoe_long', 'ym_2012_06_21']
    },
    {
        id: 'SPB_20120623_1',
        date: '2012-06-23',
        name: 'Велорогейн 100х24',
        place: 'Горьковское',
        type: 'ROGAINE',
        reg: 'http://100x24.ru/reg.htm',
        res: 'http://100x24.ru/results.htm',
        bulletin: 'http://100x24.ru/2012/docs/20120624_bull.htm',
        fmt: '3',
        o_site: '120624',
        rg: 'https://rogaine.ru/routegadget/rg2/#63',
        start: '100x24',
        map: 'gladyshevskoe_2012_velo',
        maps: [
            'https://100x24.ru/2012/maps/100x24_2012_mtb.gif'
        ]
    },
    {
        id: 'SPB_20120630_1',
        date: '2012-06-30',
        endDate: '2012-07-01',
        name: 'Приключенческий рогейн Хэппи ХАДЖ',
        place: 'Пальцево',
        type: 'ROGAINE',
        fmt: '24, 8',
        maps: [
            './original_maps/starts/other/paltsevo_happyhudzh_2012_1_omaps.webp',
            './original_maps/starts/other/paltsevo_happyhudzh_2012_2_omaps.webp',
            './original_maps/starts/other/paltsevo_happyhudzh_2012_3_omaps.webp',
            './original_maps/starts/other/paltsevo_happyhudzh_2012_4_omaps.webp'
        ],
        o_site: '120630',
        map: 'paltsevo_2015'
    },
    {
        id: 'SPB_20120708_1',
        date: '2012-07-08',
        place: 'пл.78 км Приозерского направления',
        name: '3 этап Кубка СПб по рогейну',
        type: 'ROGAINE',
        fmt: '3',
        link: 'rogaining.spb.ru',
        o_site: '120708'
    },
    {
        id: 'SPB_20120714_1',
        date: '2012-07-14',
        endDate: '2012-07-15',
        name: 'MatrasOFF Race',
        type: 'MULTI',
        o_site: '120715'
    },
    {
        id: 'SPB_20120715_1',
        date: '2012-07-15',
        place: 'Воейково',
        name: 'Кубок Яркого Мира 2012, 3 этап',
        o_site: '2012CupYM',
        split: 'http://www.o-site.spb.ru/_races/2012CupYM/120715_split.htm',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#116',
        start: 'YM_CUP',
        map: 'voejkovo_2009'
    },
    {
        id: 'SPB_20120721_1',
        date: '2012-07-21',
        name: 'Чемпионат России по рогейну, Горный кросс, 3 этап',
        place: 'Первомайский',
        type: 'ROGAINE',
        start: ['RRC','GORNY_CROSS'],
        o_site: '12072122',
        rg: 'https://rogaine.ru/routegadget/rg2/#65',
        bulletin: [
            // 'http://rrc2012.rogaining.ru/content/view/1/3/'
            // 'http://rrc2012.rogaining.ru/content/view/2/4/'
            // 'http://rrc2012.rogaining.ru/content/view/37/17/'
            // 'http://rrc2012.rogaining.ru/content/view/43/19/'
            'https://o-site.spb.ru/_races/12072122/12072122_info3.htm'
        ],
        map: 'pervomajskoe_rrc_2012',
        link: [
            'http://rrc2012.rogaining.ru/',
            'https://rogaining.ru/rogaine/about-rogaine/rrc-2012',
            'https://rogaining.ru/news/rogaine-news/announcement/325-rrc2012',
            'https://rogaining.ru/news/rogaine-news/announcement/340-rrc2012',
            'https://rogaining.ru/news/rogaine-news/announcement/347-rrc2012',
            'https://rogaining.ru/news/rogaine-news/announcement/372-rrc2012',
            'http://rrc2012.rogaining.ru/content/view/46/2/'
        ],
        res: [
            'http://rrc2012.rogaining.ru/results/results24.htm',
            'http://rrc2012.rogaining.ru/results/results8k.htm',
            'http://rrc2012.rogaining.ru/results/stat_controls.htm',
            'http://rrc2012.rogaining.ru/results/teamresult_0.htm',
            'https://rrc2012.rogaining.ru/results/results3.htm'
        ],
        split: [
            'http://rrc2012.rogaining.ru/results/splits/results24_s.htm',
            'https://rrc2012.rogaining.ru/results/splits/results8k_s.htm',
            'https://rrc2012.rogaining.ru/results/splits/results3_s.htm'
        ],
        maps: ['http://rrc2012.rogaining.ru/download/9rrc_map.jpg'],
        photo: [
            'https://vk.com/album-16993104_160316832',
            'https://vk.com/album-31941981_160399873',
            'https://vk.com/album156678794_160524980',
            'http://fotki.yandex.ru/users/rogaining/album/242137/'
            // 'https://plus.google.com/photos/115478201141686678582/albums/5768821734097288209?authkey=CJj9rMW1zOqQFQ' // недоступна
        ],
        endDate: '2012-07-22',
        coord: [60.392436, 29.726684],
        planner: 'SMRNV_S',
        fmt: '24, 8, 8 вело, 3',
        info: 'Победители: MO (абс.): Алексей Королев, Денис Бареев («Волжские просторы», Н.Новгород) — 335; WO: Наталья Абрамова, Наталья Зимина — 300; XO: Владислав Завьялов, Алёна Акимова — 293. Команд — 83, участников — 172.'
    },
    {
        id: 'SPB_20120722_1',
        date: '2012-07-22',
        place: 'Токсово, оз. Светлое',
        name: 'Кузьмоловские вожди',
        o_site: '120722',
        split: 'https://o-site.spb.ru/_races/120722/120722_res.htm'
    },
    {
        id: 'SPB_20120728_1',
        date: '2012-07-28',
        endDate: '2012-07-29',
        place: 'Воробьёво оз',
        name: 'Три-О-Тлон',
        start: 'TRI_O_TLON',
        type: 'MULTI',
        res: 'https://o-site.spb.ru/_races/tri-o-tlon-2012/TOT_res.zip',
        split: ['https://o-site.spb.ru/_races/tri-o-tlon-2012/TOT_res.zip', 'https://o-site.spb.ru/_races/tri-o-tlon-2012/TOT_split.zip'],
        photo: 'http://o-site.spb.ru/gallery.php?id=gallery_TOT2012_IS',
        info: 'Старейшая мультиспортивная гонка в России: в 2012-м году исполнится 10 лет со дня первого Три-О-Тлона, состоявшегося в августе 2002-го года. Классическая мультигонка по набору дисциплин: треккинг, велоориентирование, байдарка, верёвочные этапы. Нас поддерживают: Альпина Спортивная Линия Red Fox & Inov8 Яркий Мир SkiTent Спортсистем Альпиндустрия Эксперты Приключений Информационная поддержка: O-site x-race.info adventureraces.ru carabin.ru',
        o_site: 'tri-o-tlon-2012',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#117',
        map: 'vorobjevo_bn_2013'
    },
    {
        id: 'SPB_20120805_1',
        date: '2012-08-05',
        name: 'Ориентир-6',
        start: 'ORIENTIR',
        res: 'http://o-site.spb.ru/_races/120325_Or/120805_res.htm',
        split: 'http://o-site.spb.ru/_races/120325_Or/120805_split.htm',
        o_site: '120325_Or',
        bulletin: 'https://o-site.spb.ru/_races/120325_Or/121125_info.htm'
    },
    {
        id: 'SPB_20120811_1',
        date: '2012-08-11',
        place: 'Ягодное',
        name: 'Кубок Яркого Мира 2012, 4 этап',
        o_site: '2012CupYM',
        split: 'http://www.o-site.spb.ru/_races/2012CupYM/120811_split.htm',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#118',
        start: 'YM_CUP'
    },
    {
        id: 'SPB_20120812_1',
        date: '2012-08-12',
        place: 'Ягодное',
        name: 'Кубок Яркого Мира 2012, 5 этап',
        o_site: '2012CupYM',
        split: 'http://www.o-site.spb.ru/_races/2012CupYM/120812_split.htm',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#119',
        start: 'YM_CUP'
    },
    {
        id: 'SPB_20120819_1',
        date: '2012-08-19',
        name: 'Ориентир-7',
        start: 'ORIENTIR',
        res: 'http://o-site.spb.ru/_races/120325_Or/120819_res.htm',
        split: 'http://o-site.spb.ru/_races/120325_Or/120819_split.htm',
        o_site: '120325_Or',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#120',
        bulletin: 'https://o-site.spb.ru/_races/120325_Or/121125_info.htm'
    },
    {
        id: 'SPB_20120825_1',
        date: '2012-08-25',
        place: 'Токсово',
        name: 'РОГЕЙН-110',
        type: 'ROGAINE',
        res: ['https://o-site.spb.ru/_races/120825/120825_res.pdf', 'https://o-site.spb.ru/_races/120825/120825_split.htm'],
        start: 'ROGAINE_110',
        o_site: '120825',
        bulletin: 'https://o-site.spb.ru/_races/120825/120825_info2.pdf'
    },
    {
        id: 'SPB_20120825_2',
        date: '2012-08-25',
        endDate: '2012-08-26',
        place: '20 км от Выборга',
        name: 'PiterHappening',
        type: 'MULTI',
        o_site: '120826'
    },
    {
        id: 'SPB_20120826_1',
        date: '2012-08-26',
        place: 'Комарово',
        name: 'Зелёный Змей',
        res: 'https://o-site.spb.ru/_races/120826_zz/120826_res.htm',
        info: 'XXVI традиционный старт КСО Азимут по специальным правилам',
        start: 'GS',
        o_site: '120826_zz',
        bulletin: 'https://o-site.spb.ru/_races/120826_zz/120826_info.htm'
    },
    {
        id: 'SPB_20120901_1',
        date: '2012-09-01',
        place: 'оз Пасторское',
        name: 'Кубок Яркого Мира 2012, 6 этап',
        o_site: '2012CupYM',
        split: 'http://www.o-site.spb.ru/_races/2012CupYM/120901_split.htm',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#122',
        start: 'YM_CUP',
        map: 'pastorskoe_mednoe_2009'
    },
    {
        id: 'SPB_20120902_1',
        date: '2012-09-02',
        place: 'оз Пасторское',
        name: 'Кубок Яркого Мира 2012, 7 этап',
        o_site: '2012CupYM',
        split: 'http://www.o-site.spb.ru/_races/2012CupYM/120902_split.htm',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#123',
        start: 'YM_CUP',
        map: 'pastorskoe_mednoe_2009'
    },
    {
        id: 'SPB_20120905_1',
        date: '2012-09-05',
        name: 'Ориентир-8',
        res: 'http://o-site.spb.ru/_races/120325_Or/120905_res.htm',
        split: 'http://o-site.spb.ru/_races/120325_Or/120905_split.htm',
        start: 'ORIENTIR',
        o_site: '120325_Or',
        bulletin: 'https://o-site.spb.ru/_races/120325_Or/121125_info.htm'
    },
    {
        id: 'SPB_20120908_1',
        date: '2012-09-08',
        name: 'Горный кросс, 4 этап',
        link: 'gornycross.narod.ru',
        type: 'ROGAINE',
        start: 'GORNY_CROSS'
    },
    {
        id: 'SPB_20120909_1',
        date: '2012-09-09',
        place: 'Орехово',
        name: 'Чемпионат и Первенство СПб Общий старт',
        start: 'SPB_CHAMP',
        res: ['https://o-site.spb.ru/_races/120909/120909_res_all.htm', 'https://o-site.spb.ru/_races/120909/120909_res.pdf'],
        split: 'https://o-site.spb.ru/_races/120909/120909_split_all.htm',
        o_site: '120909',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#124',
        bulletin: 'https://o-site.spb.ru/_races/120909/120909_info4.htm',
        map: 'orekhovo_rakitinskoe_2004'
    },
    {
        id: 'SPB_20120912_1',
        date: '2012-09-12',
        name: 'Ориентир-9',
        res: 'http://o-site.spb.ru/_races/120325_Or/120912_res.htm',
        split: 'http://o-site.spb.ru/_races/120325_Or/120912_split.htm',
        start: 'ORIENTIR',
        o_site: '120325_Or',
        bulletin: 'https://o-site.spb.ru/_races/120325_Or/121125_info.htm'
    },
    {
        id: 'SPB_20120913_1',
        date: '2012-09-13',
        name: 'Кубок команды 110%, 7 этап',
        o_site: '121025',
        bulletin: 'https://o-site.spb.ru/_races/121025/121025_info.pdf',
        split: 'http://o-site.spb.ru/_races/121025/120913_res.htm',
        start: 'CUP_110'
    },
    {
        id: 'SPB_20120915_1',
        date: '2012-09-15',
        place: 'Лемболово',
        name: 'Золотые кольца',
        res: 'https://o-site.spb.ru/_races/120915_ZK/120915_res.htm',
        split: 'https://o-site.spb.ru/_races/120915_ZK/120915_split.htm',
        info: 'Золотые кольца (Свадебные). Традиционные командные соревнования семейных пар и пар по интересам.',
        start: 'WEDDING',
        o_site: '120915_ZK',
        bulletin: 'https://o-site.spb.ru/_races/120915_ZK/120915_info.htm',
        map: 'lembolovo_2002'
    },
    {
        id: 'SPB_20120915_2',
        date: '2012-09-15',
        place: 'Зеленогорск',
        name: 'Чемпионат СПб по велоориентированию',
        start: 'SPB_CHAMP',
        type: 'VELO',
        res: [
            'https://o-site.spb.ru/_races/120915/120915_res_midl.pdf',
            'https://o-site.spb.ru/_races/120915/120915_res_sprint.htm',
            'https://o-site.spb.ru/_races/120915/120915_res_sprint.pdf'
        ],
        split: 'https://o-site.spb.ru/_races/120915/120915_split_sprint.htm',
        o_site: '120915',
        rg: {
            'спринт': 'https://o-site.spb.ru/cgi-bin/rg2.php#125',
            'классика': 'https://o-site.spb.ru/cgi-bin/rg2.php#126'
        },
        bulletin: 'https://o-site.spb.ru/_races/120915/120915_info2.pdf'
    },
    {
        id: 'SPB_20120915_3',
        date: '2012-09-15',
        place: 'Будогощь',
        name: 'Кубок Ленинградской области, 5 этап Кубка Ассоциации рогейна СПб',
        fmt: '6',
        link: 'rogaining.spb.ru',
        type: 'ROGAINE'
    },
    {
        id: 'SPB_20120916_1',
        date: '2012-09-16',
        place: 'Лемболово',
        fmt: 'классика50',
        name: 'Открытое п-во КСО Азимут',
        reg: 'http://o-reg.spb.ru',
        res: 'https://o-site.spb.ru/_races/120916_Az/120916_res.htm',
        split: 'https://o-site.spb.ru/_races/120916_Az/120916_split.htm',
        logo: 'azimut.gif',
        o_site: '120916_Az',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#127',
        bulletin: 'https://o-site.spb.ru/_races/120916_Az/120916_info2.htm',
        map: 'lembolovo_2002'
    },
    {
        id: 'SPB_20120916_2',
        date: '2012-09-16',
        place: 'Будогощь, б/о Мечта',
        name: 'Чемпионат и пер-во ЛО по велоориентированию',
        start: 'LO_CHAMP',
        type: 'VELO',
        o_site: '120916',
        map: 'budogosch_mechta_2005'
    },
    {
        id: 'SPB_20120919_1',
        date: '2012-09-19',
        place: 'ул Сикейроса',
        split: 'http://o-site.spb.ru/_races/121013/120919_split.htm',
        name: 'Sprint Tour Spb',
        start: 'SPRINT_TOUR',
        map: 'school_101_2011'
    },
    {
        id: 'SPB_20120920_1',
        date: '2012-09-20',
        name: 'Кубок команды 110%, 8 этап',
        o_site: '121025',
        bulletin: 'https://o-site.spb.ru/_races/121025/121025_info.pdf',
        split: 'http://o-site.spb.ru/_races/121025/120920_res.htm',
        start: 'CUP_110'
    },
    {
        id: 'SPB_20120922_1',
        date: '2012-09-22',
        place: 'Лемболово',
        name: 'Критериум-26',
        reg: 'http://o-reg.spb.ru',
        res: 'https://o-site.spb.ru/_races/120922_Cr/120922_res.xls',
        split: [
            'https://o-site.spb.ru/_races/120922_Cr/120922_split1.htm',
            'https://o-site.spb.ru/_races/120922_Cr/120922_split2.htm',
            'https://o-site.spb.ru/_races/120922_Cr/120922_split3.htm',
            'https://o-site.spb.ru/_races/120922_Cr/120922_split4.htm'
        ],
        info: 'Традиционные соревнования по ориентированию в заданном направлении по спец. правилам (дистанция в виде суммы ннескольких коротких петель).',
        o_site: '120922_Cr',
        bulletin: 'https://o-site.spb.ru/_races/120922_Cr/120922_info.htm'
    },
    {
        id: 'SPB_20120922_2',
        date: '2012-09-22',
        name: 'Открытое Пер-во Калининского р-на',
        place: 'шк №156',
        res: 'https://o-site.spb.ru/_races/120922/120922_res.htm',
        split: 'https://o-site.spb.ru/_races/120922/120922_split.htm',
        o_site: '120922',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#128',
        bulletin: 'https://o-site.spb.ru/_races/120922/120922_info2.htm',
        map: 'school_156_2013'
    },
    {
        id: 'SPB_20120923_1',
        date: '2012-09-23',
        place: 'Симагино-Огоньки',
        name: 'Классика Белых Ночей',
        res: 'https://o-site.spb.ru/_races/120923/120923_res.htm',
        split: 'https://o-site.spb.ru/_races/120923/120923_split.htm',
        owner: 'WN',
        o_site: '120923',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#129',
        bulletin: 'https://o-site.spb.ru/_races/120923/120923_info2.htm'
    },
    {
        id: 'SPB_20120926_1',
        date: '2012-09-26',
        name: 'Sprint Tour SPb, 2 этап',
        res: 'http://o-site.spb.ru/_races/121013/120926_res.htm',
        split: 'http://o-site.spb.ru/_races/121013/120926_split.htm',
        o_site: '121013',
        start: 'SPRINT_TOUR'
    },
    {
        id: 'SPB_20120927_1',
        date: '2012-09-27',
        place: 'Молодёжное, ДОЛ Заря',
        name: 'Слёт школьных спортивных клубов. Игра на местности.',
        type: 'FUN',
        map: 'molodezhnoe_zarya_2012'
    },
    {
        id: 'SPB_20120927_2',
        date: '2012-09-27',
        name: 'Кубок команды 110%, 9 этап',
        o_site: '121025',
        bulletin: 'https://o-site.spb.ru/_races/121025/121025_info.pdf',
        split: 'http://o-site.spb.ru/_races/121025/120927_res.htm',
        start: 'CUP_110'
    },
    {
        id: 'SPB_20121001_1',
        date: '2012-09-28', // !
        endDate: '2012-10-01', // !
        place: 'Зеркальный',
        name: 'Старты в Зеркальном',
        res: 'https://o-site.spb.ru/_races/120928/120928-1001_res.zip',
        o_site: '120928',
        bulletin: 'https://o-site.spb.ru/_races/120928/120928_info1-2.htm',
        map: 'zerkalny_2002'
    },
    {
        id: 'SPB_20120929_1',
        date: '2012-09-29',
        endDate: '2012-09-30',
        place: 'Орехово',
        name: 'Чемпионат и Первенство Ленинградской области',
        start: 'LO_CHAMP',
        res: ['https://o-site.spb.ru/_races/12092829/120929_res.pdf', 'https://o-site.spb.ru/_races/12092829/120930_res.pdf'],
        split: ['https://o-site.spb.ru/_races/12092829/120929_split1.htm', 'https://o-site.spb.ru/_races/12092829/120930_split.htm'],
        o_site: '12092829',
        bulletin: 'https://o-site.spb.ru/_races/12092829/12092930_info.pdf',
        map: 'orekhovo_rakitinskoe_2004'
    },
    {
        id: 'SPB_20120929_2',
        date: '2012-09-29',
        place: 'Сапёрное',
        name: 'BikeAdventure',
        type: ['ROGAINE', 'VELO'],
        link: 'https://vk.com/bikeadventure',
        res: [
            'https://www.bikeadventure.ru/arhiv/arhiv-2012-2.php',
            'https://www.bikeadventure.ru/upload/files/arhiv-2012-2/bal2012.html'
        ],
        map: 'sapernoe_ba_2012',
        start: 'BA',
        maps: [
            'https://www.bikeadventure.ru/upload/files/arhiv-2012-2/bal12.png'
        ],
        split: 'https://www.bikeadventure.ru/upload/files/arhiv-2012-2/bal2012s.html',
        photo: 'https://www.bikeadventure.ru/photo-gallery/?PAGE_NAME=section&SECTION_ID=2',
    },
    {
        id: 'SPB_20120929_3',
        date: '2012-09-29',
        place: 'Лосево',
        name: 'Осенний марш-бросок',
        type: 'TOURISM',
        start: 'MB',
        map: 'losevo_2012',
        maps: [
            'https://kandid.ru/maps12/map_omb12.gif'
        ]
    },
    {
        id: 'SPB_20120930_1',
        date: '2012-09-30',
        place: 'Зеркальный, оз Тарасовское',
        name: 'Чемпионат СПб - марафон, Марафон На Холмах Яппиля',
        start: 'SPB_CHAMP',
        res: ['https://o-site.spb.ru/_races/120930/120930_res.htm', 'https://o-site.spb.ru/_races/120930/120930_rez.pdf'],
        split: 'https://o-site.spb.ru/_races/120930/120930_split.htm',
        o_site: '120930',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#130',
        o_gps: {
            'М': 9,
            'Ж': 10
        },
        bulletin: 'https://o-site.spb.ru/_races/120930/120930_info3.pdf',
        map: 'yappilya_tarasovskoe_2024'
    },
    {
        id: 'SPB_20121003_1',
        date: '2012-10-03',
        name: 'Sprint Tour SPb, 3 этап',
        res: 'http://o-site.spb.ru/_races/121013/121003_res.htm',
        split: 'http://o-site.spb.ru/_races/121013/121003_split.htm',
        o_site: '121013',
        start: 'SPRINT_TOUR'
    },
    {
        id: 'SPB_20121004_1',
        date: '2012-10-04',
        name: 'Кубок команды 110%, 10 этап',
        o_site: '121025',
        bulletin: 'https://o-site.spb.ru/_races/121025/121025_info.pdf',
        split: 'http://o-site.spb.ru/_races/121025/121004_res.htm',
        start: 'CUP_110'
    },
    {
        id: 'SPB_20121006_1',
        date: '2012-10-06',
        place: 'Орехово',
        name: 'Вело-О на Велопитере',
        type: 'VELO',
        res: 'http://velopiter.spb.ru/fest12/mtbo-fin.htm',
        fmt: 'классическая дистанция, заданное направление',
        o_site: '121006'
    },
    {
        id: 'SPB_20121006_2',
        date: '2012-10-06',
        name: 'Горный кросс-32',
        place: 'Зеленогорск, Рощино',
        map: 'zelenogorsk_gk_2009',
        type: 'ROGAINE',
        fmt: '6, 3',
        start: 'GORNY_CROSS',
        o_site: '121006GK',
        bulletin: 'https://o-site.spb.ru/_races/121006GK/GK121006_info.pdf',
        split: 'https://o-site.spb.ru/_races/121006GK/121006GK_res.zip'
    },
    {
        id: 'SPB_20121007_1',
        date: '2012-10-07',
        place: 'Ильичёво, 103-я высота',
        name: 'Чемпионат и Первенство СПб, средняя дистанция',
        start: 'SPB_CHAMP',
        res: 'https://o-site.spb.ru/_races/121007/121007_prot.pdf',
        split: 'https://o-site.spb.ru/_races/121007/121007_split.htm',
        video: 'http://youtu.be/o9hg5vGSgjI',
        o_site: '121007',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#131',
        reskeep: 227,
        map: 'ilichevo_gorki_2012'
    },
    {
        id: 'SPB_20121011_1',
        date: '2012-10-11',
        place: 'ГОУ СОШ #339, ул Дыбенко, 12-2',
        name: 'Кубок школьного двора',
        res: 'https://o-site.spb.ru/_races/121011/121011_res.htm',
        split: 'https://o-site.spb.ru/_races/121011/121011_split.htm',
        o_site: '121011',
        bulletin: 'https://o-site.spb.ru/_races/121011/121011_info.htm',
        maps: [
            'https://o-site.spb.ru/_races/121011/121011_map.jpg'
        ]
    },
    {
        id: 'SPB_20121011_2',
        date: '2012-10-11',
        name: 'Кубок команды 110%, 11 этап',
        o_site: '121025',
        bulletin: 'https://o-site.spb.ru/_races/121025/121025_info.pdf',
        split: 'http://o-site.spb.ru/_races/121025/121011_res.htm',
        start: 'CUP_110'
    },
    {
        id: 'SPB_20121012_1',
        date: '2012-10-12',
        name: 'Памяти Николая Иванова',
        place: 'Токсово',
        res: 'https://o-site.spb.ru/_races/121012/121012_res.htm',
        split: 'https://o-site.spb.ru/_races/121012/121012_split.htm',
        o_site: '121012',
        bulletin: 'https://o-site.spb.ru/_races/121012/121012_info.pdf'
    },
    {
        id: 'SPB_20121013_1',
        date: '2012-10-13',
        name: 'Sprint Tour Spb',
        place: 'Литейный пр',
        link: 'https://swann74.livejournal.com/49881.html',
        res: 'http://o-site.spb.ru/_races/121013/121013_res.htm',
        split: 'http://o-site.spb.ru/_races/121013/121013_split.xls',
        start: 'SPRINT_TOUR',
        o_site: '121013'
    },
    {
        id: 'SPB_20121013_2',
        date: '2012-10-13',
        // endDate: '2012-10-14',
        place: 'Лемболово',
        name: 'Ночные соревнования памяти А.Окинчица',
        res: 'https://o-site.spb.ru/_races/121013_Ok/121014_res.htm',
        split: 'https://o-site.spb.ru/_races/121013_Ok/121014_split.htm',
        info: 'XLI НОЧНЫЕ СОРЕВНОВАНИЯ ПО СПОРТИВНОМУ ОРИЕНТИРОВАНИЮ ТУРИСТОВ САНКТ-ПЕТЕРБУРГА И ЛЕНИНГРАДСКОЙ ОБЛАСТИ ПАМЯТИ АНАТОЛИЯ ОКИНЧИЦА',
        start: 'OKINCHITSA',
        o_site: '121013_Ok',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#132',
        map: 'lembolovo_2002'
    },
    {
        id: 'SPB_20121017_1',
        date: '2012-10-17',
        place: 'парк Академика Сахарова',
        name: 'Первенство учащихся Калининского района по парковому ориентированию',
        res: 'https://o-site.spb.ru/_races/121017/121017_res.htm',
        split: 'https://o-site.spb.ru/_races/121017/121017_split.htm',
        info: 'Старт соревнований открытый – с 14.15 до 16.30 ориентирование по выбору. Дополнительно введена группа (OPEN) для участников не вошедших в положение. Для данных соревнований нарисована новая карта парка Академика Сахарова.',
        o_site: '121017',
        map: 'sakharova_2015'
    },
    {
        id: 'SPB_20121018_1',
        date: '2012-10-18',
        name: 'Кубок команды 110%, 12 этап',
        o_site: '121025',
        bulletin: 'https://o-site.spb.ru/_races/121025/121025_info.pdf',
        split: 'http://o-site.spb.ru/_races/121025/121018_res.htm',
        start: 'CUP_110'
    },
    {
        id: 'SPB_20121020_1',
        date: '2012-10-20',
        endDate: '2012-10-21',
        place: 'Выборг',
        name: 'Золотая Осень',
        link: 'https://swann74.livejournal.com/50643.html',
        res: ['https://o-site.spb.ru/_races/12102021/121020_res.htm', 'https://o-site.spb.ru/_races/12102021/121021_res.htm'],
        split: ['https://o-site.spb.ru/_races/12102021/121020_split.htm', 'https://o-site.spb.ru/_races/12102021/121021_split.htm'],
        video: 'https://www.youtube.com/watch?v=ONRgfh2ptn0',
        owner: 'VYBORG',
        o_site: '12102021',
        rg: {
            'спринт': 'https://o-site.spb.ru/cgi-bin/rg2.php#133',
            'классика': 'https://o-site.spb.ru/cgi-bin/rg2.php#134'
        }
    },
    {
        id: 'SPB_20121025_1',
        date: '2012-10-25',
        name: 'Кубок команды 110%, 13 этап',
        place: 'Кавголово',
        start: 'CUP_110',
        o_site: '121025',
        bulletin: 'https://o-site.spb.ru/_races/121025/121025_info.pdf',
        split: [
            'http://o-site.spb.ru/_races/121025/120419_res.htm',
            'https://o-site.spb.ru/_races/121025/121025_split.htm',
            'https://o-site.spb.ru/_races/121025/121025_res.htm'
        ]
    },
    {
        id: 'SPB_20121027_1',
        date: '2012-10-27',
        place: 'Зеленогорск',
        name: 'Петербургская осень',
        reg: 'http://o-reg.spb.ru',
        res: 'https://o-site.spb.ru/_races/121027_Az/121027_res.htm',
        split: 'https://o-site.spb.ru/_races/121027_Az/121027_split.htm',
        o_site: '121027_Az',
        bulletin: 'https://o-site.spb.ru/_races/121027_Az/121027_info2.htm',
        start: 'SPB_AUTUMN'
    },
    {
        id: 'SPB_20121027_2',
        date: '2012-10-27',
        place: 'Осиновая Роща',
        name: 'ХЭЛОУИН',
        res: 'https://o-site.spb.ru/_races/121027/121027_res.htm',
        split: 'https://o-site.spb.ru/_races/121027/121027_split.htm',
        info: 'Цели и задачи: поднятие креативности у судей и участников, создание положительного настроя на восстановительный период после тяжёлого летнего сезона, борьба с тёмными силами, суевериями и мракобесиями, за спортивный образ жизни в ночных условиях.',
        o_site: '121027',
        bulletin: 'https://o-site.spb.ru/_races/121027/121027_info2.htm',
        map: 'osinovaja_roscha_2018'
    },
    {
        id: 'SPB_20121028_1',
        date: '2012-10-28',
        name: 'Кубок Яркого Мира 2012',
        place: 'Первомайское, Тайвань',
        start: 'YM_CUP',
        o_site: '2012CupYM',
        split: 'http://www.o-site.spb.ru/_races/2012CupYM/121028_split.htm',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#135',
        map: 'pervomayskoe_2021'
    },
    {
        id: 'SPB_20121028_2',
        date: '2012-10-28',
        place: 'Щеглово',
        name: 'Соревнования Памяти Димы Лисового',
        res: ['https://o-site.spb.ru/_races/121028_/121028_OR_res.htm', 'https://o-site.spb.ru/_races/121028_/121028_TUR_res.htm'],
        split: ['https://o-site.spb.ru/_races/121028_/121028_OR_split.htm', 'https://o-site.spb.ru/_races/121028_/121028_TUR_split.htm'],
        o_site: '121028_',
        map: 'scheglovo_1987'
    },
    {
        id: 'SPB_20121030_1',
        date: '2012-10-30',
        name: 'Спартакиада школ-интернатов для детей с нарушением слуха',
        place: 'шк №31',
        publish: 'https://o-site.spb.ru/race.php?id=121030',
        res: 'https://o-site.spb.ru/_races/121030/121030_res.pdf',
        o_site: '121030',
        maps: [
            'https://o-site.spb.ru/_races/121030/121030_karta.jpg'
        ]
    },
    {
        id: 'SPB_20121102_1',
        date: '2012-11-02',
        place: 'Цвелодубово',
        name: '6 этап Кубка Ассоциации рогейна СПб',
        fmt: '24',
        link: 'rogaining.spb.ru',
        type: 'ROGAINE'
    },
    {
        id: 'SPB_20121103_1',
        date: '2012-11-03',
        place: 'Цвелодубово',
        name: 'Кубок СПб по рогейну, 3 часа',
        type: 'ROGAINE',
        fmt: '3',
        o_site: '121103'
    },
    {
        id: 'SPB_20121103_2',
        date: '2012-11-03',
        place: 'Петяярви',
        name: 'Осенний марафон',
        reg: 'http://o-reg.spb.ru',
        res: 'https://o-site.spb.ru/_races/121103_Az/121103_res.htm',
        split: 'https://o-site.spb.ru/_races/121103_Az/121103_split.htm',
        info: 'Традиционный осенний старт КСО "Азимут" на удлинённой дистанции',
        o_site: '121103_Az',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#136',
        bulletin: 'https://o-site.spb.ru/_races/121103_Az/121103_info2.htm',
        start: 'AUTUMN_MARATHON'
    },
    {
        id: 'SPB_20121104_1',
        date: '2012-11-04',
        endDate: '2012-11-05',
        place: 'Мичуринское',
        name: 'Чемпионат и Первенство ЛО',
        start: 'LO_CHAMP',
        res: 'https://o-site.spb.ru/_races/12110405/12110405_res_official.zip',
        split: ['https://o-site.spb.ru/_races/12110405/121104_split.htm', 'https://o-site.spb.ru/_races/12110405/121105_split.htm'],
        o_site: '12110405',
        bulletin: 'https://o-site.spb.ru/_races/12110405/12110405_info.htm'
    },
    {
        id: 'SPB_20121104_2',
        date: '2012-11-04',
        endDate: '2012-11-11',
        place: 'Мичуринское',
        name: 'УТС в Мечте',
        res: 'https://o-site.spb.ru/_races/12110411/URS_res.zip',
        split: 'https://o-site.spb.ru/_races/12110411/URS_res.zip',
        o_site: '12110411',
        bulletin: 'https://o-site.spb.ru/_races/12110411/12110411_info.htm'
    },
    {
        id: 'SPB_20121110_1',
        date: '2012-11-10',
        place: 'Цвелодубово-Первомайское',
        name: 'Кубок СПб по рогейну, 8 часов',
        type: 'ROGAINE',
        res: 'http://o-time.ru/images/all/w12/rgn_6_8.htm',
        o_site: '121110'
    },
    {
        id: 'SPB_20121110_2',
        date: '2012-11-10',
        place: 'Лемболово',
        name: 'Соревнования по велоориентированию памяти Бориса Панкратьева',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/121110_MTBO/121110_res.htm',
        split: 'https://o-site.spb.ru/_races/121110_MTBO/121110_split.htm',
        o_site: '121110_MTBO',
        map: 'lembolovo_russia_2007'
    },
    {
        id: 'SPB_20121118_1',
        date: '2012-11-18',
        place: 'Пискаревский парк',
        name: 'Кубок СПб по парковому ориентированию «Снежная Тропа», 1 этап',
        start: 'SNOW_WAY',
        res: 'http://o-site.spb.ru/_races/121118_tropa/121118_res_2.pdf',
        split: 'http://o-site.spb.ru/_races/121118_tropa/121118_SPLIT.htm',
        o_site: '121118_tropa',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#137',
        bulletin: 'https://o-site.spb.ru/_races/121118_tropa/130317_info_3.html',
        map: 'piskarevsky_2012'
    },
    {
        id: 'SPB_20121124_1',
        date: '2012-11-24',
        place: 'Зеленогорск',
        map: 'zelenogorsk_gk_2009',
        name: 'Горный кросс-33',
        type: 'ROGAINE',
        res: 'https://o-site.spb.ru/_races/121124/121124_res.zip',
        split: 'https://o-site.spb.ru/_races/121124/121124_split.htm',
        start: 'GORNY_CROSS',
        o_site: '121124',
        bulletin: 'https://o-site.spb.ru/_races/121124/121124_info3.pdf'
    },
    {
        id: 'SPB_20121125_1',
        date: '2012-11-25',
        place: 'Сосновка',
        name: 'Ориентир НатАлка',
        res: 'https://o-site.spb.ru/_races/120325_Or/121125_res_.htm',
        split: 'https://o-site.spb.ru/_races/120325_Or/121125_split_.htm',
        o_site: '120325_Or',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#138',
        bulletin: 'https://o-site.spb.ru/_races/120325_Or/121125_info.htm',
        map: 'sosnovka_2011',
        start: 'NATALKA'
    },
    {
        id: 'SPB_20121125_2',
        date: '2012-11-25',
        place: 'Токсово',
        name: 'Всеволожская тропа, 1 этап',
        start: 'VSEVOLOZHSK_WAY',
        o_site: '130407',
        split: 'http://www.o-site.spb.ru/_races/130407/121125_res1.pdf'
    },
    {
        id: 'SPB_20121208_1',
        date: '2012-12-08',
        place: 'Эколого-биологический центр, Крестовский пр, 19',
        name: 'Вечер встречи ориентировщиков',
        info: 'Традиционный вечер встречи по итогам летнего сезона 2012. Организатор: Федерация спортивного ориентирования Санкт-Петербурга Проходит при поддержке: РедФокс, INOV8 Экипировочного центра «ОХТА» Сети магазинов Яркий Мир Санкт-Петербургского городского Дворца творчества юных В программе: награждение за Sprint Tour Spb, приз от клуба Северный Ветер и компании РедФокс спортсмену и тренеру (НЕ представляющих клуб СВ), особо отличившимся в прошедшем летнем сезоне, награждение за летнее Первенство СПб 2012 (детские группы - эстафета, масс-старт; ветеранские группы - спринт, эстафета, лонг, масс-старт), награждение по итогам летнего Кубка СПб и ЛО в личном и клубном зачётах. Начало вечера: в 17:00 Все пришедшие на вечер, смогут принять участие в лотерее, в которой будут разыграны ценные призы от компаний Яркий Мир и Экипировочного центра «ОХТА». Внимание! С собой необходимо иметь сменную обувь или бахилы!',
        o_site: '121208'
    },
    {
        id: 'SPB_20121209_1',
        date: '2012-12-09',
        place: 'Парк Муринский',
        name: 'Кубок СПб по парковому ориентированию «Снежная Тропа», 2 этап',
        start: 'SNOW_WAY',
        res: 'http://o-site.spb.ru/_races/121118_tropa/121209_res2.pdf',
        split: 'http://o-site.spb.ru/_races/121118_tropa/121209_split.htm',
        o_site: '121118_tropa',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#139',
        o_gps: 15,
        bulletin: 'https://o-site.spb.ru/_races/121118_tropa/130317_info_3.html',
        map: 'murinsky_sampo_2012'
    },
    {
        id: 'SPB_20121215_1',
        date: '2012-12-15',
        place: 'Юкки, ул Школьная, 14',
        name: 'Юкковский Лабиринт',
        res: 'https://o-site.spb.ru/_races/121215/121215_res.htm',
        info: 'Соревнования по ориентированию в закрытом помещении. Группы: 8,10,12,14, OPEN',
        o_site: '121215',
        bulletin: 'https://o-site.spb.ru/_races/121215/121215_info.htm'
    },
    {
        id: 'SPB_20121216_1',
        date: '2012-12-16',
        name: 'Открытие зимнего сезона 2012-13',
        type: 'SKI',
        place: 'Рощино',
        publish: 'https://o-site.spb.ru/race.php?id=121216_2',
        res: 'https://o-site.spb.ru/_races/121216_2/121216_res.htm',
        split: 'https://o-site.spb.ru/_races/121216_2/121216_split.htm',
        o_site: '121216_2',
        bulletin: 'https://o-site.spb.ru/_races/121216_2/20121216%20info_2.htm',
        maps: [
            'https://o-site.spb.ru/_races/121216_2/121216_map.gif'
        ]
    },
    {
        id: 'SPB_20121216_2',
        date: '2012-12-16',
        place: 'Невская Дубровка',
        name: 'Всеволожская тропа, 2 этап',
        start: 'VSEVOLOZHSK_WAY',
        res: 'http://www.o-site.spb.ru/_races/130407/121216_res.htm',
        split: 'http://www.o-site.spb.ru/_races/130407/121216_split.htm',
        o_site: '130407',
        map: 'nevskaya_dubrovka_2003'
    },
    {
        id: 'SPB_20121222_1',
        date: '2012-12-22',
        place: 'Юкки',
        name: 'Новогодний рогейн',
        type: 'ROGAINE',
        video: 'https://www.youtube.com/watch?v=XZS2U_ivM8Y'
    },
    {
        id: 'SPB_20121223_1',
        date: '2012-12-23',
        place: 'Юкки',
        name: 'Новогодняя Эстафета',
        type: 'SKI',
        res: 'http://o-time.ru/images/all/w12/nyrelay2013.pdf',
        o_site: '121223',
        maps: [
            'http://o-time.ru/images/all/w12/nyrelay2013.jpg'
        ]
    },
    {
        id: 'SPB_20121223_2',
        date: '2012-12-23',
        place: 'Всеволожск',
        name: 'Приз Деда Мороза',
        o_site: '121223_DMP',
        bulletin: 'https://o-site.spb.ru/_races/121223_DMP/121223_info.pdf',
        split: 'https://o-site.spb.ru/_races/121223_DMP/121223dmp_split.htm',
        map: 'vsevolozhsk_rumbolovo_2014'
    }
];
