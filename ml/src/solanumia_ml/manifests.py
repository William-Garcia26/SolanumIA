from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
import json


@dataclass(frozen=True)
class ManifestRecord:
    image_path: str
    source_dataset: str
    original_label: str
    group_id: str | None = None


def write_manifest(records: list[ManifestRecord], destination: Path) -> None:
    """Persist supplied provenance records; callers own class discovery and validation."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload: list[dict[str, Any]] = [asdict(record) for record in records]
    destination.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
