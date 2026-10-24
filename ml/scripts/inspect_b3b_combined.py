"""Create reproducible PlantVillage, Tomato-Village, and combined B3B inventories."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from solanumia_ml.archives import inspect_zip
from solanumia_ml.datasets import PLANT_VILLAGE, TOMATO_VILLAGE
from solanumia_ml.manifests import (
    DatasetInspection,
    ManifestRecord,
    find_exact_duplicate_record_groups,
    find_near_duplicate_candidates,
    inspect_dataset,
    write_inspection_manifest,
)

CANDIDATE_LIMIT = 100_000
CANDIDATES_PER_RECORD = 5
COMPARISONS_PER_RECORD = 50

CANONICAL = {
    (PLANT_VILLAGE.source_id, "Tomato_Bacterial_spot"): (
        "tomato_bacterial_spot",
        "disease",
        "unique",
    ),
    (PLANT_VILLAGE.source_id, "Tomato_Early_blight"): (
        "tomato_early_blight",
        "disease",
        "pending_scientific_approval",
    ),
    (PLANT_VILLAGE.source_id, "Tomato_Late_blight"): (
        "tomato_late_blight",
        "disease",
        "pending_scientific_approval",
    ),
    (PLANT_VILLAGE.source_id, "Tomato_Leaf_Mold"): (
        "tomato_leaf_mold",
        "disease",
        "unique",
    ),
    (PLANT_VILLAGE.source_id, "Tomato_Septoria_leaf_spot"): (
        "tomato_septoria_leaf_spot",
        "disease",
        "unique",
    ),
    (PLANT_VILLAGE.source_id, "Tomato_Spider_mites_Two_spotted_spider_mite"): (
        "tomato_two_spotted_spider_mite",
        "pest",
        "unique",
    ),
    (PLANT_VILLAGE.source_id, "Tomato__Target_Spot"): (
        "tomato_target_spot",
        "disease",
        "unique",
    ),
    (PLANT_VILLAGE.source_id, "Tomato__Tomato_YellowLeaf__Curl_Virus"): (
        "tomato_yellow_leaf_curl_virus",
        "disease",
        "unique",
    ),
    (PLANT_VILLAGE.source_id, "Tomato__Tomato_mosaic_virus"): (
        "tomato_mosaic_virus",
        "disease",
        "unique",
    ),
    (PLANT_VILLAGE.source_id, "Tomato_healthy"): (
        "tomato_healthy",
        "healthy_leaf",
        "pending_scientific_approval",
    ),
    (TOMATO_VILLAGE.source_id, "Early_blight"): (
        "tomato_early_blight",
        "disease",
        "pending_scientific_approval",
    ),
    (TOMATO_VILLAGE.source_id, "Healthy"): (
        "tomato_healthy",
        "healthy_leaf",
        "pending_scientific_approval",
    ),
    (TOMATO_VILLAGE.source_id, "Late_blight"): (
        "tomato_late_blight",
        "disease",
        "pending_scientific_approval",
    ),
    (TOMATO_VILLAGE.source_id, "Leaf Miner"): ("tomato_leaf_miner", "pest", "unique"),
    (TOMATO_VILLAGE.source_id, "Magnesium Deficiency"): (
        "tomato_magnesium_deficiency",
        "nutritional_deficiency",
        "unique",
    ),
    (TOMATO_VILLAGE.source_id, "Nitrogen Deficiency"): (
        "tomato_nitrogen_deficiency",
        "nutritional_deficiency",
        "unique",
    ),
    (TOMATO_VILLAGE.source_id, "Pottassium Deficiency"): (
        "tomato_potassium_deficiency",
        "nutritional_deficiency",
        "unique",
    ),
    (TOMATO_VILLAGE.source_id, "Spotted Wilt Virus"): (
        "tomato_spotted_wilt_virus",
        "disease",
        "unique",
    ),
}


def write_csv(path: Path, fields: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def image_properties(records: tuple[ManifestRecord, ...]) -> list[dict[str, object]]:
    counts = Counter(
        (record.image_format, record.width, record.height, record.color_mode)
        for record in records
    )
    return [
        {
            "image_format": image_format,
            "width": width,
            "height": height,
            "color_mode": color_mode,
            "image_count": count,
        }
        for (image_format, width, height, color_mode), count in sorted(counts.items())
    ]


def near_rows(records: tuple[ManifestRecord, ...]) -> list[dict[str, object]]:
    return [
        {
            "first_source_id": first.source_id,
            "first_image_path": first.image_path,
            "first_original_label": first.original_label,
            "second_source_id": second.source_id,
            "second_image_path": second.image_path,
            "second_original_label": second.original_label,
            "hamming_distance_ahash_8x8": (
                int((first.near_duplicate_hash or "").rsplit("-", 1)[1], 16)
                ^ int((second.near_duplicate_hash or "").rsplit("-", 1)[1], 16)
            ).bit_count(),
        }
        for first, second in find_near_duplicate_candidates(
            records,
            max_hamming_distance=4,
            max_candidates=CANDIDATE_LIMIT,
            max_candidates_per_record=CANDIDATES_PER_RECORD,
            max_comparisons_per_record=COMPARISONS_PER_RECORD,
        )
    ]


def cross_near_rows(
    first_records: tuple[ManifestRecord, ...],
    second_records: tuple[ManifestRecord, ...],
) -> list[dict[str, object]]:
    """Find only cross-source aHash candidates, with the documented cap."""
    index: dict[tuple[int, int], list[tuple[ManifestRecord, int]]] = defaultdict(list)
    for first in first_records:
        value = int((first.near_duplicate_hash or "").rsplit("-", 1)[1], 16)
        for chunk_number in range(4):
            index[(chunk_number, (value >> (chunk_number * 16)) & 0xFFFF)].append(
                (first, value)
            )
    rows: list[dict[str, object]] = []
    for second in second_records:
        second_value = int((second.near_duplicate_hash or "").rsplit("-", 1)[1], 16)
        seen: set[str] = set()
        record_candidate_count = 0
        record_comparison_count = 0
        for chunk_number in range(4):
            chunk = (second_value >> (chunk_number * 16)) & 0xFFFF
            for bit in range(-1, 16):
                comparable_chunk = chunk if bit == -1 else chunk ^ (1 << bit)
                for first, first_value in index[(chunk_number, comparable_chunk)]:
                    if first.image_path in seen:
                        continue
                    seen.add(first.image_path)
                    record_comparison_count += 1
                    distance = (first_value ^ second_value).bit_count()
                    if first.sha256 == second.sha256 or distance > 4:
                        continue
                    rows.append(
                        {
                            "first_source_id": first.source_id,
                            "first_image_path": first.image_path,
                            "first_original_label": first.original_label,
                            "second_source_id": second.source_id,
                            "second_image_path": second.image_path,
                            "second_original_label": second.original_label,
                            "hamming_distance_ahash_8x8": distance,
                        }
                    )
                    record_candidate_count += 1
                    if len(rows) >= CANDIDATE_LIMIT:
                        return rows
                    if record_candidate_count >= CANDIDATES_PER_RECORD:
                        break
                    if record_comparison_count >= COMPARISONS_PER_RECORD:
                        break
                if (
                    record_candidate_count >= CANDIDATES_PER_RECORD
                    or record_comparison_count >= COMPARISONS_PER_RECORD
                ):
                    break
            if (
                record_candidate_count >= CANDIDATES_PER_RECORD
                or record_comparison_count >= COMPARISONS_PER_RECORD
            ):
                break
    return rows


def summary_for(
    inspection: DatasetInspection, manifest_path: Path, near_count: int
) -> dict[str, object]:
    counts = Counter(record.original_label for record in inspection.records)
    return {
        "source": asdict(inspection.source),
        "image_count": len(inspection.records),
        "original_labels": list(inspection.original_labels),
        "class_counts": dict(sorted(counts.items())),
        "excluded_non_tomato_labels": list(inspection.excluded_non_tomato_labels),
        "invalid_images": [asdict(item) for item in inspection.invalid_files],
        "exact_duplicate_group_count": len(inspection.exact_duplicate_groups),
        "exact_duplicate_image_count": sum(
            len(group) for group in inspection.exact_duplicate_groups
        ),
        "near_duplicate_candidate_count": near_count,
        "near_duplicate_candidates_may_be_truncated": near_count >= CANDIDATE_LIMIT,
        "near_duplicate_candidate_limit": CANDIDATE_LIMIT,
        "near_duplicate_method": "8x8 average hash, Hamming distance <= 4; candidates require visual review.",
        "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
    }


def markdown(summary: dict[str, object], catalog: list[dict[str, object]]) -> str:
    plant = summary["plantvillage"]
    tomato = summary["tomato_village"]
    cross = summary["cross_source"]
    catalog_rows = "\n".join(
        f"| {row['source_name']} | {row['original_label']} | {row['category']} | {row['canonical_label_proposal']} | {row['image_count']} | {row['equivalence_status']} |"
        for row in catalog
    )
    return f"""# B3B — inspección conjunta de PlantVillage y Tomato-Village

## Integridad y extracción

- PlantVillage ZIP: `{summary["plantvillage_zip"]["archive_path"]}`, {summary["plantvillage_zip"]["archive_bytes"]} bytes, SHA-256 `{summary["plantvillage_zip"]["archive_sha256"]}`.
- CRC de todos los miembros validado antes de la extracción; {summary["plantvillage_zip"]["file_count"]} archivos y {summary["plantvillage_zip"]["uncompressed_bytes"]} bytes sin comprimir.
- El ZIP contiene la raíz `PlantVillage/`, sin rutas absolutas ni `..`. Incluye además una copia anidada `PlantVillage/PlantVillage/`; el manifiesto usa exclusivamente las carpetas de clase directas y registra la copia anidada como artefacto de empaquetado, sin borrarla. Se extrajo exclusivamente bajo `data/raw/plantvillage/`, sin ejecutar miembros ni sobrescribir archivos. El ZIP original se conserva.

## Distribución de tomate

| Fuente | Imágenes tomate | Etiquetas tomate | Archivos inválidos | Grupos exactos internos | Candidatos casi duplicados internos |
| --- | ---: | ---: | ---: | ---: | ---: |
| PlantVillage | {plant["image_count"]} | {len(plant["class_counts"])} | {len(plant["invalid_images"])} | {plant["exact_duplicate_group_count"]} | {plant["near_duplicate_candidate_count"]} |
| Tomato-Village | {tomato["image_count"]} | {len(tomato["class_counts"])} | {len(tomato["invalid_images"])} | {tomato["exact_duplicate_group_count"]} | {tomato["near_duplicate_candidate_count"]} |

PlantVillage contiene {len(plant["excluded_non_tomato_labels"])} etiquetas originales de otros cultivos, excluidas solo del manifiesto de tomate y conservadas intactas en el origen.

Las búsquedas de casi duplicados se limitan a {COMPARISONS_PER_RECORD} comparaciones y {CANDIDATES_PER_RECORD} pares por imagen, y a {CANDIDATE_LIMIT:,} pares por ámbito. El resultado es una cola reproducible de revisión, no un conteo exhaustivo.

## Comparación entre fuentes

- Duplicados exactos entre fuentes: **{cross["exact_duplicate_group_count"]}** grupos / **{cross["exact_duplicate_image_count"]}** archivos.
- Candidatos de casi duplicado entre fuentes: **{cross["near_duplicate_candidate_count"]}**. Son una cola de revisión visual, no evidencia de observación idéntica.
- Las propiedades de imágenes están en `reports/b3b_plantvillage_image_properties.csv` y `reports/b3b_tomato_image_properties.csv`. No se presupone comparabilidad: PlantVillage procede de captura controlada y Tomato-Village incluye su propia estructura `train/test/val` y condiciones no documentadas de forma suficiente.

## Catálogo canónico propuesto (sin fusión)

| Fuente | Etiqueta original | Tipo | ID canónico propuesto | Imágenes | Estado de equivalencia |
| --- | --- | --- | --- | ---: | --- |
{catalog_rows}

Las filas con `pending_scientific_approval` usan una propuesta de ID común únicamente para facilitar la revisión fitopatológica. Las etiquetas originales y `source_id` permanecen obligatorios; no se han fusionado clases ni imágenes.

## Riesgos científicos y siguiente decisión

- Hay desbalance sustancial por clase y por fuente; informar métricas por fuente y por clase, no solo una media combinada.
- Los candidatos perceptuales, los duplicados exactos y posibles variantes de una misma planta/sesión deben quedar en un único grupo antes de crear cualquier partición.
- Ninguna equivalencia propuesta por nombre (incluidos sano, tizón temprano y tizón tardío) debe aprobarse sin revisión científica de definición, criterios visuales y procedencia.
- PlantVillage representa condiciones de captura controladas; no permite por sí solo afirmar generalización a campo. No se entrenó ningún modelo ni se alteraron contratos del backend.
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plant-root", type=Path, required=True)
    parser.add_argument("--tomato-root", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, default=Path("."))
    args = parser.parse_args()
    output = args.output_root.resolve()
    archive = inspect_zip(args.archive, verify_crc=True)
    plant = inspect_dataset(
        args.plant_root.resolve(),
        PLANT_VILLAGE,
        excluded_relative_prefixes=("PlantVillage/",),
    )
    tomato = inspect_dataset(args.tomato_root.resolve(), TOMATO_VILLAGE)
    plant_manifest = output / "data/manifests/plantvillage_tomato_inspection.json"
    tomato_manifest = output / "data/manifests/tomato_village_inspection.json"
    write_inspection_manifest(plant, plant_manifest)
    write_inspection_manifest(tomato, tomato_manifest)

    plant_near = near_rows(plant.records)
    tomato_near = near_rows(tomato.records)
    combined = plant.records + tomato.records
    combined_exact = find_exact_duplicate_record_groups(combined)
    cross_near = cross_near_rows(plant.records, tomato.records)
    cross_exact = [
        group
        for group in combined_exact
        if len({record.source_id for record in group}) > 1
    ]

    fields = [
        "first_source_id",
        "first_image_path",
        "first_original_label",
        "second_source_id",
        "second_image_path",
        "second_original_label",
        "hamming_distance_ahash_8x8",
    ]
    write_csv(
        output
        / "data/manifests/plantvillage_tomato_near_duplicate_candidates.full.csv",
        fields,
        plant_near,
    )
    write_csv(
        output / "data/manifests/tomato_village_near_duplicate_candidates.full.csv",
        fields,
        tomato_near,
    )
    write_csv(
        output / "data/manifests/cross_source_near_duplicate_candidates.full.csv",
        fields,
        cross_near,
    )
    write_csv(
        output / "reports/b3b_plantvillage_image_properties.csv",
        ["image_format", "width", "height", "color_mode", "image_count"],
        image_properties(plant.records),
    )
    write_csv(
        output / "reports/b3b_tomato_image_properties.csv",
        ["image_format", "width", "height", "color_mode", "image_count"],
        image_properties(tomato.records),
    )
    write_csv(
        output / "reports/b3b_plantvillage_invalid_images.csv",
        ["image_path", "issue"],
        [asdict(item) for item in plant.invalid_files],
    )
    write_csv(
        output / "reports/b3b_tomato_invalid_images.csv",
        ["image_path", "issue"],
        [asdict(item) for item in tomato.invalid_files],
    )
    write_csv(
        output / "reports/b3b_cross_source_exact_duplicates.csv",
        ["duplicate_group", "source_id", "image_path", "original_label", "sha256"],
        [
            {
                "duplicate_group": group_number,
                "source_id": record.source_id,
                "image_path": record.image_path,
                "original_label": record.original_label,
                "sha256": record.sha256,
            }
            for group_number, group in enumerate(cross_exact, start=1)
            for record in group
        ],
    )
    write_csv(
        output / "reports/b3b_cross_source_near_duplicate_sample.csv",
        fields,
        sorted(
            cross_near,
            key=lambda row: (
                row["hamming_distance_ahash_8x8"],
                str(row["first_image_path"]),
                str(row["second_image_path"]),
            ),
        )[:1000],
    )

    catalog = []
    for inspection in (plant, tomato):
        counts = Counter(record.original_label for record in inspection.records)
        for label, count in sorted(counts.items()):
            canonical, category, status = CANONICAL.get(
                (inspection.source.source_id, label),
                (
                    "pending_scientific_classification",
                    "unclassified",
                    "pending_scientific_approval",
                ),
            )
            catalog.append(
                {
                    "source_id": inspection.source.source_id,
                    "source_name": inspection.source.name,
                    "original_label": label,
                    "category": category,
                    "canonical_label_proposal": canonical,
                    "image_count": count,
                    "equivalence_status": status,
                    "mapping_note": "Original label and source provenance retained; no classes merged.",
                }
            )
    catalog_fields = [
        "source_id",
        "source_name",
        "original_label",
        "category",
        "canonical_label_proposal",
        "image_count",
        "equivalence_status",
        "mapping_note",
    ]
    write_csv(
        output / "reports/b3b_tomato_canonical_catalog.csv", catalog_fields, catalog
    )
    write_csv(
        output / "reports/b3b_plantvillage_class_catalog.csv",
        catalog_fields,
        [row for row in catalog if row["source_id"] == PLANT_VILLAGE.source_id],
    )
    write_csv(
        output / "reports/b3b_tomato_class_catalog.csv",
        catalog_fields,
        [row for row in catalog if row["source_id"] == TOMATO_VILLAGE.source_id],
    )

    summary = {
        "schema_version": 2,
        "plantvillage_zip": {
            **asdict(archive),
            "archive_path": args.archive.as_posix(),
        },
        "plantvillage": summary_for(plant, plant_manifest, len(plant_near)),
        "tomato_village": summary_for(tomato, tomato_manifest, len(tomato_near)),
        "cross_source": {
            "exact_duplicate_group_count": len(cross_exact),
            "exact_duplicate_image_count": sum(len(group) for group in cross_exact),
            "near_duplicate_candidate_count": len(cross_near),
            "near_duplicate_candidates_may_be_truncated": len(cross_near)
            >= CANDIDATE_LIMIT,
            "near_duplicate_candidate_limit": CANDIDATE_LIMIT,
            "near_duplicate_method": "8x8 average hash, Hamming distance <= 4; candidates require visual review.",
        },
    }
    write_csv(
        output / "reports/b3b_duplicate_summary.csv",
        [
            "scope",
            "exact_duplicate_group_count",
            "exact_duplicate_image_count",
            "near_duplicate_candidate_count",
        ],
        [
            {
                "scope": "plantvillage_tomato",
                "exact_duplicate_group_count": summary["plantvillage"][
                    "exact_duplicate_group_count"
                ],
                "exact_duplicate_image_count": summary["plantvillage"][
                    "exact_duplicate_image_count"
                ],
                "near_duplicate_candidate_count": len(plant_near),
            },
            {
                "scope": "tomato_village",
                "exact_duplicate_group_count": summary["tomato_village"][
                    "exact_duplicate_group_count"
                ],
                "exact_duplicate_image_count": summary["tomato_village"][
                    "exact_duplicate_image_count"
                ],
                "near_duplicate_candidate_count": len(tomato_near),
            },
            {
                "scope": "cross_source",
                "exact_duplicate_group_count": len(cross_exact),
                "exact_duplicate_image_count": sum(len(group) for group in cross_exact),
                "near_duplicate_candidate_count": len(cross_near),
            },
        ],
    )
    (output / "reports/b3b_inspection_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output / "reports/b3b_dataset_inspection.md").write_text(
        markdown(summary, catalog), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
