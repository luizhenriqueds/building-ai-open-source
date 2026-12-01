import os
from datetime import timedelta

import pendulum
from airflow.sdk import DAG, chain, task

PIPELINE_PYTHON = "/opt/pipeline-venv/bin/python"
USE_GPU = os.environ.get("USE_GPU") == "true"


@task.external_python(python=PIPELINE_PYTHON, expect_airflow=False)
def run_stage(stage: str) -> None:
    """Run one pipeline stage inside the pipeline's own virtualenv.

    Args:
        stage: Stage package name under pipeline.stages.
    """
    import importlib
    import logging

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    importlib.import_module(f"pipeline.stages.{stage}").run()


with DAG(
    dag_id="bidrank_pipeline",
    schedule=None,
    start_date=pendulum.datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1,
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=2),
        "retry_exponential_backoff": True,
    },
    doc_md=(
        "Trigger manually. Every stage is idempotent, so a failed run can be re-triggered. "
        "With USE_GPU=true, visual and embed run as one gpu task."
    ),
    tags=["bidrank"],
):
    load = run_stage.override(task_id="load", execution_timeout=timedelta(minutes=10))(
        "load"
    )
    crawl = run_stage.override(task_id="crawl", execution_timeout=timedelta(hours=2))(
        "crawl"
    )
    geocode = run_stage.override(
        task_id="geocode", execution_timeout=timedelta(hours=1)
    )("geocode")
    pois = run_stage.override(task_id="pois", execution_timeout=timedelta(hours=1))(
        "pois"
    )
    if USE_GPU:
        gpu = run_stage.override(task_id="gpu", execution_timeout=timedelta(hours=3))(
            "gpu"
        )
        chain(load, crawl, geocode, pois, gpu)
    else:
        visual = run_stage.override(
            task_id="visual", execution_timeout=timedelta(hours=3)
        )("visual")
        embed = run_stage.override(
            task_id="embed", execution_timeout=timedelta(minutes=30)
        )("embed")
        chain(load, crawl, geocode, pois, visual, embed)
