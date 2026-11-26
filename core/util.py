"""여러 계층이 같이 쓰는 작은 도구: crop, debug 파일 저장, VLM 호출 기록."""

import json
import os
import re
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
# 셸 env > 기본값. 모델 평가는 이 파일(vlm_calls.jsonl)의 latency/token 을 집계해서 한다.
LOG_DIR = Path(os.environ.get("ARC_LOG_DIR", REPO_ROOT / "logs"))
_TIMESTAMP_PREFIX = re.compile(r"^\d{6}_\d{6}_")
_RESPONSE_LOG_CHARS = 500


def crop_image(image, crop_box: dict):
    """crop box(left/top/right/bottom) 기준으로 이미지를 잘라낸다."""
    return image.crop(
        (crop_box["left"], crop_box["top"], crop_box["right"], crop_box["bottom"])
    )


def debug_image_path(
    debug_dir,
    filename: str,
    model_name: str | None = None,
    timestamp_tag: str | None = None,
) -> Path:
    """`<debug_dir>/<model_name>/<타임스탬프>_<filename>` 경로를 반환한다."""
    name = Path(filename).name
    if not _TIMESTAMP_PREFIX.match(name):
        tag = str(timestamp_tag).strip() if timestamp_tag else time.strftime("%y%m%d_%H%M%S")
        name = f"{tag}_{name}"
    return Path(debug_dir) / (model_name or "") / Path(filename).with_name(name)


def save_debug_text(path: Path, text: str) -> None:
    """디버그 텍스트 파일을 저장한다."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def log_vlm_call(*, response_text: str = "", **fields) -> None:
    """VLM 호출 1건을 `logs/vlm_calls.jsonl` 에 한 줄로 남긴다.

    기록 실패가 호출 자체를 깨면 안 되므로 OSError 는 삼킨다.
    """
    record = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"), **fields}
    if response_text:
        record["response_text"] = response_text[:_RESPONSE_LOG_CHARS]
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with open(LOG_DIR / "vlm_calls.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
    except OSError as exc:
        print(f"[WARNING] VLM 호출 기록 실패: {exc}")
