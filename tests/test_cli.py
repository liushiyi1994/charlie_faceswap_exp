from pathlib import Path
import subprocess
import sys

from PIL import Image

from scripts.run_fal_head_swap_pipeline import main


def test_cli_dry_run_creates_expected_files(tmp_path: Path) -> None:
    template = tmp_path / "template.png"
    selfie = tmp_path / "selfie.png"
    output_dir = tmp_path / "outputs"
    Image.new("RGB", (2160, 2880), "gray").save(template)
    Image.new("RGB", (1024, 1024), "blue").save(selfie)

    exit_code = main(
        [
            "--selfie",
            str(selfie),
            "--template",
            str(template),
            "--output-dir",
            str(output_dir),
            "--dry-run",
        ]
    )

    assert exit_code == 0
    assert (output_dir / "01_template_prepared.png").exists()
    assert (output_dir / "metadata.json").exists()


def test_cli_runs_directly_from_checkout(tmp_path: Path) -> None:
    template = tmp_path / "template.png"
    selfie = tmp_path / "selfie.png"
    output_dir = tmp_path / "outputs"
    Image.new("RGB", (2160, 2880), "gray").save(template)
    Image.new("RGB", (1024, 1024), "blue").save(selfie)

    completed = subprocess.run(
        [
            sys.executable,
            "scripts/run_fal_head_swap_pipeline.py",
            "--selfie",
            str(selfie),
            "--template",
            str(template),
            "--output-dir",
            str(output_dir),
            "--dry-run",
        ],
        cwd=Path(__file__).resolve().parents[1],
        check=False,
        text=True,
        capture_output=True,
    )

    assert completed.returncode == 0, completed.stderr
    assert (output_dir / "01_template_prepared.png").exists()
    assert (output_dir / "metadata.json").exists()
