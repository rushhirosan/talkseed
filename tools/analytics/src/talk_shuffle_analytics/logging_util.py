"""認証情報をログに出さないための補助。"""

from __future__ import annotations

import logging
import re
from typing import Iterable

_SECRET_PATTERNS = (
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
    re.compile(r"(?i)(authorization:\s*bearer\s+)[^\s]+"),
    re.compile(r"(?i)(refresh_token|access_token|client_secret|private_key)([\"']?\s*[:=]\s*[\"']?)[^\"'\s,]+"),
    re.compile(r"ya29\.[A-Za-z0-9._\-]+"),
    re.compile(r"1//[A-Za-z0-9_\-]+"),
    re.compile(r"GOCSPX-[A-Za-z0-9_\-]+"),
)


class RedactingFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = redact(str(record.msg))
        if record.args:
            if isinstance(record.args, dict):
                record.args = {k: redact(str(v)) for k, v in record.args.items()}
            else:
                record.args = tuple(redact(str(a)) for a in record.args)
        return True


def redact(text: str) -> str:
    redacted = text
    for pattern in _SECRET_PATTERNS:
        redacted = pattern.sub(_replace, redacted)
    return redacted


def _replace(match: re.Match[str]) -> str:
    if match.lastindex and match.lastindex >= 1:
        prefix = match.group(1) if match.lastindex >= 1 else ""
        if match.lastindex >= 2:
            return f"{prefix}{match.group(2)}[REDACTED]"
        if prefix:
            return f"{prefix}[REDACTED]"
    return "[REDACTED]"


def configure_logging(verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    handler = logging.StreamHandler()
    handler.addFilter(RedactingFilter())
    logging.basicConfig(level=level, format="%(levelname)s %(message)s", handlers=[handler], force=True)


def assert_no_secrets(text: str, secrets: Iterable[str]) -> None:
    for secret in secrets:
        if secret and secret in text:
            raise ValueError("出力に認証情報が含まれています")
