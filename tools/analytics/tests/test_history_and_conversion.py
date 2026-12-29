from datetime import date
from pathlib import Path

from talk_shuffle_analytics.aggregate import build_report
from talk_shuffle_analytics.ios import fetch_ios
from talk_shuffle_analytics.mock_data import load_mock_store
from talk_shuffle_analytics.secrets import AscSalesCredentials
from talk_shuffle_analytics.store import DataStore
from talk_shuffle_analytics.values import add_values, observed, ratio
from tests.conftest import FakeHttp
from tests.test_fetch_clients import _ec_pem
import gzip


def test_period_conversion_is_not_average_of_daily_rates():
    # 1/10=0.1 と 9/10=0.9 の平均は 0.5 だが、期間率は 10/20=0.5 ではなく別例で差を出す
    day_a = ratio(observed(1), observed(100))
    day_b = ratio(observed(9), observed(10))
    average = (day_a.value + day_b.value) / 2
    period = ratio(add_values([observed(1), observed(9)]), add_values([observed(100), observed(10)]))
    assert period.value == round(10 / 110, 6)
    assert period.value != round(average, 6)


def test_persisted_ios_history_survives_missing_apple_instances(tmp_path: Path):
    store = DataStore(tmp_path)
    as_of = date(2026, 12, 28)
    load_mock_store(store, as_of)
    parsed = store.read_json("ios", "parsed.json")
    assert "2026-10-20" in parsed["reports"]["downloads"]["dates"]
    # Apple 側から古い instance が消えても、保存済み日付は残す
    parsed["reports"]["downloads"]["dates"].pop("2026-12-20", None)
    store.write_json(parsed, "ios", "parsed.json")
    store.persist_history_copy("2026-12-28")
    restored = store.read_json("history", "2026-12-28", "ios-parsed.json")
    assert "2026-10-20" in restored["reports"]["downloads"]["dates"]


def test_snapshot_backfill_keeps_older_dates(tmp_path: Path):
    pem = _ec_pem()
    http = FakeHttp()

    def list_requests(params=None, **_kwargs):
        access = (params or {}).get("filter[accessType]")
        if access == "ONE_TIME_SNAPSHOT":
            return {"data": [{"id": "snap-1", "attributes": {"accessType": "ONE_TIME_SNAPSHOT"}}], "links": {}}
        return {"data": [{"id": "req-1", "attributes": {"accessType": "ONGOING", "stoppedDueToInactivity": False}}], "links": {}}

    http.add("GET", "https://api.appstoreconnect.apple.com/v1/apps/6760679042/analyticsReportRequests", list_requests)
    http.add(
        "GET",
        "https://api.appstoreconnect.apple.com/v1/analyticsReportRequests/req-1/reports",
        {"data": [{"id": "rep-dl", "attributes": {"name": "App Downloads Standard"}}], "links": {}},
    )
    http.add(
        "GET",
        "https://api.appstoreconnect.apple.com/v1/analyticsReportRequests/snap-1/reports",
        {"data": [{"id": "rep-snap", "attributes": {"name": "App Downloads Standard"}}], "links": {}},
    )
    http.add(
        "GET",
        "https://api.appstoreconnect.apple.com/v1/analyticsReports/rep-dl/instances",
        {"data": [{"id": "inst-new", "attributes": {"processingDate": "2026-12-26"}}], "links": {}},
    )
    http.add(
        "GET",
        "https://api.appstoreconnect.apple.com/v1/analyticsReports/rep-snap/instances",
        {"data": [{"id": "inst-old", "attributes": {"processingDate": "2026-11-01"}}], "links": {}},
    )
    recent = "Date\tDownload Type\tSource Type\tTerritory\tCounts\n2026-12-24\tFirst-time Download\tApp Store search\tJP\t2\n"
    old = "Date\tDownload Type\tSource Type\tTerritory\tCounts\n2026-10-20\tFirst-time Download\tApp Store search\tJP\t1\n"
    http.add(
        "GET",
        "https://api.appstoreconnect.apple.com/v1/analyticsReportInstances/inst-new/segments",
        {"data": [{"id": "seg-new", "attributes": {"url": "https://example.test/new.gz"}}], "links": {}},
    )
    http.add(
        "GET",
        "https://api.appstoreconnect.apple.com/v1/analyticsReportInstances/inst-old/segments",
        {"data": [{"id": "seg-old", "attributes": {"url": "https://example.test/old.gz"}}], "links": {}},
    )
    http.add("GET", "https://example.test/new.gz", gzip.compress(recent.encode("utf-8")))
    http.add("GET", "https://example.test/old.gz", gzip.compress(old.encode("utf-8")))

    store = DataStore(tmp_path)
    result = fetch_ios(http, AscSalesCredentials("issuer", "sales-key", pem), store)
    parsed = store.read_json("ios", "parsed.json")
    assert "2026-10-20" in parsed["reports"]["downloads"]["dates"]
    assert "2026-12-24" in parsed["reports"]["downloads"]["dates"]
    assert result["snapshot_request_id"] == "snap-1"
    report = build_report(store, date(2026, 12, 28))
    assert report["sources"]["ios"]["history"]["oldest_stored_date"] == "2026-10-20"
