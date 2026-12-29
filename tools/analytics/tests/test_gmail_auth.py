import json
import os
import stat
from pathlib import Path
from types import SimpleNamespace

from talk_shuffle_analytics.cli import main
from talk_shuffle_analytics.constants import GMAIL_SEND_SCOPE
from talk_shuffle_analytics.gmail_auth import (
    GmailAuthError,
    authorize_gmail,
    load_desktop_client_secrets,
    run_installed_app_flow,
)
from talk_shuffle_analytics.logging_util import redact


CLIENT_ID = "desktop-client-id.apps.googleusercontent.com"
CLIENT_SECRET = "GOCSPX-test-client-secret"
REFRESH_TOKEN = "1//test-refresh-token-value"


def _write_client_json(path: Path, *, kind: str = "installed") -> Path:
    payload = {
        kind: {
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "redirect_uris": ["http://localhost"],
        }
    }
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


class FakeFlow:
    def __init__(self) -> None:
        self.scopes = None
        self.run_kwargs = None

    def run_local_server(self, **kwargs):
        self.run_kwargs = kwargs
        return SimpleNamespace(refresh_token=REFRESH_TOKEN, token="ya29.access")


def test_load_desktop_client_secrets_rejects_web_client(tmp_path: Path):
    path = _write_client_json(tmp_path / "web.json", kind="web")
    try:
        load_desktop_client_secrets(path)
        raise AssertionError("expected GmailAuthError")
    except GmailAuthError as exc:
        assert "Desktop" in str(exc)
        assert CLIENT_SECRET not in str(exc)


def test_run_installed_app_flow_requests_gmail_send_offline_consent(tmp_path: Path, monkeypatch):
    secrets = _write_client_json(tmp_path / "client.json")
    captured: dict = {}
    fake = FakeFlow()

    class FakeInstalledAppFlow:
        @staticmethod
        def from_client_secrets_file(path, scopes):
            captured["path"] = path
            captured["scopes"] = scopes
            fake.scopes = scopes
            return fake

    monkeypatch.setattr(
        "google_auth_oauthlib.flow.InstalledAppFlow",
        FakeInstalledAppFlow,
    )
    creds = run_installed_app_flow(secrets)
    assert captured["scopes"] == [GMAIL_SEND_SCOPE]
    assert fake.run_kwargs["access_type"] == "offline"
    assert fake.run_kwargs["prompt"] == "consent"
    assert creds.refresh_token == REFRESH_TOKEN


def test_authorize_gmail_writes_private_files_without_returning_secrets(tmp_path: Path):
    secrets = _write_client_json(tmp_path / "client.json")
    out_dir = tmp_path / "gmail-auth"

    def runner(_path: Path):
        return SimpleNamespace(refresh_token=REFRESH_TOKEN)

    result = authorize_gmail(secrets, out_dir, flow_runner=runner)
    dumped = json.dumps(result)
    assert result["ok"] is True
    assert result["scope"] == GMAIL_SEND_SCOPE
    assert REFRESH_TOKEN not in dumped
    assert CLIENT_SECRET not in dumped
    assert CLIENT_ID not in dumped

    for name, expected in {
        "GMAIL_CLIENT_ID": CLIENT_ID,
        "GMAIL_CLIENT_SECRET": CLIENT_SECRET,
        "GMAIL_REFRESH_TOKEN": REFRESH_TOKEN,
    }.items():
        path = out_dir / name
        assert path.read_text(encoding="utf-8").strip() == expected
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert stat.S_IMODE(out_dir.stat().st_mode) == 0o700
    assert any("gh secret set GMAIL_REFRESH_TOKEN" in cmd for cmd in result["register_commands"])


def test_authorize_gmail_requires_refresh_token(tmp_path: Path):
    secrets = _write_client_json(tmp_path / "client.json")

    def runner(_path: Path):
        return SimpleNamespace(refresh_token=None)

    try:
        authorize_gmail(secrets, tmp_path / "out", flow_runner=runner)
        raise AssertionError("expected GmailAuthError")
    except GmailAuthError as exc:
        assert "refresh token" in str(exc)


def test_cli_gmail_auth_hides_secrets(tmp_path: Path, monkeypatch, capsys):
    secrets = _write_client_json(tmp_path / "client.json")

    def fake_flow(_path: Path):
        return SimpleNamespace(refresh_token=REFRESH_TOKEN)

    monkeypatch.setattr("talk_shuffle_analytics.gmail_auth.run_installed_app_flow", fake_flow)
    code = main(
        [
            "--data-dir",
            str(tmp_path / "data"),
            "gmail-auth",
            "--client-secrets",
            str(secrets),
        ]
    )
    captured = capsys.readouterr()
    assert code == 0
    assert REFRESH_TOKEN not in captured.out
    assert CLIENT_SECRET not in captured.out
    assert REFRESH_TOKEN not in captured.err
    written = tmp_path / "data" / "gmail-auth" / "GMAIL_REFRESH_TOKEN"
    assert written.read_text(encoding="utf-8").strip() == REFRESH_TOKEN


def test_set_github_secrets_uses_stdin(tmp_path: Path, monkeypatch):
    secrets = _write_client_json(tmp_path / "client.json")
    calls: list[dict] = []

    def runner(_path: Path):
        return SimpleNamespace(refresh_token=REFRESH_TOKEN)

    def fake_run(cmd, input, text, capture_output, check):
        calls.append({"cmd": cmd, "input": input})
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr("talk_shuffle_analytics.gmail_auth.subprocess.run", fake_run)
    result = authorize_gmail(
        secrets,
        tmp_path / "out",
        set_github_secrets=True,
        flow_runner=runner,
        repo="rushhirosan/talkseed",
    )
    assert result["github_secrets_updated"] is True
    assert [call["cmd"][3] for call in calls] == [
        "GMAIL_CLIENT_ID",
        "GMAIL_CLIENT_SECRET",
        "GMAIL_REFRESH_TOKEN",
    ]
    assert calls[2]["input"] == REFRESH_TOKEN
    dumped = json.dumps(result)
    assert REFRESH_TOKEN not in dumped


def test_redact_hides_google_client_secret():
    text = f"client_secret={CLIENT_SECRET}"
    redacted = redact(text)
    assert CLIENT_SECRET not in redacted
    assert "GOCSPX-" not in redacted
