from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.views import APIView

from common.hooks import get_registered_blocks
from common.pagination import StandardResultsSetPagination
from common.rbac import get_registered_navigation
from common.responses import (
    error_response,
    paginated_success_response,
    success_response,
)
from extensions.payslip.models import Payslip
from extensions.payslip.permissions import PayslipPermission
from extensions.payslip.selectors import get_payslip_for_user
from extensions.payslip.serializers import (
    GeneratedPayslipInputSerializer,
    PayslipSerializer,
)
from extensions.payslip.services import generate_payslip_for_user


class PayslipListGenerateView(APIView):
    permission_classes = PayslipPermission
    queryset = Payslip.objects.none()

    def get(self, request):
        year = request.query_params.get("year")
        month = request.query_params.get("month")
        qs = get_payslip_for_user(
            request.user,
            year=int(year) if year and year.isdigit() else None,
            month=int(month) if month and month.isdigit() else None,
        )
        paginator = StandardResultsSetPagination()
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginated_success_response(
            paginator,
            PayslipSerializer(page, many=True).data,
            message="Payslips fetched successfully.",
        )

    def post(self, request):
        serializer = GeneratedPayslipInputSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                message="Invalid year/month",
                errors=serializer.errors,
            )

        payslip = generate_payslip_for_user(
            user_id=request.user.id,
            year=serializer.validated_data["year"],
            month=serializer.validated_data["month"],
        )
        if payslip is None:
            return error_response(
                message="No PAID salary records found for that month.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        return success_response(
            data=PayslipSerializer(payslip).data,
            message="Payslip generated successfully.",
            status_code=status.HTTP_201_CREATED,
        )


class PayslipDetailView(APIView):
    permission_classes = PayslipPermission
    queryset = Payslip.objects.none()

    def get(self, request, pk):
        payslip = get_object_or_404(Payslip.objects.select_related("user"), pk=pk)
        self.check_object_permissions(request, payslip)
        return success_response(data=PayslipSerializer(payslip).data)


class PayslipBlockPreviewView(APIView):
    # demonstrates the registered page-builder block and navigation hook output.

    permission_classes = PayslipPermission
    queryset = Payslip.objects.none()

    def get(self, request):
        year = request.query_params.get("year")
        month = request.query_params.get("month")
        block = get_registered_blocks().get("payslip_summary")
        rendered = block.fill(
            {"user_id": request.user.id},
            {
                "year": int(year) if year and year.isdigit() else None,
                "month": int(month) if month and month.isdigit() else None,
            },
        )
        return success_response(
            data={
                "block_spec": block.spec,
                "rendered": rendered,
                "navigation": get_registered_navigation(),
            },
            message="Payslip block rendered via extension hook.",
        )
