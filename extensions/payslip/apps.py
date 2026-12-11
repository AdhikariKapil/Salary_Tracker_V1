from django.apps import AppConfig


class PayslipConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "extensions.payslip"
    label = "payslip"
    verbose_name = "Payslip Extensions"

    def ready(self):
        from common.drf_permissions import register_role_model
        from common.hooks import register_block
        from common.rbac import register_navigation

        from .block import BLOCK_TYPE, SPEC, fill

        register_block(BLOCK_TYPE, SPEC, fill, reads=("payslip.Payslip",))
        register_role_model("payslip", "payslip")
        register_navigation(
            "payslip",
            "payslip.view_payslip",
            label="Payslips",
            path="/ext/payslip",
        )
