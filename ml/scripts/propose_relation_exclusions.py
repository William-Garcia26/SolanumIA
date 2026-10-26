"""Inspect proposed exclusions using existing manifests, without reading images."""

import json
from collections import Counter

from audit_b3c_authorization import ROOT, _original_labels, _records

from solanumia_ml.reservation import proposed_exclusion_groups
from solanumia_ml.splitting import RecordKey, prepare_grouped_records


def main():
    payload = json.loads((ROOT / "reports/relaciones-propuestas-validadas.json").read_text(encoding="utf-8"))
    decisions = payload["decisions"]
    expected = {11: "misma_fotografia", 15: "misma_fotografia",
                16: "misma_fotografia", 17: "misma_fotografia",
                1: "pendiente_de_revision", 2: "pendiente_de_revision",
                3: "pendiente_de_revision", 4: "pendiente_de_revision",
                9: "pendiente_de_revision", 13: "pendiente_de_revision",
                14: "pendiente_de_revision"}
    if payload.get("tipo") != "propuestas_humanas_no_aplicadas" or len(decisions) != 18:
        raise ValueError("Unexpected human proposal export")
    relations = {}
    for number, status in expected.items():
        item = decisions[number - 1]
        if item["decision"] != status:
            raise ValueError("Unexpected relation decision")
        endpoints = tuple(RecordKey(*item[field].split(":", 1)) for field in ("first_id", "second_id"))
        relations[f"{number:02d}"] = endpoints
    records = _records()
    grouped = prepare_grouped_records(records, _original_labels(records))
    excluded = proposed_exclusion_groups(grouped, relations)
    counts = Counter(number for row in grouped for number in excluded.get(row.group_id, ()))
    print("Proposed exclusions only; no group or training approval.")
    for number in sorted(relations):
        print(f"Relation {number}: {counts[number]} records in existing groups")
    print(f"Total distinct records in affected existing groups: {sum(row.group_id in excluded for row in grouped)}")
    print("Further transitive relationships require formal review; no executable selection is produced.")


if __name__ == "__main__":
    main()
