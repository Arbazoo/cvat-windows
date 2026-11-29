import os

from cvat.settings.development import *

IAM_OPA_URL = os.getenv("CVAT_OPA_URL", "http://127.0.0.1:8181")
IAM_OPA_DATA_URL = f"{IAM_OPA_URL}/v1/data"
MEDIA_ROOT = BASE_DIR
SILKY_PYTHON_PROFILER = False
ROOT_URLCONF = "cvat_windows_urls"

# A missing local Nuclio service should not hold up the UI's model discovery.
if NUCLIO["HOST"] in {"localhost", "127.0.0.1"}:
    NUCLIO["CONNECT_TIMEOUT"] = 0.5

