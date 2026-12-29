import gzip

from talk_shuffle_analytics.tabular import parse_table


def test_parse_utf16_csv_and_gzip_tsv():
    csv_text = "Date,Country,Daily User Installs\n2026-12-01,JP,2\n"
    utf16 = csv_text.encode("utf-16")
    rows = parse_table(utf16)
    assert rows[0]["Country"] == "JP"
    assert rows[0]["Daily User Installs"] == "2"

    tsv = "Date\tEvent\tCounts\n2026-12-01\tImpression\t9\n"
    rows = parse_table(gzip.compress(tsv.encode("utf-8")))
    assert rows[0]["Event"] == "Impression"
    assert rows[0]["Counts"] == "9"
