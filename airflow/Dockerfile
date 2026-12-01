FROM apache/airflow:3.3.0-python3.11

ENV UV_PROJECT_ENVIRONMENT=/opt/pipeline-venv

USER root
RUN mkdir /opt/pipeline-venv && chown airflow /opt/pipeline-venv

USER airflow
RUN pip install --no-cache-dir uv
WORKDIR /opt/airflow/batch-pipelines
COPY --chown=airflow batch-pipelines/ ./
RUN uv sync --frozen --no-dev --extra gpu

USER root
RUN apt-get update && apt-get install -y --no-install-recommends libatomic1 \
    && /opt/pipeline-venv/bin/python -m playwright install-deps chromium \
    && rm -rf /var/lib/apt/lists/*

USER airflow
RUN /opt/pipeline-venv/bin/crawl4ai-setup
WORKDIR /opt/airflow
