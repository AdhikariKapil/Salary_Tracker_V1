from django.contrib import admin

from extensions.payslip.models import Payslip


@admin.register(Payslip)
class PayslipAdmin(admin.ModelAdmin):
    list_display = (
        "payslip_number",
        "user",
        "year",
        "month",
        "total_gross",
        "emailed_at",
        "deleted_at",
    )
    list_filter = ("year", "month")
    search_fields = ("payslip_number", "user__username")

    def get_queryset(self, request):
        return Payslip.all_objects.select_related("user")
