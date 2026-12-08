from dataclasses import dataclass


@dataclass(frozen=True)
class NavigationEntry:
    key: str
    permission: str
    label: str = ""
    path: str = ""


_NAVIGATION_REGISTRY: dict[str, NavigationEntry] = {}


def register_navigation(
    key: str,
    permission: str,
    label: str = "",
    path: str = "",
) -> None:
    # hook used by extensions in appconfig.ready() to expose a CMS navigation entry gated by django permissions.
    _NAVIGATION_REGISTRY[key] = NavigationEntry(
        key=key,
        permission=permission,
        label=label or key.replace("_", " ").title(),
        path=path or f"/ext/{key}",
    )


def get_registered_navigation() -> list[dict]:
    return [
        {
            "key": entry.key,
            "permission": entry.permission,
            "label": entry.label,
            "path": entry.path,
        }
        for entry in _NAVIGATION_REGISTRY.values()
    ]
