"""Build a versioned ZIP artifact for local and release distribution."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import tomllib
import zipfile
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST_DIR = ROOT / "dist"
INCLUDE_FILES = [
    ROOT / ".dockerignore",
    ROOT / "COMMERCIAL-LICENSE.md",
    ROOT / "Dockerfile",
    ROOT / "LICENSE",
    ROOT / "README.md",
    ROOT / "app.py",
    ROOT / "docker_download_model.bat",
    ROOT / "docker_run_hmi_transcriber.bat",
    ROOT / "docker_save_image_for_offline.bat",
    ROOT / "environment.yml",
    ROOT / "pyproject.toml",
    ROOT / "start_hmi_transcriber.bat",
]
INCLUDE_DIRECTORIES = [
    ROOT / "config",
    ROOT / "docs",
    ROOT / "scripts",
    ROOT / "src",
]


def read_project_version() -> str:
    with (ROOT / "pyproject.toml").open("rb") as handle:
        payload = tomllib.load(handle)
    return str(payload["project"]["version"])


def sha256_for_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def copy_tree_item(source: Path, destination: Path) -> None:
    if source.is_dir():
        shutil.copytree(source, destination, dirs_exist_ok=True)
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def build_release_artifact() -> tuple[Path, Path, Path]:
    version = read_project_version()
    artifact_name = f"hmi-study-transcriber-{version}"
    staging_dir = DIST_DIR / artifact_name
    zip_path = DIST_DIR / f"{artifact_name}.zip"
    sha_path = DIST_DIR / f"{artifact_name}.sha256"

    if staging_dir.exists():
        shutil.rmtree(staging_dir)
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    staging_dir.mkdir(parents=True, exist_ok=True)

    for file_path in INCLUDE_FILES:
        copy_tree_item(file_path, staging_dir / file_path.name)

    for directory_path in INCLUDE_DIRECTORIES:
        copy_tree_item(directory_path, staging_dir / directory_path.name)

    manifest = {
        "artifact_name": artifact_name,
        "version": version,
        "built_at_utc": datetime.now(UTC).isoformat(),
        "source_commit": os.environ.get("GITHUB_SHA"),
        "included_files": sorted(
            str(path.relative_to(staging_dir)).replace("\\", "/")
            for path in staging_dir.rglob("*")
            if path.is_file()
        ),
    }
    (staging_dir / "artifact-manifest.json").write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )
    (staging_dir / "VERSION.txt").write_text(f"{version}\n", encoding="utf-8")

    if zip_path.exists():
        zip_path.unlink()

    with zipfile.ZipFile(
        zip_path,
        "w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=9,
    ) as archive:
        for file_path in sorted(staging_dir.rglob("*")):
            if file_path.is_file():
                archive.write(file_path, arcname=str(file_path.relative_to(DIST_DIR)))

    sha_path.write_text(f"{sha256_for_file(zip_path)}  {zip_path.name}\n", encoding="utf-8")
    return staging_dir, zip_path, sha_path


def main() -> None:
    staging_dir, zip_path, sha_path = build_release_artifact()
    print(f"Built staging directory: {staging_dir}")
    print(f"Built ZIP artifact: {zip_path}")
    print(f"Built SHA256 file: {sha_path}")


if __name__ == "__main__":
    main()
