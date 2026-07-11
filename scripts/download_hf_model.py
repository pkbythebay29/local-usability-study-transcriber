"""Download an app-ready faster-whisper model from Hugging Face."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from faster_whisper.utils import (  # type: ignore[attr-defined]
    _MODELS,
    available_models,
    download_model,
)

EXPECTED_FILES = [
    "model.bin",
    "config.json",
    "tokenizer.json",
    "preprocessor_config.json",
    "vocabulary.*",
]


def default_output_dir(model_name: str) -> Path:
    configured_model_path = os.getenv("HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_PATH")
    if configured_model_path:
        return Path(configured_model_path)

    model_root = Path(
        os.getenv(
            "HMI_TRANSCRIBER_MODEL_STORAGE_PATH",
            "E:/Models/hmi-transcriber",
        )
    )
    folder_name = model_name.split("/")[-1]
    if model_name in _MODELS:
        folder_name = _MODELS[model_name].split("/")[-1]
    return model_root / folder_name


def resolve_repo_id(model_name: str) -> str:
    if "/" in model_name:
        return model_name
    repo_id = _MODELS.get(model_name)
    if repo_id is None:
        raise ValueError(
            f"Unknown model '{model_name}'. Choose one of: {', '.join(sorted(available_models()))}"
        )
    return repo_id


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download the Hugging Face faster-whisper model snapshot used by the app."
    )
    parser.add_argument(
        "--model-name",
        default="large-v3-turbo",
        help="A faster-whisper size alias such as large-v3-turbo, or a full Hugging Face repo id.",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Where to place the model directory. Defaults to the configured model storage path.",
    )
    parser.add_argument(
        "--revision",
        default=None,
        help="Optional Hugging Face revision, tag, or commit hash.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    repo_id = resolve_repo_id(args.model_name)
    output_dir = Path(args.output_dir) if args.output_dir else default_output_dir(args.model_name)
    output_dir.parent.mkdir(parents=True, exist_ok=True)

    downloaded_path = Path(
        download_model(
            args.model_name,
            output_dir=str(output_dir),
            revision=args.revision,
        )
    )

    print(f"Resolved Hugging Face repo: {repo_id}")
    print(f"Downloaded model directory: {downloaded_path}")
    print("Expected app-ready inference files:")
    for item in EXPECTED_FILES:
        print(f"- {item}")


if __name__ == "__main__":
    main()
