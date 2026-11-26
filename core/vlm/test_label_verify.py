"""label_verify 순수 로직 스모크 테스트 (VLM 없이 Mac 에서 돈다).

  uv run python core/vlm/test_label_verify.py
"""

import sys

from PIL import Image

from core.vlm.label_verify import (
    crop_box_around_point,
    label_matches,
    tokens_from_text,
    upscale_for_ocr,
)

PASSED: list[str] = []
FAILED: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    """단언 결과를 기록한다."""
    if condition:
        PASSED.append(name)
        print(f"[INFO] PASS {name}")
    else:
        FAILED.append(name)
        print(f"[ERROR] FAIL {name} {detail}")
    # pytest 에서는 기록만으로는 실패가 안 잡히므로 단언한다. 스크립트 실행은 끝까지 돌고 요약을 낸다.
    if "pytest" in sys.modules:
        assert condition, f"{name} {detail}"


def test_exact_label() -> None:
    """정확히 일치하는 라벨."""
    for label in ("Stop", "Queue", "PM"):
        check(f"exact_{label}", label_matches(label, label))


def test_case_and_punctuation_insensitive() -> None:
    """대소문자/기호는 무시한다 (OCR 이 붙여 오는 경우)."""
    check("lowercase", label_matches("stop", "Stop"))
    check("punctuation", label_matches("Stop:", "Stop"))
    check("spaced_token", label_matches("[Queue]", "Queue"))


def test_no_substring_match() -> None:
    """라벨 길이와 무관하게 포함 매칭은 거부한다.

    'AutoStop' 을 'Stop' 으로 인정하면 옆 버튼을 확인한 셈이 된다. 확인이 안 되면
    클릭하지 않는 쪽이 안전하다.
    """
    check("long_label_substring", not label_matches("Queuexx", "Queue"))
    check("autostop_not_stop", not label_matches("AutoStop", "Stop"))
    check("short_label_no_substring", not label_matches("RPM", "PM"))
    check("short_label_no_substring2", not label_matches("PMX", "PM"))
    check("short_label_exact_ok", label_matches("PM", "PM"))


def test_multi_word_label() -> None:
    """여러 단어 라벨은 OCR 이 토큰으로 쪼개 와도 이어진 토큰으로 맞춘다."""
    check("multi_word", label_matches("Reset Alarm", "Reset Alarm"))
    check("multi_word_with_neighbors", label_matches("ID Reset Alarm OK", "Reset Alarm"))
    check("multi_word_not_adjacent", not label_matches("Reset OK Alarm", "Reset Alarm"))


def test_boundaries_block_joining() -> None:
    """줄바꿈과 구분 기호를 넘어 단어를 이어 붙이지 않는다."""
    check("no_join_across_lines", not label_matches("Reset\nAlarm History", "Reset Alarm"))
    check("no_join_across_divider", not label_matches("Reset | Alarm", "Reset Alarm"))


def test_glued_neighbor_split_on_punctuation() -> None:
    """OCR 이 기호로 붙여 온 이웃 단어는 기호에서 끊는다 (포함 매칭이 아니라 정확 일치)."""
    check("slash_glued", label_matches("Stop/Start", "Stop"))
    check("pipe_glued", label_matches("Queue|Stop", "Stop"))


def test_unicode_forms() -> None:
    """전각 문자와 NFD 한글도 같은 라벨로 본다."""
    import unicodedata
    check("fullwidth", label_matches("ＳＴＯＰ", "Stop"))
    check("nfd_hangul", label_matches("정지", unicodedata.normalize("NFD", "정지")))


def test_ambiguous_label_rejected() -> None:
    """같은 라벨이 crop 안에 두 번 보이면 어느 컨트롤인지 모르므로 거부한다."""
    check("duplicate_label", not label_matches("Stop Queue Stop", "Stop"))
    check("duplicate_multi_word", not label_matches("Reset Alarm Reset Alarm", "Reset Alarm"))


def test_different_label_rejected() -> None:
    """다른 버튼 라벨은 매칭되지 않는다."""
    check("start_not_stop", not label_matches("Start", "Stop"))
    check("queue_not_stop", not label_matches("Queue", "Stop"))


def test_empty_inputs() -> None:
    """빈 입력은 안전하게 False."""
    check("empty_text", not label_matches("", "Stop"))
    check("empty_label", not label_matches("Stop", ""))
    check("blank_text", not label_matches("  \n ", "Stop"))


def test_tokens_from_text() -> None:
    """줄바꿈/공백 기준 토큰화."""
    tokens = tokens_from_text("Stop  Queue\n PM \n\n")
    check("tokenize", tokens == ["Stop", "Queue", "PM"], f"tokens={tokens}")
    check("tokenize_empty", tokens_from_text("") == [])


def test_crop_box_geometry() -> None:
    """crop box 는 점을 감싸고 이미지 밖으로 나가지 않는다."""
    box = crop_box_around_point(
        {"x": 500, "y": 400}, 1920, 1080,
        left_ratio=0.035, right_ratio=0.035, half_height_ratio=0.018,
    )
    check(
        "box_contains_point",
        box["left"] < 500 < box["right"] and box["top"] < 400 < box["bottom"],
        f"box={box}",
    )
    edge = crop_box_around_point(
        {"x": 2, "y": 1}, 1920, 1080,
        left_ratio=0.035, right_ratio=0.035, half_height_ratio=0.018,
    )
    check("box_clamped", edge["left"] == 0 and edge["top"] == 0, f"box={edge}")

    far = crop_box_around_point(
        {"x": 1919, "y": 1079}, 1920, 1080,
        left_ratio=0.035, right_ratio=0.035, half_height_ratio=0.018,
    )
    check("box_clamped_far", far["right"] == 1920 and far["bottom"] == 1080, f"box={far}")


def test_upscale() -> None:
    """작은 crop 만 확대하고, max_upscale 을 넘지 않는다."""
    small = Image.new("RGB", (100, 20))
    out, scale = upscale_for_ocr(small, 72, 6.0)
    check("upscaled", out.size[1] >= 72 and scale > 1.0, f"size={out.size} scale={scale}")

    tiny = Image.new("RGB", (10, 4))
    out2, scale2 = upscale_for_ocr(tiny, 72, 6.0)
    check("upscale_capped", scale2 <= 6.0, f"scale={scale2}")

    big = Image.new("RGB", (400, 200))
    out3, scale3 = upscale_for_ocr(big, 72, 6.0)
    check("no_upscale_when_big", scale3 == 1.0 and out3.size == (400, 200), f"scale={scale3}")


def main() -> int:
    """모든 테스트를 돌리고 실패 수를 반환한다."""
    test_exact_label()
    test_case_and_punctuation_insensitive()
    test_no_substring_match()
    test_multi_word_label()
    test_boundaries_block_joining()
    test_glued_neighbor_split_on_punctuation()
    test_unicode_forms()
    test_ambiguous_label_rejected()
    test_different_label_rejected()
    test_empty_inputs()
    test_tokens_from_text()
    test_crop_box_geometry()
    test_upscale()

    print("")
    print(f"[INFO] 통과 {len(PASSED)} / 실패 {len(FAILED)}")
    if FAILED:
        print(f"[ERROR] 실패 목록: {FAILED}")
    return len(FAILED)


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
