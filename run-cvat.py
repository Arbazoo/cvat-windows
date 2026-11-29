# SPDX-License-Identifier: MIT

import msvcrt
import os
import secrets
import signal
import socket
import subprocess
import sys
import time
from collections.abc import Callable
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.request import urlopen

from windows_dependencies import prepare_dependencies


ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT / "runtime"
SERVER = ROOT / "server"
STATE = ROOT / "state"
LOGS = STATE / "logs/services"
PYTHON = Path(sys.executable)
POSTGRES = RUNTIME / "postgres/bin"
POSTGRES_USER = "root"
POSTGRES_DB = "cvat"
POSTGRES_PASSWORD = STATE / "postgres-password"
ADMIN_PASSWORD = STATE / "admin-password"
REDIS = RUNTIME / "redis"
POSTGRES_PORT = 5432
QUEUE_PORT = 26379
MEDIA_CACHE_PORT = 26666
OPA_PORT = 8181
HTTP_PORT = 3000
HOST = "127.0.0.1"
WORKER_QUEUES = (
    "chunks", "annotation", "consensus", "export", "import",
    "notifications", "quality_reports", "webhooks", "cleaning",
)


def listening(port: int) -> bool:
    for host in (HOST, "::1"):
        try:
            with socket.create_connection((host, port), timeout=0.5):
                return True
        except OSError:
            continue
    return False


def http_ready(url: str) -> bool:
    try:
        with urlopen(url, timeout=3) as response:
            return response.status == 200
    except (URLError, TimeoutError):
        return False


def require_running(name: str, process: subprocess.Popen) -> None:
    if process.poll() is not None:
        raise RuntimeError(f"{name} exited with code {process.returncode}. See {LOGS / (name + '.log')}.")


def wait_for(name: str, ready: Callable[[], bool], process: subprocess.Popen) -> None:
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        require_running(name, process)
        if ready():
            return
        time.sleep(0.5)
    raise RuntimeError(f"{name} did not become ready. See {LOGS / (name + '.log')}.")


def stop(process: subprocess.Popen, command: list[str | Path] | None = None) -> None:
    if process.poll() is not None:
        return
    if command is not None:
        result = subprocess.run(command, check=False, timeout=25, capture_output=True)
        if result.returncode:
            raise RuntimeError(result.stderr.decode(errors="replace").strip())
    else:
        try:
            process.send_signal(signal.CTRL_BREAK_EVENT)
        except OSError:
            process.terminate()
    try:
        process.wait(timeout=15)
    except subprocess.TimeoutExpired:
        if command is not None:
            raise
        process.terminate()
        process.wait(timeout=5)


def local_password(path: Path) -> str:
    if not path.exists():
        path.write_text(secrets.token_urlsafe(32) + "\n", encoding="ascii")
    return path.read_text(encoding="ascii").strip()


def run_setup(
    name: str, command: list[str | Path], *, env: dict[str, str] | None = None,
    script: str | None = None,
) -> str:
    result = subprocess.run(command, cwd=SERVER, env=env, input=script,
                            capture_output=True, text=True, errors="replace")
    with (LOGS / "setup.log").open("a", encoding="utf-8") as log:
        log.write(f"\n{name}\n{result.stdout}{result.stderr}")
    if result.returncode:
        raise RuntimeError(f"{name} failed. See {LOGS / 'setup.log'}.")
    return result.stdout.strip()


def initialize_cvat(postgres_password: str) -> None:
    initialized = STATE / "initialized"
    if initialized.exists():
        return

    print("Setting up CVAT for first use. This may take a minute.", flush=True)
    psql = [POSTGRES / "psql.exe", "-X", "-qAt", "-w", "-h", HOST, "-p", str(POSTGRES_PORT),
            "-U", POSTGRES_USER, "-d", "postgres", "-v", "ON_ERROR_STOP=1"]
    run_setup("Create CVAT database", psql, env={**os.environ, "PGPASSWORD": postgres_password},
              script=(f"SELECT 'CREATE DATABASE {POSTGRES_DB}' WHERE NOT EXISTS "
                      f"(SELECT FROM pg_database WHERE datname = '{POSTGRES_DB}')\n"
                      "\\gexec\n"))
    manage = [PYTHON, "manage.py"]
    for arguments in (["migrate", "--noinput"], ["migrateredis"], ["syncperiodicjobs"],
                      ["collectstatic", "--noinput"]):
        run_setup(arguments[0], [*manage, *arguments])

    admin_exists = run_setup("Check for local administrator", [*manage, "shell", "-c",
        "from django.contrib.auth import get_user_model; "
        "print(int(get_user_model().objects.filter(username='cvatadmin').exists()))",
    ])
    if admin_exists.splitlines()[-1] == "0":
        run_setup("Create local administrator", [*manage, "createsuperuser", "--noinput",
                  "--username", "cvatadmin", "--email", "cvatadmin@localhost.local"],
                  env={**os.environ, "DJANGO_SUPERUSER_PASSWORD": local_password(ADMIN_PASSWORD)})
    initialized.touch()


def main() -> None:
    STATE.mkdir(exist_ok=True)
    with (STATE / "launcher.lock").open("a+b") as lock:
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as error:
            raise RuntimeError("CVAT is already starting or running in this folder.") from error
        run()


def run() -> None:
    conflicts = [port for port in (POSTGRES_PORT, QUEUE_PORT, MEDIA_CACHE_PORT, OPA_PORT, HTTP_PORT)
                 if listening(port)]
    if conflicts:
        raise RuntimeError(f"Ports already in use: {', '.join(map(str, conflicts))}. Stop the earlier session first.")

    prepare_dependencies(RUNTIME)

    base_url = f"http://localhost:{HTTP_PORT}"
    backend_url = f"http://{HOST}:{HTTP_PORT}"
    opa_url = f"http://{HOST}:{OPA_PORT}"
    os.environ.pop("PYTHONHOME", None)
    os.environ.update(
        CVAT_BASE_DIR=str(STATE),
        CVAT_BASE_URL=base_url,
        CVAT_UI_HOST="localhost",
        CVAT_UI_PORT=str(HTTP_PORT),
        CVAT_ANALYTICS="0",
        CVAT_OPA_URL=opa_url,
        CVAT_POSTGRES_HOST=HOST,
        CVAT_POSTGRES_PORT=str(POSTGRES_PORT),
        CVAT_POSTGRES_USER=POSTGRES_USER,
        CVAT_POSTGRES_DBNAME=POSTGRES_DB,
        CVAT_POSTGRES_PASSWORD_FILE=str(POSTGRES_PASSWORD),
        CVAT_REDIS_INMEM_HOST=HOST,
        CVAT_REDIS_INMEM_PORT=str(QUEUE_PORT),
        CVAT_REDIS_ONDISK_HOST=HOST,
        CVAT_REDIS_ONDISK_PORT=str(MEDIA_CACHE_PORT),
        DJANGO_SETTINGS_MODULE="cvat_windows_settings",
        PYTHONPATH=str(SERVER),
        PYTHONNOUSERSITE="1",
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONUNBUFFERED="1",
    )
    os.environ["PATH"] = os.pathsep.join(
        map(str, (RUNTIME / "7zip/bin", RUNTIME / "poppler/bin", Path(os.environ["SystemRoot"]) / "System32"))
    )
    LOGS.mkdir(parents=True, exist_ok=True)
    postgres_password = local_password(POSTGRES_PASSWORD)
    pgdata = STATE / "pgdata"
    if not pgdata.exists():
        with TemporaryDirectory(dir=STATE) as staging:
            cluster = Path(staging) / "pgdata"
            run_setup("Initialize PostgreSQL", [POSTGRES / "initdb.exe", "-D", cluster,
                      "-U", POSTGRES_USER, "--auth=scram-sha-256", "--encoding=UTF8",
                      "--locale=C", f"--pwfile={POSTGRES_PASSWORD}"])
            cluster.rename(pgdata)

    children: dict[str, subprocess.Popen] = {}

    with ExitStack() as shutdown:
        def start(name: str, command: list[str | Path], stop_command: list[str | Path] | None = None) -> subprocess.Popen:
            with (LOGS / f"{name}.log").open("wb") as log:
                process = subprocess.Popen(
                    command, cwd=SERVER, stdout=log, stderr=subprocess.STDOUT,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
                )
            children[name] = process
            shutdown.callback(stop, process, stop_command)
            return process

        postgres = start(
            "postgres", [POSTGRES / "postgres.exe", "-D", pgdata, "-h", HOST, "-p", str(POSTGRES_PORT)],
            [POSTGRES / "pg_ctl.exe", "-D", pgdata, "stop", "-m", "fast", "-w", "-t", "20"],
        )
        wait_for("postgres", lambda: subprocess.run(
            [POSTGRES / "pg_isready.exe", "-q", "-h", HOST, "-p", str(POSTGRES_PORT), "-t", "1"],
            check=False,
        ).returncode == 0, postgres)

        for port in (QUEUE_PORT, MEDIA_CACHE_PORT):
            name = f"redis-{port}"
            storage = STATE / name
            storage.mkdir(exist_ok=True)
            redis = start(
                name, [
                    REDIS / "redis-server.exe", "--bind", HOST, "--port", str(port),
                    "--dir", storage, "--save", "60", "100", "--appendonly", "yes",
                ],
                [REDIS / "redis-cli.exe", "-p", str(port), "SHUTDOWN", "SAVE"],
            )
            wait_for(name, lambda: listening(port), redis)

        initialize_cvat(postgres_password)

        opa = start("opa", [
            RUNTIME / "opa.exe", "run", "--server", f"--addr={HOST}:{OPA_PORT}", "--log-level=error",
            "--disable-telemetry", f"--set=services.cvat.url={backend_url}",
            "--set=bundles.cvat.service=cvat", "--set=bundles.cvat.resource=/api/auth/rules",
            "--set=bundles.cvat.polling.min_delay_seconds=2", "--set=bundles.cvat.polling.max_delay_seconds=5",
        ])
        backend = start("server", [PYTHON, "manage.py", "runserver", "--noreload", f"{HOST}:{HTTP_PORT}"])
        wait_for("opa", lambda: http_ready(f"{opa_url}/health?bundles"), opa)
        wait_for("server", lambda: http_ready(f"{backend_url}/api/server/health/?format=json"), backend)
        start("worker", [
            PYTHON, "manage.py", "rqworker", "--worker-class=cvat.rqworker.SimpleWorker",
            *WORKER_QUEUES,
        ])
        start("scheduler", [PYTHON, "rqscheduler.py", "--host", HOST, "--port", str(QUEUE_PORT), "-i", "1"])
        # RQ retries use different registries from the periodic jobs handled by rqscheduler.
        start("retry-scheduler", [PYTHON, "retry-scheduler.py", *WORKER_QUEUES])

        print(f"CVAT is ready at {base_url}/. Press Ctrl+C to stop CVAT.", flush=True)
        while True:
            for name, process in children.items():
                require_running(name, process)
            time.sleep(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
