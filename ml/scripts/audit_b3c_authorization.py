"""Evaluate B3C-5's six gates using existing local B3B/B3C evidence only."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from solanumia_ml.authorization import (
    AuthorizationGate,
    GateStatus,
    global_authorization_status,
)
from solanumia_ml.splitting import (
    RecordKey,
    load_inspection_manifest_records,
    prepare_grouped_records,
    simulate_group_split,
    validate_split_assignments,
)
from solanumia_ml.visual_audit import load_candidates, load_manifest_references

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261024
RATIOS = {"train": 0.70, "validation": 0.15, "test": 0.15}
MANIFESTS = (
    ROOT / "data/manifests/plantvillage_tomato_inspection.json",
    ROOT / "data/manifests/tomato_village_inspection.json",
)
CANDIDATES = (
    ROOT / "data/manifests/plantvillage_tomato_near_duplicate_candidates.full.csv",
    ROOT / "data/manifests/tomato_village_near_duplicate_candidates.full.csv",
    ROOT / "data/manifests/cross_source_near_duplicate_candidates.full.csv",
)
CATALOG = ROOT / "reports/b3b_tomato_canonical_catalog.csv"
DEFAULT_OUTPUT = ROOT / "reports/b3c_authorization_audit.md"


def _records():
    return tuple(row for path in MANIFESTS for row in load_inspection_manifest_records(path))


def _original_labels(records):
    return {
        (row.source_id, row.original_label): f"original:{row.source_id}:{row.original_label}"
        for row in records
    }


def _catalog_rows():
    with CATALOG.open(encoding="utf-8", newline="") as source:
        return tuple(csv.DictReader(source))


def _exact_group_count(records) -> int:
    counts = Counter(row.sha256 for row in records if row.sha256)
    return sum(count > 1 for count in counts.values())


def _coverage(prepared) -> tuple[int, int]:
    groups = {}
    for row in prepared:
        groups.setdefault((row.key.source_id, row.original_label), set()).add(row.group_id)
    return len(groups), min(len(value) for value in groups.values())


def _simulation_covers_every_original_label(simulation) -> bool:
    keys = {
        (item.record.key.source_id, item.record.original_label)
        for item in simulation.assignments
    }
    counts = Counter(
        (item.split, item.record.key.source_id, item.record.original_label)
        for item in simulation.assignments
    )
    return all(
        all(counts[split, source_id, original_label] > 0 for split in RATIOS)
        for source_id, original_label in keys
    )


def _review_queue(records, prepared, limit: int):
    simulation = simulate_group_split(prepared, ratios=RATIOS, seed=SEED)
    validate_split_assignments(simulation.assignments)
    split_by_key = {item.record.key: item.split for item in simulation.assignments}
    references = load_manifest_references(MANIFESTS)
    candidates = load_candidates(CANDIDATES, references)
    crossing = []
    for candidate in candidates:
        first_split = split_by_key[RecordKey(candidate.first.source_id, candidate.first.image_path)]
        second_split = split_by_key[RecordKey(candidate.second.source_id, candidate.second.image_path)]
        if "test" in {first_split, second_split} and first_split != second_split:
            crossing.append((candidate, first_split, second_split))
    return simulation, candidates, tuple(crossing[:limit]), len(crossing)


def evaluate(*, queue_limit: int = 25) -> dict[str, object]:
    """Read existing evidence and return a non-authorizing B3C-5 audit."""

    if queue_limit < 1:
        raise ValueError("Queue limit must be positive")
    records = _records()
    record_keys = {RecordKey(row.source_id, row.image_path) for row in records}
    labels = _original_labels(records)
    prepared = prepare_grouped_records(records, labels)
    simulation, candidates, queue, crossing_count = _review_queue(
        records, prepared, queue_limit
    )
    catalog = _catalog_rows()
    canonical_ids = {row["canonical_label_proposal"] for row in catalog}
    pending_equivalences = sum(
        row["equivalence_status"] == "pending_scientific_approval" for row in catalog
    )
    label_count, smallest_group_count = _coverage(prepared)
    exact_group_count = _exact_group_count(records)
    incomplete_identity_count = sum(
        not row.source_id or not row.image_path or not row.original_label
        for row in records
    )
    coverage_complete = _simulation_covers_every_original_label(simulation)
    final_partition_directories = tuple(
        str(path.relative_to(ROOT))
        for path in (ROOT / "data/partitions", ROOT / "data/splits")
        if path.exists()
    )
    gates = (
        AuthorizationGate(
            1,
            "Alcance y trazabilidad",
            "Hashes de manifiestos, catálogo/código, semilla, ratio y exclusiones o cuarentenas congelados.",
            "Manifiestos B3B, catálogo y semilla/ratio de B3C-4 disponibles; no hay acta final de exclusiones o cuarentenas.",
            GateStatus.PARCIAL,
            "Falta congelar y aprobar la lista final de exclusiones o cuarentenas.",
            "Crear y aprobar el acta con versiones, semilla, ratio y lista final.",
            True,
        ),
        AuthorizationGate(
            2,
            "Grupos confirmados",
            "SHA-256 agrupado, relaciones humanas positivas validadas y sin grupos cruzando conjuntos.",
            f"{exact_group_count} grupos SHA-256 y simulación sin cruce de grupos; no hay exportación humana validada.",
            GateStatus.PARCIAL,
            "Los duplicados exactos están controlados, pero faltan decisiones humanas validadas.",
            "Validar exportaciones B3C-2 y reagrupar sólo decisiones positivas.",
            True,
        ),
        AuthorizationGate(
            3,
            "Protección de prueba frente a candidatos",
            "Toda pareja pendiente que conecte prueba con otro conjunto queda decidida o en cuarentena documentada.",
            f"{len(candidates)} candidatos disponibles; {crossing_count} cruzan prueba en la simulación efímera; sin decisiones/cuarentenas validadas.",
            GateStatus.NO_CUMPLIDA,
            "La cola crítica aún no ha sido revisada ni puesta en cuarentena.",
            "Revisar la cola prioritaria o documentar cuarentena mínima y repetir sólo la simulación.",
            True,
        ),
        AuthorizationGate(
            4,
            "Etiquetas",
            "Acta de ruta por 18 claves originales o dictámenes para cada equivalencia usada.",
            f"Ruta original disponible con {label_count} claves; ruta canónica con {len(canonical_ids)} IDs y {pending_equivalences} filas pendientes.",
            GateStatus.NO_CUMPLIDA,
            "No existe acta de estrategia; las equivalencias siguen pendientes científicamente.",
            "Aprobar la ruta original o aportar dictámenes para Early Blight, Late Blight y Healthy.",
            True,
        ),
        AuthorizationGate(
            5,
            "Integridad estadística",
            "Grupos completos, cobertura final por clave/fuente y soporte aceptado por conjunto.",
            f"{len(record_keys)} identidades únicas, {incomplete_identity_count} incompletas, mínimo {smallest_group_count} grupos por clave y cobertura 70/15/15={coverage_complete}; no hay asignación final.",
            GateStatus.PARCIAL,
            "La cobertura se demostró sólo para la simulación, no para un manifiesto autorizado.",
            "Aceptar conteos finales tras las decisiones y cuarentenas de las puertas 2 y 3.",
            True,
        ),
        AuthorizationGate(
            6,
            "Riesgo residual y comunicación",
            "Declaración aprobada sobre ausencia de metadatos, independencia y límites de generalización.",
            "Las limitaciones están documentadas en B3C, pero no existe declaración de aceptación aprobada.",
            GateStatus.NO_CUMPLIDA,
            "No hay aceptación humana del riesgo residual ni de los usos prohibidos.",
            "Aprobar la declaración de limitaciones y presentación de métricas por fuente/etiqueta.",
            True,
        ),
    )
    return {
        "global_status": global_authorization_status(gates),
        "gates": gates,
        "record_count": len(records),
        "unique_record_key_count": len(record_keys),
        "incomplete_identity_count": incomplete_identity_count,
        "exact_group_count": exact_group_count,
        "simulation_assignment_count": len(simulation.assignments),
        "simulation_split_totals": dict(Counter(item.split for item in simulation.assignments)),
        "simulation_original_label_coverage_complete": coverage_complete,
        "candidate_count": len(candidates),
        "test_crossing_candidate_count": crossing_count,
        "queue": queue,
        "canonical_id_count": len(canonical_ids),
        "pending_equivalence_row_count": pending_equivalences,
        "final_partition_directories_found": final_partition_directories,
    }


def _markdown(audit: dict[str, object]) -> str:
    gates = audit["gates"]
    rows = [
        "# Auditoría operativa de autorización B3C-5",
        "",
        "**Estado global: NO_AUTORIZADO.** Este informe usa los manifiestos, CSV e informes ya existentes; no abre fotografías, no recalcula hashes/aHash, no crea una partición ni entrena un modelo.",
        "",
        "## Evidencia automática reutilizada",
        "",
        f"- {audit['record_count']:,} registros y {audit['unique_record_key_count']:,} claves `(source_id, image_path)` únicas; identidades incompletas: {audit['incomplete_identity_count']}.",
        f"- {audit['exact_group_count']} grupos exactos SHA-256; la simulación efímera 70/15/15 conserva {audit['simulation_assignment_count']:,} asignaciones en memoria.",
        f"- {audit['candidate_count']:,} candidatos aHash existentes; {audit['test_crossing_candidate_count']:,} conectan prueba con otro conjunto en esa simulación. Son candidatos, no duplicados confirmados.",
        f"- Cobertura de las 18 claves originales en la simulación: {audit['simulation_original_label_coverage_complete']}. Directorios de particiones finales encontrados: {list(audit['final_partition_directories_found'])}.",
        "",
        "## Seis puertas B3C-5",
        "",
        "| Puerta | Resultado | Evidencia disponible | Motivo / acción pendiente | Aprobación humana |",
        "| --- | --- | --- | --- | --- |",
    ]
    for gate in gates:
        rows.append(
            f"| {gate.identifier}. {gate.name} | {gate.status} | {gate.available_evidence} | {gate.reason} {gate.pending_action} | {'Sí' if gate.requires_human_approval else 'No'} |"
        )
    rows.extend(
        [
            "",
            "## Cola limitada de revisión prioritaria",
            "",
            "La cola siguiente toma sólo candidatos existentes que cruzan el límite prueba/no-prueba de la simulación efímera. El orden reutiliza distancia aHash, riesgo entre fuentes/cruce de carpetas publicadas y el ID estable; no prueba duplicación. Debe revisarse o ponerse en cuarentena el componente mínimo antes de una partición final.",
            "",
            "| # | Riesgo | Distancia aHash | Asignación efímera | `candidate_id` |",
            "| ---: | --- | ---: | --- | --- |",
        ]
    )
    for index, (candidate, first_split, second_split) in enumerate(audit["queue"], start=1):
        rows.append(
            f"| {index} | {candidate.risk} | {candidate.hamming_distance_ahash_8x8} | {first_split} / {second_split} | `{candidate.candidate_id}` |"
        )
    rows.extend(
        [
            "",
            "## Rutas de etiquetas",
            "",
            "- **A. Original:** las 18 claves `(source_id, original_label)` son técnicamente viables y preservan procedencia. Falta el acta humana que adopte esta ruta; no supone equivalencias científicas.",
            f"- **B. Canónica provisional:** hay {audit['canonical_id_count']} IDs propuestos y {audit['pending_equivalence_row_count']} filas con `pending_scientific_approval`. Early Blight, Late Blight y Healthy no pueden fusionarse, agregarse entre fuentes ni utilizarse para transferencia hasta contar con documentación de anotación, definición fitopatológica y dictamen experto trazable.",
            "",
            "## Ruta recomendada",
            "",
            "1. Aprobar formalmente la ruta A por etiquetas originales para no bloquear la partición por equivalencias pendientes.",
            "2. Revisar o poner en cuarentena documentada la cola crítica prueba/no-prueba; validar decisiones B3C-2 positivas y repetir sólo la simulación en memoria.",
            "3. Congelar el acta de trazabilidad y aceptar los conteos 70/15/15, incluidas exclusiones/cuarentenas y soporte por fuente/etiqueta.",
            "4. Aprobar la declaración de riesgo residual: sin metadatos de planta/sesión/parcela, sin independencia demostrada entre fuentes y sin inferencia de campo.",
            "",
            "Mientras una puerta no esté CUMPLIDA, B3C-5 impide generar una partición definitiva.",
            "",
        ]
    )
    return "\n".join(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--queue-limit", type=int, default=25)
    args = parser.parse_args()
    audit = evaluate(queue_limit=args.queue_limit)
    args.output.write_text(_markdown(audit), encoding="utf-8")
    print(json.dumps({key: value for key, value in audit.items() if key != "queue" and key != "gates"}, indent=2))


if __name__ == "__main__":
    main()
