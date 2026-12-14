"""Tests for code-explain-api. Run: pip install pytest httpx && pytest.

/explain is tested with a mocked llm_chat and with no API key (clean 503).
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ.pop("LLM_API_KEY", None)

from fastapi.testclient import TestClient

import app as app_module
from app import app

client = TestClient(app)


def test_root_and_health():
    assert client.get("/").json()["service"] == "code-explain-api"
    assert client.get("/health").json()["status"] == "ok"


def test_explain_without_key_is_503():
    r = client.post("/explain", json={"code": "print(1)"})
    assert r.status_code == 503
    assert "LLM_API_KEY" in r.json()["error"]


def test_explain_with_mocked_llm(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    fake = (
        '{"summary": "Prints 1.", "how_it_works": ["calls print"], '
        '"complexity": "O(1)", "smells": []}'
    )
    monkeypatch.setattr(app_module, "llm_chat", lambda system, user: (fake, None))
    body = client.post("/explain", json={"code": "print(1)", "language": "python"}).json()
    assert body["summary"] == "Prints 1."
    assert body["how_it_works"] == ["calls print"]
    assert body["complexity"] == "O(1)"
    assert body["smells"] == []
    assert body["truncated"] is False


def test_explain_validation_error_shape():
    r = client.post("/explain", json={"code": ""})
    assert r.status_code == 422
    assert "error" in r.json()
