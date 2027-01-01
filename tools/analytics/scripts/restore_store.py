#!/usr/bin/env python3
"""前回 workflow の artifact から集計ストアを復元する。cache 消失時の永続保存用。"""

from __future__ import annotations

import io
import json
import os
import sys
import zipfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener, urlopen

ARTIFACT_NAME = "talk-shuffle-analytics-store"
REDIRECT_STATUSES = {301, 302, 303, 307, 308}


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001
        return None


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")
    dest = Path(os.environ.get("ANALYTICS_DATA_DIR", "data"))
    if not token or not repo:
        print("GITHUB_TOKEN と GITHUB_REPOSITORY が必要です", file=sys.stderr)
        return 1
    artifact = _latest_artifact(repo, token)
    if not artifact:
        print("復元できる永続 artifact はまだありません")
        return 0
    payload = _download_zip(artifact["archive_download_url"], token)
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        archive.extractall(dest)
    print(f"artifact {artifact['id']} から {dest} を復元しました")
    return 0


def _latest_artifact(repo: str, token: str) -> dict | None:
    url = f"https://api.github.com/repos/{repo}/actions/artifacts?name={ARTIFACT_NAME}&per_page=20"
    payload = _get_json(url, token)
    artifacts = [item for item in payload.get("artifacts") or [] if not item.get("expired")]
    artifacts.sort(key=lambda item: item.get("created_at") or "", reverse=True)
    return artifacts[0] if artifacts else None


def _get_json(url: str, token: str) -> dict:
    request = Request(url, headers=_headers(token))
    with urlopen(request) as response:
        return json.loads(response.read().decode("utf-8"))


def _download_zip(url: str, token: str) -> bytes:
    """GitHub の artifact URL は署名付き URL へ飛ばす。Authorization を転送すると 401 になる。"""
    request = Request(url, headers=_headers(token))
    opener = build_opener(_NoRedirect)
    try:
        with opener.open(request) as response:
            if response.status in REDIRECT_STATUSES:
                return _download_redirect(response.headers.get("Location"))
            return response.read()
    except HTTPError as exc:
        if exc.code in REDIRECT_STATUSES:
            return _download_redirect(exc.headers.get("Location") if exc.headers else None)
        raise SystemExit(f"artifact の取得に失敗しました: HTTP {exc.code}") from exc


def _download_redirect(location: str | None) -> bytes:
    if not location:
        raise SystemExit("artifact の取得に失敗しました: redirect 先がありません")
    try:
        with urlopen(location) as response:
            return response.read()
    except HTTPError as exc:
        raise SystemExit(f"artifact の取得に失敗しました: HTTP {exc.code}") from exc


def _headers(token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "talk-shuffle-analytics",
    }


if __name__ == "__main__":
    raise SystemExit(main())
