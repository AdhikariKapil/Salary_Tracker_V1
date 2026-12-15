from datetime import date
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.salary.models import SalaryRecord
from apps.salary.services import create_salary_record
from common.drf_permissions import get_registered_role_models

User = get_user_model()


class Command(BaseCommand):
    help = "Seeds Snowberry V2 RBAC roles (Groups), demo users, and initial 50-30-20 salary records."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="LOCAL DEV ONLY: wipes seeded users, groups, and salary records before re-seeding.",
        )

    def handle(self, *args, **options):
        if options["reset"]:
            if not settings.DEBUG:
                raise CommandError(
                    "Refusing to run --reset when DEBUG=False (shared/production guard)."
                )
            self._reset_seeded_data()

        with transaction.atomic():
            groups = self._seed_roles()
            users = self._seed_users(groups)
            self._seed_salary_records(users["intern"])

        self.stdout.write(self.style.SUCCESS("seed_data completed successfully."))
        self.stdout.write("  Logins (password: pass1234!):")
        self.stdout.write("    - admin@prixa.local    (Superuser / Admin)")
        self.stdout.write(
            "    - intern@prixa.local   (Role: Employee — full CRUD on own salary & view payslips)"
        )
        self.stdout.write(
            "    - auditor@prixa.local  (Role: Auditor — read-only view permissions)"
        )
        self.stdout.write(
            "    - viewer@prixa.local   (Role: Restricted — NO salary/payslip permissions, tests 403)"
        )

    def _reset_seeded_data(self):
        self.stdout.write(self.style.WARNING("Resetting local seeded data..."))
        SalaryRecord.all_objects.all().hard_delete()
        User.objects.filter(
            username__in=[
                "admin@prixa.local",
                "intern@prixa.local",
                "auditor@prixa.local",
                "viewer@prixa.local",
            ]
        ).delete()
        Group.objects.filter(name__in=["Employee", "Auditor", "Restricted"]).delete()

    def _get_model_permissions(
        self, app_label: str, model_name: str
    ) -> list[Permission]:
        ct = ContentType.objects.filter(app_label=app_label, model=model_name).first()
        if ct is None:
            return []
        return list(Permission.objects.filter(content_type=ct))

    def _seed_roles(self) -> dict[str, Group]:
        employee_group, _ = Group.objects.get_or_create(name="Employee")
        auditor_group, _ = Group.objects.get_or_create(name="Auditor")
        restricted_group, _ = Group.objects.get_or_create(name="Restricted")

        # Core model permissions
        salary_perms = self._get_model_permissions("salary", "salaryrecord")

        # Dynamically discovered extension model permissions (e.g., ('payslip', 'payslip'))
        ext_perms: list[Permission] = []
        for app_label, model_name in get_registered_role_models():
            ext_perms.extend(self._get_model_permissions(app_label, model_name))

        all_managed_perms = salary_perms + ext_perms
        view_only_perms = [
            p for p in all_managed_perms if p.codename.startswith("view_")
        ]

        employee_group.permissions.set(all_managed_perms)
        auditor_group.permissions.set(view_only_perms)
        restricted_group.permissions.set(
            []
        )  # Intentionally empty to verify 403 Forbidden in tests

        return {
            "employee": employee_group,
            "auditor": auditor_group,
            "restricted": restricted_group,
        }

    def _seed_users(self, groups: dict[str, Group]) -> dict[str, User]:
        admin_user, created = User.objects.get_or_create(
            username="admin@prixa.local",
            defaults={
                "email": "admin@prixa.local",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin_user.set_password("pass1234!")
            admin_user.save()

        intern_user, created = User.objects.get_or_create(
            username="intern@prixa.local",
            defaults={"email": "intern@prixa.local", "is_staff": True},
        )
        if created:
            intern_user.set_password("pass1234!")
            intern_user.save()
        intern_user.groups.set([groups["employee"]])

        auditor_user, created = User.objects.get_or_create(
            username="auditor@prixa.local",
            defaults={"email": "auditor@prixa.local"},
        )
        if created:
            auditor_user.set_password("pass1234!")
            auditor_user.save()
        auditor_user.groups.set([groups["auditor"]])

        restricted_user, created = User.objects.get_or_create(
            username="viewer@prixa.local",
            defaults={"email": "viewer@prixa.local"},
        )
        if created:
            restricted_user.set_password("pass1234!")
            restricted_user.save()
        restricted_user.groups.set([groups["restricted"]])

        return {
            "admin": admin_user,
            "intern": intern_user,
            "auditor": auditor_user,
            "restricted": restricted_user,
        }

    def _seed_salary_records(self, intern_user: User) -> None:
        samples = [
            {
                "job_title": "Backend Intern",
                "employer_name": "Prixa",
                "year": 2026,
                "month": 11,
                "gross_amount": Decimal("25000.00"),
                "payment_status": SalaryRecord.PaymentStatus.PAID,
                "paid_at": date(2026, 11, 30),
                "notes": "November stipend",
            },
            {
                "job_title": "Backend Intern",
                "employer_name": "Prixa",
                "year": 2026,
                "month": 12,
                "gross_amount": Decimal("30000.00"),
                "payment_status": SalaryRecord.PaymentStatus.PAID,
                "paid_at": date(2026, 12, 10),
                "notes": "December stipend",
            },
            {
                "job_title": "Freelance Python Script",
                "employer_name": "Upwork Client",
                "year": 2026,
                "month": 12,
                "gross_amount": Decimal("15000.00"),
                "payment_status": SalaryRecord.PaymentStatus.PENDING,
                "paid_at": None,
                "notes": "Awaiting invoice clearance",
            },
        ]

        for item in samples:
            exists = SalaryRecord.objects.filter(
                user=intern_user,
                employer_name=item["employer_name"],
                year=item["year"],
                month=item["month"],
            ).exists()
            if not exists:
                create_salary_record(user=intern_user, validated_data=item)
