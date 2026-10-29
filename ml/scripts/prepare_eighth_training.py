"""Create the immutable academic-local manifest for the eighth experiment.

It only combines records already admitted by the conservative policy: the
seventh manifest and its 6,257 unused conservative candidates.  Protected
validation/reservation identities and all components crossing those partitions
are rejected before the manifest is written.  Original photographs are read
only to verify their recorded SHA-256 digests.
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEVENTH = ROOT / "reports/manifiesto-septimo-4500-no-autorizado.csv"
UNUSED = ROOT / "reports/candidatos-septimo-rechazados-no-autorizados.csv"
PROTECTED = ROOT / "reports/candidatos-reducidos-485-74-no-autorizados.csv"
SAFE = ROOT / "reports/candidatos-ampliacion-quinto-no-autorizados.csv"
OUT = ROOT / "reports/generated/manifiesto-octavo-10757-autorizacion-verbal.csv"
META = ROOT / "reports/generated/manifiesto-octavo-10757-metadata.json"
ROOTS = {
    "plantvillage-emmarex-plantdisease": ROOT / "data/raw/plantvillage/PlantVillage",
    "tomato-village-mamta-joshi-gehlot-github": ROOT / "data/raw/tomato_village/Variant-a(Multiclass Classification)",
}

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    seventh, unused, protected, safe = read(SEVENTH), read(UNUSED), read(PROTECTED), read(SAFE)
    if len(seventh) != 4500 or len(unused) != 6257:
        raise ValueError("The frozen seventh inputs no longer have 4,500 + 6,257 records")
    components = {r["image_id"]: r["component_id"] for r in safe}
    components.update({r["image_id"]: r["component_id"] for r in protected})
    protected_rows = [r for r in protected if r["proposed_partition"] != "desarrollo"]
    protected_ids = {r["image_id"] for r in protected_rows}
    protected_components = {r["component_id"] for r in protected_rows}
    rows = seventh + unused
    ids = [r["image_id"] for r in rows]
    if len(rows) != 10757 or len(ids) != len(set(ids)):
        raise ValueError("Eighth selection is not exactly 10,757 unique records")
    # The conservative source policy already excluded exact duplicates and every
    # near-duplicate/relation component.  This check is retained at execution.
    if not set(ids) <= set(components):
        raise ValueError("Selection contains a record absent from conservative provenance")
    if set(ids) & protected_ids or {components[r["image_id"]] for r in rows} & protected_components:
        raise ValueError("Protected validation/reservation contamination detected")
    final = []
    for row in sorted(rows, key=lambda r: r["image_id"]):
        path = ROOTS[row["source_id"]] / row["relative_path"]
        if not path.is_file() or sha256(path) != row["sha256"]:
            raise ValueError(f"Byte-integrity mismatch: {row['image_id']}")
        final.append({key: row[key] for key in ("image_id", "source_id", "original_label", "relative_path", "sha256")}
                     | {"component_id": components[row["image_id"]]}
                     | {"partition": "desarrollo", "authorization_status": "AUTORIZACION_VERBAL_DECLARADA_USO_ACADEMICO_LOCAL",
                        "selection_version": "octavo-10757-conservador-v1"})
    fields = list(final[0])
    with OUT.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader(); writer.writerows(final)
    counts = Counter((r["source_id"], r["original_label"]) for r in final)
    metadata = {
        "classification": "EXPERIMENTAL_ACADEMICO_LOCAL",
        "authorization": "AUTORIZACION VERBAL DECLARADA — USO ACADEMICO LOCAL",
        "distribution_restriction": "No redistribucion de fotografias/pesos ni API publica.",
        "selection_version": "octavo-10757-conservador-v1",
        "images": len(final), "base_seventh": len(seventh), "added_unused_conservative": len(unused),
        "controls": "Prior policy excluded exact duplicates, near-duplicate/relation components and original test; this run verifies uniqueness, protected IDs/components and SHA-256 of every selected byte.",
        "input_sha256": {str(p.relative_to(ROOT)): sha256(p) for p in (SEVENTH, UNUSED, PROTECTED, SAFE)},
        "manifest_sha256": sha256(OUT),
        "counts_by_source_label": [{"source_id": s, "original_label": label, "count": n} for (s, label), n in sorted(counts.items())],
    }
    META.write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"images": len(final), "manifest": str(OUT), "sha256": metadata["manifest_sha256"]}))

if __name__ == "__main__":
    main()
