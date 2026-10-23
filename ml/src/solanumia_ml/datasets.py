from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DatasetSource:
    name: str
    reference: str


PLANT_VILLAGE = DatasetSource("PlantVillage", "Kaggle: emmarex/plantdisease")
TOMATO_VILLAGE = DatasetSource("Tomato-Village", "Tomato-Village source to be recorded")


def require_existing_dataset_root(root: Path) -> Path:
    """Validate only that an explicitly supplied local root exists.

    It does not download, rename, enumerate, or alter datasets.
    """
    if not root.is_dir():
        raise FileNotFoundError(f"Dataset root does not exist: {root}")
    return root
