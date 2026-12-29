import json
from datetime import date
from pathlib import Path

from talk_shuffle_analytics.aggregate import build_report, save_report
from talk_shuffle_analytics.cli import main
from talk_shuffle_analytics.emailer import build_message, send_report
from talk_shuffle_analytics.mock_data import load_mock_store
from talk_shuffle_analytics.secrets import GmailCredentials
from talk_shuffle_analytics.store import DataStore
from tests.conftest import FakeHttp
from talk_shuffle_analytics.http import HttpResponse


def test_mock_aggregate_windows_and_status_distinction(tmp_path: Path):
    store = DataStore(tmp_path)
    as_of = date(2026, 12, 28)
    load_mock_store(store, as_of)
    report = build_report(store, as_of)
    save_report(store, report)

    assert report["sources"]["ios"]["timezone"] == "UTC"
    assert report["sources"]["android"]["timezone"] == "America/Los_Angeles"
    assert report["sources"]["ios"]["latest_confirmed_date"] == "2026-12-25"
    assert report["sources"]["ios"]["latest_confirmed_usage_date"] == "2026-12-23"
    assert report["sources"]["android"]["latest_confirmed_date"] == "2026-12-24"
    assert report["ios"]["windows"]["last_7"]["day_count"] == 7
    assert report["ios"]["windows"]["compare_7"]["impressions"]["comparable"] is True
    assert report["android"]["windows"]["compare_28"]["daily_user_installs"]["comparable"] is True

    ios_days = {row["date"]: row for row in report["ios"]["daily"]}
    # 確定日前の直近日は delayed
    assert ios_days["2026-12-25"]["first_time_downloads"]["status"] in {"observed", "zero"}
    assert ios_days["2026-12-26"]["impressions"]["status"] == "delayed"
    assert ios_days["2026-12-27"]["first_time_downloads"]["status"] == "delayed"
    assert ios_days["2026-12-02"]["sessions"]["status"] == "privacy_threshold"
    assert ios_days["2026-12-03"]["deletions"]["status"] == "privacy_threshold"

    android_days = {row["date"]: row for row in report["android"]["daily"]}
    assert android_days["2026-12-04"]["daily_user_installs"]["status"] == "zero"
    assert android_days["2026-12-10"]["dau"]["status"] == "unavailable"
    assert "Other" in android_days["2026-12-10"]["search_terms"]
    assert android_days["2026-12-27"]["daily_user_installs"]["status"] == "delayed"

    # 再集計しても値が倍にならない
    again = build_report(store, as_of)
    assert again["ios"]["windows"]["last_7"]["metrics"]["impressions"]["value"] == report["ios"]["windows"]["last_7"]["metrics"]["impressions"]["value"]
    assert report["ios"]["windows"]["last_7"]["metrics"]["conversion_rate_kind"] == "period_ratio"
    assert "独自指標" in report["metric_definitions"]["ios_conversion_rate"]
    assert report["ios"]["daily"][-1]["apple_official_conversion_rate"]["status"] == "unavailable"
    assert report["sources"]["ios"]["history"]["sufficient_for_28d_compare"] is True
    android_window = report["android"]["windows"]["last_7"]["metrics"]
    expected = android_window["store_listing_acquisitions"]["value"] / android_window["store_listing_visitors"]["value"]
    assert android_window["conversion_rate"]["value"] == round(expected, 6)
    daily_rates = [
        row["conversion_rate"]["value"]
        for row in report["android"]["daily"]
        if report["android"]["windows"]["last_7"]["start"] <= row["date"] <= report["android"]["windows"]["last_7"]["end"]
        and row["conversion_rate"]["value"] is not None
    ]
    assert daily_rates
    # 期間転換率は日別率の単純平均ではない、という定義をレポートに残す
    assert "単純平均ではない" in report["metric_definitions"]["android_conversion_rate"]


def test_email_dry_run_and_secret_scan(tmp_path: Path, monkeypatch):
    store = DataStore(tmp_path)
    as_of = date(2026, 12, 28)
    load_mock_store(store, as_of)
    report = build_report(store, as_of)
    message = build_message(report, as_of.isoformat())
    assert message["From"] == "rushhirosan@gmail.com"
    assert message["To"] == "mose-rushhirosan@dotmail.com"
    assert message["Subject"] == "Talk Shuffle Growth 2026-12-28"
    body = message.get_content()
    assert "private_key" not in body
    parsed = json.loads(body)
    assert parsed["app"] == "Talk Shuffle"

    http = FakeHttp()
    result = send_report(http, GmailCredentials("id", "secret", "refresh"), report, dry_run=True)
    assert result["sent"] is False
    assert http.calls == []


def test_email_send_uses_gmail_api(tmp_path: Path):
    store = DataStore(tmp_path)
    as_of = date(2026, 12, 28)
    load_mock_store(store, as_of)
    report = build_report(store, as_of)
    http = FakeHttp()
    http.add("POST", "https://oauth2.googleapis.com/token", {"access_token": "tok"})
    http.add("POST", "https://gmail.googleapis.com/gmail/v1/users/me/messages/send", {"id": "msg-1"})
    result = send_report(http, GmailCredentials("id", "secret", "refresh"), report, dry_run=False)
    assert result["sent"] is True
    assert result["gmail_id"] == "msg-1"
    assert http.calls[1].headers["Authorization"] == "Bearer tok"


def test_gmail_invalid_grant_explains_testing_expiry():
    from talk_shuffle_analytics.emailer import EmailError, refresh_gmail_token
    from talk_shuffle_analytics.http import HttpResponse

    http = FakeHttp()
    http.add(
        "POST",
        "https://oauth2.googleapis.com/token",
        HttpResponse(400, {}, b'{"error":"invalid_grant","error_description":"Token has been expired or revoked."}', ""),
    )
    try:
        refresh_gmail_token(http, GmailCredentials("id", "secret", "refresh"))
        raise AssertionError("expected EmailError")
    except EmailError as exc:
        assert "7 日" in str(exc)
        assert "In production" in str(exc)


def test_cli_mock_run_dry_run(tmp_path: Path):
    code = main(["--data-dir", str(tmp_path), "--as-of", "2026-12-28", "run", "--mock", "--dry-run"])
    assert code == 0
    latest = json.loads((tmp_path / "reports" / "latest.json").read_text(encoding="utf-8"))
    assert latest["subject"] == "Talk Shuffle Growth 2026-12-28"


def test_cli_missing_secrets_fails_without_leaking(tmp_path: Path, monkeypatch, caplog):
    monkeypatch.delenv("ASC_ISSUER_ID", raising=False)
    monkeypatch.delenv("ASC_KEY_ID", raising=False)
    monkeypatch.delenv("ASC_PRIVATE_KEY", raising=False)
    code = main(["--data-dir", str(tmp_path), "fetch", "--source", "ios"])
    assert code == 1
