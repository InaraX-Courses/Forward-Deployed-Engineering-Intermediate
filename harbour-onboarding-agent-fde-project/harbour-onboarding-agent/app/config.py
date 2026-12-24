"""Settings read from environment variables (PROVIDED)."""
import os
from dataclasses import dataclass, field


def _env(name, default):
    return os.getenv(name, default)


@dataclass
class Settings:
    services_url: str = field(default_factory=lambda: _env("SERVICES_URL", "http://localhost:9000"))
    llm_provider: str = field(default_factory=lambda: _env("LLM_PROVIDER", "ollama"))      # ollama | rule
    ollama_url: str = field(default_factory=lambda: _env("OLLAMA_URL", "http://localhost:11434"))
    ollama_model: str = field(default_factory=lambda: _env("OLLAMA_MODEL", "llama3.1:8b"))
    max_steps: int = field(default_factory=lambda: int(_env("MAX_STEPS", "6")))
    token_budget: int = field(default_factory=lambda: int(_env("TOKEN_BUDGET", "20000")))
    admin_token: str = field(default_factory=lambda: _env("ADMIN_TOKEN", ""))
    fallback_owner: str = field(default_factory=lambda: _env("FALLBACK_OWNER", "onboarding-ops@harbourbank.example"))
