from __future__ import annotations

import json
from typing import Any
from urllib.parse import parse_qs, urlparse

from talk_shuffle_analytics.http import HttpResponse, RecordedCall


class FakeHttp:
    def __init__(self) -> None:
        self.calls: list[RecordedCall] = []
        self.routes: dict[tuple[str, str], Any] = {}

    def add(self, method: str, url: str, response: HttpResponse | Exception | Any) -> None:
        self.routes[(method.upper(), url)] = response

    def request(self, method, url, *, headers=None, params=None, json=None, data=None, timeout=60):
        self.calls.append(
            RecordedCall(method=method.upper(), url=url, headers=dict(headers or {}), params=params, json=json, data=data)
        )
        key = (method.upper(), url)
        if key not in self.routes:
            # クエリ付き URL でもパスだけで照合する
            parsed = urlparse(url)
            bare = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
            key = (method.upper(), bare)
        if key not in self.routes:
            raise AssertionError(f"unexpected request {method} {url} params={params}")
        payload = self.routes[key]
        if isinstance(payload, Exception):
            raise payload
        if callable(payload):
            payload = payload(params=params, json=json, data=data, headers=headers)
        if isinstance(payload, HttpResponse):
            return payload
        if isinstance(payload, (dict, list)):
            body = json_dumps(payload)
            return HttpResponse(200, {}, body, url)
        if isinstance(payload, bytes):
            return HttpResponse(200, {}, payload, url)
        if isinstance(payload, str):
            return HttpResponse(200, {}, payload.encode("utf-8"), url)
        raise AssertionError(f"unsupported fake payload for {url}")


def json_dumps(payload: Any) -> bytes:
    return json.dumps(payload).encode("utf-8")


def query_dict(url: str) -> dict[str, list[str]]:
    return parse_qs(urlparse(url).query)
