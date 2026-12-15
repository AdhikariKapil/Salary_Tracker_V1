from decimal import Decimal

from django.db import transaction
from django.db.models import Sum

from apps.salary.models import SalaryRecord
from extensions.payslip.models import Payslip


@transaction.atomic
def generate_payslip_for_user(*, user_id: int, year: int, month: int) -> Payslip | None:
    # idempotency creates or updates a user's monthly Payslip from PAID SalaryRecord
    # returns none if the user has no PAID salary records for the month.

    paid_qs = SalaryRecord.objects.filter(
        user_id=user_id,
        year=year,
        month=month,
        payment_status=SalaryRecord.PaymentStatus.PAID,
    )
    if not paid_qs.exists():
        return None

    totals = paid_qs.aggregate(
        gross=Sum("gross_amount"),
        needs=Sum("needs_amount"),
        wants=Sum("wants_amount"),
        savings=Sum("savings_amount"),
    )
    line_items = [
        {
            "employer_name": row.employer_name,
            "job_title": row.job_title,
            "gross_amount": str(row.gross_amount),
            "paid_at": row.paid_at.isoformat() if row.paid_at else None,
        }
        for row in paid_qs
    ]

    payslip_number = f"PS-{year}{month:02d}-{user_id}"
    payslip, _created = Payslip.objects.update_or_create(
        user_id=user_id,
        year=year,
        month=month,
        defaults={
            "payslip_number": payslip_number,
            "total_gross": totals["gross"] or Decimal("0.00"),
            "needs_allocation": totals["needs"] or Decimal("0.00"),
            "wants_allocation": totals["wants"] or Decimal("0.00"),
            "savings_allocation": totals["savings"] or Decimal("0.00"),
            "line_items": line_items,
        },
    )
    from extensions.payslip.tasks import send_payslip_email

    transaction.on_commit(lambda: send_payslip_email.delay(payslip_id=str(payslip.id)))
    return payslip
