from extract_lib.registry import all_extractors, count_summary


def test_registry_has_groups():
    summary = count_summary()
    assert "G01_readers" in summary
    assert len(all_extractors()) > 0
