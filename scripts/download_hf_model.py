"""Download an app-ready ASR model snapshot from Hugging Face."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from faster_whisper.utils import (  # type: ignore[attr-defined]
    _MODELS,
    available_models,
    download_model,
)
from huggingface_hub import snapshot_download  # type: ignore[import-untyped]

ARK_ASR_TRANSFORMERS_FILES = [
    "added_tokens.json",
    "chat_template.jinja",
    "config.json",
    "configuration_arkasr.py",
    "generation_config.json",
    "merges.txt",
    "model-*.safetensors",
    "model.safetensors.index.json",
    "modeling_arkasr.py",
    "modeling_audio.py",
    "preprocessor_config.json",
    "processing_arkasr.py",
    "processor_config.json",
    "special_tokens_map.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "vocab.json",
]
FWHISPER_FILES = [
    "model.bin",
    "config.json",
    "tokenizer.json",
    "preprocessor_config.json",
    "vocabulary.*",
]
DEFAULT_MODEL_NAME = "AutoArk-AI/ARK-ASR-3B"
DEFAULT_MODEL_SUBDIR = "ARK-ASR-3B"


def default_output_dir(model_name: str, model_subdir: str | None) -> Path:
    configured_model_path = os.getenv("HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_PATH")
    if configured_model_path:
        return Path(configured_model_path)

    model_root = Path(
        os.getenv(
            "HMI_TRANSCRIBER_MODEL_STORAGE_PATH",
            str(Path.home() / "hmi-transcriber-data" / "models"),
        )
    )
    if model_subdir:
        return model_root / model_subdir
    return model_root / model_name.split("/")[-1]


def infer_provider(model_name: str, requested_provider: str) -> str:
    if requested_provider != "auto":
        return requested_provider
    if (
        model_name in _MODELS
        or model_name.startswith("Systran/")
        or model_name.startswith("mobiuslabsgmbh/")
    ):
        return "faster-whisper"
    if model_name.startswith("AutoArk-AI/") or "ARK-ASR" in model_name:
        return "ark-asr-transformers"
    raise ValueError(
        "Could not infer the provider for this model. Pass --provider ark-asr-transformers or "
        "--provider faster-whisper explicitly."
    )


def resolve_repo_id(model_name: str, provider: str) -> str:
    if provider == "faster-whisper":
        if "/" in model_name:
            return model_name
        repo_id = _MODELS.get(model_name)
        if repo_id is None:
            raise ValueError(
                f"Unknown faster-whisper model '{model_name}'. Choose one of: "
                f"{', '.join(sorted(available_models()))}"
            )
        return repo_id
    return model_name


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download the Hugging Face ASR model snapshot used by the app."
    )
    parser.add_argument(
        "--provider",
        default="auto",
        choices=["auto", "ark-asr-transformers", "faster-whisper"],
        help="How the model will be loaded by the app.",
    )
    parser.add_argument(
        "--model-name",
        default=DEFAULT_MODEL_NAME,
        help="A Hugging Face repo id or a faster-whisper alias such as large-v3-turbo.",
    )
    parser.add_argument(
        "--model-subdir",
        default=DEFAULT_MODEL_SUBDIR,
        help="Folder name to use under the local models directory.",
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


def download_ark_model(repo_id: str, output_dir: Path, revision: str | None) -> Path:
    downloaded_path = snapshot_download(
        repo_id,
        local_dir=str(output_dir),
        local_dir_use_symlinks=False,
        allow_patterns=ARK_ASR_TRANSFORMERS_FILES,
        revision=revision,
    )
    return Path(downloaded_path)


def download_faster_whisper_model(model_name: str, output_dir: Path, revision: str | None) -> Path:
    downloaded_path = download_model(
        model_name,
        output_dir=str(output_dir),
        revision=revision,
    )
    return Path(downloaded_path)


def expected_files(provider: str) -> list[str]:
    if provider == "faster-whisper":
        return FWHISPER_FILES
    return ARK_ASR_TRANSFORMERS_FILES


def main() -> None:
    args = parse_args()
    provider = infer_provider(args.model_name, args.provider)
    repo_id = resolve_repo_id(args.model_name, provider)
    output_dir = (
        Path(args.output_dir)
        if args.output_dir
        else default_output_dir(
            args.model_name,
            args.model_subdir,
        )
    )
    output_dir.parent.mkdir(parents=True, exist_ok=True)

    if provider == "faster-whisper":
        downloaded_path = download_faster_whisper_model(args.model_name, output_dir, args.revision)
    else:
        downloaded_path = download_ark_model(repo_id, output_dir, args.revision)

    print(f"Provider: {provider}")
    print(f"Resolved Hugging Face repo: {repo_id}")
    print(f"Downloaded model directory: {downloaded_path}")
    print("Expected app-ready inference files:")
    for item in expected_files(provider):
        print(f"- {item}")


if __name__ == "__main__":
    main()
