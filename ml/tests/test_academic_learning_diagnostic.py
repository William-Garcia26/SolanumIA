import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from diagnose_academic_learning import verified_development


def test_verified_development_excludes_reserved_partitions():
    manifest, inventory = verified_development()
    assert len(manifest.records) == 485
    assert {row.partition for row in manifest.records} == {"desarrollo"}
    assert {row.class_index for row in manifest.records} == set(range(18))
    assert inventory
