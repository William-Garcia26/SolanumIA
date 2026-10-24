"""Produce the B3B read-only dataset inventory and scientific review artifacts.

Run from the repository root with Python 3.11.  The script never downloads,
extracts, moves, or changes source images.  It writes only lightweight,
deterministic manifests and reports derived from the supplied local roots.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter
from collections.abc import Iterable
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from solanumia_ml.datasets import TOMATO_VILLAGE
from solanumia_ml.manifests import (
    DatasetInspection,
    ManifestRecord,
    find_near_duplicate_candidates,
    inspect_dataset,
    write_inspection_manifest,
)

CANONICAL_TOMATO_VILLAGE = {
    "Early_blight": ("tomato_early_blight", "disease"),
    "Healthy": ("tomato_healthy", "healthy_leaf"),
    "Late_blight": ("tomato_late_blight", "disease"),
    "Leaf Miner": ("tomato_leaf_miner", "pest"),
    "Magnesium Deficiency": ("tomato_magnesium_deficiency", "nutritional_deficiency"),
    "Nitrogen Deficiency": ("tomato_nitrogen_deficiency", "nutritional_deficiency"),
    "Pottassium Deficiency": ("tomato_potassium_deficiency", "nutritional_deficiency"),
    "Spotted Wilt Virus": ("tomato_spotted_wilt_virus", "disease"),
}


def _csv(path: Path, fieldnames: list[str], rows: Iterable[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _relative_non_image_files(root: Path) -> list[str]:
    image_suffixes = {".bmp", ".gif", ".jpeg", ".jpg", ".png", ".tif", ".tiff", ".webp"}
    return sorted(
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file() and path.suffix.casefold() not in image_suffixes
    )


def _partition(image_path: str) -> str:
    return (
        image_path.split("/", maxsplit=1)[0] if "/" in image_path else "unpartitioned"
    )


def _hamming(first: ManifestRecord, second: ManifestRecord) -> int:
    first_value = int((first.near_duplicate_hash or "").rsplit("-", maxsplit=1)[1], 16)
    second_value = int(
        (second.near_duplicate_hash or "").rsplit("-", maxsplit=1)[1], 16
    )
    return (first_value ^ second_value).bit_count()


def _git_revision(root: Path) -> str | None:
    for candidate in (root, *root.parents):
        if not (candidate / ".git").exists():
            continue
        result = subprocess.run(
            ["git", "-C", str(candidate), "rev-parse", "HEAD"],
            check=False,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip() if result.returncode == 0 else None
    return None


def _write_tomato_artifacts(
    inspection: DatasetInspection, root: Path, output_root: Path, acquired_on: str
) -> dict[str, object]:
    manifest_path = output_root / "data/manifests/tomato_village_inspection.json"
    write_inspection_manifest(inspection, manifest_path)
    records = inspection.records
    label_counts = Counter(record.original_label for record in records)
    partition_counts = Counter(
        (_partition(record.image_path), record.original_label) for record in records
    )
    near_pairs = find_near_duplicate_candidates(records, max_hamming_distance=4)
    duplicate_rows: list[dict[str, object]] = []
    for group_number, group in enumerate(inspection.exact_duplicate_groups, start=1):
        by_path = {record.image_path: record for record in records}
        for image_path in group:
            record = by_path[image_path]
            duplicate_rows.append(
                {
                    "duplicate_group": group_number,
                    "sha256": record.sha256,
                    "source_id": record.source_id,
                    "image_path": record.image_path,
                    "partition_as_published": _partition(record.image_path),
                    "original_label": record.original_label,
                }
            )
    _csv(
        output_root / "data/manifests/tomato_village_exact_duplicates.csv",
        [
            "duplicate_group",
            "sha256",
            "source_id",
            "image_path",
            "partition_as_published",
            "original_label",
        ],
        duplicate_rows,
    )
    near_rows = [
        {
            "first_source_id": first.source_id,
            "first_image_path": first.image_path,
            "first_partition_as_published": _partition(first.image_path),
            "second_source_id": second.source_id,
            "second_image_path": second.image_path,
            "second_partition_as_published": _partition(second.image_path),
            "hamming_distance_ahash_8x8": _hamming(first, second),
        }
        for first, second in near_pairs
    ]
    _csv(
        output_root
        / "data/manifests/tomato_village_near_duplicate_candidates.full.csv",
        [
            "first_source_id",
            "first_image_path",
            "first_partition_as_published",
            "second_source_id",
            "second_image_path",
            "second_partition_as_published",
            "hamming_distance_ahash_8x8",
        ],
        near_rows,
    )
    near_summary = Counter(
        (
            row["first_partition_as_published"],
            row["second_partition_as_published"],
            row["hamming_distance_ahash_8x8"],
        )
        for row in near_rows
    )
    _csv(
        output_root / "reports/b3b_tomato_near_duplicate_summary.csv",
        [
            "first_partition_as_published",
            "second_partition_as_published",
            "hamming_distance_ahash_8x8",
            "candidate_pair_count",
        ],
        [
            {
                "first_partition_as_published": first_partition,
                "second_partition_as_published": second_partition,
                "hamming_distance_ahash_8x8": distance,
                "candidate_pair_count": count,
            }
            for (first_partition, second_partition, distance), count in sorted(
                near_summary.items()
            )
        ],
    )
    cross_partition_rows = [
        row
        for row in near_rows
        if row["first_partition_as_published"] != row["second_partition_as_published"]
    ]
    _csv(
        output_root / "reports/b3b_tomato_near_duplicate_cross_partition_sample.csv",
        list(near_rows[0])
        if near_rows
        else [
            "first_source_id",
            "first_image_path",
            "first_partition_as_published",
            "second_source_id",
            "second_image_path",
            "second_partition_as_published",
            "hamming_distance_ahash_8x8",
        ],
        sorted(
            cross_partition_rows,
            key=lambda row: (
                row["hamming_distance_ahash_8x8"],
                row["first_image_path"],
                row["second_image_path"],
            ),
        )[:1000],
    )
    class_rows = []
    for label in sorted(label_counts):
        canonical_label, category = CANONICAL_TOMATO_VILLAGE.get(
            label, ("pending_scientific_review", "unclassified")
        )
        class_rows.append(
            {
                "source_id": TOMATO_VILLAGE.source_id,
                "original_label": label,
                "canonical_label_proposal": canonical_label,
                "category": category,
                "image_count": label_counts[label],
                "train_as_published": partition_counts[("train", label)],
                "test_as_published": partition_counts[("test", label)],
                "val_as_published": partition_counts[("val", label)],
                "mapping_note": "Original label retained; this proposal does not merge source classes.",
            }
        )
    _csv(
        output_root / "reports/b3b_tomato_class_catalog.csv",
        [
            "source_id",
            "original_label",
            "canonical_label_proposal",
            "category",
            "image_count",
            "train_as_published",
            "test_as_published",
            "val_as_published",
            "mapping_note",
        ],
        class_rows,
    )
    properties = Counter(
        (record.image_format, record.width, record.height, record.color_mode)
        for record in records
    )
    _csv(
        output_root / "reports/b3b_tomato_image_properties.csv",
        ["image_format", "width", "height", "color_mode", "image_count"],
        [
            {
                "image_format": image_format,
                "width": width,
                "height": height,
                "color_mode": color_mode,
                "image_count": count,
            }
            for (image_format, width, height, color_mode), count in sorted(
                properties.items()
            )
        ],
    )
    _csv(
        output_root / "reports/b3b_tomato_invalid_images.csv",
        ["image_path", "issue"],
        [asdict(issue) for issue in inspection.invalid_files],
    )
    return {
        "source": asdict(inspection.source),
        "acquired_on": acquired_on,
        "source_revision": _git_revision(root),
        "root_relative_to_repository": root.relative_to(output_root).as_posix(),
        "image_count": len(records),
        "original_labels": list(inspection.original_labels),
        "class_counts": dict(sorted(label_counts.items())),
        "partitions_as_published": {
            partition: sum(
                count
                for (current, _), count in partition_counts.items()
                if current == partition
            )
            for partition in sorted({partition for partition, _ in partition_counts})
        },
        "invalid_images": [asdict(issue) for issue in inspection.invalid_files],
        "non_image_files": _relative_non_image_files(root),
        "exact_duplicate_group_count": len(inspection.exact_duplicate_groups),
        "exact_duplicate_image_count": len(duplicate_rows),
        "near_duplicate_candidate_count": len(near_rows),
        "near_duplicate_cross_partition_candidate_count": len(cross_partition_rows),
        "near_duplicate_full_local_file": "data/manifests/tomato_village_near_duplicate_candidates.full.csv",
        "near_duplicate_method": "8x8 average hash, Hamming distance <= 4; candidates require visual review.",
        "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        "metadata_for_grouping": {
            "plant_id": "absent",
            "capture_session_id": "absent",
            "field_or_location_id": "absent",
            "capture_timestamp": "absent",
            "published_partition": "present but not accepted as evidence of independence",
        },
    }


def _markdown(summary: dict[str, object]) -> str:
    tomato = summary["tomato_village"]
    labels = tomato["class_counts"]
    rows = "\n".join(f"| {label} | {count} |" for label, count in labels.items())
    return f"""# B3B — inspección real de datasets

## Estado de las fuentes

| Fuente | Estado | Versión o referencia | Licencia comprobada |
| --- | --- | --- | --- |
| PlantVillage (`emmarex/plantdisease`) | No descargada: el endpoint oficial anónimo de Kaggle devolvió HTTP 404 el {summary["acquired_on"]}. | Kaggle versión 1 (30-10-2018), 342,230,723 bytes publicados. | `Unknown` en la API de Kaggle; atribuye los datos a `spMohanty/PlantVillage-Dataset`. No redistribuir ni usar más allá de lo permitido hasta confirmar derechos. |
| Tomato-Village, variante a (multiclase) | Inspeccionada localmente. | GitHub commit `{tomato["source_revision"]}`; se recuperó solo `Variant-a(Multiclass Classification)`. | El API de GitHub informó `license: null` y la copia no declara un archivo de licencia. Uso y redistribución pendientes de autorización del titular. |

## Inventario Tomato-Village

- Imágenes decodificadas: **{tomato["image_count"]}**.
- Formato: consulte `reports/b3b_tomato_image_properties.csv`; los datos originales no se modificaron.
- Imágenes ilegibles: **{len(tomato["invalid_images"])}**.
- Archivo no imagen conservado sin ejecutar: `{", ".join(tomato["non_image_files"]) or "ninguno"}`.
- Duplicados exactos: **{tomato["exact_duplicate_group_count"]}** grupos / **{tomato["exact_duplicate_image_count"]}** archivos involucrados.
- Candidatos de casi duplicado: **{tomato["near_duplicate_candidate_count"]}** pares ({tomato["near_duplicate_cross_partition_candidate_count"]} cruzan particiones publicadas; aHash 8×8, distancia de Hamming ≤4). Son candidatos, no decisiones de fusión. El listado exhaustivo queda local e ignorado en `{tomato["near_duplicate_full_local_file"]}`; Git conserva el resumen y una muestra cruzada revisable.

| Etiqueta original verificada | Imágenes |
| --- | ---: |
{rows}

El catálogo canónico propuesto está en `reports/b3b_tomato_class_catalog.csv`. Conserva la etiqueta original, incluida la grafía `Pottassium Deficiency`; normaliza únicamente su identificador canónico y no fusiona clases.

## Fuga de datos y partición

La fuente publica carpetas `train`, `test` y `val`, pero no se consideran todavía conjuntos independientes. No hay identificadores documentados de planta, sesión, finca/ubicación ni hora de captura. Antes de cualquier 70/15/15 deberán revisarse visualmente los pares candidatos, agrupar duplicados confirmados y usar una estrategia conservadora por lote/origen cuando sea posible. No se hicieron aumentos ni se produjo un split nuevo.

## Cobertura entre fuentes y riesgos

No se puede establecer todavía equivalencia de clases ni duplicados entre fuentes: PlantVillage no está disponible localmente. No se inventaron sus etiquetas, conteos ni correspondencias. Tomato-Village aporta enfermedad, plaga, deficiencias nutricionales y hojas sanas, pero su licencia no está declarada y sus particiones pueden contener dependencia por procedencia. PlantVillage además fue descrito por Tomato-Village como un entorno controlado, por lo que una evaluación futura debe informar resultados por fuente y evitar afirmar generalización de campo sin validación externa.

## Próxima fase

1. Autenticarse interactivamente en Kaggle en una terminal local, aceptar las condiciones del dataset y descargar únicamente `emmarex/plantdisease` en `data/raw/plantvillage/`; después repetir este script incluyendo esa raíz.
2. Confirmar por escrito derechos/licencia de ambas fuentes y conservar atribución a sus autores y al artículo de Gehlot, Saxena y Gandhi (2023), DOI `10.1007/s00530-023-01158-y`.
3. Revisar los CSV de duplicados, crear grupos de procedencia y aprobar el catálogo antes de dividir o entrenar.
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tomato-root", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, default=Path("."))
    parser.add_argument(
        "--acquired-on", required=True, help="ISO date recorded at acquisition time"
    )
    args = parser.parse_args()
    output_root = args.output_root.resolve()
    tomato_root = args.tomato_root.resolve()
    inspection = inspect_dataset(tomato_root, TOMATO_VILLAGE)
    tomato_summary = _write_tomato_artifacts(
        inspection, tomato_root, output_root, args.acquired_on
    )
    summary = {
        "schema_version": 1,
        "acquired_on": args.acquired_on,
        "plantvillage": {
            "status": "not_downloaded_anonymous_kaggle_endpoint_returned_404",
            "target_root_relative_to_repository": "data/raw/plantvillage",
            "reference": "Kaggle: emmarex/plantdisease",
            "version": 1,
            "last_updated": "2018-10-30T01:16:23.44Z",
            "published_total_bytes": 342230723,
            "license": "Unknown",
        },
        "tomato_village": tomato_summary,
        "cross_source": {
            "exact_duplicate_check": "not_possible_without_local_plantvillage",
            "near_duplicate_check": "not_possible_without_local_plantvillage",
            "equivalent_classes": "not_proposed_without_verified PlantVillage labels",
        },
    }
    (output_root / "reports").mkdir(parents=True, exist_ok=True)
    (output_root / "reports/b3b_inspection_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output_root / "reports/b3b_dataset_inspection.md").write_text(
        _markdown(summary), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
