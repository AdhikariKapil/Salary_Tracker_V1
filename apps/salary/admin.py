from django.contrib import admin

from apps.salary.models import SalaryRecord


@admin.register(SalaryRecord)
class SalaryRecordAdmin(admin.ModelAdmin):
    list_display = (
        "employer_name",
        "job_title",
        "user",
        "year",
        "month",
        "gross_amount",
        "needs_amount",
        "wants_amount",
        "savings_amount",
        "payment_status",
        "deleted_at",
    )
    list_filter = ("payment_status", "year", "month")
    search_fields = ("employer_name", "job_title", "user__username")
    readonly_fields = (
        "needs_amount",
        "wants_amount",
        "savings_amount",
        "created_at",
        "updated_at",
    )

    def get_queryset(self, request):
        return SalaryRecord.all_objects.select_related("user")
