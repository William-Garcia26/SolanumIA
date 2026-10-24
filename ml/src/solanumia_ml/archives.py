"""Conservative ZIP validation and extraction for locally acquired datasets."""

from __future__ import annotations

import hashlib
import shutil
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath


@dataclass(frozen=True)
class ZipInventory:
    """Verified ZIP metadata, without trusting archive member paths."""

    archive_sha256: str
    archive_bytes: int
    file_count: int
    uncompressed_bytes: int
    top_level_directories: tuple[str, ...]


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as input_file:
        for chunk in iter(lambda: input_file.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_member_path(member_name: str) -> PurePosixPath:
    path = PurePosixPath(member_name)
    if (
        not member_name
        or path.is_absolute()
        or ".." in path.parts
        or ":" in path.parts[0]
    ):
        raise ValueError(f"Unsafe ZIP member path: {member_name!r}")
    return path


def inspect_zip(archive_path: Path, *, verify_crc: bool = True) -> ZipInventory:
    """Verify the central directory, names, and optionally every member CRC."""
    if not archive_path.is_file():
        raise FileNotFoundError(f"ZIP archive does not exist: {archive_path}")

    with zipfile.ZipFile(archive_path) as archive:
        members = [member for member in archive.infolist() if not member.is_dir()]
        paths = [_safe_member_path(member.filename) for member in members]
        if not members:
            raise ValueError("ZIP archive contains no files")
        if verify_crc:
            invalid_member = archive.testzip()
            if invalid_member is not None:
                raise zipfile.BadZipFile(
                    f"CRC validation failed for {invalid_member!r}"
                )
        return ZipInventory(
            archive_sha256=sha256_file(archive_path),
            archive_bytes=archive_path.stat().st_size,
            file_count=len(members),
            uncompressed_bytes=sum(member.file_size for member in members),
            top_level_directories=tuple(sorted({path.parts[0] for path in paths})),
        )


def extract_zip_without_overwrite(
    archive_path: Path, destination: Path
) -> ZipInventory:
    """Validate and extract a ZIP below ``destination`` without executing members.

    Existing files (or duplicate normalized member paths) fail the operation before
    extraction starts. ``ZipFile`` is used only as a byte stream; no archive member
    is interpreted as code.
    """
    inventory = inspect_zip(archive_path, verify_crc=True)
    destination = destination.resolve()
    destination.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(archive_path) as archive:
        members = [member for member in archive.infolist() if not member.is_dir()]
        targets: list[tuple[zipfile.ZipInfo, Path]] = []
        seen: set[Path] = set()
        for member in members:
            relative = _safe_member_path(member.filename)
            target = (destination / Path(*relative.parts)).resolve()
            if not target.is_relative_to(destination):
                raise ValueError(f"ZIP member escapes destination: {member.filename!r}")
            if target in seen:
                raise ValueError(
                    f"ZIP has duplicate normalized path: {member.filename!r}"
                )
            if target.exists():
                raise FileExistsError(f"Refusing to overwrite existing path: {target}")
            seen.add(target)
            targets.append((member, target))

        for member, target in targets:
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(member, "r") as source, target.open("xb") as output:
                shutil.copyfileobj(source, output, length=1024 * 1024)
    return inventory
