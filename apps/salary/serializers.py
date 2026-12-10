from rest_framework import serializers

from apps.salary.models import SalaryRecord


class SalaryRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = SalaryRecord
        fields = (
            "id",
            "job_title",
            "employer_name",
            "year",
            "month",
            "gross_amount",
            "needs_amount",
            "wants_amount",
            "savings_amount",
            "payment_status",
            "paid_at",
            "notes",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "needs_amount",
            "wants_amount",
            "savings_amount",
            "created_at",
            "updated_at",
        )


class MonthlySummaryQuerySerializer(serializers.Serializer):
    year = serializers.IntegerField(min_value=2000, max_value=2100)
    month = serializers.IntegerField(min_value=1, max_value=12)
