from django.db import connection
from django.db.models import F, TextField, Value, Case, When, IntegerField
from django.utils import timezone
from django.db.models.functions import MD5, Cast, Concat


def apply_fair_rotation(qs, seed):
    """
    Ədalətli göstərim / rotasiya sistemi:
    1. Əgər 'is_local' qeyd edilibsə, həmin əraziyə uyğun elanlar ən öndə
    2. Ödənişli Super VIP və VIP elanlar öndə
    3. Təsdiqlənmiş Peşəkar Ustaların (Mavi Tik) elanları adi elanlardan öndə
    4. Normal elanlar sonra
    Hər qrup daxilində elanlar seed əsasında psövdo-təsadüfi (MD5 hash)
    ədalətli rotasiya ilə paylanır.
    """
    seed = str(seed)[:64]
    has_local = 'is_local' in getattr(qs.query, 'annotations', {})
    order_fields = []
    if has_local:
        order_fields.append(F('is_local').desc())
    qs = qs.alias(
        _effective_vip_rank=Case(
            When(vip_status__in=['vip', 'super_vip'], vip_bitis__gt=timezone.now(), then=Value(1)),
            default=Value(0), output_field=IntegerField(),
        ),
        _verified_master_rank=Case(
            When(istifadeci__profil__tesdiqlenmis=True, then=Value(1)),
            default=Value(0), output_field=IntegerField(),
        ),
    )
    order_fields.append(F('_effective_vip_rank').desc())
    order_fields.append(F('_verified_master_rank').desc())

    if connection.vendor == 'postgresql':
        return qs.annotate(
            _seed_hash=MD5(Concat(Cast('id', TextField()), Value(f':{seed}'), output_field=TextField()))
        ).order_by(
            *order_fields,
            '_seed_hash',
            F('ireli_cekildi').desc(nulls_last=True),
            F('yaradildi').desc(),
        )
    return qs.order_by(
        *order_fields,
        F('ireli_cekildi').desc(nulls_last=True),
        F('vip_yenilendi').desc(nulls_last=True),
        F('yaradildi').desc(),
    )

