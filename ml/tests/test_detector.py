from dataclasses import asdict
from io import BytesIO

import pytest
from PIL import Image

from solanumia_ml.detector import (
    MAX_IMAGE_BYTES,
    DetectorOutcome,
    ImageValidationError,
    UnavailableTomatoLeafDetector,
    validate_image,
)
from solanumia_ml.detector_examples import (
    DatasetPartition,
    DetectorExample,
    ExampleLabel,
    validate_partition_groups,
)


def image_bytes(mode="RGB", size=(64, 64), image_format="PNG"):
    stream = BytesIO()
    Image.new(mode, size).save(stream, format=image_format)
    return stream.getvalue()


@pytest.mark.parametrize("image_format", ["PNG", "JPEG", "WEBP"])
def test_valid_images_and_rgb_conversion(image_format):
    image = validate_image(image_bytes("L", image_format=image_format))
    assert image.mode == "RGB"
    assert image.size == (64, 64)
    image.close()


@pytest.mark.parametrize(
    ("data", "code"),
    [
        (b"broken", "invalid_image"),
        (image_bytes(image_format="BMP"), "unsupported_format"),
        (b"x" * (MAX_IMAGE_BYTES + 1), "file_too_large"),
        (image_bytes(size=(31, 64)), "dimensions_too_small"),
        (image_bytes()[:-10], "invalid_image"),
    ],
    ids=["corrupt", "unsupported", "large", "small", "truncated"],
)
def test_invalid_images(data, code):
    with pytest.raises(ImageValidationError) as error:
        validate_image(data)
    assert error.value.code == code


def test_detector_never_predicts_without_model():
    detector = UnavailableTomatoLeafDetector()
    for data in (image_bytes(), b"broken"):
        result = detector.detect(data)
        assert result.outcome == DetectorOutcome.INCONCLUSIVE
        assert result.availability == "unavailable"
        assert result.model is None
        assert result.reason
        assert result.processing
    assert asdict(detector.detect(image_bytes()))["reason"] == "detector_unavailable"


def test_examples_require_provenance_and_group_separation():
    example = DetectorExample(
        "source",
        ExampleLabel.POSITIVE,
        DatasetPartition.DEVELOPMENT,
        "permission documented",
        "none known",
        "session",
    )
    other = DetectorExample(
        "source",
        ExampleLabel.NEGATIVE,
        DatasetPartition.EVALUATION,
        "permission documented",
        "none known",
        "session",
    )
    with pytest.raises(ValueError, match="cross partitions"):
        validate_partition_groups([example, other])
    with pytest.raises(ValueError):
        DetectorExample(
            "", ExampleLabel.INCONCLUSIVE, DatasetPartition.DEVELOPMENT, "yes", "none"
        )
