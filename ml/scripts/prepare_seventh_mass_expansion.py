"""Build a deterministic, review-only 4,500-image seventh-experiment manifest.

This script does not train, load a model for inference, modify an image, or
read provisional/test image bytes.  It preserves every sixth-model training
ID, admits only records already accepted by the conservative fifth-expansion
policy, and verifies the bytes of the resulting development set against the
inspection-manifest SHA-256 values.
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SIXTH = ROOT / "model_artifacts/academico_sexto_20261027T015740001066Z/metadata.json"
SAFE_CANDIDATES = ROOT / "reports/candidatos-ampliacion-quinto-no-autorizados.csv"
INSPECTIONS = (
    ROOT / "data/manifests/plantvillage_tomato_inspection.json",
    ROOT / "data/manifests/tomato_village_inspection.json",
)
OUT_FINAL = ROOT / "reports/manifiesto-septimo-4500-no-autorizado.csv"
OUT_ADDED = ROOT / "reports/candidatos-septimo-aceptados-no-autorizados.csv"
OUT_REJECTED = ROOT / "reports/candidatos-septimo-rechazados-no-autorizados.csv"
OUT_METADATA = ROOT / "reports/candidatos-septimo-metadata.json"
VERSION = "septimo-4500-balanceado-conservador-v1"
TARGET_TOTAL = 4500

ROOTS = {
    "plantvillage-emmarex-plantdisease": ROOT / "data/raw/plantvillage/PlantVillage",
    "tomato-village-mamta-joshi-gehlot-github": (
        ROOT / "data/raw/tomato_village/Variant-a(Multiclass Classification)"
    ),
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def row_key(row: dict[str, str]) -> tuple[str, str]:
    return row["source_id"], row["relative_path"].replace("\\", "/")


def image_id(source_id: str, relative_path: str) -> str:
    return f"{source_id}:{relative_path}"


def load_inventory() -> dict[tuple[str, str], dict[str, str]]:
    records: dict[tuple[str, str], dict[str, str]] = {}
    for path in INSPECTIONS:
        for row in json.loads(path.read_text(encoding="utf-8"))["records"]:
            source_id = str(row["source_id"])
            relative_path = str(row["image_path"]).replace("\\", "/")
            key = source_id, relative_path
            if key in records:
                raise ValueError(f"Duplicate inventory record: {key}")
            records[key] = {
                "image_id": image_id(source_id, relative_path),
                "source_id": source_id,
                "original_label": str(row["original_label"]),
                "relative_path": relative_path,
                "sha256": str(row["sha256"]),
            }
    if len(records) != 20_536:
        raise ValueError("Inspection inventory count changed")
    return records


def class_key_from_id(value: str) -> tuple[str, str]:
    source_id, relative_path = value.split(":", 1)
    parts = relative_path.split("/")
    label = parts[0] if source_id.startswith("plantvillage-") else parts[1]
    return source_id, label


def load_current(classes: list[dict[str, object]], inventory: dict[tuple[str, str], dict[str, str]]):
    metadata = json.loads(SIXTH.read_text(encoding="utf-8-sig"))
    if metadata.get("classification") != "EXPERIMENTAL_NO_VALIDADO":
        raise ValueError("Sixth artifact classification changed")
    if metadata["classes"] != classes:
        raise ValueError("Class indices/order differ from sixth artifact")
    current = []
    for value in metadata["split"]["train"]:
        source_id, relative_path = value.split(":", 1)
        record = inventory.get((source_id, relative_path))
        if record is None:
            raise ValueError(f"Current training item absent from inventory: {value}")
        if class_key_from_id(value) != (record["source_id"], record["original_label"]):
            raise ValueError(f"Current training label mismatch: {value}")
        current.append(record)
    if len(current) != 1182 or len({item["image_id"] for item in current}) != 1182:
        raise ValueError("Sixth training identity is not exactly 1,182 unique images")
    return current


def target_counts(classes: list[dict[str, object]]) -> dict[tuple[str, str], int]:
    """Fixed near-equal caps for classes with enough safe supply.

    The remaining low-supply Tomato-Village labels are deliberately exhausted,
    rather than duplicated or padded with unsafe examples.
    """
    values = (375, 377, 377, 377, 377, 378, 378, 378, 266, 378,
              99, 10, 207, 130, 240, 68, 8, 77)
    return {
        (str(item["source_id"]), str(item["original_label"])): value
        for item, value in zip(classes, values, strict=True)
    }


def write_csv(path: Path, rows: list[dict[str, str]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def verify_bytes(rows: list[dict[str, str]]) -> None:
    for row in rows:
        path = ROOTS[row["source_id"]] / row["relative_path"]
        if not path.is_file():
            raise FileNotFoundError(path)
        if digest(path) != row["sha256"]:
            raise ValueError(f"SHA-256 differs from inspection inventory: {row['image_id']}")


def main() -> None:
    metadata = json.loads(SIXTH.read_text(encoding="utf-8-sig"))
    classes = metadata["classes"]
    if [item["index"] for item in classes] != list(range(18)):
        raise ValueError("Expected exactly the protected 18 class indices")
    inventory = load_inventory()
    current = load_current(classes, inventory)
    current_ids = {item["image_id"] for item in current}
    candidates = list(csv.DictReader(SAFE_CANDIDATES.open(encoding="utf-8", newline="")))
    if len(candidates) != 10_369:
        raise ValueError("Conservative candidate inventory count changed")
    available = []
    for candidate in candidates:
        record = inventory.get(row_key(candidate))
        if record is None or record["sha256"] != candidate["sha256"]:
            raise ValueError(f"Candidate provenance/SHA mismatch: {candidate['image_id']}")
        if candidate["image_id"] not in current_ids:
            available.append(record)
    if len(available) != 9575 or len({item["image_id"] for item in available}) != 9575:
        raise ValueError("Expected 9,575 unused safe candidates")

    current_counts = Counter((item["source_id"], item["original_label"]) for item in current)
    caps = target_counts(classes)
    selected, rejected = [], []
    for group in caps:
        choices = sorted(
            (item for item in available if (item["source_id"], item["original_label"]) == group),
            key=lambda item: item["image_id"],
        )
        needed = caps[group] - current_counts[group]
        if needed < 0 or len(choices) < needed:
            raise ValueError(f"Unsafe target or insufficient eligible records for {group}")
        selected.extend(choices[:needed])
        rejected.extend({**item, "rejection_reason": "not_selected_by_balanced_cap"} for item in choices[needed:])
    if len(selected) != TARGET_TOTAL - len(current) or len(rejected) + len(selected) != len(available):
        raise AssertionError("Selection does not account for all candidates")

    final = [
        {**item, "role": "retained_sixth_training", "proposed_partition": "desarrollo"}
        for item in current
    ] + [
        {**item, "role": "seventh_added", "proposed_partition": "desarrollo"}
        for item in selected
    ]
    final.sort(key=lambda item: item["image_id"])
    verify_bytes(final)
    final_counts = Counter((item["source_id"], item["original_label"]) for item in final)
    if len(final) != TARGET_TOTAL or len({item["image_id"] for item in final}) != TARGET_TOTAL:
        raise AssertionError("Final manifest identity/count failure")
    if final_counts != Counter(caps):
        raise AssertionError("Final category counts differ from deterministic caps")

    common = ["image_id", "source_id", "original_label", "relative_path", "sha256"]
    write_csv(OUT_FINAL, final, [*common, "role", "proposed_partition"])
    write_csv(OUT_ADDED, selected, [*common])
    write_csv(OUT_REJECTED, rejected, [*common, "rejection_reason"])
    output = {
        "classification": "EXPERIMENTAL_NO_VALIDADO",
        "selection_version": VERSION,
        "policy": "retain sixth 1182; use only prior conservative-safe candidates; select deterministic lexicographic IDs to fixed per-original-label caps; exclude test/reserve/validation by prior policy and current-ID subtraction",
        "source_model": "model_artifacts/academico_sexto_20261027T015740001066Z/model.keras",
        "target_total": TARGET_TOTAL,
        "retained_count": len(current),
        "added_count": len(selected),
        "rejected_unused_safe_count": len(rejected),
        "available_safe_unused_count": len(available),
        "input_sha256": {str(path.relative_to(ROOT)): digest(path) for path in (*INSPECTIONS, SAFE_CANDIDATES, SIXTH)},
        "output_sha256": {str(path.relative_to(ROOT)): digest(path) for path in (OUT_FINAL, OUT_ADDED, OUT_REJECTED)},
        "integrity": "all 4500 selected bytes SHA-256 match inspected inventory; class order/index equals sixth metadata; every retained sixth ID is present exactly once",
        "counts_by_class": [
            {**item, "retained": current_counts[(item["source_id"], item["original_label"])], "added": caps[(item["source_id"], item["original_label"])] - current_counts[(item["source_id"], item["original_label"])], "total": caps[(item["source_id"], item["original_label"])]}
            for item in classes
        ],
    }
    OUT_METADATA.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"final": len(final), "added": len(selected), "rejected": len(rejected)}))


if __name__ == "__main__":
    main()
