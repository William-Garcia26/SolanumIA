from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from app.schemas.diagnosis import DetectorResult


@dataclass(frozen=True)
class InferencePrediction:
    source_id: str
    original_label: str
    confidence: float


class LeafInferenceService(Protocol):
    """Future inference boundary. Labels remain traceable to a model artifact."""

    def predict(self, image_bytes: bytes) -> Sequence[InferencePrediction]: ...


class TomatoLeafDetector(Protocol):
    """Future validated detector; a protocol alone does not authorize inference."""

    def detect(self, image_bytes: bytes) -> DetectorResult: ...
