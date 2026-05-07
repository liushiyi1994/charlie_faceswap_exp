from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from face_swap.paths import default_prompt_template_path


@dataclass(frozen=True)
class PromptTemplates:
    head_swap: str
    material_consistency: str


def load_prompt_templates(path: Path | None = None) -> PromptTemplates:
    template_path = path or default_prompt_template_path()
    data = json.loads(template_path.read_text(encoding="utf-8"))
    try:
        head_swap = data["head_swap"].strip()
        material_consistency = data["material_consistency"].strip()
    except KeyError as exc:
        raise ValueError(f"Prompt template missing key: {exc.args[0]}") from exc

    if not head_swap or not material_consistency:
        raise ValueError("Prompt templates must not be empty")

    return PromptTemplates(
        head_swap=head_swap,
        material_consistency=material_consistency,
    )
