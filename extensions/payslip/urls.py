from django.urls import path

from extensions.payslip.views import (
    PayslipBlockPreviewView,
    PayslipDetailView,
    PayslipListGenerateView,
)

urlpatterns = [
    path(
        "",
        PayslipListGenerateView.as_view(),
        name="payslip-list-generate",
    ),
    path(
        "<uuid:pk>/",
        PayslipDetailView.as_view(),
        name="payslip-detail",
    ),
    path(
        "block-preview/",
        PayslipBlockPreviewView.as_view(),
        name="payslip-block-preview",
    ),
]
