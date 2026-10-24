from .exceptions import ExperimentalStepPending


def train_experiment() -> None:
    raise ExperimentalStepPending(
        "Training is disabled until data, partitions and protocol are approved."
    )
