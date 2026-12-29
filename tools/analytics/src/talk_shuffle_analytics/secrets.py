"""Secrets は環境変数からのみ読む。ファイルやリポジトリには置かない。"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any


class SecretError(RuntimeError):
    pass


def _require(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise SecretError(f"環境変数 {name} が未設定です")
    return value


def _optional(name: str) -> str | None:
    value = os.environ.get(name, "").strip()
    return value or None


def normalize_pem(raw: str) -> str:
    text = raw.strip()
    if "\\n" in text and "-----BEGIN" in text:
        text = text.replace("\\n", "\n")
    return text


@dataclass(frozen=True)
class AscSalesCredentials:
    issuer_id: str
    key_id: str
    private_key: str


@dataclass(frozen=True)
class AscAdminCredentials:
    issuer_id: str
    key_id: str
    private_key: str


@dataclass(frozen=True)
class PlayCredentials:
    bucket: str
    service_account_info: dict[str, Any]


@dataclass(frozen=True)
class GmailCredentials:
    client_id: str
    client_secret: str
    refresh_token: str


def load_asc_sales() -> AscSalesCredentials:
    return AscSalesCredentials(
        issuer_id=_require("ASC_ISSUER_ID"),
        key_id=_require("ASC_KEY_ID"),
        private_key=normalize_pem(_require("ASC_PRIVATE_KEY")),
    )


def load_asc_admin() -> AscAdminCredentials:
    issuer = _optional("ASC_ADMIN_ISSUER_ID") or _require("ASC_ISSUER_ID")
    return AscAdminCredentials(
        issuer_id=issuer,
        key_id=_require("ASC_ADMIN_KEY_ID"),
        private_key=normalize_pem(_require("ASC_ADMIN_PRIVATE_KEY")),
    )


def load_play() -> PlayCredentials:
    raw = _require("PLAY_SERVICE_ACCOUNT_JSON")
    try:
        info = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SecretError("PLAY_SERVICE_ACCOUNT_JSON が JSON として読めません") from exc
    if not isinstance(info, dict) or "private_key" not in info:
        raise SecretError("PLAY_SERVICE_ACCOUNT_JSON に service account 情報がありません")
    bucket = _require("PLAY_GCS_BUCKET").removeprefix("gs://").strip("/")
    return PlayCredentials(bucket=bucket, service_account_info=info)


def load_gmail() -> GmailCredentials:
    return GmailCredentials(
        client_id=_require("GMAIL_CLIENT_ID"),
        client_secret=_require("GMAIL_CLIENT_SECRET"),
        refresh_token=_require("GMAIL_REFRESH_TOKEN"),
    )


def secret_values_for_scan() -> list[str]:
    names = (
        "ASC_PRIVATE_KEY",
        "ASC_ADMIN_PRIVATE_KEY",
        "PLAY_SERVICE_ACCOUNT_JSON",
        "GMAIL_CLIENT_SECRET",
        "GMAIL_REFRESH_TOKEN",
    )
    values: list[str] = []
    for name in names:
        value = os.environ.get(name)
        if value:
            values.append(value)
            values.append(normalize_pem(value))
    return values
