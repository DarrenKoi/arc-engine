"""정해진 좌표 주변의 텍스트를 읽어 '거기가 맞는지' 확인하는 공용 도구.

원칙은 프로젝트 규칙 그대로다: **좌표는 CV 가 확정하고, OCR 은 확인만 한다.** 이 모듈은
좌표를 만들지 않는다 - 이미 정해진 점 주위를 좁게 잘라 읽어줄 뿐이다.

PaddleOCR-VL 은 문서 파서라 layout -> crop -> recognize 가 정상 경로이고, 전체 UI
스크린샷을 통째로 주면 환각이 잦다. 그래서 확인은 항상 **좁은 crop** 으로 한다.
"""

import io
import re
import time
import unicodedata
from dataclasses import dataclass, field

from core.util import (
    debug_image_path,
    save_debug_text,
)
from core.util import crop_image
from core.vlm.prompts import build_ocr_assist_prompt
from core.vlm.vlm_client import VLMClient

OCR_SERVICE_SLUG = "paddleocr-vl-1.5"
OCR_MAX_TOKENS = 512
# 공백이 아닌 비영숫자 연속 구간(| / : 괄호 등). 단어를 잇지 못하게 막는 경계다.
_BOUNDARY_RE = re.compile(r"[^\w\s]+|_+")


@dataclass
class PointTextRead:
    """한 점 주변에서 읽어낸 텍스트."""

    ok: bool
    raw_text: str = ""
    tokens: list[str] = field(default_factory=list)
    box: dict | None = None
    upscale: float = 1.0
    crop_image_path: str = ""
    response_path: str = ""
    error: str = ""
    elapsed_sec: float = 0.0


def crop_box_around_point(
    point: dict,
    image_width: int,
    image_height: int,
    *,
    left_ratio: float,
    right_ratio: float,
    half_height_ratio: float,
    min_left_px: int = 10,
    min_right_px: int = 10,
    min_half_height_px: int = 6,
) -> dict:
    """점을 감싸는 crop box 를 이미지 크기 대비 비율로 만든다 (경계 clamp 포함)."""
    half_h = max(min_half_height_px, int(image_height * half_height_ratio))
    left_pad = max(min_left_px, int(image_width * left_ratio))
    right_pad = max(min_right_px, int(image_width * right_ratio))
    return {
        "left": max(0, int(point["x"]) - left_pad),
        "top": max(0, int(point["y"]) - half_h),
        "right": min(image_width, int(point["x"]) + right_pad),
        "bottom": min(image_height, int(point["y"]) + half_h),
    }


def upscale_for_ocr(image, min_height_px: int, max_upscale: float):
    """작은 crop 을 OCR 가독 최소 높이까지 확대한다. (image, scale) 반환."""
    width, height = image.size
    if height <= 0 or height >= min_height_px:
        return image, 1.0
    scale = min(max_upscale, min_height_px / float(height))
    if scale <= 1.0:
        return image, 1.0
    resized = image.resize((max(1, int(width * scale)), max(1, int(height * scale))))
    return resized, scale


def tokens_from_text(raw_text: str) -> list[str]:
    """OCR 평문에서 공백/개행 기준 토큰을 뽑는다."""
    tokens: list[str] = []
    for line in (raw_text or "").splitlines():
        for token in line.split():
            cleaned = token.strip()
            if cleaned:
                tokens.append(cleaned)
    return tokens


def looks_like_id_token(token: str, *, min_len: int, max_len: int) -> bool:
    """토큰이 ID 모양인지 - 영숫자만 + 글자와 숫자를 **모두** 포함 + 길이 범위.

    장비 ID(`EQP123`, `AB12CD34`)와 사람 ID(`USR0001`)가 같은 모양이라 판정 규칙을
    공유한다. 길이 범위만 호출부가 정한다 - 장비 ID 와 사번은 자릿수가 다르고,
    장비 쪽은 env 로 튜닝 가능하기 때문이다.

    옆 컬럼 텍스트가 crop 에 걸려도 대부분 여기서 탈락한다: IP(10.1.2.3)와 시각
    (12:30:05)은 구두점 때문에 isalnum 실패, 'Status'/'Idle' 은 숫자 없음, 순수 카운트
    숫자는 글자 없음.

    **canonicalize 이전 원문**으로 판정해야 한다. canonicalize 는 S->5, I->1 처럼
    글자를 숫자로 눌러버려서 'Status' 가 '5TATU5' 가 되어 숫자를 가진 ID 처럼 보인다.
    """
    cleaned = (token or "").strip()
    if not cleaned or not cleaned.isalnum():
        return False
    if not (min_len <= len(cleaned) <= max_len):
        return False
    return any(ch.isdigit() for ch in cleaned) and any(ch.isalpha() for ch in cleaned)


def normalize_label(text: str) -> str:
    """라벨 비교용 정규화 - NFKC + casefold 후 영숫자만 남긴다.

    NFKC 는 전각 문자(ＳＴＯＰ)와 NFD 한글을 같은 형태로 맞춘다. 한글 음절은 isalnum 이
    True 라 국문 라벨도 그대로 통과한다.
    """
    text = unicodedata.normalize("NFKC", text or "").casefold()
    return "".join(ch for ch in text if ch.isalnum())


def _word_segments(raw_text: str) -> list[list[str]]:
    """OCR 원문을 '이어 붙여도 되는 단어 묶음' 들로 나눈다.

    줄바꿈과 구분 기호(| / : 괄호 등)는 경계다 - 그 너머의 단어와는 잇지 않는다.
    같은 묶음 안에서 공백으로만 떨어진 단어들만 이어 붙일 수 있다.
    """
    segments: list[list[str]] = []
    text = unicodedata.normalize("NFKC", raw_text or "")
    for line in text.splitlines():
        for chunk in _BOUNDARY_RE.split(line):
            words = [norm for norm in (normalize_label(w) for w in chunk.split()) if norm]
            if words:
                segments.append(words)
    return segments


def _count_span_matches(words: list[str], expected: str) -> int:
    """이어진 단어들을 붙인 값이 expected 와 정확히 같은 구간의 수."""
    count = 0
    for start in range(len(words)):
        joined = ""
        for word in words[start:]:
            joined += word
            if joined == expected:
                count += 1
            if len(joined) >= len(expected):
                break
    return count


def label_matches(raw_text: str, expected_label: str) -> bool:
    """OCR 원문에서 기대 라벨이 정확히 한 곳에만 보이는지.

    공백으로 이어진 단어들을 붙인 값이 라벨과 정확히 같아야 한다 - OCR 이 'Reset Alarm'
    을 두 단어로 읽어도 맞는다. 줄바꿈/구분 기호를 넘어서는 잇지 않는다. 포함 매칭은
    하지 않는다('AutoStop' 은 'Stop' 이 아니다). 단, 같은 줄의 이웃 단어는 막지 않는다
    ('Auto Stop' 은 'Stop' 과 맞는다). 같은 라벨이 두 곳 이상이면 어느 컨트롤인지 모르므로
    False. 확인이 안 되면 클릭하지 않는 쪽으로 실패한다.
    """
    expected = normalize_label(expected_label)
    if not expected:
        return False
    return sum(_count_span_matches(seg, expected) for seg in _word_segments(raw_text)) == 1


def read_text_near_point(
    image,
    box: dict,
    *,
    debug_image_dir,
    timestamp_tag: str,
    artifact_label: str,
    log_name: str = "label_verify",
    min_height_px: int = 72,
    max_upscale: float = 6.0,
    client: VLMClient | None = None,
) -> PointTextRead:
    """지정 box 를 잘라 OCR 로 읽는다 (좌표는 만들지 않는다)."""
    started_at = time.time()
    crop = crop_image(image, box)
    crop, upscale = upscale_for_ocr(crop, min_height_px, max_upscale)

    # 전송 바이트는 메모리에서 만든다. debug 파일은 그 바이트를 그대로 남긴 재현용 사본이다.
    buffer = io.BytesIO()
    (crop.convert("RGB") if crop.mode != "RGB" else crop).save(buffer, format="WEBP", quality=90)
    crop_bytes = buffer.getvalue()

    # crop 과 OCR 텍스트가 같은 접두어로 짝지어지도록 태그를 한 번만 정한다.
    timestamp_tag = timestamp_tag or time.strftime("%y%m%d_%H%M%S")
    crop_path = ""
    if debug_image_dir:
        crop_file = debug_image_path(
            debug_image_dir,
            f"{artifact_label}_crop.webp",
            model_name=OCR_SERVICE_SLUG,
            timestamp_tag=timestamp_tag,
        )
        try:
            crop_file.parent.mkdir(parents=True, exist_ok=True)
            crop_file.write_bytes(crop_bytes)
            crop_path = str(crop_file)
        except OSError as exc:
            print(f"[WARNING] debug crop 저장 실패: {exc}")

    ocr_client = client
    if ocr_client is None:
        try:
            ocr_client = VLMClient(
                service_slug=OCR_SERVICE_SLUG,
                timeout_sec=30.0,
                log_name=log_name,
            )
        except Exception as exc:
            print(f"[WARNING] 확인 OCR client 생성 실패: {exc}")
            return PointTextRead(
                ok=False,
                box=box,
                upscale=upscale,
                crop_image_path=crop_path,
                error=f"{type(exc).__name__}: {exc}",
                elapsed_sec=time.time() - started_at,
            )

    system_message, user_text = build_ocr_assist_prompt(*crop.size)
    try:
        response = ocr_client.chat_with_image_bytes(
            image_bytes=crop_bytes,
            system_message=system_message,
            user_text=user_text,
            image_mime="image/webp",
            temperature=0.0,
            max_tokens=OCR_MAX_TOKENS,
        )
    except Exception as exc:
        print(f"[WARNING] 확인 OCR 호출 실패: {exc}")
        return PointTextRead(
            ok=False,
            box=box,
            upscale=upscale,
            crop_image_path=crop_path,
            error=f"{type(exc).__name__}: {exc}",
            elapsed_sec=time.time() - started_at,
        )

    raw_text = (response.text or "").strip()
    response_path = ""
    if debug_image_dir:
        response_file = debug_image_path(
            debug_image_dir,
            f"{artifact_label}_ocr.txt",
            model_name=OCR_SERVICE_SLUG,
            timestamp_tag=timestamp_tag,
        )
        try:
            save_debug_text(response_file, raw_text)
            response_path = str(response_file)
        except OSError as exc:
            # 이미 비용을 낸 OCR 결과는 버리지 않는다.
            print(f"[WARNING] debug OCR 텍스트 저장 실패: {exc}")

    return PointTextRead(
        ok=True,
        raw_text=raw_text,
        tokens=tokens_from_text(raw_text),
        box=box,
        upscale=upscale,
        crop_image_path=crop_path,
        response_path=response_path,
        elapsed_sec=time.time() - started_at,
    )


__all__ = [
    "PointTextRead",
    "crop_box_around_point",
    "label_matches",
    "looks_like_id_token",
    "normalize_label",
    "read_text_near_point",
    "tokens_from_text",
    "upscale_for_ocr",
]
