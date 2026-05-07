from __future__ import annotations

from pathlib import Path

from PIL import Image


def _cover_crop_box(source_width: int, source_height: int, target_width: int, target_height: int) -> tuple[int, int, int, int]:
    source_ratio = source_width / source_height
    target_ratio = target_width / target_height

    if source_ratio > target_ratio:
        crop_width = round(source_height * target_ratio)
        left = round((source_width - crop_width) / 2)
        return left, 0, left + crop_width, source_height

    crop_height = round(source_width / target_ratio)
    top = round((source_height - crop_height) / 2)
    return 0, top, source_width, top + crop_height


def prepare_template_image(
    input_path: Path,
    output_path: Path,
    *,
    width: int,
    height: int,
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(input_path) as image:
        rgb = image.convert("RGB")
        crop_box = _cover_crop_box(rgb.width, rgb.height, width, height)
        prepared = rgb.crop(crop_box).resize((width, height), Image.Resampling.LANCZOS)
        prepared.save(output_path)

    return output_path
