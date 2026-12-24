import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.fakes import RuleBasedLLM
from app.pipeline import Deps
from mock_services.main import app as mock_app, reset


@pytest.fixture
def services():
    reset()
    return TestClient(mock_app, base_url="http://mock")


@pytest.fixture
def settings():
    return Settings(services_url="http://mock", admin_token="secret", max_steps=6, token_budget=20000)


@pytest.fixture
def deps(services, settings):
    return Deps(services, RuleBasedLLM(), settings)


@pytest.fixture
def api(deps):
    from app.api import create_app
    return TestClient(create_app(deps))


def make_pages_client(pages):
    class C:
        def __init__(self):
            self.i = 0

        def get(self, url, params=None):
            body = pages[min(self.i, len(pages) - 1)]
            self.i += 1
            return httpx.Response(200, json=body, request=httpx.Request("GET", "http://x" + url))
    return C()
