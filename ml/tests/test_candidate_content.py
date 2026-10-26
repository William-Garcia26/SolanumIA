import hashlib
from dataclasses import replace

import pytest

from solanumia_ml.image_batches import (
    CandidateImage,
    CandidateManifest,
    verify_candidate_content,
)
from solanumia_ml.manifests import ManifestRecord


def test_content_integrity_and_duplicate_boundaries(tmp_path):
    first = tmp_path / "first.jpg"
    second = tmp_path / "second.jpg"
    first.write_bytes(b"image")
    second.write_bytes(b"image")
    digest = hashlib.sha256(b"image").hexdigest()
    record = ManifestRecord("first.jpg", "dataset", "healthy", source_id="source", sha256=digest)
    candidate = CandidateImage("source:first.jpg", "source", "healthy", "first.jpg",
                               "group", "desarrollo", "AUTORIZADO", "v1", 0, first)
    other = replace(candidate, image_id="source:second.jpg", relative_path="second.jpg", path=second)
    inventory = (record, replace(record, image_path="second.jpg"))
    manifest = CandidateManifest("digest", "v1", (candidate, other))
    verify_candidate_content(manifest, inventory)
    with pytest.raises(ValueError, match="Exact duplicate"):
        verify_candidate_content(replace(manifest, records=(candidate, replace(other, component_id="other"))), inventory)
    second.write_bytes(b"changed")
    with pytest.raises(ValueError, match="differs from inventory"):
        verify_candidate_content(manifest, inventory)
