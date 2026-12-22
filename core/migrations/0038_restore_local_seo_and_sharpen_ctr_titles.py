"""
Sharpen SERP CTR titles (<58 chars, zero mobile truncation, concrete DIY/fix hooks) for top problem guides,
and extract full-text district mentions from all existing listing descriptions into xidmet_erazileri.
"""
from django.db import migrations


PROBLEM_CTR_UPDATES = {
    'kombi-isti-su-vermir': {
        'seo_title': 'Kombi isti su vermir? 5 əsas səbəb və evdə həlli',
        'seo_description': 'Kombi işləyir amma krandan isti su gəlmir? 3 dəqiqəlik evdə yoxlama addımları, 3-yollu klapan/turbinka diaqnozu və Bakıda kombi ustası əlaqəsi.',
    },
    'kombi-yanmir': {
        'seo_title': 'Kombi niyə yanmır? 7 səbəb, reset və evdə yoxlama',
        'seo_description': 'Kombi alışmır və qaz yanmır? Təzyiq (1.5 bar), qaz kranı, vilka qütbü və reset ilə evdə ilk yoxlama qaydası + təcrübəli kombi ustaları.',
    },
    'kondisioner-soyutmur': {
        'kategori_slug': 'kondisioner-ustasi',
        'seo_title': 'Kondisioner niyə soyutmur? 6 səbəb və tez həlli',
        'seo_description': 'Kondisioner işləyir amma sərin vurmur? Pult rejimi, filtr tutulması, freon qaz azlığı və kompressorun evdə yoxlanması + usta qiymətləri.',
    },
    'tualet-su-saxlamir': {
        'seo_title': 'Unitaz su axıdır və su saxlamır — baçokun təmiri',
        'seo_description': 'Unitaz baçoku daim su buraxır və ya su yığmır? Üzgəc (poplavok) və boşaltma klapanının 5 dəqiqəyə tənzimlənməsi və santexnik çağırışı.',
    },
    'kombi-tezyiqi-dusur': {
        'seo_title': 'Kombi təzyiqi (bar) niyə düşür? Səbəbi və həlli',
        'seo_description': 'Kombi su təzyiqi tez-tez 1 bar-dan aşağı düşür? Genişlənmə çəni, radiator sızması və 3 bar klapanın yoxlanması qaydası + kombi ustası.',
    },
    'kombi-ses-edir': {
        'seo_title': 'Kombi niyə səs edir? Gurultu və vıyıltının həlli',
        'seo_description': 'Kombidən qaynama, gurultu və ya fan vıyıltısı gəlir? Səsin növünə görə dəqiq səbəbi tapın: ərp yuyulması, nasos və ventilyator təmiri.',
    },
    'kombi-xeta-kodu': {
        'seo_title': 'Kombi xəta kodları (E01, E10, F1, F4, 501) və həlli',
        'seo_description': 'Baxi, Ariston, Bosch, Immergas, ECA və DemirDöküm kombi xəta kodları cədvəli: hər kodun mənası, reset qaydası və təmir qiymətləri.',
    },
    'pitiminutka-yanmir-qigildim-vurmur': {
        'seo_title': 'Pitiminutka yanmır, çaxmaq vurmur — 4 sadə yoxlama',
        'seo_description': 'Su açanda pitiminutka alışmır və qığılcım vurmur? Batareya yuvası, mikrik açar və su membranının evdə yoxlanması və usta əlaqəsi.',
    },
    'kanalizasiya-tixanib': {
        'seo_title': 'Kanalizasiya tıxanıb, su getmir — evdə və aparatla açma',
        'seo_description': 'Moyka, unitaz və ya hamam trapı tutulub? Evdə ən təsirli açma üsulları və Bakıda 24/7 qırmadan aparatla kanalizasiya açılması.',
    },
    'kombi-radiatorlari-qizdirmir': {
        'seo_title': 'Kombi işləyir amma radiatorlar qızmır — 6 həll yolu',
        'seo_description': 'Kombi yanır lakin pətəklər soyuq qalır? Hava çıxarılması, abratka filtri, 3-yollu klapan və nasosun addım-addım yoxlanması.',
    },
    'pitiminutka-tez-sonur': {
        'seo_title': 'Pitiminutka yanıb tez sönür? Səbəbi və dəqiq həlli',
        'seo_description': 'Qaz su qızdırıcısı 1-2 dəqiqə işləyib sönür? Baca dartımı, termopara datçiki və su təzyiqi nasazlığının yoxlanması və təmiri.',
    },
    'kombiden-su-axir': {
        'seo_title': 'Kombidən su axır və damcılayır — 5 səbəb və həlli',
        'seo_description': 'Kombinin altından su damır? Doldurma kranı, 3 bar qoruyucu klapan və genişlənmə çəninin evdə yoxlanması və usta çağırışı.',
    },
    'kombi-e01-xetasi': {
        'seo_title': 'Kombi E01 xətası nədir? Evdə reset və dəqiq həlli',
        'seo_description': 'Baxi, ECA və DemirDöküm kombidə E01 kodu yanır? Qaz kranı, vilka faza-sıfır çevrilməsi və reset ilə 2 dəqiqəlik yoxlama qaydası.',
    },
    'kanalizasiya-pis-qoxu': {
        'seo_title': 'Evdə kanalizasiya qoxusu niyə gəlir? 5 qəti həll',
        'seo_description': 'Hamam trapından və mətbəx moykasından pis qoxu gəlir? Qurumuş su qıfılı, sifon və boru kipliyinin yoxlanması ilə qoxunu dayandırın.',
    },
    'kombi-radiatorlarin-alti-qizmir': {
        'seo_title': 'Radiatorun üstü isti, altı soyuqdur — necə düzəldək?',
        'seo_description': 'Pətəklərin altı qızmır və ya sonuncu radiator soyuqdur? Hava alma, kran balanslaşdırması və sistem yuyulması üzrə praktik bələdçi.',
    },
    'gidrofor-su-nasosu-tez-tez-iseyir': {
        'seo_title': 'Gidrofor (su motoru) tez-tez qoşulub sönür — həlli',
        'seo_description': 'Su nasosu fasiləsiz işləyir və ya hər saniyə vurub-dayanır? Çən membranı (qruşa), 1.5 bar hava təzyiqi və rele tənzimlənməsi.',
    },
    'kombi-isti-su-dalgalanir': {
        'seo_title': 'Kombidə isti su gah soyuyur, gah qızır — 4 səbəb',
        'seo_description': 'Duşda su gah qaynar, gah soyuq gəlir? İkinci esenjor ərpi, NTC datçik və su təzyiqi probleminin dəqiq diaqnozu və həlli.',
    },
    'kombi-f4-xetasi': {
        'seo_title': 'Kombi F4 (F04) xətası — alov sönməsi və reset həlli',
        'seo_description': 'Viessmann, Ferroli və DemirDöküm kombidə F4 kodu çıxır? Qaz təzyiqi, elektrod və reset addımları ilə evdə ilkin yoxlama.',
    },
    'kondisioner-qizdirmir': {
        'kategori_slug': 'kondisioner-ustasi',
        'seo_title': 'Kondisioner isti hava vurmur (qızdırmır) — 5 həll',
        'seo_description': 'Kondisioner HEAT (günəş) rejimində otağı isitmir? 10 dəqiqəlik Defrost gözləməsi, pult ayarı, freon qazı və usta yoxlaması.',
    },
    'paltaryuyan-qapisi-acilmir': {
        'seo_title': 'Paltaryuyanın qapısı açılmır? 2 dəqiqəyə təcili açma',
        'seo_description': 'Yuma bitib amma qapı kilidli qalıb? Alt filtr qapağındakı qəza trosu və su boşaltma ilə qapını sındırmadan açma qaydası.',
    },
    'su-tezyiqi-azdir': {
        'seo_title': 'Evdə su təzyiqi zəifdir — təzyiqi artırmaq üsulları',
        'seo_description': 'Krandan su zəif axır, kombi yanmır? Giriş filtri, kran setkası, reduktor ayarı və səssiz təzyiq nasosu ilə su təzyiqini artırın.',
    },
    'uzo-diferensial-avtomat-atir': {
        'seo_title': 'UZO (avtomat) niyə tez-tez atır? Sızmanı tapmaq qaydası',
        'seo_description': 'Şitdə UZO işığı kəsir? Cihazları növbə ilə şəbəkədən ayıraraq hansı texnikanın (boyler, paltaryuyan) tok buraxdığını 3 dəqiqəyə tapın.',
    },
    'kran-su-buraxir': {
        'seo_title': 'Su kranı damcılayır — kartric və rezin dəyişmə qaydası',
        'seo_description': 'Mətbəx və ya hamam smesiteli bağlananda su damır? Bir-lingli və iki-kranlı smesitellərin evdə təmiri və santexnik əlaqəsi.',
    },
    'evde-su-sizmasi': {
        'kategori_slug': 'su-sizma',
        'seo_title': 'Evdə gizli su sızmasını qırmadan necə tapmaq olar?',
        'seo_description': 'Divar nəmlənir və ya qonşuya su axır? Sayğac testi ilə hansı borunun sızdığını yoxlayın və termovizorla qırmadan dəqiq nöqtəni tapın.',
    },
    'kombi-501-xetasi-ariston': {
        'seo_title': 'Ariston kombi 501 xətası — reset qaydası və həlli',
        'seo_description': 'Ariston kombidə 501 (alov yoxdur) xətası yanır? Qaz kranı, Reset düyməsi, elektrod və plata nasazlığının addım-addım yoxlanması.',
    },
    'soyuducu-arxasindan-ses-gelir': {
        'seo_title': 'Soyuducu niyə səs edir? Normal və təhlükəli səslər',
        'seo_description': 'Soyuducudan gurultu, tıqqıltı və ya fan vıyıltısı gəlir? Ayaq tarazlığı, No-Frost buzlaması və motor səslərini fərqləndirin.',
    },
    'boyler-qoruyucu-klapan-su-axidir': {
        'kategori_slug': 'ariston-ustasi',
        'seo_title': 'Ariston (boyler) klapanından su damır — normaldırmı?',
        'seo_description': 'Boylerin altındakı qoruyucu klapandan su axır? Nə vaxt normal təzyiq atımıdır, nə vaxt reduktor və ya yeni klapan lazımdır — öyrənin.',
    },
    'kombi-f5-f05-xetasi': {
        'seo_title': 'Kombi F5 / F05 xətası — baca və presostat yoxlaması',
        'seo_description': 'Kombidə F5 və ya F05 xətası çıxır? Küləkli havada baca, kondensat borusu, hava presostatı və fan motorunun yoxlanması və təmiri.',
    },
    'paltaryuyan-cox-ses-titreyis': {
        'seo_title': 'Paltaryuyan sıxanda bərk səs edir və gəzir — həlli',
        'seo_description': 'Paltaryuyan maşın sıxmada guruldayır və silkələnir? Ayaq tənzimləməsi, amortizator və baraban podşipniki yoxlaması + usta qiyməti.',
    },
    'boyler-su-qizdirmir': {
        'kategori_slug': 'ariston-ustasi',
        'seo_title': 'Ariston (boyler) suyu qızdırmır — TEN yoxsa termostat?',
        'seo_description': 'İşıq yanır amma boyler suyu isitmir, yaxud ümumiyyətlə sönüb? Termoqoruyucu düymə, TEN və ərp təmizliyi üzrə dəqiq bələdçi.',
    },
    'soyuducu-buz-baglayir-no-frost': {
        'seo_title': 'No-Frost soyuducu buz bağlayır və soyutmur — həlli',
        'seo_description': 'No-Frost soyuducu qar yığır və aşağı gözü soyutmur? 24 saat əritmə testi, drenaj kanalı və Defrost TEN-i diaqnostikası.',
    },
    'kombi-tezyiqi-qalxir': {
        'seo_title': 'Kombi təzyiqi öz-özünə 3 bar-a qalxır — 3 əsas səbəb',
        'seo_description': 'Kombi sönülü olsa da bar qalxır və altından su atır? Doldurma kranı ilə esenjor deşilməsini evdə 5 dəqiqəyə ayırd edin.',
    },
    'paltaryuyan-su-goturmur': {
        'seo_title': 'Paltaryuyan maşın su götürmür — evdə 5 sadə yoxlama',
        'seo_description': 'Proqram başlayır amma barabana su gəlmir? Su kranı, giriş şlanqının torlu filtri, qapı kilidi və klapanın yoxlanması qaydası.',
    },
    'soyuducu-asagi-soyudur-yuxari-yox': {
        'seo_title': 'Soyuducunun buzluğu işləyir, digər gözü soyutmur — həlli',
        'seo_description': 'Soyuducunun bir kamerası buzladır, digəri isti qalır? Hava kanalı buzlaması, ventilyator və freon azlığının evdə diaqnozu.',
    },
    'kondisioner-buz-baglayir': {
        'kategori_slug': 'kondisioner-ustasi',
        'seo_title': 'Kondisionerin iç bloku və borusu niyə buz bağlayır?',
        'seo_description': 'Kondisioner petəkləri və mis boru qar tutur? Toz filtrinin yuyulması ilə freon çatışmazlığını ayırd edin və kompressoru qoruyun.',
    },
    'kondisioner-oz-ozune-sonur': {
        'kategori_slug': 'kondisioner-ustasi',
        'seo_title': 'Kondisioner işləyib öz-özünə sönür — səbəbi və həlli',
        'seo_description': 'Kondisioner 5-10 dəqiqə işləyib dayanır və işığı yanıb-sönür? Taymer rejimi, kompressor qızması və datçik xətasının yoxlanması.',
    },
    'paltaryuyan-altindan-su-axidir': {
        'seo_title': 'Paltaryuyanın altından su axır — sızma yerini tapın',
        'seo_description': 'Yuma və ya sıxma zamanı maşının altından su çıxır? Toz qabı, qapı manjeti, alt filtr qapağı və şlanq sızmasının dəqiq yoxlaması.',
    },
    'kondisioner-su-damizdirir': {
        'kategori_slug': 'kondisioner-ustasi',
        'seo_title': 'Kondisionerdən otağa su axır — drenajın açılması',
        'seo_description': 'Daxili blokdan divara su damcılayır? Tutulmuş drenaj şlanqının təmizlənməsi və kondisioner yuyulması üzrə addım-addım həll.',
    },
    'ariston-boyler-isiq-vurur': {
        'kategori_slug': 'ariston-ustasi',
        'seo_title': 'Ariston (boyler) krandan tok vurur — təcili nə etməli?',
        'seo_description': 'Duşda və ya krandan elektrik vurur? Boyleri dərhal şəbəkədən ayırın! TEN deşilməsi və torpaqlama xəttinin təhlükəsiz həlli.',
    },
    'su-filtrinden-su-az-gelir': {
        'kategori_slug': 'su-filteri-ustasi',
        'seo_title': 'Su filtrindən su zəif gəlir — çən və kartric yoxlaması',
        'seo_description': 'Tərs osmos su filtrinin kranından su incə axır? Ehtiyat çəninin hava təzyiqi (0.5 bar) və tutulmuş kartriclərin həlli.',
    },
    'voltaj-qoruyucu-rele-xetalari': {
        'kategori_slug': 'elektrik',
        'seo_title': 'Gərginlik relesi işığı tez-tez kəsir — düzgün ayar',
        'seo_description': 'Şitdə voltaj qoruyucu rele (170V–250V) işığı söndürür? Təhlükəsiz aşağı/yuxarı hədd tənzimləməsi və elektrik yoxlaması.',
    },
    'boru-partlayib': {
        'kategori_slug': 'santexnik',
        'seo_title': 'Evdə su borusu partlayıb — ilk 3 təcili addım və usta',
        'seo_description': 'Su borusu deşilib və evi su basır? Giriş ventilini bağlamaq, müvəqqəti xamut qoymaq və Bakıda təcili santexnik çağırmaq qaydası.',
    },
}


def apply_ctr_and_fulltext_areas(apps, schema_editor):
    from core.locations import LOKASIYALAR
    from core.seo_locations import matching_locations, selected_areas

    Problem = apps.get_model('core', 'Problem')
    Kategori = apps.get_model('core', 'Kategori')
    Elan = apps.get_model('core', 'Elan')
    alias = schema_editor.connection.alias

    categories = {c.slug: c for c in Kategori.objects.using(alias).all()}
    for slug, data in PROBLEM_CTR_UPDATES.items():
        updates = {
            'seo_title': data['seo_title'],
            'seo_description': data['seo_description'],
        }
        cat_slug = data.get('kategori_slug')
        if cat_slug and cat_slug in categories:
            updates['kategori'] = categories[cat_slug]
        Problem.objects.using(alias).filter(slug=slug).update(**updates)

    # Full-text area extraction across bashliq + sheher + ENTIRE acaqlama (not just line 1)
    for ad in Elan.objects.using(alias).all().iterator():
        existing_slugs = set(selected_areas(ad.xidmet_erazileri))
        haystack = f"{ad.sheher or ''} {ad.bashliq or ''} {ad.acaqlama or ''}"
        found = set(matching_locations(haystack))
        combined = [slug for slug in LOKASIYALAR if slug in (existing_slugs | found)]
        canonical_str = ','.join(combined)
        if canonical_str and canonical_str != (ad.xidmet_erazileri or ''):
            Elan.objects.using(alias).filter(pk=ad.pk).update(xidmet_erazileri=canonical_str)


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0037_googlereklamklik'),
    ]

    operations = [
        migrations.RunPython(apply_ctr_and_fulltext_areas, migrations.RunPython.noop),
    ]
