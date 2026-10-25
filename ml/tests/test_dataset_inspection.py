import json
import zipfile
from pathlib import Path

from solanumia_ml.archives import extract_zip_without_overwrite, inspect_zip
from solanumia_ml.datasets import PLANT_VILLAGE, TOMATO_VILLAGE, is_tomato_label
from solanumia_ml.images import average_hash, sha256_file, verify_image_readable
from solanumia_ml.labels import (
    CanonicalLabelMapping,
    sources_for_canonical_label,
    validate_label_mappings,
)
from solanumia_ml.manifests import (
    ManifestRecord,
    find_exact_duplicate_record_groups,
    find_near_duplicate_candidates,
    inspect_dataset,
    write_inspection_manifest,
)


def _write_image(path: Path, color: tuple[int, int, int]) -> None:
    from PIL import Image

    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (4, 3), color=color).save(path)


def test_inspection_preserves_provenance_filters_crop_and_finds_duplicates(
    tmp_path: Path,
) -> None:
    root = tmp_path / "raw"
    first = root / "Tomato___healthy" / "first.png"
    duplicate = root / "Tomato___healthy" / "duplicate.png"
    _write_image(first, (30, 40, 50))
    duplicate.parent.mkdir(parents=True, exist_ok=True)
    duplicate.write_bytes(first.read_bytes())
    _write_image(root / "Pepper__bell___healthy" / "pepper.png", (1, 2, 3))
    invalid = root / "Tomato___Early_blight" / "broken.jpg"
    invalid.parent.mkdir(parents=True, exist_ok=True)
    invalid.write_bytes(b"not an image")

    inspection = inspect_dataset(root, PLANT_VILLAGE)

    assert [record.image_path for record in inspection.records] == [
        "Tomato___healthy/duplicate.png",
        "Tomato___healthy/first.png",
    ]
    assert {record.source_id for record in inspection.records} == {
        PLANT_VILLAGE.source_id
    }
    assert {record.original_label for record in inspection.records} == {
        "Tomato___healthy"
    }
    assert inspection.excluded_non_tomato_labels == ("Pepper__bell___healthy",)
    assert [issue.image_path for issue in inspection.invalid_files] == [
        "Tomato___Early_blight/broken.jpg"
    ]
    assert inspection.exact_duplicate_groups == (
        ("Tomato___healthy/duplicate.png", "Tomato___healthy/first.png"),
    )
    assert inspection.records[0].image_format == "PNG"
    assert (inspection.records[0].width, inspection.records[0].height) == (4, 3)
    assert inspection.records[0].near_duplicate_hash.startswith("ahash-8x8-")
    assert (
        find_exact_duplicate_record_groups(inspection.records)[0][0].source_id
        == PLANT_VILLAGE.source_id
    )
    assert find_near_duplicate_candidates(inspection.records) == ()


def test_image_helpers_validate_and_hash_synthetic_image(tmp_path: Path) -> None:
    image_path = tmp_path / "sample.png"
    from PIL import Image

    image = Image.new("L", (8, 8))
    image.putdata(range(64))
    image.save(image_path)

    verify_image_readable(image_path)
    assert len(sha256_file(image_path)) == 64
    assert average_hash(image_path) == "ahash-8x8-00000000ffffffff"


def test_manifest_is_deterministic_and_contains_source_metadata(tmp_path: Path) -> None:
    root = tmp_path / "raw"
    _write_image(root / "Tomato" / "healthy" / "sample.png", (10, 20, 30))
    inspection = inspect_dataset(root, PLANT_VILLAGE)
    first = tmp_path / "first.json"
    second = tmp_path / "second.json"

    write_inspection_manifest(inspection, first)
    write_inspection_manifest(inspection, second)

    assert first.read_bytes() == second.read_bytes()
    payload = json.loads(first.read_text(encoding="utf-8"))
    assert (
        payload["source"]["url"]
        == "https://www.kaggle.com/datasets/emmarex/plantdisease"
    )
    assert payload["records"][0]["original_label"] == "Tomato/healthy"


def test_tomato_only_source_keeps_leaf_class_labels_without_tomato_path_token(
    tmp_path: Path,
) -> None:
    root = tmp_path / "variant-a"
    _write_image(root / "train" / "Early_blight" / "sample.jpg", (10, 20, 30))

    inspection = inspect_dataset(root, TOMATO_VILLAGE)

    assert [record.original_label for record in inspection.records] == ["Early_blight"]
    assert inspection.excluded_non_tomato_labels == ()


def test_plantvillage_nested_packaging_copy_is_excluded_without_losing_root_class(
    tmp_path: Path,
) -> None:
    """The archive's nested PlantVillage directory must not double-count images."""
    root = tmp_path / "PlantVillage"
    _write_image(root / "Tomato_Bacterial_spot" / "valid-root.png", (1, 2, 3))
    _write_image(
        root / "PlantVillage" / "Tomato_Bacterial_spot" / "nested-copy.png",
        (1, 2, 3),
    )
    _write_image(
        root / "PlantVillage" / "Tomato_healthy" / "nested-only.png",
        (4, 5, 6),
    )

    inspection = inspect_dataset(
        root,
        PLANT_VILLAGE,
        excluded_relative_prefixes=("PlantVillage/",),
    )

    assert [record.image_path for record in inspection.records] == [
        "Tomato_Bacterial_spot/valid-root.png"
    ]
    assert [record.original_label for record in inspection.records] == [
        "Tomato_Bacterial_spot"
    ]
    assert all(
        not record.image_path.startswith("PlantVillage/")
        for record in inspection.records
    )


def test_label_mapping_allows_shared_class_but_requires_unique_source_label() -> None:
    mappings = [
        CanonicalLabelMapping("plantvillage", "Tomato___healthy", "tomato_healthy"),
        CanonicalLabelMapping("tomato-village", "Tomato/healthy", "tomato_healthy"),
    ]

    validate_label_mappings(mappings)
    assert sources_for_canonical_label(mappings, "tomato_healthy") == (
        "plantvillage",
        "tomato-village",
    )
    assert is_tomato_label("Tomato___healthy")
    assert is_tomato_label("tomate/tizon")
    assert not is_tomato_label("Pepper__bell___healthy")


def test_near_duplicate_candidates_use_hamming_distance_without_string_expansion() -> (
    None
):
    first = ManifestRecord(
        image_path="first.jpg",
        source_dataset="synthetic",
        original_label="Tomato___healthy",
        sha256="first",
        near_duplicate_hash="ahash-8x8-0000000000000000",
    )
    second = ManifestRecord(
        image_path="second.jpg",
        source_dataset="synthetic",
        original_label="Tomato___healthy",
        sha256="second",
        near_duplicate_hash="ahash-8x8-0000000000000001",
    )

    assert find_near_duplicate_candidates([first, second], max_hamming_distance=1) == (
        (first, second),
    )


def test_safe_zip_extraction_rejects_escape_and_existing_files(tmp_path: Path) -> None:
    archive = tmp_path / "dataset.zip"
    with zipfile.ZipFile(archive, "w") as output:
        output.writestr("PlantVillage/Tomato___healthy/leaf.jpg", b"image bytes")
    destination = tmp_path / "destination"

    inventory = inspect_zip(archive)
    extract_zip_without_overwrite(archive, destination)

    assert inventory.file_count == 1
    assert (
        destination / "PlantVillage/Tomato___healthy/leaf.jpg"
    ).read_bytes() == b"image bytes"
    try:
        extract_zip_without_overwrite(archive, destination)
    except FileExistsError:
        pass
    else:
        raise AssertionError("Existing dataset files must not be overwritten")

    unsafe = tmp_path / "unsafe.zip"
    with zipfile.ZipFile(unsafe, "w") as output:
        output.writestr("../outside.txt", b"no")
    try:
        inspect_zip(unsafe)
    except ValueError:
        pass
    else:
        raise AssertionError("Unsafe ZIP paths must be rejected")
