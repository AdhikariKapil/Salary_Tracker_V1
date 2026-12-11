from decimal import Decimal

from django.db.models import Sum
from django.utils import timezone

from apps.cache_bridge.clients import (
    fetch_document,
    push_document,
    report_document_path,
)
from apps.salary.models import SalaryRecord


def build_monthly_report_document(user_id: int, year: int, month: int) -> dict:
    # builds the canonical JSON report document from postgresql (source of truth)
    records = list(
        SalaryRecord.objects.filter(
            user_id=user_id,
            year=year,
            month=month,
            payment_status=SalaryRecord.PaymentStatus.PAID,
        ).values(
            "id",
            "employer_name",
            "job_title",
            "gross_amount",
            "needs_amount",
            "wants_amount",
            "savings_amount",
            "paid_at",
        )
    )

    totals = SalaryRecord.objects.filter(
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

    serialized_items = [
        {
            "id": str(row["id"]),
            "employer_name": row["employer_name"],
            "job_title": row["job_title"],
            "gross_amount": str(row["gross_amount"]),
            "needs_amount": str(row["needs_amount"]),
            "wants_amount": str(row["wants_amount"]),
            "savings_amount": str(row["savings_amount"]),
            "paid_at": row["paid_at"].isoformat() if row["paid_at"] else None,
        }
        for row in records
    ]

    return {
        "user_id": user_id,
        "year": year,
        "month": month,
        "generated_at": timezone.now().isoformat(),
        "totals": {
            "gross": str(totals["total_gross"] or Decimal("0.00")),
            "needs": str(totals["total_needs"] or Decimal("0.00")),
            "wants": str(totals["total_wants"] or Decimal("0.00")),
            "savings": str(totals["total_savings"] or Decimal("0.00")),
        },
        "items": serialized_items,
    }


def publish_monthly_report_to_newsd(user_id: int, year: int, month: int) -> dict:
    # rebuild the monthly report from postgresql and pushes it to newsd
    doc = build_monthly_report_document(user_id=user_id, year=year, month=month)
    path = report_document_path(user_id=user_id, year=year, month=month)
    push_document(path=path, payload=doc)
    return doc


def get_monthly_report_with_fallback(
    user_id: int, year: int, month: int
) -> tuple[dict, str]:
    # read from newsd first,
    # if newsd misses (404) or is down/unreachable, fall back to Django postgresql.
    # returns (document, served_by).

    path = report_document_path(user_id=user_id, year=year, month=month)
    cached_doc = fetch_document(path)
    if cached_doc is not None:
        return cached_doc, "newsd"

    fresh_doc = build_monthly_report_document(user_id=user_id, year=year, month=month)
    return fresh_doc, "django_fallback"
