// types can be ROGAINE, SPRINT, CITY, RELIEF
let cityMaps = [
    // --- городские кварталы ---
    {
        name: 'Военная Академия Связи',
        year: 2022,
        hidden: true,
        url: './maps/city/vas_2022.webp',
        bounds: [[60.015151, 30.3716183], [60.0150974, 30.3793859], [60.0093596, 30.3714895]],
        author: 'SHRNN',
        owner: 'SHRNN',
        type: ['CITY']
    },
    {
        name: 'ВИФК',
        year: 2014,
        hidden: true,
        url: './maps/city/vifk_2024.webp',
        bounds: [[59.97678, 30.3392386], [59.9767693, 30.3462124], [59.9735697, 30.3392601]],
        author: 'SHRNN',
        owner: 'SHRNN',
        type: ['CITY']
    },
    {
        name: 'Сад Жореса Алфёрова',
        year: 2023,
        url: './maps/city/sad_zhoresa_alferova_2023.webp',
        //link: './original_maps/city/sad_zhoresa_alferova_2023_st_omaps.gif',
        reskeep: 586,
        bounds: [[60.0063026, 30.4215074], [60.0049403, 30.441699], [59.9994046, 30.4197478]],
        author: 'DBRTSV_V',
        start: 'SPRINT_TOUR',
        owner: 'NW',
        type: ['CITY','PARK']
    },
    {
        name: 'пл Ленина',
        year: 2006,
        url: './maps/city/pl_lenina_2006.webp',
        link: './original_maps/city/pl_lenina_2006_omaps.jpg',
        bounds: [[59.9552305, 30.3550529], [59.9549673, 30.3569734], [59.9534202, 30.3540337]],
        author: 'FDRV_L',
        type: ['CITY']
    },
    {
        name: 'Лицей №470',
        year: 2020,
        url: './maps/city/school_470_2020.webp',
        link: ['./original_maps/schools/school_470_2020_st_omaps.gif','./original_maps/schools/school_470_2022_st_omaps.gif'],
        reskeep: 388,
        bounds: [[60.0108075, 30.3893852], [60.0095205, 30.4036331], [60.0007027, 30.3853941]],
        author: 'CHGRVSKY_M',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'Школа №71',
        year: 2021,
        url: './maps/city/school_71_2021.webp',
        link: './original_maps/schools/school_71_2021_st_omaps.gif',
        reskeep: 485,
        bounds: [[60.0209629, 30.3874111], [60.0192151, 30.4040837], [60.0140464, 30.3849006]],
        author: 'CHGRVSKY_Y',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'ул Вавиловых, Школа №98',
        year: 2022,
        url: './maps/city/school_98_2022.webp',
        link: './original_maps/city/severny_2022_st_omaps.gif',
        reskeep: 519,
        bounds: [[60.0261412, 30.3871536], [60.0238899, 30.4074311], [60.0189149, 30.3848577]],
        author: 'CHGRVSKY_Y',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'ЖК Академ Парк',
        year: 2022,
        url: './maps/city/akadem_park_2022.webp',
        link: ['./original_maps/city/akadem_park_2020_st_1.pdf','./original_maps/city/akadem_park_2020_st_2.pdf','./original_maps/city/akadem_park_2022_st_omaps.gif'],
        reskeep: 564,
        bounds: [[60.0084264, 30.398891], [60.007386, 30.4097378], [60.0004613, 30.3964663]],
        author: 'DBRTSV_V',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['SPRINT','CITY']
    },
    {
        name: 'Сад Олимпия',
        year: 2023,
        url: './maps/city/olimpia_2023.webp',
        bounds: [[59.9190002, 30.3183603], [59.9189787, 30.3302908], [59.9099432, 30.3187037]],
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['SPRINT','CITY']
    },
    {
        name: 'Обводный кан, ул Егорова',
        year: 2024,
        url: './maps/city/egorova_2024.webp',
        bounds: [[59.9161178, 30.3071165], [59.9161715, 30.3183603], [59.9090288, 30.3071165]],
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['SPRINT','CITY']
    },
    {
        name: 'Колтуши',
        year: 2017,
        url: './maps/city/koltushi_2017.webp',
        link: './original_maps/city/koltushi_2017_omaps.jpg',
        photo: './tracks/pavlovo/pic_4.webp',
        bounds: [[59.9461565, 30.6432724], [59.9447809, 30.6645155], [59.9308932, 30.638938]],
        author: 'DBRTSV_V',
        owner: 'SHEIN',
        type: ['CITY', 'PARK']
    },
    {
        name: 'Колтуши',
        year: 2009,
        url: './maps/city/koltushi_2009.webp',
        link: './original_maps/city/koltushi_2009_omaps.webp',
        bounds: [[59.9415783, 30.6437659], [59.9402133, 30.6621981], [59.9343872, 30.6419635]],
        author: 'DRBSHV',
        type: ['CITY', 'PARK']
    },
    {
        name: 'Лицей №126',
        year: 2009,
        startYear: 2013,
        url: './maps/city/school_126_2012.webp',
        link: ['./original_maps/schools/school_126_st_2013_omaps.gif','./original_maps/schools/school_126_2009_omaps.ocd'],
        bounds: [[59.9774779, 30.3892994], [59.9777892, 30.4021096], [59.9710356, 30.3900933]],
        author: 'SHRNN',
        owner: ['SHRNN','SHEIN'],
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
    {
        name: 'Гимназия №101',
        year: 2012,
        url: './maps/city/school_101_2011.webp',
        link: ['./original_maps/schools/school_101_2011_omaps.jpg','./original_maps/starts/st/st_2012_school_101.jpg','./original_maps/schools/school_101_2011_omaps.ocd'],
        bounds: [[60.0355738, 30.3288317], [60.0355738, 30.3440881], [60.0305791, 30.32866]],
        author: 'SHRNN',
        owner: 'SHEIN',
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
    {
        name: 'Гимназия №144',
        year: 2009,
        startYear: 2013,
        url: './maps/city/school_144_2013.webp',
        link: ['./original_maps/schools/school_144_2013_omaps.gif','./original_maps/schools/school_144_2009_omaps.ocd'],
        bounds: [[60.0479392, 30.4031825], [60.0469857, 30.4180527], [60.0424536, 30.4022598]],
        author: 'SHRNN',
        owner: 'SHEIN',
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
    {
        name: 'Школа №92',
        year: 2012,
        url: './maps/city/school_92_2012.webp',
        link: ['./original_maps/schools/school_92_2012_omaps.gif','./original_maps/schools/school_92_2012_omaps.ocd'],
        bounds: [[60.021767, 30.3203773], [60.0222173, 30.3406763], [60.0124163, 30.3202915]],
        author: 'SHRNN',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Дрезденская ул',
        year: 2023,
        start: 'SPRINT_TOUR',
        url: './maps/city/drezdenskaya_2023.webp',
        link: ['./original_maps/city/drezdenskaya_2023_omaps.jpg','./original_maps/city/gdanskaya_2025.jpg'],
        bounds: [[60.0226355, 30.3214931], [60.0204804, 30.3426933], [60.0134995, 30.3178453]],
        author: 'ZCHNV',
        owner: 'SFSO_SPB',
        type: ['CITY']
    },
    {
        name: 'Школа №332',
        year: 2013,
        url: './maps/city/school_332_2013.webp',
        link: './original_maps/city/okkervil_2016_omaps.jpg',
        bounds: [[59.9249365, 30.4807734], [59.9236246, 30.4973602], [59.9155047, 30.4773188]],
        author: 'MNKV',
        owner: 'SHEIN',
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
    {
        name: 'пр Солидарности, Школа №332',
        year: 2021,
        url: './maps/city/school_332_2021.webp',
        link: ['./original_maps/city/solidarnosty_2021_st_omaps.gif','./original_maps/city/solidarnosty_2013_omaps.ocd'],
        bounds: [[59.9248935, 30.4814601], [59.9236031, 30.4957938], [59.9160209, 30.4785419]],
        start: 'SPRINT_TOUR',
        author: ['MNKV','MSLVA'],
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Школа №156',
        year: 2012,
        url: './maps/city/school_156_2013.webp',
        link: ['./original_maps/schools/school_156_2013_omaps.gif','./original_maps/schools/school_156_2013_omaps.ocd'],
        bounds: [[59.9976557, 30.4267001], [59.9979883, 30.4369783], [59.9916036, 30.4276443]],
        author: 'MSPN',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Школа №175',
        year: 2014,
        url: './maps/city/school_175_2014.webp',
        link: './original_maps/schools/school_175_2014_omaps.jpg',
        bounds: [[60.0405034, 30.4216576], [60.0394639, 30.4340816], [60.0341162, 30.4195547]],
        author: ['MSPN','SHRNN'],
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Школа №136',
        year: 2014,
        url: './maps/city/school_136_2014.webp',
        link: ['./original_maps/schools/school_136_2014_omaps.gif','./original_maps/schools/school_136_2014_omaps.ocd'],
        bounds: [[60.0416071, 30.3870678], [60.0416606, 30.3988051], [60.0333124, 30.3870249]],
        author: 'MSPN',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Канонерский о-в',
        year: 2014,
        url: './maps/city/kanonerka_2014.webp',
        link: ['./original_maps/city/kanonerka_2014_omaps.gif','./original_maps/city/kanonerka_2014_omaps.ocd'],
        bounds: [[59.9054138, 30.2077031], [59.9054353, 30.2230668], [59.8966652, 30.2076602]],
        author: 'RYLOV_V',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Нарвская, стд Кировец',
        year: 2012,
        url: './maps/city/narvskaya_kirovets_2012.webp',
        link: ['./original_maps/city/narvskaya_kirovets_2012_omaps.gif','./original_maps/city/narvskaya_kirovets_2012_omaps.ocd'],
        bounds: [[59.9063821, 30.2674091], [59.9064144, 30.2765501], [59.8976499, 30.2668834]],
        author: 'RYLOV_V',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Бумажная ул',
        year: 2015,
        url: './maps/city/bumazhnaya_2015.webp',
        link: ['./original_maps/city/bumazhnaya_2015_omaps.gif','./original_maps/city/bumazhnaya_2015_omaps.ocd','./original_maps/city/narvskaya_2017_05_31_omaps.webp'],
        bounds: [[59.909061, 30.2617979], [59.9090395, 30.2760458], [59.9010882, 30.2624416]],
        author: 'RYLOV_V',
        owner: 'SHEIN',
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
    {
        name: 'Выборгская',
        year: 2015,
        url: './maps/city/vyborgskaya_2015.webp',
        link: ['./original_maps/city/vyborgskaya_2015_omaps.jpg','./original_maps/city/vyborgskaya_2015_omaps.ocd'],
        info: 'Карта составлена курсантами ВИФК.',
        bounds: [[59.9744394, 30.3392601], [59.9740421, 30.3512549], [59.9704664, 30.3387022]],
        author: 'SHRNN',
        owner: ['SHRNN','SHEIN'],
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
    {
        name: 'Удельная',
        year: 2015,
        url: './maps/city/udelnaya_2015.webp',
        link: './original_maps/city/udelnaya_2020_st_omaps.gif',
        bounds: [[60.0180356, 30.3146696], [60.0163199, 30.3321362], [60.003771, 30.3103781]],
        start: 'SPRINT_TOUR',
        author: 'DBRTSV_V',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Ломоносовская',
        year: 2015,
        url: './maps/city/lomonosovskaya_2015.webp',
        link: './original_maps/city/lomonosovskaya_2015_omaps.jpg',
        bounds: [[59.8806254, 30.4345751], [59.8794625, 30.4520416], [59.8704162, 30.4301977]],
        author: 'MNKV',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'Политехническая',
        year: 2014,
        url: './maps/city/politekhnicheskaya_2015.webp',
        link: ['./original_maps/city/politekhnicheskaya_2015_omaps.jpg','./original_maps/schools/school_145_2014_omaps.gif','./original_maps/city/politekh_st_2017_04_19_omaps.webp','./original_maps/city/manezh_alekseeva_2014_omaps.ocd'],
        bounds: [[60.0256266, 30.3672838], [60.0253479, 30.384922], [60.0101426, 30.3678846]],
        author: 'SHRNN',
        owner: ['SHRNN','SHEIN'],
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
    {
        name: 'Нарвская',
        year: 2011,
        url: './maps/city/narvskaya_2016.webp',
        link: ['./original_maps/city/narvskaya_2016_omaps.jpg','./original_maps/city/narvskaya_clean_omaps.jpg'],
        bounds: [[59.8989252, 30.2590942], [59.8988821, 30.2757025], [59.8934793, 30.2590084]],
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY'],
        author: 'ZSLNKN'
    },
    {
        name: 'Нарвская, Ушаковский сквер',
        year: 2025,
        url: './maps/city/narvskaya_2025.webp',
        link: './original_maps/city/narvskaya_2025_omaps.gif',
        bounds: [[59.9003995, 30.2609396], [59.898753, 30.2771831], [59.89377, 30.2579784]],
        start: 'SPRINT_TOUR',
        owner: 'KUZM_CHGRVSKY',
        type: ['CITY'],
        author: 'ZCHNV'
    },
    {
        name: 'Новочеркасская',
        year: 2022,
        url: './maps/city/novocherkasskaya_2020.webp',
        link: ['./original_maps/city/novocherkasskaya_2020_st_omaps.gif','./original_maps/city/novocherkasskaya_2022_st_omaps.gif'],
        reskeep: 516,
        bounds: [[59.9293128, 30.4014874], [59.9276892, 30.4213786], [59.9222589, 30.3989768]],
        author: 'DBRTSV_V',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'Оккервиль',
        year: 2024,
        url: './maps/city/okkervil_2024.webp',
        link: ['./original_maps/city/okkervil_2021_st_omaps.gif','./original_maps/city/okkervil_2024_st_omaps.gif'],
        bounds: [[59.9320221, 30.4175377], [59.9319146, 30.4342961], [59.9253021, 30.4173017]],
        author: 'RDNV_B',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'Посадский округ',
        year: 2013,
        url: './maps/city/posadsky_okrug_2013.webp',
        link: './original_maps/city/posadsky_okrug_2013_omaps.jpg',
        bounds: [[59.9617887, 30.318253], [59.9604138, 30.3343678], [59.9547739, 30.3155708]],
        author: 'MNKV',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Бугры',
        year: 2011,
        url: './maps/city/bugry_2011.webp',
        link: ['./original_maps/city/bugry_2011_omaps.jpg','./original_maps/city/bugry_2011_omaps.ocd'],
        bounds: [[60.0783723, 30.3900933], [60.0767133, 30.4083538], [60.0651403, 30.3847718]],
        author: ['MSPN','SHRNN'],
        areas: [80, 20],
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Озерки',
        year: 2013,
        url: './maps/city/ozerki_2013.webp',
        link: './original_maps/city/ozerki_2019_st_omaps.gif',
        bounds: [[60.0451965, 30.3157425], [60.0443072, 30.3291106], [60.0348664, 30.3118801]],
        start: 'SPRINT_TOUR',
        author: 'MNKV',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Озерки',
        year: 2025,
        url: './maps/city/ozerki_2025.webp',
        link: './original_maps/city/ozerki_2025_omaps.gif',
        bounds: [[60.0435251, 30.3061295], [60.0414785, 30.3247118], [60.0303433, 30.3002286]],
        author: 'EFRMV',
        owner: 'EFRMV',
        type: ['CITY']
    },
    {
        name: 'Наб. р. Смоленки',
        year: 2023,
        url: './maps/city/smolenka_2014.webp',
        link: ['./original_maps/city/smolenka_2019_st_omaps.gif','./original_maps/city/smolenka_2023_st_omaps.gif'],
        bounds: [[59.9499067, 30.2156639], [59.9484024, 30.2331734], [59.9402993, 30.212059]],
        author: 'MNKV',
        owner: 'SHEIN',
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
    {
        name: 'Покровский о-в',
        year: 2014,
        url: './maps/city/pokrovsky_island_2014.webp',
        link: './original_maps/city/pokrovsky_island_2014_omaps.jpg',
        bounds: [[59.9224309, 30.2831483], [59.9210221, 30.3018594], [59.9158166, 30.2809381]],
        author: 'MNKV',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Петроградский о-в',
        year: 2024,
        info: '2019-2024 гг.',
        url: './maps/city/petrogradka_wn_2024.webp',
        bounds: [[59.9702409, 30.2851868], [59.9699617, 30.3388309], [59.9473386, 30.2853584]],
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['CITY']
    },
    {
        name: 'Введенская ул',
        year: 2019,
        url: './maps/city/vvedenskaya_2019.webp',
        link: './original_maps/city/vvedenskaya_2019_st_omaps.gif',
        bounds: [[59.9566969, 30.2966022], [59.9567936, 30.3077173], [59.9508093, 30.2965379]],
        author: 'RDNV_B',
        owner: 'RDNV_B',
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
/*
    {
        name: 'Покровский о-в',
        year: 2022,
        url: './maps/city/pokrovsky_island_2022.webp',
        bounds: [[59.9216782, 30.2817965], [59.9216566, 30.2996707], [59.9162038, 30.2817321]],
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['CITY']
    },
*/
    {
        name: 'Коломенский о-в',
        year: 2016,
        url: './maps/city/kolomensky_island_2016.webp',
        link: './original_maps/city/kolomensky_island_2016_omaps.jpg',
        bounds: [[59.9242806, 30.2772045], [59.9234095, 30.2881479], [59.9169675, 30.274179]],
        author: 'MNKV',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Коломна',
        year: 2023,
        url: './maps/city/kolomensky_island_2023.webp',
        bounds: [[59.9252161, 30.2741146], [59.9253021, 30.3077602], [59.9156015, 30.2742863]],
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['CITY']
    },
    {
        name: 'Любашинский сад',
        year: 2016,
        url: './maps/city/ljubashinsky_sad_2016.webp',
        link: './original_maps/city/ljubashinsky_sad_2020_st_omaps.gif',
        bounds: [[59.9717336, 30.3953719], [59.9702624, 30.4114652], [59.9647209, 30.3926468]],
        start: 'SPRINT_TOUR',
        author: 'DBRTSV_V',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Полюстрово, школа №188',
        year: 2023,
        url: './maps/city/poljustrovo_2023.webp',
        link: './original_maps/city/poljustrovo_2023_omaps.jpg',
        bounds: [[59.9749226, 30.4274297], [59.9737308, 30.438652], [59.9679213, 30.4244256]],
        type: ['CITY'],
        author: 'RDNV_I',
        owner: 'RDNV_I'
    },
    {
        name: 'Полюстрово, ул Маршала Тухачевского',
        year: 2026,
        url: './maps/city/poljustrovo_tukhachevskogo_2026.webp',
        link: './original_maps/city/poljustrovo_tukhachevskogo_2026_omaps.webp',
        bounds: [[59.9682757, 30.4301977], [59.9670192, 30.4411626], [59.9605749, 30.4265499]],
        type: ['CITY'],
        author: 'RDNV_I',
        owner: 'RDNV_I'
    },
    {
        name: 'Полюстрово, школа №188',
        year: 2016,
        url: './maps/city/school_188_2016.webp',
        link: ['./original_maps/schools/school_188_2016_omaps.gif','./original_maps/schools/school_188_2016_omaps.ocd'],
        bounds: [[59.972206, 30.427022], [59.9721953, 30.4332447], [59.9683831, 30.4270649]],
        type: ['CITY'],
        author: 'VSLVSKY',
        owner: 'VSLVSKY'
    },
    {
        name: 'ДДЮТ На Ленской',
        year: 2020,
        url: './maps/city/ddyt_na_lenskoy_2020.webp',
        link: ['./original_maps/city/ddyt_na_lenskoy_2020_omaps.gif','./original_maps/city/ddyt_na_lenskoy_2020_omaps.ocd'],
        bounds: [[59.9441469, 30.4790354], [59.9439212, 30.482533], [59.9417825, 30.4787135]],
        type: ['CITY'],
        author: 'VSLVSKY',
        owner: 'VSLVSKY'
    },
    {
        name: 'Серебряный пруд',
        year: 2016,
        url: './maps/city/serebrjany_prud_2016.webp',
        link: './original_maps/city/serebrjany_prud_2016_omaps.jpg',
        bounds: [[60.0108397, 30.3408694], [60.0095527, 30.3550959], [60.0015396, 30.3379083]],
        author: 'MNKV',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Серебряный пруд',
        date: '2024-05-19',
        info: 'Кросс-спринт-общий старт.',
        url: './maps/city/serebrjany_prud_2024.webp',
        link: ['./original_maps/city/serebrjany_prud_2024_omaps.gif','./original_maps/city/serebrjany_prud_2024_05_19.jpeg','./original_maps/city/serebrjany_prud_2024_05_19_W.jpeg'],
        bounds: [[60.0090485, 30.3422213], [60.0076863, 30.354774], [60.0013894, 30.3388524]],
        author: ['MNKV','KUZNTSV_A'],
        owner: 'SFSO_SPB',
        type: ['CITY']
    },
    {
        name: 'Серебряный пруд',
        year: 2018,
        url: './maps/city/serebrjany_prud_2018.webp',
        link: ['./original_maps/city/serebrjany_prud_st_2017_04_26_omaps.webp','./original_maps/city/serebrjany_prud_2018_st_omaps.gif'],
        bounds: [[60.0089413, 30.3300333], [60.007268, 30.3507185], [60.0019043, 30.3283596]],
        author: 'MNKV',
        start: 'SPRINT_TOUR',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'ул Сантьяго-де-Куба, ДДЮТ Выборгского р-на',
        year: 2022,
        url: './maps/city/vyborgsky_ddjut_2017.webp',
        link: './original_maps/city/santjago_de_kuba_2022_st_omaps.gif',
        bounds: [[60.0397318, 30.343616], [60.0398604, 30.3566837], [60.0309865, 30.3432083]],
        start: 'SPRINT_TOUR',
        author: 'SRBRNTSKY',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'ЦФКСиЗ Московского р-на',
        year: 2016,
        url: './maps/city/tsfkiz_moskovsky_2016.webp',
        link: './original_maps/city/tsfkiz_moskovsky_2016_omaps.jpg',
        bounds: [[59.8513571, 30.3471994], [59.8507752, 30.3541303], [59.8480808, 30.3462124]],
        author: 'TKMKVA_P',
        type: ['CITY']
    },
    {
        name: 'Яблоневый сад',
        year: 2014,
        url: './maps/city/apple_garden_2014.webp',
        link: './original_maps/city/apple_garden_2014_omaps.jpg',
        bounds: [[59.8679819, 30.360589], [59.8669694, 30.3832054], [59.855269, 30.3566408]],
        author: ['FDRV_L','URVNTSV'],
        owner: 'EGRV_EGR',
        type: ['CITY']
    },
    {
        name: 'Школа №536',
        year: 2013,
        url: './maps/city/kosmonavtov_2013.webp',
        link: './original_maps/city/kosmonavtov_2013_omaps.jpg',
        bounds: [[59.8653859, 30.3483582], [59.8658598, 30.359087], [59.8559155, 30.349946]],
        author: ['FDRV_L','SHEIN'],
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'ул Рубинштейна',
        year: 2015,
        url: './maps/city/5_uglov_2015.webp',
        link: ['./original_maps/city/5_uglov_st_2016_04_09_omaps.webp','./original_maps/city/5_uglov_2019_st_omaps.gif'],
        bounds: [[59.9334842, 30.3379512], [59.9327102, 30.3489161], [59.926743, 30.3356767]],
        start: 'SPRINT_TOUR',
        type: ['CITY'],
        author: 'YGNV',
        owner: 'SHEIN'
    },
/*
    {
        name: 'Литейный пр.',
        year: 2021,
        url: './maps/city/litejny_2021.webp',
        bounds: [[59.9482627, 30.336771], [59.9483272, 30.3487873], [59.9382678, 30.3365564]],
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['CITY']
    },
*/
    {
        name: 'Литейный пр.',
        year: 2024,
        url: './maps/city/litejny_2024.webp',
        info: '2021-2024 гг.',
        bounds: [[59.9508416, 30.3232098], [59.9511854, 30.3873253], [59.9274097, 30.3230381]],
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['CITY']
    },
    {
        name: 'Литейный пр.',
        year: 2012,
        startYear: 2016,
        url: './maps/city/litejny_2012.webp',
        link: ['./original_maps/city/litejny_2012_omaps.jpg','./original_maps/city/litejny_2012_omaps.ocd'],
        bounds: [[59.946898, 30.3375649], [59.946855, 30.3490233], [59.9420082, 30.3375006]],
        author: 'RYLOV_V',
        owner: 'SHEIN',
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
    {
        name: 'Кавалергардская ул',
        year: 2012,
        url: './maps/city/kavalergardskaya_2012.webp',
        link: ['./original_maps/city/kavalergardskaya_2012_omaps.jpg','./original_maps/city/kavalergardskaya_2012_omaps.ocd','./original_maps/starts/st/st_2012_10_12_kavalergardskaya.jpg'],
        bounds: [[59.9488752, 30.3775406], [59.9488859, 30.3914666], [59.9422231, 30.3775406]],
        author: 'RYLOV_V',
        owner: 'SHEIN',
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
    {
        name: 'АВРОРА',
        year: 2013,
        url: './maps/city/avrora_2013.webp',
        link: ['./original_maps/city/avrora_2013_omaps.jpg','./original_maps/city/avrora_2013_omaps.ocd'],
        bounds: [[59.9579109, 30.3239608], [59.9579109, 30.3384876], [59.9513358, 30.3241324]],
        author: 'RYLOV_V',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Кузьмолово, Юбилейная ул',
        year: 2011,
        url: './maps/city/kuzmolovo_jubilejnaya_2011.webp',
        link: './original_maps/city/kuzmolovo_jubilejnaya_2011.jpg',
        bounds: [[60.1250596, 30.4963303], [60.124739, 30.5042481], [60.119234, 30.4952359]],
        author: 'RYLOV_V',
        owner: 'RYLOV_V',
        type: ['CITY']
    },
    {
        name: 'Кузьмолово',
        year: 2013,
        url: './maps/city/kuzmolovo_2013.webp',
        link: './original_maps/city/kuzmolovo_2013_omaps.jpg',
        bounds: [[60.1130118, 30.4829836], [60.1128835, 30.501287], [60.1072161, 30.4828334]],
        author: 'MSPN',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Верх. Суздальское оз.',
        year: 2015,
        url: './maps/city/high_suzd_lake_2015.webp',
        link: ['./original_maps/city/high_suzd_lake_2015_omaps.jpg','./original_maps/city/high_suzd_lake_2015_omaps.ocd'],
        bounds: [[60.0393032, 30.3140259], [60.0389496, 30.3211069], [60.0338161, 30.3123522]],
        owner: 'SHEIN',
        type: ['CITY'],
        author: 'TKMKVA_P'
    },
    {
        name: 'Петроградская',
        year: 2019,
        url: './maps/city/petrogradskaya_2016.webp',
        link: ['./original_maps/city/petrogradskaya_2016_omaps.jpg','./original_maps/city/chkalovskaya_2019_st_omaps.gif'],
        bounds: [[59.9694033, 30.2945852], [59.967771, 30.3128672], [59.9585124, 30.2905941]],
        author: 'DBRTSV_V',
        owner: 'SHEIN',
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
    {
        name: 'Поклонная гора, Берёзовый сад',
        year: 2016,
        url: './maps/city/berezovy_sad_2016.webp',
        link: ['./original_maps/city/poklonnaya_gora_st_2017_05_17_omaps.webp','./original_maps/city/poklonnaya_gora_2021_st_omaps.gif'],
        bounds: [[60.0304291, 30.3123093], [60.0292821, 30.3253555], [60.0183788, 30.308125]],
        start: 'SPRINT_TOUR',
        owner: 'SHEIN',
        type: ['CITY'],
        author: 'DBRTSV_V'
    },
    {
        name: 'Большая Охта',
        year: 2017,
        url: './maps/city/big_okhta_2017.webp',
        link: ['./original_maps/city/sredneokhtinsky_st_2017_09_20_omaps.webp','./original_maps/city/big_okhta_2018_st_omaps.gif','./original_maps/city/sredneokhtinsky_2019_st_omaps.gif','./original_maps/city/sredneokhtinsky_2021_st_omaps.gif'],
        bounds: [[59.9596511, 30.4112506], [59.9583728, 30.42449], [59.9441469, 30.4057145]],
        author: 'DBRTSV_V',
        owner: 'SHEIN',
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
/*
    {
        name: 'Матвеевский сад',
        year: 2022,
        url: './maps/city/matveevsky_sad_2022.webp',
        bounds: [[59.9645383, 30.3070307], [59.9644631, 30.3177381], [59.9586843, 30.3069878]],
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['CITY']
    },
*/
    {
        name: 'Сквер Андрея Петрова',
        year: 2017,
        url: './maps/city/skver_petrova_2017.webp',
        link: './original_maps/city/skver_petrova_2017_omaps.jpg',
        bounds: [[59.9647853, 30.3087473], [59.9639154, 30.3184891], [59.9595329, 30.3069448]],
        author: 'DBRTSV_V',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Сосновка, мототрек',
        year: 2015,
        url: './maps/city/sosnovka_mototrek_2015.webp',
        link: './original_maps/city/sosnovka_mototrek_2015_omaps.jpg',
        bounds: [[60.0263127, 30.3253984], [60.0264199, 30.3415561], [60.0208449, 30.3247333]],
        author: ['MSPN','MNKV'],
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Кронштадт',
        year: 2014,
        url: './maps/city/kronshtadt_sobor_2014.webp',
        link: ['./original_maps/city/kronshtadt_sobor_2014_omaps.jpg','./original_maps/city/kronshtadt_sobor_2014_omaps.ocd'],
        bounds: [[59.9962823, 29.7661257], [59.9957672, 29.7929478], [59.9853573, 29.7672844]],
        author: ['RYLOV_V','SHEIN'],
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Кронштадт',
        year: 2019,
        url: './maps/city/kronshtadt_2019.webp',
        link: ['./original_maps/city/kronshtadt_2019_omaps.webp','./original_maps/city/kronshtadt_2019_photos_omaps.pdf'],
        bounds: [[59.9957458, 29.7689366], [59.9934923, 29.7896218], [59.9869673, 29.7661042]],
        author: 'DBRTSV_V',
        type: ['CITY','FOTO'],
        owner: 'SFSO_SPB'
    },
    {
        name: 'Школа №217',
        year: 2012,
        startYear: 2023,
        start: 'RED_SELO_FOTO',
        url: './maps/city/veteranov_2012.webp',
        link: ['./original_maps/city/veteranov_2012_omaps.jpg','./original_maps/fun/school_217_foto_2023_omaps.pdf','./original_maps/fun/school_217_foto_2023_pictures.pdf'],
        bounds: [[59.8334409, 30.1648736], [59.8333547, 30.1760745], [59.8242419, 30.1649165]],
        type: ['CITY','FOTO'],
        author: 'TMKN',
        owner: 'TMKN'
    },
    {
        name: 'Авангардная ул, шк №383',
        year: 2025,
        url: './maps/city/school_383_2025.webp',
        link: './original_maps/schools/school_383_2025_omaps.jpg',
        bounds: [[59.8433381, 30.175302], [59.8422385, 30.1862025], [59.8332684, 30.1714826]],
        type: ['CITY'],
        author: 'TMKN',
        owner: 'TMKN'
    },
    {
        name: 'Авангардная ул, шк №237',
        year: 2025,
        url: './maps/city/school_237_2025.webp',
        link: './original_maps/schools/school_237_2025_omaps.jpg',
        bounds: [[59.8336674, 30.1759672], [59.832546, 30.1876187], [59.8244469, 30.1725125]],
        type: ['CITY'],
        author: 'TMKN',
        owner: 'TMKN'
    },
    {
        name: 'Школа №217',
        year: 2025,
        logo: 'school_217.png',
        url: './maps/city/school_217_2023.webp',
        link: ['./original_maps/schools/school_217_2025_omaps.gif','./original_maps/schools/school_217_2023.ocd','./original_maps/schools/school_217_2023.jpg'],
        bounds: [[59.8342173, 30.165689], [59.8329988, 30.1789713], [59.8247596, 30.1622987]],
        type: ['CITY'],
        author: 'TMKN', // ,'ALNKVA','TRSK','ZHMNTKV','SVLJV','KPJEV'
        owner: 'TMKN'
    },
    {
        name: 'ул Отважных',
        year: 2022,
        url: './maps/city/otvazhnyich_2022.webp',
        link: ['./original_maps/city/otvazhnyich_2022.ocd','./original_maps/city/otvazhnyich_2022.jpg'],
        bounds: [[59.8442543, 30.1668906], [59.8432518, 30.1792502], [59.8333439, 30.1633501]],
        type: ['CITY'],
        author: 'TMKN',
        owner: 'TMKN'
    },
    {
        name: 'ул Здоровцева',
        year: 2024,
        url: './maps/city/zdorovtseva_2024.webp',
        link: ['./original_maps/city/zdorovtseva_2024.ocd','./original_maps/city/zdorovtseva_2024.jpg'],
        info: 'Карта требует корректуры. Любой желающий может довести её до ума.',
        bounds: [[59.8348211, 30.1555824], [59.8347672, 30.1640582], [59.8245008, 30.1557112]],
        type: ['CITY'],
        author: 'TMKN',
        owner: 'TMKN'
    },
    {
        name: 'Клуб Альтаир, ул Лёни Голикова',
        year: 2025,
        url: './maps/city/altair_2025.webp',
        link: './original_maps/city/altair_2025_omaps.jpg',
        bounds: [[59.8422062, 30.2386022], [59.8413438, 30.2586007], [59.8325783, 30.2386236]],
        type: ['CITY'],
        author: 'TMKN',
        owner: 'TMKN'
    },
    {
        name: 'пр Ветеранов, шк №254',
        year: 2025,
        url: './maps/city/school_254_2025.webp',
        link: './original_maps/schools/school_254_2025_omaps.gif',
        bounds: [[59.8434135, 30.1957512], [59.8425188, 30.214591], [59.8330743, 30.1947641]],
        type: ['CITY'],
        author: 'TMKN',
        owner: 'TMKN'
    },
    {
        name: 'ул Пограничника Гарькавого, ДДТ Красносельского р-она',
        year: 2026,
        url: './maps/city/garkavogo_2026.webp',
        link: './original_maps/city/garkavogo_2026_omaps.webp',
        bounds: [[59.8456880, 30.1405621], [59.8446747, 30.1501966], [59.8357160, 30.1366353]],
        order: {
            info: 'Карта требует проверки и корректировки.'
        },
        type: ['CITY'],
        author: 'TMKN',
        owner: 'TMKN'
    },
    {
        name: 'бул Новаторов, шк №277',
        year: 2026,
        url: './maps/city/novatorov_2026.webp',
        link: './original_maps/city/novatorov_2026_omaps.webp',
        bounds: [[59.8520900, 30.2498889], [59.8520361, 30.2761531], [59.8361042, 30.2499318]],
        type: ['CITY'],
        author: ['TMKN','SVTLNV'],
        areas: [70,30],
        owner: ['TMKN','SVTLNV']
    },
    {
        name: 'Школа №354, сквер Грязнова',
        year: 2026,
        url: './maps/city/school_354_2026.webp',
        link: './original_maps/schools/school_354_2026_omaps.webp',
        bounds: [[59.8145441, 30.2899504], [59.8145549, 30.2982545], [59.8097858, 30.2898860]],
        type: ['SPRINT','CITY']
    },
    {
        name: 'Школа №339',
        year: 2008,
        url: './maps/city/school_339_2008.webp',
        link: './original_maps/schools/school_339_2008_omaps.jpg',
        bounds: [[59.9084478, 30.4559469], [59.9070384, 30.470109], [59.9022396, 30.4530287]],
        author: 'DRBSHV',
        type: ['CITY']
    },
    {
        name: 'Яковлевский пер',
        year: 2013,
        url: './maps/city/yakovlevsky.jpg',
        link: './original_maps/city/yakovlevsky_omaps.jpg',
        bounds: [[59.8758766, 30.3202486], [59.8759089, 30.32866], [59.8716872, 30.3203773]],
        author: 'MSLVA',
        type: ['CITY']
    },
    {
        name: 'Гатчина, Аэродром',
        year: 2022,
        url: './maps/city/gatchina_aerodrom_2022.webp',
        link: './original_maps/city/gatchina_aerodrom_2022_omaps.jpg',
        bounds: [[59.5650495, 30.0864887], [59.5632777, 30.1047707], [59.5573095, 30.083034]],
        author: 'RYLOV_V',
        owner: 'RYLOV_V',
        type: ['CITY']
    },
    {
        name: 'Петергоф, ПУНК СПбГУ',
        year: 2026,
        url: './maps/city/peterhof_spbgu_2026.webp',
        link: './original_maps/city/peterhof_spbgu_2026_omaps.webp',
        bounds: [[59.887602, 29.8163581], [59.884523, 29.8446608], [59.8777934, 29.8121953]],
        author: 'SVCHK',
        owner: 'FLTV',
        type: ['CITY','PARK']
    },
    {
        name: 'Академическая',
        year: 2023,
        url: './maps/city/akademicheskaya_2023.webp',
        link: './original_maps/city/akademicheskaya_2023_omaps.jpg',
        bounds: [[60.0202659, 30.401659], [60.0188506, 30.4156065], [60.0113974, 30.3981614]],
        author: 'CHGRVSKY_Y',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'Универсам САМПО',
        year: 2024,
        start: 'SPRINT_TOUR',
        url: './maps/city/sampo_2024.webp',
        link: './original_maps/city/sampo_2024_st_omaps.gif',
        bounds: [[60.0300432, 30.3643227], [60.028521, 30.3840637], [60.0230322, 30.3623056]],
        author: ['IVNVA_G','TKMKVA_P'],
        owner: 'SFSO_SPB',
        type: ['CITY']
    },
    {
        name: 'Лицей №179',
        year: 2019,
        url: './maps/city/litsey_179_2019.webp',
        link: './original_maps/city/litsey_179_2019_st_omaps.gif',
        bounds: [[60.0464393, 30.4130316], [60.0455608, 30.4273653], [60.0363454, 30.4096842]],
        author: ['MSPN','SMV'],
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
    {
        name: 'Дибуновская ул',
        year: 2021,
        url: './maps/city/dibunovskaya_2022.webp',
        link: ['./original_maps/city/dibunovskaya_2022_st_omaps.gif','./original_maps/city/dibunovskaya_st_2025_08_05_omaps.webp'],
        bounds: [[59.989307, 30.2712607], [59.9879279, 30.2863884], [59.9840155, 30.2693725]],
        author: 'DBRTSV_V',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'ул Жака Дюкло',
        year: 2023,
        url: './maps/city/zhaka_djuklo_2023.webp',
        link: ['./original_maps/city/zhaka_djuklo_2023_st_omaps.gif','./original_maps/city/zhaka_djuklo_2026_05_27_st_omaps.gif'],
        bounds: [[60.0145826, 30.3459549], [60.0122983, 30.3657818], [60.0074503, 30.3432298]],
        author: 'CHGRVSKY_Y',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'ул Карпинского',
        year: 2023,
        url: './maps/city/karpinskogo_2019.webp',
        link: ['./original_maps/city/karpinskogo_2019_st_omaps.gif','./original_maps/city/karpinskogo_2023_st_omaps.gif','./original_maps/city/karpinskogo_2026_st_omaps.gif'],
        reskeep: 603,
        bounds: [[60.0167381, 30.4165292], [60.0166416, 30.4305625], [60.0068282, 30.4165077]],
        author: 'SRBRNTSKY',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'ул Верности, Лицей №95',
        year: 2022,
        url: './maps/city/litsey_95_2022.webp',
        link: './original_maps/city/vernosty_2022_st_omaps.gif',
        reskeep: 540,
        bounds: [[60.0119337, 30.4038692], [60.0097886, 30.4243183], [60.0047686, 30.4009724]],
        author: 'SRBRNTSKY',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'Манеж Алексеева',
        year: 2014,
        url: './maps/city/manezh_alekseeva_2015.webp',
        link: ['./original_maps/city/manezh_alekseeva_2015_omaps.jpg','./original_maps/city/manezh_alekseeva_2014_omaps.gif','./original_maps/city/manezh_alekseeva_2014_omaps.ocd'], // ЧиП СПб тогда проводил НордВест
        bounds: [[60.019762, 30.3561687], [60.0193653, 30.3695583], [60.0098315, 30.3545809]],
        author: 'SHRNN',
        owner: 'SHRNN',
        start: 'SPRINT_TOUR',
        type: ['CITY']
    },
    {
        name: 'Манеж Алексеева',
        year: 2025,
        url: './maps/city/manezh_alekseeva_2025.webp',
        link: './original_maps/city/manezh_alekseeva_2025_omaps.jpg',
        bounds: [[60.0194939, 30.3573489], [60.0181214, 30.370717], [60.0104536, 30.3534222]],
        author: 'ZCHNV',
        owner: 'SFSO_SPB',
        type: ['CITY']
    },
    {
        name: 'ул Матроса Железняка',
        year: 2021,
        url: './maps/city/matrosa_zheleznjaka_2021.webp',
        link: './original_maps/city/matrosa_zheleznjaka_2021_st_omaps.gif',
        reskeep: 488,
        bounds: [[60.000456, 30.3084683], [59.9977952, 30.3193259], [59.9923441, 30.3010011]],
        author: 'CHGRVSKY_M',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'Гимназия №74',
        year: 2018,
        start: 'SPRINT_TOUR',
        url: './maps/city/gimnazia_74_2018.webp',
        link: ['./original_maps/city/muzhestva_2018_st.pdf','./original_maps/city/gimnazia_74_2018_omaps.ocd'],
        calendar: 'SPB_20180905_1',
        bounds: [[60.0006706, 30.3467488], [59.9993187, 30.3630781], [59.9953273, 30.345118]],
        author: 'SHRNN',
        owner: 'SHRNN',
        type: ['CITY']
    },
    {
        name: 'Гимназия №74',
        year: 2024,
        url: './maps/city/gimnazia_74_2024.webp',
        link: './original_maps/city/gimnazia_74_2024_omaps.gif',
        bounds: [[60.0007135, 30.3465343], [59.9992758, 30.3630567], [59.9953809, 30.3448391]],
        author: ['SHRNN','EFRMV'],
        owner: ['SHRNN','EFRMV'],
        type: ['CITY']
    },
    {
        name: 'ул Есенина',
        year: 2021,
        url: './maps/city/esenina_2021.webp',
        link: './original_maps/city/esenina_2021_st_omaps.gif',
        reskeep: 487,
        bounds: [[60.0447037, 30.3236389], [60.0436429, 30.3373075], [60.0346521, 30.3201199]],
        author: ['SRBRNTSKY','RDNV_B'],
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'Омская ул"',
        year: 2022,
        url: './maps/city/omskaya_2022.webp',
        link: './original_maps/city/omskaya_2022_st_omaps.gif',
        reskeep: 555,
        bounds: [[60.0023656, 30.3141332], [59.9994475, 30.3266215], [59.9932777, 30.305593]],
        author: 'CHGRVSKY_M',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'Жени Егоровой',
        year: 2026,
        url: './maps/city/egorovoy_2026.webp',
        link: ['./original_maps/city/egorovoy_2026_omaps.gif','./original_maps/city/egorovoy_2026_04_15_st_omaps.webp'],
        bounds: [[60.0651831, 30.3049278], [60.0636465, 30.3194654], [60.0584205, 30.3020096]],
        start: 'SPRINT_TOUR',
        author: 'SVCHK',
        owner: 'SVCHK',
        type: ['CITY','SPRINT']
    },
    {
        name: 'пр Просвещения, Школа №518',
        year: 2024,
        url: './maps/city/school_518_2024.webp',
        link: './original_maps/schools/school_518_2024_st_omaps.gif',
        reskeep: 666,
        bounds: [[60.0534668, 30.3286171], [60.0520422, 30.3421354], [60.0435572, 30.3243685]],
        author: 'SVCHK',
        start: 'SPRINT_TOUR',
        owner: 'RKVA_S',
        type: ['CITY']
    },
    {
        name: 'пр Металлистов, Школа №532',
        year: 2023,
        url: './maps/city/school_532_2023.webp',
        link: './original_maps/city/metallistov_2023_st_omaps.gif',
        reskeep: 587,
        bounds: [[59.9609186, 30.420928], [59.9589206, 30.4398108], [59.9543334, 30.4180098]],
        author: 'RDNV_B',
        start: 'SPRINT_TOUR',
        owner: ['RDNV_B','RDNV_I'],
        type: ['CITY']
    },
    {
        name: 'Школа №535',
        year: 2019,
        url: './maps/city/school_535_2019.webp',
        link: './original_maps/schools/school_535_2019_st_omaps.gif',
        bounds: [[60.0189149, 30.4127097], [60.0186468, 30.4334164], [60.0117728, 30.4127312]],
        author: 'SRBRNTSKY',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'Учительская ул',
        year: 2019,
        start: 'SPRINT_TOUR',
        url: './maps/city/uchitelskaya_2019.webp',
        link: './original_maps/city/uchitelskaya_2019_st_omaps.gif',
        bounds: [[60.0348236, 30.3926897], [60.0329372, 30.4078603], [60.0280279, 30.3892136]],
        author: 'ELZRV',
        owner: 'ELZRV',
        type: ['CITY']
    },
    {
        name: 'Чкаловская',
        year: 2021,
        url: './maps/city/chkalovskaya_2021.webp',
        link: ['./original_maps/city/chkalovskaya_2021_st_omaps.gif','./original_maps/city/chkalovskaya_2024_st_omaps.gif'],
        reskeep: 489,
        bounds: [[59.9696288, 30.288105], [59.9686946, 30.2986407], [59.9620035, 30.2854228]],
        author: 'SRBRNTSKY',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'Сестрорецкая ул',
        year: 2023,
        url: './maps/city/sestroretskaya_2023.webp',
        link: ['./original_maps/city/sestroretskaya_2022_st_omaps.gif','./original_maps/city/sestroretskaya_2023_st_omaps.gif'],
        reskeep: 621,
        bounds: [[59.9895807, 30.2845645], [59.9884699, 30.2969563], [59.9843698, 30.282644]],
        author: 'DBRTSV_V',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'Пионерская, Аллея Поликарпова',
        year: 2024,
        url: './maps/city/alleya_polikarpova_2024.webp',
        link: ['./original_maps/city/polikarpova_2024_st_omaps.gif','./original_maps/city/polikarpova_2025_st_omaps.jpg'],
        bounds: [[60.0109684, 30.2836847], [60.0092416, 30.3005719], [60.004715, 30.2813029]],
        author: 'CHGRVSKY_Y',
        start: 'SPRINT_TOUR',
        owner: 'KUZMOLOVO',
        type: ['CITY']
    },
    {
        name: 'Пионерская, Серебристый бульвар',
        year: 2025,
        url: './maps/city/pionerskaya_2025_st.webp',
        link: './original_maps/city/pionerskaya_2025_st_omaps.gif',
        bounds: [[60.0051763, 30.2812171], [60.0034277, 30.2984262], [59.999544, 30.2787924]],
        author: 'CHGRVSKY_Y',
        start: 'SPRINT_TOUR',
        owner: 'KUZM_CHGRVSKY',
        type: ['CITY']
    },
    {
        name: 'Мартыновский сквер',
        year: 2022,
        url: './maps/city/martynovsky_skver_2022.webp',
        bounds: [[60.0254015, 30.2497387], [60.0255623, 30.2638793], [60.0197405, 30.2499533]],
        author: ['BLV_V','MSKV'],
        owner: 'MSKV',
        type: ['CITY','PARK','SPRINT']
    },
    {
        name: 'Комендантский пр',
        year: 2026,
        url: './maps/city/komendantsky_2026.webp',
        bounds: [[60.0256588, 30.2327871], [60.0241901, 30.250082], [60.0165344, 30.2294397]],
        author: 'MSKV',
        owner: 'MSKV',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Комендантский-Ильюшина',
        year: 2026,
        url: './maps/city/komendantsky_metro_2026.webp',
        link: ['./original_maps/city/komendantsky_metro_st_2026_omaps.gif','./original_maps/city/komendantsky_metro_st_m_2026_omaps.gif','./original_maps/city/komendantsky_metro_st_w_2026_omaps.gif'],
        bounds: [[60.0171992, 30.2433228], [60.0153655, 30.2622056], [60.0090700, 30.2397180]],
        author: 'CHGRVSKY_Y',
        owner: 'KUZM_CHGRVSKY',
        type: ['CITY','SPRINT']
    },
    {
        name: 'пр Королёва',
        year: 2026,
        url: './maps/city/koroleva_2026.webp',
        bounds: [[60.0269774, 30.2401471], [60.0248333, 30.2583647], [60.0191294, 30.2361131]],
        author: 'MSKV',
        owner: 'MSKV',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Школа №515',
        year: 2023,
        url: './maps/city/school_515_2023.webp',
        link: './original_maps/schools/school_515_2023_omaps.webp',
        bounds: [[59.9479726, 30.4142976], [59.9469087, 30.4229021], [59.942739, 30.4115081]],
        author: ['RDNV_B','RDNV_I'],
        type: ['CITY']
    },
    {
        name: 'Колпино - ул Танкистов',
        year: 2018,
        url: './maps/city/kolpino_tankistov_2018.jpg',
        bounds: [[59.7495963, 30.5609822], [59.748472, 30.5773973], [59.7420068, 30.5590725]],
        type: ['CITY'],
        author: 'DRBSHV',
        owner: 'BBCH_A'
    },
    {
        name: 'Новое Сертолово',
        year: 2022,
        url: './maps/city/new_sertolovo_2022.webp',
        link: './original_maps/city/new_sertolovo_2022_omaps.gif',
        bounds: [[60.1698129, 30.1835418], [60.1678596, 30.2033472], [60.1631519, 30.1805806]],
        author: 'SVCHK',
        type: ['CITY','SPRINT'],
        owner: 'SVCHK'
    },
    {
        name: 'Сертолово, Пограничная ул',
        year: 2025,
        url: './maps/city/sertolovo_pogranichnaya_2024.webp',
        link: './original_maps/city/sertolovo_pogranichnaya_2025_omaps.gif',
        bounds: [[60.1465574, 30.2222514], [60.1454892, 30.235126], [60.1405433, 30.2195907]],
        type: ['CITY'],
        author: 'SVCHK',
        owner: 'SVCHK'
    },
    {
        name: 'Сясьстрой',
        year: 2014,
        url: './maps/city/sjasstroy_2014.webp',
        link: './original_maps/city/sjasstroy_2014_omaps.jpg',
        info: 'Сясьстрой. Карта пришкольной территории на берегу реки Сясь.',
        bounds: [[60.1422525, 32.5510204], [60.1416222, 32.5566638], [60.1400839, 32.5500226]],
        author: 'DRBSHV',
        type: ['CITY'],
        owner: 'KP31'
    },
    {
        name: 'Школа-интернат №31',
        year: 2019,
        url: './maps/city/school_31_2019.webp',
        link: './original_maps/schools/school_31_2019_omaps.jpg',
        bounds: [[59.8979136, 30.4234064], [59.8986776, 30.4250801], [59.897101, 30.4249835]],
        author: 'DRBSHV',
        type: ['CITY'],
        owner: 'KP31'
    },
    {
        name: 'Школа-интернат №1',
        year: 2007,
        url: './maps/city/school_internat_1_2007.webp',
        link: './original_maps/schools/school_internat_1_2007_omaps.jpg',
        bounds: [[60.0003272, 30.3244114], [60.0003809, 30.3293145], [59.9975269, 30.3243363]],
        author: 'DRBSHV',
        type: ['CITY']
    },
    {
        name: 'Школа-интернат №1',
        year: 2024,
        url: './maps/city/school_internat_1_2024.webp',
        link: './original_maps/schools/school_internat_1_2024_omaps.gif',
        bounds: [[60.0002521, 30.3242612], [60.0002951, 30.3278875], [59.9975162, 30.3241968]],
        author: ['DRBSHV','RSKV_S'],
        type: ['CITY'],
        owner: 'KP31'
    },
    {
        name: 'Стадион СК "Царское село"',
        year: 2024,
        url: './maps/city/pushkin_stadium_2024.webp',
        link: './original_maps/schools/pushkin_stadium_2024_omaps.jpg',
        bounds: [[59.733345, 30.4040194], [59.7329773, 30.4080105], [59.7317767, 30.4033756]],
        author: 'EGRV_EGR',
        owner: 'EGRV_EGR',
        type: ['CITY']
    },
    {
        name: 'Пушкин, школа №552',
        year: 2022,
        url: './maps/city/pushkin_school_552_2022.webp',
        link: './original_maps/schools/pushkin_school_552_2022_omaps.jpg',
        bounds: [[59.7392496, 30.3957582], [59.737833, 30.407753], [59.7329232, 30.3927755]],
        author: 'ZCHNV',
        owner: 'SFSO_SPB',
        type: ['CITY']
    },
    {
        name: 'Пушкин, Аграрный ун-т',
        year: 2022,
        url: './maps/city/pushkin_agrarny_2022.webp',
        link: './original_maps/city/pushkin_agrarny_2022_omaps.gif',
        bounds: [[59.7347509, 30.3817892], [59.7336911, 30.3965092], [59.7279045, 30.3798795]],
        author: 'DRBSHV',
        type: ['CITY']
    },
    {
        name: 'Школа №755',
        year: 2024,
        url: './maps/city/school_755.webp',
        link: './original_maps/schools/school_755_2024_omaps.gif',
        bounds: [[59.9458019, 30.2739], [59.9458341, 30.2759814], [59.9447272, 30.2739859]],
        author: 'SHRNN',
        owner: 'SHRNN',
        type: ['CITY']
    },
    {
        name: 'пр Пархоменко',
        year: 2018,
        url: './maps/city/parkhomenko_2018.webp',
        link: ['./original_maps/city/parkhomenko_omaps.jpg','./original_maps/city/parkhomenko_2018_omaps.ocd','./original_maps/city/parkhomenko_2021_st_omaps.gif'],
        bounds: [[60.0032775, 30.3274369], [60.0032131, 30.3404617], [59.9997801, 30.327394]],
        start: 'SPRINT_TOUR',
        author: 'SHRNN',
        owner: 'SHRNN',
        type: ['CITY']
    },
    {
        name: 'Суворовское училище',
        year: 2020,
        url: './maps/city/svu_2024.webp',
        bounds: [[59.9201403, 30.3133178], [59.9203876, 30.3173304], [59.9178602, 30.3141546]],
        author: 'SHRNN',
        owner: 'SHRNN',
        type: ['CITY']
    },
    {
        name: 'Агалатово',
        year: 2012,
        url: './maps/city/agalatovo_2012.webp',
        link: './original_maps/city/agalatovo_2012_omaps.jpg',
        bounds: [[60.2172233, 30.3004861], [60.2166265, 30.3090692], [60.213546, 30.2991986]],
        author: ['TKMKVA_P','IVNVA_G'],
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Кузнечное',
        url: './maps/city/kuznechnoe_city.webp',
        link: './original_maps/city/kuznechnoe_omaps.jpg',
        bounds: [[61.1290237, 29.8720193], [61.1279255, 29.8886275], [61.1193869, 29.8688006]],
        author: 'RYLOV_V',
        owner: 'VESTA_PRIOZERSK',
        type: ['CITY']
    },
    {
        name: 'Севастьяново',
        url: './maps/city/sevastjanovo.webp',
        link: './original_maps/city/sevastjanovo_omaps.jpg',
        bounds: [[61.0617222, 29.779923], [61.0613692, 29.8020673], [61.0546405, 29.7797084]],
        author: 'RYLOV_V',
        owner: 'VESTA_PRIOZERSK',
        type: ['CITY']
    },
    {
        name: 'Приозерск, ул Героя Богданова',
        year: 2020,
        url: './maps/city/priozersk_geroja_bogdanova_2020.webp',
        link: './original_maps/city/priozersk_geroja_bogdanova_2020_omaps.gif',
        author: 'PSHKV',
        bounds: [[61.0342274, 30.1243401], [61.0335207, 30.1337814], [61.0317645, 30.1235247]],
        owner: 'VESTA_PRIOZERSK',
        type: ['CITY']
    },
    {
        name: 'Приозерск, дет.сад №9',
        year: 2021,
        url: './maps/city/priozersk_det_sad_9_2021.webp',
        link: './original_maps/city/priozersk_det_sad_9_2021_omaps.jpg',
        author: 'PSHKV',
        bounds: [[61.0431941, 30.1260996], [61.045251, 30.13906], [61.0410436, 30.1275158]],
        owner: 'VESTA_PRIOZERSK',
        type: ['CITY']
    },
    {
        name: 'Владимирская, Лиговский пр',
        year: 2024,
        url: './maps/city/vladimirskaya-ligovsky_2023.webp',
        bounds: [[59.9263667, 30.3381658], [59.9262914, 30.3559327], [59.9151605, 30.3382945]],
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['CITY']
    },
    {
        name: 'Васильевский о-в',
        year: 2024,
        url: './maps/city/vasiljevsky_wn_2024.webp',
        bounds: [[59.9481445, 30.2661109], [59.9482627, 30.2943277], [59.935473, 30.2660465]],
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['CITY']
    },
/*
    {
        name: 'Василеостровская',
        year: 2021,
        url: './maps/city/vasileostrovskaya_2021.webp',
        bounds: [[59.9453183, 30.2764535], [59.9453183, 30.2905941], [59.9384505, 30.276196]],
        author: 'YGNV',
        owner: 'WN',
        type: ['CITY']
    },
*/
    {
        name: 'ВО, 18 линия',
        year: 2018,
        url: './maps/city/vo_18l_2018.webp',
        link: './original_maps/city/vo_18l_2018_st_omaps.gif',
        bounds: [[59.9406432, 30.2619481], [59.9395254, 30.274179], [59.9345807, 30.2596951]],
        author: ['MNKV','SRBRNTSKY'],
        start: 'SPRINT_TOUR',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Василеостровская',
        year: 2012,
        url: './maps/city/vasileostrovskaya_2012.webp',
        link: './original_maps/city/vasileostrovskaya_2012_omaps.jpg',
        bounds: [[59.9429969, 30.2676129], [59.9418255, 30.2815175], [59.935258, 30.2647591]],
        author: 'MNKV',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Василеостровская',
        date: '2024-05-18',
        info: 'Кросс-спринт.',
        url: './maps/city/vasileostrovskaya_2024.webp',
        link: './original_maps/city/vasileostrovskaya_2024_omaps.gif',
        bounds: [[59.9426208, 30.2676988], [59.9410516, 30.2796936], [59.9362577, 30.2644372]],
        author: 'TKMKVA_P',
        owner: 'SFSO_SPB',
        type: ['CITY']
    },
/*
    {
        name: 'Восстания, Невский пр',
        year: 2023,
        url: './maps/city/vosstaniya_nevskiy_2023.webp',
        bounds: [[59.9362577, 30.3478861], [59.9363114, 30.3651381], [59.9311835, 30.347929]],
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['CITY']
    },
*/
    {
        name: 'Лесная, Кантемировский пр',
        year: 2024,
        url: './maps/city/lesnaya_kantemirovskaya_2024.webp',
        link: './original_maps/city/lesnaya_kantemirovskaya_2019_st_omaps.gif',
        bounds: [[59.9866882, 30.3429079], [59.9856685, 30.3559756], [59.9780898, 30.3400111]],
        start: 'SPRINT_TOUR',
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['CITY']
    },
/*
    {
        name: 'Съезжинская ул',
        year: 2021,
        url: './maps/city/sjezzhinskaja_2021.webp',
        bounds: [[59.9577605, 30.296216], [59.9577712, 30.3083181], [59.9492513, 30.2962375]],
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['CITY']
    },
    {
        name: 'Съезжинская ул',
        year: 2020,
        url: './maps/city/sjezzhinskaja_2020.webp',
        bounds: [[59.9569333, 30.2964091], [59.9569225, 30.3062367], [59.9516367, 30.2965379]],
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['CITY']
    },
    {
        name: 'Невская ратуша',
        year: 2024,
        url: './maps/city/nevskaya_ratusha_2024.webp',
        bounds: [[59.9398908, 30.3702235], [59.9399553, 30.3867674], [59.9332907, 30.3703952]],
        author: 'GRBTNKV',
        owner: 'WN',
        type: ['CITY']
    },
*/
    {
        name: 'Новая Ладога',
        year: 2018,
        url: './maps/city/novaja_ladoga_2018.webp',
        link: './original_maps/city/novaja_ladoga_2018_omaps.jpg',
        bounds: [[60.1110657, 32.3074865], [60.1110871, 32.3229361], [60.1006493, 32.3075724]],
        author: 'RYLOV_V',
        owner: 'RYLOV_V',
        type: ['CITY']
    },
    {
        name: 'Романовка',
        year: 2013,
        url: './maps/city/romanovka_2013.webp',
        link: './original_maps/city/romanovka_2013_omaps.gif',
        bounds: [[60.0500711, 30.6961012], [60.0487427, 30.7107568], [60.0430322, 30.6936765]],
        author: 'MNKV',
        owner: 'INGRIA',
        type: ['CITY']
    },
    {
        name: 'Всеволожск, Рябовская ул',
        year: 1991,
        url: './maps/city/vsevolozhsk_rjabovskaja_1991.webp',
        link: './original_maps/city/vsevolozhsk_rjabovskaja_1991_omaps.jpg',
        bounds: [[60.0264521, 30.6638932], [60.0259697, 30.6769395], [60.0204268, 30.6626701]],
        author: 'RYLOV_V',
        owner: 'RYLOV_V',
        type: ['CITY']
    },
    {
        name: 'Всеволожский ДДЮТ',
        year: 2015,
        url: './maps/city/vsevolozhsky_ddjut_2015.webp',
        link: './original_maps/city/vsevolozhsky_ddjut_2015_omaps.jpg',
        bounds: [[60.0172314, 30.6060863], [60.0164057, 30.6147981], [60.0122447, 30.6048417]],
        author: 'PKHMV',
        type: ['CITY']
    },
    {
        name: 'Мистолово Хиллс',
        year: 2021,
        url: './maps/city/mistolovo_2021.webp',
        link: './original_maps/city/mistolovo_2021_omaps.jpg',
        bounds: [[60.1238625, 30.4191256], [60.1229112, 30.4294896], [60.1190416, 30.4171944]],
        author: ['TKMKVA_P','IVNVA_G'],
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Кириши',
        year: 2013,
        url: './maps/city/kirishi_2013.webp',
        link: './original_maps/city/kirishi_2013_omaps.gif',
        bounds: [[59.4635705, 32.0052767], [59.457312, 32.0472908], [59.4391623, 31.9900417]],
        author: ['BYMKV','MSPN'],
        owner: 'EGRV_SRG',
        type: ['CITY']
    },
    {
        name: 'Кириши',
        year: 2005,
        url: './maps/city/kirishi_2005.webp',
        link: './original_maps/city/kirishi_2005_omaps.jpg',
        bounds: [[59.4637232, 32.004118], [59.460038, 32.0264769], [59.443417, 31.9927025]],
        author: 'BYMKV',
        owner: 'EGRV_SRG',
        type: ['CITY']
    },
    {
        name: 'Кириши, ЦД КИНЕФ',
        url: './maps/city/kirishi_kinef.webp',
        link: './original_maps/city/kirishi_kinef_omaps.jpg',
        bounds: [[59.4585224, 32.007637], [59.4565923, 32.0211554], [59.4458932, 32.0005345]],
        owner: 'EGRV_SRG',
        type: ['CITY']
    },
    {
        name: 'Кириши, школа №7',
        year: 2025,
        url: './maps/city/kirishi_school_7_2025.webp',
        link: './original_maps/city/kirishi_school_7_2025_omaps.gif',
        bounds: [[59.4497708, 32.0104373], [59.4487237, 32.0167136], [59.4430352, 32.0060921]],
        author: 'MLV_AL',
        owner: 'MLV_AL',
        type: ['CITY']
    },
    {
        name: 'Кириши, турклуб Ассоль',
        year: 2024,
        url: './maps/city/kirishi_assol_2024.webp',
        link: './original_maps/city/kirishi_assol_2024_omaps.gif',
        bounds: [[59.4442133, 32.0031524], [59.4412897, 32.0214128], [59.4395005, 32.0001054]],
        author: 'MLV_AL',
        owner: 'MLV_AL',
        type: ['CITY']
    },
    {
        name: 'Кириши, ТЦ Форум',
        year: 2025,
        url: './maps/city/kirishi_forum_2025.webp',
        link: './original_maps/city/kirishi_forum_2025_omaps.gif',
        bounds: [[59.4462968, 32.0142782], [59.4453424, 32.0213056], [59.4416388, 32.011199]],
        author: 'MLV_AL',
        owner: 'MLV_AL',
        type: ['CITY']
    },
    {
        name: 'Отечественная улица',
        year: 2024,
        url: './maps/city/otechestvennaya_2024.webp',
        link: './original_maps/city/otechestvennaya_2024_omaps.jpg',
        bounds: [[59.9617242, 30.4826188], [59.9617564, 30.490644], [59.9581257, 30.4827905]],
        author: 'RDNV_I',
        owner: 'RDNV_I',
        type: ['CITY']
    },
    {
        name: 'Пороховые, школа №127',
        year: 2026,
        url: './maps/city/porokhovye_school_127_2026.webp',
        link: './original_maps/city/porokhovye_school_127_2026_omaps.gif',
        bounds: [[59.9562565, 30.4615259], [59.955064, 30.4729629], [59.9488215, 30.4582107]],
        author: 'RDNV_I',
        owner: 'RDNV_I',
        type: ['CITY']
    },
    {
        name: 'ул Тельмана, гимназия №343',
        year: 2025,
        url: './maps/city/krylenko_school_343_2025.webp',
        link: './original_maps/city/krylenko_school_343_2025_omaps.jpg',
        bounds: [[59.9015724, 30.4770184], [59.8995278, 30.4940557], [59.8937377, 30.4733276]],
        author: 'RYLOV_V',
        owner: 'RYLOV_V',
        editor: 'SHRNN',
        type: ['CITY']
    },
    {
        name: 'Троицкое поле',
        year: 2026,
        url: './maps/city/troitskoe_pole_2026.webp',
        link: './original_maps/city/troitskoe_pole_2026_omaps.gif',
        bounds: [[59.8586739, 30.467062], [59.8577042, 30.4795074], [59.8515404, 30.4646587]],
        logo: 'obukhovo.webp',
        author: 'RYLOV_V',
        owner: 'RYLOV_V',
        type: ['CITY']
    },
    {
        name: 'ул Новоселов',
        year: 2000,
        url: './maps/city/novoselov_2000.webp',
        link: './original_maps/city/novoselov_2000_omaps.jpg',
        bounds: [[59.8943619, 30.4641867], [59.8925106, 30.4914808], [59.8827788, 30.4620409]],
        author: 'DRBSHV',
        type: ['CITY']
    },
    {
        name: 'ул Новоселов, ПДДТ',
        year: 2021,
        url: './maps/city/novoselov_pddt_2021.webp',
        link: ['./original_maps/city/novoselov_pddt_2021_omaps.gif','./original_maps/city/novoselov_pddt_2021_omaps.ocd'],
        bounds: [[59.8880865, 30.4807842], [59.8880434, 30.4895282], [59.8847491, 30.4808164]],
        author: 'DRBSHV',
        type: ['CITY']
    },
    {
        name: 'Народная ул, шк №627',
        year: 2020,
        url: './maps/city/school_627_2020.webp',
        link: ['./original_maps/schools/school_627_2020_omaps.gif','./original_maps/schools/school_627_2020_omaps.ocd'],
        bounds: [[59.8858472, 30.4528248], [59.8843077, 30.4704309], [59.8792956, 30.4507113]],
        author: 'DRBSHV',
        type: ['CITY']
    },
    {
        name: 'Луга, Толмачёво - СОЛ "Красногвардеец"',
        year: 2024,
        url: './maps/city/luga_krasnogvardeets_2024.webp',
        link: './original_maps/city/luga_krasnogvardeets_2024_omaps.jpg',
        bounds: [[58.865659, 29.8525786], [58.8657256, 29.8856449], [58.8571928, 29.8529005]],
        type: ['CITY'],
        author: 'RDNV_I',
        owner: 'RDNV_I'
    },
    {
        name: 'Выборг, школа №6',
        url: './maps/city/vyborg_school_6.webp',
        bounds: [[60.7119782, 28.7477446], [60.7097738, 28.7724209], [60.7055744, 28.7461567]],
        type: ['CITY'],
        owner: 'VYBORG'
    },
    {
        name: 'Выборг, школа №8',
        url: './maps/city/vyborg_school_8.webp',
        bounds: [[60.7065403, 28.7679577], [60.7053434, 28.7852955], [60.697447, 28.7657046]],
        type: ['CITY'],
        author: 'SHRNN',
        owner: 'VYBORG'
    },
    {
        name: 'Выборг, школа №10',
        year: 2015,
        url: './maps/city/vyborg_school_10.webp',
        bounds: [[60.7006394, 28.7692881], [60.6990432, 28.7943935], [60.6873636, 28.7658548]],
        type: ['CITY'],
        author: 'SHRNN',
        owner: 'VYBORG'
    },
    {
        name: 'Выборг, исторический центр',
        url: './maps/city/vyborg_center_rylov.webp',
        bounds: [[60.7220749, 28.7364578], [60.7125556, 28.7622499], [60.7107396, 28.7182188]],
        type: ['CITY'],
        author: 'RYLOV_V', //Возможны соавторы
        owner: 'VYBORG'
    },
    {
        name: 'Выборг, исторический центр',
        date: '2020-09-26',
        info: 'Спринт.',
        url: './maps/city/vyborg_center_2020_09_26.webp',
        link: ['https://viewer.o-gps-center.ru/newmaps/map_6254_d07a76f95f30269314187498b6cda61d.gif','https://viewer.o-gps-center.ru/newmaps/course_8201_7f78af6185476657994fa01093426a57.gif'],
        local_link: ['./external/original_maps/city/vyborg_center_2020_09_26_1_omaps.gif','./external/original_maps/city/vyborg_center_2020_09_26_2_omaps.gif'],
        bounds: [[60.715715, 28.729291], [60.7143085, 28.7443542], [60.7095953, 28.7268233]],
        type: ['CITY'],
        author: ['TKMKVA_P','MSPN'],
        owner: 'VYBORG'
    },
    {
        name: 'Выборг, школа №37',
        url: './maps/city/vyborg_school_37.webp',
        bounds: [[60.7212563, 28.7507486], [60.7203958, 28.7647605], [60.7158934, 28.7493324]],
        type: ['CITY'],
        author: 'SHRNN',
        owner: 'VYBORG'
    },
    {
        name: 'Выборг, Батарейная гора, школа №14',
        url: './maps/city/vyborg_batareynaja_gora.webp',
        bounds: [[60.7072962, 28.7529588], [60.7074957, 28.7716269], [60.695084, 28.7536454]],
        type: ['CITY'],
        author: 'DBRTSV_V',
        owner: 'VYBORG'
    },
    {
        name: 'Выборг, Интендантская гора',
        url: './maps/city/vyborg_intendantskaja_gora.webp',
        bounds: [[60.708283, 28.740449], [60.7082621, 28.7563705], [60.6982661, 28.7395906]],
        type: ['CITY'],
        author: 'MSPN',
        owner: 'VYBORG'
    },
    {
        name: 'Каменногорск',
        year: 2013,
        url: './maps/city/kamennogorsk_city_2013.webp',
        bounds: [[60.9527249, 29.1305494], [60.9525686, 29.1367507], [60.948401, 29.1302919]],
        type: ['CITY'],
        author: 'KSRKV',
        owner: 'VYBORG'
    },
    {
        name: 'Первомайское',
        url: './maps/city/pervomayskoe_city.webp',
        bounds: [[60.3618987, 29.72718], [60.3603812, 29.7412348], [60.3572719, 29.7252274]],
        author: ['TKMKV_K','TKMKVA_P'],
        type: ['CITY'],
        owner: 'VYBORG'
    },
    {
        name: 'Поляны',
        year: 2016,
        url: './maps/city/poljany_2015.webp',
        link: './original_maps/city/poljany_school_2015_omaps.ocd',
        bounds: [[60.323219, 29.2520213], [60.3230703, 29.2615056], [60.3173222, 29.2513561]],
        author: 'SHRNN',
        type: ['CITY'],
        owner: 'VYBORG'
    },
    {
        name: 'Поляны, ОК Университетский',
        year: 2017,
        url: './maps/city/poljany_university_2016.webp',
        link: './original_maps/city/poljany_university_2016_omaps.webp',
        bounds: [[60.2893486, 29.3112552], [60.2891572, 29.3175209], [60.2852539, 29.3095815]],
        author: 'BLZRV_V',
        type: ['CITY']
    },
    {
        name: 'РГПУ им Герцена',
        year: 2023,
        url: './maps/city/gertsena_2023.webp',
        link: ['./original_maps/city/gertsena_2023_omaps.gif','./original_maps/city/gertsena_2023_omaps.pdf'],
        bounds: [[59.9361932, 30.3152275], [59.9361287, 30.3262997], [59.9303879, 30.3152704]],
        logo: 'gertsena.gif',
        author: 'SLDNKV',
        editor: ['GNDL_A','KZLK'],
        owner: 'SLDNKV',
        type: ['CITY']
    },
    {
        name: 'РГПУ им Герцена',
        url: './maps/city/gertsena_indoor.webp',
        link: ['./original_maps/city/gertsena_indoor_omaps.gif'],
        bounds: [[59.9338282, 30.3195083], [59.9329305, 30.3229523], [59.9318447, 30.3167939]],
        logo: 'gertsena.gif',
        author: 'DRBSHV',
        type: ['INDOOR']
    },
    {
        name: 'Санкт-Петербург (СПб), Дворцовая пл',
        year: 2012,
        url: './maps/city/dvortsovaya_2012.webp',
        link: './original_maps/city/dvortsovaya_2012_omaps.jpg',
        bounds: [[59.9467368, 30.3095198], [59.9467153, 30.3326511], [59.9355805, 30.3094339]],
        author: 'RYLOV_V',
        owner: 'RYLOV_V',
        type: ['CITY']
    },
    {
        name: 'Кудрово, Оккервиль',
        year: 2003,
        url: './maps/city/okkervil_2003.webp',
        link: './original_maps/city/okkervil_2003_omaps.jpg',
        bounds: [[59.9091041, 30.4868031], [59.9158381, 30.5219078], [59.8990973, 30.495472]],
        author: ['DRBSHV','FDRV_L'],
        type: ['CITY']
    },
    {
        name: 'Кудрово',
        year: 2012,
        url: './maps/city/kudrovo_2012.webp',
        link: ['./original_maps/city/kudrovo_2012_omaps.jpg','./original_maps/city/kudrovo_2013_omaps.ocd'],
        bounds: [[59.9176451, 30.5056429], [59.9150421, 30.5285168], [59.905984, 30.5016088]],
        author: 'DRBSHV',
        owner: 'VSLVSKY',
        type: ['CITY']
    },
    {
        name: 'Кудрово, р Оккервиль',
        year: 2017,
        url: './maps/city/kudrovo_okkervil_2017.webp',
        link: ['./original_maps/city/kudrovo_okkervil_2017_omaps.gif','./original_maps/city/kudrovo_okkervil_2017_omaps.ocd'],
        bounds: [[59.9160855, 30.5077672], [59.9145473, 30.5245256], [59.9105026, 30.5051494]],
        author: ['DRBSHV','FDRV_L','MKSHN_A'],
        type: ['PARK']
    },
    {
        name: 'Шлиссельбург',
        year: 2019,
        url: './maps/city/shlisselburg_2019.webp',
        link: './original_maps/city/shlisselburg_2019_omaps.jpg',
        bounds: [[59.9501109, 31.0295963], [59.9500679, 31.0456252], [59.938902, 31.0293174]],
        author: 'RYLOV_V',
        owner: 'RYLOV_V',
        type: ['CITY']
    },
    {
        name: 'Кронштадт, Тулонская аллея',
        year: 2021,
        url: './maps/city/kronshtadt_east_2021.webp',
        link: './original_maps/city/kronshtadt_east_2021_omaps.jpg',
        bounds: [[59.9890387, 29.7952652], [59.9881694, 29.8023033], [59.9856256, 29.7940636]],
        author: 'GLTV_D',
        owner: 'VOLKOV_AM',
        type: ['CITY']
    },
    {
        name: 'Шуваловка',
        year: 2021,
        url: './maps/city/shuvalovka_2021.webp',
        link: './original_maps/city/shuvalovka_2021_omaps.jpg',
        bounds: [[59.8705562, 29.9779773], [59.8698777, 29.9856162], [59.8666462, 29.9765825]],
        author: 'GLTV_D',
        owner: 'VOLKOV_AM',
        type: ['CITY']
    },
    {
        name: 'Дом-интернат для престарелых и инвалидов №1',
        year: 2023,
        url: './maps/city/dipi_2023.webp',
        link: './original_maps/city/dipi_2023_omaps.jpg',
        bounds: [[60.0217241, 30.300014], [60.0213918, 30.304091], [60.0198907, 30.299263]],
        author: 'SVCHK',
        owner: 'VOLKOV_AM',
        type: ['CITY']
    },
    {
        name: 'Центр адаптивного спорта, Яхтенная ул',
        year: 2025,
        url: './maps/city/yahtenaya_2025.webp',
        link: './original_maps/city/yahtenaya_2025_omaps.gif',
        bounds: [[60.0115476, 30.2278519], [60.0109416, 30.2324438], [60.0089896, 30.2269506]],
        author: 'ZCHNV',
        owner: 'VOLKOV_AM',
        type: ['CITY']
    },
    {
        name: 'Волосово',
        year: 2021,
        url: './maps/city/volosovo_2021.webp',
        link: './original_maps/city/volosovo_2021_omaps.gif',
        bounds: [[59.4569849, 29.480052], [59.4552619, 29.4927549], [59.4452169, 29.4739151]],
        author: 'RYLOV_V',
        owner: 'RYLOV_V',
        type: ['CITY']
    },
    {
        name: 'Новолисино',
        year: 2021,
        url: './maps/city/novolisino_2021.webp',
        link: './original_maps/city/novolisino_2021_omaps.jpg',
        bounds: [[59.5734832, 30.7639503], [59.5727552, 30.7786918], [59.5666908, 30.7630706]],
        author: 'RYLOV_V',
        owner: 'RYLOV_V',
        type: ['CITY']
    },
    {
        name: 'Новый Оккервиль',
        year: 2026,
        url: './maps/city/new_okkervil_2026.webp',
        link: './original_maps/city/new_okkervil_2026_omaps.gif',
        bounds: [[59.9209361, 30.5062652], [59.9190863, 30.5224442], [59.9127187, 30.5024886]],
        author: 'RYLOV_V',
        owner: 'RYLOV_V',
        editor: 'SHRNN',
        logo: 'kudrovo.gif',
        type: ['CITY']
    },
    {
        name: 'Кудрово, Школа №3',
        year: 2024,
        url: './maps/city/kudrovo_school_3_2024.webp',
        link: './original_maps/city/kudrovo_school_3_2024_omaps.gif',
        bounds: [[59.9083349, 30.513196], [59.9076517, 30.5235171], [59.9027776, 30.5116618]],
        author: 'RYLOV_V',
        owner: 'RYLOV_V',
        editor: 'SHRNN',
        logo: 'kudrovo.gif',
        type: ['CITY']
    },
    {
        name: 'Южное Кудрово, Квартал Лондон',
        year: 2025,
        url: './maps/city/kudrovo_evropy_2024.webp',
        link: './original_maps/city/kudrovo_evropy_2025_omaps.jpg',
        bounds: [[59.9033694, 30.5126595], [59.9028422, 30.5223799], [59.8972248, 30.5109215]],
        author: ['RYLOV_V','SHRNN'],
        owner: 'RYLOV_V',
        editor: 'SHRNN',
        logo: 'kudrovo.gif',
        type: ['CITY']
    },
    {
        name: 'Южное Кудрово, Квартал Вена',
        year: 2025,
        url: './maps/city/kudrovo_vena_2025.webp',
        link: './original_maps/city/kudrovo_vena_2025_omaps.jpg',
        bounds: [[59.9037675, 30.5059218], [59.9029928, 30.5147946], [59.8964499, 30.5033684]],
        author: ['RYLOV_V','SHRNN'],
        owner: 'RYLOV_V',
        editor: 'SHRNN',
        logo: 'kudrovo.gif',
        type: ['CITY']
    },
    {
        name: 'Парк Боевого братства',
        year: 2024,
        url: './maps/city/boevogo_bratstva_2024.webp',
        link: './original_maps/city/boevogo_bratstva_2024_omaps.webp',
        bounds: [[59.9255172, 30.4436088], [59.9243989, 30.4560757], [59.9187636, 30.4407334]],
        author: 'RYLOV_V',
        owner: 'RYLOV_V',
        type: ['CITY']
    },
    {
        name: 'Янино',
        year: 2026,
        url: './maps/city/janino_2026.webp',
        link: './original_maps/city/janino_2026_omaps.webp',
        bounds: [[59.9555259, 30.5725050], [59.9540219, 30.5866885], [59.9464359, 30.5684280]],
        author: 'RDNV_I',
        owner: 'RDNV_I',
        type: ['CITY']
    },
    {
        name: 'им Свердлова, 2-й мкрр-он',
        year: 2024,
        url: './maps/city/sverdlova_2024.webp',
        link: './original_maps/city/sverdlova_2024_omaps.webp',
        bounds: [[59.786805, 30.6986332], [59.7863299, 30.7051992], [59.7846562, 30.6980324]],
        author: 'RYLOV_V',
        owner: 'RYLOV_V',
        type: ['CITY']
    },
    {
        name: 'Сосновый Бор, 9-й мкрр-он',
        year: 2002,
        url: './maps/city/sosnovy_bor_9_2002.webp',
        link: './original_maps/city/sosnovy_bor_9_2002_omaps.jpg',
        bounds: [[59.908663, 29.0845227], [59.9116429, 29.0946937], [59.9039505, 29.0900373]],
        author: 'PRKH_E',
        owner: 'YUVENTA',
        type: ['CITY']
    },
    {
        name: 'Сосновый Бор, 8-й мкрр-он',
        year: 2002,
        url: './maps/city/sosnovy_bor_8_2002.webp',
        link: './original_maps/city/sosnovy_bor_8_2002_omaps.jpg',
        bounds: [[59.9092224, 29.0864325], [59.9017553, 29.0939963], [59.9069631, 29.0781713]],
        author: ['GLSCHNKO_N','TKHNVA'],
        owner: 'YUVENTA',
        type: ['CITY']
    },
    {
        name: 'Сосновый Бор, 4-й мкрр-он',
        year: 2005, // ? точно неизвестно
        correct: 2022,
        url: './maps/city/sosnovy_bor_4_2005.webp',
        link: './original_maps/city/sosnovy_bor_4_2005_omaps.webp',
        bounds: [[59.9053761, 29.0675819], [59.9056774, 29.0821624], [59.9012173, 29.0679574]],
        editor: 'YGNV',
        owner: 'YUVENTA',
        type: ['CITY']
    },
    {
        name: 'Сосновый Бор, Андерсенград',
        year: 2024,
        url: './maps/city/sosnovy_bor_andersengrad_2024.webp',
        link: './original_maps/city/sosnovy_bor_andersengrad_2024_omaps.webp',
        bounds: [[59.8998722, 29.0841365], [59.8996677, 29.0972257], [59.8921662, 29.0841365]],
        author: ['YGNV','MSPN','TKHNVA'],
        owner: 'YUVENTA',
        type: ['CITY']
    },
    {
        name: 'Сосновый Бор',
        date: '2021-05-29',
        info: 'Пролог №1.',
        url: './maps/city/sosnovy_bor_2021_05_29.webp',
        link: ['./original_maps/city/sosnovy_bor_2021_05_29.gif','./original_maps/city/sosnovy_bor_2021_05_29_W.gif'],
        bounds: [[59.8920908, 29.0781498], [59.8907884, 29.091239], [59.882865, 29.0745878]],
        author: 'DBRTSV_V',
        owner: 'YUVENTA',
        type: ['CITY']
    },
    {
        name: 'Сосновый Бор',
        date: '2021-05-30',
        info: 'Пролог №2.',
        url: './maps/city/sosnovy_bor_2021_05_30.webp',
        link: ['./original_maps/city/sosnovy_bor_2021_05_30_correct.jpg','./original_maps/city/sosnovy_bor_2021_05_30.gif','./original_maps/city/sosnovy_bor_2021_05_30_W_correct.jpg','./original_maps/city/sosnovy_bor_2021_05_30_W.gif'],
        bounds: [[59.9027991, 29.0725923], [59.8999905, 29.0883851], [59.8942328, 29.0704679]],
        author: ['DBRTSV_V','MSPN'],
        owner: 'YUVENTA',
        type: ['CITY']
    },
    {
        name: 'Сосновый Бор',
        date: '2021-05-31',
        info: 'Финал.',
        url: './maps/city/sosnovy_bor_2021_05_31.webp',
        link: ['./original_maps/city/sosnovy_bor_2021_05_31.gif','./original_maps/city/sosnovy_bor_2021_05_31_W.gif'],
        bounds: [[59.8945126, 29.0825701], [59.8934148, 29.0942001], [59.8876666, 29.0801668]],
        author: 'PPV_D',
        owner: 'YUVENTA',
        type: ['CITY']
    },
    {
        name: 'Петропавловская крепость',
        date: '2024-05-17',
        info: 'Кросс-эстафета-4 человека.',
        url: './maps/city/petropavlovka_2024.webp',
        link: ['./original_maps/city/petropavlovka_2024_omaps.gif','./original_maps/city/petropavlovka_2024_05_17.jpeg'],
        bounds: [[59.9536888, 30.3107214], [59.9522813, 30.3238106], [59.9479511, 30.308404]],
        author: 'DBRTSV_V',
        owner: 'SFSO_SPB',
        type: ['SPRINT','CITY']
    },
    {
        name: 'Школа №110, Сиреневый бульвар',
        year: 2024,
        url: './maps/city/school_110_1_2024.webp',
        link: './original_maps/schools/school_110_1_2024_omaps.gif',
        bounds: [[60.0553413, 30.354495], [60.054945, 30.3574991], [60.0541095, 30.3539801]],
        author: 'KVLVA_O',
        owner: 'ZBKVA',
        type: ['SPRINT','CITY']
    },
    {
        name: 'Школа №110, Поэтический бульвар',
        year: 2024,
        url: './maps/city/school_110_2_2024.webp',
        link: './original_maps/schools/school_110_2_2024_omaps.gif',
        bounds: [[60.0426893, 30.3592372], [60.0423357, 30.3625417], [60.0414249, 30.3587651]],
        author: 'KVLVA_O',
        owner: 'ZBKVA',
        type: ['SPRINT','CITY']
    },
    {
        name: 'Школа №584, ул Руднева',
        year: 2026,
        url: './maps/city/school_584_2026.webp',
        link: './original_maps/schools/school_584_2026_omaps.gif',
        bounds: [[60.0411517, 30.3554392], [60.0409052, 30.3577995], [60.0393675, 30.3546453]],
        author: 'IVNVA_G',
        owner: 'VOLKOV_AM',
        type: ['SPRINT','CITY']
    },
    {
        name: 'Парнас, школа №469',
        year: 2024,
        url: './maps/city/school_469_2024.webp',
        link: './original_maps/schools/school_469_2024_omaps.gif',
        info: 'По вопросам использования карты обращайтесь к Александру Кузнецову (sanek-orel@yandex.ru).',
        bounds: [[60.081733, 30.336256], [60.0810481, 30.342865], [60.0786292, 30.3347325]],
        author: 'KUZNTSV_A',
        owner: 'BLNA',
        type: ['SPRINT','CITY']
    },
    {
        name: 'Зеленогорск',
        year: 2025,
        url: './maps/city/zelenogorsk_2025.webp',
        link: './original_maps/city/zelenogorsk_2025_omaps.jpg',
        bounds: [[60.2034073, 29.706645], [60.202117, 29.7179103], [60.196817, 29.7040057]],
        author: 'SVCHK',
        owner: 'SFSO_SPB',
        type: ['CITY']
    },
    {
        name: 'Молодёжное, ДОЛ Заря, ГОУ Балтийский Берег',
        year: 2012,
        url: './maps/city/molodezhnoe_zarya_2012.webp',
        link: ['./original_maps/city/molodezhnoe_zarya_2012_omaps.gif','./original_maps/city/molodezhnoe_zarya_2012_omaps.ocd'],
        bounds: [[60.1925187, 29.515779], [60.1928921, 29.5215082], [60.1854782, 29.5153499]],
        author: 'FDRV_L',
        type: ['CITY']
    },
    {
        name: 'ДООЛ Солнечный',
        year: 2023,
        url: './maps/city/dool_solnechny_2023.webp',
        link: ['./original_maps/city/dool_solnechny_2023_omaps.jpg','./original_maps/city/dool_solnechny_square_2023_omaps.jpg'],
        info: '<a href="https://vk.com/wall-135156716_2251">Карта решений Trail-O</a>.',
        bounds: [[60.1922308, 29.5065308], [60.1918468, 29.5135903], [60.1873985, 29.5056725]],
        author: ['FDRV_L','BBCH_A'],
        owner: 'IMPULS',
        type: ['CITY']
    },
    {
        name: 'ДОЛ Солнечный',
        year: 2004,
        url: './maps/city/dool_solnechny_2004.webp',
        link: './original_maps/city/dool_solnechny_2004_omaps.jpg',
        bounds: [[60.1922308, 29.5065308], [60.1919214, 29.5121634], [60.1870251, 29.5056081]],
        author: 'FDRV_L',
        type: ['CITY']
    },
    {
        name: 'Молодёжное',
        year: 2026,
        url: './maps/city/molodezhnoe_2026.png',
        bounds: [[60.1959425, 29.5108223], [60.1960278, 29.5224094], [60.1919748, 29.5069599]],
        order: {
            owner: 'VOLKOV_AM'
        },
        type: ['CITY']
    },
    {
        name: 'Университет физкультуры и спорта им.Лесгафта',
        year: 2002,
        url: './maps/city/lesgafta_2002.webp',
        link: ['./original_maps/city/lesgafta_2002_omaps.jpg','./original_maps/city/lesgafta_2002_omaps.ocd'],
        bounds: [[59.9276247, 30.284586], [59.9289687, 30.2900577], [59.9245924, 30.2874398]],
        author: 'SHEIN',
        owner: 'SHEIN',
        type: ['CITY']
    },
    {
        name: 'Университет физкультуры и спорта им.Лесгафта',
        year: 2025,
        url: './maps/city/lesgafta_2025.webp',
        link: ['./original_maps/city/lesgafta_2025_omaps.jpg','./books/shirinyan_photo_orient_2026_omaps.pdf'],
        bounds: [[59.9285816, 30.2876759], [59.9281301, 30.291903], [59.9255602, 30.2864742]],
        author: ['SHRNN','LMVA'],
        owner: ['LMVA','SHRNN'],
        type: ['CITY','FOTO']
    },
    {
        name: 'Балтийский Берег',
        url: './maps/city/balt_bereg.webp',
        link: ['./original_maps/city/balt_bereg_omaps.jpg','./original_maps/city/balt_bereg_2_omaps.jpg'],
        info: '<a href="https://vk.com/wall-135156716_1808">Карта решений Trail-O</a>',
        bounds: [[59.9198929, 30.3583574], [59.9199144, 30.3605461], [59.9187099, 30.3583574]],
        owner: 'BBCH_A',
        type: ['CITY']
    },
    {
        name: 'Александровская',
        year: 2006,
        logo: 'sestroretsk.webp',
        url: './maps/city/aleksandrovskaya_2006.webp',
        link: ['./original_maps/city/aleksandrovskaya_2006_omaps.gif','./original_maps/city/aleksandrovskaya_2006_omaps.ocd'],
        bounds: [[60.0601929, 29.9768186], [60.0597967, 29.9875474], [60.0510245, 29.9741578]],
        author: 'VSLVSKY',
        owner: 'VSLVSKY',
        type: ['CITY']
    },
    {
        name: 'Александровская, СДЮШОР',
        year: 2005,
        logo: 'sestroretsk.webp',
        url: './maps/city/aleksandrovskaya_2005.webp',
        link: ['./original_maps/city/aleksandrovskaya_2005_omaps.gif','./original_maps/city/aleksandrovskaya_2005_omaps.ocd'],
        bounds: [[60.0565516, 29.9776125], [60.0563374, 29.9852943], [60.0549343, 29.977119]],
        author: 'VSLVSKY',
        owner: 'VSLVSKY',
        type: ['CITY']
    },
    {
        name: 'Сестрорецк, шк №324',
        year: 1994,
        logo: 'wn_retro.webp',
        url: './maps/city/sestroretsk_school_324_1994.webp',
        link: './original_maps/city/sestroretsk_school_324_1994_omaps.jpg',
        bounds: [[60.1042751, 29.9732137], [60.1037457, 29.9811745], [60.0940277, 29.9712825]],
        author: 'MLVA_M',
        type: ['CITY']
    },
    {
        name: 'Сестрорецк, шк №324',
        year: 2006,
        logo: 'sestroretsk.webp',
        url: './maps/city/sestroretsk_school_324_2006.webp',
        link: './original_maps/city/sestroretsk_school_324_2006_omaps.jpg',
        bounds: [[60.1041842, 29.9734282], [60.1037457, 29.9811745], [60.0939314, 29.9714005]],
        author: ['MLVA_M','SLVVA_M'],
        type: ['CITY']
    },
    {
        name: 'Сестрорецк, шк №324',
        year: 2008,
        logo: 'sestroretsk.webp',
        url: './maps/city/school_324_2008.webp',
        link: ['./original_maps/schools/school_324_2008_omaps.gif','./original_maps/schools/school_324_2008_omaps.ocd'],
        bounds: [[60.0993871, 29.9758315], [60.0992588, 29.9780202], [60.0969803, 29.9751234]],
        author: 'VSLVSKY',
        owner: 'VSLVSKY',
        type: ['CITY']
    },
    {
        name: 'Сестрорецк, шк №541 и окрестности',
        year: 2012,
        logo: 'sestroretsk.webp',
        url: './maps/city/school_541_2012.webp',
        link: ['./original_maps/schools/school_541_2012_omaps.gif','./original_maps/schools/school_541_2012_omaps.ocd'],
        bounds: [[60.1009809, 29.9698234], [60.100307, 29.9748015], [60.0969589, 29.9678278]],
        author: 'VSLVSKY',
        owner: 'VSLVSKY',
        type: ['CITY']
    },
    {
        name: 'Сестрорецк, шк №541',
        year: 2007,
        logo: 'sestroretsk.webp',
        url: './maps/city/school_541_2007.webp',
        link: ['./original_maps/schools/school_541_2007_omaps.gif','./original_maps/schools/school_541_2007_omaps.ocd'],
        bounds: [[60.1000503, 29.9693298], [60.0993871, 29.9739218], [60.0979645, 29.9683642]],
        author: 'VSLVSKY',
        owner: 'VSLVSKY',
        type: ['CITY']
    },
    {
        name: 'Сестрорецк, Дубковское ш',
        year: 2026,
        url: './maps/city/sestroretsk_dubkovskoe_2026.webp',
        link: './original_maps/city/sestroretsk_dubkovskoe_2026_omaps.webp',
        bounds: [[60.0947445, 29.9375725], [60.0921661, 29.9557257], [60.0878167, 29.9349654]],
        owner: 'SFSO_SPB',
        author: 'SVCHK',
        type: ['PARK','CITY']
    },
    {
        name: 'пос Комарово',
        year: 2015,
        logo: 'sestroretsk.webp',
        url: './maps/city/komarovo_2015.webp',
        link: ['./original_maps/city/komarovo_2015_omaps.gif','./original_maps/city/komarovo_2015_omaps.ocd'],
        bounds: [[60.1970943, 29.7894716], [60.1946413, 29.8217869], [60.1865344, 29.7863817]],
        author: 'VSLVSKY',
        owner: 'VSLVSKY',
        type: ['CITY']
    },
    {
        name: 'Спорт.база "Олимпиец", СДЮСШОР им Коренькова',
        year: 2011,
        logo: 'sestroretsk.webp',
        url: './maps/city/komarovo_olimpiets_2011.webp',
        link: ['./original_maps/city/komarovo_olimpiets_2011_omaps.gif','./original_maps/city/komarovo_olimpiets_2011_omaps.ocd'],
        bounds: [[60.1933187, 29.8071313], [60.1932014, 29.8098779], [60.1911428, 29.8067021]],
        author: ['VSLVSKY','DRBSHV'],
        owner: 'VSLVSKY',
        type: ['CITY']
    },
    {
        name: 'Спорт.база "Олимпиец", СДЮСШОР им Коренькова',
        year: 2006,
        logo: 'sestroretsk.webp',
        url: './maps/city/komarovo_olimpiets_2006.webp',
        link: ['./original_maps/city/komarovo_olimpiets_2006_omaps.gif','./original_maps/city/komarovo_olimpiets_2006_omaps.ocd'],
        bounds: [[60.1934467, 29.8071742], [60.1932334, 29.8094702], [60.1914841, 29.8067236]],
        author: 'VSLVSKY',
        owner: 'VSLVSKY',
        type: ['CITY']
    },
    {
        name: 'Малая спортивная арена "Петровский"',
        year: 2025,
        url: './maps/city/petrovsky_stadium_2025.webp',
        link: ['./original_maps/city/petrovsky_stadium_2025_omaps.gif','./original_maps/city/petrovsky_stadium_2025_omaps.ocd'],
        bounds: [[59.9539359, 30.2812654], [59.9529716, 30.2852458], [59.9523565, 30.2799404]],
        author: ['BLZRV_V','GLTV_Y'],
        owner: ['BLZRV_V','GLTV_YU'],
        type: ['CITY']
    },
    {
        name: 'Кировск',
        year: 2025,
        url: './maps/city/kirovsk_2025.webp',
        link: './original_maps/city/kirovsk_2025_omaps.jpg',
        bounds: [[59.8902287, 30.9890199], [59.8891414, 31.0032034], [59.8848891, 30.987711]],
        author: 'YGNV',
        owner: 'NKLSK',
        type: ['CITY']
    },
    {
        name: 'Осиновая Роща',
        year: 2013,
        url: './maps/city/osinovaja_roscha_2013.webp',
        link: './original_maps/city/osinovaja_roscha__2013_omaps.jpg',
        bounds: [[60.1113544, 30.249567], [60.1113544, 30.2733207], [60.1054408, 30.2497172]],
        author: 'MSPN',
        type: ['CITY']
    },
    {
        name: 'Газовая ул, АнтиФитнес',
        year: 2025,
        url: './maps/city/gazovaya_2025.webp',
        link: './original_maps/city/gazovaya_2025_omaps.jpg',
        info: '<a href="https://t.me/dlitelnyy/383">Совместная тренировка Длительного и Экросса</a>.',
        bounds: [[59.9686731, 30.2909374], [59.9686194, 30.2944136], [59.966348, 30.2909052]],
        author: ['KZHN_L','KSHN_D'],
        owner: 'DLITELNY',
        type: ['CITY'],
        zindex: 2
    },
    {
        name: 'Светлый Мир Внутри',
        year: 2025,
        url: './maps/city/light_world_inside_2025.webp',
        link: ['./original_maps/city/light_world_inside_2025_omaps.gif','./books/shirinyan_photo_orient_2026_omaps.pdf'],
        bounds: [[60.1315094, 29.9390852], [60.1308628, 29.9449539], [60.1278652, 29.9374652]],
        author: ['SHRNN','TRFMV_A'],
        owner: 'SHRNN',
        type: ['CITY','FOTO']
    },
    {
        name: 'Богатырский пр',
        year: 2025,
        url: './maps/city/bogatyrsky_2025.webp',
        bounds: [[60.0084479, 30.1978111], [60.0069247, 30.2121556], [60.0028645, 30.195322]],
        author: 'DRIBAS',
        owner: 'DRIBAS',
        type: ['CITY','SPRINT']
    },
    {
        name: 'ЖК "Морской фасад"',
        year: 2026,
        url: './maps/city/see_frontend_2026.webp',
        bounds: [[59.9580613, 30.2125955], [59.9571374, 30.2213073], [59.9518623, 30.2101493]],
        author: 'DRIBAS',
        owner: 'DRIBAS',
        type: ['CITY','SPRINT']
    },
    {
        name: 'пл Мужества',
        year: 2026,
        url: './maps/city/muzhestva_2026.webp',
        bounds: [[60.0015181, 30.3649235], [60.0015610, 30.3789568], [59.9965291, 30.3649449]],
        author: 'DRIBAS',
        owner: 'DRIBAS',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Юкковская коррекционная школа',
        year: 2008,
        url: './maps/city/yukki_special_boarding_school_2008.webp',
        link: ['./original_maps/schools/yukki_special_boarding_school_2008_omaps.gif','./original_maps/schools/yukki_special_boarding_school_2008_A_omaps.gif','./original_maps/schools/yukki_special_boarding_school_2008_B_omaps.gif'],
        bounds: [[60.1090929, 30.2814209], [60.1093121, 30.2831805], [60.1084138, 30.2818608]],
        author: 'DRBSHV',
        type: ['INDOOR']
    },
    {
        name: 'Физ-мат лицей №239',
        year: 2015,
        url: './maps/city/fml_239_2015.webp',
        link: './original_maps/city/fml_239_2015_omaps.gif',
        bounds: [[59.9451033, 30.3526175], [59.944335, 30.3525853], [59.9451356, 30.3516841]],
        type: ['INDOOR']
    },
    {
        name: 'Школа №491',
        year: 2026,
        url: './maps/city/school_491_2026.webp',
        link: ['./original_maps/schools/school_491_2026_1_omaps.gif','./original_maps/schools/school_491_2026_2_omaps.gif','./original_maps/schools/school_491_2026_3_omaps.gif','./original_maps/schools/school_491_2026_4_omaps.gif','./original_maps/schools/school_491_2026_5_omaps.gif','./original_maps/schools/school_491_2026_6_omaps.gif'],
        bounds: [[59.9382302, 30.43715], [59.938214, 30.4393172], [59.9374885, 30.4371929]],
        type: ['INDOOR'],
        author: 'RDNV_I',
        owner: 'RDNV_I'
    },
    {
        name: 'ТЦ МЕГА Парнас',
        year: 2026,
        url: './maps/city/mega_parnas_2026.webp',
        link: './original_maps/city/mega_parnas_2026_omaps.png',
        area: .15,
        bounds: [[60.0936586, 30.3791821], [60.0902242, 30.3842998], [60.0919736, 30.3746331]],
        author: ['MSTPNV','CHGRVSKY_M'],
        owner: 'OPEN_BAND',
        type: ['INDOOR']
    },
    {
        name: 'Пушкин, школа №407',
        year: 2026,
        url: './maps/city/pushkin_school_407_2026.png',
        bounds: [[59.7405904, 30.3940630], [59.7421474, 30.4184818], [59.7374545, 30.3948355]],
        owner: 'EGRV_EGR',
        in_work: true,
        order: {
            ready: 'Октябрь 2026',
            info: 'В данном районе ведутся работы по созданию спортивной карты. Планируемое использование - муниципальные соревнования Пушкинского района.<br />' +
                'Руководитель работ Ширинян А.А. Желающие принять участие в составлении этой карты могут обращаться к нему по адресу skishar@mail.ru и/или по телефону 8-921-324-5332.',
            author: 'SHRNN',
            owner: 'EGRV_EGR'
        },
        type: ['CITY']
    },
];
