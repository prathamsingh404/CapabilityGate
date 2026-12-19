from capabilitygate.benchmark import run


def test_measure(tmp_path):
    result = run(tmp_path, 4, 2)
    assert result["newly_blocked"] == 4 and not result["failures"]
