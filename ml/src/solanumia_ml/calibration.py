from .exceptions import ExperimentalStepPending


def calibrate_confidence() -> None:
    raise ExperimentalStepPending(
        "Calibration requires approved validation data and outcome policy."
    )
