"""Metadata contracts for a future detector dataset; no data is collected here."""

from dataclasses import dataclass
from enum import StrEnum


class ExampleLabel(StrEnum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    INCONCLUSIVE = "inconclusive"


class DatasetPartition(StrEnum):
    DEVELOPMENT = "development"
    EVALUATION = "evaluation"


@dataclass(frozen=True)
class DetectorExample:
    source: str
    label: ExampleLabel
    partition: DatasetPartition
    usage_rights: str
    restrictions: str
    group_or_session: str | None = None

    def __post_init__(self) -> None:
        if not all(
            value.strip()
            for value in (self.source, self.usage_rights, self.restrictions)
        ):
            raise ValueError("Source, usage rights and restrictions must be documented")
        if not isinstance(self.label, ExampleLabel) or not isinstance(
            self.partition, DatasetPartition
        ):
            raise TypeError("A defined label and partition are required")
        if self.group_or_session is not None and not self.group_or_session.strip():
            raise ValueError("Group or session cannot be blank")


def validate_partition_groups(examples: list[DetectorExample]) -> None:
    """Prevent known groups or sessions from crossing development/evaluation."""
    partitions: dict[str, DatasetPartition] = {}
    for example in examples:
        group = example.group_or_session
        if group is not None:
            if group in partitions and partitions[group] != example.partition:
                raise ValueError("A group or session cannot cross partitions")
            partitions[group] = example.partition
