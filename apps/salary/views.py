from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.views import APIView

from apps.salary.models import SalaryRecord
from apps.salary.permissions import SalaryRecordPermission
from apps.salary.selectors import (
    get_monthly_50_30_20_summary,
    get_salary_records_for_user,
)
from apps.salary.serializers import (
    MonthlySummaryQuerySerializer,
    SalaryRecordSerializer,
)
from apps.salary.services import (
    create_salary_record,
    delete_salary_record,
    update_salary_record,
)
from common.pagination import StandardResultsSetPagination
from common.responses import (
    error_response,
    paginated_success_response,
    success_response,
)


class SalaryRecordListCreateView(APIView):
    permission_classes = SalaryRecordPermission
    queryset = (
        SalaryRecord.objects.none()
    )  # required for djangomodelpermissions interospection

    def get(self, request):
        year = request.query_params.get("year")
        month = request.query_params.get("month")
        payment_status = request.query_params.get("payment_status")

        qs = get_salary_records_for_user(
            request.user,
            year=int(year) if year and year.isdigit() else None,
            month=int(month) if month and month.isdigit() else None,
            payment_status=payment_status,
        )
        paginator = StandardResultsSetPagination()
        page = paginator.paginate_queryset(qs, request, view=self)
        serializer = SalaryRecordSerializer(page, many=True)
        return paginated_success_response(
            paginator,
            serializer.data,
            message="Salary records fetched successfully.",
        )

    def post(self, request):
        serializer = SalaryRecordSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                message="Invalid salary record data.",
                errors=serializer.errors,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        try:
            record = create_salary_record(
                user=request.user,
                validated_data=serializer.validated_data,
            )
        except IntegrityError:
            return error_response(
                message="An active salary record for this employer, year, month already exists",
                status_code=status.HTTP_409_CONFLICT,
            )

        return success_response(
            data=SalaryRecordSerializer(record).data,
            message="Salary record created successfully.",
            status_code=status.HTTP_201_CREATED,
        )


class SalaryRecordDetailView(APIView):
    permission_classes = SalaryRecordPermission
    queryset = SalaryRecord.objects.non()

    def _get_object(self, request, pk):
        obj = get_object_or_404(SalaryRecord.objects.select_related("user"), pk=pk)
        self.check_object_permissions(request, obj)
        return obj

    def get(self, request, pk):
        record = self._get_object(request, pk)
        return success_response(data=SalaryRecordSerializer(record).data)

    def patch(self, request, pk):
        record = self._get_object(request, pk)
        serializer = SalaryRecordSerializer(record, data=request.data, partial=True)
        if not serializer.is_valid():
            return error_response(
                message="Invalid update data.",
                errors=serializer.errors,
            )
        try:
            updated = update_salary_record(
                record=record, validated_data=serializer.validated_data
            )
        except IntegrityError:
            return error_response(
                message="Duplicate active salary record for this employer, year and month",
                status_code=status.HTTP_409_CONFLICT,
            )
        return success_response(
            data=SalaryRecordSerializer(updated).data,
            message="Salary record updated successfully.",
        )

    def delete(self, request, pk):
        record = self._get_object(request, pk)
        delete_salary_record(record=record)
        return success_response(
            message="Salary record deleted successfully.",
        )


class MonthlySalarySummaryView(APIView):
    permission_classes = SalaryRecordPermission
    queryset = SalaryRecord.objects.none()

    def get(self, request):
        query_serializer = MonthlySummaryQuerySerializer(data=request.query_params)
        if not query_serializer.is_valid():
            return error_response(
                message="Provide valid year and month query parameters.",
                errors=query_serializer.errors,
            )
        data = get_monthly_50_30_20_summary(
            user_id=request.user.id,
            year=query_serializer.validated_data["year"],
            month=query_serializer.validated_data["month"],
        )
        return success_response(
            data=data,
            message="Monthly 50-30-20 summary retrieved.",
        )
