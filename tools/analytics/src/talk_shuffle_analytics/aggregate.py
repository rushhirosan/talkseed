"""iOS / Android を定義差を保ったまま JSON にまとめる。"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Iterable

from talk_shuffle_analytics.android import android_metric_for_day, latest_available_android_date
from talk_shuffle_analytics.constants import (
    ANDROID_CONVERSION_DEFINITION,
    ANDROID_PACKAGE,
    ANDROID_TIMEZONE,
    APP_NAME,
    EMAIL_SUBJECT_PREFIX,
    IOS_APPLE_OFFICIAL_CONVERSION_DEFINITION,
    IOS_APP_ID,
    IOS_CUSTOM_CONVERSION_DEFINITION,
    IOS_HISTORY_DAYS_FOR_28D_COMPARE,
    IOS_INSTANCE_RETENTION_DAYS,
    IOS_TIMEZONE,
)
from talk_shuffle_analytics.ios import (
    ios_history_coverage,
    ios_metric_for_day,
    latest_confirmed_ios_date,
    latest_confirmed_ios_usage_date,
)
from talk_shuffle_analytics.store import DataStore, utc_now_iso
from talk_shuffle_analytics.values import MetricValue, add_values, compare, missing


IOS_SUM_KEYS = (
    "impressions",
    "product_page_views",
    "first_time_downloads",
    "redownloads",
    "sessions",
)
ANDROID_SUM_KEYS = (
    "daily_device_installs",
    "daily_device_uninstalls",
    "daily_user_installs",
    "daily_user_uninstalls",
    "store_listing_visitors",
    "store_listing_acquisitions",
)


def build_report(store: DataStore, as_of: date | None = None) -> dict[str, Any]:
    as_of = as_of or date.today()
    ios_parsed = store.read_json("ios", "parsed.json", default={})
    android_parsed = store.read_json("android", "parsed.json", default={})
    ios_latest = latest_confirmed_ios_date(ios_parsed, as_of)
    ios_usage_latest = latest_confirmed_ios_usage_date(ios_parsed, as_of)
    android_latest = latest_available_android_date(android_parsed)

    ios_daily = _slim_daily(_daily_series(ios_parsed, ios_latest, as_of, platform="ios"), ios_latest)
    android_daily = _slim_daily(_daily_series(android_parsed, android_latest, as_of, platform="android"), android_latest)

    report = {
        "app": APP_NAME,
        "generated_at": utc_now_iso(),
        "as_of": as_of.isoformat(),
        "subject": f"{EMAIL_SUBJECT_PREFIX} {as_of.isoformat()}",
        "sources": {
            "ios": {
                "name": "App Store Connect Analytics Reports API",
                "app_id": IOS_APP_ID,
                "fetched_at": ios_parsed.get("fetched_at"),
                "latest_confirmed_date": ios_latest,
                "latest_confirmed_usage_date": ios_usage_latest,
                "timezone": IOS_TIMEZONE,
                "request_id": ios_parsed.get("request_id"),
                "snapshot_request_id": ios_parsed.get("snapshot_request_id"),
                "history": ios_parsed.get("history") or ios_history_coverage(ios_parsed),
            },
            "android": {
                "name": "Google Play Console private GCS reports",
                "package": ANDROID_PACKAGE,
                "fetched_at": android_parsed.get("fetched_at"),
                "latest_confirmed_date": android_latest,
                "timezone": ANDROID_TIMEZONE,
            },
        },
        "metric_definitions": {
            "ios_impressions": "App Store Discovery and Engagement の Event=Impression。Product Page Views は含まない。",
            "ios_conversion_rate": IOS_CUSTOM_CONVERSION_DEFINITION,
            "ios_apple_official_conversion_rate": IOS_APPLE_OFFICIAL_CONVERSION_DEFINITION,
            "ios_history": (
                f"Apple の report instance は {IOS_INSTANCE_RETENTION_DAYS} 日で削除される。"
                f"28 日前期間比較には {IOS_HISTORY_DAYS_FOR_28D_COMPARE} 日分をローカルへ永続保存する。"
            ),
            "ios_first_time_downloads": "Apple Account 単位の初回ダウンロード。",
            "ios_redownloads": "再ダウンロード。Restore は含まない。",
            "ios_sessions": "オプトイン利用者のセッション。5 ユーザー未満だとレポートが生成されない。",
            "android_user_installs": "Daily User Installs。新規ユーザー獲得に近い。",
            "android_device_installs": "Daily Device Installs。再インストールを含む。",
            "android_conversion_rate": ANDROID_CONVERSION_DEFINITION,
            "android_dau_mau": "GCS 公式月次レポートに含まれないため unavailable。",
            "timezone_note": "iOS は UTC、Android インストール統計は Pacific Time。同じ暦日でも区間が一致しない。",
        },
        "ios": {
            "daily": ios_daily,
            "windows": _windows(
                ios_daily,
                ios_latest,
                IOS_SUM_KEYS,
                conversion=("first_time_downloads", "impressions"),
                conversion_definition=IOS_CUSTOM_CONVERSION_DEFINITION,
                official_conversion_unavailable=IOS_APPLE_OFFICIAL_CONVERSION_DEFINITION,
            ),
            "usage_windows": _windows(ios_daily, ios_usage_latest, ("sessions",), conversion=None),
        },
        "android": {
            "daily": android_daily,
            "windows": _windows(
                android_daily,
                android_latest,
                ANDROID_SUM_KEYS,
                conversion=("store_listing_acquisitions", "store_listing_visitors"),
                conversion_definition=ANDROID_CONVERSION_DEFINITION,
            ),
        },
        "quality": {
            "status_legend": {
                "observed": "実測値",
                "zero": "実測ゼロ",
                "missing": "欠損",
                "delayed": "掲載・確定待ち",
                "privacy_threshold": "プライバシー閾値による抑制",
                "unavailable": "このソースでは取得不可",
            }
        },
    }
    return report


def save_report(store: DataStore, report: dict[str, Any]) -> None:
    as_of = report["as_of"]
    store.write_json(report, "reports", f"growth-{as_of}.json")
    store.write_json(report, "reports", "latest.json")
    store.persist_history_copy(as_of)


def _daily_series(
    parsed: dict[str, Any],
    latest: str | None,
    as_of: date,
    *,
    platform: str,
) -> list[dict[str, Any]]:
    end = date.fromisoformat(latest) if latest else as_of - timedelta(days=1)
    start = (date.fromisoformat(latest) if latest else as_of) - timedelta(days=55)
    # 確定日以降も遅延・欠損として日別行を残す
    series_end = as_of - timedelta(days=1)
    days = []
    current = start
    while current <= series_end:
        day = current.isoformat()
        if platform == "ios":
            days.append(ios_metric_for_day(parsed, day, as_of))
        else:
            days.append(android_metric_for_day(parsed, day, as_of))
        current += timedelta(days=1)
    return days


def _windows(
    daily: list[dict[str, Any]],
    latest: str | None,
    sum_keys: Iterable[str],
    conversion: tuple[str, str] | None,
    conversion_definition: str | None = None,
    official_conversion_unavailable: str | None = None,
) -> dict[str, Any]:
    if not latest:
        empty = missing("最新確定日がありません").to_dict()
        return {
            "last_7": {"metrics": {key: empty for key in sum_keys}},
            "previous_7": {"metrics": {key: empty for key in sum_keys}},
            "last_28": {"metrics": {key: empty for key in sum_keys}},
            "previous_28": {"metrics": {key: empty for key in sum_keys}},
            "compare_7": {},
            "compare_28": {},
        }
    end = date.fromisoformat(latest)
    last_7 = _window_slice(daily, end - timedelta(days=6), end)
    prev_7 = _window_slice(daily, end - timedelta(days=13), end - timedelta(days=7))
    last_28 = _window_slice(daily, end - timedelta(days=27), end)
    prev_28 = _window_slice(daily, end - timedelta(days=55), end - timedelta(days=28))
    return {
        "last_7": _summarize_window(last_7, sum_keys, conversion, conversion_definition, official_conversion_unavailable),
        "previous_7": _summarize_window(prev_7, sum_keys, conversion, conversion_definition, official_conversion_unavailable),
        "last_28": _summarize_window(last_28, sum_keys, conversion, conversion_definition, official_conversion_unavailable),
        "previous_28": _summarize_window(prev_28, sum_keys, conversion, conversion_definition, official_conversion_unavailable),
        "compare_7": _compare_windows(
            _summarize_window(last_7, sum_keys, conversion, conversion_definition, official_conversion_unavailable),
            _summarize_window(prev_7, sum_keys, conversion, conversion_definition, official_conversion_unavailable),
            list(sum_keys) + (["conversion_rate"] if conversion else []),
        ),
        "compare_28": _compare_windows(
            _summarize_window(last_28, sum_keys, conversion, conversion_definition, official_conversion_unavailable),
            _summarize_window(prev_28, sum_keys, conversion, conversion_definition, official_conversion_unavailable),
            list(sum_keys) + (["conversion_rate"] if conversion else []),
        ),
    }


def _window_slice(daily: list[dict[str, Any]], start: date, end: date) -> list[dict[str, Any]]:
    return [row for row in daily if start.isoformat() <= row["date"] <= end.isoformat()]


def _summarize_window(
    rows: list[dict[str, Any]],
    sum_keys: Iterable[str],
    conversion: tuple[str, str] | None,
    conversion_definition: str | None = None,
    official_conversion_unavailable: str | None = None,
) -> dict[str, Any]:
    metrics: dict[str, Any] = {}
    for key in sum_keys:
        values = [_metric(row.get(key)) for row in rows]
        metrics[key] = add_values(values).to_dict() if values else missing("対象日がありません").to_dict()
    if conversion:
        # 期間転換率は日別率の平均ではなく、分子合計 ÷ 分母合計。
        num = add_values([_metric(row.get(conversion[0])) for row in rows]) if rows else missing()
        den = add_values([_metric(row.get(conversion[1])) for row in rows]) if rows else missing()
        from talk_shuffle_analytics.values import ratio

        metrics["conversion_rate"] = ratio(num, den).to_dict()
        metrics["conversion_rate_kind"] = "period_ratio"
        if conversion_definition:
            metrics["conversion_rate_definition"] = conversion_definition
        if official_conversion_unavailable:
            from talk_shuffle_analytics.values import unavailable

            metrics["apple_official_conversion_rate"] = unavailable(official_conversion_unavailable).to_dict()
    return {
        "start": rows[0]["date"] if rows else None,
        "end": rows[-1]["date"] if rows else None,
        "day_count": len(rows),
        "metrics": metrics,
        "status_counts": _status_counts(rows, list(sum_keys)),
    }


def _compare_windows(current: dict[str, Any], previous: dict[str, Any], keys: list[str]) -> dict[str, Any]:
    compared = {}
    for key in keys:
        compared[key] = compare(_metric(current["metrics"].get(key)), _metric(previous["metrics"].get(key)))
    return compared


def _status_counts(rows: list[dict[str, Any]], keys: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        for key in keys:
            status = (row.get(key) or {}).get("status") or "missing"
            counts[status] = counts.get(status, 0) + 1
    return counts


def _slim_daily(rows: list[dict[str, Any]], latest: str | None) -> list[dict[str, Any]]:
    """直近 28 日以外は内訳を落として、日別合計だけ残す。"""
    if not latest:
        return rows
    cutoff = (date.fromisoformat(latest) - timedelta(days=27)).isoformat()
    slimmed = []
    for row in rows:
        item = dict(row)
        if row["date"] < cutoff:
            item.pop("sources", None)
            item.pop("countries", None)
            item.pop("search_terms", None)
        slimmed.append(item)
    return slimmed


def _metric(payload: Any) -> MetricValue:
    if not isinstance(payload, dict):
        return missing()
    return MetricValue(payload.get("value"), payload.get("status", "missing"), payload.get("note"))
