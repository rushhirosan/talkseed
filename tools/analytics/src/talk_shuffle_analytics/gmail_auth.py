"""初回 Gmail OAuth。Desktop クライアントで gmail.send の refresh token を取る。"""

from __future__ import annotations

import json
import os
import stat
import subprocess
from pathlib import Path
from typing import Any, Callable

from talk_shuffle_analytics.constants import GMAIL_SEND_SCOPE
from talk_shuffle_analytics.logging_util import assert_no_secrets

GITHUB_REPO_DEFAULT = "rushhirosan/talkseed"
SECRET_FILE_MODE = 0o600
SECRET_DIR_MODE = 0o700
GMAIL_SECRET_NAMES = (
    "GMAIL_CLIENT_ID",
    "GMAIL_CLIENT_SECRET",
    "GMAIL_REFRESH_TOKEN",
)


class GmailAuthError(RuntimeError):
    pass


FlowRunner = Callable[[Path], Any]


def load_desktop_client_secrets(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise GmailAuthError(f"OAuth クライアント JSON が見つかりません: {path}")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise GmailAuthError("OAuth クライアント JSON を読めません") from exc
    if not isinstance(payload, dict):
        raise GmailAuthError("OAuth クライアント JSON の形式が不正です")
    if "web" in payload and "installed" not in payload:
        raise GmailAuthError("Desktop app の OAuth クライアント JSON を指定してください")
    installed = payload.get("installed")
    if not isinstance(installed, dict):
        raise GmailAuthError("Desktop app の OAuth クライアント JSON を指定してください")
    if not installed.get("client_id") or not installed.get("client_secret"):
        raise GmailAuthError("OAuth クライアント JSON に client_id / client_secret がありません")
    return installed


def run_installed_app_flow(client_secrets: Path) -> Any:
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError as exc:
        raise GmailAuthError("google-auth-oauthlib が入っていません。requirements.txt を入れてください") from exc

    flow = InstalledAppFlow.from_client_secrets_file(
        str(client_secrets),
        scopes=[GMAIL_SEND_SCOPE],
    )
    # offline + consent で refresh token を必ず取り直す。
    return flow.run_local_server(
        port=0,
        access_type="offline",
        prompt="consent",
        open_browser=True,
    )


def authorize_gmail(
    client_secrets: Path,
    secrets_dir: Path,
    *,
    repo: str = GITHUB_REPO_DEFAULT,
    set_github_secrets: bool = False,
    flow_runner: FlowRunner | None = None,
) -> dict[str, Any]:
    installed = load_desktop_client_secrets(client_secrets)
    runner = flow_runner or run_installed_app_flow
    credentials = runner(client_secrets)
    refresh_token = getattr(credentials, "refresh_token", None)
    if not refresh_token:
        raise GmailAuthError(
            "refresh token が返りませんでした。"
            "prompt=consent で再同意し、以前の許可を取り消してからやり直してください。"
        )

    values = {
        "GMAIL_CLIENT_ID": str(installed["client_id"]),
        "GMAIL_CLIENT_SECRET": str(installed["client_secret"]),
        "GMAIL_REFRESH_TOKEN": str(refresh_token),
    }
    written = write_secret_files(secrets_dir, values)
    github = None
    if set_github_secrets:
        github = register_github_secrets(values, repo=repo)

    result = {
        "ok": True,
        "scope": GMAIL_SEND_SCOPE,
        "refresh_token_received": True,
        "secrets_dir": str(secrets_dir),
        "secret_files": {name: str(path) for name, path in written.items()},
        "github_secrets_updated": bool(github),
        "register_commands": [
            f"gh secret set {name} --repo {repo} < {written[name]}"
            for name in GMAIL_SECRET_NAMES
        ],
        "note": (
            "Refresh token は画面に出していません。"
            "GitHub では Environment ではなく Repository secrets に登録します。"
            "登録後は secrets_dir のファイルを削除してください。"
        ),
    }
    dumped = json.dumps(result, ensure_ascii=False)
    assert_no_secrets(dumped, values.values())
    return result


def write_secret_files(secrets_dir: Path, values: dict[str, str]) -> dict[str, Path]:
    secrets_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(secrets_dir, SECRET_DIR_MODE)
    written: dict[str, Path] = {}
    for name in GMAIL_SECRET_NAMES:
        path = secrets_dir / name
        _write_private_file(path, values[name])
        written[name] = path
    return written


def register_github_secrets(values: dict[str, str], *, repo: str) -> dict[str, bool]:
    updated: dict[str, bool] = {}
    for name in GMAIL_SECRET_NAMES:
        _gh_secret_set(name, values[name], repo=repo)
        updated[name] = True
    return updated


def _write_private_file(path: Path, value: str) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
    fd = os.open(path, flags, SECRET_FILE_MODE)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(value)
        handle.write("\n")
    os.chmod(path, SECRET_FILE_MODE)
    mode = path.stat().st_mode
    if stat.S_IMODE(mode) != SECRET_FILE_MODE:
        raise GmailAuthError(f"{path.name} の権限を 0600 にできませんでした")


def _gh_secret_set(name: str, value: str, *, repo: str) -> None:
    try:
        completed = subprocess.run(
            ["gh", "secret", "set", name, "--repo", repo],
            input=value,
            text=True,
            capture_output=True,
            check=False,
        )
    except FileNotFoundError as exc:
        raise GmailAuthError("gh コマンドが見つかりません。GitHub CLI を入れてログインしてください") from exc
    if completed.returncode != 0:
        # gh の出力に secret 本文が混ざらない前提だが、失敗理由だけ短く返す。
        detail = (completed.stderr or completed.stdout or "").strip().splitlines()
        hint = detail[-1] if detail else "gh secret set に失敗しました"
        raise GmailAuthError(f"{name} を GitHub Secrets に登録できませんでした: {hint}")
