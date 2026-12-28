let pskovMaps = [
    // --- Псков ---
    {
        name: 'Печорский район',
        date: '2010-06-05',
        start: 'RRC',
        url: './maps/other/malska_dolina_rogaine_2010.webp',
        link: 'https://7rrc.rogaining.ru/download/7rrc_map24.jpg',
        local_link: './external/original_maps/other/malska_dolina_rogaine_2010_omaps.jpg',
        info: '<a href="https://7rrc.rogaining.ru/">7-й Чемпионат России по рогейну</a>.',
        bounds: [[57.8717836, 27.7082062], [57.8518308, 28.0298996], [57.7233569, 27.6755047]],
        author: 'LSHV_A',
        owner: 'PSKOV_RUS',
        type: ['ROGAINE']
    },
    {
        name: 'Алоль',
        date: '2013-07-26',
        major: true,
        url: './maps/other/alol_rogaine_2013.webp',
        link: 'https://wrc2013.rogaining.ru/results/wrc2013_map.jpg',
        local_link: './external/original_maps/other/alol_rogaine_2013_omaps.jpg',
        info: '<a href="https://wrc2013.rogaining.ru/ru/">11-й Чемпионат мира по рогейну</a>.',
        bounds: [[56.5721564, 28.8171387], [56.5453848, 29.1393471], [56.4090106, 28.7731934]],
        author: ['MNKV','SMKN_S','SBLV_S','KSTLV_E'],
        owner: 'PSKOV_RUS',
        type: ['ROGAINE'],
        start: 'WRC'
    },
    {
        name: 'Андреева гора',
        date: '1996-09-07',
        url: './maps/pskov/andreeva_gora_1996_09_07.webp',
        link: './original_maps/pskov/andreeva_gora_1996_09_07_omaps.webp',
        info: 'XVI-й Чемпионат России. Спринт-полуфинал. <a href="./docs/1996/1996_russia_champions_omaps.jpg">Чемпионы</a>.',
        bounds: [[56.4576296, 28.9625788], [56.4537405, 29.0087128], [56.4271462, 28.953867]],
        author: ['LNTV','MTN_Y','FMN_I','JANN_Y','ALSHN'],
        owner: 'PSKOV_RUS',
        start: 'RUS'
    },
    {
        name: 'Митковицы',
        date: '1990-07-31',
        major: true,
        url: './maps/pskov/mitkovitsji_1990_07_31.webp',
        link: './original_maps/pskov/mitkovitsji_1990_07_31_omaps.webp',
        info: 'GRAND PRIX. Кубок СССР.',
        bounds: [[57.80158, 27.6949024], [57.796686, 27.7552414], [57.770009, 27.6840019]],
        author: ['EKHLKV','KRZHV','CHNTSV','CHRNH_Y','JANN_Y'],
        owner: 'PSKOV_RUS'
    },
    {
        name: 'Изборск, оз Любенец',
        year: 1989,
        url: './maps/pskov/lubenets_winter_1989.webp',
        link: './original_maps/pskov/lubenets_winter_1989_omaps.webp',
        info: 'Карта района <a href="https://rufso.ru/wp-content/uploads/2024/05/Aleshin_Alol.pdf">несостоявшегося</a> I зимнего чемпионата СССР.',
        bounds: [[57.6561474, 27.794981], [57.6512796, 27.8650188], [57.5957592, 27.7811623]],
        type: ['WINTER'],
        logo: 'ussr_pskov_winter_1989.webp',
        author: ['ARTMV','BLNKN_N','VHTV_A','GZTLN','GSMNV_R','KNDRSHKN_V','LVN_B','MTVV','MTN_Y','PTRV_V','PPV_V','SVIR_A','SCHV_V','KHDNKCH','SCHRV_A','JANN_Y'],
        owner: 'PSKOV_RUS',
        start: ['SKI_USSR','SKI_USSR_1989']
    },
    {
        name: 'Изборск, Котья гора',
        date: '2017-05-19',
        url: './maps/pskov/kotia_gora_2017_05_19.webp',
        link: './original_maps/pskov/kotia_gora_2017_05_19_omaps.webp',
        info: 'Чемпионат России.',
        bounds: [[57.6549764, 27.8057528], [57.6518307, 27.8516722], [57.6239436, 27.7984142]],
        owner: 'PSKOV_RUS',
        start: 'RUS'
    },
    {
        name: 'Корытово',
        year: 1,
        url: './maps/pskov/korytovo_retro.webp',
        link: './original_maps/pskov/korytovo_retro_omaps.jpg',
        bounds: [[57.7871477, 28.3167458], [57.7861869, 28.3500481], [57.7677888, 28.3171749]],
        owner: 'PSKOV_RUS'
    },
    {
        name: 'Корытово',
        year: 1989,
        url: './maps/pskov/korytovo_1989.webp',
        link: ['./original_maps/pskov/korytovo_1989_omaps.jpg','./original_maps/pskov/korytovo_1989_winter_omaps.jpg'],
        bounds: [[57.7927292, 28.3307362], [57.7919744, 28.3618498], [57.7681321, 28.3245564]],
        author: ['CHRNH_Y','NKTN_A'],
        editor: 'KHDNKCH',
        owner: 'PSKOV_RUS',
        type: ['FOREST','WINTER']
    },
    {
        name: 'Корытово',
        year: 2001,
        url: './maps/pskov/korytovo_2001.webp',
        link: ['./original_maps/pskov/korytovo_2001_omaps.jpg','./original_maps/pskov/korytovo_2001_russia_cup_omaps.jpg'],
        start: 'RUS_CUP',
        bounds: [[57.7918371, 28.3300495], [57.7916084, 28.3555412], [57.7686815, 28.3293629]],
        author: ['KBRSKY','KHLMV_A','CHRNH_Y','NKTN_A','KHDNKCH','LSHV_A','NKTN_D','NKTN_V'],
        owner: 'PSKOV_RUS'
    },
    {
        name: 'Корытово',
        year: 2018,
        url: './maps/pskov/korytovo_2018.webp',
        link: './original_maps/pskov/korytovo_2018_omaps.jpg',
        bounds: [[57.791231, 28.3321309], [57.7912538, 28.3406067], [57.7842422, 28.331573]],
        author: 'KRTSHV',
        owner: 'PSKOV_RUS',
        type: ['SPRINT']
    },
    {
        name: 'Корытово',
        year: 2019,
        url: './maps/pskov/korytovo_2019.webp',
        link: './original_maps/pskov/korytovo_2019_omaps.jpg',
        bounds: [[57.7926377, 28.3359289], [57.7924318, 28.3446407], [57.7871877, 28.3351028]],
        author: 'SLDTSKY',
        owner: 'PSKOV_RUS',
        type: ['SPRINT']
    },
    {
        name: 'Корытово',
        year: 2020,
        url: './maps/pskov/korytovo_2020.webp',
        link: './original_maps/pskov/korytovo_2020_omaps.jpg',
        bounds: [[57.7924776, 28.3358753], [57.7924318, 28.3449626], [57.7869761, 28.3342767]],
        author: 'SRBRNTSKY',
        owner: 'PSKOV_RUS',
        type: ['SPRINT']
    },
    {
        name: 'Выбуты',
        year: 2021,
        url: './maps/pskov/vybuty_2021.webp',
        link: './original_maps/pskov/vybuty_2021_omaps.gif',
        bounds: [[57.732935, 28.2638311], [57.7299793, 28.2955885], [57.7084348, 28.2555056]],
        author: 'TTYNN_V',
        owner: 'O_PSKOV'
    },
    {
        name: 'Аэропорт',
        year: 2021,
        url: './maps/pskov/pskov_aeroport_2021.webp',
        link: './original_maps/pskov/pskov_aeroport_2021_omaps.gif',
        bounds: [[57.7820229, 28.3645964], [57.779323, 28.3867407], [57.7648589, 28.3594894]],
        owner: 'O_PSKOV'
    },
    {
        name: 'Псков',
        date: '2024-06-23',
        url: './maps/pskov/pskov_rogaine_2024_06_03.webp',
        link: './original_maps/pskov/pskov_rogaine_2024_06_03_omaps.webp',
        o_gps: 19853,
        info: 'Негативный рогейн.',
        bounds: [[57.8368474, 28.3246851], [57.8322781, 28.3747673], [57.7974407, 28.3121538]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['ROGAINE']
    },
    {
        name: 'Псков, центр',
        year: 2003,
        url: './maps/pskov/pskov_kremlin_2003.webp',
        link: './original_maps/pskov/pskov_kremlin_2003_omaps.jpg',
        info: '1100 лет городу Пскову.',
        start: 'RUS_CUP',
        bounds: [[57.8271483, 28.3247924], [57.8267027, 28.3546185], [57.8165666, 28.3249426]],
        author: ['SHSHKV','LSHV_A'],
        owner: 'PSKOV_RUS',
        type: ['CITY']
    },
    {
        name: 'Плехановский посад',
        year: 2020,
        url: './maps/pskov/plehanovsky_posad_2020.webp',
        link: './original_maps/pskov/plehanovsky_posad_2020_omaps.gif',
        bounds: [[57.8240518, 28.3464861], [57.824029, 28.3689094], [57.8089083, 28.3464861]],
        author: 'ABRSMV',
        owner: 'O_PSKOV',
        type: ['CITY']
    },
    {
        name: 'Ваулины горы',
        year: 2003,
        url: './maps/pskov/vauliny_hills_2003.webp',
        link: './original_maps/pskov/vauliny_hills_2003_omaps.jpg',
        info: '1100 лет городу Пскову.',
        start: 'RUS_CUP',
        bounds: [[57.891657, 28.2926273], [57.890813, 28.3143425], [57.8682687, 28.2889795]],
        author: ['PRVLO','SMKN_S','TRNV_V','JANN_Y'],
        owner: 'PSKOV_RUS',
        type: ['CITY']
    },
    {
        name: 'оз Белое',
        year: 1999,
        url: './maps/pskov/white_lake_1999.webp',
        link: './original_maps/pskov/white_lake_1999_omaps.jpg',
        bounds: [[56.4575585, 28.9739513], [56.4491631, 29.0783215], [56.4188865, 28.9669991]],
        author: ['ALSHN','ANNNKV','GLVNV_V','GRV_S','LVN_B','LNTV','MTN_Y','MKHLEV_A','PPV_V','SVIR_A','TRNV_V','TRNV_VL','JANN_Y'],
        owner: 'PSKOV_RUS'
    },
    {
        name: 'оз Велье',
        year: 2012,
        url: './maps/pskov/velie_2012.webp',
        link: ['./original_maps/pskov/velie_2012_omaps.gif','./original_maps/pskov/velie_2012_omaps.webp','./original_maps/pskov/velie_2012_course_omaps.webp'],
        info: 'Карта составлена в 2011-2012гг семинаром по картографии под руководством Владимира Люка, начальник учебного процесса - Виктор Алёшин.',
        bounds: [[56.5663638, 28.8749027], [56.5627933, 28.9287186], [56.5347608, 28.8676929]],
        author: ['ALFRV','KLNN_B','KRMV_H','LUK_V','OGRZKV','MLSHNKO_V','PZGRV','SRV_A','YUDNTSV','ZHCHKV_V','ILCJVA','KTKVA_E','KCHNV_D','MRKN_S','MHVA_N','SRBRKV_S','SHVDV_A'],
        owner: 'PSKOV_RUS'
    },
    {
        name: 'Мякишево',
        date: '1982-08-25',
        url: './maps/pskov/myakishevo_1982_08_25.webp',
        link: ['./original_maps/pskov/myakishevo_1982_08_25_clean_omaps.webp','./original_maps/pskov/myakishevo_1982_08_25_courses_omaps.webp'],
        gps: {
            'Святкин':'./original_maps/pskov/myakishevo_1982_08_25_svyatkin_omaps.webp'
        },
        bounds: [[56.5870949, 28.9654541], [56.5848025, 29.0258789], [56.5515828, 28.9609051]],
        author: ['GZTLN','KHDNKCH','SCHRV_A'],
        owner: 'PSKOV_RUS',
        results: './docs/1982/1982_ussr_champ_results_omaps.xlsx',
        start: ['USSR_1982','USSR']
    },
    {
        name: 'Лукавец',
        date: '1982-08-27',
        url: './maps/pskov/lukavets_1982_08_27.webp',
        link: ['./original_maps/pskov/lukavets_1982_08_27_omaps.webp','./original_maps/pskov/lukavets_1982_08_27_m21_omaps.webp'],
        bounds: [[56.2748145, 30.5957651], [56.2731943, 30.6350327], [56.2518861, 30.5915594]],
        author: ['AFNSV_L','GLVNV_V','KRZHV','TRNV_V'],
        owner: 'PSKOV_RUS',
        results: './docs/1982/1982_ussr_champ_results_omaps.xlsx',
        start: ['USSR_1982','USSR']
    },
    {
        name: 'Аболенье',
        date: '1996-09-05',
        url: './maps/other/abolenie_1996_09_05.webp',
        link: './original_maps/other/abolenie_1996_09_05_omaps.jpg',
        info: 'XVI-й Чемпионат России. Финал. <a href="./docs/1996/1996_russia_champions_omaps.jpg">Чемпионы</a>.',
        bounds: [[56.5489334, 29.0099144], [56.5459999, 29.0685368], [56.5029656, 28.9996147]],
        author: ['JANN_Y','MTVV','FMN_I','ALSHN'],
        owner: 'PSKOV_RUS',
        start: 'RUS'
    },
    {
        name: 'Алоль',
        year: 2021,
        url: './maps/pskov/alol_2021.webp',
        bounds: [[56.4418572, 29.1601181], [56.4373496, 29.2045784], [56.4075859, 29.1494751]],
        author: 'GRV_S',
        owner: 'PSKOV_RUS',
        hidden: true
    },
    {
        name: 'Ольгинская, Седьмое небо',
        year: 2019,
        url: './maps/pskov/olginskaya_2019.webp',
        bounds: [[57.8269541, 28.3142567], [57.8270912, 28.328805], [57.8057645, 28.3142138]],
        author: 'GLTV_D',
        owner: 'KUZMIN_PSKOV',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Аллея ветеранов',
        year: 2020,
        url: './maps/pskov/veterans_yalley_2020.webp',
        bounds: [[57.8198923, 28.2829499], [57.819858, 28.2934427], [57.8124233, 28.2829607]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'ул Алтаева',
        year: 2022,
        url: './maps/pskov/altaeva_2022.webp',
        bounds: [[57.8367789, 28.354125], [57.8357965, 28.3630729], [57.830473, 28.3518291]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Будник',
        year: 2023,
        url: './maps/pskov/budnik_2023.webp',
        o_gps: 16195,
        bounds: [[57.7460148, 28.4151936], [57.7421899, 28.453474], [57.7330953, 28.410902]],
        author: 'GLTV_D',
        owner: 'GLTV_D'
    },
    {
        name: 'Варлаамовская башня',
        year: 2020,
        url: './maps/pskov/varlaamovskaya_tower_2020.webp',
        bounds: [[57.8275596, 28.322711], [57.8274682, 28.3330536], [57.8234005, 28.3227539]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Дельта реки Великой',
        page: 'pskov',
        year: 2021,
        url: './maps/pskov/delta_velikaya_river_2021.webp',
        hidden: true,
        info: '<p class="restricted-text">Права собственности на карту оспариваются.</p>',
        bounds: [[57.9008485, 28.0650043], [57.8863418, 28.2340908], [57.8455732, 28.0485249]],
        author: 'GLTV_D',
        type: ['ROGAINE']
    },
    {
        name: 'Дендрарий',
        year: 2023,
        url: './maps/pskov/dendrariy_2023.webp',
        bounds: [[57.8106687, 28.3263373], [57.8098914, 28.3342338], [57.8032036, 28.3230972]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Дом Офицеров',
        year: 2018,
        url: './maps/pskov/officers_house_2018.webp',
        bounds: [[57.8117204, 28.3062959], [57.8118461, 28.3251572], [57.8040268, 28.3061028]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Запсковье',
        year: 2018,
        url: './maps/pskov/zapskovie_2018.webp',
        bounds: [[57.8301988, 28.3330965], [57.8302902, 28.3598328], [57.8199266, 28.3323884]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Застенная ул',
        year: 2023,
        url: './maps/pskov/zastennaya_2023.webp',
        bounds: [[57.8317983, 28.3345985], [57.8313299, 28.3408427], [57.8266113, 28.3327532]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'ул Труда, 12-й мкрр-он',
        year: 2023,
        url: './maps/pskov/lenta_work_2023.webp',
        bounds: [[57.8450936, 28.3421302], [57.8438602, 28.3545327], [57.8384237, 28.3398557]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Лицей №2',
        year: 2022,
        url: './maps/pskov/pskov_school_2_2022.webp',
        bounds: [[57.8147036, 28.3050084], [57.8145379, 28.3141708], [57.8092284, 28.3049977]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Лоси',
        year: 2024,
        url: './maps/pskov/elks_2024.webp',
        bounds: [[57.5155463, 28.1739664], [57.5127803, 28.2014751], [57.501899, 28.169632]],
        author: 'GLTV_D',
        owner: 'GLTV_D'
    },
    {
        name: 'рынок Нива',
        year: 2023,
        url: './maps/pskov/niva_market_2023.webp',
        bounds: [[57.8237547, 28.2768559], [57.8224406, 28.2890868], [57.8176409, 28.2747316]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Никольская ул',
        year: 2023,
        url: './maps/pskov/nikolskaya_2023.webp',
        bounds: [[57.8299018, 28.2772636], [57.8288507, 28.2894301], [57.8247831, 28.2755899]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['PARK']
    },
    {
        name: 'Финский парк (Куопио)',
        year: 2022,
        url: './maps/pskov/pskov_suomi_2022.webp',
        bounds: [[57.8239604, 28.3447051], [57.8228634, 28.3554983], [57.8178123, 28.3427739]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['PARK']
    },
    {
        name: 'Овсище',
        year: 2022,
        url: './maps/pskov/ovsische_2022.webp',
        bounds: [[57.8432207, 28.2839155], [57.8433349, 28.3063817], [57.83454, 28.2838511]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'ул Калинина',
        year: 2022,
        url: './maps/pskov/pskov_kalinina_2022.webp',
        bounds: [[57.8108745, 28.3310366], [57.8099257, 28.3413148], [57.8024147, 28.3279252]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Паклино',
        year: 2022,
        url: './maps/pskov/paklino_2022.webp',
        bounds: [[57.8618086, 28.426609], [57.8617629, 28.4487104], [57.8534064, 28.4273386]],
        author: 'GLTV_D',
        owner: 'GLTV_D'
    },
    {
        name: 'Печорская',
        year: 2020,
        url: './maps/pskov/pechorskaya_2020.webp',
        bounds: [[57.8169323, 28.2774568], [57.816818, 28.2878745], [57.8108859, 28.2768345]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Печоры, Паломнический центр',
        year: 2022,
        url: './maps/pskov/pechory_pilgrimage_center_2022.webp',
        bounds: [[57.8276053, 27.6020443], [57.8267827, 27.6110995], [57.8226635, 27.6004672]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Пристань',
        year: 2021,
        url: './maps/pskov/pier_2022.webp',
        bounds: [[57.7537551, 28.3280754], [57.7516485, 28.3487606], [57.7387768, 28.3229685]],
        author: 'GLTV_D',
        owner: 'GLTV_D'
    },
    {
        name: 'Псков, Летний сад',
        year: 2023,
        url: './maps/pskov/pskov_summer_garden_2023.webp',
        bounds: [[57.8177495, 28.3454776], [57.8176066, 28.3505738], [57.8135149, 28.3441043]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['PARK']
    },
    {
        name: 'Петровская ул',
        year: 2023,
        url: './maps/pskov/pskov_petrovskaya_2023.webp',
        bounds: [[57.8267313, 28.3155119], [57.8261257, 28.3217454], [57.8212065, 28.3136451]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Пароменская ул',
        year: 2023,
        url: './maps/pskov/pskov_paromenskaya_2023.webp',
        bounds: [[57.8225835, 28.3079481], [57.8212979, 28.3217132], [57.8174352, 28.3062315]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'ул Шестака',
        year: 2018,
        url: './maps/pskov/shestaka_2018.webp',
        bounds: [[57.8141436, 28.2897305], [57.8141778, 28.3048153], [57.8051586, 28.2896447]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Сиреневый бульвар',
        year: 2023,
        url: './maps/pskov/lilac_boulevard_2023.webp',
        bounds: [[57.8404568, 28.3378386], [57.8394403, 28.3492112], [57.8353053, 28.336122]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'сквер им 60-летия Великого Октября',
        year: 2026,
        url: './maps/pskov/october_square_2026.webp',
        link: './original_maps/pskov/october_square_2026_omaps.webp',
        info: 'Корректировка СШОР им. Коренькова, СПб',
        bounds: [[57.8186866, 28.3163917], [57.8185438, 28.3236015], [57.8163609, 28.3162844]],
        author: 'TMKN',
        owner: 'TMKN',
        type: ['PARK']
    },
    {
        name: 'сквер Искусств',
        year: 2021,
        url: './maps/pskov/arts_square_2021.webp',
        bounds: [[57.8187723, 28.3164668], [57.818298, 28.3217561], [57.816658, 28.3157909]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['PARK']
    },
    {
        name: 'Солнечная ул',
        year: 2022,
        url: './maps/pskov/sunny_street_2022.webp',
        bounds: [[57.7972349, 28.3448982], [57.7972692, 28.3531165], [57.7941473, 28.3448231]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Старокоммунальная ул',
        year: 2023,
        url: './maps/pskov/starokommunalnaya_2023.webp',
        bounds: [[57.8250117, 28.2993865], [57.8236976, 28.3127117], [57.820018, 28.2977128]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'сквер Пограничников',
        year: 2021,
        url: './maps/pskov/border_suards_square_2021.webp',
        bounds: [[57.8361278, 28.3407032], [57.8357508, 28.3459604], [57.8339003, 28.3397377]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['PARK']
    },
    {
        name: 'Текстильная ул',
        year: 2022,
        url: './maps/pskov/tekstilnaya_2022.webp',
        bounds: [[57.8379325, 28.3454776], [57.8369959, 28.3549833], [57.8319239, 28.3434069]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Красноармейская ул',
        year: 2023,
        url: './maps/pskov/krasnoarmeyskaya_2023.webp',
        bounds: [[57.8156408, 28.3174324], [57.8151836, 28.3231831], [57.8122919, 28.3163166]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Черёха, парк Выпускников',
        year: 2021,
        url: './maps/pskov/cherecha_2021.webp',
        bounds: [[57.7676057, 28.3576441], [57.7626155, 28.3819342], [57.7486714, 28.3449841]],
        author: 'GLTV_D',
        owner: 'GLTV_D'
    },
    {
        name: 'Щиглицы',
        year: 2020,
        url: './maps/pskov/schiglitsy_2020.webp',
        bounds: [[57.8560722, 28.1501484], [57.8554272, 28.1581306], [57.8495186, 28.1481957]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'мост Александра Невского',
        year: 2018,
        url: './maps/pskov/nevskogo_bridge_2018.webp',
        bounds: [[57.8286793, 28.2781434], [57.8287136, 28.310287], [57.8216179, 28.2784438]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['CITY','SPRINT']
    },
    {
        name: 'Янино',
        year: 2023,
        url: './maps/pskov/yanino_2023.webp',
        bounds: [[58.1062075, 28.2508278], [58.1023981, 28.2873058], [58.0931448, 28.2432318]],
        author: 'GLTV_D',
        owner: 'GLTV_D'
    },
    {
        name: 'Званское оз',
        year: 2024,
        url: './maps/pskov/zvanskoe_2024.webp',
        link: './original_maps/pskov/zvanskoe_2024_omaps.gif',
        bounds: [[57.8967548, 28.6250067], [57.8956486, 28.638289], [57.8904937, 28.6231613]],
        author: 'GLTV_D',
        owner: 'GLTV_D',
        type: ['SPECIAL']
    },

    {
        name: 'Муровицы',
        year: 2022,
        url: './maps/pskov/murovitsi_2022.webp',
        link: './original_maps/pskov/murovitsi_2022_omaps.gif',
        bounds: [[57.892022, 28.142252], [57.8880528, 28.1745672], [57.8705283, 28.1344843]],
        owner: 'O_PSKOV'
    },


    /* --- РА --- */
    {
        name: 'Великие Луки, р Ловать',
        year: 2009,
        info: '2007, 2008, 2009гг.',
        url: './maps/pskov/velikie_luki_ra_2009.webp',
        link: ['./original_maps/pskov/velikie_luki_ra_2007_omaps.webp','./original_maps/pskov/velikie_luki_ra_2008_omaps.webp','./original_maps/pskov/velikie_luki_ra_2009_omaps.webp'],
        bounds: [[56.3510207, 30.5012012], [56.3501171, 30.5200839], [56.3370358, 30.4976392]],
        author: 'LSHV_A',
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
    {
        name: 'Пушкинские горы, стд Святогорец',
        year: 2009,
        info: '2008, 2009гг.',
        url: './maps/pskov/pushgory_svyatogorets_ra_2009.webp',
        link: ['./original_maps/pskov/pushgory_svyatogorets_ra_2008_omaps.webp','./original_maps/pskov/pushgory_svyatogorets_ra_2009_omaps.webp'],
        bounds: [[57.0381615, 28.895545], [57.0377879, 28.9351988], [57.0221637, 28.8955021]],
        author: 'GRV_S',
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
    {
        name: 'Псков, стд Машиностроитель',
        year: 2010,
        info: '2006, 2007, 2008, 2009, 2010гг.',
        url: './maps/pskov/pskov_carbuilder_ra_2010.webp',
        link: ['./original_maps/pskov/pskov_carbuilder_ra_2006_omaps.webp','./original_maps/pskov/pskov_carbuilder_ra_2007_omaps.webp','./original_maps/pskov/pskov_carbuilder_ra_2008_omaps.webp','./original_maps/pskov/pskov_carbuilder_ra_2009_omaps.webp','./original_maps/pskov/pskov_carbuilder_ra_2010_omaps.webp'],
        bounds: [[57.8108516, 28.3293629], [57.816818, 28.3347058], [57.8067477, 28.3451772]],
        author: 'LSHV_A',
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
    {
        name: 'Пустошка',
        year: 2010,
        url: './maps/pskov/pustoshka_ra_2010.webp',
        link: './original_maps/pskov/pustoshka_ra_2010_omaps.webp',
        bounds: [[56.3387604, 29.3599749], [56.3366671, 29.3754673], [56.3286257, 29.3552542]],
        author: 'LSHV_A',
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
    {
        name: 'Себеж, Зелёная зона',
        year: 2011,
        url: './maps/pskov/green_zone_ra_2011.webp',
        link: './original_maps/pskov/green_zone_ra_2011_omaps.webp',
        bounds: [[56.2678326, 28.4680653], [56.2669508, 28.4848452], [56.249931, 28.4648466]],
        author: ['LSHV_A','OZLNSH'],
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
    {
        name: 'Новосокольники',
        year: 2012,
        url: './maps/pskov/novosokolniki_ra_2012.webp',
        link: './original_maps/pskov/novosokolniki_ra_2012_omaps.webp',
        bounds: [[56.3579043, 30.1647234], [56.3560736, 30.1833057], [56.3324801, 30.1577282]],
        author: 'MKHLV_A',
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
    {
        name: 'Опочка, оз Каменец',
        year: 2013,
        url: './maps/pskov/opochka_ra_2013.webp',
        link: './original_maps/pskov/opochka_ra_2013_omaps.webp',
        bounds: [[56.6608732, 28.5968971], [56.658774, 28.6239338], [56.6416693, 28.5921335]],
        author: 'GRV_S',
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
    {
        name: 'Струги красные',
        year: 2014,
        url: './maps/pskov/strugi_krasny_ra_2014.webp',
        link: './original_maps/pskov/strugi_krasny_ra_2014_omaps.webp',
        bounds: [[58.2983049, 29.0986633], [58.2972224, 29.1228247], [58.2748206, 29.0946293]],
        author: 'GRV_S',
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
    {
        name: 'Сенчитский бор',
        year: 2015,
        url: './maps/pskov/senchitsky_forest_ra_2015.webp',
        link: './original_maps/pskov/senchitsky_forest_ra_2015_omaps.webp',
        bounds: [[56.2163938, 30.62572], [56.2150335, 30.650053], [56.193478, 30.6212997]],
        author: 'GRV_S',
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
    {
        name: 'Палкино',
        year: 2016,
        url: './maps/pskov/palkino_ra_2016.webp',
        link: './original_maps/pskov/palkino_ra_2016_omaps.webp',
        bounds: [[57.5474201, 27.9999232], [57.5459577, 28.0158663], [57.5363647, 27.9969406]],
        author: 'GRV_S',
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
    {
        name: 'Гдов',
        year: 2017,
        url: './maps/pskov/gdov_ra_2017.webp',
        link: './original_maps/pskov/gdov_ra_2017_omaps.webp',
        bounds: [[58.7434363, 27.8127265], [58.7434363, 27.8279829], [58.7348846, 27.8124046]],
        author: 'LSHV_A',
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
    {
        name: 'Идрица',
        year: 2018,
        url: './maps/pskov/idritsa_ra_2018.webp',
        link: './original_maps/pskov/idritsa_ra_2018_omaps.webp',
        bounds: [[56.3476558, 28.8388968], [56.3441122, 28.8798809], [56.33317, 28.8337898]],
        author: 'GRV_S',
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
    {
        name: 'Кунья',
        date: '2019-05-18',
        url: './maps/pskov/kunia_ra_2019.webp',
        link: './original_maps/pskov/kunia_ra_2019_omaps.webp',
        bounds: [[56.2942167, 30.9644079], [56.293026, 30.9874535], [56.2855828, 30.9631205]],
        author: 'GRV_S',
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
    {
        name: 'Дно, стд Локомотив',
        year: 2021,
        url: './maps/pskov/dno_loco_ra_2021.webp',
        link: './original_maps/pskov/dno_loco_ra_2021_omaps.webp',
        bounds: [[57.8214465, 29.953773], [57.819058, 29.9786425], [57.8041868, 29.9495029]],
        author: 'GRV_S',
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
    {
        name: 'Залахтовье',
        year: 2022,
        url: './maps/pskov/zalakhtovie_ra_2022.webp',
        link: './original_maps/pskov/zalakhtovie_ra_2022_omaps.webp',
        bounds: [[58.4956674, 27.872014], [58.493335, 27.9000807], [58.4702047, 27.8636885]],
        author: 'GRV_S',
        owner: 'PSKOV_RUS',
        start: 'RA_PSKOV'
    },
];
