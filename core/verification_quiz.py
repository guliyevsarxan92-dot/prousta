"""
Peşəkar Usta Təsdiqi (Mavi Tik) üçün 10 suallıq, A/B/C variantlı, 2 dəqiqəlik (120 san)
kateqoriyaya uyğun texniki imtahan sualları.
"""

KOMBI_QUESTIONS = [
    {
        'id': 'k1',
        'q': 'Kombi ekranında Baxi/ECA/DemirDöküm modellərində "E01" xətası nəyi göstərir?',
        'options': {
            'A': 'Dövriyyə nasosunun sıradan çıxmasını',
            'B': 'Alovun yaranmamasını və ya ionizasiya elektrodunun alovu oxumamasını',
            'C': 'Genişlənmə çənində suyun donmasını',
        },
        'correct': 'B',
    },
    {
        'id': 'k2',
        'q': 'Kombi təzyiqi soyuq vəziyyətdə tez-tez 1 bar-dan aşağı düşürsə və görünən sızma yoxdursa, ilk nə yoxlanmalıdır?',
        'options': {
            'A': 'Genişlənmə çəninin (membranın) hava təzyiqi və 3 bar qoruyucu klapan',
            'B': 'Qaz sayğacının batareyası',
            'C': 'Otaq termostatının ekran işığı',
        },
        'correct': 'A',
    },
    {
        'id': 'k3',
        'q': 'Kombi isitmə rejimində normal işləyir, lakin krandan isti su gəlmirsə, əsas şübhəli hissə hansıdır?',
        'options': {
            'A': 'Baca ventilyatoru',
            'B': 'Axın sensoru (turbinka / flow switch) və ya 3-yollu klapan',
            'C': 'Elektrik şitindəki avtomat',
        },
        'correct': 'B',
    },
    {
        'id': 'k4',
        'q': 'Genişlənmə çəninə (rasşiritelniy bak) hava vurmazdan əvvəl hansı əməliyyat mütləq edilməlidir?',
        'options': {
            'A': 'Kombinin suyunu tam boşaltmaq (təzyiqi 0 bar etmək)',
            'B': 'Kombini maksimum 80°C-də işlətmək',
            'C': 'Qaz kranını açıq saxlayıb reset basmaq',
        },
        'correct': 'A',
    },
    {
        'id': 'k5',
        'q': 'Radiatorların üstü isti, altı isə soyuq qalırsa, əsas səbəb adətən nədir?',
        'options': {
            'A': 'Qaz təzyiqinin həddən artıq yüksək olması',
            'B': 'Sistemdə çöküntü/palçıq yığılması və ya zəif dövriyyə (abratka filtri tutulması)',
            'C': 'Kombinin elektrik çəngəlinin tərs taxılması',
        },
        'correct': 'B',
    },
    {
        'id': 'k6',
        'q': 'Kombi sönülü olduğu halda təzyiq öz-özünə 3 bar-a qalxıb altından su atırsa, səbəb nə ola bilər?',
        'options': {
            'A': 'Doldurma kranının (podpitka) buraxması və ya ikinci esenjorun deşilməsi',
            'B': 'Hava presostatının ilişməsi',
            'C': 'Baca borusunun qısa olması',
        },
        'correct': 'A',
    },
    {
        'id': 'k7',
        'q': 'Duşda isti su gah qaynar, gah soyuq gəlirsə (dalğalanma), əsas səbəb nədir?',
        'options': {
            'A': 'İkinci esenjorun ərp bağlaması və ya NTC temperatur sensorunun xarab olması',
            'B': 'Radiatorların havasının alınmaması',
            'C': 'Genişlənmə çəninin böyük olması',
        },
        'correct': 'A',
    },
    {
        'id': 'k8',
        'q': 'Kombi "F5 / F05" xətası verdikdə hansı sistemdə nasazlıq axtarılır?',
        'options': {
            'A': 'İsti su dövrəsində',
            'B': 'Hava presostatı, ventilyator və ya tüstü bacası çıxışında',
            'C': 'Mətbəx kranının aeratorunda',
        },
        'correct': 'B',
    },
    {
        'id': 'k9',
        'q': 'Kombi partlayış səsi (tappıltı) ilə alovlanırsa, təhlükəsizlik üçün ilk nə yoxlanmalıdır?',
        'options': {
            'A': 'Qığılcım elektrodunun məsafəsi, çirkli forsunkalar və qaz klapanı ayarı',
            'B': 'Radiatorların sayı',
            'C': 'Su filtrinin rəngi',
        },
        'correct': 'A',
    },
    {
        'id': 'k10',
        'q': 'Peşəkar kombi ustası müştəriyə təmir qiymətini və zəmanəti necə təqdim etməlidir?',
        'options': {
            'A': 'İş bitəndən sonra istənilən məbləği deməlidir',
            'B': 'Diaqnostikadan sonra işçilik və hissə qiymətini işdən əvvəl razılaşdırıb zəmanət şərtini bildirməlidir',
            'C': 'Heç bir baxış etmədən telefonla yekun qiymət kəsməlidir',
        },
        'correct': 'B',
    },
]

SU_SIZMA_QUESTIONS = [
    {
        'id': 's1',
        'q': 'Termal kamera (termovizor) gizli su sızmasını aşkarlayarkən nəyi ölçür?',
        'options': {
            'A': 'Divarın içindəki suyun kimyəvi tərkibini',
            'B': 'Səthdəki temperatur fərqini (isti/soyuq xətt izini)',
            'C': 'Borunun diametrini millimetr ilə',
        },
        'correct': 'B',
    },
    {
        'id': 's2',
        'q': 'Soyuq su xəttindəki sızmanı isti su xəttindən ayırmaq üçün ilk hansı test aparılır?',
        'options': {
            'A': 'Kombinin qazını bağlamaq',
            'B': 'Kombi/kollektor girişini bağlayıb manometrlə xətləri ayrı-ayrılıqda təzyiq testindən keçirmək',
            'C': 'Bütün pəncərələri açmaq',
        },
        'correct': 'B',
    },
    {
        'id': 's3',
        'q': 'Akustik geofon cihazı sızma təyinində nəyə əsasən işləyir?',
        'options': {
            'A': 'Təzyiq altında borudan çıxan suyun yaratdığı səs/vibrasiya dalğalarını gücləndirməklə',
            'B': 'Elektrik cərəyanının gərginliyini ölçməklə',
            'C': 'Lazerlə məsafə ölçməklə',
        },
        'correct': 'A',
    },
    {
        'id': 's4',
        'q': 'Qonşunun tavanında ləkə daim böyüyür, lakin su sayğacı bütün kranlar bağlı ikən fırlanmırsa, səbəb nə ola bilər?',
        'options': {
            'A': 'Kanalizasiya/drenaj borusu və ya kafel aralıqlarından (derz) sızma',
            'B': 'Soyuq su sayğacının xarab olması',
            'C': 'Mətbəx qaz borusunun sızması',
        },
        'correct': 'A',
    },
    {
        'id': 's5',
        'q': 'İsti döşəmə (tyoplıy pol) xəttində sızma şübhəsi olduqda manometr testi neçə bar-da aparılmalıdır?',
        'options': {
            'A': '0.1 bar',
            'B': 'Sistemin işçi təzyiqinə uyğun (adətən 3–6 bar aralığında, boru növünə görə)',
            'C': '25 bar',
        },
        'correct': 'B',
    },
    {
        'id': 's6',
        'q': 'Divar içi sızmada akustik və termal üsulun birlikdə tətbiqi nə üçün vacibdir?',
        'options': {
            'A': 'Termal kamera geniş sahəni, akustik cihaz isə dəqiq deşilmə nöqtəsini təsdiqləyir',
            'B': 'İki cihazla işləyəndə iş daha uzun çəksin deyə',
            'C': 'Yalnız şəkil çəkmək üçün',
        },
        'correct': 'A',
    },
    {
        'id': 's7',
        'q': 'Kombi sistemi su itirirsə, amma bütün radiator birləşmələri qurudursa, sızma harada ola bilər?',
        'options': {
            'A': 'Döşəməaltı istilik borularında və ya kombinin daxili qoruyucu klapanında',
            'B': 'Soyuducunun arxasında',
            'C': 'Elektrik şitində',
        },
        'correct': 'A',
    },
    {
        'id': 's8',
        'q': 'Endoskopik (zond) kamera sızma təyinində ən çox harada istifadə olunur?',
        'options': {
            'A': 'Açıq havada',
            'B': 'Şaxtalar, asma tavan içi, vanna altı və kanalizasiya borularının daxilinə baxmaq üçün',
            'C': 'Yalnız dam örtüyündə',
        },
        'correct': 'B',
    },
    {
        'id': 's9',
        'q': 'Müştəriyə "təyin" ilə "təmir" xidmətinin fərqi necə izah edilməlidir?',
        'options': {
            'A': 'Sızma yerinin cihazla tapılması təyindir; borunun kəsilib təmiri və səthin bərpası ayrı iş həcmidir',
            'B': 'Heç bir fərqi yoxdur, hamısı bir sözdür',
            'C': 'Təmir bitəndən sonra qiymət deyilir',
        },
        'correct': 'A',
    },
    {
        'id': 's10',
        'q': 'Sızma nöqtəsi tapıldıqdan sonra peşəkar usta nə etməlidir?',
        'options': {
            'A': 'Bütün otağın kafelini sökməlidir',
            'B': 'Yalnız 1–2 kafel/nöqtə səviyyəsində lokal açılış edib borunu təmir etməli və təzyiqlə yoxlamalıdır',
            'C': 'Suyu bağlayıb getməlidir',
        },
        'correct': 'B',
    },
]

GENERAL_QUESTIONS = [
    {
        'id': 'g1',
        'q': 'Müştəri müraciət etdikdə peşəkar usta ilk növbədə nəyi dəqiqləşdirməlidir?',
        'options': {
            'A': 'Yalnız evin neçə otaqlı olduğunu',
            'B': 'Nasazlığın əlamətlərini, avadanlığın modelini/vəziyyətini və ünvanı',
            'C': 'Heç nə soruşmadan yola çıxmalıdır',
        },
        'correct': 'B',
    },
    {
        'id': 'g2',
        'q': 'Çağırış və diaqnostika haqqı müştəriyə nə vaxt bildirilməlidir?',
        'options': {
            'A': 'İş bitəndən sonra',
            'B': 'Sifariş təsdiqlənməzdən əvvəl, aydın şəkildə',
            'C': 'Bildirilməsinə ehtiyac yoxdur',
        },
        'correct': 'B',
    },
    {
        'id': 'g3',
        'q': 'Ehtiyat hissəsi dəyişdirilməli olduqda düzgün davranış hansıdır?',
        'options': {
            'A': 'Köhnə hissəni gizlətmək',
            'B': 'Nasaz hissəni müştəriyə göstərmək, işçilik və hissə qiymətini ayrı razılaşdırmaq',
            'C': 'Müştəriyə demədən dəyişmək',
        },
        'correct': 'B',
    },
    {
        'id': 'g4',
        'q': 'Qaz, su və ya elektrik xəttinə müdaxilə etməzdən əvvəl ilk təhlükəsizlik addımı nədir?',
        'options': {
            'A': 'Əsas giriş ventilini / avtomatı bağlamaq və təzyiqi/gərginliyi yoxlamaq',
            'B': 'Birbaşa işə başlamaq',
            'C': 'Yalnız pəncərəni bağlamaq',
        },
        'correct': 'A',
    },
    {
        'id': 'g5',
        'q': 'Görülən işin keyfiyyətini müştəriyə təhvil verərkən nə edilməlidir?',
        'options': {
            'A': 'Alətləri yığıb tələsik çıxmaq',
            'B': 'Cihazı/xətti iş rejimində müştərinin yanında yoxlayıb sızma/xəta olmadığını göstərmək',
            'C': 'Yalnız telefonla soruşmaq',
        },
        'correct': 'B',
    },
    {
        'id': 'g6',
        'q': 'Zəmanət şərti müştəriyə necə verilməlidir?',
        'options': {
            'A': 'Dəqiq müddəti və nələri əhatə etdiyini (işçilik/hissə) açıq bildirməklə',
            'B': 'Qeyri-müəyyən şəkildə "hər şeyə ömürlük zəmanət" deməklə',
            'C': 'Zəmanət barədə danışmamaqla',
        },
        'correct': 'A',
    },
    {
        'id': 'g7',
        'q': 'Müştərinin əvvəlki ustadan qalan problemi varsa, peşəkar yanaşma necə olmalıdır?',
        'options': {
            'A': 'Səbəbi texniki faktlarla izah edib optimal həll təklif etmək',
            'B': 'Diaqnostika etmədən qiyməti ikiqat artırmaq',
            'C': 'İşi yarımçıq qoymaq',
        },
        'correct': 'A',
    },
    {
        'id': 'g8',
        'q': 'Təyin olunan vaxtda gecikmə yarandıqda usta nə etməlidir?',
        'options': {
            'A': 'Heç nə demədən 2 saat sonra gəlmək',
            'B': 'Əvvəlcədən müştəriyə zəng edib yeni vaxtı razılaşdırmaq',
            'C': 'Telefonu söndürmək',
        },
        'correct': 'B',
    },
    {
        'id': 'g9',
        'q': 'Ölçü və diaqnostika cihazları olmadan "təxmini" hissə dəyişmək nəyə səbəb olur?',
        'options': {
            'A': 'Müştəriyə əlavə xərc və problemin təkrarlanmasına',
            'B': 'İşin daha keyfiyyətli olmasına',
            'C': 'Heç bir təsiri yoxdur',
        },
        'correct': 'A',
    },
    {
        'id': 'g10',
        'q': 'Prousta.az-da Mavi Tik statusunun əsas məqsədi nədir?',
        'options': {
            'A': 'Yalnız reklam banneri göstərmək',
            'B': 'Texniki bilik və peşəkar standartları təsdiqlənmiş etibarlı ustaları müştərilərə tanıtmaq',
            'C': 'Qiymətləri gizlətmək',
        },
        'correct': 'B',
    },
]

QUIZ_BY_CATEGORY = {
    'kombi-ustasi': KOMBI_QUESTIONS,
    'su-sizma': SU_SIZMA_QUESTIONS,
}


def get_quiz_for_category(slug: str) -> list:
    return QUIZ_BY_CATEGORY.get(slug or '', GENERAL_QUESTIONS)
