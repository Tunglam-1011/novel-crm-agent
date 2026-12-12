"""OpenAI-compatible async LLM client with JSON extraction, Pydantic validation, and repair retry."""

from __future__ import annotations

import inspect
import json
import re
from typing import Any, Callable, Optional, Type, TypeVar

from openai import APIConnectionError, APIStatusError, APITimeoutError, AsyncOpenAI, BadRequestError
from pydantic import BaseModel, ValidationError

from backend.config import ImageSettings, LLMSettings

T = TypeVar("T", bound=BaseModel)


class LLMClientError(Exception):
    """Domain exception mapped to clean HTTP error responses."""

    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class MissingAPIKeyError(LLMClientError):
    """Raised when live model invocation is requested without a configured API key."""

    def __init__(self, message: str | None = None) -> None:
        super().__init__(
            message
            or "未检测到有效的大模型 API Key。请在项目根目录配置 .env，或点击右上角“设置”填入兼容 OpenAI 协议的 Key，也可点击“使用演示数据体验”。",
            status_code=400,
        )


def extract_json_text(raw_text: str) -> str:
    """Strip reasoning tags/markdown fences and extract the primary JSON object."""
    cleaned = re.sub(r"<think>.*?</think>", "", raw_text or "", flags=re.DOTALL).strip()

    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.DOTALL | re.IGNORECASE)
    if fence_match:
        return fence_match.group(1).strip()

    start = cleaned.find("{")
    if start == -1:
        raise ValueError("模型返回内容中未找到 JSON 对象。")

    depth = 0
    in_string = False
    escaped = False
    for idx in range(start, len(cleaned)):
        ch = cleaned[idx]
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_string:
            escaped = True
            continue
        if ch == '"':
            in_string = not in_string
            continue
        if not in_string:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return cleaned[start : idx + 1]

    end = cleaned.rfind("}")
    if end > start:
        return cleaned[start : end + 1]
    raise ValueError("模型返回的 JSON 大括号未闭合。")


def _escape_inner_quotes(raw_json: str) -> str:
    """Escape unescaped double quotes and raw newlines inside JSON string values while preserving valid delimiters."""
    out: list[str] = []
    in_string = False
    escaped = False
    string_prev_non_ws = ""
    last_non_ws = ""
    length = len(raw_json)
    for idx, ch in enumerate(raw_json):
        if escaped:
            out.append(ch)
            escaped = False
            continue
        if ch == "\\" and in_string:
            out.append(ch)
            escaped = True
            continue
        if in_string and ch == "\n":
            out.append("\\n")
            continue
        if in_string and ch == "\r":
            continue
        if ch == '"':
            if not in_string:
                in_string = True
                string_prev_non_ws = last_non_ws
                out.append(ch)
            else:
                # Look ahead to see if this quote validly closes the JSON string.
                j = idx + 1
                while j < length and raw_json[j] in " \t\r\n":
                    j += 1
                next_ch = raw_json[j] if j < length else ""
                is_closing = False
                if next_ch in {"}", "]", ""}:
                    is_closing = True
                elif next_ch == ":":
                    is_closing = string_prev_non_ws in {"{", ","}
                elif next_ch == ",":
                    k = j + 1
                    while k < length and raw_json[k] in " \t\r\n":
                        k += 1
                    after_comma = raw_json[k] if k < length else ""
                    is_closing = after_comma in {'"', "{", "[", "-", "t", "f", "n", "}", "]"} or after_comma.isdigit()
                if is_closing:
                    in_string = False
                    last_non_ws = '"'
                    out.append(ch)
                else:
                    out.append('\\"')
            continue
        if not in_string and ch not in " \t\r\n":
            last_non_ws = ch
        out.append(ch)
    return "".join(out)


def parse_and_validate(raw_text: str, response_model: Type[T]) -> T:
    """Extract JSON from raw LLM output and validate it against a Pydantic model."""
    json_str = extract_json_text(raw_text)
    try:
        payload = json.loads(json_str)
    except json.JSONDecodeError:
        cleaned = re.sub(r",\s*([}\]])", r"\1", json_str)
        cleaned = _escape_inner_quotes(cleaned)
        payload = json.loads(cleaned)
    return response_model.model_validate(payload)


ClientFactory = Callable[[LLMSettings], Any]


def _default_client_factory(settings: LLMSettings | ImageSettings) -> AsyncOpenAI:
    return AsyncOpenAI(
        api_key=settings.api_key,
        base_url=settings.base_url,
        timeout=settings.timeout_seconds,
        max_retries=1,
    )


async def _close_client(client: Any) -> None:
    """Close an AsyncOpenAI or mock client cleanly before the event loop shuts down."""
    close_fn = getattr(client, "close", None)
    if callable(close_fn):
        res = close_fn()
        if inspect.isawaitable(res):
            await res


def _raise_connectivity_error(exc: Exception, base_url: str) -> None:
    """Translate OpenAI transport or HTTP errors into user-readable LLMClientError."""
    if isinstance(exc, APITimeoutError):
        raise LLMClientError("连接测试超时，请检查 API 地址或网络。", status_code=504) from exc
    if isinstance(exc, APIConnectionError):
        raise LLMClientError(f"无法连接 {base_url}，请检查 URL 或本地代理。", status_code=502) from exc
    if isinstance(exc, APIStatusError):
        raise LLMClientError(f"模型接口校验失败（HTTP {exc.status_code}）：{exc.message}", status_code=400) from exc
    raise exc


async def _request_completion(
    client: Any,
    settings: LLMSettings,
    messages: list[dict[str, str]],
    temperature: float,
    max_tokens: Optional[int] = None,
) -> str:
    """Execute chat completion with automatic fallback if json_object response_format is unsupported."""
    kwargs: dict[str, Any] = {
        "model": settings.model,
        "messages": messages,
        "temperature": temperature,
        "response_format": {"type": "json_object"},
    }
    if max_tokens is not None:
        kwargs["max_tokens"] = max_tokens
    try:
        response = await client.chat.completions.create(**kwargs)
    except BadRequestError as exc:
        err_lower = str(exc).lower()
        if "response_format" in err_lower or "json_object" in err_lower or "unsupported" in err_lower:
            kwargs.pop("response_format", None)
            response = await client.chat.completions.create(**kwargs)
        else:
            raise LLMClientError(f"模型请求参数被拒绝：{exc}", status_code=400) from exc
    except APITimeoutError as exc:
        raise LLMClientError("模型响应超时，请稍后重试或调大超时配置。", status_code=504) from exc
    except APIConnectionError as exc:
        raise LLMClientError(f"无法连接到模型服务（{settings.base_url}），请检查网络或代理设置。", status_code=502) from exc
    except APIStatusError as exc:
        raise LLMClientError(f"模型服务返回错误（HTTP {exc.status_code}）：{exc.message}", status_code=502) from exc

    if not response.choices:
        raise LLMClientError("模型未返回任何候选内容。", status_code=502)
    content = response.choices[0].message.content
    if not content:
        raise LLMClientError("模型返回内容为空。", status_code=502)
    return content


async def generate_structured(
    system_prompt: str,
    user_prompt: str,
    response_model: Type[T],
    settings: LLMSettings,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
    client_factory: ClientFactory = _default_client_factory,
) -> T:
    """Call OpenAI-compatible model and validate structured JSON output with 1 auto-repair retry."""
    if not settings.is_configured:
        raise MissingAPIKeyError()

    client = client_factory(settings)
    chosen_temp = settings.temperature if temperature is None else temperature
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    try:
        raw_output = await _request_completion(client, settings, messages, chosen_temp, max_tokens=max_tokens)
        try:
            return parse_and_validate(raw_output, response_model)
        except (ValueError, json.JSONDecodeError, ValidationError) as first_err:
            repair_prompt = (
                "你上一次返回的 JSON 无法通过结构校验，错误如下：\n"
                f"{first_err}\n\n"
                "请严格修复上述字段类型或缺失键，仅输出一个合法的纯 JSON 对象，不要包含 markdown 代码块或任何解释。"
            )
            repair_messages = [
                *messages,
                {"role": "assistant", "content": raw_output},
                {"role": "user", "content": repair_prompt},
            ]
            repaired_output = await _request_completion(client, settings, repair_messages, 0.2, max_tokens=max_tokens)
            try:
                return parse_and_validate(repaired_output, response_model)
            except (ValueError, json.JSONDecodeError, ValidationError) as second_err:
                raise LLMClientError(
                    f"模型连续两次未返回符合要求的 JSON 结构：{second_err}",
                    status_code=502,
                ) from second_err
    finally:
        await _close_client(client)


async def test_connection(
    settings: LLMSettings,
    client_factory: ClientFactory = _default_client_factory,
) -> str:
    """Perform a minimal connectivity verification call against the configured provider."""
    if not settings.is_configured:
        raise MissingAPIKeyError()

    client = client_factory(settings)
    try:
        response = await client.chat.completions.create(
            model=settings.model,
            messages=[{"role": "user", "content": "请只回复 OK"}],
            max_tokens=16,
            temperature=0,
        )
        text = (response.choices[0].message.content or "").strip() if response.choices else ""
        return text or "OK"
    except (APITimeoutError, APIConnectionError, APIStatusError) as exc:
        _raise_connectivity_error(exc, settings.base_url)
    finally:
        await _close_client(client)


async def test_image_connection(
    settings: ImageSettings,
    client_factory: ClientFactory = _default_client_factory,
) -> str:
    """Verify API reachability and auth for the reserved Phase 2 OpenAI Images endpoint without billing."""
    if not settings.is_configured:
        raise MissingAPIKeyError(
            "未检测到有效的生图 API Key。请在右上角“设置 -> 生图接口”填写 Key，或在 .env 中配置 IMAGE_API_KEY。"
        )

    client = client_factory(settings)
    try:
        model_info = await client.models.retrieve(settings.model)
        model_id = getattr(model_info, "id", settings.model) or settings.model
        return f"模型 {model_id} 可访问（规格 {settings.size} / {settings.quality}）"
    except APIStatusError as exc:
        if exc.status_code in (404, 405):
            try:
                listed = await client.models.list()
                data = getattr(listed, "data", None) or []
                ids = [getattr(m, "id", "") for m in data if getattr(m, "id", None)]
                if ids:
                    if settings.model in ids:
                        return f"模型 {settings.model} 可访问（规格 {settings.size} / {settings.quality}）"
                    preview = ", ".join(ids[:10])
                    raise LLMClientError(
                        f"当前生图接口不支持模型 {settings.model}，可用模型：{preview}",
                        status_code=400,
                    )
                return f"接口鉴权通过（生图阶段将按模型 {settings.model} 请求）"
            except (APITimeoutError, APIConnectionError, APIStatusError) as fallback_exc:
                _raise_connectivity_error(fallback_exc, settings.base_url)
        _raise_connectivity_error(exc, settings.base_url)
    except (APITimeoutError, APIConnectionError) as exc:
        _raise_connectivity_error(exc, settings.base_url)
    finally:
        await _close_client(client)
