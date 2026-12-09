"""Provider-agnostic free-tier LLM client (Gemini default, Groq/OpenRouter/Ollama supported)."""
import asyncio
import json
import os
import random
from typing import Any, Dict, Tuple

import httpx


class LLMError(Exception):
    pass


def _provider_cfg() -> Tuple[str, str, str]:
    provider = os.getenv("LLM_PROVIDER", "gemini").strip().lower()
    model = os.getenv("LLM_MODEL", "gemini-2.5-flash").strip()
    api_key = os.getenv("LLM_API_KEY", os.getenv("GEMINI_API_KEY", "")).strip()
    return provider, model, api_key


async def call_llm_json(
    system_prompt: str,
    user_prompt: str,
    max_retries: int = 4,
) -> Tuple[Dict[str, Any], Dict[str, int]]:
    """Call configured LLM expecting a JSON object response. Returns (parsed_json, usage)."""
    provider, model, api_key = _provider_cfg()
    if not api_key and provider != "ollama":
        raise LLMError("LLM_API_KEY is not set")

    last_err: Exception | None = None
    for attempt in range(max_retries):
        try:
            if provider == "gemini":
                return await _call_gemini(model, api_key, system_prompt, user_prompt)
            return await _call_openai_compat(provider, model, api_key, system_prompt, user_prompt)
        except httpx.HTTPStatusError as e:
            last_err = e
            status = e.response.status_code
            if status in (429, 500, 502, 503, 504) and attempt < max_retries - 1:
                retry_after = e.response.headers.get("Retry-After")
                wait = float(retry_after) if retry_after and retry_after.isdigit() else (1.5 * (2 ** attempt) + random.uniform(0.1, 0.7))
                await asyncio.sleep(min(wait, 15.0))
                continue
            raise LLMError(f"{provider} HTTP {status}: {e.response.text[:300]}") from e
        except (httpx.TimeoutException, json.JSONDecodeError, KeyError, ValueError) as e:
            last_err = e
            if attempt < max_retries - 1:
                await asyncio.sleep(0.8 * (2 ** attempt))
                continue
            raise LLMError(f"{provider} error: {e}") from e

    raise LLMError(f"{provider} failed after retries: {last_err}")


async def _call_gemini(
    model: str, api_key: str, system_prompt: str, user_prompt: str
) -> Tuple[Dict[str, Any], Dict[str, int]]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    gen_cfg: Dict[str, Any] = {
        "temperature": 0.0,
        "responseMimeType": "application/json",
    }
    if "2.5" in model:
        gen_cfg["thinkingConfig"] = {"thinkingBudget": 0}
    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": gen_cfg,
    }
    async with httpx.AsyncClient(timeout=45.0) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()

    text = data["candidates"][0]["content"]["parts"][0]["text"]
    parsed = _extract_json(text)
    meta = data.get("usageMetadata", {})
    usage = {
        "llm_calls": 1,
        "prompt_tokens": int(meta.get("promptTokenCount", 0)),
        "completion_tokens": int(meta.get("candidatesTokenCount", 0)),
    }
    return parsed, usage


async def _call_openai_compat(
    provider: str, model: str, api_key: str, system_prompt: str, user_prompt: str
) -> Tuple[Dict[str, Any], Dict[str, int]]:
    base_urls = {
        "groq": "https://api.groq.com/openai/v1/chat/completions",
        "openrouter": "https://openrouter.ai/api/v1/chat/completions",
        "openai": "https://api.openai.com/v1/chat/completions",
        "ollama": os.getenv("OLLAMA_URL", "http://localhost:11434/v1/chat/completions"),
    }
    url = base_urls.get(provider, base_urls["openai"])
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model,
        "temperature": 0.0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    async with httpx.AsyncClient(timeout=45.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()

    text = data["choices"][0]["message"]["content"]
    parsed = _extract_json(text)
    u = data.get("usage", {})
    usage = {
        "llm_calls": 1,
        "prompt_tokens": int(u.get("prompt_tokens", 0)),
        "completion_tokens": int(u.get("completion_tokens", 0)),
    }
    return parsed, usage


def _extract_json(raw: str) -> Dict[str, Any]:
    s = raw.strip()
    if s.startswith("```"):
        s = s.split("\n", 1)[-1]
        if s.endswith("```"):
            s = s.rsplit("```", 1)[0]
    return json.loads(s.strip())
