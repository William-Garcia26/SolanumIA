"""Read-only local visual review queue for B3B near-duplicate candidates."""

from __future__ import annotations

import base64
import csv
import html
import json
import mimetypes
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ALLOWED_DECISIONS = {
    "duplicado_confirmado",
    "fotografias_relacionadas",
    "fotografias_diferentes",
    "pendiente_de_revision",
}
EXPORT_SCHEMA_VERSION = 1


@dataclass(frozen=True, order=True)
class ImageReference:
    source_id: str
    image_path: str
    original_label: str
    sha256: str | None = None
    near_duplicate_hash: str | None = None

    @property
    def stable_id(self) -> str:
        return stable_image_id(self.source_id, self.image_path)


@dataclass(frozen=True)
class AuditCandidate:
    first: ImageReference
    second: ImageReference
    hamming_distance_ahash_8x8: int
    risk: str

    @property
    def candidate_id(self) -> str:
        return stable_candidate_id(self.first, self.second)


def stable_image_id(source_id: str, image_path: str) -> str:
    """Stable identity from B3B's unique (source_id, relative image_path) key."""
    if not source_id or not image_path or Path(image_path).is_absolute():
        raise ValueError("Image identity requires a source and a relative path")
    normalized_path = image_path.replace("\\", "/")
    return f"{source_id}:{normalized_path}"


def stable_candidate_id(first: ImageReference, second: ImageReference) -> str:
    return " || ".join(sorted((first.stable_id, second.stable_id)))


def resolve_image_path(root: Path, image_path: str) -> Path:
    """Resolve only a manifest-relative image path contained by its declared root."""
    if not image_path or Path(image_path).is_absolute():
        raise ValueError("Image path must be non-empty and relative")
    root = root.resolve()
    target = (root / image_path).resolve()
    try:
        target.relative_to(root)
    except ValueError as error:
        raise ValueError("Image path escapes its authorized dataset root") from error
    return target


def load_manifest_references(paths: Iterable[Path]) -> dict[tuple[str, str], ImageReference]:
    references: dict[tuple[str, str], ImageReference] = {}
    for path in paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict) or not isinstance(payload.get("records"), list):
            raise TypeError(f"Invalid inspection manifest: {path}")
        for row in payload["records"]:
            if not isinstance(row, dict):
                raise TypeError(f"Invalid manifest record in: {path}")
            reference = ImageReference(
                source_id=str(row.get("source_id") or ""),
                image_path=str(row.get("image_path") or ""),
                original_label=str(row.get("original_label") or ""),
                sha256=row.get("sha256"),
                near_duplicate_hash=row.get("near_duplicate_hash"),
            )
            stable_image_id(reference.source_id, reference.image_path)
            key = (reference.source_id, reference.image_path)
            if key in references:
                raise ValueError(f"Repeated manifest reference: {reference.stable_id}")
            references[key] = reference
    return references


def load_candidates(
    candidate_paths: Iterable[Path], references: dict[tuple[str, str], ImageReference]
) -> tuple[AuditCandidate, ...]:
    candidates: dict[str, AuditCandidate] = {}
    for path in candidate_paths:
        with path.open(encoding="utf-8", newline="") as source:
            for row in csv.DictReader(source):
                try:
                    first = references[(row["first_source_id"], row["first_image_path"])]
                    second = references[(row["second_source_id"], row["second_image_path"])]
                    distance = int(row["hamming_distance_ahash_8x8"])
                except (KeyError, TypeError, ValueError) as error:
                    raise ValueError(f"Invalid candidate row in {path}") from error
                if distance < 0:
                    raise ValueError(f"Negative aHash distance in {path}")
                candidate = AuditCandidate(first, second, distance, _risk(first, second))
                candidates.setdefault(candidate.candidate_id, candidate)
    return tuple(sorted(candidates.values(), key=_candidate_order))


def select_candidates(candidates: Iterable[AuditCandidate], limit: int) -> tuple[AuditCandidate, ...]:
    if limit < 1:
        raise ValueError("Candidate limit must be at least one")
    return tuple(sorted(candidates, key=_candidate_order)[:limit])


def _risk(first: ImageReference, second: ImageReference) -> str:
    if first.source_id != second.source_id:
        return "entre_fuentes"
    first_partition, second_partition = _published_partition(first.image_path), _published_partition(second.image_path)
    if first_partition and second_partition and first_partition != second_partition:
        return "cruza_particiones_publicadas"
    return "misma_fuente"


def _published_partition(path: str) -> str | None:
    first = path.replace("\\", "/").split("/", 1)[0]
    return first if first in {"train", "test", "val"} else None


def _candidate_order(item: AuditCandidate) -> tuple[int, int, str]:
    risk_rank = {"entre_fuentes": 0, "cruza_particiones_publicadas": 1, "misma_fuente": 2}
    return (item.hamming_distance_ahash_8x8, risk_rank[item.risk], item.candidate_id)


def create_audit_html(candidates: Iterable[AuditCandidate], source_roots: dict[str, Path]) -> str:
    cards = []
    for candidate in candidates:
        first_url = _image_data_uri(
            resolve_image_path(source_roots[candidate.first.source_id], candidate.first.image_path)
        )
        second_url = _image_data_uri(
            resolve_image_path(source_roots[candidate.second.source_id], candidate.second.image_path)
        )
        cards.append(_card(candidate, first_url, second_url))
    data = json.dumps({"schema_version": EXPORT_SCHEMA_VERSION, "candidate_ids": [c.candidate_id for c in candidates]}, ensure_ascii=False).replace("</", "<\\/")
    return """<!doctype html><html lang=\"es\"><meta charset=\"utf-8\"><title>SolanumIA — auditoría visual B3B</title>
<style>body{font:16px system-ui;margin:2rem;background:#f7f8f6;color:#182019}header{position:sticky;top:0;background:#f7f8f6;padding:.5rem 0;border-bottom:1px solid #bbb}button,select{font:inherit;padding:.35rem}.card{background:white;border:1px solid #c8d0c6;border-radius:8px;margin:1rem 0;padding:1rem}.pair{display:grid;grid-template-columns:1fr 1fr;gap:1rem}.photo{max-width:100%;max-height:500px;display:block;margin:auto;background:#eee}.meta{overflow-wrap:anywhere;font-size:.86rem}.warning{color:#7a2600}@media(max-width:700px){.pair{grid-template-columns:1fr}}</style>
<header><strong>Auditoría visual B3B</strong> — candidatos, no duplicados confirmados. <button id=\"download\">Descargar decisiones JSON</button></header>
<p>La distancia aHash y el riesgo provienen exclusivamente de B3B. Seleccione una decisión humana para cada par; la descarga no guarda nada en el repositorio.</p>
<main>""" + "\n".join(cards) + "</main><script>const audit=" + data + ";document.querySelector('#download').onclick=()=>{const decisions=[...document.querySelectorAll('.card')].map(card=>({candidate_id:card.dataset.id,first_id:card.dataset.first,second_id:card.dataset.second,decision:card.querySelector('select').value}));const blob=new Blob([JSON.stringify({schema_version:audit.schema_version,decisions},null,2)+'\\n'],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='solanumia-visual-audit-decisions.json';a.click();URL.revokeObjectURL(a.href)};</script></html>"


def _image_data_uri(path: Path) -> str:
    """Embed only selected local photos, avoiding browser file-origin restrictions."""
    mime_type, _ = mimetypes.guess_type(path.name)
    if mime_type not in {"image/jpeg", "image/png", "image/bmp", "image/gif", "image/webp"}:
        raise ValueError(f"Unsupported image type for local audit: {path.name}")
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime_type};base64,{encoded}"


def _card(candidate: AuditCandidate, first_url: str, second_url: str) -> str:
    def side(item: ImageReference, url: str) -> str:
        return f'<section><img class="photo" src="{html.escape(url, quote=True)}" alt="{html.escape(item.stable_id, quote=True)}"><p class="meta"><b>Fuente:</b> {html.escape(item.source_id)}<br><b>Etiqueta original:</b> {html.escape(item.original_label)}<br><b>ID:</b> {html.escape(item.stable_id)}<br><b>SHA-256:</b> {html.escape(item.sha256 or "no disponible")}<br><b>aHash:</b> {html.escape(item.near_duplicate_hash or "no disponible")}</p></section>'
    labels = "".join(f'<option value="{value}">{label}</option>' for value, label in (("pendiente_de_revision", "Pendiente de revisión"), ("duplicado_confirmado", "Duplicado confirmado"), ("fotografias_relacionadas", "Fotografías relacionadas"), ("fotografias_diferentes", "Fotografías diferentes")))
    return f'<article class="card" data-id="{html.escape(candidate.candidate_id, quote=True)}" data-first="{html.escape(candidate.first.stable_id, quote=True)}" data-second="{html.escape(candidate.second.stable_id, quote=True)}"><p><b>Distancia aHash 8×8:</b> {candidate.hamming_distance_ahash_8x8} · <b>Riesgo:</b> <span class="warning">{html.escape(candidate.risk)}</span> · <b>Fuentes:</b> {"distintas" if candidate.first.source_id != candidate.second.source_id else "misma"}</p><label>Decisión humana: <select>{labels}</select></label><div class="pair">{side(candidate.first, first_url)}{side(candidate.second, second_url)}</div></article>'


def validate_decision_export(payload: Any, candidates: Iterable[AuditCandidate]) -> tuple[dict[str, str], ...]:
    if not isinstance(payload, dict) or payload.get("schema_version") != EXPORT_SCHEMA_VERSION or not isinstance(payload.get("decisions"), list):
        raise ValueError("Invalid decision export schema")
    known = {item.candidate_id: item for item in candidates}
    decisions: list[dict[str, str]] = []
    seen: set[str] = set()
    for row in payload["decisions"]:
        if not isinstance(row, dict):
            raise TypeError("Decision must be an object")
        candidate_id, first_id, second_id, decision = (row.get(key) for key in ("candidate_id", "first_id", "second_id", "decision"))
        if not all(isinstance(value, str) for value in (candidate_id, first_id, second_id, decision)):
            raise ValueError("Decision fields must be strings")
        candidate = known.get(candidate_id)
        if candidate is None or candidate.first.stable_id != first_id or candidate.second.stable_id != second_id:
            raise ValueError("Decision references an unknown or mismatched candidate")
        if decision not in ALLOWED_DECISIONS:
            raise ValueError("Decision is not allowed")
        if candidate_id in seen:
            raise ValueError("Candidate has more than one decision")
        seen.add(candidate_id)
        decisions.append({"candidate_id": candidate_id, "first_id": first_id, "second_id": second_id, "decision": decision})
    return tuple(decisions)
