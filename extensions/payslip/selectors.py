from django.db.models import QuerySet

from extensions.payslip.models import Payslip


def get_payslip_for_user(
    user, *, year: int | None = None, month: int | None = None
) -> QuerySet[Payslip]:
    qs = Payslip.objects.select_related("user").filter(user=user)
    if year is not None:
        qs = qs.filter(year=year)
    if month is not None:
        qs = qs.filter(month=month)
    return qs
