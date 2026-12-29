import gzip
from datetime import date
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

from talk_shuffle_analytics.android import fetch_android
from talk_shuffle_analytics.http import HttpResponse
from talk_shuffle_analytics.ios import bootstrap_ongoing, fetch_ios
from talk_shuffle_analytics.secrets import AscAdminCredentials, AscSalesCredentials, PlayCredentials
from talk_shuffle_analytics.store import DataStore
from tests.conftest import FakeHttp


def _ec_pem() -> str:
    key = ec.generate_private_key(ec.SECP256R1())
    return key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("ascii")


def _request_list(params=None, **_kwargs):
    access = (params or {}).get("filter[accessType]")
    data = []
    if access in {None, "ONGOING"} and _request_list.ongoing:
        data.append({"id": "req-1", "attributes": {"accessType": "ONGOING", "stoppedDueToInactivity": False}})
    if access in {None, "ONE_TIME_SNAPSHOT"} and _request_list.snapshot:
        data.append({"id": "snap-1", "attributes": {"accessType": "ONE_TIME_SNAPSHOT", "stoppedDueToInactivity": False}})
    return {"data": data, "links": {}}


_request_list.ongoing = False
_request_list.snapshot = False


def test_bootstrap_creates_ongoing_and_snapshot_once(tmp_path: Path):
    _request_list.ongoing = False
    _request_list.snapshot = False
    http = FakeHttp()
    http.add(
        "GET",
        "https://api.appstoreconnect.apple.com/v1/apps/6760679042/analyticsReportRequests",
        _request_list,
    )

    def create_request(json=None, **_kwargs):
        access = json["data"]["attributes"]["accessType"]
        if access == "ONGOING":
            _request_list.ongoing = True
            return {"data": {"id": "req-1", "attributes": {"accessType": "ONGOING", "stoppedDueToInactivity": False}}}
        _request_list.snapshot = True
        return {"data": {"id": "snap-1", "attributes": {"accessType": "ONE_TIME_SNAPSHOT", "stoppedDueToInactivity": False}}}

    http.add("POST", "https://api.appstoreconnect.apple.com/v1/analyticsReportRequests", create_request)
    store = DataStore(tmp_path)
    creds = AscAdminCredentials("issuer", "admin-key", _ec_pem())
    first = bootstrap_ongoing(http, creds, store)
    assert first["ongoing_created"] is True
    assert first["snapshot_created"] is True
    second = bootstrap_ongoing(http, creds, store)
    assert second["ongoing_created"] is False
    assert second["snapshot_created"] is False
    posts = [call for call in http.calls if call.method == "POST"]
    assert len(posts) == 2


def test_fetch_ios_downloads_standard_reports(tmp_path: Path):
    pem = _ec_pem()
    http = FakeHttp()
    def list_requests(params=None, **_kwargs):
        access = (params or {}).get("filter[accessType]")
        if access == "ONE_TIME_SNAPSHOT":
            return {"data": [], "links": {}}
        return {
            "data": [{"id": "req-1", "attributes": {"accessType": "ONGOING", "stoppedDueToInactivity": False}}],
            "links": {},
        }

    http.add(
        "GET",
        "https://api.appstoreconnect.apple.com/v1/apps/6760679042/analyticsReportRequests",
        list_requests,
    )
    http.add(
        "GET",
        "https://api.appstoreconnect.apple.com/v1/analyticsReportRequests/req-1/reports",
        {
            "data": [
                {"id": "rep-d", "attributes": {"name": "App Store Discovery and Engagement Standard"}},
                {"id": "rep-dl", "attributes": {"name": "App Downloads Standard"}},
            ],
            "links": {},
        },
    )
    http.add(
        "GET",
        "https://api.appstoreconnect.apple.com/v1/analyticsReports/rep-d/instances",
        {"data": [{"id": "inst-d", "attributes": {"granularity": "DAILY", "processingDate": "2026-12-26"}}], "links": {}},
    )
    http.add(
        "GET",
        "https://api.appstoreconnect.apple.com/v1/analyticsReports/rep-dl/instances",
        {"data": [{"id": "inst-dl", "attributes": {"granularity": "DAILY", "processingDate": "2026-12-26"}}], "links": {}},
    )
    tsv = (
        "Date\tEvent\tPage Type\tSource Type\tTerritory\tCounts\tUnique Counts\n"
        "2026-12-24\tImpression\tNo page\tApp Store search\tJP\t11\t9\n"
        "2026-12-24\tPage view\tProduct page\tApp Store search\tJP\t4\t3\n"
    )
    downloads = "Date\tDownload Type\tSource Type\tTerritory\tCounts\n2026-12-24\tFirst-time Download\tApp Store search\tJP\t2\n"
    http.add(
        "GET",
        "https://api.appstoreconnect.apple.com/v1/analyticsReportInstances/inst-d/segments",
        {"data": [{"id": "seg-d", "attributes": {"url": "https://example.test/d.gz"}}], "links": {}},
    )
    http.add(
        "GET",
        "https://api.appstoreconnect.apple.com/v1/analyticsReportInstances/inst-dl/segments",
        {"data": [{"id": "seg-dl", "attributes": {"url": "https://example.test/dl.gz"}}], "links": {}},
    )
    http.add("GET", "https://example.test/d.gz", gzip.compress(tsv.encode("utf-8")))
    http.add("GET", "https://example.test/dl.gz", gzip.compress(downloads.encode("utf-8")))

    store = DataStore(tmp_path)
    result = fetch_ios(http, AscSalesCredentials("issuer", "sales-key", pem), store)
    assert result["downloaded_instances"] == 2
    parsed = store.read_json("ios", "parsed.json")
    day = parsed["reports"]["discovery"]["dates"]["2026-12-24"]["metrics"]
    assert day["impressions"]["value"] == 11
    # 再取得しても同じ instance は skip
    again = fetch_ios(http, AscSalesCredentials("issuer", "sales-key", pem), store)
    assert again["skipped_instances"] == 2
    parsed_again = store.read_json("ios", "parsed.json")
    assert parsed_again["reports"]["discovery"]["dates"]["2026-12-24"]["metrics"]["impressions"]["value"] == 11


def test_fetch_android_skips_same_generation(tmp_path: Path, monkeypatch):
    store = DataStore(tmp_path)
    csv_installs = (
        "Date,Package Name,Country,Daily Device Installs,Daily Device Uninstalls,Daily User Installs,Daily User Uninstalls,Installs on active devices\n"
        "2026-12-20,com.talkseed.app,JP,3,1,2,1,20\n"
    ).encode("utf-16")
    csv_store = (
        "Date,Package name,Country,Store listing acquisitions,Store listing visitors,Store listing conversion rate\n"
        "2026-12-20,com.talkseed.app,JP,2,10,0.2\n"
    ).encode("utf-16")
    csv_traffic = (
        "Date,Package name,Traffic source,Search term,UTM source,UTM campaign,Store listing acquisitions,Store listing visitors,Store listing conversion rate\n"
        "2026-12-20,com.talkseed.app,Google Play search,talk shuffle,,,1,6,0.16\n"
    ).encode("utf-16")

    class StubClient:
        def __init__(self, http, creds):
            self.bucket = creds.bucket

        def list_objects(self, prefix):
            if "installs" in prefix:
                return [{"name": "stats/installs/installs_com.talkseed.app_202612_country.csv", "generation": "11"}]
            return [
                {"name": "stats/store_performance/store_performance_com.talkseed.app_202612_country.csv", "generation": "21"},
                {"name": "stats/store_performance/store_performance_com.talkseed.app_202612_traffic_source.csv", "generation": "22"},
            ]

        def download(self, name):
            if "installs_" in name:
                return csv_installs
            if name.endswith("_country.csv"):
                return csv_store
            return csv_traffic

    monkeypatch.setattr("talk_shuffle_analytics.android.PlayGcsClient", StubClient)
    creds = PlayCredentials("pubsite_prod_rev_dummy", {"private_key": "x", "client_email": "a@b"})
    first = fetch_android(FakeHttp(), creds, store, as_of=date(2026, 12, 28))
    assert first["downloaded_files"] == 3
    second = fetch_android(FakeHttp(), creds, store, as_of=date(2026, 12, 28))
    assert second["skipped_files"] == 3
    parsed = store.read_json("android", "parsed.json")
    assert parsed["days"]["2026-12-20"]["metrics"]["store_listing_visitors"]["value"] == 10
