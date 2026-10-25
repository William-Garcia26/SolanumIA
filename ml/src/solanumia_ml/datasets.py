import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DatasetSource:
    """Immutable provenance declaration for a dataset that may be inspected locally."""

    name: str
    reference: str
    url: str
    source_id: str
    tomato_only: bool = False
    label_is_leaf_folder: bool = False


PLANT_VILLAGE = DatasetSource(
    name="PlantVillage",
    reference="Kaggle: emmarex/plantdisease",
    url="https://www.kaggle.com/datasets/emmarex/plantdisease",
    source_id="plantvillage-emmarex-plantdisease",
)
TOMATO_VILLAGE = DatasetSource(
    name="Tomato-Village",
    reference="GitHub: mamta-joshi-gehlot/Tomato-Village",
    url="https://github.com/mamta-joshi-gehlot/Tomato-Village",
    source_id="tomato-village-mamta-joshi-gehlot-github",
    tomato_only=True,
    label_is_leaf_folder=True,
)

DATASET_SOURCES: tuple[DatasetSource, ...] = (PLANT_VILLAGE, TOMATO_VILLAGE)


def label_crop_components(original_label: str) -> tuple[str, ...]:
    """Return normalized path/label tokens without imposing a disease taxonomy."""
    return tuple(
        token.casefold()
        for token in re.split(r"[_\W]+", original_label, flags=re.UNICODE)
        if token
    )


def is_tomato_label(original_label: str) -> bool:
    """Identify tomato-labelled paths, including common Spanish spelling.

    This only decides whether an original label belongs to the tomato crop. It does
    not infer disease, health, or any canonical class.
    """
    return bool(
        {"tomato", "tomate"}.intersection(label_crop_components(original_label))
    )


def require_existing_dataset_root(root: Path) -> Path:
    """Validate only that an explicitly supplied local root exists.

    It does not download, rename, enumerate, or alter datasets.
    """
    if not root.is_dir():
        raise FileNotFoundError(f"Dataset root does not exist: {root}")
    return root
