import logging

from celery import shared_task
from django.contrib.auth import get_user_model
from django.utils import timezone

from extensions.payslip.models import Payslip
from extensions.payslip.services import generate_payslip_for_user

logger = logging.getLogger(__name__)


@shared_task
def generate_monthly_payslip(
    *, year: int | None = None, month: int | None = None
) -> dict:
    # celery beat periodic task  (1st of each month) that generates payslips
    # for the previous month across all active users using .iterator() batching

    now = timezone.localdate()
    if year is None or month is None:
        if now.month == 1:
            year, month = now.year - 1, 12
        else:
            year, month = now.year, now.month - 1

    User = get_user_model()
    generated_count = 0
    for user_id in (
        User.objects.filter(is_active=True)
        .values_list("id", flat=True)
        .iterator(chunk_size=500)
    ):
        payslip = generate_payslip_for_user(user_id=user_id, year=year, month=month)
        if payslip is not None:
            generated_count += 1

    return {"year": year, "month": month, "generated": generated_count}


@shared_task
def send_payslip_email(*, payslip_id: str) -> dict:
    # idempotent per-employee email delivery task queued via transaction.on_commit.
    # skips sending if emailed_at is already populated

    payslip = Payslip.objects.select_related("user").filter(pk=payslip_id).first()
    if payslip is None:
        return {"status": "missing", "payslip_id": payslip_id}

    if payslip.emailed_at is not None:
        return {"status": "already_sent", "payslip_number": payslip.payslip_number}

    # simulated email dispatch (logs cleanly in worker output)
    logger.info(
        "Sending payslip %s to %s (gross=%s)",
        payslip.payslip_number,
        payslip.user.email or payslip.user.username,
        payslip.total_gross,
    )
    payslip.emailed_at = timezone.now()
    payslip.save(update_fields=["emailed_at", "updated_at"])
    return {"status": "sent", "payslip_number": payslip.payslip_number}
