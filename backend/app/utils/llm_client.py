"""
LLM client (OpenAI-compatible API).
Serial throttling + retries on 429 to avoid hammering the provider.
"""

import json
import re
import random
import time
import threading
from typing import Optional, Dict, Any, List

from openai import OpenAI, RateLimitError, APIStatusError, APIConnectionError, APITimeoutError

from ..config import Config

_llm_gate = threading.Lock()
_last_llm_monotonic = 0.0


def _respect_llm_throttle() -> None:
    """Minimum spacing between outbound LLM requests (process-wide)."""
    global _last_llm_monotonic
    interval = max(0.0, Config.LLM_MIN_REQUEST_INTERVAL_SEC)
    with _llm_gate:
        now = time.monotonic()
        gap = now - _last_llm_monotonic
        if gap < interval:
            time.sleep(interval - gap)
        _last_llm_monotonic = time.monotonic()


def _retry_delay_seconds(attempt: int, exc: BaseException) -> float:
    """Exponential backoff with jitter; honor Retry-After when present."""
    base = Config.LLM_RETRY_BASE_DELAY_SEC
    cap = Config.LLM_RETRY_MAX_DELAY_SEC
    delay = min(cap, base * (2 ** attempt))
    ra = None
    resp = getattr(exc, "response", None)
    if resp is not None:
        ra = resp.headers.get("retry-after")
    if ra is not None:
        try:
            delay = max(delay, float(ra))
        except ValueError:
            pass
    hint = _openai_rate_limit_retry_hint_sec(exc)
    if hint > 0:
        delay = max(delay, hint)
    jitter = random.uniform(0.0, min(2.0, delay * 0.15))
    return min(cap, delay + jitter)


def _openai_rate_limit_retry_hint_sec(exc: BaseException) -> float:
    """Parse 'Please try again in 240ms' (and similar) from OpenAI 429 bodies."""
    chunks: List[str] = [str(exc)]
    for attr in ("message", "body", "_message"):
        v = getattr(exc, attr, None)
        if v is not None:
            chunks.append(str(v))
    resp = getattr(exc, "response", None)
    if resp is not None:
        try:
            ct = resp.json()
            chunks.append(json.dumps(ct))
        except Exception:
            pass
    text = "\n".join(chunks)
    m = re.search(r"try again in (\d+(?:\.\d+)?)\s*ms", text, re.IGNORECASE)
    if m:
        return max(float(m.group(1)) / 1000.0, 0.05)
    m = re.search(r"try again in (\d+(?:\.\d+)?)\s*s(?:ec(?:ond)?s?)?", text, re.IGNORECASE)
    if m:
        return max(float(m.group(1)), 0.05)
    return 0.0


def _pace_after_completion_usage(usage: Any) -> None:
    """
    Sleep so average TPM stays near LLM_TARGET_TPM (sliding-window burst control).

    Delay ≈ (total_tokens / target_tpm) * 60 * factor seconds after a successful call.
    """
    target = float(Config.LLM_TARGET_TPM)
    if target <= 0:
        return
    total: Optional[int] = None
    if usage is not None:
        total = getattr(usage, "total_tokens", None)
    if not total or total < 1:
        total = int(Config.LLM_FALLBACK_TOKENS_PER_CALL)
    factor = max(0.0, float(Config.LLM_TPM_PACE_FACTOR))
    delay = (float(total) / target) * 60.0 * factor
    cap = float(Config.LLM_TPM_MAX_PACE_SEC)
    if cap > 0:
        delay = min(delay, cap)
    if delay > 0.002:
        time.sleep(delay)


class LLMClient:
    """OpenAI-compatible chat client with throttle + 429 backoff."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or Config.LLM_API_KEY
        self.base_url = base_url or Config.LLM_BASE_URL
        self.model = model or Config.LLM_MODEL_NAME

        if not self.api_key:
            raise ValueError("LLM_API_KEY is not configured")

        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def _create_completion(self, **kwargs: Any):
        return self.client.chat.completions.create(**kwargs)

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
        response_format: Optional[Dict] = None,
    ) -> str:
        kwargs: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if response_format:
            kwargs["response_format"] = response_format

        retry_exc: BaseException
        for attempt in range(Config.LLM_MAX_RETRIES):
            _respect_llm_throttle()
            try:
                response = self._create_completion(**kwargs)
                content = response.choices[0].message.content or ""
                content = re.sub(
                    r"<redacted_thinking>[\s\S]*?</redacted_thinking>",
                    "",
                    content,
                ).strip()
                _pace_after_completion_usage(getattr(response, "usage", None))
                return content
            except RateLimitError as e:
                retry_exc = e
            except APIStatusError as e:
                if getattr(e, "status_code", None) == 429:
                    retry_exc = e
                else:
                    raise
            except (APIConnectionError, APITimeoutError) as e:
                retry_exc = e

            if attempt + 1 >= Config.LLM_MAX_RETRIES:
                raise retry_exc
            time.sleep(_retry_delay_seconds(attempt, retry_exc))

    def chat_json(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.3,
        max_tokens: int = 4096,
    ) -> Dict[str, Any]:
        response = self.chat(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            response_format={"type": "json_object"},
        )
        cleaned_response = response.strip()
        cleaned_response = re.sub(
            r"^```(?:json)?\s*\n?", "", cleaned_response, flags=re.IGNORECASE
        )
        cleaned_response = re.sub(r"\n?```\s*$", "", cleaned_response)
        cleaned_response = cleaned_response.strip()

        try:
            return json.loads(cleaned_response)
        except json.JSONDecodeError:
            raise ValueError(f"Invalid JSON from LLM: {cleaned_response[:500]}")
