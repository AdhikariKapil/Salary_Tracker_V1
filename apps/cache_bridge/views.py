from rest_framework.views import APIView

from apps.cache_bridge.services import get_monthly_report_with_fallback
from apps.salary.models import SalaryRecord
from apps.salary.permissions import SalaryRecordPermission
from apps.salary.serializers import MonthlySummaryQuerySerializer
from common.responses import error_response, success_response


class MonthlyPublishedReportView(APIView):
    # reads from newsd first, falling back to django if newsd is down.

    permission_classes = SalaryRecordPermission
    queryset = SalaryRecord.objects.none()

    def get(self, request):
        query_serializer = MonthlySummaryQuerySerializer(data=request.query_params)
        if not query_serializer.is_valid():
            return error_response(
                message="Provide valid year and month query parameters.",
                errors=query_serializer.errors,
            )
        year = query_serializer.validated_data["year"]
        month = query_serializer.validated_data["month"]

        doc, served_by = get_monthly_report_with_fallback(
            user_id=request.user.id,
            year=year,
            month=month,
        )
        return success_response(
            data={
                "served_by": served_by,
                "report": doc,
            },
            message=f"Monthly report served via {served_by}.",
        )
