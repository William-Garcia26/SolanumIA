from .exceptions import ExperimentalStepPending


def export_model_artifact() -> None:
    raise ExperimentalStepPending(
        "Export requires an evaluated model and documented artifact metadata."
    )
