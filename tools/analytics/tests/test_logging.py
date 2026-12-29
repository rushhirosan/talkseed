from talk_shuffle_analytics.logging_util import redact


def test_redact_hides_tokens_and_keys():
    text = "Authorization: Bearer ya29.secret-token refresh_token=1//abc"
    redacted = redact(text)
    assert "ya29.secret-token" not in redacted
    assert "1//abc" not in redacted
