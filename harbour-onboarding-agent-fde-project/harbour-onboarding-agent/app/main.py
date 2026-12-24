"""Entry point: `uvicorn app.main:app` (PROVIDED)."""
import httpx

from .api import create_app
from .config import Settings
from .fakes import RuleBasedLLM
from .llm import OllamaClient
from .pipeline import Deps


def build_app():
    s = Settings()
    llm = RuleBasedLLM() if s.llm_provider == "rule" else OllamaClient(s.ollama_url, s.ollama_model)
    return create_app(Deps(httpx.Client(base_url=s.services_url, timeout=10.0), llm, s))


app = build_app()
