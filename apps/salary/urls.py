from django.urls import path

from apps.salary.views import (
    MonthlySalarySummaryView,
    SalaryRecordDetailView,
    SalaryRecordListCreateView,
)

urlpatterns = [
    path(
        "records/",
        SalaryRecordListCreateView.as_view(),
        name="salary-record-list-create",
    ),
    path(
        "records/<uuid:pk>/",
        SalaryRecordDetailView.as_view(),
        name="salary-record-detail",
    ),
    path("summary/", MonthlySalarySummaryView.as_view(), name="salary-monthly-summary"),
]
