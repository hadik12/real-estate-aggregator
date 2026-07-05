import os
import re
import time

from google import genai
from google.genai import types

MODEL = "gemini-2.5-flash"


class QuotaExhaustedError(RuntimeError):
    pass


def api_keys() -> list[str]:
    multi = os.environ.get("GEMINI_API_KEYS", "")
    keys = [k.strip() for k in multi.split(",") if k.strip()]
    if not keys:
        single = os.environ.get("GEMINI_API_KEY", "").strip()
        keys = [single] if single else []
    if not keys:
        raise RuntimeError(
            "No Gemini keys. Set GEMINI_API_KEYS (comma-separated) or GEMINI_API_KEY in .env "
            "(free keys at https://ai.google.dev)."
        )
    return keys


def _is_rate_limit(e): return "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e)
def _is_daily(e): return "PerDay" in str(e) or "RequestsPerDay" in str(e)
def _retry_after(e):
    m = re.search(r"retryDelay['\"]?\s*[:=]\s*['\"]?(\d+(?:\.\d+)?)s", str(e))
    return float(m.group(1)) if m else None


class RotatingClient:
    def __init__(self, keys: list[str], min_interval: float = 2.0):
        self._clients = [genai.Client(api_key=k) for k in keys]
        self._i, self._last, self._gap = 0, 0.0, min_interval

    @property
    def key_count(self) -> int:
        return len(self._clients)

    def _pace(self):
        wait = self._gap - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        self._last = time.monotonic()

    def generate_structured(self, prompt, system, schema, retries: int = 2):
        cfg = types.GenerateContentConfig(
            system_instruction=system, response_mime_type="application/json",
            response_schema=schema, temperature=0.3)
        exhausted = 0
        while exhausted < len(self._clients):
            client = self._clients[self._i]
            for attempt in range(retries + 1):
                try:
                    self._pace()
                    resp = client.models.generate_content(model=MODEL, contents=prompt, config=cfg)
                    if isinstance(resp.parsed, schema):
                        return resp.parsed
                    return schema.model_validate_json(resp.text or "")
                except Exception as err:
                    if _is_rate_limit(err) and _is_daily(err):
                        break
                    if attempt >= retries:
                        if _is_rate_limit(err):
                            break
                        raise
                    time.sleep((_retry_after(err) or 1.5 * (attempt + 1)) + 0.5)
            self._i = (self._i + 1) % len(self._clients)
            exhausted += 1
        raise QuotaExhaustedError("all configured Gemini keys have hit their daily quota")
