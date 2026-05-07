# Charlie Face Swap Experiment

Two-pass image-editing prototype for Charlie's Tale. The pipeline takes a user selfie and a Greek marble bust template, swaps the selfie identity into the helmeted bust, then applies a low-strength Flux2 Klein consistency pass so the face blends into the same cracked stone material.

## Pipeline

1. Prepare the bust template as a portrait image at `768x1376`.
2. Run a head-swap edit using `fal-ai/flux-2/klein/9b/edit/lora` with the BFS Flux Klein head-swap LoRA.
3. Run a second edit using the Flux2 Klein 9B Consistency LoRA at scale `0.1`.
4. Save the prepared template, pass outputs, and request metadata under `outputs/`.

Default prompts live in [configs/prompt_templates.json](configs/prompt_templates.json).

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
export FAL_KEY="your-fal-api-key"
```

## Dry Run

Use dry-run mode to validate image preparation and fal request payloads without uploading files or spending credits.

```bash
python scripts/run_fal_head_swap_pipeline.py \
  --selfie examples/03_adult-yad_female_left_african_1.input.png \
  --template examples/original-2.png \
  --output-dir outputs/dry_run_example \
  --dry-run
```

Expected files:

```text
outputs/dry_run_example/01_template_prepared.png
outputs/dry_run_example/metadata.json
```

## Real Run

```bash
python scripts/run_fal_head_swap_pipeline.py \
  --selfie examples/03_adult-yad_female_left_african_1.input.png \
  --template examples/original-2.png \
  --output-dir outputs/fal_run
```

Expected files:

```text
outputs/fal_run/01_template_prepared.png
outputs/fal_run/02_face_swap.png
outputs/fal_run/03_final.png
outputs/fal_run/metadata.json
```

## Useful Options

```bash
--seed 123
--head-swap-scale 1.0
--consistency-scale 0.1
--width 768
--height 1376
--prompt-template configs/prompt_templates.json
```

Keep the second-pass consistency scale low first. The current target is to change only the face material and blank eyes while preserving the helmet, armor, lighting, cracks, and ember background.

## Tests

```bash
pytest
```

The default tests do not call fal. They validate template resizing, prompt loading, fal payload construction, metadata writing, and CLI dry-run behavior.

## Repository Layout

```text
configs/              Prompt templates
examples/             Sample selfie, template, and reference outputs
scripts/              CLI entry points
src/face_swap/        Pipeline implementation
tests/                Local unit and CLI tests
project_context.md    Product and visual requirements
HANDOFF.md            Current blockers and next work
```
