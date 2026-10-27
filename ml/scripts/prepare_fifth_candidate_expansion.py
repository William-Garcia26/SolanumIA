"""Produce a conservative, review-only fifth-experiment expansion proposal.

The script reads versioned inventory and relationship evidence only.  It never
opens image bytes, changes source datasets, changes prior selections, or grants
authorization.  Any record touched by an exact duplicate, an existing aHash
candidate, a human relation proposal, or the source ``test`` partition is
excluded rather than inferred safe.
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFESTS = (
    ROOT / "data/manifests/plantvillage_tomato_inspection.json",
    ROOT / "data/manifests/tomato_village_inspection.json",
)
NEAR_DUPLICATE_FILES = (
    ROOT / "data/manifests/plantvillage_tomato_near_duplicate_candidates.full.csv",
    ROOT / "data/manifests/tomato_village_near_duplicate_candidates.full.csv",
    ROOT / "data/manifests/cross_source_near_duplicate_candidates.full.csv",
)
PRIOR_SELECTION = ROOT / "reports/candidatos-reducidos-485-74-no-autorizados.csv"
RELATIONS = ROOT / "reports/relaciones-propuestas-validadas.json"
OUT_ACCEPTED = ROOT / "reports/candidatos-ampliacion-quinto-no-autorizados.csv"
OUT_EXCLUDED = ROOT / "reports/candidatos-ampliacion-quinto-excluidos.csv"
OUT_METADATA = ROOT / "reports/candidatos-ampliacion-quinto-metadata.json"
OUT_REPORT = ROOT / "reports/ampliacion-segura-quinto-experimento.md"
VERSION = "ampliacion-quinto-conservadora-v1"


def key(source_id: str, image_path: str) -> tuple[str, str]:
    return source_id, image_path.replace("\\", "/")


def identifier(item: tuple[str, str]) -> str:
    return f"{item[0]}:{item[1]}"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_inventory() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for manifest_path in MANIFESTS:
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
        rows.extend(payload["records"])
    seen = {key(str(row["source_id"]), str(row["image_path"])) for row in rows}
    if len(rows) != 20_536 or len(seen) != len(rows):
        raise ValueError("Unexpected or non-unique complete inventory")
    labels = {(str(row["source_id"]), str(row["original_label"])) for row in rows}
    if len(labels) != 18:
        raise ValueError("Original 18-label inventory changed")
    return rows


def evidence_sets(rows: list[dict[str, object]]) -> dict[str, set[tuple[str, str]]]:
    duplicate_groups: dict[str, set[tuple[str, str]]] = defaultdict(set)
    for row in rows:
        duplicate_groups[str(row["sha256"])].add(key(str(row["source_id"]), str(row["image_path"])))
    exact = set().union(*(members for members in duplicate_groups.values() if len(members) > 1))

    near: set[tuple[str, str]] = set()
    for path in NEAR_DUPLICATE_FILES:
        with path.open(encoding="utf-8", newline="") as stream:
            for item in csv.DictReader(stream):
                near.add(key(item["first_source_id"], item["first_image_path"]))
                near.add(key(item["second_source_id"], item["second_image_path"]))

    proposed: set[tuple[str, str]] = set()
    for item in json.loads(RELATIONS.read_text(encoding="utf-8"))["decisions"]:
        for field in ("first_id", "second_id"):
            source_id, image_path = item[field].split(":", 1)
            proposed.add(key(source_id, image_path))

    with PRIOR_SELECTION.open(encoding="utf-8", newline="") as stream:
        prior = {key(item["source_id"], item["relative_path"]) for item in csv.DictReader(stream)}
    if len(prior) != 559:
        raise ValueError("Protected prior selection must contain 485 development plus 74 provisional records")

    original_test = {
        key(str(row["source_id"]), str(row["image_path"]))
        for row in rows
        if str(row["image_path"]).split("/", 1)[0].casefold() == "test"
    }
    return {
        "exact_duplicate": exact,
        "near_duplicate_or_unresolved_component": near,
        "human_relation_ambiguous": proposed,
        "already_protected_or_used": prior,
        "original_test_partition": original_test,
    }


def classify(rows: list[dict[str, object]], evidence: dict[str, set[tuple[str, str]]]):
    accepted, excluded = [], []
    for row in sorted(rows, key=lambda item: (str(item["source_id"]), str(item["original_label"]), str(item["image_path"]))):
        item_key = key(str(row["source_id"]), str(row["image_path"]))
        reasons = [name for name, values in evidence.items() if item_key in values]
        result = {
            "image_id": identifier(item_key),
            "source_id": item_key[0],
            "original_label": str(row["original_label"]),
            "relative_path": item_key[1],
            "sha256": str(row["sha256"]),
            # All non-singleton components are excluded by the policy above.
            # Persisting this explicit singleton ID makes that invariant auditable.
            "component_id": f"safe-singleton:{identifier(item_key)}",
            "selection_version": VERSION,
            "classification": "EXPERIMENTAL_NO_VALIDADO",
        }
        if reasons:
            excluded.append({**result, "exclusion_reasons": ";".join(reasons)})
        else:
            accepted.append({**result, "proposed_partition": "desarrollo_candidato"})
    if len(accepted) + len(excluded) != len(rows):
        raise AssertionError("Lost inventory record")
    if len({item["image_id"] for item in accepted}) != len(accepted):
        raise AssertionError("Duplicate accepted record")
    return accepted, excluded


def write_csv(path: Path, rows: list[dict[str, str]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def counts(rows: list[dict[str, str]]) -> Counter[tuple[str, str]]:
    return Counter((item["source_id"], item["original_label"]) for item in rows)


def main() -> None:
    inventory = load_inventory()
    evidence = evidence_sets(inventory)
    accepted, excluded = classify(inventory, evidence)
    accepted_fields = ["image_id", "source_id", "original_label", "relative_path", "sha256", "component_id", "proposed_partition", "selection_version", "classification"]
    excluded_fields = ["image_id", "source_id", "original_label", "relative_path", "sha256", "component_id", "exclusion_reasons", "selection_version", "classification"]
    write_csv(OUT_ACCEPTED, accepted, accepted_fields)
    write_csv(OUT_EXCLUDED, excluded, excluded_fields)
    accepted_counts, excluded_counts = counts(accepted), counts(excluded)
    metadata = {
        "classification": "EXPERIMENTAL_NO_VALIDADO",
        "selection_version": VERSION,
        "policy": "exclude all exact-duplicate members, all aHash candidate endpoints, all human-relation endpoints, all original-test records, and all 559 prior records",
        "input_sha256": {str(path.relative_to(ROOT)): sha256(path) for path in (*MANIFESTS, *NEAR_DUPLICATE_FILES, PRIOR_SELECTION, RELATIONS)},
        "accepted_count": len(accepted),
        "excluded_count": len(excluded),
        "accepted_csv_sha256": sha256(OUT_ACCEPTED),
        "excluded_csv_sha256": sha256(OUT_EXCLUDED),
        "accepted_by_source_label": [{"source_id": source, "original_label": label, "count": accepted_counts[source, label]} for source, label in sorted(accepted_counts)],
        "excluded_by_reason": {reason: sum(reason in item["exclusion_reasons"].split(";") for item in excluded) for reason in evidence},
    }
    OUT_METADATA.write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [
        "# Ampliación conservadora candidata para quinto experimento",
        "",
        "**Estado:** `EXPERIMENTAL_NO_VALIDADO`; propuesta de revisión, sin autorización ni entrenamiento.",
        "",
        f"Se aceptan **{len(accepted)}** fotografías adicionales: no pertenecen a los 559 registros ya usados/protegidos, no están bajo `test` original, no pertenecen a duplicados SHA-256, no son extremo de ningún candidato aHash existente y no aparecen en las relaciones humanas propuestas.",
        "",
        "| Procedencia | Etiqueta original | Adicionales candidatas | Excluidas por la política |",
        "|---|---|---:|---:|",
    ]
    all_labels = sorted({(str(row["source_id"]), str(row["original_label"])) for row in inventory})
    for source, label in all_labels:
        lines.append(f"| {source} | {label} | {accepted_counts[source, label]} | {excluded_counts[source, label]} |")
    lines += [
        "",
        "## Exclusiones verificables",
        "",
        "Los motivos completos por fotografía se guardan en el CSV de excluidos. La exclusión es acumulativa y conservadora: una foto con varias señales conserva todas sus razones.",
        "",
        "| Motivo | Registros tocados |",
        "|---|---:|",
    ]
    for reason in evidence:
        lines.append(f"| {reason} | {metadata['excluded_by_reason'][reason]} |")
    lines += [
        "",
        "## Límites",
        "",
        "La ausencia de una señal en estos manifiestos no prueba independencia de planta, sesión o parcela. Los candidatos aHash se tratan aquí como barreras protectoras, no como duplicados confirmados. No se altera la validación interna de 97 fotos, la reserva provisional de 74 ni ningún test original.",
        "",
        f"Huellas: [metadatos]({OUT_METADATA.name}), [aceptadas]({OUT_ACCEPTED.name}) y [excluidas]({OUT_EXCLUDED.name}).",
        "",
    ]
    OUT_REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"accepted": len(accepted), "excluded": len(excluded), "accepted_csv_sha256": metadata["accepted_csv_sha256"]}))


if __name__ == "__main__":
    main()
