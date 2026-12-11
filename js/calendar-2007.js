let events2007 = [
    {
        id: 'SPB_20070107_1',
        date: '2007-01-07',
        place: 'Ильичёво',
        name: 'Кубок Ленинградской Области',
        type: 'SKI',
        info: 'Кубок Ленинградской Области 2 (областной) Этап III Зимней Спартакиады уч-ся РФ Кубок Центра ЛАДОГА',
        o_site: '070107',
        bulletin: 'https://o-site.spb.ru/_races/070107/ladogaskio.htm',
        map: 'zelenogorsk_chernye_winter'
    },
    {
        id: 'SPB_20070108_1',
        date: '2007-01-08',
        place: 'Ильичёво',
        name: 'Кубок Центра ЛАДОГА, 2 этап',
        type: 'SKI',
        o_site: '070108',
        bulletin: 'https://o-site.spb.ru/_races/070108/ladogafooto.htm',
        map: 'zelenogorsk_chernye_winter'
    },
    {
        id: 'SPB_20070114_1',
        date: '2007-01-14',
        place: 'Ильичёво',
        name: 'Пер-во ЛО среди обучающихся в МОУ ДОД',
        start: 'LO_CHAMP',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/070114_LO/070114_res.zip',
        info: 'Первенство Ленинградской области среди обучающихся в МОУ ДОД ЛО, Кубок Ленинградской области',
        o_site: '070114_LO',
        map: 'zelenogorsk_chernye_winter'
    },
    {
        id: 'SPB_20070114_2',
        date: '2007-01-14',
        place: 'Кузьмоловский',
        name: 'Всеволожские Вести',
        type: 'SKI',
        res: 'http://o-time.ru',
        info: 'XXVIII соревнования по спортивному ориентированию Всеволожские Вести',
        start: 'VSEV_VESTI',
        o_site: '070114_vv',
        maps: [
            'http://o-time.ru/images/all/w07/vv.gif'
        ]
    },
    {
        id: 'SPB_20070121_1',
        date: '2007-01-21',
        place: 'Сосновая поляна',
        name: 'Снежная тропа, 4 этап',
        start: 'SNOW_WAY',
        res: 'https://o-site.spb.ru/_races/070121/tropa_sum4et.zip',
        split: 'https://o-site.spb.ru/_races/070121/result.zip',
        info: 'Многоэтапные соревнования по парковому ориентированию бегом на заснеженном грунте.',
        o_site: '070121',
        bulletin: 'https://o-site.spb.ru/_races/070121/info.htm',
        map: 'sosnovaya_poljana_2015'
    },
    {
        id: 'SPB_20070128_1',
        date: '2007-01-28',
        place: 'Зеленогорск, б/о Прибой',
        name: 'Первенство Комитета по образованию Санкт-Петербурга, 1-ый день',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/070128/070128_res.zip',
        info: 'Зимнее первенство Комитета по образованию Санкт-Петербурга и квалификационные соревнования взрослых спортсменов',
        owner: 'SFSO_SPB',
        o_site: '070128',
        bulletin: 'https://o-site.spb.ru/_races/070128/info.htm',
        map: 'zelenogorsk_schuchje_winter_2011'
    },
    {
        id: 'SPB_20070203_1',
        date: '2007-02-03',
        place: 'Ильичёво',
        name: 'Мемориал Андрея Волкова',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/070203/070203_res.zip',
        info: '2-й Мемориал Андрея Волкова',
        start: 'VOLKOV_A',
        o_site: '070203',
        map: 'zelenogorsk_chernye_winter'
    },
    {
        id: 'SPB_20070204_1',
        date: '2007-02-04',
        place: 'Ильичёво',
        name: 'Кубок ОК Гольфстрим, 1 этап',
        type: 'SKI',
        info: 'Зимнее первенство Комитета по образованию Санкт-Петербурга 2 день и Первенство «ОК Гольфстрим» (1 этап кубка ОК Гольфстрим»)',
        owner: 'GOLFSTREAM',
        o_site: '070204',
        split: 'https://o-site.spb.ru/_races/070204/070204_res.zip',
        map: 'zelenogorsk_chernye_winter'
    },
    {
        id: 'SPB_20070214_1',
        date: '2007-02-14',
        endDate: '2007-02-17',
        place: 'Будогощь',
        name: 'Чемпионат и пер-во ЛО',
        start: 'LO_CHAMP',
        type: 'SKI',
        info: '3 этап СЗФО III зимней Спартакиады учащихся РФ, Чемпионат и Первенство СЗФО, Чемпионат и Первенство Ленинградской области',
        o_site: '07021417',
        bulletin: 'https://o-site.spb.ru/_races/07021417/Champ_LO.zip'
    },
    {
        id: 'SPB_20070218_1',
        date: '2007-02-18',
        place: 'Орехово',
        name: 'Зимнее первенство ПКТ',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/070114/070218_result.htm',
        info: 'Открытое зимнее первенство ПКТ по ориентированию',
        o_site: '070114'
    },
    {
        id: 'SPB_20070218_2',
        date: '2007-02-18',
        place: 'Зеркальный',
        fmt: 'удлиненная дистанция',
        name: 'Кубок ОК Гольфстрим, 2 этап',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/070218/070218_result.zip',
        info: '2 этап кубка ОК Гольфстрим',
        owner: 'GOLFSTREAM',
        o_site: '070218'
    },
    {
        id: 'SPB_20070223_1',
        date: '2007-02-23',
        place: 'Зеркальный',
        name: 'Кубок ОК Гольфстрим, 3 этап',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/070223/070223_results.zip',
        info: '3 этап кубка ОК Гольфстрим',
        owner: 'GOLFSTREAM',
        o_site: '070223'
    },
    {
        id: 'SPB_20070223_2',
        date: '2007-02-23',
        place: 'Сосново',
        name: '100x24',
        type: 'ROGAINE',
        info: 'Рогейн 100 км. за 24 часа',
        o_site: '070223_100x24',
        endDate: '2007-02-24',
        start: '100x24',
        map: 'sosnovo_2007_100x24_rogaine'
    },
    {
        id: 'SPB_20070224_1',
        date: '2007-02-24',
        place: 'Сертолово',
        name: 'Чемпионат Санкт-Петербурга, маркир',
        start: 'SPB_CHAMP',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/070224/070224_res.htm',
        split: 'https://o-site.spb.ru/_races/070224/070224_split.htm',
        info: 'Зимний чемпионат Санкт-Петербурга',
        o_site: '070224',
        bulletin: 'https://o-site.spb.ru/_races/070224/070224_info.htm',
        map: '2x2_2006_04_29'
    },
    {
        id: 'SPB_20070225_1',
        date: '2007-02-25',
        place: 'Сертолово',
        name: 'Чемпионат Санкт-Петербурга, классика',
        start: 'SPB_CHAMP',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/070225/070225_res.htm',
        split: 'https://o-site.spb.ru/_races/070225/070225_split.htm',
        info: 'Зимний чемпионат Санкт-Петербурга',
        o_site: '070225',
        bulletin: 'https://o-site.spb.ru/_races/070224/070224_info.htm',
        map: '2x2_2006_04_29'
    },
    {
        id: 'SPB_20070304_1',
        date: '2007-03-04',
        place: 'оз Щучье, Черные оз',
        name: 'Кубок ОК Гольфстрим, 4 этап',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/070304_GS/070304_res.zip',
        split: 'https://o-site.spb.ru/_races/070304_GS/070304_res.zip',
        owner: 'GOLFSTREAM',
        o_site: '070304_GS'
    },
    {
        id: 'SPB_20070304_2',
        date: '2007-03-04',
        name: 'Winter Walk',
        fmt: '«Run» и «Walk»',
        type: 'MULTI',
        info: 'Приключенческая мультигонка Winter Walk',
        o_site: '070304'
    },
    {
        id: 'SPB_20070308_1',
        date: '2007-03-08',
        place: 'Сертолово',
        name: 'Чемпионат СПб, эстафеты',
        start: 'SPB_CHAMP',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/070308/070308_res.htm',
        split: 'https://o-site.spb.ru/_races/070308/070308_split.htm',
        o_site: '070308',
        bulletin: 'http://o-time.ru/images/all/info/chspb080307.htm',
        map: '2x2_2006_04_29'
    },
    {
        id: 'SPB_20070310_1',
        date: '2007-03-10',
        place: 'Орехово',
        name: 'Первенство ВУЗов',
        type: 'SKI',
        res: 'https://o-site.spb.ru/_races/070310/070310_res.zip',
        split: 'https://o-site.spb.ru/_races/070310/070310_res.zip',
        o_site: '070310'
    },
    {
        id: 'SPB_20070311_1',
        date: '2007-03-11',
        place: 'оз Щучье, Черные оз',
        fmt: 'заданное направление – удлиненная дистанция',
        name: 'Кубок ОК Гольфстрим, 5 этап',
        type: 'SKI',
        res: ['http://sportsystem.ru/files/Golfstrim_11_03.rar', 'https://o-site.spb.ru/_races/070311/GS_sum.zip'],
        owner: 'GOLFSTREAM',
        o_site: '070311'
    },
    {
        id: 'SPB_20070317_1',
        date: '2007-03-17',
        place: 'Кавголово, база «Динамо»',
        name: '1 этап Кубка СПб по рогейну',
        type: ['ROGAINE','SKI'],
        fmt: '8, 3',
        link: 'https://rogaine-spb.narod.ru/race0307/info.html',
        bulletin: 'https://rogaine-spb.narod.ru/race0307/race.html',
        res: [
            'https://rogaine-spb.narod.ru/race0307/results.html',
            'https://rogaine-spb.narod.ru/race0307/rgn13.htm',
            'https://rogaine-spb.narod.ru/race0307/rgn18.htm'
        ],
        split: [
            'https://rogaine-spb.narod.ru/race0307/rgn13s.htm',
            'https://rogaine-spb.narod.ru/race0307/rgn18s.htm'
        ],
        maps: 'https://rogaine-spb.narod.ru/race0307/map.gif',
        photo: [
            'https://rogaine-spb.narod.ru/race0307/photo.html',
            'https://rogaine-spb.narod.ru/race0307/photodist.html'
        ],
        rg: {
            '3': 'https://rogaine.ru/routegadget/rg2/#12',
            '8': 'https://rogaine.ru/routegadget/rg2/#13'
        }
    },
    {
        id: 'SPB_20070318_1',
        date: '2007-03-18',
        place: 'Павловский парк',
        name: 'Снежная Тропа, Финал',
        start: 'SNOW_WAY',
        res: 'https://o-site.spb.ru/_races/070318/tropa_summa.zip',
        split: 'https://o-site.spb.ru/_races/070318/070318.zip',
        o_site: '070318',
        map: 'pavlovsk_2012'
    },
    {
        id: 'SPB_20070405_1',
        date: '2007-04-05',
        place: 'Кузьмолово - Токсово',
        name: 'Кубок 110%, 1 этап',
        info: 'Тренировки по четвергам в соревновательном режиме с электронной отметкой',
        start: 'CUP_110',
        o_site: '070531'
    },
    {
        id: 'SPB_20070407_1',
        date: '2007-04-07',
        place: 'Сосновый Бор',
        fmt: 'заданное направление - классика 40, 50',
        name: 'Сосновоборские Дюны',
        start: 'SOSNOVOBORSKY_DUNY',
        res: 'https://o-site.spb.ru/_races/070407/070407_res.zip',
        info: 'Открытый Кубок области, посвященный 80-летию Ленинградской области',
        o_site: '070407',
        bulletin: 'https://o-site.spb.ru/_races/070407/SB2007_info.htm',
        endDate: '2007-04-08'
    },
    {
        id: 'SPB_20070412_1',
        date: '2007-04-12',
        place: 'Кузьмолово - Токсово',
        name: 'Кубок 110%, 2 этап',
        start: 'CUP_110',
        o_site: '070531'
    },
    {
        id: 'SPB_20070415_1',
        date: '2007-04-15',
        place: 'Можайская, г Киргоф',
        fmt: 'выбор',
        name: 'Летний Кубок ОК Гольфстрим, 1 этап',
        res: 'https://o-site.spb.ru/_races/070415/070415_res.zip',
        info: 'Летний многоэтапный кубок ОК «Гольфстрим» по ориентированию бегом',
        owner: 'GOLFSTREAM',
        o_site: '070415'
    },
    {
        id: 'SPB_20070415_2',
        date: '2007-04-15',
        place: 'Зеленогорск, Чёрные оз',
        name: 'Открытие Летнего Сезона',
        res: 'https://o-site.spb.ru/_races/070415_AZ/070415_AZ_result.zip',
        split: 'https://o-site.spb.ru/_races/070415_AZ/070415_AZ_result.zip',
        info: 'Открытое первенство СДЮШОР Курортного р-на на приз Открытия летнего сезона',
        o_site: '070415_AZ',
        bulletin: 'https://o-site.spb.ru/_races/070415_AZ/070415_AZ_info2.htm',
        map: 'zelenogorsk_leninskoe_2008'
    },
    {
        id: 'SPB_20070419_1',
        date: '2007-04-19',
        place: 'Кузьмолово - Токсово',
        name: 'Кубок 110%, 3 этап',
        start: 'CUP_110',
        o_site: '070531'
    },
    {
        id: 'SPB_20070421_1',
        date: '2007-04-21',
        place: 'Кузьмоловский',
        name: 'Бробег',
        info: 'Традиционный кросс ориентировщиков и всех желающих. Юбилейный.',
        o_site: '070421'
    },
    {
        id: 'SPB_20070421_2',
        date: '2007-04-21',
        place: 'оз Хепо-Ярви, Кавголово',
        name: 'креОстарт-1',
        res: 'https://o-site.spb.ru/_races/070421_kreo/070421_res.htm',
        photo: 'http://picasaweb.google.com/Michael.Raer/102',
        info: 'Открытая техническая тренировка. Упражнение «нитка».',
        o_site: '070421_kreo'
    },
    {
        id: 'SPB_20070421_4',
        date: '2007-04-21',
        endDate: '2007-04-22',
        place: 'Петяярви',
        name: 'WILD RUN',
        maps: [
            './original_maps/starts/other/petyajarvi_wildrun_2007_pro1_omaps.webp',
            './original_maps/starts/other/petyajarvi_wildrun_2007_pro3_omaps.webp',
            './original_maps/starts/other/petyajarvi_wildrun_2007_pro2_omaps.webp'
        ],
    },
    {
        id: 'SPB_20070421_3',
        date: '2007-04-21',
        place: 'Дюны',
        name: 'Открытие вело-О',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/070421v/070421v_R.htm',
        split: 'https://o-site.spb.ru/_races/070421v/070421v_Rs.htm',
        photo: 'http://photofile.ru/users/gns/2622143/',
        info: 'Открытие сезона 2007 года по вело ориентированию. Старт в 11:00. Группы М, Ж и МЖ-14. Укороченная дистанция средней сложности в заданном направлении.',
        o_site: '070421v',
        bulletin: 'https://o-site.spb.ru/_races/070421v/MTBO_SPb_Club-Otkritie-2007.html',
        map: 'sestroretsk_tamozhennaya_doroga_velo_2008'
    },
    {
        id: 'SPB_20070422_1',
        date: '2007-04-22',
        name: 'Кубок Яркого Мира, 1 этап',
        res: 'https://o-site.spb.ru/_races/070422/070422_res.zip',
        split: 'https://o-site.spb.ru/_races/070422/070422_res.zip',
        info: 'Двенадцатые традиционные массовые многоэтапные соревнования по спортивному ориентированию на призы сети магазинов «Яркий Мир»',
        start: 'YM_CUP',
        o_site: '070422'
    },
    {
        id: 'SPB_20070422_2',
        date: '2007-04-22',
        place: 'Солнечное',
        name: 'MTBO SPb Cup #1',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/070422v/070422v_R.htm',
        split: 'https://o-site.spb.ru/_races/070422v/070422v_Rs.htm',
        info: 'Кубок по вело-О MTBO SPb Cup, 1 этап. Старт в 10:30. Группы М, Ж и МЖ-14. Укороченная дистанция простой сложности в заданном направлении.',
        o_site: '070422v',
        bulletin: 'https://o-site.spb.ru/_races/070422v/MTBO_SPb_Club-MTBO_SPb_Cup_1-2007.html'
    },
    {
        id: 'SPB_20070427_1',
        date: '2007-04-27',
        place: 'Кузьмолово - Токсово',
        name: 'Кубок 110%, 4 этап',
        start: 'CUP_110',
        o_site: '070531'
    },
    {
        id: 'SPB_20070429_1',
        date: '2007-04-29',
        endDate: '2007-05-01',
        place: 'Солнечное, Дюны',
        name: 'Эстафеты 2x2',
        o_site: '07042901',
        info: '<a href="./docs/2x2/2007_2x2_rules_omaps.pdf">Положение</a>.',
        map: ['2x2_2007_04_29', '2x2_2007_04_30', '2x2_2007_05_01'],
        start: '2x2'
    },
    {
        id: 'SPB_20070429_2',
        date: '2007-04-29',
        place: 'Шалово',
        name: 'Чемпионат и первенство ЛО, Кубок СЗФО',
        start: 'LO_CHAMP',
        o_site: '070429_lo',
        split: 'https://o-site.spb.ru/_races/070429_lo/may1.zip',
        endDate: '2007-05-01',
        map: 'luga_omelchenko_2006'
    },
    {
        id: 'SPB_20070429_3',
        date: '2007-04-29',
        place: 'Токсово',
        name: 'MTBO SPb Cup #2',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/070429v/070429v_r.htm',
        split: 'https://o-site.spb.ru/_races/070429v/070429v_rs.htm',
        info: 'Кубок по вело-О MTBO SPb Cup, 2 этап. Старт в 11:00. Группы М, Ж и МЖ-14. Укороченная дистанция средней сложности в заданном направлении.',
        o_site: '070429v',
        bulletin: 'https://o-site.spb.ru/_races/070429v/MTBO_SPb_Cup_2-2007.html'
    },
    {
        id: 'SPB_20070506_1',
        date: '2007-05-06',
        name: 'Первенство КО, спринт',
        res: 'https://o-site.spb.ru/_races/070506_KO/070506_results.zip',
        o_site: '070506_KO'
    },
    {
        id: 'SPB_20070509_1',
        date: '2007-05-09',
        place: 'Голубая Дача',
        name: '1 этап Кубка ФСО СПб',
        res: 'https://o-site.spb.ru/_races/070509/070509_results.htm',
        info: 'Соревнования, посвященные Дню Победы. I этап Кубка ФСО СПб',
        o_site: '070509',
        map: 'golubaya_dacha_2005'
    },
    {
        id: 'SPB_20070509_2',
        date: '2007-05-09',
        place: 'Можайское',
        name: 'День Победы',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/070509v/070509vr.htm',
        split: 'https://o-site.spb.ru/_races/070509v/070509vrs.htm',
        photo: 'http://photofile.ru/users/jb7/2674010/',
        info: 'Соревнования по вело-О. Старт в 10:30. Группы М, Ж и МЖ-14. Дистанция средней сложности в заданном направлении.',
        o_site: '070509v',
        bulletin: 'https://o-site.spb.ru/_races/070509v/MTBO_DP-2007.html',
        owner: 'AZIMUT'
    },
    {
        id: 'SPB_20070512_1',
        date: '2007-05-12',
        place: 'Ушково',
        name: 'Памяти Василия Курочкина',
        res: 'https://o-site.spb.ru/_races/070512/070512_results.zip',
        o_site: '070512'
    },
    {
        id: 'SPB_20070513_1',
        date: '2007-05-13',
        place: 'Лемболово',
        name: 'Памяти Друзей',
        res: 'https://o-site.spb.ru/_races/070513/070513_results.zip',
        split: 'https://o-site.spb.ru/_races/070513/070513_results.zip',
        o_site: '070513',
        map: 'lembolovo_2002',
        owner: 'AZIMUT'
    },
    {
        id: 'SPB_20070513_2',
        date: '2007-05-13',
        place: 'Ягодное',
        name: 'Ягодное на 110%',
        res: 'https://o-site.spb.ru/_races/070513_110/070513_110_results.htm',
        info: 'Команда 110% 13 мая, в воскресенье, приглашает на совместную тренировку в Ягодное.',
        owner: 'TEAM_110',
        o_site: '070513_110',
        bulletin: 'https://o-site.spb.ru/_races/070513_110/070513_110_info.htm'
    },
    {
        id: 'SPB_20070517_1',
        date: '2007-05-17',
        place: 'Кузьмолово - Токсово',
        name: 'Кубок 110%, 5 этап',
        start: 'CUP_110',
        o_site: '070531'
    },
    {
        id: 'SPB_20070519_1',
        date: '2007-05-19',
        place: 'Зеленогорск',
        name: 'Лесной ландыш',
        res: 'https://o-site.spb.ru/_races/070519/070519_res.zip',
        split: 'https://o-site.spb.ru/_races/070519/070519_res.zip',
        o_site: '070519',
        bulletin: 'https://o-site.spb.ru/_races/070519/070519_info2.htm'
    },
    {
        id: 'SPB_20070519_2',
        date: '2007-05-19',
        endDate: '2007-05-20',
        place: 'Зеленогорск',
        name: 'Кубок СПб по вело-О, Middle',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/070520v/mtbocup200507.htm',
        split: 'https://o-site.spb.ru/_races/070520v/mtbocup200507s.htm',
        photo: 'http://photofile.ru/users/jb7/2711556/',
        info: 'Ориенирование на велосипеде. Старт в 11:30. Группы М, Ж и МЖ-14. Дистанция средней сложности в заданном направлении, средняя.',
        o_site: '070520v',
        bulletin: 'https://o-site.spb.ru/_races/070520v/MTBO_2007_SC1.html'
    },
    {
        id: 'SPB_20070519_3',
        date: '2007-05-19',
        endDate: '2007-05-20',
        place: 'Комарово',
        name: 'Кубок СПб по вело-О, Long',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/070519v/mtbocup190507.htm',
        split: 'https://o-site.spb.ru/_races/070519v/mtbocup190507s.htm',
        info: 'Ориенирование на велосипеде. Старт в 11:30. Группы М, Ж и МЖ-14. Дистанция средней сложности в заданном направлении, длинная.',
        o_site: '070519v',
        bulletin: 'https://o-site.spb.ru/_races/070519v/MTBO_2007_SC1.html'
    },
    {
        id: 'SPB_20070520_1',
        date: '2007-05-20',
        place: 'Пискаревский парк',
        name: 'Российский Азимут',
        res: 'https://o-site.spb.ru/_races/070520/070520_results.zip',
        split: 'https://o-site.spb.ru/_races/070520/070520_splits.zip',
        info: 'Всероссийские массовые соревнования по спортивному ориентированию',
        owner: 'SFSO_SPB',
        o_site: '070520',
        bulletin: 'https://o-site.spb.ru/_races/070520/070520_info1.htm',
        map: 'piskarevsky_1996'
    },
    {
        id: 'SPB_20070520_2',
        date: '2007-05-20',
        place: 'Всеволожск, Южный',
        name: 'Российский Азимут ЛО',
        res: 'https://o-site.spb.ru/_races/070520_LO/070520_lo_results.zip',
        info: 'Областная версия Российского Азимута',
        owner: 'SFSO_LO',
        o_site: '070520_LO',
        bulletin: 'https://o-site.spb.ru/_races/070520_LO/RA_LO.htm'
    },
    {
        id: 'SPB_20070524_1',
        date: '2007-05-24',
        place: 'Кузьмолово - Токсово',
        name: 'Кубок 110%, 6 этап',
        start: 'CUP_110',
        o_site: '070531'
    },
    {
        id: 'SPB_20070526_1',
        date: '2007-05-26',
        name: 'Чемпионат СПб, спринт',
        start: 'SPB_CHAMP',
        place: 'Белоостров',
        res: 'https://o-site.spb.ru/_races/070526/070526_results.zip',
        photo: 'http://picasaweb.google.ru/Roman.Fomushkin/2007_05_26',
        info: '49-й Чемпионат и Первенство СПб, спринт',
        o_site: '070526'
    },
    {
        id: 'SPB_20070526_2',
        date: '2007-05-26',
        name: 'BikeAdventure',
        place: 'Лебедевка',
        type: ['ROGAINE', 'VELO'],
        link: 'https://vk.com/bikeadventure',
        res: [
            'https://www.bikeadventure.ru/arhiv/arhiv-2007-1.php',
            'https://www.bikeadventure.ru/upload/files/arhiv-2007-1/ba2007.html',
            'https://www.bikeadventure.ru/upload/files/arhiv-2007-1/ba2007i.html'
        ],
        start: 'BA',
        map: 'lebedevka_ba_2007',
        maps: [
            'https://www.bikeadventure.ru/upload/files/arhiv-2007-1/map_1.jpg',
            'https://www.bikeadventure.ru/upload/files/arhiv-2007-1/map_2.jpg',
            'https://www.bikeadventure.ru/upload/files/arhiv-2007-1/map_3.jpg',
            'https://www.bikeadventure.ru/upload/files/arhiv-2007-1/map_4.jpg'
        ],
        split: 'https://www.bikeadventure.ru/upload/files/arhiv-2007-1/ba2007s.html',
    },
    {
        id: 'SPB_20070527_1',
        date: '2007-05-27',
        name: 'Чемпионат СПб, средняя дистанция',
        start: 'SPB_CHAMP',
        place: 'Белоостров',
        res: 'https://o-site.spb.ru/_races/070527/070527_results.zip',
        info: '49-й Чемпионат и Первенство СПб, классика',
        o_site: '070527'
    },
    {
        id: 'SPB_20070531_1',
        date: '2007-05-31',
        place: 'Кузьмолово - Токсово',
        name: 'Кубок 110%, 7 этап',
        start: 'CUP_110',
        o_site: '070531'
    },
    {
        id: 'SPB_20070602_1',
        date: '2007-06-02',
        name: 'Чемпионат СПб, эстафета',
        start: 'SPB_CHAMP',
        place: 'Белоостров',
        res: 'https://o-site.spb.ru/_races/070602/070602_results.htm',
        split: 'https://o-site.spb.ru/_races/070602/070602_splits.htm',
        info: '49-й Чемпионат и Первенство СПб, эстафета',
        o_site: '070602'
    },
    {
        id: 'SPB_20070602_2',
        date: '2007-06-02',
        endDate: '2007-06-03',
        name: 'Urban Race',
        place: 'СПб',
        type: 'MULTI',
        maps: [
            './original_maps/starts/other/spb_urbanrace_2007_1_omaps.webp',
            './original_maps/starts/other/spb_urbanrace_2007_2_omaps.webp',
            './original_maps/starts/other/spb_urbanrace_2007_3_omaps.webp'
        ]
    },
    {
        id: 'SPB_20070603_1',
        date: '2007-06-03',
        name: 'Чемпионат СПб, лонг',
        start: 'SPB_CHAMP',
        place: 'Белоостров',
        res: 'https://o-site.spb.ru/_races/070603/070603_results.htm',
        split: ['https://o-site.spb.ru/_races/070603/070603_osv.osv', 'https://o-site.spb.ru/_races/070603/070603_splits.htm'],
        info: '49-й Чемпионат и Первенство СПб, кросс',
        o_site: '070603'
    },
    {
        id: 'SPB_20070609_1',
        date: '2007-06-09',
        endDate: '2007-06-13',
        place: 'Хибины',
        name: 'Red Fox Adventure Race',
        type: 'MULTI',
        start: 'RFAR'
    },
    {
        id: 'SPB_20070610_1',
        date: '2007-06-10',
        endDate: '2007-06-12',
        place: 'Кузнечное',
        name: 'Рогейн «100 за 24»',
        type: 'ROGAINE',
        res: 'http://www.sportsystem.ru/files/rogaine_results.xls',
        info: 'Соревнования по рогейну «100 за 24» - «Горный кросс-6», посвященные 50-летию Петроградского клуба туристов',
        start: ['100x24','GORNY_CROSS'],
        o_site: '070611_RG',
        bulletin: 'https://o-site.spb.ru/_races/070611_RG/rogain_info.htm',
        map: 'kuznechnoe_2007_rogaine'
    },
    {
        id: 'SPB_20070610_2',
        date: '2007-06-10',
        endDate: '2007-06-12',
        place: 'Петяярви',
        name: 'SPb-2-Open',
        res: [
            'https://o-site.spb.ru/_races/070610_Spb2/spb2summ.htm',
            'https://o-site.spb.ru/_races/070610_Spb2/070611choise_results.htm',
            'https://o-site.spb.ru/_races/070610_Spb2/070611sprint_results.htm',
            'https://o-site.spb.ru/_races/070610_Spb2/070612_results.htm',
            'https://o-site.spb.ru/_races/070610_Spb2/0706spb2_results.zip'
        ],
        split: ['https://o-site.spb.ru/_races/070610_Spb2/070612_splits.htm', 'https://o-site.spb.ru/_races/070610_Spb2/0706spb2_results.zip'],
        info: 'Самая молодая из Питерских многодневок. Программа: 10 июня - Вечерний Тренировочный полигон. 11 июня - Две спринтерские дистанции (з.н. и выбор). 11 июня - Вечером суперспринтерские OFFroad эстафеты и дискотека. 12 июня - Классическая дистанция и Награждение. Специальные дистанции для детей от 3 до 7 лет. Каждый может выиграть ДжекПот - денежный приз за абсолютное первенство в своей возрастной группе!',
        o_site: '070610_Spb2'
    },
    {
        id: 'SPB_20070615_1',
        date: '2007-06-15',
        endDate: '2007-06-17',
        place: 'Борисово',
        name: 'Невский Азимут',
        res: 'https://o-site.spb.ru/_races/070615/070615_results.zip',
        info: 'Традиционная многодневка Невский Азимут-2007',
        start: 'NA',
        o_site: '070615',
        bulletin: 'https://o-site.spb.ru/_races/070615/070615_info.htm',
        map: ['na_2007_06_15', 'na_2007_06_16']
    },
    {
        id: 'SPB_20070618_1',
        date: '2007-06-18',
        endDate: '2007-06-20',
        place: 'Ягодное',
        name: 'Яркий Мир 2007',
        res: 'https://o-site.spb.ru/_races/070618_YM/YM2007_res.zip',
        split: 'https://o-site.spb.ru/_races/070618_YM/070618_YM_splits.zip',
        info: 'Традиционная многодневка на призы сети фотомагазинов Яркий Мир',
        start: 'YM',
        o_site: '070618_YM'
    },
    {
        id: 'SPB_20070626_1',
        date: '2007-06-26',
        place: 'Лосево',
        name: 'Карельские Скалы',
        res: 'https://o-site.spb.ru/_races/070626_KS/KS_res.zip',
        split: 'https://o-site.spb.ru/_races/070626_KS/KS_split.zip',
        info: 'Одна из самых интересных и качественных многодневок в России.',
        start: 'KS',
        o_site: '070626_KS',
        bulletin: 'https://o-site.spb.ru/_races/070626_KS/KS_info.htm',
        map: ['ks_2007_06_27', 'ks_2007_06_28'],
        endDate: '2007-06-28'
    },
    {
        id: 'SPB_20070629_1',
        date: '2007-06-29',
        endDate: '2007-07-01',
        place: 'Мичуринское',
        name: 'Белые Ночи',
        res: 'https://o-site.spb.ru/_races/070629_WN/w-n2007.zip',
        split: 'https://o-site.spb.ru/_races/070629_WN/w-n2007.zip',
        info: '37-е издание старейшей многодневки',
        start: ['WN','YM'],
        o_site: '070629_WN',
        map: 'wn_2007_07_01'
    },
    {
        id: 'SPB_20070708_1',
        date: '2007-07-08',
        place: 'Орехово',
        name: 'Кубок Яркого Мира, 3 этап',
        res: 'https://o-site.spb.ru/_races/070708/070708_res.zip',
        split: 'https://o-site.spb.ru/_races/070708/070708_res.zip',
        start: 'YM_CUP',
        o_site: '070708',
        map: 'orekhovo_rakitinskoe_2004',
        maps: './original_maps/starts/other/orekhovo_kym_2007_07_08_omaps.webp'
    },
    {
        id: 'SPB_20070721_1',
        date: '2007-07-21',
        place: 'оз Светлое',
        name: 'Чемпионат СПб по вело-О, Middle',
        start: 'SPB_CHAMP',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/070721v/070721v_rez.html',
        split: 'https://o-site.spb.ru/_races/070721v/070721v_spl.html',
        info: 'Ориенирование на велосипеде. Старт в 11:30. Группы МЖЭ, МЖН и МЖ-14. Дистанция средней сложности в заданном направлении, средняя. Приглашаем всех в увлекательное путешествие.',
        o_site: '070721v',
        bulletin: 'https://o-site.spb.ru/_races/070721v/MTBO_SPb_Ch1-2007.html'
    },
    {
        id: 'SPB_20070721_2',
        date: '2007-07-21',
        place: 'Зеленогорск, оз Щучье',
        name: 'Горный кросс-7',
        type: 'ROGAINE',
        fmt: '3',
        info: 'Тренировочный рогейн. Лучший результат — И. Пировский («Миля-Спорт»): 40 очков за 2:42:54.',
        res: 'http://gornycross.narod.ru/rez-gk-7d.xls',
        start: 'GORNY_CROSS'
    },
    {
        id: 'SPB_20070722_1',
        date: '2007-07-22',
        place: 'Юкки',
        name: 'Чемпионат СПб по вело-О, Sprint',
        start: 'SPB_CHAMP',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/070722v/070722v_rez.html',
        split: 'https://o-site.spb.ru/_races/070722v/070722v_spl.html',
        info: 'Ориенирование на велосипеде. Старт в 11:30. Группы МЖЭ, МЖН и МЖ-14. Дистанция средней сложности в заданном направлении, спринт. Приглашаем всех в увлекательное путешествие.',
        o_site: '070722v',
        bulletin: 'https://o-site.spb.ru/_races/070722v/MTBO_SPb_Ch2-2007.html'
    },
    {
        id: 'SPB_20070728_1',
        date: '2007-07-28',
        endDate: '2007-07-29',
        place: 'Гладышевское оз',
        name: 'Три-О-Тлон',
        start: 'TRI_O_TLON',
        type: 'MULTI',
        publish: 'https://o-site.spb.ru/race.php?id=tri-o-tlon-2007',
        res: 'https://o-site.spb.ru/_races/tri-o-tlon-2007/TOT2007_res.htm',
        split: 'https://o-site.spb.ru/_races/tri-o-tlon-2007/TOT2007_split.zip',
        photo: 'http://o-site.spb.ru/gallery.php?id=gallery_TOT2007',
        info: 'Старейшая мультиспортивная гонка в России, в 2007-м году состоится уже 6-й Три-О-Тлон, который начал свою историю с 2002-го года. Победитель в номинации Самая качественная гонка 2005-го года согласно опросу, проведённому среди мультиспортсменов сайтом adventureraces.ru Согласно тому же опросу, двукратный победитель в номинации Лучший новый вид в мультиспорте (в 2004-м - болотинг, в 2005-м - пампасинг). Классическая гонка по набору дисциплин: треккинг, велосипед, байдарка, верёвочные этапы. Основная направленность гонки - навигация. Три дистанции - длинная, средняя и для начинающих. Участвуют команды из 2-х человек любого пола.',
        o_site: 'tri-o-tlon-2007',
        maps: [
            'https://o-site.spb.ru/_races/tri-o-tlon-2007/map1_web.gif',
            'https://o-site.spb.ru/_races/tri-o-tlon-2007/map2_web.gif',
            'https://o-site.spb.ru/_races/tri-o-tlon-2007/map3_web.gif'
        ]
    },
    {
        id: 'SPB_20070804_1',
        date: '2007-08-04',
        place: 'Замостье',
        name: '4-ый этап Кубка Яркого Мира',
        res: 'https://o-site.spb.ru/_races/070804/07080405_res.zip',
        split: 'https://o-site.spb.ru/_races/070804/07080405_res.zip',
        start: 'YM_CUP',
        o_site: '070804',
        bulletin: 'https://o-site.spb.ru/_races/070804/07080405_info.htm',
        map: 'zamostie_2006'
    },
    {
        id: 'SPB_20070805_1',
        date: '2007-08-05',
        place: 'Замостье',
        name: '5-ый этап Кубка Яркого Мира',
        res: 'https://o-site.spb.ru/_races/070804/07080405_res.zip',
        split: 'https://o-site.spb.ru/_races/070804/07080405_res.zip',
        start: 'YM_CUP',
        o_site: '070805',
        bulletin: 'https://o-site.spb.ru/_races/070804/07080405_info.htm',
        map: 'zamostie_2006'
    },
    {
        id: 'SPB_20070818_1',
        date: '2007-08-18',
        place: 'Всеволожск',
        name: 'Чемпионат СЗФО по вело-О, Middle',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/070818v/070818r.htm',
        split: 'https://o-site.spb.ru/_races/070818v/070818rs1.htm',
        info: 'Ориенирование на велосипеде. Старт в 11:00. Группы МЖЭ, МЖН и МЖ-14. Дистанция в заданном направлении, средняя. Приглашаем всех.',
        owner: 'SFSO_LO',
        o_site: '070818v',
        bulletin: 'https://o-site.spb.ru/_races/070818v/MTBO_SZFO-1.html',
        maps: [
            'https://o-site.spb.ru/_races/070818v/070818v7500_MDN.jpg'
        ]
    },
    {
        id: 'SPB_20070819_1',
        date: '2007-08-19',
        place: 'Всеволожск',
        name: 'Чемпионат СЗФО по вело-О, Sprint',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/070819v/070819r.htm',
        split: 'https://o-site.spb.ru/_races/070819v/070819rs1.htm',
        photo: 'http://photofile.ru/users/jb7/2998717/',
        info: 'Ориенирование на велосипеде. Старт в 11:00. Группы МЖЭ, МЖН и МЖ-14. Дистанция в заданном направлении, спринт. Приглашаем всех.',
        owner: 'SFSO_LO',
        o_site: '070819v',
        bulletin: 'https://o-site.spb.ru/_races/070819v/MTBO_SZFO-2.html',
        maps: [
            'https://o-site.spb.ru/_races/070819v/070819v5000_MD14.jpg'
        ]
    },
    {
        id: 'SPB_20070824_1',
        date: '2007-08-24',
        endDate: '2007-08-26',
        place: 'Мельниково',
        name: 'Чемпионат России по рогейну',
        type: 'ROGAINE',
        info: 'Открытый Чемпионат России по рогейну. Победители: Абс. (MV): Николай Луцанс, Айварс Михайлов (Рига, Латвия) — 246; M: Олег Калинин, Сергей Ященко (Polar Team) — 243; X: Анна Бурлинова, Михаил Першин — 240; W: Юлия Смирнова, Зоя Путилова (Пермь) — 115. Команд — 76, участников — 162.',
        start: 'RRC',
        o_site: '070824',
        rg: {
            '3': 'https://rogaine.ru/routegadget/rg2/#16',
            '8': 'https://rogaine.ru/routegadget/rg2/#18',
            '24': 'https://rogaine.ru/routegadget/rg2/#19',
            '8 вело': 'https://rogaine.ru/routegadget/rg2/#17'
        },
        map: 'losevo_rrc_2007',
        link: 'https://rogaine-spb.narod.ru/race0807/info.html',
        res: [
            'https://rogaine-spb.narod.ru/race0807/rgn24r.html',
            'https://rogaining.ru/results/rrc-results/rrc2007-results.html',
            'https://rogaine-spb.narod.ru/race0807/res.html',
            'https://rogaine-spb.narod.ru/race0807/rgn8r.html',
            'https://rogaine-spb.narod.ru/race0807/rgn8vr.html',
            'https://rogaine-spb.narod.ru/race0807/rgn3r.html',
            'https://rogaine-spb.narod.ru/race0807/rgn24i.html'
        ],
        split: 'https://rogaine-spb.narod.ru/race0807/rgn24s.html',
        maps: [
            'https://rogaine-spb.narod.ru/race0807/map.gif',
            'https://rogaining.ru/results/rrc-results/rrc2007_map.jpg'
        ],
        photo: [
            'https://rogaine-spb.narod.ru/race0807/photo.html',
            'https://rogaine-spb.narod.ru/race0807/photodist.html'
        ],
        bulletin: [
            // 'https://rogaine-spb.narod.ru/race0807/race0807.html'
            'https://rogaine-spb.narod.ru/race0807/fso.pdf'
        ],
        coord: [60.921139, 29.763107],
        planner: 'KMN_I',
        fmt: '24, 8, 8 вело, 3'
    },
    {
        id: 'SPB_20070901_1',
        date: '2007-09-01',
        place: 'Молния, Токсово',
        name: 'Кубок Яркого Мира, 6 этап',
        res: 'https://o-site.spb.ru/_races/070901/070901_res.zip',
        split: 'https://o-site.spb.ru/_races/070901/070901_res.zip',
        start: 'YM_CUP',
        o_site: '070901',
        bulletin: 'https://o-site.spb.ru/_races/070901/07090102_info.htm'
    },
    {
        id: 'SPB_20070902_1',
        date: '2007-09-02',
        place: 'Молния, Токсово',
        name: 'Кубок Яркого Мира, 7 этап',
        res: 'https://o-site.spb.ru/_races/070902/070902_res.zip',
        split: ['https://o-site.spb.ru/_races/070902/070902_res.zip', 'https://o-site.spb.ru/_races/070902/split-7e-new.zip'],
        start: 'YM_CUP',
        o_site: '070902'
    },
    {
        id: 'SPB_20070908_1',
        date: '2007-09-08',
        place: 'Осельки',
        name: 'Критериум',
        res: 'https://o-site.spb.ru/_races/070908/070908_res.zip',
        o_site: '070908',
        map: 'oselki_2007'
    },
    {
        id: 'SPB_20070909_1',
        date: '2007-09-09',
        place: 'Лемболово',
        name: 'Чемпионат MTBO SPb Club по вело-О, Long',
        type: 'VELO',
        res: 'https://o-site.spb.ru/_races/070909v/070909r.htm',
        split: 'https://o-site.spb.ru/_races/070909v/070909rs.htm',
        info: 'Ориенирование на велосипеде. Старт в 12:00. Группы МЖЭ, МЖН и МЖ-14. Дистанция в заданном направлении, длинная. Приглашаем всех.',
        owner: 'SFSO_LO',
        o_site: '070909v',
        bulletin: 'https://o-site.spb.ru/_races/070909v/MTBO_SPb_Club.html',
        map: 'lembolovo_russia_2007'
    },
    {
        id: 'SPB_20070915_1',
        date: '2007-09-15',
        place: 'Каннельярви',
        name: 'Первенство Санкт-Петербурга среди ветеранов',
        start: 'SPB_CHAMP',
        res: 'https://o-site.spb.ru/_races/070915/070915_res.zip',
        split: 'https://o-site.spb.ru/_races/070915/070915_res.zip',
        o_site: '070915'
    },
    {
        id: 'SPB_20070916_1',
        date: '2007-09-16',
        place: 'Солнечное',
        name: 'Кубок Аничкова Дворца',
        res: 'https://o-site.spb.ru/_races/070916palcup/070916palcup_res.htm',
        split: 'https://o-site.spb.ru/_races/070916palcup/070916palcup_splits.htm',
        o_site: '070916palcup'
    },
    {
        id: 'SPB_20070916_2',
        date: '2007-09-16',
        place: 'Солнечное',
        name: 'Чемпионат СПб, марафон',
        start: 'SPB_CHAMP',
        res: 'https://o-site.spb.ru/_races/070916/070916_res.htm',
        split: 'https://o-site.spb.ru/_races/070916/070916_splits.htm',
        fmt: 'эстафета одного участника',
        o_site: '070916',
        map: 'solnechnoe_djuny_2007'
    },
    {
        id: 'SPB_20070922_1',
        date: '2007-09-22',
        endDate: '2007-09-23',
        name: 'Марш-Бросок',
        start: 'MB',
        res: 'http://o-time.ru/images/all/s07/mb.xls',
        photo: 'http://www.kandid.ru/index.html?p=4_13',
        info: 'Традиционные открытые соревнования в жанре приключенческой туристской гонки, представляющие собой ориентирование в ненаселенной местности с преодолением различных препятствий.',
        o_site: '070922_MB',
        map: 'orekhovo_mb_2007'
    },
    {
        id: 'SPB_20070922_2',
        date: '2007-09-22',
        endDate: '2007-09-23',
        place: 'Ильичёво',
        name: 'Пер-во ЛО среди обучающихся',
        start: 'LO_CHAMP',
        res: ['https://o-site.spb.ru/_races/07092223/070922_res.htm', 'https://o-site.spb.ru/_races/07092223/07092223_ressum.zip'],
        split: ['https://o-site.spb.ru/_races/07092223/070922_splits.htm', 'https://o-site.spb.ru/_races/07092223/070922lab_res.htm'],
        info: 'Первенство Ленинградской области среди обучающихся по спортивному ориентированию бегом',
        o_site: '07092223',
        bulletin: 'https://o-site.spb.ru/_races/07092223/07092223_info2.htm',
        map: 'ilychevo_2005'
    },
    {
        id: 'SPB_20070922_3',
        date: '2007-09-22',
        place: 'Осельки',
        name: 'Золотые кольца (Свадебные)',
        res: 'https://o-site.spb.ru/_races/070922/070922_res.htm',
        start: 'WEDDING',
        o_site: '070922',
        map: 'oselki_2007'
    },
    {
        id: 'SPB_20070922_4',
        date: '2007-09-22',
        place: 'Орехово',
        name: 'Осенний марш-бросок',
        type: 'TOURISM',
        split: 'https://kandid.ru/?p=5_2007',
        start: 'MB',
        map: 'orekhovo_mb_2007',
        gps: './original_maps/rogaine/beketov/orekhovo_mb_2007_den_omaps.gif',
        maps: [
            'https://kandid.ru/maps07/mb2007_1.gif',
            'https://kandid.ru/maps07/mb2007_2.gif'
        ],
        photo: 'https://kandid.ru/?p=4_13',
    },
    {
        id: 'SPB_20070923_1',
        date: '2007-09-23',
        place: 'Павловск',
        name: 'Шестиэтапные Эстафеты',
        res: 'https://o-site.spb.ru/_races/070923/070923_res.htm',
        split: 'https://o-site.spb.ru/_races/070923/070923_splits.zip',
        info: 'ШЕСТИЭТАПНЫЕ ЭСТАФЕТЫ НА ПРИЗЫ КЛУБА «СЕВЕРНЫЙ ВЕТЕР»',
        o_site: '070923',
        map: 'pavlovsk_2012'
    },
    {
        id: 'SPB_20070927_1',
        date: '2007-09-27',
        place: 'Варколово',
        name: 'Ночной Кубок 110%, 1 этап',
        info: 'Открытые тренировки по ориентированию в ночных условиях',
        start: 'CUP_110',
        o_site: '071122',
        split: 'https://o-site.spb.ru/_races/071122/070927_110cup1_res.htm'
    },
    {
        id: 'SPB_20070929_1',
        date: '2007-09-29',
        place: 'Орехово',
        name: 'Открытое первенство клуба «Миля Спорт»',
        owner: 'MILYA_SPORT',
        res: 'https://o-site.spb.ru/_races/070929/070929_res.htm',
        split: 'https://o-site.spb.ru/_races/070929/070929_splits.zip',
        o_site: '070929',
        map: 'orekhovo_rakitinskoe_2004'
    },
    {
        id: 'SPB_20070929_2',
        date: '2007-09-29',
        name: 'Карельский Десант',
        reg: 'http://www.carabin.ru/desant/2007/register/',
        o_site: '070929desant',
        endDate: '2007-09-30'
    },
    {
        id: 'SPB_20070930_1',
        date: '2007-09-30',
        place: 'Орехово',
        name: 'Кубок ОК Гольфстрим',
        res: 'https://o-site.spb.ru/_races/070930/070930_res.htm',
        split: 'https://o-site.spb.ru/_races/070930/070930_splits.txt',
        owner: 'GOLFSTREAM',
        o_site: '070930',
        map: 'orekhovo_rakitinskoe_2004'
    },
    {
        id: 'SPB_20071005_1',
        date: '2007-10-05',
        endDate: '2007-10-07',
        place: 'Выборг',
        name: 'Выборг 2007',
        photo: 'http://photofile.ru/users/swantest/3160625/',
        info: 'Кубок СЗФО, Чемпионат и Первенство Ленинградской области, Традиционные соревнования «Золотая осень», Финал Кубка Яркого Мира',
        owner: 'VYBORG',
        o_site: '07100507',
        bulletin: 'https://o-site.spb.ru/_races/07100507/07100506_info.zip',
        split: 'https://o-site.spb.ru/_races/07100507/07100507_res.zip'
    },
    {
        id: 'SPB_20071006_1',
        date: '2007-10-06',
        place: 'Токсово',
        name: 'Первенство ВУЗов',
        res: 'https://o-site.spb.ru/_races/071006_VUZ/071006_vuzi_res.htm',
        split: 'https://o-site.spb.ru/_races/071006_VUZ/071006_vuzi_splits.zip',
        info: 'Чемпионат Санкт-Петербурга по спортивному ориентированию бегом среди ВУЗов',
        o_site: '071006_VUZ'
    },
    {
        id: 'SPB_20071011_1',
        date: '2007-10-11',
        place: 'оз Изумрудное',
        name: 'Ночной Кубок 110%, 2 этап',
        start: 'CUP_110',
        o_site: '071122',
        split: 'https://o-site.spb.ru/_races/071122/071011_110cup2_res.htm',
        map: 'toksovo_izumrudnoe_2007'
    },
    {
        id: 'SPB_20071013_1',
        date: '2007-10-13',
        // endDate: '2007-10-14',
        place: 'Сосново',
        name: 'XXXVI Соревнования по ночному ориентированию памяти А. Окинчица',
        res: ['https://o-site.spb.ru/_races/071013/071013_res.htm', 'https://o-site.spb.ru/_races/071013/071013_res_fit.htm'],
        split: 'https://o-site.spb.ru/_races/071013/071013_splits.zip',
        info: 'XXXVI ночные соревнования по спортивному ориентированию памяти Анатолия Окинчица Про обязательное страхование: При отсутствии страхового полиса его можно оформить при подаче заявки (страховое покрытие 30000 руб, страховой взнос 14 руб с человека).',
        start: 'OKINCHITSA',
        o_site: '071013',
        bulletin: 'https://o-site.spb.ru/_races/071013/071013_bul.htm'
    },
    {
        id: 'SPB_20071021_1',
        date: '2007-10-21',
        place: 'Зеленогорск',
        name: 'Петербургская осень',
        res: 'https://o-site.spb.ru/_races/071021/071021_res.htm',
        o_site: '071021',
        start: 'SPB_AUTUMN'
    },
    {
        id: 'SPB_20071021_2',
        date: '2007-10-21',
        place: 'Токсово, Малиновая гора',
        fmt: 'спринт комбинация (ориентирование, выбор + заданное направление)',
        name: 'Кубок ОК Гольфстрим, 3 этап',
        owner: 'GOLFSTREAM',
        o_site: '071021_golfcup',
        split: 'https://o-site.spb.ru/_races/071021_golfcup/071021_splits.zip',
        map: 'toksovo_malinovaya_gora_1997'
    },
    {
        id: 'SPB_20071025_1',
        date: '2007-10-25',
        place: 'Токсово',
        name: 'Ночной Кубок 110%, 3 этап',
        start: 'CUP_110',
        o_site: '071122',
        split: 'https://o-site.spb.ru/_races/071122/071025_110cup3_res.htm'
    },
    {
        id: 'SPB_20071027_1',
        date: '2007-10-27',
        place: 'Песочная',
        name: 'Ночные эстафеты',
        res: 'https://o-site.spb.ru/_races/071027/071027_res.htm',
        split: 'https://o-site.spb.ru/_races/071027/071027_splits.htm',
        o_site: '071027',
        map: 'pesochnaya_2005'
    },
    {
        id: 'SPB_20071027_2',
        date: '2007-10-27',
        place: 'Гаврилово',
        name: 'BikeAdventure',
        type: ['ROGAINE', 'VELO'],
        link: 'https://vk.com/bikeadventure',
        res: [
            'https://www.bikeadventure.ru/arhiv/arhiv-2007-2.php',
            'https://www.bikeadventure.ru/upload/files/arhiv-2007-2/bal2007.html'
        ],
        map: 'gavrilovo_ba_2007',
        start: 'BA',
        maps: [
            'https://www.bikeadventure.ru/upload/files/arhiv-2007-2/maplite_1.jpg',
            'https://www.bikeadventure.ru/upload/files/arhiv-2007-2/maplite_2.jpg'
        ],
    },
    {
        id: 'SPB_20071028_1',
        date: '2007-10-28',
        place: '43-км Выборгского ш',
        name: 'Финал Кубка ФСО',
        res: 'https://o-site.spb.ru/_races/071028/071028_res.htm',
        split: 'https://o-site.spb.ru/_races/071028/071028_splits.htm',
        o_site: '071028'
    },
    {
        id: 'SPB_20071028_2',
        date: '2007-10-28',
        place: 'Кавголово (ВИФК)',
        name: 'Тренировка: маркир, нитка, выбор',
        info: 'Открытая тренировка в Кавголово. Маркир, Нитка, Выбор.',
        fmt: 'маркир, нитка, выбор',
        o_site: '071028_tr',
        map: 'toksovo_vifk_2000'
    },
    {
        id: 'SPB_20071104_1',
        date: '2007-11-04',
        place: 'Мичуринское',
        fmt: 'классика 40/50 мин',
        name: 'Кубок Центра Ладога, 1 этап',
        res: 'https://o-site.spb.ru/_races/071104/071104_res.zip',
        split: 'https://o-site.spb.ru/_races/071104/071104_res.zip',
        info: 'Открытые, многоэтапные, личные соревнования с подведением командного зачета',
        o_site: '071104',
        bulletin: 'https://o-site.spb.ru/_races/071104/071104_info.htm'
    },
    {
        id: 'SPB_20071104_2',
        date: '2007-11-04',
        endDate: '2007-11-05',
        place: 'Токсово, база «Динамо»',
        name: 'Чемпионат СПб по рогейну, Финал Кубка СПб',
        start: 'SPB_CHAMP',
        type: 'ROGAINE',
        fmt: '24, 8, 3',
        link: 'https://rogaine-spb.narod.ru/race1107/info.html',
        bulletin: 'https://rogaine-spb.narod.ru/race1107/race1107.html',
        res: [
            'https://rogaine-spb.narod.ru/race1107/res.html',
            'https://rogaine-spb.narod.ru/race1107/r3.htm',
            'https://rogaine-spb.narod.ru/race1107/r8.htm',
            'https://rogaine-spb.narod.ru/race1107/r8v.htm',
            'https://rogaine-spb.narod.ru/race1107/r24.htm',
            'https://rogaine-spb.narod.ru/race1107/rgn33i.htm',
            'https://rogaine-spb.narod.ru/race1107/rgn38i.htm',
            'https://rogaine-spb.narod.ru/race1107/rgn38vi.htm',
            'https://rogaine-spb.narod.ru/race1107/rgn324i.htm'
        ],
        maps: 'https://rogaine-spb.narod.ru/race1107/map.jpg',
        photo: [
            'https://rogaine-spb.narod.ru/race1107/photo.html',
            'https://rogaine-spb.narod.ru/race1107/photodist.html'
        ],
        rg: 'https://rogaine.ru/routegadget/rg2/#20'
    },
    {
        id: 'SPB_20071105_1',
        date: '2007-11-05',
        place: 'Орехово',
        fmt: 'удлиненная дистанция, заданное направление.',
        name: 'Осенний марафон',
        res: 'https://o-site.spb.ru/_races/071105/071105_res.zip',
        split: 'https://o-site.spb.ru/_races/071105/071105_res.zip',
        o_site: '071105',
        map: 'orekhovo_rakitinskoe_2004',
        start: 'AUTUMN_MARATHON'
    },
    {
        id: 'SPB_20071115_1',
        date: '2007-11-15',
        place: 'Кузьмоловский',
        name: 'Ночной Кубок 110%, 4 этап',
        start: 'CUP_110',
        o_site: '071122',
        split: 'https://o-site.spb.ru/_races/071122/071115_res.htm'
    },
    {
        id: 'SPB_20071118_1',
        date: '2007-11-18',
        place: 'Шуваловский парк',
        name: 'Снежная Тропа, 1 этап',
        start: 'SNOW_WAY',
        res: 'https://o-site.spb.ru/_races/071118/071118_res.htm',
        split: 'https://o-site.spb.ru/_races/071118/071118_splits.htm',
        info: '1 этап самых популярных и массовых соревнований по ориентированию в зимний период. Cоревнования 2008 года будут проведены в пять этапов: 1 этап 18 ноября 2007 г. Шуваловский парк 2 этап 02 декабря 2007 г. Пискаревский парк 3 этап 16 декабря 2007 г. Парк "Александрино" 4 этап 10 февраля 2008 г. по назначению 5 этап 16 марта 2008 г. Павловcкий парк',
        o_site: '071118',
        bulletin: 'https://o-site.spb.ru/_races/071118/071118_info.htm',
        maps: [
            'https://o-site.spb.ru/_races/071118/tr1_winner.gif'
        ],
        map: 'shuvalovsky_1999'
    },
    {
        id: 'SPB_20071122_1',
        date: '2007-11-22',
        place: 'Кузьмоловский',
        name: 'Ночной Кубок 110%, 5 этап',
        start: 'CUP_110',
        o_site: '071122',
        split: 'https://o-site.spb.ru/_races/071122/071122_110cup5_res.htm'
    },
    {
        id: 'SPB_20071125_1',
        date: '2007-11-25',
        place: 'Всеволожск, оз Длинное',
        name: 'Чемпионат и Пер-во Всеволожского р-на',
        res: 'https://o-site.spb.ru/_races/071125/071125_res.htm',
        split: 'https://o-site.spb.ru/_races/071125/071125_splits.zip',
        info: 'Соревнования проводятся по группам: МЖ10 (1997 г.р. и младше), МЖ-12 (1996-1995 г.р.), МЖ-14 (1994-1993г.р.), МЖ-16 (1992-1991г.р.), МЖ-21 (1990г.р. и старше), М,Ж-40 (1967-1953 г.р.), МЖ-55 (1952 г.р. и старше)',
        owner: 'SFSO_LO',
        o_site: '071125',
        bulletin: 'https://o-site.spb.ru/_races/071125/071125_info.htm',
        maps: './original_maps/starts/other/vsevolozhsk_2007_11_25_omaps.webp'
    },
    {
        id: 'SPB_20071202_1',
        date: '2007-12-02',
        place: 'Пискаревский парк',
        name: 'Снежная Тропа, 2 этап',
        start: 'SNOW_WAY',
        res: 'https://o-site.spb.ru/_races/071202/071202_res_itog.htm',
        split: 'https://o-site.spb.ru/_races/071202/071202_splits.htm',
        info: '2 этап самых популярных и массовых соревнований по ориентированию в зимний период. Cоревнования 2008 года будут проведены в пять этапов: 1 этап 18 ноября 2007 г. Шуваловский парк 2 этап 02 декабря 2007 г. Пискаревский парк 3 этап 16 декабря 2007 г. Парк "Александрино" 4 этап 10 февраля 2008 г. по назначению 5 этап 16 марта 2008 г. Павловcкий парк',
        o_site: '071202',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#1',
        bulletin: 'https://o-site.spb.ru/_races/071202/tropa2_info.htm',
        map: 'piskarevsky_1996'
    },
    {
        id: 'SPB_20071208_1',
        date: '2007-12-08',
        endDate: '2007-12-09',
        place: 'Орехово',
        map: 'lembolovo_orekhovo_peski_gk_2026',
        name: 'Горный кросс-8',
        type: 'ROGAINE',
        res: 'https://o-site.spb.ru/_races/071208_gk/071209_res.htm',
        split: 'https://o-site.spb.ru/_races/071208_gk/071209_res.zip',
        info: 'Рогейн в форматах 6 часов и 3 часа',
        start: 'GORNY_CROSS',
        o_site: '071208_gk',
        bulletin: 'https://o-site.spb.ru/_races/071208_gk/07120809_info.htm'
    },
    {
        id: 'SPB_20071216_1',
        date: '2007-12-16',
        place: 'парк Александрино',
        name: 'Снежная Тропа, 3 этап',
        start: 'SNOW_WAY',
        res: ['https://o-site.spb.ru/_races/071216/071216_res.htm', 'https://o-site.spb.ru/_races/071216/071216_snowlab_res.txt'],
        split: 'https://o-site.spb.ru/_races/071216/071216_splits.htm',
        info: '3 этап самых популярных и массовых соревнований по ориентированию в зимний период. Cоревнования 2008 года будут проведены в пять этапов: 1 этап 18 ноября 2007 г. Шуваловский парк 2 этап 02 декабря 2007 г. Пискаревский парк 3 этап 16 декабря 2007 г. Парк "Александрино" 4 этап 10 февраля 2008 г. по назначению 5 этап 16 марта 2008 г. Павловcкий парк',
        o_site: '071216',
        rg: 'https://o-site.spb.ru/cgi-bin/rg2.php#2',
        bulletin: 'https://o-site.spb.ru/_races/071216/071216_info.htm',
        maps: [
            'https://o-site.spb.ru/_races/071216/071216_winnerpaths.jpg'
        ],
        map: 'aleksandrino_south_2007'
    },
    /*
        {
            id: 'SPB_Перенесена в дате_1',
            date: 'Перенесена в дате',
            place: 'Токсово, район лыжных трасс СК ФИРН',
            name: 'Новогодняя Эстафета',
            info: 'Традиционные соревнования по лыжному ориентированию на маркированной трассе, 2-х этапные эстафеты. Соревнования проводятся по группам: МЖ14, МЖ 16, МЖ 21, МЖ 45, МЖ55, ФИТНЕСС.',
            o_site: '061224'
        }
    */
];