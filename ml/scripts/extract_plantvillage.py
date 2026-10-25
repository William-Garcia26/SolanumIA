"""Validate and safely extract a locally supplied PlantVillage ZIP once."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from solanumia_ml.archives import extract_zip_without_overwrite


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--destination", type=Path, required=True)
    args = parser.parse_args()
    inventory = extract_zip_without_overwrite(args.archive, args.destination)
    print(json.dumps(asdict(inventory), ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
