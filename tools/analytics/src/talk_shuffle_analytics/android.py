"""Google Play Console の非公開 GCS レポート取得とパーサ。"""

from __future__ import annotations

import logging
from collections import defaultdict
from datetime import date
from typing import Any
from urllib.parse import quote

from google.auth.transport.requests import Request
from google.oauth2 import service_account

from talk_shuffle_analytics.constants import (
    ANDROID_MAX_DELAY_DAYS,
    ANDROID_PACKAGE,
    ANDROID_TIMEZONE,
    GCS_API_BASE,
    GCS_READ_SCOPE,
)
from talk_shuffle_analytics.http import HttpClient
from talk_shuffle_analytics.secrets import PlayCredentials
from talk_shuffle_analytics.store import DataStore, utc_now_iso
from talk_shuffle_analytics.tabular import column, parse_table
from talk_shuffle_analytics.values import (
    MetricValue,
    add_values,
    delayed,
    missing,
    parse_number,
    privacy,
    ratio,
    unavailable,
)

log = logging.getLogger(__name__)


class AndroidAnalyticsError(RuntimeError):
    pass


class PlayGcsClient:
    def __init__(self, http: HttpClient, creds: PlayCredentials) -> None:
        self.http = http
        self.bucket = creds.bucket
        self._credentials = service_account.Credentials.from_service_account_info(
            creds.service_account_info,
            scopes=[GCS_READ_SCOPE],
        )

    def _token(self) -> str:
        if not self._credentials.valid:
            self._credentials.refresh(Request())
        if not self._credentials.token:
            raise AndroidAnalyticsError("Google Cloud Storage のアクセストークンを取得できませんでした")
        return self._credentials.token

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._token()}"}

    def list_objects(self, prefix: str) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        page_token = None
        while True:
            params: dict[str, Any] = {"prefix": prefix, "maxResults": 1000}
            if page_token:
                params["pageToken"] = page_token
            url = f"{GCS_API_BASE}/b/{self.bucket}/o"
            response = self.http.request("GET", url, headers=self._headers(), params=params)
            if response.status_code in {401, 403}:
                raise AndroidAnalyticsError("Play レポートバケットへの読み取り権限がありません")
            response.raise_for_status()
            payload = response.json()
            items.extend(payload.get("items") or [])
            page_token = payload.get("nextPageToken")
            if not page_token:
                break
        return items

    def download(self, object_name: str) -> bytes:
        encoded = quote(object_name, safe="")
        url = f"{GCS_API_BASE}/b/{self.bucket}/o/{encoded}"
        response = self.http.request("GET", url, headers=self._headers(), params={"alt": "media"}, timeout=120)
        if response.status_code == 404:
            raise AndroidAnalyticsError(f"オブジェクトが見つかりません: {object_name}")
        response.raise_for_status()
        return response.content


def fetch_android(
    http: HttpClient,
    creds: PlayCredentials,
    store: DataStore,
    *,
    as_of: date | None = None,
    months: int = 3,
) -> dict[str, Any]:
    as_of = as_of or date.today()
    client = PlayGcsClient(http, creds)
    wanted_months = _recent_months(as_of, months)
    prefixes = [
        f"stats/installs/installs_{ANDROID_PACKAGE}_",
        f"stats/store_performance/store_performance_{ANDROID_PACKAGE}_",
    ]
    listed: list[dict[str, Any]] = []
    for prefix in prefixes:
        listed.extend(client.list_objects(prefix))

    parsed = store.read_json("android", "parsed.json", default={"files": {}, "days": {}})
    fetched_at = utc_now_iso()
    downloaded = 0
    skipped = 0

    for item in listed:
        name = item.get("name") or ""
        if not any(month in name for month in wanted_months):
            continue
        generation = str(item.get("generation") or item.get("etag") or "")
        previous = parsed["files"].get(name)
        if previous and previous.get("generation") == generation:
            skipped += 1
            continue
        payload = client.download(name)
        rows = parse_table(payload)
        parsed["files"][name] = {
            "generation": generation,
            "updated": item.get("updated"),
            "row_count": len(rows),
            "fetched_at": fetched_at,
            "kind": _file_kind(name),
        }
        parsed.setdefault("raw_rows", {})[name] = rows
        downloaded += 1

    parsed["days"] = rebuild_android_days(parsed.get("raw_rows") or {})
    parsed["fetched_at"] = fetched_at
    parsed["timezone"] = ANDROID_TIMEZONE
    parsed["package"] = ANDROID_PACKAGE
    parsed["bucket"] = creds.bucket
    # 生 CSV 行は集計に必要な集約だけ残し、ファイル単位の行は再構築用に保持する。
    store.write_json(parsed, "android", "parsed.json")
    state = store.load_state()
    state.setdefault("android", {})
    state["android"]["last_fetch_at"] = fetched_at
    store.save_state(state)
    return {
        "fetched_at": fetched_at,
        "downloaded_files": downloaded,
        "skipped_files": skipped,
        "day_count": len(parsed["days"]),
    }


def rebuild_android_days(raw_rows: dict[str, list[dict[str, str]]]) -> dict[str, Any]:
    days: dict[str, Any] = {}
    for name, rows in raw_rows.items():
        kind = _file_kind(name)
        for row in rows:
            day = column(row, "Date")
            if not day:
                continue
            bucket = days.setdefault(day, _empty_android_day())
            if kind == "installs_country":
                _add_install_row(bucket, row)
            elif kind == "store_country":
                _add_store_country_row(bucket, row)
            elif kind == "store_traffic":
                _add_store_traffic_row(bucket, row)
    for day, payload in days.items():
        _finalize_android_day(payload)
    return days


def _empty_android_day() -> dict[str, Any]:
    return {
        "daily_device_installs": [],
        "daily_device_uninstalls": [],
        "daily_user_installs": [],
        "daily_user_uninstalls": [],
        "installs_on_active_devices": [],
        "installs_by_country": defaultdict(list),
        "store_listing_visitors_country": [],
        "store_listing_acquisitions_country": [],
        "store_by_country": {},
        "store_by_source": defaultdict(lambda: {"visitors": [], "acquisitions": []}),
        "search_terms": defaultdict(lambda: {"visitors": [], "acquisitions": []}),
        "privacy_flags": [],
    }


def _add_install_row(bucket: dict[str, Any], row: dict[str, str]) -> None:
    country = column(row, "Country") or "Unknown"
    device_installs = parse_number(column(row, "Daily Device Installs"))
    device_uninstalls = parse_number(column(row, "Daily Device Uninstalls"))
    user_installs = parse_number(column(row, "Daily User Installs"))
    user_uninstalls = parse_number(column(row, "Daily User Uninstalls"))
    active = parse_number(column(row, "Installs on active devices", "Installs on Active Devices"))
    bucket["daily_device_installs"].append(device_installs)
    bucket["daily_device_uninstalls"].append(device_uninstalls)
    bucket["daily_user_installs"].append(user_installs)
    bucket["daily_user_uninstalls"].append(user_uninstalls)
    bucket["installs_on_active_devices"].append(active)
    bucket["installs_by_country"][country].append(user_installs)


def _add_store_country_row(bucket: dict[str, Any], row: dict[str, str]) -> None:
    country = column(row, "Country", "Country/region") or "Unknown"
    visitors = parse_number(column(row, "Store listing visitors"))
    acquisitions = parse_number(column(row, "Store listing acquisitions"))
    bucket["store_listing_visitors_country"].append(visitors)
    bucket["store_listing_acquisitions_country"].append(acquisitions)
    bucket["store_by_country"][country] = {
        "visitors": visitors.to_dict(),
        "acquisitions": acquisitions.to_dict(),
        "conversion_rate": ratio(acquisitions, visitors).to_dict(),
    }


def _add_store_traffic_row(bucket: dict[str, Any], row: dict[str, str]) -> None:
    source = column(row, "Traffic source") or "Other"
    search_term = column(row, "Search term")
    visitors = parse_number(column(row, "Store listing visitors"))
    acquisitions = parse_number(column(row, "Store listing acquisitions"))
    if source == "Other":
        bucket["privacy_flags"].append("traffic_source_other")
        visitors = privacy("Traffic source が Other のため閾値未満の可能性があります")
        acquisitions = privacy("Traffic source が Other のため閾値未満の可能性があります")
    bucket["store_by_source"][source]["visitors"].append(visitors)
    bucket["store_by_source"][source]["acquisitions"].append(acquisitions)
    if search_term:
        if search_term == "Other":
            bucket["privacy_flags"].append("search_term_other")
            visitors = privacy("検索語が Other のため閾値未満です")
            acquisitions = privacy("検索語が Other のため閾値未満です")
        bucket["search_terms"][search_term]["visitors"].append(visitors)
        bucket["search_terms"][search_term]["acquisitions"].append(acquisitions)


def _finalize_android_day(payload: dict[str, Any]) -> None:
    visitors = add_values(payload["store_listing_visitors_country"]) if payload["store_listing_visitors_country"] else missing("store_performance country がありません")
    acquisitions = (
        add_values(payload["store_listing_acquisitions_country"])
        if payload["store_listing_acquisitions_country"]
        else missing("store_performance country がありません")
    )
    payload["metrics"] = {
        "daily_device_installs": _sum_or_missing(payload["daily_device_installs"], "installs country がありません").to_dict(),
        "daily_device_uninstalls": _sum_or_missing(payload["daily_device_uninstalls"], "installs country がありません").to_dict(),
        "daily_user_installs": _sum_or_missing(payload["daily_user_installs"], "installs country がありません").to_dict(),
        "daily_user_uninstalls": _sum_or_missing(payload["daily_user_uninstalls"], "installs country がありません").to_dict(),
        "installs_on_active_devices": _last_or_sum_level(payload["installs_on_active_devices"]).to_dict(),
        "store_listing_visitors": visitors.to_dict(),
        "store_listing_acquisitions": acquisitions.to_dict(),
        "conversion_rate": ratio(acquisitions, visitors).to_dict(),
        "conversion_rate_definition": "その日の Store listing acquisitions / Store listing visitors",
    }
    payload["countries"] = {
        "user_installs": {key: add_values(vals).to_dict() for key, vals in sorted(payload["installs_by_country"].items())},
        "store": payload["store_by_country"],
    }
    payload["sources"] = {
        key: {
            "visitors": add_values(vals["visitors"]).to_dict(),
            "acquisitions": add_values(vals["acquisitions"]).to_dict(),
            "conversion_rate": ratio(add_values(vals["acquisitions"]), add_values(vals["visitors"])).to_dict(),
        }
        for key, vals in sorted(payload["store_by_source"].items())
    }
    payload["search_terms"] = {
        key: {
            "visitors": add_values(vals["visitors"]).to_dict(),
            "acquisitions": add_values(vals["acquisitions"]).to_dict(),
        }
        for key, vals in sorted(payload["search_terms"].items())
    }
    payload["dau"] = unavailable(
        "DAU は Play Console 画面では確認できますが、公式の GCS 月次レポート一覧には含まれません。"
    ).to_dict()
    payload["mau"] = unavailable(
        "MAU は Play Console 画面では確認できますが、公式の GCS 月次レポート一覧には含まれません。"
    ).to_dict()
    # JSON 化できる形へ
    for key in (
        "daily_device_installs",
        "daily_device_uninstalls",
        "daily_user_installs",
        "daily_user_uninstalls",
        "installs_on_active_devices",
        "installs_by_country",
        "store_listing_visitors_country",
        "store_listing_acquisitions_country",
        "store_by_country",
        "store_by_source",
    ):
        payload.pop(key, None)


def _sum_or_missing(values: list[MetricValue], note: str) -> MetricValue:
    if not values:
        return missing(note)
    return add_values(values)


def _last_or_sum_level(values: list[MetricValue]) -> MetricValue:
    # 国別の active devices は加算すると重複するため、国別値の合計を「参考の上限」として扱う。
    if not values:
        return missing("Installs on active devices がありません")
    total = add_values(values)
    return MetricValue(
        total.value,
        total.status,
        "国別 Installs on active devices の合計です。DAU/MAU ではありません。",
    )


def android_metric_for_day(parsed: dict[str, Any], day: str, as_of: date) -> dict[str, Any]:
    days = parsed.get("days") or {}
    payload = days.get(day)
    day_date = date.fromisoformat(day)
    latest = latest_available_android_date(parsed)
    result: dict[str, Any] = {"date": day, "timezone": ANDROID_TIMEZONE}
    if payload:
        result.update(payload.get("metrics") or {})
        result["countries"] = payload.get("countries") or {}
        result["sources"] = payload.get("sources") or {}
        result["search_terms"] = payload.get("search_terms") or {}
        result["dau"] = payload.get("dau")
        result["mau"] = payload.get("mau")
        return result
    if latest is None:
        result.update(_android_missing_metrics(missing("Play レポートがまだありません")))
        return result
    latest_date = date.fromisoformat(latest)
    if day_date > latest_date:
        status_metric = delayed(f"Play レポートは通常 {ANDROID_MAX_DELAY_DAYS} 日以内に掲載されます")
        result.update(_android_missing_metrics(status_metric))
        return result
    result.update(_android_missing_metrics(missing("該当日の行がありません")))
    return result


def _android_missing_metrics(metric: MetricValue) -> dict[str, Any]:
    keys = (
        "daily_device_installs",
        "daily_device_uninstalls",
        "daily_user_installs",
        "daily_user_uninstalls",
        "installs_on_active_devices",
        "store_listing_visitors",
        "store_listing_acquisitions",
        "conversion_rate",
    )
    payload = {key: metric.to_dict() for key in keys}
    payload["dau"] = unavailable("GCS 月次レポートでは DAU を取得できません").to_dict()
    payload["mau"] = unavailable("GCS 月次レポートでは MAU を取得できません").to_dict()
    payload["countries"] = {}
    payload["sources"] = {}
    payload["search_terms"] = {}
    return payload


def latest_available_android_date(parsed: dict[str, Any]) -> str | None:
    days = parsed.get("days") or {}
    return max(days) if days else None


def _file_kind(name: str) -> str:
    if "/installs/" in name and name.endswith("_country.csv"):
        return "installs_country"
    if "/store_performance/" in name and name.endswith("_country.csv"):
        return "store_country"
    if "/store_performance/" in name and name.endswith("_traffic_source.csv"):
        return "store_traffic"
    return "other"


def _recent_months(as_of: date, months: int) -> list[str]:
    values = []
    year = as_of.year
    month = as_of.month
    for _ in range(months):
        values.append(f"{year:04d}{month:02d}")
        month -= 1
        if month == 0:
            month = 12
            year -= 1
    return values
