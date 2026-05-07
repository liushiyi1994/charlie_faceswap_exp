# Repository Guidelines

## Project Structure & Module Organization

This repository contains a Python prototype for a two-pass fal/Klein marble bust head-swap pipeline. Keep implementation code under `src/face_swap/`, tests under `tests/`, reusable CLIs under `scripts/`, prompt/config data under `configs/`, and sample inputs under `examples/`. Use `outputs/` only for local generated files; do not commit generated portraits, checkpoints, private images, or model weights.

Example layout:

```text
src/face_swap/
tests/
scripts/
configs/
examples/
```

## Build, Test, and Development Commands

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
python scripts/run_fal_head_swap_pipeline.py --selfie examples/03_adult-yad_female_left_african_1.input.png --template examples/original-2.png --output-dir outputs/dry_run_example --dry-run
```

`pip install -e ".[dev]"` installs the package plus test dependencies. `pytest` runs unit and CLI tests. The dry-run command prepares a `768x1376` template and writes fal request metadata without uploading files or calling paid endpoints.

## Coding Style & Naming Conventions

Use Python modules and functions in `snake_case`, classes in `PascalCase`, constants in `UPPER_SNAKE_CASE`, and 4-space indentation. Keep image prep, prompt loading, fal request construction, and CLI parsing separated. Store editable prompts in `configs/prompt_templates.json` rather than hard-coding prompt text in orchestration code.

## Testing Guidelines

Add tests beside the behavior they validate in `tests/`, using filenames like `test_image_prep.py` or `test_fal_pipeline.py`. Prefer deterministic synthetic images over private or large assets. Do not call fal in default tests; validate request payloads and dry-run metadata locally.

## Commit & Pull Request Guidelines

There is no Git history in this directory, so no existing commit convention can be inferred. Use short imperative commit subjects, for example `Add fal head-swap pipeline` or `Fix template crop dimensions`. Pull requests should include a concise summary, test results, linked issues when applicable, and before/after examples or screenshots for visual changes.

## Security & Configuration Tips

Do not commit API keys, private datasets, personal photos, generated identities, or licensed model files. Keep local secrets in `.env`, list required variables in `.env.example`, and add generated folders such as `outputs/`, `checkpoints/`, and `runs/` to `.gitignore`.
