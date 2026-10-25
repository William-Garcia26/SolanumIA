"""Emit a reproducible, in-memory B3C readiness evaluation as JSON.

This tool reads only B3B manifests and their versioned metadata.  It never
opens source images, recomputes hashes, or writes a split manifest.
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from solanumia_ml.splitting import (
    RecordKey,
    audit_grouping_risk,
    load_inspection_manifest_records,
    prepare_grouped_records,
    simulate_group_split,
    validate_split_assignments,
)

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261024
MANIFESTS = (
    ROOT / "data/manifests/plantvillage_tomato_inspection.json",
    ROOT / "data/manifests/tomato_village_inspection.json",
)
CATALOG = ROOT / "reports/b3b_tomato_canonical_catalog.csv"
SUMMARY = ROOT / "reports/b3b_inspection_summary.json"
SCENARIOS = {
    "70_15_15": {"train": 0.70, "validation": 0.15, "test": 0.15},
    "80_10_10": {"train": 0.80, "validation": 0.10, "test": 0.10},
}


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def exact_groups_by_original(records):
    members = defaultdict(list)
    for row in records:
        if row.sha256:
            members[row.sha256].append(row)
    result = Counter()
    conflicts = []
    for sha256, group in members.items():
        if len(group) <= 1:
            continue
        keys = {(row.source_id, row.original_label) for row in group}
        if len(keys) == 1:
            result[next(iter(keys))] += 1
        else:
            conflicts.append({"sha256": sha256, "labels": sorted(keys)})
    return result, conflicts


def run(records, labels):
    prepared = prepare_grouped_records(records, labels)
    audit = audit_grouping_risk(records, prepared)
    groups_by_original = defaultdict(set)
    for row in prepared:
        groups_by_original[(row.key.source_id, row.original_label)].add(row.group_id)
    simulations = {}
    for name, ratios in SCENARIOS.items():
        first = simulate_group_split(prepared, ratios=ratios, seed=SEED)
        second = simulate_group_split(prepared, ratios=ratios, seed=SEED)
        validate_split_assignments(first.assignments)
        if first != second:
            raise RuntimeError(f"Simulation {name} is not reproducible")
        original_counts = Counter(
            (item.split, item.record.key.source_id, item.record.original_label)
            for item in first.assignments
        )
        split_totals = Counter(item.split for item in first.assignments)
        source_totals = Counter(
            (item.split, item.record.key.source_id) for item in first.assignments
        )
        simulations[name] = {
            "assignment_count": len(first.assignments),
            "split_totals": dict(sorted(split_totals.items())),
            "split_totals_by_source": [
                [split, source, count]
                for (split, source), count in sorted(source_totals.items())
            ],
            "split_totals_by_original_label_source": [
                [source, label, *[original_counts[split, source, label] for split in ratios]]
                for source, label in sorted(groups_by_original)
            ],
            "conflicting_group_count": len(first.conflicting_group_ids),
            "warnings": [warning.__dict__ for warning in first.warnings],
        }
    return {
        "group_count": len({row.group_id for row in prepared}),
        "groups_by_original_label_source": [
            [source, label, len(groups)]
            for (source, label), groups in sorted(groups_by_original.items())
        ],
        "risk_audit": audit.__dict__,
        "simulations": simulations,
    }


def main() -> None:
    records = tuple(row for path in MANIFESTS for row in load_inspection_manifest_records(path))
    catalog = list(csv.DictReader(CATALOG.open(encoding="utf-8", newline="")))
    proposed = {
        (row["source_id"], row["original_label"]): row["canonical_label_proposal"]
        for row in catalog
    }
    original_only = {
        key: f"original:{key[0]}:{key[1]}" for key in proposed
    }
    exact_by_original, exact_conflicts = exact_groups_by_original(records)
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    payload = {
        "seed": SEED,
        "manifest_files": {str(path.relative_to(ROOT)): file_sha256(path) for path in MANIFESTS},
        "record_count": len(records),
        "unique_record_key_count": len({RecordKey(row.source_id, row.image_path) for row in records}),
        "records_by_source": dict(sorted(Counter(row.source_id for row in records).items())),
        "exact_duplicate_groups_by_original_label_source": [
            [source, label, count]
            for (source, label), count in sorted(exact_by_original.items())
        ],
        "exact_duplicate_label_conflicts": exact_conflicts,
        "pending_candidate_counts_from_b3b_summary": {
            "plantvillage_internal": summary["plantvillage"]["near_duplicate_candidate_count"],
            "tomato_village_internal": summary["tomato_village"]["near_duplicate_candidate_count"],
            "cross_source": summary["cross_source"]["near_duplicate_candidate_count"],
        },
        "original_label_analysis": run(records, original_only),
        "proposed_canonical_analysis_PROVISIONAL": run(records, proposed),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
