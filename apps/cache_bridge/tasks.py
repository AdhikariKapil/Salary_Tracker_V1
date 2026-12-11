import logging

from celery import shared_task

from apps.cache_bridge.clients import NewsdClientError
from apps.cache_bridge.services import publish_monthly_report_to_newsd

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(NewsdClientError,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def rebuild_salary_reports(
    self,
    *,
    user_id: int,
    year: int,
    month: int,
) -> dict:
    # idempotent celery task triggered via transaction.on_commit whenever a SalaryRecord is created, updated or soft-deleted.

    doc = publish_monthly_report_to_newsd(user_id=user_id, year=year, month=month)
    logger.info(
        "Published salary report to newsd for user=%s %d-%02d", user_id, year, month
    )
    return {
        "user_id": user_id,
        "year": year,
        "month": month,
        "item_count": len(doc["items"]),
    }
