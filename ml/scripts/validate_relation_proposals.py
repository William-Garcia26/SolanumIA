"""Validate the 18 non-authorizing human proposals against the review sheet."""

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "reports/decisiones-pendientes-desarrollo.md"
ALLOWED = {"misma_fotografia", "fotografias_diferentes", "pendiente_de_revision"}


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Clave JSON duplicada: {key}")
        result[key] = value
    return result


def validate(raw, report):
    payload = json.loads(raw, object_pairs_hook=_unique_object, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
    if not isinstance(payload, dict) or set(payload) != {"schema_version", "tipo", "decisions"}:
        raise ValueError("Estructura ra?z inv?lida")
    if type(payload["schema_version"]) is not int or payload["schema_version"] != 1 or payload["tipo"] != "propuestas_humanas_no_aplicadas":
        raise ValueError("Versi?n o tipo inv?lido")
    section = report.split("## Relaciones pendientes", 1)[1].split("## Decisiones de grupo", 1)[0]
    ids = re.findall(r"^\| `([^`]+ \|\| [^`]+)` \|", section, re.MULTILINE)
    if len(ids) != 18 or len(set(ids)) != 18:
        raise ValueError("Hoja de referencia inv?lida")
    decisions = payload["decisions"]
    if not isinstance(decisions, list) or len(decisions) != 18:
        raise ValueError("Se requieren 18 relaciones")
    seen = set()
    for item in decisions:
        if not isinstance(item, dict) or set(item) != {"candidate_id", "first_id", "second_id", "decision", "fecha", "observaciones"}:
            raise ValueError("Campos inv?lidos")
        if not all(isinstance(v, str) for v in item.values()):
            raise ValueError("Tipo de campo inv?lido")
        cid = item["candidate_id"]
        if cid in seen or cid not in ids or cid != item["first_id"] + " || " + item["second_id"]:
            raise ValueError("Identificadores duplicados o inconsistentes")
        seen.add(cid)
        if item["decision"] not in ALLOWED or item["fecha"] != "" or item["observaciones"] != "":
            raise ValueError("Decisi?n o campos vac?os inv?lidos")
    if seen != set(ids) or Counter(x["decision"] for x in decisions) != {"misma_fotografia": 4, "fotografias_diferentes": 7, "pendiente_de_revision": 7}:
        raise ValueError("Candidatos o recuentos inv?lidos")
    return payload


def main():
    payload = validate(Path(sys.argv[1]).read_text(encoding="utf-8"), REPORT.read_text(encoding="utf-8"))
    print(dict(Counter(item["decision"] for item in payload["decisions"])))


if __name__ == "__main__":
    main()

