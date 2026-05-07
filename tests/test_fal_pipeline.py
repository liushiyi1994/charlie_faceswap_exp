from pathlib import Path

from PIL import Image

from face_swap.fal_pipeline import (
    DEFAULT_BFS_HEAD_SWAP_LORA,
    DEFAULT_CONSISTENCY_LORA,
    DEFAULT_ENDPOINT,
    DEFAULT_HEIGHT,
    DEFAULT_WIDTH,
    FalHeadSwapPipeline,
    LoraSpec,
    build_fal_arguments,
    extract_first_image_url,
)


def test_build_fal_arguments_uses_custom_size_and_lora_scale() -> None:
    args = build_fal_arguments(
        prompt="edit this",
        image_urls=["https://example.com/template.png", "https://example.com/selfie.png"],
        lora=LoraSpec(path="https://example.com/lora.safetensors", scale=0.1),
        width=768,
        height=1376,
        seed=123,
    )

    assert args["prompt"] == "edit this"
    assert args["image_urls"] == [
        "https://example.com/template.png",
        "https://example.com/selfie.png",
    ]
    assert args["image_size"] == {"width": 768, "height": 1376}
    assert args["loras"] == [{"path": "https://example.com/lora.safetensors", "scale": 0.1}]
    assert args["seed"] == 123
    assert args["num_inference_steps"] == 4


def test_extract_first_image_url_accepts_direct_or_nested_fal_result() -> None:
    direct = {"images": [{"url": "https://example.com/direct.png"}]}
    nested = {"data": {"images": [{"url": "https://example.com/nested.png"}]}}

    assert extract_first_image_url(direct) == "https://example.com/direct.png"
    assert extract_first_image_url(nested) == "https://example.com/nested.png"


def test_dry_run_writes_metadata_with_two_pass_payloads(tmp_path: Path) -> None:
    template = tmp_path / "template.png"
    selfie = tmp_path / "selfie.png"
    output_dir = tmp_path / "run"
    Image.new("RGB", (2160, 2880), "gray").save(template)
    Image.new("RGB", (1024, 1024), "blue").save(selfie)

    result = FalHeadSwapPipeline().dry_run(
        selfie_path=selfie,
        template_path=template,
        output_dir=output_dir,
    )

    assert result.template_prepared_path.exists()
    assert result.metadata_path.exists()
    assert result.metadata["endpoint"] == DEFAULT_ENDPOINT
    assert result.metadata["output_size"] == {"width": DEFAULT_WIDTH, "height": DEFAULT_HEIGHT}
    assert result.metadata["passes"]["head_swap"]["lora"]["path"] == DEFAULT_BFS_HEAD_SWAP_LORA
    assert result.metadata["passes"]["material_consistency"]["lora"] == {
        "path": DEFAULT_CONSISTENCY_LORA,
        "scale": 0.1,
    }
    assert result.metadata["passes"]["head_swap"]["arguments"]["image_urls"] == [
        "fal://uploaded-template",
        "fal://uploaded-selfie",
    ]
    assert result.metadata["passes"]["material_consistency"]["arguments"]["image_urls"] == [
        "fal://pass-1-result"
    ]
