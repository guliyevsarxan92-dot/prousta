import ipaddress

from django.conf import settings


class TrustedProxyMiddleware:
    """Accept forwarded addresses/protocol only from configured proxy networks."""
    def __init__(self, get_response):
        self.get_response = get_response
        self.networks = [ipaddress.ip_network(cidr) for cidr in settings.TRUSTED_PROXY_CIDRS]

    def trusted(self, address):
        return any(address in network for network in self.networks)

    def __call__(self, request):
        raw_peer = request.META.get('REMOTE_ADDR', '')
        try:
            peer = ipaddress.ip_address(raw_peer)
        except ValueError:
            peer = None
        # Local Unix socket (Nginx -> Gunicorn) sets REMOTE_ADDR == ''
        if raw_peer == '' or (peer is not None and self.trusted(peer)):
            chain = request.META.get('HTTP_X_FORWARDED_FOR', '').split(',')
            try:
                addresses = [ipaddress.ip_address(value.strip()) for value in chain if value.strip()]
            except ValueError:
                addresses = []
            for address in reversed(addresses):
                if not self.trusted(address):
                    request.META['REMOTE_ADDR'] = str(address)
                    break
        else:
            request.META.pop('HTTP_X_FORWARDED_PROTO', None)
        request.META.pop('HTTP_X_FORWARDED_FOR', None)
        return self.get_response(request)


class SecurityHeadersMiddleware:
    """Brauzer səviyyəsində əlavə qoruyucu başlıqlar və şəxsi səhifələrin keşlənməməsi."""
    PRIVATE_PREFIXES = ('/profil', '/odenis', '/mesaj', '/qebz', '/admin', '/api/', '/sifre', '/giris', '/qeydiyyat')

    def __init__(self, get_response):
        self.get_response = get_response
        self.permissions_policy = getattr(settings, 'PERMISSIONS_POLICY', '')

    def __call__(self, request):
        response = self.get_response(request)
        if self.permissions_policy:
            response.setdefault('Permissions-Policy', self.permissions_policy)
        response.setdefault('X-Content-Type-Options', 'nosniff')
        # Şəxsi məlumat olan səhifələr (balans, mesaj, ödəniş) paylaşılan keşlərdə saxlanmasın.
        if request.path.startswith(self.PRIVATE_PREFIXES) or getattr(request, 'user', None) and request.user.is_authenticated:
            if 'no-store' not in response.get('Cache-Control', ''):
                response['Cache-Control'] = 'private, no-store, max-age=0'

        # İstifadəçinin seçdiyi dili (az / ru) cookie-də saxla ki, /profil/, /mesajlar/, /odenis/ kimi
        # ortaq səhifələrə keçdikdə dil avtomatik dəyişməsin.
        path = request.path or '/'
        q_lang = request.GET.get('lang', '').strip().lower()
        target_lang = None
        if q_lang in ('az', 'ru'):
            target_lang = q_lang
        elif path == '/ru' or path.startswith('/ru/'):
            target_lang = 'ru'
        elif (
            path == '/'
            or path.startswith(('/elanlar/', '/xidmet/', '/haqqimizda/'))
            or (path.startswith('/elan/') and not path.startswith('/elan/yeni/') and '/klik/' not in path and '/ireli-cek/' not in path)
        ):
            target_lang = 'az'

        if target_lang and request.COOKIES.get('prousta_lang') != target_lang:
            response.set_cookie(
                'prousta_lang',
                target_lang,
                max_age=365 * 24 * 3600,
                path='/',
                samesite='Lax',
            )
        return response


class GoogleAdsClickMiddleware:
    """
    Yalnız Google Ads reklamından (?gclid=, ?gad_source=, ?gbraid=, ?wbraid=, ?utm_source=google)
    daxil olan ziyarətçilərin IP ünvanını, cihazını və təkrar klik sayını qeydə alır.
    """
    AD_PARAMS = ('gclid', 'gad_source', 'gbraid', 'wbraid')

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == 'GET' and not request.path.startswith(('/static/', '/media/', '/admin/', '/health/')):
            q = request.GET
            is_google_ad = any(q.get(p) for p in self.AD_PARAMS) or (
                q.get('utm_source', '').lower() == 'google' and q.get('utm_medium', '').lower() in ('cpc', 'ppc', 'ads', '')
            )
            if is_google_ad:
                self._record_ad_click(request)
        return self.get_response(request)

    def _record_ad_click(self, request):
        try:
            from django.core.cache import cache
            from django.utils import timezone
            from datetime import timedelta
            from .models import GoogleReklamKlik
            from .views import _is_bot, _detect_device

            if _is_bot(request):
                return

            ip = request.META.get('REMOTE_ADDR', '').strip()
            if not ip:
                return

            # Eyni səhifə yüklənməsində 3 saniyəlik dublikat qorunması
            dedup_key = f'gads_click_dedup_{ip}'
            if cache.get(dedup_key):
                return
            cache.set(dedup_key, 1, 3)

            ua = request.META.get('HTTP_USER_AGENT', '')[:500]
            referer = request.META.get('HTTP_REFERER', '')[:500]
            cihaz = _detect_device(ua)
            gclid = (
                request.GET.get('gclid')
                or request.GET.get('gbraid')
                or request.GET.get('wbraid')
                or request.GET.get('gad_source')
                or ''
            )[:255]
            sehife = request.get_full_path()[:500]

            since = timezone.now() - timedelta(hours=24)
            existing = GoogleReklamKlik.objects.filter(ip_unvan=ip, son_giris__gte=since).order_by('-son_giris').first()
            if existing:
                existing.klik_sayi += 1
                if gclid:
                    existing.gclid = gclid
                existing.sehife = sehife
                existing.user_agent = ua
                existing.cihaz = cihaz
                if referer:
                    existing.referer = referer
                if existing.klik_sayi >= 2 and not (existing.zeng_basdi or existing.wp_basdi):
                    existing.subheli = True
                existing.save(update_fields=['klik_sayi', 'gclid', 'sehife', 'user_agent', 'cihaz', 'referer', 'subheli', 'son_giris'])
            else:
                GoogleReklamKlik.objects.create(
                    ip_unvan=ip,
                    gclid=gclid,
                    sehife=sehife,
                    cihaz=cihaz,
                    user_agent=ua,
                    referer=referer,
                    klik_sayi=1,
                )
        except Exception:
            pass

