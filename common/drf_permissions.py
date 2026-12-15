from typing import ClassVar

from django.contrib.auth.models import AbstractUser
from rest_framework.permissions import BasePermission, DjangoModelPermissions

_ROLE_MODEL_REGISTRY: list[tuple[str, str]] = []


def register_role_model(
    app_label: str,
    model_name: str,
) -> None:
    # registers an extension's model so seed data and RBAC role management discover its Django permissions automatically.
    pair = (app_label.lower(), model_name.lower())
    if pair not in _ROLE_MODEL_REGISTRY:
        _ROLE_MODEL_REGISTRY.append(pair)


def get_registered_role_models() -> list[tuple[str, str]]:
    return list(_ROLE_MODEL_REGISTRY)


class StrictDjangoModelPermissions(DjangoModelPermissions):
    # unlike drf's default djangomodelpermissions , get/head/options also require the '<app>.view_<model>' permission so unauthorized roles cannot even read data.

    perms_map: ClassVar[dict[str, list[str]]] = {
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "OPTIONS": ["%(app_label)s.view_%(model_name)s"],
        "HEAD": ["%(app_label)s.view_%(model_name)s"],
        "POST": ["%(app_label)s.add_%(model_name)s"],
        "PUT": ["%(app_label)s.change_%(model_name)s"],
        "PATCH": ["%(app_label)s.change_%(model_name)s"],
        "DELETE": ["%(app_label)s.delete_%(model_name)s"],
    }


class IsSuperAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not isinstance(user, AbstractUser):
            return False
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return bool(user.is_superuser)
