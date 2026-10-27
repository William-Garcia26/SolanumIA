"""Print a non-authorizing reduced proposal from the existing candidate CSV."""
import argparse
import csv
from collections import Counter
from pathlib import Path

from materialize_candidate_plan import CSV_PATH, inputs

from solanumia_ml.reduced_candidates import reduce_candidates


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, help="Write a new NO_AUTORIZADO candidate CSV")
    args = parser.parse_args()
    records, edges, excluded, relations, _ = inputs()
    with CSV_PATH.open(encoding="utf-8", newline="") as stream:
        rows = tuple(csv.DictReader(stream))
    reduced = reduce_candidates(rows, records, edges, relations, excluded)
    counts = Counter((r["source_id"], r["original_label"], r["proposed_partition"]) for r in reduced)
    labels = sorted({(r.key.source_id, r.original_label) for r in records})
    for source, label in labels:
        print(f"{source} / {label}: desarrollo={counts[source, label, 'desarrollo']}, "
              f"evaluacion={counts[source, label, 'evaluacion_provisional']}")
    if any(not counts[source, label, partition] for source, label in labels
           for partition in ("desarrollo", "evaluacion_provisional")):
        raise ValueError("Insufficient coverage")
    if args.output:
        with args.output.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(reduced)
    print(f"NO_AUTORIZADO: {len(reduced)} fotos; excluidas {len(rows) - len(reduced)}")


if __name__ == "__main__":
    main()
