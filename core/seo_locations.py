"""Local landing pages combine explicit district evidence with Greater Baku metropolitan inventory."""
import re
from functools import lru_cache

from django.db.models import CharField, Count, F, Q, Value
from django.db.models.functions import Coalesce, Concat
from django.utils import timezone

from .locations import LOKASIYALAR
from .search import _normalized_expression, normalize

_METRO_CITY_PATTERN = r'(^|[^a-z0-9])(baki|abseron|sumqayit|xirdalan|masazir|saray|mehdiabad)([^a-z0-9]|$)'


_DISTINCT_SHORT_ALIASES = {
    'zig', 'nzs', 'upd', 'qobu', 'qala', 'zire', 'puta', 'elet',
    'xutor', 'bayil', 'sahil', 'razin', 'corat', 'saray', 'digah',
    'kirov', 'ulduz', 'yasma', '8 km',
}


@lru_cache(maxsize=32)
def location_pattern(slug):
    location = LOKASIYALAR[slug]
    # Short/generic aliases such as "bine" and "mkr" can refer to other districts.
    aliases = {normalize(location['ad']), normalize(slug)}
    aliases.update(
        normalize(word) for word in location['keywords']
        if (len(normalize(word)) >= 6 or normalize(word) in _DISTINCT_SHORT_ALIASES)
        and normalize(word) not in {'abseron'}
    )
    return r'(^|[^a-z0-9])(' + '|'.join(re.escape(word) for word in sorted(aliases)) + r')([^a-z0-9]|$)'


def selected_areas(raw_value):
    if not raw_value:
        return set()
    name_to_slug = {info['ad'].lower(): s for s, info in LOKASIYALAR.items()}
    result = set()
    for part in str(raw_value).split(','):
        slug = name_to_slug.get(part.strip().lower(), part.strip().lower())
        if slug in LOKASIYALAR:
            result.add(slug)
    return result


def areas_expression():
    return Concat(
        Value(','),
        Coalesce(F('xidmet_erazileri'), Value(''), output_field=CharField()),
        Value(','),
        output_field=CharField(),
    )


def in_location(queryset, slug):
    from .service_pages import BAKU_AREAS, provider_coverage_q
    covered = provider_coverage_q() if slug in BAKU_AREAS else Q(pk__in=[])
    selected = Q(_seo_areas__contains=f',{slug},') if slug in LOKASIYALAR else Q(pk__in=[])
    return queryset.alias(
        _seo_city=_normalized_expression(F('sheher')),
        _seo_areas=areas_expression(),
    ).filter(Q(_seo_city__regex=location_pattern(slug)) | selected | covered)


def matching_locations(city):
    value = normalize(city)
    return [slug for slug in LOKASIYALAR if re.search(location_pattern(slug), value)]


def active_public_listings():
    from .models import Elan
    return Elan.objects.filter(status='aktiv').filter(
        Q(bitis_tarixi__isnull=True) | Q(bitis_tarixi__gt=timezone.now()))


def is_metro_city(city):
    value = normalize(city)
    if not value:
        return False
    return bool(re.search(_METRO_CITY_PATTERN, value) or matching_locations(value))


def metro_listing_count(queryset):
    """Active listings in Greater Baku / Absheron / Sumgayit (excludes distant regional-only ads)."""
    from .service_pages import declared_areas
    total = 0
    for row in queryset.order_by().values(
            'sheher', 'xidmet_erazileri', 'kategori__slug',
            'istifadeci__username', 'istifadeci__is_active').annotate(total=Count('pk')):
        if (is_metro_city(row['sheher'])
                or selected_areas(row['xidmet_erazileri'])
                or declared_areas(row)):
            total += row['total']
    return total


def location_counts(queryset):
    from .service_pages import declared_areas
    counts = {}
    for row in queryset.order_by().values(
            'sheher', 'bashliq', 'xidmet_erazileri', 'kategori__slug',
            'istifadeci__username', 'istifadeci__is_active').annotate(total=Count('pk')):
        slugs = (
            set(matching_locations(row['sheher']))
            | set(matching_locations(row.get('bashliq') or ''))
            | selected_areas(row['xidmet_erazileri'])
            | declared_areas(row)
        )
        for slug in slugs:
            counts[slug] = counts.get(slug, 0) + row['total']
    return counts


def indexable_location_pairs():
    """
    One grouped inventory query:
    - Any category (and its parent) with active Greater Baku / Absheron / Sumgayit listings
      covers all metropolitan LOKASIYALAR slugs.
    - Explicit district/settlement tags also register their exact location pairs.
    - Empty categories or distant-region-only categories (e.g. Gəncə-only) produce zero pairs.
    """
    from .models import Kategori
    from .service_pages import BAKU_AREAS, FALLBACK_PROVIDER_CATEGORIES, PROVIDER_USERNAME, declared_areas
    categories = {row['pk']: row for row in Kategori.objects.values('pk', 'slug', 'ust_kategori_id')}
    by_slug = {row['slug']: row for row in categories.values()}
    all_metro_slugs = set(LOKASIYALAR)
    pairs = set()
    owner_active_slugs = set()
    for row in active_public_listings().order_by().values(
            'kategori_id', 'sheher', 'bashliq', 'xidmet_erazileri', 'kategori__slug',
            'istifadeci__username', 'istifadeci__is_active').annotate(total=Count('pk')):
        category = categories.get(row['kategori_id'])
        if not category:
            continue
        if row['istifadeci__username'] == PROVIDER_USERNAME and row['istifadeci__is_active']:
            owner_active_slugs.add(row['kategori__slug'])
        explicit = (
            set(matching_locations(row['sheher']))
            | set(matching_locations(row.get('bashliq') or ''))
            | selected_areas(row['xidmet_erazileri'])
            | declared_areas(row)
        )
        slugs = all_metro_slugs if (explicit or is_metro_city(row['sheher'])) else set()
        for item in (category, categories.get(category['ust_kategori_id'])):
            if item and slugs:
                pairs.update((item['slug'], slug) for slug in slugs)
    for target_slug, source_slugs in FALLBACK_PROVIDER_CATEGORIES.items():
        if owner_active_slugs & set(source_slugs) and target_slug in by_slug:
            target_cat = by_slug[target_slug]
            for item in (target_cat, categories.get(target_cat['ust_kategori_id'])):
                if item:
                    pairs.update((item['slug'], slug) for slug in BAKU_AREAS)
    return sorted(pairs)
