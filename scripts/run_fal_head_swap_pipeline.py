from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from face_swap.fal_pipeline import (
    DEFAULT_BFS_HEAD_SWAP_LORA,
    DEFAULT_CONSISTENCY_LORA,
    DEFAULT_HEIGHT,
    DEFAULT_WIDTH,
    FalHeadSwapPipeline,
    LoraSpec,
)
from face_swap.prompts import load_prompt_templates


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the two-pass fal/Klein head-swap marble bust pipeline."
    )
    parser.add_argument("--selfie", required=True, type=Path, help="Path to the identity selfie.")
    parser.add_argument(
        "--template",
        required=True,
        type=Path,
        help="Path to the marble bust base/template image.",
    )
    parser.add_argument(
        "--output-dir",
        default=Path("outputs/fal_head_swap"),
        type=Path,
        help="Directory for prepared template, pass outputs, and metadata.",
    )
    parser.add_argument("--width", default=DEFAULT_WIDTH, type=int, help="Output width.")
    parser.add_argument("--height", default=DEFAULT_HEIGHT, type=int, help="Output height.")
    parser.add_argument("--seed", default=None, type=int, help="Optional seed for both passes.")
    parser.add_argument(
        "--head-swap-lora",
        default=DEFAULT_BFS_HEAD_SWAP_LORA,
        help="URL/path for the BFS Flux Klein head-swap LoRA.",
    )
    parser.add_argument(
        "--head-swap-scale",
        default=1.0,
        type=float,
        help="LoRA scale for the head-swap pass.",
    )
    parser.add_argument(
        "--consistency-lora",
        default=DEFAULT_CONSISTENCY_LORA,
        help="URL/path for the Flux Klein consistency LoRA.",
    )
    parser.add_argument(
        "--consistency-scale",
        default=0.1,
        type=float,
        help="LoRA scale for the material consistency pass.",
    )
    parser.add_argument(
        "--prompt-template",
        default=None,
        type=Path,
        help="Optional JSON prompt template path. Defaults to configs/prompt_templates.json.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Prepare image and metadata without uploading or calling fal.",
    )
    parser.add_argument(
        "--no-logs",
        action="store_true",
        help="Disable fal queue logs during real runs.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    prompts = load_prompt_templates(args.prompt_template)
    pipeline = FalHeadSwapPipeline(
        width=args.width,
        height=args.height,
        head_swap_lora=LoraSpec(args.head_swap_lora, args.head_swap_scale),
        consistency_lora=LoraSpec(args.consistency_lora, args.consistency_scale),
        prompts=prompts,
    )

    if args.dry_run:
        pipeline.dry_run(
            selfie_path=args.selfie,
            template_path=args.template,
            output_dir=args.output_dir,
            seed=args.seed,
        )
        return 0

    pipeline.run(
        selfie_path=args.selfie,
        template_path=args.template,
        output_dir=args.output_dir,
        seed=args.seed,
        with_logs=not args.no_logs,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
