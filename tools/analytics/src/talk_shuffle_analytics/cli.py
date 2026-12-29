"""コマンドライン入口。"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import date
from pathlib import Path

from talk_shuffle_analytics.aggregate import build_report, save_report
from talk_shuffle_analytics.android import fetch_android
from talk_shuffle_analytics.emailer import check_gmail_auth, send_report
from talk_shuffle_analytics.gmail_auth import GITHUB_REPO_DEFAULT, authorize_gmail
from talk_shuffle_analytics.http import RequestsHttpClient
from talk_shuffle_analytics.ios import bootstrap_ongoing, fetch_ios
from talk_shuffle_analytics.logging_util import configure_logging
from talk_shuffle_analytics.mock_data import load_mock_store
from talk_shuffle_analytics.secrets import load_asc_admin, load_asc_sales, load_gmail, load_play
from talk_shuffle_analytics.store import DataStore

log = logging.getLogger(__name__)

DEFAULT_DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Talk Shuffle 集客分析ツール")
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR))
    parser.add_argument("--as-of", help="集計基準日 YYYY-MM-DD。省略時は今日")
    parser.add_argument("--verbose", action="store_true")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("bootstrap-ios", help="Admin キーで ONGOING と ONE_TIME_SNAPSHOT を用意する")
    sub.add_parser("gmail-check", help="送信せず Gmail refresh token の継続利用可否を確認する")
    gmail_auth = sub.add_parser("gmail-auth", help="Desktop OAuth で gmail.send の refresh token を取る")
    gmail_auth.add_argument("--client-secrets", required=True, help="Desktop OAuth クライアント JSON")
    gmail_auth.add_argument("--repo", default=GITHUB_REPO_DEFAULT, help="GitHub Secrets の登録先 repo")
    gmail_auth.add_argument(
        "--set-github-secrets",
        action="store_true",
        help="取得した値を gh secret set で Repository secrets に登録する",
    )

    fetch = sub.add_parser("fetch", help="Sales and Reports / Play 読み取り権限で日次取得する")
    fetch.add_argument("--source", choices=("all", "ios", "android"), default="all")
    fetch.add_argument("--mock", action="store_true")

    sub.add_parser("aggregate", help="保存済みデータから JSON を作る")

    send = sub.add_parser("send", help="集計 JSON をメール送信する")
    send.add_argument("--dry-run", action="store_true")

    run = sub.add_parser("run", help="取得して集計する。--dry-run なら送信しない")
    run.add_argument("--dry-run", action="store_true")
    run.add_argument("--mock", action="store_true")
    run.add_argument("--send", action="store_true", help="集計後にメール送信する")

    weekly = sub.add_parser("weekly", help="取得・集計し、日曜送信用にメールする")
    weekly.add_argument("--dry-run", action="store_true")
    weekly.add_argument("--mock", action="store_true")

    args = parser.parse_args(argv)
    configure_logging(args.verbose)
    store = DataStore(Path(args.data_dir))
    as_of = date.fromisoformat(args.as_of) if args.as_of else date.today()
    http = RequestsHttpClient()

    try:
        if args.command == "bootstrap-ios":
            result = bootstrap_ongoing(http, load_asc_admin(), store)
            _print(result)
            return 0
        if args.command == "gmail-check":
            result = check_gmail_auth(http, load_gmail())
            _print(result)
            return 0
        if args.command == "gmail-auth":
            result = authorize_gmail(
                Path(args.client_secrets),
                store.path("gmail-auth"),
                repo=args.repo,
                set_github_secrets=args.set_github_secrets,
            )
            _print(result)
            return 0
        if args.command == "fetch":
            result = _fetch(http, store, as_of, source=args.source, mock=args.mock)
            _print(result)
            return 0
        if args.command == "aggregate":
            report = build_report(store, as_of)
            save_report(store, report)
            _print({"report": str(store.path("reports", "latest.json")), "as_of": report["as_of"]})
            return 0
        if args.command == "send":
            report = store.read_json("reports", "latest.json")
            if not report:
                raise RuntimeError("reports/latest.json がありません。先に aggregate を実行してください")
            creds = None if args.dry_run else load_gmail()
            result = send_report(http, creds, report, dry_run=args.dry_run)  # type: ignore[arg-type]
            _print(result)
            return 0
        if args.command == "run":
            _fetch(http, store, as_of, source="all", mock=args.mock)
            report = build_report(store, as_of)
            save_report(store, report)
            if args.send and not args.dry_run:
                result = send_report(http, load_gmail(), report, dry_run=False)
            else:
                result = send_report(http, None, report, dry_run=True)  # type: ignore[arg-type]
            _print({"as_of": report["as_of"], "email": result})
            return 0
        if args.command == "weekly":
            _fetch(http, store, as_of, source="all", mock=args.mock)
            report = build_report(store, as_of)
            save_report(store, report)
            creds = None if args.dry_run or args.mock else load_gmail()
            result = send_report(http, creds, report, dry_run=args.dry_run or args.mock)  # type: ignore[arg-type]
            _print({"as_of": report["as_of"], "email": result})
            return 0
    except Exception as exc:  # noqa: BLE001 - CLI では利用者向けに要約する
        log.error("%s", exc)
        return 1
    return 1


def _fetch(http: RequestsHttpClient, store: DataStore, as_of: date, *, source: str, mock: bool) -> dict:
    if mock:
        load_mock_store(store, as_of)
        return {"mock": True, "as_of": as_of.isoformat()}
    result = {}
    if source in {"all", "ios"}:
        result["ios"] = fetch_ios(http, load_asc_sales(), store)
    if source in {"all", "android"}:
        result["android"] = fetch_android(http, load_play(), store, as_of=as_of)
    return result


def _print(payload: dict) -> None:
    sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
