from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q, UniqueConstraint

from common.models import TimeStampedSoftDeleteModel


class Payslip(TimeStampedSoftDeleteModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="payslips",
    )
    year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(2000), MaxValueValidator(2100)],
        db_index=True,
    )
    month = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        db_index=True,
    )
    payslip_number = models.CharField(max_length=40, db_index=True)
    total_gross = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    needs_allocation = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    wants_allocation = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    savings_allocation = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    line_items = models.JSONField(default=list, blank=True)
    emailed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-year", "-month", "-created_at"]
        constraints = [
            UniqueConstraint(
                fields=["user", "year", "month"],
                condition=Q(deleted_at__isnull=True),
                name="uq_active_payslip_user_ym",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.payslip_number} ({self.user_id})"
