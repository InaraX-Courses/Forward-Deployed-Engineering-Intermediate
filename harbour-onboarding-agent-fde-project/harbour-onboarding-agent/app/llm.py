"""B3a - LLM client for a local Ollama server."""
import httpx


class LLMUnavailable(Exception):
    """The model server could not be reached or returned something unusable."""


class OllamaClient:
    """chat(messages, tools) -> {"content": str, "tool_calls": [{"name", "arguments"}], "usage": {"in", "out"}}

    Ollama API: POST {base_url}/api/chat with {"model", "messages", "tools", "stream": false}.
    The reply looks like {"message": {"content": "...", "tool_calls": [{"function": {"name": "...", "arguments": {...}}}]},
    "prompt_eval_count": 12, "eval_count": 34}. Any network error, non-200 status or malformed body must raise
    LLMUnavailable (never let httpx exceptions or KeyError escape).
    """

    def __init__(self, base_url, model, timeout=30.0, client=None):
        self.base_url, self.model, self.timeout = base_url.rstrip("/"), model, timeout
        self.client = client or httpx.Client(timeout=timeout)

    def chat(self, messages, tools=None):
        # TODO B3: POST to /api/chat, map the reply, wrap every failure in LLMUnavailable
        raise NotImplementedError
