from extract_lib.normalize.scale import norm_scale


def test_scale_million():
    v, m = norm_scale(2, "in millions")
    assert v == 2_000_000
    assert m == 1e6
