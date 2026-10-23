from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class InferencePrediction:
    original_label: str
    confidence: float


class LeafInferenceService(Protocol):
    """Future inference boundary. Labels remain traceable to a model artifact."""

    def predict(self, image_bytes: bytes) -> Sequence[InferencePrediction]: ...
