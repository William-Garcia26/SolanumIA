from collections.abc import Iterable

from .exceptions import ExperimentalStepPending


def plan_group_split(group_ids: Iterable[str]) -> None:
    """Reserved for an approved leakage-aware split strategy.

    Group definitions, split ratios and class constraints must come from the inspected
    data and protocol; guessing them would invalidate the experiment.
    """
    del group_ids
    raise ExperimentalStepPending(
        "Group partitioning awaits approved dataset inventory and protocol rules."
    )
