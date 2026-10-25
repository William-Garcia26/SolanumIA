"""Produce a read-only B3C test protection report; never writes a split."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from audit_b3c_authorization import (
    CANDIDATES,
    MANIFESTS,
    RATIOS,
    ROOT,
    SEED,
    _original_labels,
    _records,
)

from solanumia_ml.splitting import (
    prepare_grouped_records,
    simulate_group_split,
    validate_split_assignments,
)
from solanumia_ml.test_protection import (
    find_test_crossings,
    prioritize_test_crossings,
    propose_limited_quarantine,
)
from solanumia_ml.visual_audit import (
    create_audit_html,
    load_candidates,
    load_manifest_references,
)

DEFAULT_OUTPUT = ROOT / "reports/b3c_test_protection.md"


def evaluate(*, queue_limit: int = 25) -> dict[str, object]:
    if queue_limit < 1:
        raise ValueError("Queue limit must be positive")
    records = _records()
    prepared = prepare_grouped_records(records, _original_labels(records))
    simulation = simulate_group_split(prepared, ratios=RATIOS, seed=SEED)
    validate_split_assignments(simulation.assignments)
    candidates = load_candidates(CANDIDATES, load_manifest_references(MANIFESTS))
    crossings = find_test_crossings(candidates, simulation.assignments)
    if len(crossings) != 6530:
        raise RuntimeError(f"Expected 6,530 existing test crossings, found {len(crossings):,}")
    queue = prioritize_test_crossings(crossings, queue_limit)
    quarantine = propose_limited_quarantine(crossings, simulation.assignments, max_records=queue_limit)
    unique_affected = {key for item in crossings for key in (
        (item.candidate.first.source_id, item.candidate.first.image_path),
        (item.candidate.second.source_id, item.candidate.second.image_path),
    )}
    affected_by_source = Counter(source for source, _ in unique_affected)
    affected_by_label = Counter(
        reference.original_label for item in crossings for reference in (item.candidate.first, item.candidate.second)
    )
    return {"records": len(records), "candidates": len(candidates), "crossings": crossings,
            "queue": queue, "quarantine": quarantine, "unique_affected": len(unique_affected),
            "affected_by_source": affected_by_source, "affected_by_label": affected_by_label}


def _markdown(result: dict[str, object]) -> str:
    quarantine = result["quarantine"]
    rows = ["# B3C — Protección del conjunto de prueba", "",
        "**Estado: NO_AUTORIZADO.** Análisis en memoria de manifiestos y candidatos existentes; no recalcula hashes/similitudes, no modifica fotos, no escribe particiones y no habilita entrenamiento.", "",
        "## 1. Reproducción", "",
        f"La simulación exploratoria 70/15/15 con semilla `20261024` reconstruye **{len(result['crossings']):,}** candidatos que cruzan prueba/no-prueba, igual que la auditoría B3C-5. Son pares candidatos, no imágenes únicas ni duplicados confirmados.",
        f"Los extremos de esos pares comprenden **{result['unique_affected']:,} fotografías únicas**. Por fuente: " + ", ".join(f"`{key}`={value:,}" for key, value in sorted(result['affected_by_source'].items())) + ".", "",
        "## 2. Cola humana prioritaria", "",
        "La cola contiene 25 pares y ordena, de forma determinista: menor distancia aHash, etiquetas originales contradictorias, más conexiones, cruce entre fuentes y menor soporte de etiqueta. No asigna decisiones humanas.", "",
        "| # | distancia | etiquetas contradictorias | conexiones | fuentes | candidato |", "| ---: | ---: | --- | ---: | --- | --- |"]
    for index, item in enumerate(result["queue"], 1):
        rows.append(f"| {index} | {item.candidate.hamming_distance_ahash_8x8} | {'sí' if item.contradictory_labels else 'no'} | {item.connection_count} | {'distintas' if item.candidate.first.source_id != item.candidate.second.source_id else 'misma'} | `{item.candidate.candidate_id}` |")
    rows += ["", "## 3. Alternativas", "", "| Alternativa | Pares cruzados pendientes | Fotos únicas afectadas | Limitación |", "| --- | ---: | ---: | --- |",
        f"| A. Simulación original | {len(result['crossings']):,} | {result['unique_affected']:,} | Riesgo sin resolver. |",
        f"| B. Revisar 25 pares | {len(result['crossings']):,} mientras no existan decisiones humanas | {result['unique_affected']:,} | Revisar 25 no resuelve los {len(result['crossings']):,} candidatos. |",
        f"| C. Cuarentena simulada limitada | {quarantine.crossing_pairs_remaining:,} | {len(quarantine.record_keys):,} registros propuestos | Sólo aparta grupos confirmados completos y no se aplica. |", "",
        "La alternativa C propuesta elimina " + f"{quarantine.crossing_pairs_removed:,} pares de la comparación por retirar el extremo de prueba de hasta 25 registros; no es recomendación de exclusión masiva.", "",
        "## 4. Impacto por clase y fuente", "", "Los pares (con repetición por conexión, no fotos únicas) más afectados por etiqueta original: " + ", ".join(f"`{key}`={value:,}" for key, value in result["affected_by_label"].most_common(10)) + ".", "",
        "Cuarentena simulada por `(fuente, etiqueta)`: " + (", ".join(f"`{source}:{label}`={count}" for source, label, count in quarantine.counts_by_label_source) or "ninguna") + ".", "",
        "Advertencias de representación: " + ("; ".join(quarantine.representation_warnings) or "ninguna con el umbral conservador de 3 registros") + ".", "",
        "## 5. Riesgo residual y siguiente paso", "", "Quedan candidatos pendientes, no hay identificadores fiables de planta/sesión y aHash no prueba identidad. Generar el HTML B3C-2 sólo con raíces reales declaradas por el operador; no se versionan HTML ni fotos. Revisar y registrar decisiones para la cola, o aprobar una cuarentena documentada, antes de repetir únicamente esta simulación. **No se debe generar una partición real.**", ""]
    return "\n".join(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--queue-limit", type=int, default=25)
    parser.add_argument("--html-output", type=Path)
    parser.add_argument("--source-root", action="append", default=[], metavar="SOURCE_ID=PATH")
    args = parser.parse_args()
    result = evaluate(queue_limit=args.queue_limit)
    args.output.write_text(_markdown(result), encoding="utf-8")
    if args.html_output:
        roots = {}
        for value in args.source_root:
            source_id, separator, location = value.partition("=")
            if not separator or not source_id or not location:
                raise ValueError("--source-root must be SOURCE_ID=PATH")
            roots[source_id] = Path(location)
        selected = [item.candidate for item in result["queue"]]
        args.html_output.write_text(create_audit_html(selected, roots), encoding="utf-8")


if __name__ == "__main__":
    main()
