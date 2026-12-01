import logging
import shlex
import subprocess
import sys
from pathlib import Path

from pipeline.common.config import DATABASE_URL, EMBED_MODEL, IMAGE_BASE_URL, VISUAL_MODEL
from pipeline.stages.gpu.config import (
    GPU_BRANCH,
    GPU_MACHINE,
    GPU_REPO,
    GPU_RUNNER,
    GPU_STAGES,
    GPU_STUDIO_NAME,
    LIGHTNING_ORG,
    LIGHTNING_TEAMSPACE,
    LIGHTNING_USERNAME,
    LOCAL_HOSTS,
    OLLAMA_START_WAIT_SECONDS,
)

logger = logging.getLogger(__name__)


def job_env() -> dict[str, str]:
    """Settings the GPU machine needs to reach the database and the photos."""
    env = {"DATABASE_URL": DATABASE_URL}
    if IMAGE_BASE_URL:
        env["IMAGE_BASE_URL"] = IMAGE_BASE_URL
    return env


def check_lightning_settings(env: dict[str, str]) -> None:
    """Fail before starting a paid machine that could not do its job.

    Args:
        env: Settings that will be sent to the GPU machine.
    """
    missing = [
        name
        for name, value in (("GPU_REPO", GPU_REPO), ("LIGHTNING_TEAMSPACE", LIGHTNING_TEAMSPACE))
        if not value
    ]
    if not (LIGHTNING_ORG or LIGHTNING_USERNAME):
        missing.append("LIGHTNING_ORG or LIGHTNING_USERNAME")
    if missing:
        raise RuntimeError(f"Set these before using the lightning runner: {', '.join(missing)}")
    if any(host in env["DATABASE_URL"] for host in LOCAL_HOSTS):
        raise RuntimeError("DATABASE_URL points at this machine; the GPU machine cannot reach it")


def build_script(env: dict[str, str], pipeline_cmd: str, bootstrap: bool) -> str:
    """Build the bash script the GPU machine runs: optional setup, then the GPU stages.

    Args:
        env: Settings exported before the stages run.
        pipeline_cmd: Command that runs the pipeline CLI on that machine.
        bootstrap: Install everything first (fresh remote machine) or assume it is installed.
    """
    lines = ["set -euo pipefail"]
    lines += [f"export {name}={shlex.quote(value)}" for name, value in env.items()]
    if bootstrap:
        lines += [
            "curl -LsSf https://astral.sh/uv/install.sh | sh",
            'export PATH="$HOME/.local/bin:$PATH"',
            f"git clone --depth 1 --branch {GPU_BRANCH} {GPU_REPO} app || "
            f"(cd app && git fetch --depth 1 origin {GPU_BRANCH} && git reset --hard FETCH_HEAD)",
            "cd app/batch-pipelines",
            "uv sync --python 3.11",
            "curl -fsSL https://ollama.com/install.sh | sh",
            "(ollama serve > /tmp/ollama.log 2>&1 &)",
            f"sleep {OLLAMA_START_WAIT_SECONDS}",
            f"ollama pull {EMBED_MODEL}",
            f"ollama pull {VISUAL_MODEL}",
        ]
    lines += [f"{pipeline_cmd} {stage}" for stage in GPU_STAGES]
    return "\n".join(lines)


def run_locally(script: str) -> None:
    """Simulate the GPU machine: run the same script in a local shell.

    Args:
        script: Bash script to run.
    """
    subprocess.run(["bash", "-c", script], check=True)


def run_on_lightning(script: str) -> None:
    """Start a Lightning AI Studio, run the script on it and always stop it.

    Args:
        script: Bash script to run on the Studio.
    """
    from lightning_sdk import Machine, Studio

    owner = {"org": LIGHTNING_ORG} if LIGHTNING_ORG else {"user": LIGHTNING_USERNAME}
    studio = Studio(name=GPU_STUDIO_NAME, teamspace=LIGHTNING_TEAMSPACE, create_ok=True, **owner)
    try:
        studio.start(machine=getattr(Machine, GPU_MACHINE))
        output, exit_code = studio.run_with_exit_code(script)
        logger.info("%s", output)
        if exit_code:
            raise RuntimeError(f"GPU job failed with exit code {exit_code}")
    finally:
        studio.stop()


def run() -> None:
    """Run the visual and embed stages on a GPU machine (lightning) or in a local simulation."""
    env = job_env()
    if GPU_RUNNER == "lightning":
        check_lightning_settings(env)
        run_on_lightning(build_script(env, "uv run pipeline", bootstrap=True))
        return
    local_cmd = str(Path(sys.executable).with_name("pipeline"))
    run_locally(build_script(env, local_cmd, bootstrap=False))
