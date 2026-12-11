from django.urls import path

from apps.cache_bridge.views import MonthlyPublishedReportView

urlpatterns = [
    path(
        "monthly/",
        MonthlyPublishedReportView.as_view(),
        name="published-monthly-report",
    )
]
