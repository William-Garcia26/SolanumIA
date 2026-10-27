"""Local file registry prototype. OS custody is required; never enables training."""
from __future__ import annotations

import getpass
import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

from .b3c_approval import _digest, _object, _validate_b3c_approval


def _entry_path(registry_path: Path, approval_bytes: bytes) -> Path:
    root = Path(registry_path)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Registry absent or invalid")
    return root / (_digest(approval_bytes) + ".json")


def _read(path: Path) -> dict:
    if path.is_symlink():
        raise ValueError("Registry links are not accepted")
    try:
        return _object(path.read_bytes())
    except FileNotFoundError as exc:
        raise ValueError("Approval is not registered") from exc


def lookup_approval(registry_path: Path, approval_bytes: bytes) -> dict:
    """Read a registration and its revocation marker; propagate OS permission errors."""
    path = _entry_path(registry_path, approval_bytes)
    entry = _read(path)
    doc = _object(approval_bytes)
    if (set(entry) != {"schema_version", "approval_sha256", "manifest_sha256", "gates",
                       "selection_version", "reviewer", "scope", "registered_at", "operator"}
            or entry["schema_version"] != 1
            or entry["approval_sha256"] != _digest(approval_bytes)
            or any(entry[key] != doc.get(key) for key in
                   ("manifest_sha256", "gates", "selection_version", "reviewer", "scope"))
            or not entry["registered_at"] or not entry["operator"]):
        raise ValueError("Invalid registry entry")
    revoked = path.with_suffix(".revoked")
    if revoked.is_symlink():
        raise ValueError("Invalid revocation marker")
    try:
        revoked.read_bytes()
    except FileNotFoundError:
        pass
    else:
        raise ValueError("Approval revoked")
    return entry


def _confirm(action: str, digest: str) -> None:
    if not sys.stdin.isatty():
        raise PermissionError("Interactive human confirmation required")
    print(f"{action}: SHA-256 {digest}")
    if input("Type the complete SHA-256 to confirm: ").strip() != digest:
        raise PermissionError("Human confirmation failed")


def _write_new(path: Path, data: dict) -> None:
    # Exclusive creation avoids silently replacing an existing registration.
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(path, flags, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        json.dump(data, stream, ensure_ascii=False, sort_keys=True)


def register_approval(registry_path: Path, approval_bytes: bytes, manifest_bytes: bytes,
                      evidence, **validation_args) -> None:
    """Validate, request interactive confirmation, and write under the current OS identity.

    Only a separately administered ACL can authorize this identity to write.
    """
    _validate_b3c_approval(approval_bytes, manifest_bytes, evidence, **validation_args)
    path = _entry_path(registry_path, approval_bytes)
    doc = _object(approval_bytes)
    _confirm("Register approval", _digest(approval_bytes))
    entry = {key: doc[key] for key in ("manifest_sha256", "gates", "selection_version", "reviewer", "scope")}
    entry.update(schema_version=1, approval_sha256=_digest(approval_bytes),
                 registered_at=datetime.now(UTC).isoformat(), operator=getpass.getuser())
    _write_new(path, entry)


def revoke_approval(registry_path: Path, approval_bytes: bytes, *, reason: str) -> None:
    """Write an irreversible marker; OS permissions control who may perform this action."""
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("Revocation reason required")
    lookup_approval(registry_path, approval_bytes)
    _confirm("Revoke approval", _digest(approval_bytes))
    path = _entry_path(registry_path, approval_bytes).with_suffix(".revoked")
    _write_new(path, {"approval_sha256": _digest(approval_bytes), "reason": reason,
                      "operator": getpass.getuser(), "revoked_at": datetime.now(UTC).isoformat()})
