import logging

import httpx
from django.conf import settings

logger = logging.getLogger(__name__)


class NewsdClientError(Exception):
    """Raised when newsd cannot be reached or returns an unexpected error."""


def report_document_path(user_id: int, year: int, month: int) -> str:
    return f"/reports/{user_id}/{year}-{month:02d}"


def push_document(path: str, payload: dict) -> bool:
    """
    Pushes a JSON report document to newsd via HTTP PUT.
    Raises NewsdClientError on network failure or 5xx response.
    """
    url = f"{settings.NEWSD_BASE_URL.rstrip('/')}{path}"
    try:
        response = httpx.put(
            url,
            json=payload,
            timeout=settings.NEWSD_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return True
    except httpx.HTTPError as exc:
        logger.warning("Failed to push document %s to newsd: %s", path, exc)
        raise NewsdClientError(f"newsd push failed for {path}") from exc


def fetch_document(path: str) -> dict | None:
    """
    Fetches a pre-rendered report document from newsd.
    Returns None on 404 cache miss OR if newsd is offline so the caller
    can transparently fall back to Django.
    """
    url = f"{settings.NEWSD_BASE_URL.rstrip('/')}{path}"
    try:
        response = httpx.get(
            url,
            timeout=settings.NEWSD_TIMEOUT_SECONDS,
        )
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as exc:
        logger.warning(
            "newsd unreachable for %s (%s); falling back to Django", path, exc
        )
        return None
