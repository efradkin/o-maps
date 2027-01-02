let events2027 = [
    {
        id: 'SPB_20270103_1',
        date: '2027-01-03',
        name: 'Колтушская классика',
        place: 'Колтушская классика',
        fmt: 'классика',
        coord: [59.966652, 30.635902],
        o_site: '270103_bn',
        orgeo: 'koltushi_classic_2027',
        orgeo_live: true,
        endReg: '2027-01-02 20:00',
        bulletin: 'https://o-site.spb.ru/_races/270103_bn/270103_info.pdf',
        owner: 'WN'
    },
    {
        id: 'SPB_20270103_2',
        date: '2027-01-03',
        name: 'Новогоднее ориентирование',
        link: 'https://t.me/alpgornyak/296',
        place: 'Токсово, СКА',
        fmt: '15км, 20КП, 3ч КВ',
        coord: [60.15319, 30.56469],
        reg: 'https://docs.google.com/spreadsheets/d/1MnxibYBZ2ehQR4xHf1xZ908y3MMV4DiNjhAH6RymVZk/edit?usp=drivesdk'
    },
    {
        id: 'SPB_20270105_1',
        date: '2027-01-05',
        name: 'Рождественский выбор',
        place: 'Полюстровский парк, у квадратного пруда',
        coord: [59.960938, 30.429583],
        orgeo: 57674,
        owner: 'FENIX',
        endReg: '2026-12-30 23:55'
    },
    {
        id: 'SPB_20270109_1',
        date: '2027-01-09',
        place: 'Стеклянный',
        name: 'Открытие сезона',
        type: 'SKI',
        fmt: 'маркир',
        owner: 'SFSO_SPB',
        o_site: '260109_markir'
    },
    {
        id: 'SPB_20270110_1',
        date: '2027-01-10',
        place: 'Кировск',
        orgeo: 57639,
        orgeo_live: true,
        name: 'Рождественские старты, ЧиП ЛО',
        start: 'LO_CHAMP',
        type: 'SKI',
        fmt: 'спринт',
        coord: [59.899872, 31.009554],
        endReg: '2027-01-07 23:55'
    },
    {
        id: 'SPB_20270116_2',
        date: '2027-01-16',
        endDate: '2027-01-17',
        name: 'Региональный семинар',
        o_site: '270117_seminar',
        orgeo: 56813,
        endReg: '2027-01-01 00:00'
    },
    {
        id: 'SPB_20270117_1',
        date: '2027-01-17',
        place: 'Стеклянный',
        name: 'Открытие сезона, ЧиП ЛО, Чемпионат ВУЗов',
        start: 'LO_CHAMP',
        type: 'SKI',
        fmt: 'классика'
    },
    {
        id: 'SPB_20270117_2',
        date: '2027-01-17',
        name: 'Отборочный старт на смену «Академии Талантов»',
        o_site: '270117_AT',
        owner: 'SFSO_SPB'
    },
    {
        id: 'SPB_20270123_1',
        date: '2027-01-23',
        place: 'Стеклянный',
        name: 'ЧиП СПб, ЧиП ЛО',
        start: ['SPB_CHAMP','SPB_CHAMP_SKI','LO_CHAMP'],
        type: 'SKI',
        fmt: 'маркир',
        o_site: '260123_markir',
        o_reg: 1769,
        endReg: '2027-01-20'
    },
    {
        id: 'SPB_20270124_1',
        date: '2027-01-24',
        place: 'Стеклянный',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_SKI'],
        type: 'SKI',
        fmt: 'масстарт',
        o_site: '260124_LG_OS'
    },
    {
        id: 'SPB_20270110_2',
        date: '2027-01-24',
        place: 'Орехово',
        name: 'Зимний рогейн',
        link: 'https://www.multsport.ru/starts/winter-rogaine-27/',
        type: 'ROGAINE',
        fmt: '4',
        owner: 'MULTSPORT'
    },
    {
        id: 'SPB_20270206_1',
        date: '2027-02-06',
        place: 'Стеклянный',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_SKI'],
        type: 'SKI',
        fmt: 'спринт'
    },
    {
        id: 'SPB_20270206_2',
        date: '2027-02-06',
        name: 'ЛужSki рогейн - 2027',
        place: 'Луга, б/о Штоль',
        type: 'ROGAINE',
        coord: [58.726257, 29.812109],
        orgeo: 57252,
        endReg: '2027-02-03 22:00'
    },
    {
        id: 'SPB_20270207_1',
        date: '2027-02-07',
        place: 'Стеклянный',
        name: 'ЧиП СПб, ЧиП ЛО',
        start: ['SPB_CHAMP','SPB_CHAMP_SKI','LO_CHAMP'],
        type: 'SKI',
        fmt: 'лонг'
    },
    {
        id: 'SPB_20270214_1',
        date: '2027-02-14',
        place: 'Сестрорецк, парк Дубки',
        name: 'Снежная Тропа, 1-й этап',
        start: 'SNOW_WAY',
        fmt: 'спринт'
    },
    {
        id: 'SPB_20270221_1',
        date: '2027-02-21',
        place: 'Кировск',
        name: 'ЧиП ЛО',
        start: 'LO_CHAMP',
        type: 'SKI',
        fmt: 'масстарт',
        owner: 'SFSO_SPB'
    },
    {
        id: 'SPB_20270221_2',
        date: '2027-02-21',
        endDate: '2027-02-23',
        place: 'Зеркальный',
        name: 'Старты в Зеркальном',
        type: 'SKI',
        fmt: 'спринт, классика',
        owner: 'SFSO_SPB'
    },
    {
        id: 'SPB_20270222_1',
        date: '2027-02-22',
        place: 'Зеркальный',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_SKI'],
        type: 'SKI',
        fmt: 'эстафета 2х, эстафета 3х'
    },
    {
        id: 'SPB_20270223_1',
        date: '2027-02-21',
        name: 'Рогейн "Горный кросс-119"',
        start: 'GORNY_CROSS',
        place: 'Орехово, Трансмост б/о',
        o_site: '270221R',
        type: 'ROGAINE',
        fmt: '5, 3',
        coord: [60.460461, 30.292744],
        orgeo: 56720,
        endReg: '2027-02-20 19:00',
        bulletin: 'https://o-site.spb.ru/_races/270221R/270221R_info.pdf'
    },
    {
        id: 'SPB_20270223_2',
        date: '2027-02-23',
        place: 'Зеркальный',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_SKI'],
        type: 'SKI',
        fmt: 'классика'
    },
    {
        id: 'SPB_20270227_1',
        date: '2027-02-27',
        endDate: '2027-02-28',
        place: 'Зеркальный',
        name: 'Старты в Зеркальном',
        type: 'SKI',
        fmt: 'классика, спринт-масстарт',
        owner: 'SFSO_SPB'
    },
    {
        id: 'SPB_20270307_1',
        date: '2027-03-07',
        place: 'Ленинградская область, Всеволожский район',
        name: 'Чемпионат ВУЗов, открытый старт',
        type: 'SKI',
        fmt: 'классика',
        owner: 'SFSO_SPB'
    },
    {
        id: 'SPB_20270314_1',
        date: '2027-03-08',
        place: 'Южно-Приморский парк',
        name: 'Снежная Тропа, 2-й этап',
        start: 'SNOW_WAY',
        fmt: 'спринт'
    },
    {
        id: 'SPB_20270410_1',
        date: '2027-04-10',
        endDate: '2027-04-11',
        place: 'Сосновый Бор',
        name: 'Сосновоборские дюны',
        start: ['SOSNOVOBORSKY_DUNY', 'LO_CHAMP']
    },
    {
        id: 'SPB_20270424_1',
        date: '2027-04-24',
        place: 'Петергоф (ПУНК)',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_FOOT'],
        fmt: 'эстафета 2х2, эстафета 2х3'
    },
    {
        id: 'SPB_20270424_2',
        date: '2027-04-24',
        name: 'Кубок коротких рогейнов 2027 - 1-й этап',
        start: 'KKR',
        place: 'Шалово, озеро Торошино',
        type: 'ROGAINE',
        coord: [58.771473, 29.924406],
        orgeo: 57253
    },
    {
        id: 'SPB_20270425_1',
        date: '2027-04-25',
        place: 'Зеленогорск',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_FOOT'],
        fmt: 'спринт'
    },
    {
        id: 'SPB_20270501_1',
        date: '2027-05-01',
        place: 'Лужский р-н',
        name: 'Горный кросс',
        type: 'ROGAINE',
        fmt: '5(4), 2',
        coord: [58.719448, 29.81505],
        start: 'GORNY_CROSS',
        orgeo: 56721
    },
    {
        id: 'SPB_20270508_1',
        date: '2027-05-08',
        place: 'Ленинградская область',
        name: 'Посвященные Дню Победы в ВОВ',
        fmt: 'классика',
        owner: 'SFSO_SPB'
    },
    {
        id: 'SPB_20270509_1',
        date: '2027-05-09',
        endDate: '2027-05-10',
        place: 'Ленинградская область, Выборгский район',
        name: 'Выборгская Тройка',
        start: 'VYBORGSKY_TROIKA',
    },
    {
        id: 'SPB_20270515_1',
        date: '2027-05-15',
        place: 'Болотная станция',
        name: 'Змей Горыныч',
        fmt: 'эстафета',
        owner: 'KUZMOLOVO'
    },
    {
        id: 'SPB_20270516_1',
        date: '2027-05-16',
        place: 'Лемболово',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_FOOT'],
        fmt: 'классика'
    },
    {
        id: 'SPB_20270522_1',
        date: '2027-05-22',
        place: 'Лейпясуо',
        name: 'ЧиП ЛО',
        start: 'LO_CHAMP',
        fmt: 'эстафета 2х'
    },
    {
        id: 'SPB_20270522_2',
        date: '2027-05-22',
        endDate: '2027-05-23',
        name: 'Весенний Марш-Бросок',
        start: 'MB',
        place: 'озеро Пууканлампи',
        type: 'ROGAINE',
        coord: [60.798416, 29.8538],
        orgeo: 57128
    },
    {
        id: 'SPB_20270523_1',
        date: '2027-05-23',
        place: 'Сосново',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_FOOT'],
        fmt: 'лонг'
    },
    {
        id: 'SPB_20270529_1',
        date: '2027-05-29',
        endDate: '2027-05-30',
        name: 'BikeAdventure весна 2027',
        start: 'BA',
        place: 'озеро Восход',
        type: 'ROGAINE',
        coord: [60.8531, 29.088594],
        orgeo: 57126
    },
    {
        id: 'SPB_20270530_1',
        date: '2027-05-30',
        place: 'Крестовский остров',
        name: 'Российский Азимут СПб',
        fmt: 'спринт',
        owner: 'SFSO_SPB'
    },
    {
        id: 'SPB_20270605_1',
        date: '2027-06-05',
        endDate: '2027-06-06',
        place: 'Кузнечное',
        orgeo: 56719,
        name: 'Горный кросс',
        type: 'ROGAINE',
        fmt: '24, 8(7), 3',
        coord: [61.122356, 29.884197],
        map: 'kuznechnoe_2009',
        start: 'GORNY_CROSS'
    },
    {
        id: 'SPB_20270606_1',
        date: '2027-06-06',
        place: 'Ленинградская область',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_MTBO'],
        type: 'VELO',
        fmt: 'спринт'
    },
    {
        id: 'SPB_20270612_1',
        date: '2027-06-12',
        endDate: '2027-06-14',
        place: 'Ленинградская область',
        name: 'Невский Азимут',
        start: 'NA'
    },
    {
        id: 'SPB_20270612_2',
        date: '2027-06-12',
        place: 'Ленинградская область, Выборгский район',
        name: 'Пирамида',
        fmt: 'ночная эстафета',
        owner: 'NW'
    },
    {
        id: 'SPB_20270613_1',
        date: '2027-06-13',
        place: 'Ленинградская область, Выборгский район',
        name: 'Каменюкола',
        fmt: 'детская эстафета',
        owner: 'NW'
    },
    {
        id: 'SPB_20270619_1',
        date: '2027-06-19',
        name: 'Кубок коротких рогейнов 2027 - 2-й этап',
        start: 'KKR',
        place: 'Ламмин-Суо',
        type: 'ROGAINE',
        coord: [60.248142, 29.806665],
        orgeo: 57254
    },
    {
        id: 'SPB_20270703_1',
        date: '2027-07-03',
        place: 'Орехово',
        name: 'Горный кросс',
        type: 'ROGAINE',
        fmt: '6(5), 3',
        start: 'GORNY_CROSS'
    },
    {
        id: 'SPB_20270724_1',
        date: '2027-07-24',
        endDate: '2027-07-25',
        name: '8-й Лужский приключенческий рогейн',
        place: 'озеро Малые Толони',
        type: 'ROGAINE',
        coord: [58.695415, 29.846569],
        orgeo: 57260,
        owner: 'SHBN'
    },
    {
        id: 'SPB_20270731_1',
        date: '2027-07-31',
        endDate: '2027-08-15',
        place: 'Кисловодск, Ставропольский край',
        name: 'УТС Горного кросса',
        info: 'Учебно-тренировочный сбор. Восхождение на Эльбрус с севера.',
        region: 'STAVROPOL',
        owner: 'GORNY_CROSS'
    },
    {
        id: 'SPB_20270807_1',
        date: '2027-08-07',
        name: 'Кубок коротких рогейнов 2027 - 3-й этап /Рогейн на холмах Яппиля',
        start: 'KKR',
        place: 'Яппиля, Озеро Смолянское',
        type: 'ROGAINE',
        coord: [60.250626, 29.118456],
        orgeo: 57255
    },
    {
        id: 'SPB_20270808_1',
        date: '2027-08-08',
        place: 'Санкт-Петербург, Ленинградская область',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_MTBO'],
        type: 'VELO',
        fmt: 'масстарт'
    },
    {
        id: 'SPB_20270829_1',
        date: '2027-08-29',
        place: 'Выборг',
        name: 'ЧиП ЛО',
        start: 'LO_CHAMP',
        fmt: 'масстарт'
    },
    {
        id: 'SPB_20270905_1',
        date: '2027-09-05',
        place: 'Вещево',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_FOOT'],
        fmt: 'лонг-масстарт'
    },
    {
        id: 'SPB_20270911_1',
        date: '2027-09-11',
        place: 'Ленинградская область',
        name: 'Петербургская осень',
        start: 'SPB_AUTUMN'
    },
    {
        id: 'SPB_20270912_1',
        date: '2027-09-12',
        place: 'Лемболово',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_FOOT'],
        fmt: 'эстафета 3х'
    },
    {
        id: 'SPB_20270918_1',
        date: '2027-09-18',
        place: 'Молодёжное, ст. Мухино',
        name: 'Горный кросс',
        type: 'ROGAINE',
        fmt: '5(4), 2',
        coord: [60.261944, 29.5341],
        map: 'molodezhnoe_gk_2024',
        start: 'GORNY_CROSS'
    },
    {
        id: 'SPB_20270923_1',
        date: '2027-09-23',
        endDate: '2027-09-26',
        place: 'Зеркальный',
        name: 'Старты в Зеркальном',
        fmt: 'выбор, классика, спринт',
        owner: 'SFSO_SPB'
    },
    {
        id: 'SPB_20270925_2',
        date: '2027-09-25',
        place: 'Санкт-Петербург',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_MTBO'],
        type: 'VELO',
        fmt: 'классика'
    },
    {
        id: 'SPB_20270926_2',
        date: '2027-09-26',
        place: 'Ленинградская область, Выборгский район',
        name: 'Марафон на холмах Яппиля',
        fmt: 'марафон, лонг-масстарт, масстарт',
        owner: 'SFSO_SPB'
    },
    {
        id: 'SPB_20271002_1',
        date: '2027-10-02',
        endDate: '2027-10-03',
        place: 'Ленинградская область, Приозерский район',
        name: 'Гран-при Владимира Алексеева',
        fmt: 'классика, лонг',
        start: 'LO_CHAMP',
        owner: 'WN'
    },
    {
        id: 'SPB_20271009_1',
        date: '2027-10-09',
        endDate: '2027-10-10',
        place: 'Выборг',
        name: 'Золотая осень, ЧиП ЛО',
        start: 'LO_CHAMP',
        owner: 'VYBORG',
    },
    {
        id: 'SPB_20271009_2',
        date: '2027-10-09',
        place: 'Кавголово',
        name: 'Горный кросс',
        type: 'ROGAINE',
        fmt: '1–2',
        info: 'Тренировка ГК. По выбору 1–2 часа бегом или на велосипеде.',
        coord: [60.172356, 30.525661],
        map: 'kavgolovo_2017',
        start: 'GORNY_CROSS'
    },
    {
        id: 'SPB_20271009_3',
        date: '2027-10-09',
        name: 'BikeAdventure осень 2027',
        start: 'BA',
        place: 'Приозерский',
        type: 'ROGAINE',
        orgeo: 57259
    },
    {
        id: 'SPB_20271010_2',
        date: '2027-10-10',
        place: 'Ленинградская область',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_MTBO'],
        type: 'VELO',
        fmt: 'эстафета 2х'
    },
    {
        id: 'SPB_20271016_1',
        date: '2027-10-16',
        place: 'Санкт-Петербург, Курортный район',
        name: 'Памяти тренеров',
        fmt: 'спринт',
        owner: 'SFSO_SPB'
    },
    {
        id: 'SPB_20271016_2',
        date: '2027-10-16',
        place: 'Зеленогорск',
        name: 'Чемпионат СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_FOOT'],
        fmt: 'выбор, ночное'
    },
    {
        id: 'SPB_20271016_3',
        date: '2027-10-16',
        endDate: '2027-10-17',
        name: 'Осенний Марш-Бросок 2027',
        start: 'MB',
        place: 'Приозерский',
        type: 'ROGAINE',
        orgeo: 57257
    },
    {
        id: 'SPB_20271017_1',
        date: '2027-10-17',
        place: 'Зеленогорск',
        name: 'ЧиП СПб',
        start: ['SPB_CHAMP','SPB_CHAMP_FOOT'],
        fmt: 'масстарт'
    },
    {
        id: 'SPB_20271023_1',
        date: '2027-10-23',
        place: 'Ленинградская область',
        name: '50 вёрст',
        fmt: 'ночная эстафета',
        owner: 'NW'
    },
    {
        id: 'SPB_20271023_2',
        date: '2027-10-24',
        place: 'Ленинградская область',
        name: '5 вёрст',
        fmt: 'детская эстафета',
        owner: 'NW'
    },
    {
        id: 'SPB_20271024_1',
        date: '2027-10-24',
        place: 'Ленинградская область',
        name: 'Чемпионат ВУЗов',
        fmt: 'классика',
        owner: 'SFSO_SPB'
    },
    {
        id: 'SPB_20271104_1',
        date: '2027-11-04',
        place: 'Ленинградская область',
        name: 'Осенний марафон',
        start: 'AUTUMN_MARATHON'
    },
    {
        id: 'SPB_20271105_1',
        date: '2027-11-05',
        place: 'Орехово',
        name: 'Горный кросс, финал Кубка ГК',
        type: 'ROGAINE',
        fmt: '6(5), 3',
        info: 'Финал Кубка ГК.',
        start: 'GORNY_CROSS'
    },
    {
        id: 'SPB_20271113_1',
        date: '2027-11-13',
        name: 'Кубок коротких рогейнов 2027 - 4-й этап /Рогейн на Лужских берегах',
        start: 'KKR',
        place: 'Луга, б/о Штоль',
        type: 'ROGAINE',
        coord: [58.726257, 29.812109],
        orgeo: 57256,
        owner: 'SHBN'
    },
    {
        id: 'SPB_20271114_1',
        date: '2027-11-14',
        place: 'Санкт-Петербург, Курортный район',
        name: 'Первенство ГБУ ДО СШОР им. В. Коренькова',
        fmt: 'спринт',
    },
    {
        id: 'SPB_20271121_1',
        date: '2027-11-21',
        place: 'Санкт-Петербург',
        name: 'Снежная Тропа, 3-й этап',
        start: 'SNOW_WAY',
        fmt: 'спринт'
    },
    {
        id: 'SPB_20271205_1',
        date: '2027-12-05',
        place: 'Санкт-Петербург, Курортный район',
        name: 'Первенство ГБУ ДО СШОР им. В. Коренькова',
        fmt: 'спринт'
    },
    {
        id: 'SPB_20271212_1',
        date: '2027-12-12',
        place: 'Санкт-Петербург',
        name: 'Снежная Тропа, 4-й этап',
        start: 'SNOW_WAY',
        fmt: 'спринт'
    }
];
