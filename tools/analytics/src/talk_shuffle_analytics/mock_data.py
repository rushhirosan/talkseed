"""模擬データ。実 API を呼ばずに集計と dry-run を確認する。"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from talk_shuffle_analytics.android import rebuild_android_days
from talk_shuffle_analytics.constants import ANDROID_PACKAGE, ANDROID_TIMEZONE, IOS_APP_ID, IOS_TIMEZONE
from talk_shuffle_analytics.ios import _merge_instance_rows, ios_history_coverage
from talk_shuffle_analytics.store import DataStore, utc_now_iso


def load_mock_store(store: DataStore, as_of: date) -> None:
    ios = _build_ios(as_of)
    android_rows = _build_android_rows(as_of)
    android = {
        "fetched_at": utc_now_iso(),
        "timezone": ANDROID_TIMEZONE,
        "package": ANDROID_PACKAGE,
        "files": {"mock": {"generation": "1"}},
        "raw_rows": android_rows,
        "days": rebuild_android_days(android_rows),
    }
    store.write_json(ios, "ios", "parsed.json")
    store.write_json(android, "android", "parsed.json")
    store.save_state(
        {
            "ios": {"last_fetch_at": ios["fetched_at"], "ongoing_request_id": "mock-ongoing"},
            "android": {"last_fetch_at": android["fetched_at"]},
        }
    )


def _build_ios(as_of: date) -> dict[str, Any]:
    parsed: dict[str, Any] = {
        "fetched_at": utc_now_iso(),
        "timezone": IOS_TIMEZONE,
        "request_id": "mock-ongoing",
        "app_id": IOS_APP_ID,
        "reports": {},
    }
    start = as_of - timedelta(days=70)
    discovery_rows = []
    download_rows = []
    session_rows = []
    install_rows = []
    day = start
    while day <= as_of - timedelta(days=1):
        iso = day.isoformat()
        impressions = 40 + (day.toordinal() % 7)
        page_views = 8 + (day.toordinal() % 3)
        first = 0 if day.day == 1 else 2
        redownload = 1
        discovery_rows.extend(
            [
                {
                    "Date": iso,
                    "Event": "Impression",
                    "Page Type": "No page",
                    "Source Type": "App Store search",
                    "Territory": "JP",
                    "Counts": str(impressions - 10),
                    "Unique Counts": str(impressions - 12),
                },
                {
                    "Date": iso,
                    "Event": "Impression",
                    "Page Type": "No page",
                    "Source Type": "App Store browse",
                    "Territory": "US",
                    "Counts": "10",
                    "Unique Counts": "8",
                },
                {
                    "Date": iso,
                    "Event": "Page view",
                    "Page Type": "Product page",
                    "Source Type": "App Store search",
                    "Territory": "JP",
                    "Counts": str(page_views),
                    "Unique Counts": str(page_views - 1),
                },
            ]
        )
        download_rows.extend(
            [
                {
                    "Date": iso,
                    "Download Type": "First-time Download",
                    "Source Type": "App Store search",
                    "Territory": "JP",
                    "Counts": str(first),
                },
                {
                    "Date": iso,
                    "Download Type": "Redownload",
                    "Source Type": "App Store search",
                    "Territory": "JP",
                    "Counts": str(redownload),
                },
            ]
        )
        # 5 ユーザー未満の日はセッションレポートが無い、という公式仕様を模擬する。
        if day.day != 2:
            session_rows.append(
                {
                    "Date": iso,
                    "Sessions": "12",
                    "Unique Devices": "6",
                    "Territory": "JP",
                }
            )
        install_rows.extend(
            [
                {"Date": iso, "Event": "Install", "Counts": "3", "Territory": "JP"},
                {"Date": iso, "Event": "Delete", "Counts": "" if day.day == 3 else "1", "Territory": "JP"},
            ]
        )
        day += timedelta(days=1)

    # 同じ Date を古い processingDate と新しい processingDate で二重投入し、上書きを確認できるようにする。
    older = (as_of - timedelta(days=4)).isoformat()
    newer = (as_of - timedelta(days=3)).isoformat()
    _ingest(parsed, "discovery", "App Store Discovery and Engagement Standard", older, discovery_rows)
    inflated = [dict(row) for row in discovery_rows]
    for row in inflated:
        if row["Date"] == (as_of - timedelta(days=5)).isoformat() and row["Event"] == "Impression":
            row["Counts"] = str(int(row["Counts"]) + 1000)
    _ingest(parsed, "discovery", "App Store Discovery and Engagement Standard", older, inflated)
    _ingest(parsed, "discovery", "App Store Discovery and Engagement Standard", newer, discovery_rows)
    _ingest(parsed, "downloads", "App Downloads Standard", newer, download_rows)
    _ingest(parsed, "sessions", "App Sessions Standard", newer, session_rows)
    _ingest(parsed, "installs", "App Store Installations and Deletions Standard", newer, install_rows)
    parsed["snapshot_request_id"] = "mock-snapshot"
    parsed["history"] = ios_history_coverage(parsed)
    return parsed


def _ingest(parsed: dict[str, Any], kind: str, name: str, processing_date: str, rows: list[dict[str, str]]) -> None:
    kind_store = parsed["reports"].setdefault(kind, {"name": name, "dates": {}, "instances": {}})
    _merge_instance_rows(kind_store, kind, processing_date, rows)


def _build_android_rows(as_of: date) -> dict[str, list[dict[str, str]]]:
    installs = []
    store_country = []
    traffic = []
    # Play は 3〜7 日遅れるので、最新掲載日を as_of-4 にする。
    last = as_of - timedelta(days=4)
    day = as_of - timedelta(days=70)
    while day <= last:
        iso = day.isoformat()
        installs.append(
            {
                "Date": iso,
                "Package Name": ANDROID_PACKAGE,
                "Country": "JP",
                "Daily Device Installs": "3",
                "Daily Device Uninstalls": "1",
                "Daily User Installs": "0" if day.day == 4 else "2",
                "Daily User Uninstalls": "1",
                "Installs on active devices": "20",
            }
        )
        store_country.append(
            {
                "Date": iso,
                "Package name": ANDROID_PACKAGE,
                "Country": "JP",
                "Store listing acquisitions": "2",
                "Store listing visitors": "10",
                "Store listing conversion rate": "0.2",
            }
        )
        traffic.append(
            {
                "Date": iso,
                "Package name": ANDROID_PACKAGE,
                "Traffic source": "Google Play search",
                "Search term": "talk shuffle",
                "UTM source": "",
                "UTM campaign": "",
                "Store listing acquisitions": "1",
                "Store listing visitors": "6",
                "Store listing conversion rate": "0.16",
            }
        )
        traffic.append(
            {
                "Date": iso,
                "Package name": ANDROID_PACKAGE,
                "Traffic source": "Other",
                "Search term": "Other",
                "UTM source": "",
                "UTM campaign": "",
                "Store listing acquisitions": "",
                "Store listing visitors": "",
                "Store listing conversion rate": "",
            }
        )
        day += timedelta(days=1)
    month = last.strftime("%Y%m")
    return {
        f"stats/installs/installs_{ANDROID_PACKAGE}_{month}_country.csv": installs,
        f"stats/store_performance/store_performance_{ANDROID_PACKAGE}_{month}_country.csv": store_country,
        f"stats/store_performance/store_performance_{ANDROID_PACKAGE}_{month}_traffic_source.csv": traffic,
    }
