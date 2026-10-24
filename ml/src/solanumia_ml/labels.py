"""Deferred canonical-label mapping; no taxonomy is asserted before inspection."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CanonicalLabelMapping:
    """One reviewed mapping from a source-specific original label to a canonical ID."""

    source_id: str
    original_label: str
    canonical_label: str


def validate_label_mappings(mappings: list[CanonicalLabelMapping]) -> None:
    """Reject ambiguous source-label mappings while allowing shared canonical labels."""
    seen: set[tuple[str, str]] = set()
    for mapping in mappings:
        key = (mapping.source_id, mapping.original_label)
        if (
            not mapping.source_id
            or not mapping.original_label
            or not mapping.canonical_label
        ):
            raise ValueError(
                "Source ID, original label, and canonical label are required"
            )
        if key in seen:
            raise ValueError(f"Duplicate mapping for source label: {key}")
        seen.add(key)


def sources_for_canonical_label(
    mappings: list[CanonicalLabelMapping], canonical_label: str
) -> tuple[str, ...]:
    """Expose shared classes by source without merging or replacing provenance."""
    validate_label_mappings(mappings)
    return tuple(
        sorted(
            {
                item.source_id
                for item in mappings
                if item.canonical_label == canonical_label
            }
        )
    )
