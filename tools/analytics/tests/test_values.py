from talk_shuffle_analytics.values import add_values, compare, observed, parse_number, privacy, ratio


def test_parse_number_distinguishes_zero_blank_and_missing():
    assert parse_number("0").status == "zero"
    assert parse_number("0").value == 0
    assert parse_number("").status == "privacy_threshold"
    assert parse_number(None).status == "missing"
    assert parse_number("Other").status == "privacy_threshold"
    assert parse_number("12").status == "observed"


def test_ratio_and_compare_keep_status():
    conversion = ratio(observed(2), observed(10))
    assert conversion.value == 0.2
    blocked = ratio(observed(2), privacy())
    assert blocked.status == "privacy_threshold"
    compared = compare(observed(10), observed(5))
    assert compared["delta"] == 5
    assert compared["delta_ratio"] == 1
    incomparable = compare(privacy(), observed(5))
    assert incomparable["comparable"] is False


def test_add_values_marks_partial_privacy_as_lower_bound():
    total = add_values([observed(3), privacy(), observed(0)])
    assert total.value == 3
    assert "下限" in (total.note or "")
