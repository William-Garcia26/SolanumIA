"""Bounded, optional local telemetry; never includes paths or image data."""
import json
import os
import tempfile
import time
import urllib.error
import urllib.request
import warnings
from datetime import UTC, datetime
from pathlib import Path
from typing import ClassVar


class NullTrainingObserver:
    """No-op observer for training runs without configured telemetry."""

    def __init__(self, epochs, batches, interval=2.0, source="academic"):
        if source not in ("academic", "synthetic"):
            raise ValueError("Unknown training source")

    def __enter__(self):
        return self

    def __exit__(self, kind, value, traceback):
        return False

    def batch(self, epoch, batch, loss, accuracy):
        return None

    def epoch(self, metrics):
        return None

    def activations(self, values, epoch, batch, seconds):
        return None

    def checkpoint(self, name, completed_epoch, *, validated=True):
        return None


class TrainingObserver:
    # Windows may briefly deny replacement while a watcher (for example Vite or
    # endpoint protection) has the destination open. These bounds prevent an
    # unavailable channel from stalling TensorFlow indefinitely.
    _REPLACE_ATTEMPTS: ClassVar[int] = 20
    _REPLACE_DELAY_SECONDS: ClassVar[float] = 0.1
    _TRANSIENT_WINDOWS_ERRORS: ClassVar[frozenset[int]] = frozenset({5, 32, 33})

    def __init__(self, path, epochs, batches, interval=2.0, source="academic", *, history=None,
                 resumed_from_epoch=0, checkpoint=None):
        if source not in ("academic", "synthetic"):
            raise ValueError("Unknown training source")
        self.path = Path(path)
        self.interval = interval
        self.started = time.monotonic()
        self.last_write = 0.0
        self.data = {"version": 1, "source": source, "state": "prepared", "epoch": 0, "epochs": epochs,
                     "batch": 0, "batches": batches, "loss": None, "accuracy": None,
                     "elapsed_seconds": 0, "history": list(history or []), "activations": None,
                     "resumed_from_epoch": resumed_from_epoch, "checkpoint": checkpoint,
                     "learning_rate": None}

    def __enter__(self):
        self.write()
        return self

    def __exit__(self, kind, value, traceback):
        self.data["state"] = "finished" if kind is None else "interrupted"
        self.write()
        return False

    def batch(self, epoch, batch, loss, accuracy):
        self.data.update(state="active", epoch=epoch, batch=batch, loss=loss, accuracy=accuracy)
        if time.monotonic() - self.last_write >= self.interval:
            self.write()

    def epoch(self, metrics):
        entry = {"epoch": metrics["epoch"], "loss": metrics["loss"],
                 "accuracy": metrics["training_accuracy"]}
        # Only aggregate measurements are published: never image bytes, paths, or weights.
        for key in ("validation_loss", "validation_accuracy", "validation_macro_f1", "validation_balanced_accuracy"):
            if key in metrics:
                entry[key] = metrics[key]
        if "learning_rate" in metrics:
            self.data["learning_rate"] = metrics["learning_rate"]
        self.data["history"].append(entry)
        validation = {key: entry[key] for key in entry if key.startswith("validation_")}
        if validation:
            self.data["validation"] = validation
        self.write()

    def checkpoint(self, name, completed_epoch, *, validated=True):
        """Publish only a logical checkpoint name, never a local path or model bytes."""
        self.data["checkpoint"] = {"name": name, "completed_epoch": completed_epoch, "validated": validated}
        self.write()

    def activations(self, values, epoch, batch, seconds):
        self.data["activations"] = values
        self.data["activation_sample"] = {"epoch": epoch, "batch": batch, "seconds": seconds, "images": 1}

    def write(self):
        self.data["elapsed_seconds"] = time.monotonic() - self.started
        self.data["updated_at"] = datetime.now(UTC).isoformat()
        temporary = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent,
                                             delete=False, suffix=".tmp") as stream:
                temporary = stream.name
                json.dump(self.data, stream, allow_nan=False)
            for attempt in range(self._REPLACE_ATTEMPTS):
                try:
                    os.replace(temporary, self.path)
                except OSError as error:
                    if not self._is_transient_replace_error(error) or attempt + 1 == self._REPLACE_ATTEMPTS:
                        warnings.warn(f"No se pudo publicar la observabilidad: {error}", stacklevel=2)
                        return False
                    time.sleep(self._REPLACE_DELAY_SECONDS)
                else:
                    self.last_write = time.monotonic()
                    return True
        except (OSError, ValueError) as error:
            warnings.warn(f"No se pudo publicar la observabilidad: {error}", stacklevel=2)
            return False
        finally:
            if temporary and os.path.exists(temporary):
                try:
                    os.unlink(temporary)
                except OSError as error:
                    warnings.warn(f"No se pudo limpiar el temporal de observabilidad: {error}", stacklevel=2)

    @classmethod
    def _is_transient_replace_error(cls, error):
        windows_error = getattr(error, "winerror", None)
        if windows_error is not None:
            return windows_error in cls._TRANSIENT_WINDOWS_ERRORS
        return getattr(error, "errno", None) in (getattr(os, "EACCES", 13), getattr(os, "EBUSY", 16))


class HttpTrainingObserver(TrainingObserver):
    """Publish V5.5 aggregate telemetry to Vite without touching static files."""
    ENDPOINT = "http://127.0.0.1:5173/__solanumia/v55-telemetry"

    def __init__(self, epochs, batches, interval=2.0, source="academic", endpoint=ENDPOINT, **context):
        super().__init__(Path("v55-telemetry-memory"), epochs, batches, interval, source, **context)
        self.endpoint = endpoint

    def write(self):
        self.data["elapsed_seconds"] = time.monotonic() - self.started
        self.data["updated_at"] = datetime.now(UTC).isoformat()
        payload = json.dumps(self.data, allow_nan=False).encode("utf-8")
        for attempt in range(self._REPLACE_ATTEMPTS):
            request = urllib.request.Request(self.endpoint, data=payload, method="POST",
                                             headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(request, timeout=5) as response:
                    if response.status != 204:
                        raise OSError(f"Unexpected telemetry status {response.status}")
            except (OSError, ValueError, urllib.error.URLError) as error:
                if not self._is_transient_endpoint_error(error) or attempt + 1 == self._REPLACE_ATTEMPTS:
                    warnings.warn(f"No se pudo publicar la telemetría HTTP: {error}", stacklevel=2)
                    return False
                time.sleep(self._REPLACE_DELAY_SECONDS)
            else:
                self.last_write = time.monotonic()
                return True
        return False

    @staticmethod
    def _is_transient_endpoint_error(error):
        return not isinstance(error, urllib.error.HTTPError) or error.code in {502, 503, 504}
