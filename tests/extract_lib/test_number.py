from extract_lib.normalize.number import norm_number


def test_norm_number_plain():
    assert norm_number("34,229") == 34229.0


def test_norm_number_parentheses():
    assert norm_number("(1,234)") == -1234.0


def test_norm_number_reject_noise():
    assert norm_number("Representative revenue-generating activities") is None
