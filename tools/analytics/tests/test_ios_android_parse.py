from datetime import date

from talk_shuffle_analytics.android import rebuild_android_days
from talk_shuffle_analytics.ios import _merge_instance_rows, classify_report_name, summarize_ios_day
from talk_shuffle_analytics.mock_data import _build_android_rows


def test_classify_standard_reports_only():
    assert classify_report_name("App Store Discovery and Engagement Standard") == "discovery"
    assert classify_report_name("App Downloads Standard") == "downloads"
    assert classify_report_name("App Sessions Standard") == "sessions"
    assert classify_report_name("App Store Discovery and Engagement Detailed") is None


def test_ios_newer_processing_date_overwrites_without_double_count():
    store = {"dates": {}, "instances": {}}
    older = [
        {"Date": "2026-12-01", "Event": "Impression", "Page Type": "No page", "Source Type": "App Store search", "Territory": "JP", "Counts": "10", "Unique Counts": "8"}
    ]
    newer = [
        {"Date": "2026-12-01", "Event": "Impression", "Page Type": "No page", "Source Type": "App Store search", "Territory": "JP", "Counts": "15", "Unique Counts": "9"}
    ]
    _merge_instance_rows(store, "discovery", "2026-12-03", older)
    _merge_instance_rows(store, "discovery", "2026-12-04", newer)
    _merge_instance_rows(store, "discovery", "2026-12-03", older)
    metrics = store["dates"]["2026-12-01"]["metrics"]
    assert metrics["impressions"]["value"] == 15
    assert store["dates"]["2026-12-01"]["processingDate"] == "2026-12-04"


def test_ios_download_zero_is_not_missing():
    metrics = summarize_ios_day(
        "downloads",
        [{"Date": "2026-12-01", "Download Type": "Redownload", "Source Type": "App Store search", "Territory": "JP", "Counts": "1"}],
    )
    assert metrics["first_time_downloads"]["status"] == "zero"
    assert metrics["redownloads"]["value"] == 1


def test_android_rebuild_search_terms_and_privacy_other():
    rows = _build_android_rows(date(2026, 12, 28))
    days = rebuild_android_days(rows)
    sample = days["2026-12-10"]
    assert sample["metrics"]["daily_user_installs"]["value"] == 2
    assert sample["search_terms"]["talk shuffle"]["visitors"]["value"] == 6
    assert sample["search_terms"]["Other"]["visitors"]["status"] == "privacy_threshold"
    assert sample["dau"]["status"] == "unavailable"
    zero_day = days["2026-12-04"]
    assert zero_day["metrics"]["daily_user_installs"]["status"] == "zero"
