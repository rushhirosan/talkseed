"""Gmail 送信専用 OAuth で集計 JSON を送る。"""

from __future__ import annotations

import base64
import json
from email.message import EmailMessage
from typing import Any

from talk_shuffle_analytics.constants import (
    EMAIL_FROM,
    EMAIL_SUBJECT_PREFIX,
    EMAIL_TO,
    GMAIL_SEND_URL,
    GOOGLE_TOKEN_URL,
)
from talk_shuffle_analytics.http import HttpClient
from talk_shuffle_analytics.logging_util import assert_no_secrets
from talk_shuffle_analytics.secrets import GmailCredentials, secret_values_for_scan


class EmailError(RuntimeError):
    pass


FORBIDDEN_EMAIL_KEYS = (
    "private_key",
    "refresh_token",
    "client_secret",
    "access_token",
    "service_account",
    "authorization",
)


def build_message(report: dict[str, Any], as_of: str) -> EmailMessage:
    _assert_safe_report(report)
    subject = f"{EMAIL_SUBJECT_PREFIX} {as_of}"
    body = json.dumps(report, ensure_ascii=False, indent=2)
    assert_no_secrets(body, secret_values_for_scan())
    message = EmailMessage()
    message["From"] = EMAIL_FROM
    message["To"] = EMAIL_TO
    message["Subject"] = subject
    message.set_content(body)
    return message


def send_report(
    http: HttpClient,
    creds: GmailCredentials,
    report: dict[str, Any],
    *,
    dry_run: bool = False,
) -> dict[str, Any]:
    as_of = report.get("as_of")
    if not as_of:
        raise EmailError("レポートに as_of がありません")
    message = build_message(report, as_of)
    preview = {
        "from": EMAIL_FROM,
        "to": EMAIL_TO,
        "subject": message["Subject"],
        "bytes": len(message.as_bytes()),
        "dry_run": dry_run,
    }
    if dry_run:
        preview["sent"] = False
        return preview
    token = refresh_gmail_token(http, creds)
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")
    response = http.request(
        "POST",
        GMAIL_SEND_URL,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json={"raw": raw},
    )
    if response.status_code in {401, 403}:
        raise EmailError("Gmail 送信の認証または権限に失敗しました")
    response.raise_for_status()
    preview["sent"] = True
    preview["gmail_id"] = (response.json() or {}).get("id")
    return preview


def refresh_gmail_token(http: HttpClient, creds: GmailCredentials) -> str:
    response = http.request(
        "POST",
        GOOGLE_TOKEN_URL,
        data={
            "client_id": creds.client_id,
            "client_secret": creds.client_secret,
            "refresh_token": creds.refresh_token,
            "grant_type": "refresh_token",
        },
    )
    if response.status_code >= 400:
        raise EmailError(_gmail_refresh_error(response))
    payload = response.json()
    token = payload.get("access_token")
    if not token:
        raise EmailError("Gmail の access_token が返りませんでした")
    return token


def check_gmail_auth(http: HttpClient, creds: GmailCredentials) -> dict[str, Any]:
    """送信せず refresh token の継続利用可否だけ確認する。"""
    token = refresh_gmail_token(http, creds)
    return {
        "ok": True,
        "token_received": bool(token),
        "note": (
            "refresh token は利用できました。"
            "OAuth 同意画面が Testing のままだと、gmail.send の refresh token は 7 日で失効します。"
            "継続運用では Production または Personal にし、切り替え後に再同意して token を取り直してください。"
        ),
    }


def _gmail_refresh_error(response: Any) -> str:
    body = ""
    try:
        payload = response.json()
        body = str(payload.get("error") or "")
        description = str(payload.get("error_description") or "")
    except Exception:  # noqa: BLE001
        payload = {}
        description = response.text[:200] if hasattr(response, "text") else ""
    if body == "invalid_grant" or "invalid_grant" in description:
        return (
            "Gmail OAuth の refresh token が無効です。"
            "Testing 公開の External アプリでは 7 日で失効します。"
            "同意画面を In production または Personal にしたうえで、"
            "gmail.send の再同意を行い、新しい refresh token を Secrets に入れ直してください。"
            "Gmail スコープではパスワード変更でも token が無効になります。"
        )
    return "Gmail OAuth の refresh token 更新に失敗しました"


def _assert_safe_report(report: dict[str, Any]) -> None:
    dumped = json.dumps(report).lower()
    for key in FORBIDDEN_EMAIL_KEYS:
        if key in dumped:
            raise EmailError(f"メール本文に含めてはいけないキーがあります: {key}")
    # 生の利用者データやレビュー本文を入れない。
    for banned in ("review text", "reviewer", "order number", "buyer"):
        if banned in dumped:
            raise EmailError("メール本文に生データらしき項目があります")
