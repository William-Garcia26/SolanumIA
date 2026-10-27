"""Run the fixed local academic experiment; not an authorization for a validated model."""
import argparse
import csv
from datetime import UTC, datetime
from pathlib import Path

from audit_b3c_authorization import MANIFESTS, ROOT
from materialize_candidate_plan import CSV_PATH, inputs

from solanumia_ml import academic_trainer
from solanumia_ml.academic_trainer import WEIGHTS_NAME, train_academic_experiment
from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.training_observer import HttpTrainingObserver

SELECTION_SHA256 = academic_trainer.SELECTION_SHA256


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="Usa el endpoint V5.5 local heredado")
    parser.add_argument("--telemetry-endpoint", help="Endpoint HTTP opcional para telemetría V5.5")
    parser.add_argument("--live-activations", action="store_true", help="Compatibilidad: las activaciones ya se muestrean")
    args = parser.parse_args()
    if args.live and args.telemetry_endpoint:
        parser.error("Use --live o --telemetry-endpoint, no ambos")
    telemetry_endpoint = HttpTrainingObserver.ENDPOINT if args.live else args.telemetry_endpoint
    config = first_experiment_config()
    payload = (ROOT / "reports/candidatos-reducidos-485-74-no-autorizados.csv").read_bytes()
    roots = {
        config.classes[0].source_id: ROOT / "data/raw/plantvillage/PlantVillage",
        config.classes[10].source_id: ROOT / "data/raw/tomato_village/Variant-a(Multiclass Classification)",
    }
    manifests = {source: path.read_bytes() for (source, _), path in zip(config.manifest_sha256, MANIFESTS)}
    records, edges, excluded, relations, _ = inputs()
    with CSV_PATH.open(encoding="utf-8", newline="") as stream:
        original_rows = tuple(csv.DictReader(stream))
    output = ROOT / "model_artifacts" / ("academico_transfer_" + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ"))
    weights = Path.home() / ".keras" / "models" / WEIGHTS_NAME
    print(f"Checking fixed selection and local weights; output: {output}", flush=True)
    result = train_academic_experiment(
        payload=payload, roots=roots, manifests=manifests, original_rows=original_rows,
        records=records, edges=edges, relations=relations, excluded=excluded,
        weights_path=weights, output_dir=output, epochs=5, batch_size=4,
        observability_path=None, telemetry_endpoint=telemetry_endpoint, sample_activations=True)
    print(result, flush=True)


if __name__ == "__main__":
    main()
