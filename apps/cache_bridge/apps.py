from django.apps import AppConfig


class CacheBridgeConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.cache_bridge"
    label = "cache_bridge"
    verbose_name = "Cache Bridge (newsd)"
