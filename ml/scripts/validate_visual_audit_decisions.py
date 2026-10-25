"""Validate a browser-exported B3B visual-audit decision file; does not alter manifests or images."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from solanumia_ml.visual_audit import (
    load_candidates,
    load_manifest_references,
    validate_decision_export,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decisions", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, action="append", required=True)
    parser.add_argument("--candidates", type=Path, action="append", required=True)
    args = parser.parse_args()
    validated = validate_decision_export(json.loads(args.decisions.read_text(encoding="utf-8")), load_candidates(args.candidates, load_manifest_references(args.manifest)))
    print(f"Valid decisions: {len(validated)}")
if __name__ == "__main__": main()
