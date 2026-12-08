from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass(frozen=True)
class BlockDefination:
    block_type: str
    spec: dict
    fill: Callable
    reads: tuple[str, ...] = field(default_factory=tuple)


# central in-memory registries populated by extensions in AppConfig.ready()
_BLOCK_REGISTRY: dict[str, BlockDefination] = {}


def register_block(
    block_type: str,
    spec: dict,
    fill: Callable,
    reads: tuple[str, ...] = (),
) -> None:
    # hook used by extensions to register a page-builder block without core ever importing the extension module.
    if block_type in _BLOCK_REGISTRY:
        raise ValueError(f"Block type {block_type} is already registered.")
    _BLOCK_REGISTRY[block_type] = BlockDefination(
        block_type=block_type,
        spec=spec,
        fill=fill,
        reads=tuple(reads),
    )


def get_registered_blocks() -> list[dict]:
    return [
        {
            "block_type": entry.block_type,
            "spec": entry.spec,
            "fill": entry.fill,
            "reads": entry.reads,
        }
        for entry in _BLOCK_REGISTRY.values()
    ]

    return dict(_BLOCK_REGISTRY)


def clear_registeries_for_test() -> None:
    # test helper to reset hook state between isolated pytest runs
    _BLOCK_REGISTRY.clear()
