
"""
Unit Tests for LifeLedger CLI.
Uses Click's CliRunner and mocked HTTP responses.
"""
from click.testing import CliRunner
from types import SimpleNamespace

from lifeledger_cli.main import cli


def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Personal Document" in result.output


def test_cli_status_command(monkeypatch):
    runner = CliRunner()

    monkeypatch.setattr(
        "lifeledger_cli.main.requests.get",
        lambda *args, **kwargs: SimpleNamespace(
            status_code=200,
            json=lambda: {"status": "ok"},
        ),
    )

    result = runner.invoke(cli, ["status"])
    assert result.exit_code == 0
    assert "[*] LifeLedger Server is ONLINE" in result.output


def test_cli_export_ical(monkeypatch):
    runner = CliRunner()

    monkeypatch.setattr(
        "lifeledger_cli.main.requests.get",
        lambda *args, **kwargs: SimpleNamespace(
            status_code=200,
            text="BEGIN:VCALENDAR\nEND:VCALENDAR",
        ),
    )

    with runner.isolated_filesystem():
        result = runner.invoke(cli, ["export", "ical", "--output", "feed.ics"])
        assert result.exit_code == 0
        assert "[+] Exported iCalendar feed" in result.output

        with open("feed.ics", encoding="utf-8") as file:
            assert "BEGIN:VCALENDAR" in file.read()


def test_cli_export_csv(monkeypatch):
    runner = CliRunner()

    monkeypatch.setattr(
        "lifeledger_cli.main.requests.get",
        lambda *args, **kwargs: SimpleNamespace(
            status_code=200,
            text="title,category\nInsurance,insurance\n",
        ),
    )

    with runner.isolated_filesystem():
        result = runner.invoke(cli, ["export", "csv", "--output", "vault.csv"])
        assert result.exit_code == 0
        assert "[+] Exported Vault CSV data" in result.output

        with open("vault.csv", encoding="utf-8") as file:
            assert "title,category" in file.read()
