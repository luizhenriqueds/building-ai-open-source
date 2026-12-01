import subprocess
import sys
import types

import pytest

from pipeline.stages.gpu import stage

ENV = {
    "DATABASE_URL": "postgresql://user:pa ss@db.example.com/app",
    "IMAGE_BASE_URL": "https://x/i",
}


def test_script_quotes_env_and_runs_the_gpu_stages():
    script = stage.build_script(ENV, "pipeline", bootstrap=False)
    assert "export DATABASE_URL='postgresql://user:pa ss@db.example.com/app'" in script
    assert script.splitlines()[-2:] == ["pipeline visual", "pipeline embed"]
    assert "ollama" not in script


def test_bootstrap_script_installs_before_running_the_stages():
    script = stage.build_script(ENV, "uv run pipeline", bootstrap=True)
    assert (
        script.index("uv sync")
        < script.index("ollama serve")
        < script.index("uv run pipeline visual")
    )
    assert "ollama pull" in script


def test_job_env_skips_an_unset_image_base_url(monkeypatch):
    monkeypatch.setattr(stage, "IMAGE_BASE_URL", None)
    assert set(stage.job_env()) == {"DATABASE_URL"}


def test_lightning_needs_its_settings(monkeypatch):
    monkeypatch.setattr(stage, "GPU_REPO", None)
    with pytest.raises(RuntimeError, match="GPU_REPO"):
        stage.check_lightning_settings(ENV)


def test_lightning_rejects_a_database_on_this_machine(monkeypatch):
    for name, value in (("GPU_REPO", "git"), ("LIGHTNING_TEAMSPACE", "t"), ("LIGHTNING_ORG", "o")):
        monkeypatch.setattr(stage, name, value)
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        stage.check_lightning_settings({"DATABASE_URL": "postgresql://u:p@127.0.0.1/db"})
    stage.check_lightning_settings(ENV)


def test_local_simulation_runs_the_script_and_fails_on_a_bad_exit():
    stage.run_locally("exit 0")
    with pytest.raises(subprocess.CalledProcessError):
        stage.run_locally("exit 3")


@pytest.fixture
def fake_studio(monkeypatch):
    calls = []

    class Studio:
        exit_code = 0

        def __init__(self, **kwargs):
            calls.append(("create", kwargs))

        def start(self, machine):
            calls.append(("start", machine))

        def run_with_exit_code(self, script):
            calls.append(("run", script))
            return "log", Studio.exit_code

        def stop(self):
            calls.append(("stop",))

    sdk = types.SimpleNamespace(Studio=Studio, Machine=types.SimpleNamespace(T4="T4"))
    monkeypatch.setitem(sys.modules, "lightning_sdk", sdk)
    monkeypatch.setattr(stage, "LIGHTNING_ORG", "org")
    return Studio, calls


def test_studio_is_started_used_and_stopped(fake_studio):
    _, calls = fake_studio
    stage.run_on_lightning("script")
    assert [call[0] for call in calls] == ["create", "start", "run", "stop"]
    assert calls[0][1]["org"] == "org"


def test_studio_is_stopped_when_the_job_fails(fake_studio):
    studio, calls = fake_studio
    studio.exit_code = 1
    with pytest.raises(RuntimeError, match="exit code 1"):
        stage.run_on_lightning("script")
    assert calls[-1] == ("stop",)
