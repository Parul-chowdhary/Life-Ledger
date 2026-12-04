import pytest

from lifeledger_sdk.client import LifeLedgerClient, LifeLedgerSDKError


class MockResponse:
    status_code = 200
    text = "<html>proxy error</html>"

    def json(self):
        raise ValueError("invalid JSON")


def test_sdk_wraps_invalid_json_as_sdk_error(monkeypatch):
    client = LifeLedgerClient(base_url="https://lifeledger.example")
    monkeypatch.setattr(client.session, "request", lambda **kwargs: MockResponse())

    with pytest.raises(LifeLedgerSDKError, match="Invalid JSON response") as error:
        client.ping()

    assert error.value.status_code == 200
    assert error.value.response_body == MockResponse.text


def test_sdk_rejects_non_object_json_response(monkeypatch):
    client = LifeLedgerClient(base_url="https://lifeledger.example")
    response = MockResponse()
    response.json = lambda: ["unexpected", "array"]
    monkeypatch.setattr(client.session, "request", lambda **kwargs: response)

    with pytest.raises(LifeLedgerSDKError, match="Expected a JSON object"):
        client.get_openapi_spec()
