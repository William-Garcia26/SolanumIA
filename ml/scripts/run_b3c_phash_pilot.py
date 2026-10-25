"""Run a bounded, read-only B3C pHash pilot over existing candidates."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from solanumia_ml.phash_pilot import hamming_distance, perceptual_hash
from solanumia_ml.visual_audit import (
    AuditCandidate,
    load_candidates,
    load_manifest_references,
    resolve_image_path,
    validate_decision_export,
)

MAX_PAIRS = 50


def select_pilot_candidates(
    candidates: tuple[AuditCandidate, ...], decisions: tuple[dict[str, str], ...]
) -> tuple[AuditCandidate, ...]:
    """Keep every reviewed pair, then fill a capped sample across aHash distances."""
    by_id = {candidate.candidate_id: candidate for candidate in candidates}
    reviewed = [by_id[row["candidate_id"]] for row in decisions]
    if len(reviewed) > MAX_PAIRS:
        raise ValueError("The decision export exceeds the B3C pilot cap")
    remaining = [candidate for candidate in candidates if candidate.candidate_id not in {item.candidate_id for item in reviewed}]
    buckets: dict[int, list[AuditCandidate]] = defaultdict(list)
    for candidate in remaining:
        buckets[candidate.hamming_distance_ahash_8x8].append(candidate)
    selected = list(reviewed)
    while len(selected) < MAX_PAIRS and any(buckets.values()):
        progressed = False
        for distance in sorted(buckets):
            if buckets[distance] and len(selected) < MAX_PAIRS:
                selected.append(buckets[distance].pop(0))
                progressed = True
        if not progressed:
            break
    return tuple(selected)


def _source_roots(values: list[str]) -> dict[str, Path]:
    roots: dict[str, Path] = {}
    for value in values:
        source_id, separator, location = value.partition("=")
        if not separator or not source_id or not location:
            raise ValueError("--source-root must be SOURCE_ID=PATH")
        roots[source_id] = Path(location)
    return roots


def _decision_summary(rows: list[tuple[AuditCandidate, int]], decisions: dict[str, str]) -> list[str]:
    grouped: dict[str, list[tuple[AuditCandidate, int]]] = defaultdict(list)
    for candidate, distance in rows:
        if candidate.candidate_id in decisions:
            grouped[decisions[candidate.candidate_id]].append((candidate, distance))
    lines = ["| Decisión humana | Pares | aHash: mín–máx | pHash: mín–máx |", "| --- | ---: | ---: | ---: |"]
    for decision in ("duplicado_confirmado", "fotografias_relacionadas", "fotografias_diferentes", "pendiente_de_revision"):
        values = grouped[decision]
        if values:
            ahash = [item.hamming_distance_ahash_8x8 for item, _ in values]
            phash = [distance for _, distance in values]
            lines.append(f"| {decision} | {len(values)} | {min(ahash)}–{max(ahash)} | {min(phash)}–{max(phash)} |")
        else:
            lines.append(f"| {decision} | 0 | — | — |")
    return lines


def write_report(
    output: Path,
    pairs: tuple[AuditCandidate, ...],
    phashes: dict[str, int],
    decisions: tuple[dict[str, str], ...],
) -> None:
    decision_by_candidate = {row["candidate_id"]: row["decision"] for row in decisions}
    distances = [
        (candidate, hamming_distance(phashes[candidate.first.stable_id], phashes[candidate.second.stable_id]))
        for candidate in pairs
    ]
    decision_counts = Counter(row["decision"] for row in decisions)
    unique_reviewed = {identifier for row in decisions for identifier in (row["first_id"], row["second_id"])}
    confirmed = decision_counts["duplicado_confirmado"] + decision_counts["fotografias_relacionadas"]
    different = [distance for candidate, distance in distances if decision_by_candidate.get(candidate.candidate_id) == "fotografias_diferentes"]
    lines = [
        "# B3C — Piloto controlado de pHash",
        "",
        "## Alcance",
        "",
        f"Se evaluaron **{len(pairs)} pares** candidatos ya existentes y **{len(phashes)} fotografías únicas**. La selección conserva las {len(decisions)} decisiones humanas validadas y completa de forma determinista, en rondas por distancia aHash, hasta el máximo de 50 pares. Las referencias originales (`source_id:image_path`) se mantienen en memoria para resolver cada imagen; este informe no expone rutas locales personales ni fotografías.",
        "",
        f"La exportación humana tiene **{decision_counts['pendiente_de_revision']} pendientes**, cubre **{len(unique_reviewed)} fotografías diferentes** y contiene **{confirmed} relaciones confirmadas** (`duplicado_confirmado` o `fotografias_relacionadas`). Las decisiones pendientes se incluyen sólo como pares sin etiqueta verificada.",
        "",
        "## Método reproducible",
        "",
        "pHash experimental implementado localmente con Pillow ya instalado: corrección EXIF, conversión a escala de grises `L`, redimensionado Lanczos a 32×32, DCT-II ortonormal explícita, bloque superior izquierdo 8×8 (64 coeficientes, incluido DC), mediana de esos coeficientes y un bit por coeficiente estrictamente mayor que la mediana. La distancia pHash es Hamming sobre 64 bits. Sólo se abrieron las fotografías únicas de la muestra; no se recalculó aHash ni se recorrió el conjunto completo.",
        "",
        "## Comparación",
        "",
        f"Las {len(distances)} distancias aHash existentes se compararon con {len(distances)} distancias pHash. aHash en la muestra: {min(item.hamming_distance_ahash_8x8 for item, _ in distances)}–{max(item.hamming_distance_ahash_8x8 for item, _ in distances)}; pHash: {min(distance for _, distance in distances)}–{max(distance for _, distance in distances)}.",
        "",
        "## Resultados por decisión humana",
        "",
        *_decision_summary(distances, decision_by_candidate),
        "",
        "Los pares confirmados como `fotografias_diferentes` tienen distancias pHash " + (f"{min(different)}–{max(different)}" if different else "no disponibles") + ". Esto es evidencia descriptiva de sólo dos pares negativos; no hay relaciones positivas confirmadas para medir separación entre clases.",
        "",
        "## Limitaciones y recomendación",
        "",
        "La muestra es pequeña, no aleatoria y está sesgada hacia candidatos aHash. Con dos decisiones verificadas, ambas negativas, no se puede estimar precisión, recuperación, umbrales ni superioridad frente a aHash. No se establecen umbrales ni se generan grupos o particiones.",
        "",
        "Recomendación: **ampliar sólo tras obtener una revisión humana balanceada con relaciones positivas y negativas confirmadas**, manteniendo una muestra acotada y predefinida. Por ahora pHash no debe sustituir aHash ni habilitar decisiones automáticas.",
        "",
    ]
    output.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decisions", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, action="append", required=True)
    parser.add_argument("--candidates", type=Path, action="append", required=True)
    parser.add_argument("--source-root", action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    candidates = load_candidates(args.candidates, load_manifest_references(args.manifest))
    decisions = validate_decision_export(json.loads(args.decisions.read_text(encoding="utf-8")), candidates)
    pairs = select_pilot_candidates(candidates, decisions)
    roots = _source_roots(args.source_root)
    phashes: dict[str, int] = {}
    for candidate in pairs:
        for reference in (candidate.first, candidate.second):
            if reference.stable_id not in phashes:
                phashes[reference.stable_id] = perceptual_hash(resolve_image_path(roots[reference.source_id], reference.image_path))
    write_report(args.output, pairs, phashes, decisions)
    print(f"Pairs: {len(pairs)}; unique images: {len(phashes)}; output: {args.output}")


if __name__ == "__main__":
    main()
