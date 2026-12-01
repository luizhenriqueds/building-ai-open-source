import os

GPU_RUNNER = os.environ.get("GPU_RUNNER", "local")
GPU_MACHINE = os.environ.get("GPU_MACHINE", "T4")
GPU_STUDIO_NAME = os.environ.get("GPU_STUDIO_NAME", "bidrank-gpu")
GPU_REPO = os.environ.get("GPU_REPO")
GPU_BRANCH = os.environ.get("GPU_BRANCH", "main")
LIGHTNING_TEAMSPACE = os.environ.get("LIGHTNING_TEAMSPACE")
LIGHTNING_ORG = os.environ.get("LIGHTNING_ORG")
LIGHTNING_USERNAME = os.environ.get("LIGHTNING_USERNAME")

GPU_STAGES = ("visual", "embed")
LOCAL_HOSTS = ("127.0.0.1", "localhost", "host.docker.internal")
OLLAMA_START_WAIT_SECONDS = 5
