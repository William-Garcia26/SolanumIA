"""Local-only adapter for the audited seventh experimental Keras artifact.

TensorFlow is imported only after an operator explicitly configures a model
path, keeping the default API process independent from the optional runtime.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps

from app.ml.ports import InferencePrediction

EXPERIMENTAL_CLASSIFICATION = "EXPERIMENTAL_NO_VALIDADO"
MODEL_ID = "academico_septimo_20261027T074642577284Z"
MODEL_VERSION = "septimo-ajuste-fino-4500-controlado"
INPUT_SHAPE = (224, 224, 3)

# Output index is part of the artifact contract; do not alphabetize or merge it.
CLASS_ORDER: tuple[tuple[str, str], ...] = (
    ("plantvillage-emmarex-plantdisease", "Tomato_Bacterial_spot"),
    ("plantvillage-emmarex-plantdisease", "Tomato_Early_blight"),
    ("plantvillage-emmarex-plantdisease", "Tomato_Late_blight"),
    ("plantvillage-emmarex-plantdisease", "Tomato_Leaf_Mold"),
    ("plantvillage-emmarex-plantdisease", "Tomato_Septoria_leaf_spot"),
    ("plantvillage-emmarex-plantdisease", "Tomato_Spider_mites_Two_spotted_spider_mite"),
    ("plantvillage-emmarex-plantdisease", "Tomato__Target_Spot"),
    ("plantvillage-emmarex-plantdisease", "Tomato__Tomato_YellowLeaf__Curl_Virus"),
    ("plantvillage-emmarex-plantdisease", "Tomato__Tomato_mosaic_virus"),
    ("plantvillage-emmarex-plantdisease", "Tomato_healthy"),
    ("tomato-village-mamta-joshi-gehlot-github", "Early_blight"),
    ("tomato-village-mamta-joshi-gehlot-github", "Healthy"),
    ("tomato-village-mamta-joshi-gehlot-github", "Late_blight"),
    ("tomato-village-mamta-joshi-gehlot-github", "Leaf Miner"),
    ("tomato-village-mamta-joshi-gehlot-github", "Magnesium Deficiency"),
    ("tomato-village-mamta-joshi-gehlot-github", "Nitrogen Deficiency"),
    ("tomato-village-mamta-joshi-gehlot-github", "Pottassium Deficiency"),
    ("tomato-village-mamta-joshi-gehlot-github", "Spotted Wilt Virus"),
)
INSUFFICIENT_EVIDENCE_LABELS = frozenset({"Pottassium Deficiency"})


class ExperimentalInferenceError(RuntimeError):
    """Safe artifact/runtime error; callers must not expose local paths."""


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


@dataclass
class ExperimentalKerasInferenceService:
    """Keras adapter accepting encoded images and returning all 18 softmax scores."""

    model_path: Path
    expected_sha256: str
    _model: Any | None = None

    def _load_model(self) -> Any:
        if not self.model_path.is_file():
            raise ExperimentalInferenceError("El modelo experimental local no está disponible.")
        if file_sha256(self.model_path) != self.expected_sha256.lower():
            raise ExperimentalInferenceError("La verificación de integridad del modelo falló.")
        try:
            import tensorflow as tf
        except ImportError as exc:
            raise ExperimentalInferenceError(
                "La inferencia experimental requiere TensorFlow/Keras compatible y no está "
                "instalada."
            ) from exc
        try:
            model = tf.keras.models.load_model(self.model_path, compile=False)
        except Exception as exc:  # Keras errors vary by installed version.
            raise ExperimentalInferenceError("No se pudo cargar el modelo experimental.") from exc
        if tuple(model.input_shape[1:]) != INPUT_SHAPE or tuple(model.output_shape[1:]) != (18,):
            raise ExperimentalInferenceError(
                "El modelo no cumple el contrato de entrada o salida esperado."
            )
        return model

    def _get_model(self) -> Any:
        if self._model is None:
            self._model = self._load_model()
        return self._model

    @staticmethod
    def _pixels(image_bytes: bytes) -> Any:
        # The route validates the supported upload formats first. No file is written or retained.
        # The artifact owns x / 127.5 - 1 preprocessing, so retain 0..255 RGB.
        with Image.open(BytesIO(image_bytes)) as image:
            import numpy as np

            # Match the shared validator: orient first, then keep the historic
            # direct 224x224 resize used by the audited seventh artifact.
            rgb = (
                ImageOps.exif_transpose(image)
                .convert("RGB")
                .resize((224, 224), Image.Resampling.BILINEAR)
            )
            return np.asarray(rgb, dtype=np.float32)[np.newaxis, ...]

    def predict(self, image_bytes: bytes) -> tuple[InferencePrediction, ...]:
        import numpy as np

        pixels = self._pixels(image_bytes)
        scores = np.asarray(self._get_model()(pixels, training=False).numpy(), dtype=np.float64)
        if scores.shape != (1, 18) or not np.isfinite(scores).all():
            raise ExperimentalInferenceError("El modelo produjo una salida incompatible.")
        # Softmax is embedded in the audited artifact; never normalize again.
        if np.any(scores < 0) or not np.isclose(scores.sum(), 1.0, atol=1e-4):
            raise ExperimentalInferenceError("El modelo no produjo probabilidades válidas.")
        return tuple(
            InferencePrediction(source_id=source, original_label=label, confidence=float(score))
            for (source, label), score in zip(CLASS_ORDER, scores[0], strict=True)
        )
