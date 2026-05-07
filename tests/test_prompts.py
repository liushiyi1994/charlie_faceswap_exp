from face_swap.prompts import load_prompt_templates


def test_prompt_templates_include_repository_head_swap_wording() -> None:
    prompts = load_prompt_templates()

    assert prompts.head_swap.startswith("head_swap: start with Picture 1 as the base image")
    assert "Replace the face inside the helmet with the face from Picture 2" in prompts.head_swap
    assert "The helmet from Picture 1 must remain" in prompts.head_swap


def test_second_pass_prompt_limits_edit_to_face_and_blank_eyes() -> None:
    prompts = load_prompt_templates()

    assert "Only modify the face inside the helmet" in prompts.material_consistency
    assert "Make the eyes blank sculpted statue eyes with no pupils and no irises" in (
        prompts.material_consistency
    )
    assert "Do not alter the helmet or body" in prompts.material_consistency
    assert "do not re-light or re-texture the image" in prompts.material_consistency
