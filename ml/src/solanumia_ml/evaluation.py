from .exceptions import ExperimentalStepPending


def evaluate_experiment() -> None:
    raise ExperimentalStepPending(
        "Evaluation requires a trained, versioned artifact and held-out real data."
    )
