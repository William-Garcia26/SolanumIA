from .exceptions import ExperimentalStepPending


def train_experiment(*_args: object, **_kwargs: object) -> None:
    """Refuse execution until a separate, approved official protocol exists."""
    raise ExperimentalStepPending(
        "Training is disabled until data, partitions and protocol are approved."
    )
