from common.drf_permissions import StrictDjangoModelPermissions


class SalaryRecordPermission(StrictDjangoModelPermissions):
    # enforce salary.view_salaryrecord, salary.add_salaryrecord, salary.change_salaryrecord and salary.delete_salaryrecord

    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser:
            return True
        return obj.user_id == request.user.id
