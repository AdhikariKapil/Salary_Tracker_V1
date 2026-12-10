from decimal import Decimal

from django.core.cache import cache
from django.db.models import QuerySet, Sum

from apps.salary.models import SalaryRecord

MONTHLY_TOTAL_CACHE_TTL = 60 * 15  # 15 mins


def monthly_tatals_cache_key(user_id: int, year: int, month: int) -> str:
    return f"salary:monthly_totals:{user_id}:{year}:{month:02d}"


def get_salary_records_for_user(
    user,
    *,
    year: int | None = None,
    month: int | None = None,
    payment_status: str | None = None,
) -> QuerySet[SalaryRecord]:
    qs = SalaryRecord.objects.select_related("user").filter(user=user)
    if year is not None:
        qs = qs.filter(year=year)
    if month is not None:
        qs = qs.filter(month=month)
    if payment_status:
        qs = qs.filter(payment_status=payment_status)
    return qs


def get_monthly_50_30_20_summary(user_id: int, year: int, month: int) -> dict:
    # reads cached 50-30-20 monthly totals from redis, it falls back to postgreSQL aggregation and populates cache on miss.

    cache_key = monthly_tatals_cache_key(user_id, year, month)
    cached = cache.get(cache_key)
    if cached is not None:
        return {**cached, "source": "redis_cache"}

    agg = SalaryRecord.objects.filter(
        user_id=user_id,
        year=year,
        month=month,
        payment_status=SalaryRecord.PaymentStatus.PAID,
    ).aggregate(
        total_gross=Sum("gross_amount"),
        total_needs=Sum("needs_amount"),
        total_wants=Sum("wants_amount"),
        total_savings=Sum("savings_amount"),
    )

    payload = {
        "user_id": user_id,
        "year": year,
        "month": month,
        "total_gross": str(agg["total_gross"] or Decimal("0.00")),
        "total_needs": str(agg["total_needs"] or Decimal("0.00")),
        "total_wants": str(agg["total_wants"] or Decimal("0.00")),
        "total_savings": str(agg["total_savings"] or Decimal("0.00")),
    }
    cache.set(cache_key, payload, timeout=MONTHLY_TOTAL_CACHE_TTL)
    return {**payload, "source": "postgresql"}
