from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q, UniqueConstraint

from common.models import TimeStampedSoftDeleteModel


class SalaryRecord(TimeStampedSoftDeleteModel):
    class PaymentStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        PAID = "paid", "Paid"
        HOLD = "hold", "Hold"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="salary_records",
    )
    job_title = models.CharField(max_length=120)
    employer_name = models.CharField(max_length=120, db_index=True)
    year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(2000), MaxValueValidator(2100)],
        db_index=True,
    )
    month = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        db_index=True,
    )
    gross_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    needs_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    wants_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    savings_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        db_index=True,
    )
    paid_at = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-year", "-month", "-created_at"]
        indexes = [
            models.Index(fields=["user", "year", "month"], name="idx_salary_user_ym"),
        ]
        constraints = [
            UniqueConstraint(
                fields=["user", "employer_name", "year", "month"],
                condition=Q(deleted_at__isnull=True),
                name="uq_active_salary_user_employer_ym",
            ),
        ]

    def __str__(self) -> str:
        return (
            f"{self.employer_name} - {self.year}-{self.month:02d} ({self.gross_amount})"
        )
