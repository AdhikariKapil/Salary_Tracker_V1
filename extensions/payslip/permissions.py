from common.drf_permissions import StrictDjangoModelPermissions


class PayslipPermission(StrictDjangoModelPermissions):
    # enforces payslip.view_payslip / payslip.add_payslip and user ownership.

    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser:
            return True
        return obj.user_id == request.user.id
