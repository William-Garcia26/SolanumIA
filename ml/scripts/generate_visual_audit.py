"""Generate a small self-contained local HTML visual review queue; never edits images."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from solanumia_ml.visual_audit import (
    create_audit_html,
    load_candidates,
    load_manifest_references,
    resolve_image_path,
    select_candidates,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, action="append", required=True)
    parser.add_argument("--candidates", type=Path, action="append", required=True)
    parser.add_argument("--source-root", action="append", required=True, metavar="SOURCE_ID=PATH")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=50)
    args = parser.parse_args()
    roots = {}
    for value in args.source_root:
        source_id, separator, location = value.partition("=")
        if not separator or not source_id or not location:
            raise ValueError("--source-root must be SOURCE_ID=PATH")
        roots[source_id] = Path(location)
    references = load_manifest_references(args.manifest)
    selected = select_candidates(load_candidates(args.candidates, references), args.limit)
    missing = {ref.source_id for item in selected for ref in (item.first, item.second)} - roots.keys()
    if missing:
        raise ValueError(f"Missing authorized root(s): {sorted(missing)}")
    for item in selected:
        for reference in (item.first, item.second):
            path = resolve_image_path(roots[reference.source_id], reference.image_path)
            if not path.is_file():
                raise FileNotFoundError(
                    f"Image from manifest is unavailable: {reference.stable_id}"
                )
    args.output.write_text(create_audit_html(selected, roots), encoding="utf-8")
    print(f"Wrote {len(selected)} candidates to {args.output}")


if __name__ == "__main__":
    main()
