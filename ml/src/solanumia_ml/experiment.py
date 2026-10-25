"""Typed, non-executable specification for the first ML experiment.

This module deliberately keeps source-specific labels separate.  It is a
technical experiment contract, not a claim that its outputs are agronomic
conditions or scientifically equivalent diagnoses.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from .architectures import ArchitectureName, preprocessing_for

ExperimentStage = Literal["technical_preliminary", "official_training", "final_evaluation"]


@dataclass(frozen=True, order=True)
class ExperimentalClass:
    source_id: str
    original_label: str
    index: int


@dataclass(frozen=True)
class ResourceLimits:
    device: Literal["cpu"] = "cpu"
    max_workers: int = 2
    max_images: int = 720
    pretrained_weights: Literal["none"] = "none"


@dataclass(frozen=True)
class ExperimentConfig:
    identifier: str
    version: str
    seed: int
    stage: ExperimentStage
    architecture: ArchitectureName
    image_size: tuple[int, int]
    batch_size: int
    epochs: int
    classes: tuple[ExperimentalClass, ...]
    resource_limits: ResourceLimits
    manifest_sha256: tuple[tuple[str, str], ...]
    catalog_path: str
    b3c_status: str
    training_authorized: bool = False

    @property
    def preprocessing(self) -> str:
        return preprocessing_for(self.architecture)

    def validate(self) -> None:
        if not self.identifier or not self.version or self.seed < 0:
            raise ValueError("Experiment identifier, version, and non-negative seed are required")
        if any(value <= 0 for value in (*self.image_size, self.batch_size, self.epochs)):
            raise ValueError("Image size, batch size, and epochs must be positive")
        if self.resource_limits.max_workers < 1 or self.resource_limits.max_images < 1:
            raise ValueError("Resource limits must be positive")
        ordered = tuple(sorted(self.classes, key=lambda item: item.index))
        if not ordered or tuple(item.index for item in ordered) != tuple(range(len(ordered))):
            raise ValueError("Class indices must be contiguous and start at zero")
        keys = [(item.source_id, item.original_label) for item in ordered]
        if any(not source or not label for source, label in keys) or len(set(keys)) != len(keys):
            raise ValueError("Every source-specific original label must occur exactly once")
        if self.training_authorized or self.stage != "technical_preliminary":
            raise ValueError("This preliminary configuration cannot authorize training")


def first_experiment_config() -> ExperimentConfig:
    """Return the frozen, source-preserving 18-output preliminary contract."""
    plant = "plantvillage-emmarex-plantdisease"
    tomato = "tomato-village-mamta-joshi-gehlot-github"
    labels = (
        (plant, "Tomato_Bacterial_spot"), (plant, "Tomato_Early_blight"),
        (plant, "Tomato_Late_blight"), (plant, "Tomato_Leaf_Mold"),
        (plant, "Tomato_Septoria_leaf_spot"),
        (plant, "Tomato_Spider_mites_Two_spotted_spider_mite"),
        (plant, "Tomato__Target_Spot"), (plant, "Tomato__Tomato_YellowLeaf__Curl_Virus"),
        (plant, "Tomato__Tomato_mosaic_virus"), (plant, "Tomato_healthy"),
        (tomato, "Early_blight"), (tomato, "Healthy"), (tomato, "Late_blight"),
        (tomato, "Leaf Miner"), (tomato, "Magnesium Deficiency"),
        (tomato, "Nitrogen Deficiency"), (tomato, "Pottassium Deficiency"),
        (tomato, "Spotted Wilt Virus"),
    )
    config = ExperimentConfig(
        identifier="first-tomato-technical-preliminary", version="1.0.0", seed=20261024,
        stage="technical_preliminary", architecture="MobileNetV2", image_size=(224, 224),
        batch_size=16, epochs=3,
        classes=tuple(ExperimentalClass(source, label, index) for index, (source, label) in enumerate(labels)),
        resource_limits=ResourceLimits(),
        manifest_sha256=(
            (plant, "a2decf801ce32319ceb936b1e215e42373d466092ce7ad7310fde88c1342193b"),
            (tomato, "8eb7815a98fcc62c95578e80ef880127abdd6d569254adaa417a918a651d4db9"),
        ),
        catalog_path="reports/b3b_tomato_canonical_catalog.csv", b3c_status="NO_AUTORIZADO",
    )
    config.validate()
    return config


def class_index(config: ExperimentConfig, source_id: str, original_label: str) -> int:
    config.validate()
    for item in config.classes:
        if (item.source_id, item.original_label) == (source_id, original_label):
            return item.index
    raise ValueError(f"Unknown source-specific original label: {(source_id, original_label)}")


def project_root_from(module_path: Path) -> Path:
    """Expose a testable provenance anchor without reading or altering inputs."""
    return module_path.resolve().parents[3]
