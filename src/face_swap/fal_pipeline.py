from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import requests

from face_swap.image_prep import prepare_template_image
from face_swap.prompts import PromptTemplates, load_prompt_templates

DEFAULT_ENDPOINT = "fal-ai/flux-2/klein/9b/edit/lora"
DEFAULT_WIDTH = 768
DEFAULT_HEIGHT = 1376
DEFAULT_NUM_INFERENCE_STEPS = 4
DEFAULT_BFS_HEAD_SWAP_LORA = (
    "https://huggingface.co/Alissonerdx/BFS-Best-Face-Swap/resolve/main/"
    "bfs_head_v1_flux-klein_9b_step3750_rank64.safetensors"
)
DEFAULT_CONSISTENCY_LORA = (
    "https://huggingface.co/dx8152/Flux2-Klein-9B-Consistency/resolve/main/"
    "Flux2-Klein-9B-consistency-V2.safetensors"
)


@dataclass(frozen=True)
class LoraSpec:
    path: str
    scale: float


@dataclass(frozen=True)
class PipelineResult:
    output_dir: Path
    template_prepared_path: Path
    face_swap_path: Path | None
    final_path: Path | None
    metadata_path: Path
    metadata: dict[str, Any]


def build_fal_arguments(
    *,
    prompt: str,
    image_urls: list[str],
    lora: LoraSpec,
    width: int,
    height: int,
    seed: int | None = None,
    num_inference_steps: int = DEFAULT_NUM_INFERENCE_STEPS,
    enable_safety_checker: bool = True,
) -> dict[str, Any]:
    arguments: dict[str, Any] = {
        "prompt": prompt,
        "image_urls": image_urls,
        "image_size": {"width": width, "height": height},
        "num_images": 1,
        "num_inference_steps": num_inference_steps,
        "enable_safety_checker": enable_safety_checker,
        "output_format": "png",
        "loras": [{"path": lora.path, "scale": lora.scale}],
    }
    if seed is not None:
        arguments["seed"] = seed
    return arguments


def extract_first_image_url(result: dict[str, Any]) -> str:
    payload = result.get("data", result)
    images = payload.get("images")
    if not images or not isinstance(images, list):
        raise ValueError("fal result did not include an images list")

    first = images[0]
    if not isinstance(first, dict) or not first.get("url"):
        raise ValueError("fal result first image did not include a URL")

    return str(first["url"])


def download_image(url: str, output_path: Path) -> Path:
    response = requests.get(url, timeout=120)
    response.raise_for_status()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(response.content)
    return output_path


class FalHeadSwapPipeline:
    def __init__(
        self,
        *,
        endpoint: str = DEFAULT_ENDPOINT,
        width: int = DEFAULT_WIDTH,
        height: int = DEFAULT_HEIGHT,
        head_swap_lora: LoraSpec | None = None,
        consistency_lora: LoraSpec | None = None,
        prompts: PromptTemplates | None = None,
    ) -> None:
        self.endpoint = endpoint
        self.width = width
        self.height = height
        self.head_swap_lora = head_swap_lora or LoraSpec(DEFAULT_BFS_HEAD_SWAP_LORA, 1.0)
        self.consistency_lora = consistency_lora or LoraSpec(DEFAULT_CONSISTENCY_LORA, 0.1)
        self.prompts = prompts or load_prompt_templates()

    def dry_run(
        self,
        *,
        selfie_path: Path,
        template_path: Path,
        output_dir: Path,
        seed: int | None = None,
    ) -> PipelineResult:
        output_dir.mkdir(parents=True, exist_ok=True)
        template_prepared_path = prepare_template_image(
            template_path,
            output_dir / "01_template_prepared.png",
            width=self.width,
            height=self.height,
        )

        head_swap_args = build_fal_arguments(
            prompt=self.prompts.head_swap,
            image_urls=["fal://uploaded-template", "fal://uploaded-selfie"],
            lora=self.head_swap_lora,
            width=self.width,
            height=self.height,
            seed=seed,
        )
        material_args = build_fal_arguments(
            prompt=self.prompts.material_consistency,
            image_urls=["fal://pass-1-result"],
            lora=self.consistency_lora,
            width=self.width,
            height=self.height,
            seed=seed,
        )

        metadata = self._metadata(
            selfie_path=selfie_path,
            template_path=template_path,
            template_prepared_path=template_prepared_path,
            head_swap_args=head_swap_args,
            material_args=material_args,
            dry_run=True,
        )
        metadata_path = self._write_metadata(output_dir, metadata)
        return PipelineResult(
            output_dir=output_dir,
            template_prepared_path=template_prepared_path,
            face_swap_path=None,
            final_path=None,
            metadata_path=metadata_path,
            metadata=metadata,
        )

    def run(
        self,
        *,
        selfie_path: Path,
        template_path: Path,
        output_dir: Path,
        seed: int | None = None,
        with_logs: bool = True,
    ) -> PipelineResult:
        import fal_client

        output_dir.mkdir(parents=True, exist_ok=True)
        template_prepared_path = prepare_template_image(
            template_path,
            output_dir / "01_template_prepared.png",
            width=self.width,
            height=self.height,
        )

        template_url = fal_client.upload_file(template_prepared_path)
        selfie_url = fal_client.upload_file(selfie_path)
        head_swap_args = build_fal_arguments(
            prompt=self.prompts.head_swap,
            image_urls=[template_url, selfie_url],
            lora=self.head_swap_lora,
            width=self.width,
            height=self.height,
            seed=seed,
        )
        head_swap_result = fal_client.subscribe(
            self.endpoint,
            arguments=head_swap_args,
            with_logs=with_logs,
        )
        face_swap_url = extract_first_image_url(head_swap_result)
        face_swap_path = download_image(face_swap_url, output_dir / "02_face_swap.png")

        face_swap_upload_url = fal_client.upload_file(face_swap_path)
        material_args = build_fal_arguments(
            prompt=self.prompts.material_consistency,
            image_urls=[face_swap_upload_url],
            lora=self.consistency_lora,
            width=self.width,
            height=self.height,
            seed=seed,
        )
        material_result = fal_client.subscribe(
            self.endpoint,
            arguments=material_args,
            with_logs=with_logs,
        )
        final_url = extract_first_image_url(material_result)
        final_path = download_image(final_url, output_dir / "03_final.png")

        metadata = self._metadata(
            selfie_path=selfie_path,
            template_path=template_path,
            template_prepared_path=template_prepared_path,
            head_swap_args=head_swap_args,
            material_args=material_args,
            dry_run=False,
            head_swap_result=head_swap_result,
            material_result=material_result,
            face_swap_url=face_swap_url,
            final_url=final_url,
        )
        metadata_path = self._write_metadata(output_dir, metadata)
        return PipelineResult(
            output_dir=output_dir,
            template_prepared_path=template_prepared_path,
            face_swap_path=face_swap_path,
            final_path=final_path,
            metadata_path=metadata_path,
            metadata=metadata,
        )

    def _metadata(
        self,
        *,
        selfie_path: Path,
        template_path: Path,
        template_prepared_path: Path,
        head_swap_args: dict[str, Any],
        material_args: dict[str, Any],
        dry_run: bool,
        head_swap_result: dict[str, Any] | None = None,
        material_result: dict[str, Any] | None = None,
        face_swap_url: str | None = None,
        final_url: str | None = None,
    ) -> dict[str, Any]:
        return {
            "dry_run": dry_run,
            "endpoint": self.endpoint,
            "output_size": {"width": self.width, "height": self.height},
            "inputs": {
                "selfie": str(selfie_path),
                "template": str(template_path),
                "template_prepared": str(template_prepared_path),
            },
            "passes": {
                "head_swap": {
                    "lora": {"path": self.head_swap_lora.path, "scale": self.head_swap_lora.scale},
                    "arguments": head_swap_args,
                    "result": head_swap_result,
                    "image_url": face_swap_url,
                },
                "material_consistency": {
                    "lora": {
                        "path": self.consistency_lora.path,
                        "scale": self.consistency_lora.scale,
                    },
                    "arguments": material_args,
                    "result": material_result,
                    "image_url": final_url,
                },
            },
        }

    def _write_metadata(self, output_dir: Path, metadata: dict[str, Any]) -> Path:
        metadata_path = output_dir / "metadata.json"
        metadata_path.write_text(json.dumps(metadata, indent=2, sort_keys=True), encoding="utf-8")
        return metadata_path
