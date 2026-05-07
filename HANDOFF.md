# Handoff

## Current State

This repo contains a working local prototype for the proposed two-pass Charlie's Tale face-swap pipeline:

1. `01_template_prepared.png`: cover-crop and resize the bust template to `768x1376`.
2. `02_face_swap.png`: use BFS head swap on fal Flux2 Klein 9B edit LoRA.
3. `03_final.png`: use Flux2 Klein 9B Consistency LoRA at scale `0.1` to make the face match the bust material.

The code path is implemented in [src/face_swap/fal_pipeline.py](src/face_swap/fal_pipeline.py), and the runnable CLI is [scripts/run_fal_head_swap_pipeline.py](scripts/run_fal_head_swap_pipeline.py). Prompts are config-driven in [configs/prompt_templates.json](configs/prompt_templates.json).

## What Has Been Verified

- Local test suite passes.
- Dry-run mode writes request metadata without calling fal.
- Template preparation outputs `768x1376` RGB PNGs.
- Default fal payloads use:
  - endpoint: `fal-ai/flux-2/klein/9b/edit/lora`
  - pass 1 LoRA: `Alissonerdx/BFS-Best-Face-Swap` Flux Klein 9B head-swap file
  - pass 2 LoRA: `dx8152/Flux2-Klein-9B-Consistency` V2 file
  - pass 2 LoRA scale: `0.1`

## Main Blocker

The pipeline has not been validated with a real fal run in this environment because `FAL_KEY` is not configured here. Until a real run is executed, the main unknowns are live endpoint compatibility, actual latency/cost, and whether the second pass preserves identity while converting the face to stone.

## Other Open Risks

- fal may reject or interpret one of the LoRA payload fields differently than expected.
- BFS may alter too much helmet or bust structure unless the prompt and LoRA scale are tuned.
- The consistency pass may either under-convert the face at `0.1` or drift identity if raised too high.
- There is no automated visual quality evaluation yet.
- There is no selfie validation, moderation, upload lifecycle, or product API wrapper yet.

## Recommended Next Steps

1. Configure `FAL_KEY` and run the CLI against the included example images.
2. Inspect `02_face_swap.png` first. Confirm helmet, armor, lighting, and bust silhouette stay close to the template.
3. Inspect `03_final.png`. Tune `--consistency-scale` across `0.05`, `0.1`, `0.15`, and `0.2`.
4. Try at least 5 diverse selfies and record pass/fail notes for identity, eyes, helmet preservation, and stone material.
5. If the pipeline is viable, wrap it behind a small async service endpoint that returns job status and temporary image URLs.
6. Add input validation for single-face selfies and reject invalid or unsafe uploads before calling fal.

## Suggested First Command

```bash
export FAL_KEY="your-fal-api-key"
python scripts/run_fal_head_swap_pipeline.py \
  --selfie examples/03_adult-yad_female_left_african_1.input.png \
  --template examples/original-2.png \
  --output-dir outputs/fal_run_001 \
  --seed 123
```

After the run, review `outputs/fal_run_001/metadata.json` and the two generated PNGs before changing prompts or scales.
