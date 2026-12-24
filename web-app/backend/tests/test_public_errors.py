from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from neurodata_web import main
from neurodata_web.llm import LocalLLMClient


def test_health_does_not_expose_provider_exceptions(monkeypatch):
    def unavailable(*args, **kwargs):
        raise RuntimeError("private provider details")

    monkeypatch.setattr("neurodata_web.llm.httpx.Client", unavailable)
    client = LocalLLMClient(SimpleNamespace(llm_base_url="http://localhost"))
    response = client.health()
    assert response["status"] == "unavailable"
    assert "private provider details" not in repr(response)


def test_invalid_reference_has_a_public_error(monkeypatch):
    def unavailable():
        raise ValueError("private configuration")

    monkeypatch.setattr(main, "service", unavailable)
    with pytest.raises(HTTPException) as error:
        main.resolve_dataset(SimpleNamespace(value="sample"))
    assert error.value.status_code == 400
    assert "private configuration" not in error.value.detail
