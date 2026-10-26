"""Write an explicitly unauthorized candidate proposal from existing evidence."""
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

from solanumia_ml.candidate_planning import plan_unapproved
from solanumia_ml.reservation import proposed_exclusion_groups
from solanumia_ml.splitting import RecordKey, prepare_grouped_records
from solanumia_ml.visual_audit import load_candidates, load_manifest_references

SEED = 20261024
VERSION = "candidatos-503-90-v1"
TV = "tomato-village-mamta-joshi-gehlot-github"
CSV_PATH = ROOT / "reports/candidatos-503-90-no-autorizados.csv"
REPORT = ROOT / "reports/seleccion-candidatos-503-90.md"


def inputs():
    raw = _records()
    rows = prepare_grouped_records(raw, _original_labels(raw))
    edges = load_candidates(CANDIDATES, load_manifest_references(MANIFESTS))
    export = json.loads((ROOT / "reports/relaciones-propuestas-validadas.json").read_text(encoding="utf-8"))
    decisions = export["decisions"]
    if export.get("tipo") != "propuestas_humanas_no_aplicadas" or len(decisions) != 18:
        raise ValueError("Unexpected human proposal export")
    relations, blocked = [], {}
    for number, item in enumerate(decisions, 1):
        endpoints = tuple(RecordKey(*item[field].split(":", 1)) for field in ("first_id", "second_id"))
        relations.append(endpoints)
        if item["decision"] in {"misma_fotografia", "pendiente_de_revision"}:
            blocked[str(number)] = endpoints
        elif item["decision"] != "fotografias_diferentes":
            raise ValueError("Unknown human proposal")
    excluded = set(proposed_exclusion_groups(rows, blocked))
    labels_by_group = defaultdict(set)
    for row in rows:
        labels_by_group[row.group_id].add((row.key.source_id, row.original_label))
    excluded.update(group for group, labels in labels_by_group.items() if len(labels) > 1)
    labels = {(row.key.source_id, row.original_label) for row in rows}
    if len(labels) != 18 or (TV, "Healthy") not in labels or (TV, "Pottassium Deficiency") not in labels:
        raise ValueError("Unexpected original label inventory")
    quotas = {label: (13 if label == (TV, "Healthy") else
                      10 if label == (TV, "Pottassium Deficiency") else 30, 5) for label in labels}
    return rows, edges, excluded, relations, quotas


def main():
    rows, edges, excluded, relations, quotas = inputs()
    selection, counts = plan_unapproved(rows, edges, excluded, relations, quotas, SEED)
    repeated, repeated_counts = plan_unapproved(reversed(rows), reversed(edges), excluded,
                                                reversed(relations), quotas, SEED)
    if selection != repeated or counts != repeated_counts:
        raise ValueError("Non-reproducible selection")
    if len({item.record.key for item in selection}) != len(selection):
        raise ValueError("Duplicate photograph")
    with CSV_PATH.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["image_id", "source_id", "original_label", "component_id", "proposed_partition",
                         "relative_path", "authorization_status", "selection_seed", "selection_version"])
        for item in selection:
            row = item.record
            writer.writerow([f"{row.key.source_id}:{row.key.image_path}", row.key.source_id,
                             row.original_label, item.component_id, item.partition, row.key.image_path,
                             "NO_AUTORIZADO", SEED, VERSION])
    actual = Counter(item.partition for item in selection)
    lines = ["# Candidatos 503/90 — NO AUTORIZADOS", "",
             (f"Seleccionados: {actual['desarrollo']} desarrollo y {actual['evaluacion_provisional']} evaluación provisional; "
             f"{len(selection)} en total. Autorizados: 0."), "",
             f"Semilla: {SEED}. Versión: `{VERSION}`. [CSV de revisión]({CSV_PATH.name}).", "",
             "| Fuente | Etiqueta original | Desarrollo real / cupo | Evaluación real / cupo |",
             "| --- | --- | ---: | ---: |"]
    for label in sorted(quotas):
        dev, ev = counts[label]
        qdev, qev = quotas[label]
        lines.append(f"| {label[0]} | {label[1]} | {dev} / {qdev} | {ev} / {qev} |")
    for label in sorted(quotas):
        dev, ev = counts[label]
        qdev, qev = quotas[label]
        if (dev, ev) != (qdev, qev):
            lines.append(
                f"\nDéficit en {label[0]} / {label[1]}: desarrollo {qdev - dev}, "
                f"evaluación {qev - ev}. Máximo asignable bajo estas reglas y cupos: {dev + ev} "
                f"de {qdev + qev} fotografías."
            )
    lines += ["", ("Los componentes enlazan preventivamente los grupos exactos, las colas aHash y las 18 relaciones "
              "humanas propuestas; no afirman duplicación. Se excluyen los conectados a test, los afectados por "
              "relaciones iguales o pendientes, conflictos de grupos y componentes multietiqueta. "
              "El algoritmo busca cupos conjuntos exactos por etiqueta sin dividir componentes; si no son posibles, "
              "maximiza el total y después desarrollo. La semilla ordena los componentes."), "",
              ("Los estados son exclusivamente candidatos para revisión: no alteran reservas, decisiones, "
              "puertas B3C ni autorizaciones. Las colas pueden ser incompletas; la separación de componentes "
              "no demuestra independencia de planta o sesión. La evaluación es provisional, no prueba independiente. "
              "La revisión de las seis puertas y autorización específica siguen pendientes; "
              "véase [el informe anterior de bloqueos](seleccion-preliminar-503-90-bloqueada.md), "
              "que registra el estado anterior a esta propuesta de candidatos."), "",
              ("Reproducir desde `ml`: `$env:PYTHONPATH='src'; .\\.venv\\Scripts\\python.exe "
              "scripts/materialize_candidate_plan.py`. No abre fotografías ni recalcula hashes."), ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:6]))


if __name__ == "__main__":
    main()

