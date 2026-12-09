"""Unit tests for JSON extraction, structured validation, fallback, and repair retries."""

import asyncio
from types import SimpleNamespace
import httpx
from openai import APIStatusError, BadRequestError
import pytest

from backend.config import ImageSettings, LLMSettings
from backend import llm_client
from backend.llm_client import LLMClientError, MissingAPIKeyError, extract_json_text, generate_structured
from backend.schemas import PanelLLMOutput


class _FakeCompletions:
    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = []

    async def create(self, **kwargs):
        self.calls.append(kwargs)
        next_item = self._responses.pop(0)
        if isinstance(next_item, Exception):
            raise next_item
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=next_item))]
        )


def _fake_factory(completions):
    def _build(_settings):
        return SimpleNamespace(chat=SimpleNamespace(completions=completions))

    return _build


def test_extract_json_strips_think_and_markdown_fences():
    raw = (
        "<think>先分析一下 JSON 结构 {ignore: this}</think>\n"
        "```json\n"
        '{"panel_index": 1, "title": "测试{标题}", "hook_role": "开场", '
        '"shot_type": "中景", "emotion": "冷冽", "action_description": "推门而入", '
        '"dialogue_caption": "他说：\\"来了\\"", "image_prompt": "q版, 无文字"}\n'
        "```\n说明文字。"
    )
    extracted = extract_json_text(raw)
    assert extracted.startswith("{")
    assert extracted.endswith("}")
    assert '"panel_index": 1' in extracted


def test_generate_structured_missing_key_raises():
    settings = LLMSettings(
        base_url="https://api.deepseek.com/v1",
        api_key="your_api_key_here",
        model="deepseek-chat",
        temperature=0.6,
        timeout_seconds=30.0,
    )
    with pytest.raises(MissingAPIKeyError):
        asyncio.run(generate_structured("sys", "usr", PanelLLMOutput, settings))


def test_generate_structured_fallback_and_repair_retry():
    settings = LLMSettings(
        base_url="https://api.deepseek.com/v1",
        api_key="sk-test-123",
        model="deepseek-chat",
        temperature=0.6,
        timeout_seconds=30.0,
    )
    req = httpx.Request("POST", "https://api.deepseek.com/v1/chat/completions")
    resp = httpx.Response(400, request=req)
    bad_req_err = BadRequestError("response_format json_object is unsupported", response=resp, body=None)

    invalid_json_first = '{"panel_index": 1, "title": "缺字段"}'
    valid_json_second = (
        '{"panel_index": 1, "title": "红烛惊醒", "hook_role": "开场信息差", '
        '"shot_type": "中景", "emotion": "冷冽", "action_description": "睁眼看穿茶汤", '
        '"dialogue_caption": "这一世我绝不喝这杯茶", "image_prompt": "chibi ancient, no text"}'
    )
    completions = _FakeCompletions([bad_req_err, invalid_json_first, valid_json_second])

    result = asyncio.run(
        generate_structured(
            "sys",
            "usr",
            PanelLLMOutput,
            settings,
            client_factory=_fake_factory(completions),
        )
    )

    assert result.panel_index == 1
    assert result.title == "红烛惊醒"
    # Call 1 failed on response_format, Call 2 fell back without response_format, Call 3 repaired JSON
    assert len(completions.calls) == 3
    assert "response_format" in completions.calls[0]
    assert "response_format" not in completions.calls[1]


def test_image_connection_retrieve_and_404_fallback():
    missing = ImageSettings(
        base_url="https://api.openai.com/v1",
        api_key="your_image_api_key_here",
        model="gpt-image-1",
        size="1024x1024",
        quality="medium",
        timeout_seconds=30.0,
    )
    with pytest.raises(MissingAPIKeyError):
        asyncio.run(llm_client.test_image_connection(missing))

    active = ImageSettings(
        base_url="https://api.openai.com/v1",
        api_key="sk-img-test",
        model="gpt-image-1",
        size="1024x1536",
        quality="high",
        timeout_seconds=30.0,
    )

    class _OkModels:
        async def retrieve(self, model_name):
            return SimpleNamespace(id=model_name)

        async def list(self):
            return SimpleNamespace(data=[])

    reply_ok = asyncio.run(
        llm_client.test_image_connection(active, client_factory=lambda _s: SimpleNamespace(models=_OkModels()))
    )
    assert "gpt-image-1" in reply_ok
    assert "1024x1536" in reply_ok

    req = httpx.Request("GET", "https://api.openai.com/v1/models/gpt-image-1")
    resp = httpx.Response(404, request=req)
    not_found = APIStatusError("not found", response=resp, body=None)

    class _FallbackModels:
        def __init__(self):
            self.list_called = False

        async def retrieve(self, _model_name):
            raise not_found

        async def list(self):
            self.list_called = True
            return SimpleNamespace(data=[])

    models_obj = _FallbackModels()
    reply_fallback = asyncio.run(
        llm_client.test_image_connection(active, client_factory=lambda _s: SimpleNamespace(models=models_obj))
    )
    assert models_obj.list_called is True
    assert "接口鉴权通过" in reply_fallback

    class _ListedModelsMismatch:
        async def retrieve(self, _model_name):
            raise not_found

        async def list(self):
            return SimpleNamespace(
                data=[SimpleNamespace(id="gpt-image-2.5"), SimpleNamespace(id="gpt-image-2.6")]
            )

    with pytest.raises(LLMClientError) as mismatch_err:
        asyncio.run(
            llm_client.test_image_connection(
                active,
                client_factory=lambda _s: SimpleNamespace(models=_ListedModelsMismatch()),
            )
        )
    assert mismatch_err.value.status_code == 400
    assert "gpt-image-2.5" in mismatch_err.value.message
