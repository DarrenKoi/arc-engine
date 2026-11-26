"""VLM 요청별 토큰 사용량을 확인한다."""

import json
from unittest.mock import Mock

import pytest
import requests

from core.vlm.vlm_client import ChatTextRequest, OpenAICompatibleVLMClient


def test_failed_request_clears_previous_token_usage(monkeypatch):
    """요청이 실패하면 직전 성공 요청의 토큰 사용량이 남지 않는다."""
    usage = {"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5}
    response = requests.Response()
    response.status_code = 200
    response._content = json.dumps(
        {"choices": [{"message": {"content": "응답"}}], "usage": usage}
    ).encode("utf-8")
    post = Mock(side_effect=[response, requests.RequestException("요청 실패")])
    monkeypatch.setattr(requests, "post", post)

    client = OpenAICompatibleVLMClient("https://example.invalid/v1")
    request = ChatTextRequest(model="test-model", system_message="", user_text="질문")

    assert client.chat_text(request) == "응답"
    assert client.last_token_usage == usage

    with pytest.raises(requests.RequestException, match="요청 실패"):
        client.chat_text(request)

    assert client.last_token_usage == {}
