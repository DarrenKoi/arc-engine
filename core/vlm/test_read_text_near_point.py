"""read_text_near_point 가 OCR 요청을 어떤 바이트로 보내는지 확인한다 (VLM 없이 돈다)."""

import io
from types import SimpleNamespace

from PIL import Image

from core.vlm.label_verify import read_text_near_point


class FakeOCRClient:
    """보낸 요청을 기록하고 고정 텍스트를 돌려주는 가짜 OCR client."""

    def __init__(self, text: str):
        self.text = text
        self.calls: list[dict] = []

    def chat_with_image_bytes(self, **kwargs):
        """요청 인자를 기록한다."""
        self.calls.append(kwargs)
        return SimpleNamespace(text=self.text)


def test_sends_in_memory_webp_without_debug_dir() -> None:
    """debug 저장을 꺼도 메모리에서 만든 WebP 로 요청하고 결과를 읽는다."""
    image = Image.new("RGB", (400, 200), "white")
    client = FakeOCRClient("Reset Alarm")

    result = read_text_near_point(
        image,
        {"left": 100, "top": 50, "right": 300, "bottom": 150},
        debug_image_dir=None,
        timestamp_tag="t",
        artifact_label="btn",
        client=client,
    )

    assert result.ok, result.error
    assert result.tokens == ["Reset", "Alarm"]
    assert len(client.calls) == 1
    sent = client.calls[0]
    assert sent["image_mime"] == "image/webp"
    assert Image.open(io.BytesIO(sent["image_bytes"])).format == "WEBP"
