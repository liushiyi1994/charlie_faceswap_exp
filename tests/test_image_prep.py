from pathlib import Path

from PIL import Image

from face_swap.image_prep import prepare_template_image


def test_prepare_template_image_resizes_to_target_portrait(tmp_path: Path) -> None:
    source = tmp_path / "source.png"
    output = tmp_path / "prepared.png"
    Image.new("RGB", (2160, 2880), "gray").save(source)

    prepare_template_image(source, output, width=768, height=1376)

    with Image.open(output) as image:
        assert image.size == (768, 1376)
        assert image.mode == "RGB"


def test_prepare_template_image_cover_crops_wide_input(tmp_path: Path) -> None:
    source = tmp_path / "wide.png"
    output = tmp_path / "prepared.png"
    image = Image.new("RGB", (400, 200), "red")
    for x in range(150, 250):
        for y in range(200):
            image.putpixel((x, y), (0, 255, 0))
    image.save(source)

    prepare_template_image(source, output, width=100, height=100)

    with Image.open(output) as prepared:
        center_pixel = prepared.getpixel((50, 50))
        assert center_pixel[1] > center_pixel[0]
