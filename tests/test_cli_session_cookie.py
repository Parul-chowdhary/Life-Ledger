from click.testing import CliRunner

from lifeledger_cli.main import cli


def test_deadline_completion_sends_environment_session_token(monkeypatch):
    captured = {}

    class MockResponse:
        status_code = 200
        text = ""

        def json(self):
            return {"success": True}

    def fake_patch(url, **kwargs):
        captured["url"] = url
        captured["cookies"] = kwargs["cookies"]
        return MockResponse()

    monkeypatch.setenv("LIFELEDGER_SESSION_TOKEN", "test-session-token")
    monkeypatch.setattr("lifeledger_cli.main.requests.patch", fake_patch)

    result = CliRunner().invoke(cli, ["deadlines", "complete", "deadline-id"])

    assert result.exit_code == 0
    assert captured["cookies"] == {"lifeledger_session": "test-session-token"}


def test_exports_send_environment_session_token(monkeypatch):
    captured_cookies = []

    class MockResponse:
        status_code = 200
        text = "export data"

    def fake_get(url, **kwargs):
        captured_cookies.append(kwargs["cookies"])
        return MockResponse()

    monkeypatch.setenv("LIFELEDGER_SESSION_TOKEN", "test-session-token")
    monkeypatch.setattr("lifeledger_cli.main.requests.get", fake_get)

    runner = CliRunner()
    with runner.isolated_filesystem():
        ical_result = runner.invoke(cli, ["export", "ical", "--output", "feed.ics"])
        csv_result = runner.invoke(cli, ["export", "csv", "--output", "vault.csv"])

    assert ical_result.exit_code == 0
    assert csv_result.exit_code == 0
    assert captured_cookies == [
        {"lifeledger_session": "test-session-token"},
        {"lifeledger_session": "test-session-token"},
    ]
