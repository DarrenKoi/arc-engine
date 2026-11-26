"""VLM 서비스 레지스트리와 접속 설정."""

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv

    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False


VLM_DIR = Path(__file__).resolve().parent
VLM_DOTENV_PATH = VLM_DIR / ".env"
COMMON_LLM_API_KEY_ENV = "COMMON_LLM_API_KEY"
# /api/vlm_serve 프록시 키 - GPU 서버 site.env 의 VLLM_API_KEY 와 같은 값 (위 .env 에 두면 된다).
VLLM_API_KEY_ENV = "VLLM_API_KEY"

# 집(사외) 전용 키 파일. 회사 VLM 에 닿지 않는 곳에서는 OpenRouter 로 대신한다.
HOME_DOTENV_PATH = VLM_DIR.parent.parent / ".env_home"
OPENROUTER_API_KEY_ENV = "OPENROUTER_API_KEY"
HF_TOKEN_ENV = "HF_TOKEN"

if DOTENV_AVAILABLE:
    for _dotenv_path in (VLM_DOTENV_PATH, HOME_DOTENV_PATH):
        if _dotenv_path.is_file():
            load_dotenv(_dotenv_path)


@dataclass(frozen=True)
class VLMServiceEntry:
    """VLM 서비스 하나의 정의."""

    route_slug: str
    display_name: str
    model_name: str
    api_url: str
    enabled: bool = True
    connection_mode: str = "proxy"
    prefer_stream: bool = False
    # 비어 있으면 connection_mode 기준 기본 키(proxy=VLLM_API_KEY, direct=회사 LLM 키)를 쓴다.
    api_key_env: str = ""


# 사내 주소는 코드에 두지 않는다 - core/vlm/.env 의 FLASK_API_BASE_URL / COMPANY_LLM_BASE_URL.
DEFAULT_FLASK_API_BASE_URL = os.getenv("FLASK_API_BASE_URL", "").strip()
DEFAULT_COMPANY_LLM_BASE_URL = os.getenv("COMPANY_LLM_BASE_URL", "").strip()
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
HF_ROUTER_BASE_URL = "https://router.huggingface.co/v1"

KIMI_K2_6_MODEL_NAME = "Kimi-K2.6"
GLM_5_2_MODEL_NAME = "GLM-5.2"
MAI_UI_MODEL_NAME = "mai-ui-8b"
QWEN3_8_27B_MODEL_NAME = "qwen3.8-27b"
PADDLEOCR_VL_1_5_MODEL_NAME = "paddleocr-vl-1.5"

KIMI_K2_6_API_URL = DEFAULT_COMPANY_LLM_BASE_URL
GLM_5_2_API_URL = DEFAULT_COMPANY_LLM_BASE_URL
MAI_UI_API_URL = f"{DEFAULT_FLASK_API_BASE_URL}/vlm_serve/mai-ui"
QWEN3_8_27B_API_URL = f"{DEFAULT_FLASK_API_BASE_URL}/vlm_serve/qwen3.8-27b"
PADDLEOCR_VL_1_5_API_URL = f"{DEFAULT_FLASK_API_BASE_URL}/vlm_serve/paddleocr-vl-1.5"

DEFAULT_SCREEN_ANALYSIS_SERVICE = "mai-ui"
DEFAULT_SCREEN_ANALYSIS_MODEL_NAME = MAI_UI_MODEL_NAME
DEFAULT_MAIN_TABS_SERVICE = "mai-ui"
DEFAULT_MAIN_TABS_MODEL_NAME = MAI_UI_MODEL_NAME
DEFAULT_OCR_SERVICE = "paddleocr-vl-1.5"
DEFAULT_OCR_MODEL_NAME = PADDLEOCR_VL_1_5_MODEL_NAME

ALL_VLM_SERVICES: list[VLMServiceEntry] = [
    VLMServiceEntry(
        "kimi-k2.6",
        "Kimi-K2.6",
        KIMI_K2_6_MODEL_NAME,
        KIMI_K2_6_API_URL,
        enabled=True,
        connection_mode="direct",
    ),
    VLMServiceEntry(
        "glm-5.2",
        "GLM-5.2",
        GLM_5_2_MODEL_NAME,
        GLM_5_2_API_URL,
        enabled=True,
        connection_mode="direct",
    ),
    VLMServiceEntry(
        "mai-ui",
        "MAI-UI-8B",
        MAI_UI_MODEL_NAME,
        MAI_UI_API_URL,
    ),
    VLMServiceEntry(
        "paddleocr-vl-1.5",
        "PaddleOCR-VL-1.5",
        PADDLEOCR_VL_1_5_MODEL_NAME,
        PADDLEOCR_VL_1_5_API_URL,
    ),
    # 범용 추론/멀티모달 (GPU 1 단독, 262k 컨텍스트). grounding/OCR 기본값이 아니다 -
    # 명시적으로 이 slug 을 고른 호출만 여기로 간다.
    # [주의] 이 모델은 thinking 이 기본 on 이고, 지금 클라이언트는 요청에
    # temperature/max_tokens/frequency_penalty/stream 만 싣는다 - chat_template_kwargs 로
    # enable_thinking=false 를 보낼 방법이 없다. 짧은 max_tokens 로 부르면 답 대신
    # 사고 과정으로 예산을 다 쓸 수 있다. 짧은 응답 용도로 쓰려면 클라이언트에
    # chat_template_kwargs 지원을 먼저 넣을 것.
    VLMServiceEntry(
        "qwen3.8-27b",
        "Qwen3.8-27B",
        QWEN3_8_27B_MODEL_NAME,
        QWEN3_8_27B_API_URL,
    ),
    # --- OpenRouter (집 전용, slug 접두 `or-`). 모델 id 는 2026-11-27 /api/v1/models 에서 확인.
    # mai-ui / paddleocr-vl 은 OpenRouter 에 없다 - ui-tars 가 GUI grounding 대역,
    # qwen3-vl-8b 가 소형 범용 VLM 대역이다. 좌표 형식은 모델마다 다르니 그대로 믿지 말 것.
    *[
        VLMServiceEntry(
            slug,
            display,
            model,
            OPENROUTER_BASE_URL,
            connection_mode="direct",
            api_key_env=OPENROUTER_API_KEY_ENV,
        )
        for slug, display, model in (
            ("or-qwen3.8-27b", "Qwen3.8-27B (OpenRouter)", "qwen/qwen3.8-27b"),
            ("or-kimi-k2.6", "Kimi-K2.6 (OpenRouter)", "moonshotai/kimi-k2.6"),
            ("or-ui-tars-1.5-7b", "UI-TARS-1.5-7B (OpenRouter)", "bytedance/ui-tars-1.5-7b"),
            ("or-qwen3-vl-8b", "Qwen3-VL-8B (OpenRouter)", "qwen/qwen3-vl-8b-instruct"),
        )
    ],
    # --- Hugging Face 라우터 (집 전용, slug 접두 `hf-`). 부를 수 있는 모델의 기준은
    # `GET {router}/models` 목록이다 (2026-11-27: 108개, GUI 전용은 UI-TARS 하나).
    # hub 검색의 `inference_provider=all` 필터는 믿지 말 것 - 거기 나온 UI-Venus-2-9B 가
    # 실제 호출에서는 400 model_not_supported 였다. MAI-UI / GUI-Owl / PaddleOCR-VL 도 없다.
    *[
        VLMServiceEntry(
            slug,
            display,
            model,
            HF_ROUTER_BASE_URL,
            connection_mode="direct",
            api_key_env=HF_TOKEN_ENV,
        )
        for slug, display, model in (
            ("hf-ui-tars-1.5-7b", "UI-TARS-1.5-7B (HF)", "ByteDance-Seed/UI-TARS-1.5-7B"),
        )
    ],
]

_SERVICE_MAP: dict[str, VLMServiceEntry] = {service.route_slug: service for service in ALL_VLM_SERVICES}


def get_service_by_slug(slug: str) -> VLMServiceEntry | None:
    """route_slug 으로 서비스를 찾는다."""
    return _SERVICE_MAP.get(slug)


def _build_proxy_url(flask_base_url: str, service_slug: str) -> str:
    """Flask base URL 에서 service proxy base URL 을 구성한다."""
    base_url = flask_base_url.rstrip("/")
    if not base_url:
        return ""

    service_path = f"/api/vlm_serve/{service_slug}"
    if base_url.endswith(service_path):
        return base_url
    if base_url.endswith("/api/vlm_serve"):
        return f"{base_url}/{service_slug}"
    if base_url.endswith("/api"):
        return f"{base_url}/vlm_serve/{service_slug}"
    return f"{base_url}{service_path}"


def resolve_service_proxy_url(
    service_slug: str,
    *,
    flask_base_url: str | None = None,
) -> str:
    """service slug 기준 proxy base URL 을 반환한다."""
    service_entry = get_service_by_slug(service_slug)
    if service_entry is None:
        return ""
    if service_entry.connection_mode == "direct":
        return service_entry.api_url.rstrip("/")

    base_url = (flask_base_url or DEFAULT_FLASK_API_BASE_URL).rstrip("/")
    if not base_url or base_url == DEFAULT_FLASK_API_BASE_URL.rstrip("/"):
        return service_entry.api_url.rstrip("/")
    return _build_proxy_url(base_url, service_slug)


def resolve_company_llm_api_key() -> str:
    """회사 공용 direct LLM API key 를 반환한다."""
    return os.getenv(COMMON_LLM_API_KEY_ENV, "").strip()


def resolve_service_api_key(service_slug: str, default: str = "") -> str:
    """service slug 별 API key 를 반환한다.

    direct 는 회사 공용 LLM 키, proxy(/api/vlm_serve) 는 GPU 서버 site.env 의 VLLM_API_KEY 와
    같은 값이다. 서버가 키를 비워 두면 프록시가 열려 있으므로 빈 값이어도 동작한다.
    """
    service_entry = get_service_by_slug(service_slug)
    if service_entry is None:
        return default
    if service_entry.api_key_env:
        return os.getenv(service_entry.api_key_env, "").strip() or default
    if service_entry.connection_mode == "direct":
        return resolve_company_llm_api_key() or default
    return os.getenv(VLLM_API_KEY_ENV, "").strip() or default


__all__ = [
    "ALL_VLM_SERVICES",
    "DEFAULT_COMPANY_LLM_BASE_URL",
    "DEFAULT_FLASK_API_BASE_URL",
    "DEFAULT_MAIN_TABS_MODEL_NAME",
    "DEFAULT_MAIN_TABS_SERVICE",
    "DEFAULT_OCR_MODEL_NAME",
    "DEFAULT_OCR_SERVICE",
    "DEFAULT_SCREEN_ANALYSIS_MODEL_NAME",
    "DEFAULT_SCREEN_ANALYSIS_SERVICE",
    "VLMServiceEntry",
    "get_service_by_slug",
    "resolve_service_api_key",
    "resolve_service_proxy_url",
]
