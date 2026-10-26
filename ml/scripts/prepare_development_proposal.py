"""Produce a review-only proposal from existing manifests and similarity queues."""

import csv
import json
from collections import Counter, defaultdict

from audit_b3c_authorization import (
    CANDIDATES,
    MANIFESTS,
    ROOT,
    _original_labels,
    _records,
)

from solanumia_ml.development_proposal import plan_candidates
from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.reservation import (
    State,
    propose_reservations,
    proposed_exclusion_groups,
)
from solanumia_ml.splitting import RecordKey, prepare_grouped_records
from solanumia_ml.visual_audit import load_candidates, load_manifest_references


def main():
    records = _records()
    grouped = prepare_grouped_records(records, _original_labels(records))
    candidates = load_candidates(CANDIDATES, load_manifest_references(MANIFESTS))
    export = json.loads((ROOT / "reports/relaciones-propuestas-validadas.json").read_text(encoding="utf-8"))
    decisions = export["decisions"]
    expected = {1, 2, 3, 4, 9, 11, 13, 14, 15, 16, 17}
    if export.get("tipo") != "propuestas_humanas_no_aplicadas" or len(decisions) != 18:
        raise ValueError("Unexpected proposal export")
    relations = {}
    all_relations = []
    for number, item in enumerate(decisions, 1):
        endpoints = tuple(RecordKey(*item[field].split(":", 1)) for field in ("first_id", "second_id"))
        all_relations.append(endpoints)
        if number in expected:
            required = "misma_fotografia" if number in {11, 15, 16, 17} else "pendiente_de_revision"
            if item["decision"] != required:
                raise ValueError("Unexpected relation decision")
            relations[f"{number:02d}"] = endpoints
    excluded = proposed_exclusion_groups(grouped, relations)
    group_labels = defaultdict(set)
    for row in grouped:
        group_labels[row.group_id].add((row.key.source_id, row.original_label))
    conflicts = {group for group, values in group_labels.items() if len(values) > 1}
    states = plan_candidates(grouped, candidates, set(excluded) | conflicts, all_relations)
    labels = {(item.source_id, item.original_label) for item in first_experiment_config().classes}
    proposal = propose_reservations(
        grouped, candidates, {group: (state, "Propuesta preventiva sin aprobar")
                              for group, state in states.items()}, valid_labels=labels,
    )
    if proposal.unresolved_crossings or any(item.state != states[item.record.group_id]
                                             for item in proposal.assignments):
        raise ValueError("Unresolved crossing in proposed assignments")
    if any(item.state == State.DESARROLLO_CANDIDATO and
           item.record.key.image_path.split("/", 1)[0].lower() == "test"
           for item in proposal.assignments):
        raise ValueError("Test image in development")
    members = defaultdict(list)
    for row in grouped:
        members[row.group_id].append(row)
    destination = ROOT / "reports/candidatos-desarrollo-reserva-no-autorizados.csv"
    with destination.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["grupo_existente", "estado_propuesto_no_autorizado", "fuente", "etiqueta", "fotografias"])
        for group, rows in sorted(members.items()):
            counts = Counter((row.key.source_id, row.original_label) for row in rows)
            for (source, label), count in sorted(counts.items()):
                writer.writerow([group, states[group].value, source, label, count])
    totals = Counter((row.key.source_id, row.original_label) for row in grouped)
    counts = Counter((item.record.key.source_id, item.record.original_label, item.state)
                     for item in proposal.assignments)
    groups = defaultdict(set)
    for item in proposal.assignments:
        groups[(item.record.key.source_id, item.record.original_label, item.state)].add(item.record.group_id)
    lines = ["| Fuente | Etiqueta original | Disponibles | Excluidas | Grupos desarrollo | Fotos desarrollo | Grupos reserva | Fotos reserva | Autorizadas |",
             "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for source, label in sorted(labels):
        values = ("PV" if source.startswith("plantvillage-") else "TV", label, totals[source, label],
                  counts[source, label, State.PENDIENTE_DECISION],
                  len(groups[source, label, State.DESARROLLO_CANDIDATO]),
                  counts[source, label, State.DESARROLLO_CANDIDATO],
                  len(groups[source, label, State.RESERVADO_EVALUACION]),
                  counts[source, label, State.RESERVADO_EVALUACION], 0)
        lines.append("| " + " | ".join(map(str, values)) + " |")
    sheet = """# Decisión de desarrollo y reserva — propuesta no autorizada

PV = PlantVillage; TV = Tomato Village. Disponibles son registros de los manifiestos, no fotografías autorizadas. Excluidas son componentes conectados con test, con las relaciones 11, 15, 16, 17 o las siete pendientes, o con grupos de etiquetas en conflicto. Las relaciones aHash disponibles y las 18 propuestas humanas se usan como barreras transitivas, no como identidad confirmada. La cola disponible no garantiza que todas las relaciones posibles estén representadas. No se usan fotografías originales de test en ninguno de los dos conjuntos candidatos.

Los grupos y estados propuestos están en [el archivo de revisión](candidatos-desarrollo-reserva-no-autorizados.csv). Son una bolsa de candidatos, no la selección limitada a 720 fotos ni una partición aprobada. La reserva contiene un grupo candidato por etiqueta cuando es posible; su tamaño es insuficiente para evaluaciones fiables y debe decidirse formalmente. No se acredita independencia de planta o sesión ni evaluación independiente. Diferentes fotografías no prueban independencia.

""" + "\n".join(lines) + """

## Decisiones y evidencia pendientes

- Revisar las relaciones 01–04, 09, 13 y 14 y las propuestas 11, 15–17, sus grupos completos y conflictos de etiquetas; registrar responsable, fecha y evidencia, sin convertir la propuesta en una decisión.
- Acreditar procedencia, derechos de uso, versiones y completitud de manifiestos y colas aHash/pHash; revisar las relaciones restantes y proteger test y sus vínculos potenciales.
- Aprobar explícitamente grupos completos, cuarentenas y una política defendible de reserva; resolver cobertura y tamaño de reserva, procedencia y limitaciones de independencia de planta/sesión.
- Revisar la selección concreta dentro del límite de 720, la cobertura de las 18 etiquetas y la ausencia de cruces; conservar la evidencia en los mecanismos existentes de selección y autorización.
- Cumplir las seis puertas B3C con sus evidencias y obtener autorización explícita y limitada para entrenamiento. Esta hoja y el CSV no cambian puertas ni habilitan el entrenador.

Reproducir desde `ml`: `$env:PYTHONPATH='src'; .\\.venv\\Scripts\\python.exe scripts/prepare_development_proposal.py`. No abre imágenes ni recalcula hashes.
"""
    (ROOT / "reports/decision-desarrollo-reserva.md").write_text(sheet, encoding="utf-8")
    print("\n".join(lines))
    print(f"Grupos existentes con conflicto de etiquetas: {len(conflicts)}")
    print(f"Relaciones aHash: {len(candidates)}; cruces pendientes desarrollo/reserva: {proposal.unresolved_crossings}")
    print(f"Archivo de revisión: {destination}")


if __name__ == "__main__":
    main()
