from stages.report import _safe_url


def test_safe_url_allows_only_https_urls():
    assert _safe_url("https://example.com/profile") == "https://example.com/profile"
    assert _safe_url("http://example.com/profile") == ""
    assert _safe_url("javascript:alert(1)") == ""
    assert _safe_url(None) == ""
