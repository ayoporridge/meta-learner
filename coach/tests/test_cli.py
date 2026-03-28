import pytest
from typer.testing import CliRunner
from meta_learner.cli import app

runner = CliRunner()


def test_cli_methods_list(kb_path, monkeypatch):
    monkeypatch.setenv(
        "META_LEARNER_KB_PATH",
        str(kb_path),
    )
    result = runner.invoke(app, ["methods", "list"])
    assert result.exit_code == 0
    assert "间隔重复" in result.stdout or "spaced-repetition" in result.stdout
    assert "主动回忆" in result.stdout or "active-recall" in result.stdout


def test_cli_methods_show(kb_path, monkeypatch):
    monkeypatch.setenv(
        "META_LEARNER_KB_PATH",
        str(kb_path),
    )
    result = runner.invoke(app, ["methods", "show", "spaced-repetition"])
    assert result.exit_code == 0
    assert "间隔重复" in result.stdout


def test_cli_methods_show_not_found(kb_path, monkeypatch):
    monkeypatch.setenv(
        "META_LEARNER_KB_PATH",
        str(kb_path),
    )
    result = runner.invoke(app, ["methods", "show", "nonexistent"])
    assert result.exit_code == 0
    assert "找不到" in result.stdout or "not found" in result.stdout.lower()


def test_cli_profile_show_no_profile(tmp_path, monkeypatch):
    monkeypatch.setenv("META_LEARNER_DATA_DIR", str(tmp_path / "data"))
    result = runner.invoke(app, ["profile", "show"])
    assert result.exit_code == 0
    assert "没有" in result.stdout or "no profile" in result.stdout.lower()
