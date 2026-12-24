import re
import uuid
from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from .storage import receipt_storage
from django.utils.functional import cached_property


_AZ_MAP = str.maketrans({
    'ə': 'e', 'Ə': 'e',
    'ı': 'i', 'I': 'i', 'İ': 'i',
    'ö': 'o', 'Ö': 'o',
    'ü': 'u', 'Ü': 'u',
    'ç': 'c', 'Ç': 'c',
    'ş': 's', 'Ş': 's',
    'ğ': 'g', 'Ğ': 'g',
})


def slug_az(text: str, max_length: int = 50) -> str:
    """Azərbaycan dilində başlıqdan SEO-dost slug yaradır."""
    if not text:
        return ''
    text = text.translate(_AZ_MAP).lower()
    text = re.sub(r'[^a-z0-9]+', '-', text)
    text = text.strip('-')
    if len(text) > max_length:
        text = text[:max_length].rsplit('-', 1)[0] or text[:max_length]
    return text


class Kategori(models.Model):
    ad = models.CharField(max_length=100)
    ikon = models.CharField(max_length=50, blank=True)
    slug = models.SlugField(unique=True)
    ust_kategori = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='alt_kateqoriyalar')
    seo_title = models.CharField(max_length=200, blank=True)
    seo_description = models.CharField(max_length=300, blank=True)
    seo_metn = models.TextField(blank=True, help_text='Kateqoriya səhifəsinin altında göstəriləcək SEO üçün HTML mətn')

    def __str__(self):
        return self.ad

    class Meta:
        verbose_name_plural = "Kateqoriyalar"


class Elan(models.Model):
    STATUS = [
        ('aktiv', 'Aktiv'),
        ('gozlemede', 'Gözləmədə'),
        ('deaktiv', 'Deaktiv'),
        ('muddeti_bitmis', 'Müddəti Bitmiş'),
    ]
    VIP_STATUS = [
        ('normal', 'Normal'),
        ('vip', 'VIP'),
        ('super_vip', 'Super VIP'),
    ]
    VIP_ORDER = {
        'super_vip': 1,
        'vip': 1,
        'normal': 0,
    }

    nomre = models.CharField(max_length=10, unique=True, blank=True)
    istifadeci = models.ForeignKey(User, on_delete=models.CASCADE, related_name='elanlar')
    kategori = models.ForeignKey(Kategori, on_delete=models.SET_NULL, null=True)
    bashliq = models.CharField(max_length=200)
    acaqlama = models.TextField()
    qiymet = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default='gozlemede', db_index=True)
    vip_status = models.CharField(max_length=20, choices=VIP_STATUS, default='normal', db_index=True)
    vip_siralama = models.PositiveSmallIntegerField(default=0, db_index=True)
    vip_bitis = models.DateTimeField(null=True, blank=True)
    vip_yenilendi = models.DateTimeField(null=True, blank=True, db_index=True)
    bitis_tarixi = models.DateTimeField(
        null=True, blank=True,
        help_text='Boş buraxıldıqda elan müddətsiz (daimi) aktiv qalır',
    )
    sheher = models.CharField(max_length=100, default='Bakı')
    xidmet_erazileri = models.CharField(
        'Xidmət əraziləri',
        max_length=500,
        blank=True,
        default='',
        help_text='Vergüllə ayrılmış rayon və qəsəbə slug-ları (məs: yasamal,nerimanov,xirdalan)',
    )
    telefon = models.CharField(max_length=20, blank=True)
    baxish_sayi = models.PositiveIntegerField('Baxış Sayı', default=0)
    zeng_sayi = models.PositiveIntegerField('Zəng Klikləri', default=0)
    wp_sayi = models.PositiveIntegerField('WhatsApp Klikləri', default=0)
    ireli_cekildi = models.DateTimeField('İrəli Çəkildi', null=True, blank=True, db_index=True)
    ireli_cekilme_sayi = models.PositiveIntegerField('İrəli Çəkilmə Sayı', default=0)
    yaradildi = models.DateTimeField(auto_now_add=True)
    yenilendi = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.nomre:
            for _ in range(5):
                candidate = uuid.uuid4().hex[:8].upper()
                if not Elan.objects.filter(nomre=candidate).exists():
                    self.nomre = candidate
                    break
            else:
                self.nomre = uuid.uuid4().hex[:10].upper()
        if self.is_vip_aktiv():
            self.vip_siralama = self.VIP_ORDER.get(self.vip_status, 1)
        else:
            self.vip_status = 'normal'
            self.vip_siralama = 0
        if kwargs.get('update_fields'):
            kwargs['update_fields'] = set(kwargs['update_fields']) | {'vip_status', 'vip_siralama'}
        super().save(*args, **kwargs)

    def is_vip_aktiv(self):
        if self.vip_status == 'normal':
            return False
        if not self.vip_bitis or self.vip_bitis <= timezone.now():
            return False
        return True

    @cached_property
    def primary_photo(self):
        photos = list(self.shekillar.all())
        return next((photo for photo in photos if photo.esas), photos[0] if photos else None)

    @property
    def phone_e164(self):
        from .validation import phone
        from django.core.exceptions import ValidationError
        try:
            return phone(self.telefon, optional=True)
        except ValidationError:
            return ''

    @property
    def erazi_sluglari(self) -> list:
        if not self.xidmet_erazileri:
            return []
        from .locations import LOKASIYALAR
        name_to_slug = {info['ad'].lower(): s for s, info in LOKASIYALAR.items()}
        seen = set()
        result = []
        for raw in self.xidmet_erazileri.split(','):
            slug = raw.strip().lower()
            slug = name_to_slug.get(slug, slug)
            if slug in LOKASIYALAR and slug not in seen:
                seen.add(slug)
                result.append(slug)
        return result

    @property
    def erazi_melumatlari(self) -> list:
        from .locations import LOKASIYALAR
        return [LOKASIYALAR[s] for s in self.erazi_sluglari]

    @property
    def erazi_adlari(self) -> list:
        return [item['ad'] for item in self.erazi_melumatlari]

    @property
    def slug(self) -> str:
        """Başlıqdan avtomatik yaranan SEO slug (maks. 60 simvol, -baki suffix ilə)."""
        base = slug_az(self.bashliq or '', max_length=50)
        if base:
            return f'{base}-baki'
        return 'elan-baki'

    def get_absolute_url(self) -> str:
        return f'/elan/{self.pk}-{self.slug}/'

    def __str__(self):
        return f"#{self.nomre} {self.bashliq}"

    class Meta:
        ordering = ['-vip_siralama', '-yaradildi']
        verbose_name_plural = "Elanlar"


class ElanShekil(models.Model):
    elan = models.ForeignKey(Elan, on_delete=models.CASCADE, related_name='shekillar')
    shekil = models.ImageField(upload_to='elanlar/')
    esas = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.elan.bashliq} - şəkil"

    @property
    def card_url(self):
        """Ana səhifə və axtarış kartları üçün optimallaşdırılmış WebP URL (~15-25 KB)."""
        if not self.shekil:
            return ''
        try:
            from core.image_optimizer import get_card_image_url
            return get_card_image_url(self.shekil.url)
        except Exception:
            return getattr(self.shekil, 'url', '')

    @property
    def detail_url(self):
        """Elan daxili əsas şəkil üçün Full HD keyfiyyətli WebP URL (~60-90 KB)."""
        if not self.shekil:
            return ''
        try:
            from core.image_optimizer import get_detail_image_url
            return get_detail_image_url(self.shekil.url)
        except Exception:
            return getattr(self.shekil, 'url', '')

    @property
    def thumb_url(self):
        """Qalereya kiçik ikonları üçün WebP URL (~5-10 KB)."""
        if not self.shekil:
            return ''
        try:
            from core.image_optimizer import get_thumb_image_url
            return get_thumb_image_url(self.shekil.url)
        except Exception:
            return getattr(self.shekil, 'url', '')

    def save(self, *args, **kwargs):
        # Yeni şəkil yüklənərkən yaddaşda avtomatik sıxılma və ölçüləndirmə
        if self.shekil and hasattr(self.shekil, 'file') and not self.pk:
            try:
                from core.image_optimizer import compress_uploaded_image
                self.shekil = compress_uploaded_image(self.shekil)
            except Exception:
                pass
        super().save(*args, **kwargs)


class Profil(models.Model):
    istifadeci = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profil')
    ad = models.CharField(max_length=50, blank=True)
    soyad = models.CharField(max_length=50, blank=True)
    telefon = models.CharField(max_length=20, blank=True)
    sheher = models.CharField(max_length=100, blank=True)
    avatar = models.ImageField(upload_to='avatarlar/', blank=True, null=True)
    balans = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tesdiqlenmis = models.BooleanField(
        'Təsdiqlənmiş Usta (Mavi Tik)',
        default=False,
        db_index=True,
        help_text='Texniki sorğu və admin yoxlamasından keçmiş peşəkar usta statusu',
    )
    tesdiq_tarixi = models.DateTimeField('Təsdiq tarixi', null=True, blank=True)
    ixtisas_sahesi = models.CharField('Təsdiqlənmiş ixtisas sahəsi', max_length=120, blank=True)
    tecrube_ili = models.PositiveSmallIntegerField('İş təcrübəsi (il)', null=True, blank=True)
    tesdiq_qeydi = models.CharField(
        'Peşəkar təsdiq xülasəsi',
        max_length=250,
        blank=True,
        help_text='Profil və elanlarda görünən qısa təsdiq qeydi (istəyə bağlı)',
    )
    yaradildi = models.DateTimeField(auto_now_add=True)

    @property
    def tam_ad_display(self) -> str:
        full = f'{self.ad} {self.soyad}'.strip()
        if full:
            return full
        user_full = self.istifadeci.get_full_name().strip()
        return user_full or self.istifadeci.username

    def __str__(self):
        return self.istifadeci.username

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(balans__gte=0), name='profile_balance_nonnegative')]


class UstaTesdiqMuracieti(models.Model):
    STATUS = [
        ('gozlemede', 'Yoxlamada'),
        ('tesdiq_edildi', 'Təsdiq edildi (Mavi Tik)'),
        ('redd_edildi', 'Rədd edildi'),
    ]

    istifadeci = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tesdiq_muracietleri')
    tam_ad = models.CharField('Ad və Soyad', max_length=100)
    telefon = models.CharField('Əlaqə nömrəsi', max_length=20)
    esas_kateqoriya = models.ForeignKey(
        Kategori, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Əsas ixtisas kateqoriyası',
    )
    tecrube_ili = models.PositiveSmallIntegerField('İş təcrübəsi (il)', default=1)
    cavab_diaqnostika = models.TextField(
        '1. Texniki diaqnostika və həll üsulu',
        blank=True,
        default='',
        help_text='Öz sahənizdə çətin və ya tez-tez səhv diaqnoz qoyulan nasazlığı necə yoxlayıb həll edirsiniz?',
    )
    cavab_tehlukesizlik = models.TextField(
        '2. Peşəkar alətlər və təhlükəsizlik',
        blank=True,
        default='',
        help_text='Hansı ölçü/diaqnostika alətlərindən istifadə edirsiniz və təhlükəsizlik qaydasını necə qoruyursunuz?',
    )
    cavab_zemanet = models.TextField(
        '3. Qiymət şəffaflığı və zəmanət şərti',
        blank=True,
        default='',
        help_text='İşçilik və hissə qiymətini müştəri ilə işdən əvvəl necə razılaşdırırsınız və hansı zəmanəti verirsiniz?',
    )
    quiz_score = models.PositiveSmallIntegerField('Test nəticəsi (düzgün)', default=0)
    quiz_total = models.PositiveSmallIntegerField('Ümumi sual sayı', default=10)
    quiz_duration_sec = models.PositiveSmallIntegerField('Sərf olunan vaxt (san)', default=0)
    quiz_answers = models.JSONField('Test cavabları', default=dict, blank=True)
    odenis_edildi = models.BooleanField('20 AZN ödəniş edilib', default=False)
    sertifikat_ve_portfel = models.TextField(
        'Əlavə məlumat (sertifikat, peşə təhsili, iş təcrübəsi)',
        blank=True,
    )
    status = models.CharField(max_length=20, choices=STATUS, default='gozlemede', db_index=True)
    admin_qeydi = models.TextField('Admin rəyi / qeyd', blank=True)
    yoxlayan = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='yoxladigi_usta_tesdiqleri',
    )
    yaradildi = models.DateTimeField(auto_now_add=True)
    yenilendi = models.DateTimeField(auto_now=True)

    def apply_approval_to_profile(self):
        profil, _ = Profil.objects.get_or_create(istifadeci=self.istifadeci)
        profil.tesdiqlenmis = True
        if not profil.tesdiq_tarixi:
            profil.tesdiq_tarixi = timezone.now()
        profil.tecrube_ili = self.tecrube_ili
        if self.esas_kateqoriya:
            profil.ixtisas_sahesi = self.esas_kateqoriya.ad
        if self.tam_ad and not (profil.ad or profil.soyad):
            parts = self.tam_ad.strip().split(None, 1)
            profil.ad = parts[0][:50]
            profil.soyad = (parts[1][:50] if len(parts) > 1 else '')
            if not self.istifadeci.first_name:
                self.istifadeci.first_name = profil.ad
                self.istifadeci.last_name = profil.soyad
                self.istifadeci.save(update_fields=['first_name', 'last_name'])
        if self.telefon and not profil.telefon:
            profil.telefon = self.telefon[:20]
        profil.save()

    def refund_and_notify_rejection(self, admin_user=None):
        from django.db import transaction

        with transaction.atomic():
            if self.odenis_edildi:
                profil, _ = Profil.objects.get_or_create(istifadeci=self.istifadeci)
                locked_profil = Profil.objects.select_for_update().get(pk=profil.pk)
                locked_profil.balans += Decimal('20.00')
                locked_profil.save(update_fields=['balans'])
                UstaTesdiqMuracieti.objects.filter(pk=self.pk).update(odenis_edildi=False)
                self.odenis_edildi = False

            sender = admin_user or self.yoxlayan
            if sender is None or sender.pk == self.istifadeci_id:
                sender = User.objects.filter(is_superuser=True).exclude(pk=self.istifadeci_id).order_by('pk').first() or self.istifadeci

            reason = (self.admin_qeydi or '').strip()
            reason_line = f'\n\nSəbəb / Qeyd: {reason}' if reason else ''
            Mesaj.objects.create(
                gonderici=sender,
                alici=self.istifadeci,
                metn=(
                    'Mavi Tik (Təsdiqlənmiş Peşəkar Usta) imtahanı üzrə müraciətiniz hazırkı mərhələdə təsdiqlənmədi. '
                    'Ödədiyiniz 20.00 AZN məbləğ dərhal balansınıza geri qaytarıldı.'
                    f'{reason_line}\n\n'
                    'Məlumatlarınızı yeniləyib yenidən müraciət edə bilərsiniz.'
                ),
            )

    def save(self, *args, **kwargs):
        prev_status = None
        if self.pk:
            prev_status = UstaTesdiqMuracieti.objects.filter(pk=self.pk).values_list('status', flat=True).first()
        super().save(*args, **kwargs)
        if self.status == 'tesdiq_edildi':
            self.apply_approval_to_profile()
        elif self.status == 'redd_edildi' and prev_status != 'redd_edildi':
            self.refund_and_notify_rejection(admin_user=self.yoxlayan)

    def __str__(self):
        return f'{self.tam_ad} ({self.istifadeci.username}) — {self.get_status_display()}'

    class Meta:
        ordering = ['-yaradildi']
        verbose_name = 'Usta Təsdiq Müraciəti (Mavi Tik)'
        verbose_name_plural = 'Usta Təsdiq Müraciətləri (Mavi Tik)'


class ElanKlikHadisesi(models.Model):
    """Hansı Google/AI səhifəsinin və ya mənbənin real Zəng/WhatsApp klikini gətirdiyini ölçür."""
    NOV_CHOICES = [
        ('zeng', 'Zəng'),
        ('wp', 'WhatsApp'),
    ]
    SOURCE_CHOICES = [
        ('google_organic', 'Google Organic'),
        ('google_ads', 'Google Ads'),
        ('ai_search', 'AI Axtarış (ChatGPT/Perplexity/Gemini)'),
        ('social', 'Sosial Şəbəkə'),
        ('direct', 'Birbaşa / Daxili'),
        ('other', 'Digər'),
    ]

    elan = models.ForeignKey(Elan, on_delete=models.CASCADE, related_name='klik_hadiseleri')
    nov = models.CharField('Klik növü', max_length=10, choices=NOV_CHOICES, db_index=True)
    landing_page = models.CharField('İlk giriş səhifəsi', max_length=300, blank=True, db_index=True)
    referrer_host = models.CharField('Referrer', max_length=150, blank=True)
    source_type = models.CharField('Mənbə', max_length=20, choices=SOURCE_CHOICES, default='direct', db_index=True)
    utm_source = models.CharField('UTM Source', max_length=100, blank=True)
    yaradildi = models.DateTimeField(auto_now_add=True, db_index=True)

    def __str__(self):
        return f'#{self.elan_id} {self.get_nov_display()} ({self.source_type}: {self.landing_page or "/"})'

    class Meta:
        ordering = ['-yaradildi']
        verbose_name = 'Konversiya (Zəng / WhatsApp)'
        verbose_name_plural = 'Konversiyalar (Zəng / WhatsApp)'


class Favorit(models.Model):
    istifadeci = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favoritler')
    elan = models.ForeignKey(Elan, on_delete=models.CASCADE, related_name='favoritler')
    yaradildi = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('istifadeci', 'elan')


class Mesaj(models.Model):
    gonderici = models.ForeignKey(User, on_delete=models.CASCADE, related_name='gonderilen_mesajlar')
    alici = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alinan_mesajlar')
    elan = models.ForeignKey(Elan, on_delete=models.CASCADE, related_name='mesajlar', null=True, blank=True)
    metn = models.TextField()
    oxundu = models.BooleanField(default=False, db_index=True)
    yaradildi = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['yaradildi']
        indexes = [models.Index(fields=['gonderici', 'alici', 'id'], name='chat_participants_id'),
                   models.Index(fields=['alici', 'oxundu', 'gonderici'], name='unread_by_sender')]

    def __str__(self):
        return f"{self.gonderici} → {self.alici}"


class BankMelumat(models.Model):
    bank_adi = models.CharField(max_length=100, default='ABB Bank')
    kart_nomresi = models.CharField(max_length=50, blank=True)
    kart_sahibi = models.CharField(max_length=100, default='Prousta MMC')
    aktiv = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.bank_adi} — {self.kart_nomresi}'

    class Meta:
        verbose_name = 'Bank Məlumatı'
        verbose_name_plural = 'Bank Məlumatları'


class Problem(models.Model):
    bashliq = models.CharField(max_length=200)
    slug = models.SlugField(max_length=100, unique=True)
    metn = models.TextField(help_text='Problem haqqında ətraflı HTML mətn')
    kategori = models.ForeignKey(Kategori, on_delete=models.SET_NULL, null=True, blank=True, related_name='problemler')
    seo_title = models.CharField(max_length=200, blank=True)
    seo_description = models.CharField(max_length=300, blank=True)
    aktiv = models.BooleanField(default=True, db_index=True)
    yaradildi = models.DateTimeField(auto_now_add=True)
    yenilendi = models.DateTimeField(auto_now=True)

    def get_absolute_url(self):
        return f'/problemler/{self.slug}/'

    def __str__(self):
        return self.bashliq

    class Meta:
        ordering = ['-yaradildi']
        verbose_name = 'Problem'
        verbose_name_plural = 'Problemlər'


class Odenis(models.Model):
    STATUS = [
        ('gozlemede', 'Gözləmədə'),
        ('tesdiq_edildi', 'Təsdiq edildi'),
        ('legv_edildi', 'Ləğv edildi'),
    ]
    NOV = [
        ('elan', 'Əlavə elan'),
        ('vip', 'VIP Elan'),
        ('super_vip', 'Super VIP Elan'),
        ('balans', 'Balans Artırma'),
        ('ireli_cek', 'İrəli Çəkmə'),
        ('mavi_tik', 'Mavi Tik (Peşəkar Usta Təsdiqi)'),
    ]
    METOD = [
        ('birbank', 'Birbank / Bank kartı'),
        ('qebz', 'Bank köçürməsi (Qəbz)'),
    ]

    istifadeci = models.ForeignKey(User, on_delete=models.CASCADE, related_name='odenisler')
    elan = models.ForeignKey(Elan, on_delete=models.SET_NULL, null=True, blank=True)
    nov = models.CharField(max_length=20, choices=NOV)
    metod = models.CharField(max_length=20, choices=METOD, default='birbank')
    mebleg = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS, default='gozlemede')
    qebz = models.ImageField(upload_to='qebzler/', storage=receipt_storage, null=True, blank=True)
    xarici_id = models.CharField(max_length=120, blank=True, null=True, db_index=True)
    xarici_status = models.CharField(max_length=50, blank=True)
    applied_at = models.DateTimeField(null=True, blank=True, editable=False)
    qeyd = models.TextField(blank=True)
    yaradildi = models.DateTimeField(auto_now_add=True)

    @property
    def receipt_url(self):
        from django.core import signing
        from django.urls import reverse
        token = signing.dumps({'payment': self.pk, 'user': self.istifadeci_id}, salt='receipt-download')
        return reverse('payment_receipt', args=[self.pk]) + '?t=' + token

    def save(self, *args, **kwargs):
        from django.core.exceptions import ValidationError
        from django.db import transaction
        from .payments import apply_receipt
        with transaction.atomic():
            old = type(self).objects.select_for_update().filter(pk=self.pk).first() if self.pk else None
            self._tesdiq_transition = False
            if old and old.applied_at:
                immutable = ('istifadeci_id', 'elan_id', 'nov', 'mebleg', 'status')
                if any(getattr(self, name) != getattr(old, name) for name in immutable):
                    raise ValidationError('Tətbiq edilmiş ödəniş dəyişdirilə və ya ləğv edilə bilməz.')
                self.applied_at = old.applied_at
            elif self.status == 'tesdiq_edildi' and not self.applied_at:
                apply_receipt(self)
                self.applied_at = timezone.now()
                self._tesdiq_transition = True
            if kwargs.get('update_fields'):
                kwargs['update_fields'] = set(kwargs['update_fields']) | {'applied_at'}
            super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.istifadeci} - {self.nov} - {self.mebleg}₼"

    class Meta:
        verbose_name_plural = "Ödənişlər"
        constraints = [models.CheckConstraint(condition=models.Q(mebleg__gt=0), name="payment_amount_positive")]


class ReklamBanner(models.Model):
    MOVQELER = [
        ('ust', 'Üst'),
        ('sol', 'Sol Yan'),
        ('sag', 'Sağ Yan'),
        ('orta', 'Orta'),
    ]

    ANIMASIYA_CHOICES = [
        ('none', 'Standart (Statik / Normal)'),
        ('zoom', 'Zərif Yaxınlaşma (Smooth Zoom on Hover)'),
        ('glow', 'İşıqlı Parıltı (Glow / Parlaq animasiya)'),
        ('pulse', 'Nəbzlənmə (Pulse animasiya)'),
    ]

    movqe = models.CharField('Mövqe', max_length=20, choices=MOVQELER, unique=True)
    bashliq = models.CharField('Başlıq / Müştəri adı', max_length=150, blank=True)
    link = models.URLField('Keçid Linki (URL)', blank=True, help_text='Məsələn: https://example.com və ya https://wa.me/99450xxxxxxx')
    shekil = models.ImageField('Banner Şəkli / GIF', upload_to='bannerler/', blank=True, null=True, help_text='Şəkil və ya GIF animasiya (Üst: 1920x400, Yan: 160x600 və s.)')
    video = models.FileField('Video Faylı (MP4 / WebM)', upload_to='bannerler/videolar/', blank=True, null=True, help_text='Animasiyalı video banner üçün MP4 və ya WebM faylı (avtomatik və səssiz oxunur)')
    video_url = models.URLField('Video Linki (Birbaşa MP4 / WebM URL)', blank=True, help_text='Cloudinary və ya digər birbaşa video linki')
    html_kod = models.TextField('HTML / Animasiya / AdSense Kodu', blank=True, help_text='HTML5 Canvas, CSS animasiya, Lottie, SVG və ya script kodu')
    animasiya_effekti = models.CharField('Animasiya Effekti', max_length=20, choices=ANIMASIYA_CHOICES, default='zoom')
    aktiv = models.BooleanField('Aktivdir', default=True, db_index=True)
    bos_olduqda_gizlet = models.BooleanField(
        'Reklam yoxdursa banneri gizlət',
        default=False,
        help_text='İşarələnsə, bu mövqedə aktiv reklam (şəkil/video) olmadıqda banner saytda heç bir yer tutmayacaq və tam gizlənəcək'
    )
    klik_sayi = models.PositiveIntegerField('Klik Sayı', default=0, db_index=True, help_text='Bannerə edilən toplam keçid sayı')
    baxis_sayi = models.PositiveIntegerField('Baxış Sayı', default=0, help_text='Bannerin saytda nümayiş sayı')
    bitis_tarixi = models.DateTimeField('Bitmə tarixi', null=True, blank=True, help_text='Boş buraxsanız müddətsiz aktiv olar')
    yaradildi = models.DateTimeField(auto_now_add=True)
    yenilendi = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Reklam Banneri'
        verbose_name_plural = 'Reklam Bannerləri'

    def __str__(self):
        return f"{self.get_movqe_display()} — {self.bashliq or 'Başlıqsız'}"

    @property
    def ctr(self):
        if self.baxis_sayi > 0:
            return round((self.klik_sayi / self.baxis_sayi) * 100, 2)
        return 0.0

    @property
    def ctr_formatted(self):
        return f"{self.ctr:.2f}%"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        try:
            from django.core.cache import cache
            cache.delete('reklam_bannerleri')
        except Exception:
            pass

    def delete(self, *args, **kwargs):
        super().delete(*args, **kwargs)
        try:
            from django.core.cache import cache
            cache.delete('reklam_bannerleri')
        except Exception:
            pass


class BannerKlik(models.Model):
    CIHAZ_CHOICES = [
        ('mobil', 'Mobil'),
        ('desktop', 'Desktop'),
        ('planset', 'Planşet'),
        ('diger', 'Digər'),
    ]

    banner = models.ForeignKey(
        ReklamBanner,
        on_delete=models.CASCADE,
        related_name='klikler',
        verbose_name='Banner'
    )
    ip_unvan = models.GenericIPAddressField('IP Ünvanı', null=True, blank=True)
    cihaz = models.CharField('Cihaz Növü', max_length=20, choices=CIHAZ_CHOICES, default='desktop')
    user_agent = models.CharField('Brauzer / User-Agent', max_length=500, blank=True)
    referer = models.URLField('Keçid Mənbəyi (Referer)', max_length=500, blank=True)
    yaradildi = models.DateTimeField('Klik Tarixi', auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = 'Banner Kliki'
        verbose_name_plural = 'Banner Klikləri'
        ordering = ['-yaradildi']

    def __str__(self):
        return f"{self.banner.bashliq or self.banner.get_movqe_display()} — {self.yaradildi.strftime('%d.%m.%Y %H:%M')}"


class VipPaket(models.Model):
    PAKET_CHOICES = [
        ('vip', 'VIP'),
        ('super_vip', 'Super VIP'),
    ]

    nov = models.CharField('VIP Növü', max_length=20, choices=PAKET_CHOICES, unique=True)
    ad = models.CharField('Paket Başlığı', max_length=100)
    qiymet = models.DecimalField('Aylıq / Paket Qiyməti (AZN)', max_digits=10, decimal_places=2, default=Decimal('5.00'))
    muddet_gun = models.PositiveIntegerField('Aktivlik Müddəti (gün)', default=30, help_text='Məsələn: 30 gün (1 ay), 10 gün və s.')
    ustunlukler = models.TextField('Üstünlüklər (hər sətirdə bir maddə)', blank=True, help_text='Hər sətrə bir üstünlük yazın')
    aktiv = models.BooleanField('Aktivdir', default=True)
    siralama = models.PositiveSmallIntegerField('Sıralama', default=1)
    yenilendi = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'VIP Tarifi'
        verbose_name_plural = 'VIP Tarifləri və Qiymətlər'
        ordering = ['siralama', 'qiymet']

    def __str__(self):
        return f"{self.ad} ({self.get_nov_display()}) — {self.qiymet} ₼ / {self.muddet_gun} gün"

    @property
    def ustunlukler_list(self):
        if not self.ustunlukler:
            return []
        return [s.strip() for s in self.ustunlukler.splitlines() if s.strip()]

    @classmethod
    def get_paket(cls, nov):
        defaults = {
            'vip': {
                'ad': 'VIP Elan',
                'qiymet': Decimal('3.00'),
                'muddet_gun': 10,
                'siralama': 1,
                'ustunlukler': 'Bütün elanlar siyahısında və axtarışlarda ən öndə\nXüsusi qızılı nişan ilə fərqlənmə\nDaha çox baxış və zəng',
            },
            'super_vip': {
                'ad': 'Super VIP Elan',
                'qiymet': Decimal('8.00'),
                'muddet_gun': 30,
                'siralama': 2,
                'ustunlukler': 'Ana səhifədə və bütün kateqoriyalarda ən öndə\n30 gün (1 ay) fasiləsiz aktivlik\nƏn yüksək müştəri axını və zənglər',
            },
        }
        from django.core.exceptions import ValidationError
        p = cls.objects.filter(nov=nov).first()
        if p is not None:
            if not p.aktiv or p.qiymet <= 0 or p.muddet_gun <= 0:
                raise ValidationError('Bu VIP tarifi hazırda aktiv deyil.')
            return p
        if nov not in defaults:
            raise ValidationError('Yanlış VIP növü.')
        return cls(nov=nov, **defaults[nov])

    @classmethod
    def get_all_aktiv(cls):
        packages = list(cls.objects.filter(aktiv=True).order_by('siralama'))
        if packages or cls.objects.exists():
            return packages
        return [cls.get_paket(kind) for kind in ('vip', 'super_vip')]



class Shikayet(models.Model):
    """İstifadəçilərin elan və ya digər istifadəçi barədə şikayəti (Google Play UGC tələbi)."""
    SEBEB_CHOICES = [
        ('spam', 'Spam / reklam'),
        ('saxta', 'Saxta elan / fırıldaqçılıq'),
        ('uygunsuz', 'Uyğunsuz və ya təhqiramiz məzmun'),
        ('tehdid', 'Təhdid / təqib'),
        ('diger', 'Digər'),
    ]
    STATUS_CHOICES = [
        ('yeni', 'Yeni'),
        ('baxildi', 'Baxıldı'),
        ('hell_edildi', 'Həll edildi'),
        ('redd_edildi', 'Rədd edildi'),
    ]

    sikayet_eden = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='etdiyi_shikayetler')
    elan = models.ForeignKey(Elan, on_delete=models.SET_NULL, null=True, blank=True, related_name='shikayetler')
    istifadeci = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='haqqinda_shikayetler', verbose_name='Şikayət edilən istifadəçi'
    )
    sebeb = models.CharField('Səbəb', max_length=20, choices=SEBEB_CHOICES, default='diger')
    qeyd = models.TextField('Qeyd', blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='yeni', db_index=True)
    yaradildi = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Şikayət'
        verbose_name_plural = 'Şikayətlər'
        ordering = ['-yaradildi']

    def __str__(self):
        hedef = f"Elan #{self.elan_id}" if self.elan_id else f"İstifadəçi #{self.istifadeci_id}"
        return f"{hedef} — {self.get_sebeb_display()}"


class Bloklama(models.Model):
    """İstifadəçinin digər istifadəçini bloklaması: elanları və mesajları gizlədilir."""
    bloklayan = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blokladiqlari')
    bloklanan = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bloklayanlar')
    yaradildi = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Bloklama'
        verbose_name_plural = 'Bloklamalar'
        unique_together = ('bloklayan', 'bloklanan')

    def __str__(self):
        return f"{self.bloklayan} ⛔ {self.bloklanan}"

    @classmethod
    def bloklanmis_idler(cls, user):
        """İstifadəçinin blokladığı və onu bloklayan istifadəçilərin ID-ləri."""
        if not user or not user.is_authenticated:
            return set()
        a = cls.objects.filter(bloklayan=user).values_list('bloklanan_id', flat=True)
        b = cls.objects.filter(bloklanan=user).values_list('bloklayan_id', flat=True)
        return set(a) | set(b)


class SharedCacheEntry(models.Model):
    cache_key = models.CharField(max_length=255, primary_key=True)
    value = models.TextField()
    expires = models.DateTimeField(db_index=True)

    class Meta:
        db_table = 'prousta_cache'


class MobileLoginTicket(models.Model):
    digest = models.CharField(max_length=64, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    expires = models.DateTimeField(db_index=True)


class MediaCleanupTask(models.Model):
    storage_alias = models.CharField(max_length=20)
    name = models.CharField(max_length=1024)
    attempts = models.PositiveIntegerField(default=0)
    last_error = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class SilinmisElan(models.Model):
    """Silinmiş elanların izi: köhnə /elan/<id>-... linkləri 301 ilə uyğun yeni səhifəyə yönləndirilsin."""
    elan_id = models.PositiveIntegerField(primary_key=True)
    istifadeci_id = models.PositiveIntegerField(null=True, blank=True, db_index=True)
    kategori = models.ForeignKey(Kategori, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    silindi = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Silinmiş elanlar'


class GoogleReklamKlik(models.Model):
    """Google Ads reklamından (gclid / utm_source=google) gələn kliklərin IP və zəng detektoru."""
    CIHAZ_CHOICES = [
        ('mobil', 'Mobil'),
        ('desktop', 'Desktop'),
        ('planset', 'Planşet'),
        ('diger', 'Digər'),
    ]

    ip_unvan = models.GenericIPAddressField('IP Ünvanı', db_index=True)
    gclid = models.CharField('Google Click ID (gclid)', max_length=255, blank=True)
    sehife = models.CharField('Daxil Olduğu Səhifə', max_length=500, blank=True)
    cihaz = models.CharField('Cihaz Növü', max_length=20, choices=CIHAZ_CHOICES, default='mobil')
    user_agent = models.CharField('Telefon / Brauzer (User-Agent)', max_length=500, blank=True)
    referer = models.CharField('Mənbə (Referer)', max_length=500, blank=True)
    klik_sayi = models.PositiveIntegerField('Reklam Klik Sayı', default=1, db_index=True)
    zeng_basdi = models.BooleanField('Zəng Düyməsinə Basdı', default=False, db_index=True)
    wp_basdi = models.BooleanField('WhatsApp Düyməsinə Basdı', default=False, db_index=True)
    subheli = models.BooleanField('Şübhəli / Rəqib Kliki', default=False, db_index=True)
    ilk_giris = models.DateTimeField('İlk Klik Tarixi', auto_now_add=True)
    son_giris = models.DateTimeField('Son Klik Tarixi', auto_now=True, db_index=True)

    class Meta:
        verbose_name = 'Google Reklam Kliki (IP)'
        verbose_name_plural = 'Google Ads Klikləri (IP Detektor)'
        ordering = ['-son_giris']

    def __str__(self):
        return f"{self.ip_unvan} ({self.klik_sayi} klik)"

