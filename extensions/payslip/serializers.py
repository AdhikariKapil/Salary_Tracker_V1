from rest_framework import serializers

from extensions.payslip.models import Payslip


class PayslipSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payslip
        fields = (
            "id",
            "payslip_number",
            "year",
            "month",
            "total_gross",
            "needs_allocation",
            "wants_allocation",
            "savings_allocation",
            "line_items",
            "emailed_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class GeneratedPayslipInputSerializer(serializers.Serializer):
    year = serializers.IntegerField(min_value=2000, max_value=2100)
    month = serializers.IntegerField(min_value=1, max_value=12)
