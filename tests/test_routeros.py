from pathlib import Path

import pytest
import requests

from netrevive.routeros import RouterError, RouterOSClient, Settings, load_settings


class FakeResponse:
    def __init__(self, value, status=200):
        self.value = value
        self.status_code = status

    def raise_for_status(self):
        if self.status_code >= 400:
            error = requests.HTTPError("request failed")
            error.response = self
            raise error

    def json(self):
        return self.value


class FakeSession:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.calls = []
        self.auth = None

    def get(self, url, timeout):
        self.calls.append((url, timeout))
        if self.error:
            raise self.error
        return self.response


def test_read_uses_fixed_endpoint_and_timeout():
    session = FakeSession(FakeResponse({"name": "CHR"}))
    client = RouterOSClient(Settings("http://192.168.56.10/rest", "reader", "secret", 3), session)
    assert client.read("identity") == {"name": "CHR"}
    assert session.calls == [("http://192.168.56.10/rest/system/identity", 3)]
    assert session.auth == ("reader", "secret")
    with pytest.raises(ValueError):
        client.read("ip/service/disable")


def test_errors_do_not_include_credentials():
    settings = Settings("http://192.168.56.10/rest", "reader", "private-value", 3)
    session = FakeSession(error=requests.Timeout("private-value"))
    with pytest.raises(RouterError) as error:
        RouterOSClient(settings, session).read("identity")
    assert "private-value" not in str(error.value)
    assert "Timeout" in str(error.value)


def test_http_requires_host_only_management(tmp_path: Path):
    env = tmp_path / ".env"
    env.write_text(
        "ROUTEROS_BASE_URL=http://8.8.8.8/rest\n"
        "ROUTEROS_USERNAME=reader\nROUTEROS_PASSWORD=secret\n"
    )
    with pytest.raises(RouterError, match="host-only"):
        load_settings(env)
