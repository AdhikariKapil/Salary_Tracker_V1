"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

import importlib.util

from django.conf import settings
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)


def check_health(_request):
    return JsonResponse(
        {
            "status": "ok",
            "extensions": settings.SALARY_EXTENSIONS,
        }
    )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", check_health, name="api-health"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    path("api/v1/salary/", include("apps.salary.urls")),
    path("api/v1/reports/", include("apps.cache_bridge.urls")),
]

# dynamically mount /api/v1/ext/<key>/ for enabled extensions without hardcoding names.
for ext_key in settings.SALARY_EXTENSIONS:
    urls_module = f"extensions.{ext_key}.urls"
    if importlib.util.find_spec(urls_module) is not None:
        urlpatterns.append(path(f"api/v1/ext/{ext_key}/", include(urls_module)))
