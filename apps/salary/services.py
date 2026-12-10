from decimal import ROUND_HALF_UP, Decimal

from django.core.cache import cache
from django.db import transaction
from django.utils import timezone

from apps.salary.models import SalaryRecord
from apps.salary.selectors import monthly_tatals_cache_key


def calculate_50_30_20(gross_amount: Decimal) -> tuple[Decimal, Decimal, Decimal]:
    # splits gross salary into 50% Needs, 30% Wants and 20% Saving.
    needs = (gross_amount * Decimal("0.50")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    wants = (gross_amount * Decimal("0.30")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    savings = gross_amount - needs - wants
    return needs, wants, savings


def _on_salary_changed(user_id: int, year: int, month: int) -> None:
    # side effects executed after postgresql, transaction commits:
    # invalidate Redis monthly summary cache.
    # queue celery task to rebuild & push report document to newsd
    cache.delete(monthly_tatals_cache_key(user_id, year, month))
    from apps.cache_bridge.tasks import rebuild_salary_reports

    rebuild_salary_reports.delay(user_id=user_id, year=year, month=month)


@transaction.atomic
def create_salary_record(*, user, validated_data: dict) -> SalaryRecord:
    gross = validated_data["gross_amount"]
    needs, wants, savings = calculate_50_30_20(gross)

    status_val = validated_data.get(
        "payment_status", SalaryRecord.PaymentStatus.PENDING
    )
    paid_at = validated_data.get("paid_at")
    if status_val == SalaryRecord.PaymentStatus.PAID and paid_at is None:
        paid_at = timezone.localdate()

    record = SalaryRecord.objects.create(
        user=user,
        job_title=validated_data["job_title"],
        employer_name=validated_data["employer_name"],
        year=validated_data["year"],
        month=validated_data["month"],
        gross_amount=gross,
        needs_amount=needs,
        wants_amount=wants,
        savings_amount=savings,
        payment_status=status_val,
        paid_at=paid_at,
        notes=validated_data.get("notes", ""),
    )

    transaction.on_commit(
        lambda: _on_salary_changed(record.user_id, record.year, record.month)
    )
    return record


@transaction.atomic
def update_salary_record(*, record: SalaryRecord, validated_data: dict) -> SalaryRecord:
    old_year, old_month = record.year, record.month

    for field in (
        "job_title",
        "employer_name",
        "year",
        "month",
        "payment_status",
        "paid_at",
        "notes",
    ):
        if field in validated_data:
            setattr(record, field, validated_data[field])

    if "gross_amount" in validated_data:
        gross = validated_data["gross_amount"]
        needs, wants, savings = calculate_50_30_20(gross)
        record.gross_amount = gross
        record.needs_amount = needs
        record.wants_amount = wants
        record.saving_amount = savings

    if (
        record.payment_status == SalaryRecord.PaymentStatus.PAID
        and record.paid_at is None
    ):
        record.paid_at = timezone.localdate()

    record.save()

    def _trigger_side_effects():
        _on_salary_changed(record.user_id, old_year, old_month)
        if (record.year, record.month) != (old_year, old_month):
            _on_salary_changed(record.user_id, record.year, record.month)

    transaction.on_commit(_trigger_side_effects)
    return record


@transaction.atomic
def delete_salary_record(*, record: SalaryRecord) -> None:
    user_id, year, month = record.user_id, record.year, record.month
    record.delete()
    transaction.on_commit(lambda: _on_salary_changed(user_id, year, month))
