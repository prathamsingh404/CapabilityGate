from typer.testing import CliRunner

from capabilitygate.cli import app


def test_commands(tmp_path, monkeypatch):
    monkeypatch.setenv("CG_DB", str(tmp_path / "gateway"))
    c = CliRunner()
    assert c.invoke(app, ["demo"]).exit_code == 0
    assert (
        c.invoke(app, ["policy", "test", "policies/demo.json", "policies/tests.json"]).exit_code
        == 0
    )
    assert c.invoke(app, ["principal", "list"]).exit_code != 0
