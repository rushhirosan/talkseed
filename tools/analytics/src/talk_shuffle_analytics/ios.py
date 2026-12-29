"""App Store Connect Analytics Reports API クライアントとパーサ。"""

from __future__ import annotations

import hashlib
import logging
import time
from collections import defaultdict
from datetime import date, timedelta
from typing import Any
import jwt

from talk_shuffle_analytics.constants import (
    ASC_API_BASE,
    ASC_AUDIENCE,
    IOS_APP_ID,
    IOS_APPLE_OFFICIAL_CONVERSION_DEFINITION,
    IOS_COMPLETENESS_DAYS,
    IOS_CUSTOM_CONVERSION_DEFINITION,
    IOS_HISTORY_DAYS_FOR_28D_COMPARE,
    IOS_INSTANCE_RETENTION_DAYS,
    IOS_REPORT_ALIASES,
    IOS_TIMEZONE,
)
from talk_shuffle_analytics.http import HttpClient
from talk_shuffle_analytics.secrets import AscAdminCredentials, AscSalesCredentials
from talk_shuffle_analytics.store import DataStore, utc_now_iso
from talk_shuffle_analytics.tabular import column, parse_table
from talk_shuffle_analytics.values import (
    MetricValue,
    add_values,
    delayed,
    missing,
    observed,
    parse_number,
    privacy,
    ratio,
    unavailable,
)

log = logging.getLogger(__name__)


class IosAnalyticsError(RuntimeError):
    pass


def make_asc_token(issuer_id: str, key_id: str, private_key: str, lifetime_seconds: int = 19 * 60) -> str:
    now = int(time.time())
    payload = {
        "iss": issuer_id,
        "iat": now,
        "exp": now + lifetime_seconds,
        "aud": ASC_AUDIENCE,
    }
    headers = {"alg": "ES256", "kid": key_id, "typ": "JWT"}
    return jwt.encode(payload, private_key, algorithm="ES256", headers=headers)


class AppStoreConnectClient:
    def __init__(
        self,
        http: HttpClient,
        issuer_id: str,
        key_id: str,
        private_key: str,
        app_id: str = IOS_APP_ID,
    ) -> None:
        self.http = http
        self.issuer_id = issuer_id
        self.key_id = key_id
        self.private_key = private_key
        self.app_id = app_id

    def _headers(self) -> dict[str, str]:
        token = make_asc_token(self.issuer_id, self.key_id, self.private_key)
        return {"Authorization": f"Bearer {token}", "Accept": "application/json"}

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        url = path if path.startswith("http") else f"{ASC_API_BASE}{path}"
        response = self.http.request("GET", url, headers=self._headers(), params=params)
        if response.status_code == 401:
            raise IosAnalyticsError("App Store Connect API の認証に失敗しました")
        if response.status_code == 403:
            raise IosAnalyticsError("App Store Connect API の権限が不足しています")
        response.raise_for_status()
        return response.json()

    def _get_all(self, path: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        payload = self._get(path, params)
        items.extend(payload.get("data") or [])
        next_url = (payload.get("links") or {}).get("next")
        while next_url:
            payload = self._get(next_url)
            items.extend(payload.get("data") or [])
            next_url = (payload.get("links") or {}).get("next")
        return items

    def list_requests(self, access_type: str | None = None) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": 200}
        if access_type:
            params["filter[accessType]"] = access_type
        return self._get_all(f"/v1/apps/{self.app_id}/analyticsReportRequests", params)

    def list_ongoing_requests(self) -> list[dict[str, Any]]:
        return self.list_requests("ONGOING")

    def list_snapshot_requests(self) -> list[dict[str, Any]]:
        return self.list_requests("ONE_TIME_SNAPSHOT")

    def create_request(self, access_type: str) -> dict[str, Any]:
        url = f"{ASC_API_BASE}/v1/analyticsReportRequests"
        body = {
            "data": {
                "type": "analyticsReportRequests",
                "attributes": {"accessType": access_type},
                "relationships": {"app": {"data": {"type": "apps", "id": self.app_id}}},
            }
        }
        response = self.http.request(
            "POST",
            url,
            headers={**self._headers(), "Content-Type": "application/json"},
            json=body,
        )
        if response.status_code == 409:
            raise IosAnalyticsError(f"{access_type} レポート要求が既に存在するか、競合しています")
        if response.status_code in {401, 403}:
            raise IosAnalyticsError(f"{access_type} 要求の作成には Admin 権限の API キーが必要です")
        response.raise_for_status()
        return response.json()["data"]

    def create_ongoing_request(self) -> dict[str, Any]:
        return self.create_request("ONGOING")

    def create_snapshot_request(self) -> dict[str, Any]:
        return self.create_request("ONE_TIME_SNAPSHOT")

    def list_reports(self, request_id: str) -> list[dict[str, Any]]:
        return self._get_all(
            f"/v1/analyticsReportRequests/{request_id}/reports",
            {"limit": 200},
        )

    def list_daily_instances(self, report_id: str) -> list[dict[str, Any]]:
        return self._get_all(
            f"/v1/analyticsReports/{report_id}/instances",
            {"filter[granularity]": "DAILY", "limit": 200},
        )

    def list_segments(self, instance_id: str) -> list[dict[str, Any]]:
        return self._get_all(
            f"/v1/analyticsReportInstances/{instance_id}/segments",
            {"limit": 200},
        )

    def download_segment(self, url: str) -> bytes:
        # 署名付き URL。Authorization は付けない。有効期限は約 5 分。
        response = self.http.request("GET", url, timeout=120)
        response.raise_for_status()
        return response.content


def classify_report_name(name: str) -> str | None:
    lowered = name.lower()
    if "detailed" in lowered:
        return None
    for kind, aliases in IOS_REPORT_ALIASES.items():
        for alias in aliases:
            if alias.lower() == lowered:
                return kind
        if kind == "discovery" and "discovery and engagement" in lowered and "standard" in lowered:
            return kind
        if kind == "downloads" and "download" in lowered and "install" not in lowered and "standard" in lowered:
            return kind
        if kind == "sessions" and "session" in lowered and "standard" in lowered:
            return kind
        if kind == "installs" and "installation" in lowered and "standard" in lowered:
            return kind
    return None


def _active_requests(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [item for item in items if not (item.get("attributes") or {}).get("stoppedDueToInactivity")]


def bootstrap_ongoing(http: HttpClient, creds: AscAdminCredentials, store: DataStore) -> dict[str, Any]:
    """Admin キーで ONGOING と ONE_TIME_SNAPSHOT を用意する。日次取得では使わない。"""
    client = AppStoreConnectClient(http, creds.issuer_id, creds.key_id, creds.private_key)
    ongoing_existing = _active_requests(client.list_ongoing_requests())
    if ongoing_existing:
        ongoing = ongoing_existing[0]
        ongoing_created = False
    else:
        ongoing = client.create_ongoing_request()
        ongoing_created = True

    snapshot_existing = client.list_snapshot_requests()
    if snapshot_existing:
        snapshot = snapshot_existing[0]
        snapshot_created = False
    else:
        snapshot = client.create_snapshot_request()
        snapshot_created = True

    state = store.load_state()
    state.setdefault("ios", {})
    state["ios"]["ongoing_request_id"] = ongoing["id"]
    state["ios"]["snapshot_request_id"] = snapshot["id"]
    state["ios"]["bootstrap_at"] = utc_now_iso()
    store.save_state(state)
    return {
        "ongoing_created": ongoing_created,
        "snapshot_created": snapshot_created,
        "created": ongoing_created,
        "request_id": ongoing["id"],
        "snapshot_request_id": snapshot["id"],
        "stoppedDueToInactivity": (ongoing.get("attributes") or {}).get("stoppedDueToInactivity", False),
        "note": (
            "初回生成には 1〜2 日かかることがあります。"
            "ONE_TIME_SNAPSHOT は過去データ用で、月 1 回までです。"
            "instance は 35 日で消えるため、取得後はローカルへ永続保存します。"
            "定期取得では Admin キーを使いません。"
        ),
    }


def fetch_ios(
    http: HttpClient,
    creds: AscSalesCredentials,
    store: DataStore,
    *,
    lookback_instances: int | None = None,
) -> dict[str, Any]:
    client = AppStoreConnectClient(http, creds.issuer_id, creds.key_id, creds.private_key)
    requests_ = client.list_ongoing_requests()
    active = _active_requests(requests_)
    if not active:
        stopped = [item for item in requests_ if (item.get("attributes") or {}).get("stoppedDueToInactivity")]
        if stopped:
            raise IosAnalyticsError(
                "ONGOING 要求が stoppedDueToInactivity です。Admin キーで bootstrap-ios を再実行してください"
            )
        raise IosAnalyticsError(
            "ONGOING レポート要求がありません。先に Admin キーで bootstrap-ios を実行してください"
        )

    request_id = active[0]["id"]
    parsed = store.read_json("ios", "parsed.json", default={"reports": {}})
    fetched_at = utc_now_iso()
    downloaded, skipped = _ingest_request_reports(
        client, parsed, request_id, fetched_at, lookback_instances=lookback_instances, source="ongoing"
    )

    snapshot_id = None
    snapshot_downloaded = 0
    snapshot_skipped = 0
    snapshots = client.list_snapshot_requests()
    if snapshots:
        snapshot_id = snapshots[0]["id"]
        snapshot_downloaded, snapshot_skipped = _ingest_request_reports(
            client, parsed, snapshot_id, fetched_at, lookback_instances=None, source="snapshot"
        )

    parsed["fetched_at"] = fetched_at
    parsed["timezone"] = IOS_TIMEZONE
    parsed["request_id"] = request_id
    parsed["snapshot_request_id"] = snapshot_id
    parsed["app_id"] = IOS_APP_ID
    parsed["history"] = ios_history_coverage(parsed)
    store.write_json(parsed, "ios", "parsed.json")
    store.persist_history_copy(fetched_at[:10])
    state = store.load_state()
    state.setdefault("ios", {})
    state["ios"]["last_fetch_at"] = fetched_at
    state["ios"]["ongoing_request_id"] = request_id
    state["ios"]["snapshot_request_id"] = snapshot_id
    store.save_state(state)
    return {
        "fetched_at": fetched_at,
        "request_id": request_id,
        "snapshot_request_id": snapshot_id,
        "downloaded_instances": downloaded + snapshot_downloaded,
        "skipped_instances": skipped + snapshot_skipped,
        "reports": sorted(parsed["reports"].keys()),
        "history": parsed["history"],
    }


def _ingest_request_reports(
    client: AppStoreConnectClient,
    parsed: dict[str, Any],
    request_id: str,
    fetched_at: str,
    *,
    lookback_instances: int | None,
    source: str,
) -> tuple[int, int]:
    reports = client.list_reports(request_id)
    downloaded = 0
    skipped = 0
    for report in reports:
        name = (report.get("attributes") or {}).get("name") or ""
        kind = classify_report_name(name)
        if not kind:
            continue
        instances = client.list_daily_instances(report["id"])
        instances.sort(key=lambda item: (item.get("attributes") or {}).get("processingDate") or "")
        if lookback_instances:
            instances = instances[-lookback_instances:]
        kind_store = parsed["reports"].setdefault(kind, {"name": name, "dates": {}, "instances": {}})
        kind_store["name"] = name
        for instance in instances:
            attrs = instance.get("attributes") or {}
            processing_date = attrs.get("processingDate")
            instance_id = instance["id"]
            if not processing_date:
                continue
            previous = kind_store["instances"].get(instance_id)
            if previous and previous.get("processingDate") == processing_date and previous.get("complete"):
                skipped += 1
                continue
            segments = client.list_segments(instance_id)
            rows: list[dict[str, str]] = []
            for segment in segments:
                sattrs = segment.get("attributes") or {}
                url = sattrs.get("url")
                if not url:
                    continue
                payload = client.download_segment(url)
                checksum = sattrs.get("checksum")
                if checksum:
                    digest = hashlib.md5(payload).hexdigest()
                    if digest != checksum:
                        log.warning("iOS segment checksum mismatch for %s", instance_id)
                rows.extend(parse_table(payload))
            _merge_instance_rows(kind_store, kind, processing_date, rows, source=source)
            kind_store["instances"][instance_id] = {
                "processingDate": processing_date,
                "row_count": len(rows),
                "complete": True,
                "fetched_at": fetched_at,
                "source": source,
            }
            downloaded += 1
    return downloaded, skipped


def ios_history_coverage(parsed: dict[str, Any]) -> dict[str, Any]:
    downloads = ((parsed.get("reports") or {}).get("downloads") or {}).get("dates") or {}
    days = sorted(downloads)
    return {
        "apple_instance_retention_days": IOS_INSTANCE_RETENTION_DAYS,
        "required_days_for_28d_compare": IOS_HISTORY_DAYS_FOR_28D_COMPARE,
        "stored_download_days": len(days),
        "oldest_stored_date": days[0] if days else None,
        "newest_stored_date": days[-1] if days else None,
        "sufficient_for_28d_compare": len(days) >= IOS_HISTORY_DAYS_FOR_28D_COMPARE,
        "snapshot_request_id": parsed.get("snapshot_request_id"),
    }


def _merge_instance_rows(
    kind_store: dict[str, Any],
    kind: str,
    processing_date: str,
    rows: list[dict[str, str]],
    source: str = "ongoing",
) -> None:
    by_date: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        day = column(row, "Date")
        if day:
            by_date[day].append(row)
    for day, day_rows in by_date.items():
        current = kind_store["dates"].get(day)
        # 新しい processingDate が同じ Date を上書きする。合算しない。
        # 保存済みの日付は Apple 側 instance が 35 日で消えても残す。
        if current and current.get("processingDate", "") > processing_date:
            continue
        kind_store["dates"][day] = {
            "processingDate": processing_date,
            "metrics": summarize_ios_day(kind, day_rows),
            "row_count": len(day_rows),
            "source": source,
        }


def summarize_ios_day(kind: str, rows: list[dict[str, str]]) -> dict[str, Any]:
    if kind == "discovery":
        return _summarize_discovery(rows)
    if kind == "downloads":
        return _summarize_downloads(rows)
    if kind == "sessions":
        return _summarize_sessions(rows)
    if kind == "installs":
        return _summarize_installs(rows)
    return {}


def _summarize_discovery(rows: list[dict[str, str]]) -> dict[str, Any]:
    impressions = []
    page_views = []
    unique_impressions = []
    unique_page_views = []
    by_source: dict[str, list[MetricValue]] = defaultdict(list)
    by_country: dict[str, list[MetricValue]] = defaultdict(list)
    privacy_rows = 0
    for row in rows:
        event = column(row, "Event")
        page_type = column(row, "Page Type")
        counts = parse_number(column(row, "Counts") if "Counts" in row or "counts" in {k.lower() for k in row} else row.get("Counts", ""))
        unique = parse_number(column(row, "Unique Counts", "UniqueCounts"))
        if counts.status == "privacy_threshold" or unique.status == "privacy_threshold":
            privacy_rows += 1
        source = column(row, "Source Type") or "Unavailable"
        territory = column(row, "Territory") or "Unknown"
        if event == "Impression":
            impressions.append(counts)
            unique_impressions.append(unique)
            by_source[source].append(counts)
            by_country[territory].append(counts)
        elif event == "Page view" and page_type == "Product page":
            page_views.append(counts)
            unique_page_views.append(unique)
    return {
        "impressions": add_values(impressions).to_dict() if impressions else missing("Impression 行がありません").to_dict(),
        "product_page_views": add_values(page_views).to_dict() if page_views else missing("Product page の Page view 行がありません").to_dict(),
        "unique_impressions_slice_sum": add_values(unique_impressions).to_dict()
        if unique_impressions
        else missing("Unique Counts がありません").to_dict(),
        "unique_product_page_views_slice_sum": add_values(unique_page_views).to_dict()
        if unique_page_views
        else missing("Unique Counts がありません").to_dict(),
        "by_source": {key: add_values(vals).to_dict() for key, vals in sorted(by_source.items())},
        "by_country": {key: add_values(vals).to_dict() for key, vals in sorted(by_country.items())},
        "privacy_row_count": privacy_rows,
        "notes": [
            "Analytics Reports の Impression はアイコン表示で、Product Page Views を含みません。App Store Connect 画面の Impressions 定義とは異なります。",
            "Unique Counts は行スライス内のユニーク数です。スライス横断の合計は重複し得ます。",
        ],
    }


def _summarize_downloads(rows: list[dict[str, str]]) -> dict[str, Any]:
    first = []
    redownload = []
    by_source: dict[str, list[MetricValue]] = defaultdict(list)
    by_country: dict[str, list[MetricValue]] = defaultdict(list)
    privacy_rows = 0
    for row in rows:
        download_type = column(row, "Download Type")
        counts = parse_number(column(row, "Counts"))
        if counts.status == "privacy_threshold":
            privacy_rows += 1
        source = column(row, "Source Type") or "Unavailable"
        territory = column(row, "Territory") or "Unknown"
        if download_type == "First-time Download":
            first.append(counts)
            by_source[source].append(counts)
            by_country[territory].append(counts)
        elif download_type == "Redownload":
            redownload.append(counts)
    first_total = add_values(first) if first else observed(0)
    redownload_total = add_values(redownload) if redownload else observed(0)
    return {
        "first_time_downloads": first_total.to_dict(),
        "redownloads": redownload_total.to_dict(),
        "by_source": {key: add_values(vals).to_dict() for key, vals in sorted(by_source.items())},
        "by_country": {key: add_values(vals).to_dict() for key, vals in sorted(by_country.items())},
        "privacy_row_count": privacy_rows,
        "notes": [
            "First-time Download は Apple Account 単位です。Redownload に Restore は含みません。",
        ],
    }


def _summarize_sessions(rows: list[dict[str, str]]) -> dict[str, Any]:
    if not rows:
        return {
            "sessions": privacy("利用レポートは 5 ユーザー未満だと生成されないことがあります").to_dict(),
            "unique_devices_slice_sum": privacy().to_dict(),
            "unique_devices_lower_bound": privacy().to_dict(),
        }
    sessions = [parse_number(column(row, "Sessions")) for row in rows]
    uniques = [parse_number(column(row, "Unique Devices")) for row in rows]
    unique_numeric = [item.value for item in uniques if item.value is not None]
    return {
        "sessions": add_values(sessions).to_dict(),
        "unique_devices_slice_sum": add_values(uniques).to_dict(),
        "unique_devices_lower_bound": observed(max(unique_numeric)).to_dict() if unique_numeric else privacy().to_dict(),
        "notes": [
            "Sessions / Unique Devices はオプトイン利用者のみです。",
            "Unique Devices のスライス合計は DAU そのものではありません。下限の目安として最大スライス値も出します。",
            "公式の継続率テーブルは Analytics Reports API では取得できません。",
        ],
    }


def _summarize_installs(rows: list[dict[str, str]]) -> dict[str, Any]:
    installs = []
    deletes = []
    for row in rows:
        event = column(row, "Event")
        counts = parse_number(column(row, "Counts"))
        if event == "Install":
            installs.append(counts)
        elif event == "Delete":
            deletes.append(counts)
    return {
        "installs": add_values(installs).to_dict() if installs else missing("Install 行がありません").to_dict(),
        "deletions": add_values(deletes).to_dict() if deletes else missing("Delete 行がありません").to_dict(),
        "notes": ["Installations and Deletions はオプトイン利用者ベースで、Downloads とは定義が異なります。"],
    }


def ios_metric_for_day(parsed: dict[str, Any], day: str, as_of: date) -> dict[str, Any]:
    reports = parsed.get("reports") or {}
    result: dict[str, Any] = {"date": day, "timezone": IOS_TIMEZONE}
    day_date = date.fromisoformat(day)

    discovery = ((reports.get("discovery") or {}).get("dates") or {}).get(day)
    downloads = ((reports.get("downloads") or {}).get("dates") or {}).get(day)
    sessions = ((reports.get("sessions") or {}).get("dates") or {}).get(day)
    installs = ((reports.get("installs") or {}).get("dates") or {}).get(day)

    result["impressions"] = _ios_value(discovery, "impressions", day_date, as_of, IOS_COMPLETENESS_DAYS["discovery"], reports.get("discovery"))
    result["product_page_views"] = _ios_value(
        discovery, "product_page_views", day_date, as_of, IOS_COMPLETENESS_DAYS["discovery"], reports.get("discovery")
    )
    result["first_time_downloads"] = _ios_value(
        downloads, "first_time_downloads", day_date, as_of, IOS_COMPLETENESS_DAYS["downloads"], reports.get("downloads")
    )
    result["redownloads"] = _ios_value(
        downloads, "redownloads", day_date, as_of, IOS_COMPLETENESS_DAYS["downloads"], reports.get("downloads")
    )
    impressions = _as_metric(result["impressions"])
    downloads_metric = _as_metric(result["first_time_downloads"])
    result["conversion_rate"] = ratio(downloads_metric, impressions).to_dict()
    result["conversion_rate_kind"] = "custom"
    result["conversion_rate_definition"] = IOS_CUSTOM_CONVERSION_DEFINITION
    result["apple_official_conversion_rate"] = unavailable(IOS_APPLE_OFFICIAL_CONVERSION_DEFINITION).to_dict()
    result["sessions"] = _ios_value(sessions, "sessions", day_date, as_of, IOS_COMPLETENESS_DAYS["sessions"], reports.get("sessions"))
    result["unique_devices_lower_bound"] = _ios_value(
        sessions, "unique_devices_lower_bound", day_date, as_of, IOS_COMPLETENESS_DAYS["sessions"], reports.get("sessions")
    )
    result["installs"] = _ios_value(installs, "installs", day_date, as_of, IOS_COMPLETENESS_DAYS["installs"], reports.get("installs"))
    result["deletions"] = _ios_value(installs, "deletions", day_date, as_of, IOS_COMPLETENESS_DAYS["installs"], reports.get("installs"))
    result["sources"] = {
        "impressions": (discovery or {}).get("metrics", {}).get("by_source", {}),
        "first_time_downloads": (downloads or {}).get("metrics", {}).get("by_source", {}),
    }
    result["countries"] = {
        "impressions": (discovery or {}).get("metrics", {}).get("by_country", {}),
        "first_time_downloads": (downloads or {}).get("metrics", {}).get("by_country", {}),
    }
    result["retention"] = unavailable(
        "公式の App retention 表は Analytics Reports API に含まれません。Sessions の Unique Devices を継続の参考値とします。"
    ).to_dict()
    return result


def _ios_value(
    day_payload: dict[str, Any] | None,
    key: str,
    day: date,
    as_of: date,
    completeness_days: int,
    report: dict[str, Any] | None,
) -> dict[str, Any]:
    confirmed_until = as_of - timedelta(days=completeness_days)
    if day_payload:
        metric = (day_payload.get("metrics") or {}).get(key)
        if metric:
            if day > confirmed_until and metric.get("status") in {"observed", "zero"}:
                delayed_metric = dict(metric)
                delayed_metric["status"] = "delayed"
                delayed_metric["note"] = f"確定まで最大 {completeness_days} 日かかります"
                return delayed_metric
            return metric
    if report is None:
        return missing("対象レポートがまだありません").to_dict()
    if day > confirmed_until:
        return delayed(f"確定まで最大 {completeness_days} 日かかります").to_dict()
    # 利用系レポートは閾値未満だとファイル自体が生成されない。
    if key in {"sessions", "unique_devices_lower_bound", "installs", "deletions"}:
        return privacy("5 ユーザー未満のためレポートが生成されていない可能性があります").to_dict()
    return missing("確定日のはずですが行がありません").to_dict()


def _as_metric(payload: dict[str, Any]) -> MetricValue:
    return MetricValue(payload.get("value"), payload.get("status", "missing"), payload.get("note"))


def latest_confirmed_ios_date(parsed: dict[str, Any], as_of: date) -> str | None:
    """店頭指標の確定日。Discovery(3日) と Downloads(2日) のうち遅い方に合わせる。"""
    reports = parsed.get("reports") or {}
    confirmed: list[str] = []
    for kind, completeness in (("discovery", IOS_COMPLETENESS_DAYS["discovery"]), ("downloads", IOS_COMPLETENESS_DAYS["downloads"])):
        dates = ((reports.get(kind) or {}).get("dates") or {})
        confirmed_until = as_of - timedelta(days=completeness)
        candidates = [day for day in dates if date.fromisoformat(day) <= confirmed_until]
        if candidates:
            confirmed.append(max(candidates))
    return min(confirmed) if confirmed else None


def latest_confirmed_ios_usage_date(parsed: dict[str, Any], as_of: date) -> str | None:
    dates = (((parsed.get("reports") or {}).get("sessions") or {}).get("dates") or {})
    confirmed_until = as_of - timedelta(days=IOS_COMPLETENESS_DAYS["sessions"])
    candidates = [day for day in dates if date.fromisoformat(day) <= confirmed_until]
    return max(candidates) if candidates else None
