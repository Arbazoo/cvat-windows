# SPDX-License-Identifier: MIT

import hashlib
import shutil
import tarfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.request import Request, urlopen
from zipfile import ZipFile


@dataclass(frozen=True)
class Dependency:
    name: str
    url: str
    sha256: str
    paths: tuple[tuple[str, str], ...]


SITE_PACKAGES = "python/Lib/site-packages"
DOWNLOAD_MARKER = ".portable-downloads"
PYPI = "https://files.pythonhosted.org/packages"


def wheel(name: str, url: str, sha256: str, *roots: str) -> Dependency:
    return Dependency(name, f"{PYPI}/{url}", sha256,
                      tuple((root, f"{SITE_PACKAGES}/{root}") for root in roots))


DEPENDENCIES = (
    Dependency(
        "poppler",
        "https://github.com/oschwartz10612/poppler-windows/releases/download/v26.09.0-0/Release-26.09.0-0.zip",
        "7a6f256a0ddf7536182246a5733331bf4677cbcc34f4663774947ad34556c8d0",
        (("poppler-26.09.0/Library/bin", "poppler/bin"), ("poppler-26.09.0/share", "poppler/share")),
    ),
    Dependency(
        "7zip",
        "https://repo.msys2.org/mingw/ucrt64/mingw-w64-ucrt-x86_64-7zip-26.06-1-any.pkg.tar.zst",
        "53de6679a26a9c70db02bd0e43c3a3effeba1bc85f83a0281562f6eb84dd4b95",
        (("ucrt64/bin/7z.exe", "7zip/bin/7z.exe"), ("ucrt64/bin/7z.dll", "7zip/bin/7z.dll"),
         ("ucrt64/share/licenses/7zip", "7zip/licenses/7zip")),
    ),
    wheel(
        "pyav",
        "15/37/c7811eca0f318d5fd3212f7e8c3d8335f75a54907c97a89213dc580b8056/av-16.0.1-cp312-cp312-win_amd64.whl",
        "0c669b6b6668c8ae74451c15ec6d6d8a36e4c3803dc5d9910f607a174dd18f17",
        "av", "av.libs", "av-16.0.1.dist-info",
    ),
    wheel(
        "opencv",
        "4a/90/b338326131ccb2aaa3c2c85d00f41822c0050139a4bfe723cfd95455bd2d/opencv_python_headless-4.13.0.92-cp37-abi3-win_amd64.whl",
        "77a82fe35ddcec0f62c15f2ba8a12ecc2ed4207c17b0902c7a3151ae29f37fb6",
        "cv2", "opencv_python_headless-4.13.0.92.dist-info",
    ),
    wheel(
        "psycopg2",
        "5f/a8/75f4e3e11203b590150abed2cf7794b9c9c9f7eceddae955191138b44dde/psycopg2_binary-2.9.12-cp312-cp312-win_amd64.whl",
        "398fcd4db988c7d7d3713e2b8e18939776fd3fb447052daae4f24fa39daede4c",
        "psycopg2", "psycopg2_binary.libs", "psycopg2_binary-2.9.12.dist-info",
    ),
)


def staged_member(root: Path, name: str, dependency: Dependency) -> Path | None:
    member = PurePosixPath(name)
    if member.is_absolute() or ".." in member.parts or ":" in name or "\\" in name:
        raise RuntimeError(f"Unexpected path in the {dependency.name} archive.")
    for source, destination in dependency.paths:
        if member.is_relative_to(source):
            target = root / destination / member.relative_to(source)
            target.parent.mkdir(parents=True, exist_ok=True)
            return target
    return None


def extract(archive: Path, root: Path, dependency: Dependency) -> None:
    if dependency.url.endswith(".tar.zst"):
        import zstandard

        with archive.open("rb") as compressed, zstandard.ZstdDecompressor().stream_reader(compressed) as stream:
            with tarfile.open(fileobj=stream, mode="r|") as tar:
                for member in tar:
                    if member.isfile() and (target := staged_member(root, member.name, dependency)):
                        with tar.extractfile(member) as source, target.open("wb") as output:
                            shutil.copyfileobj(source, output)
    else:
        with ZipFile(archive) as zipped:
            for member in zipped.infolist():
                if not member.is_dir() and (target := staged_member(root, member.filename, dependency)):
                    with zipped.open(member) as source, target.open("wb") as output:
                        shutil.copyfileobj(source, output)


def prepare_dependencies(runtime: Path) -> None:
    if not (runtime / DOWNLOAD_MARKER).is_file():
        return

    for dependency in DEPENDENCIES:
        marker = runtime / f".{dependency.name}-{dependency.sha256[:12]}"
        destinations = [runtime / target for _, target in dependency.paths]
        if marker.is_file() and all(path.exists() for path in destinations):
            continue

        print(f"Downloading {dependency.name} for first use...", flush=True)
        with TemporaryDirectory(prefix="download-", dir=runtime) as staging:
            directory = Path(staging)
            archive = directory / "package"
            digest = hashlib.sha256()
            try:
                request = Request(dependency.url, headers={"User-Agent": "CVAT-Windows"})
                with urlopen(request, timeout=60) as response, archive.open("wb") as output:
                    while chunk := response.read(1024 * 1024):
                        digest.update(chunk)
                        output.write(chunk)
            except (URLError, TimeoutError) as error:
                raise RuntimeError(f"Could not download {dependency.name}. Check your connection and restart CVAT.") from error
            if digest.hexdigest() != dependency.sha256:
                raise RuntimeError(f"The {dependency.name} download did not match its SHA-256 checksum.")

            extract(archive, directory, dependency)
            for _, target in dependency.paths:
                if not (directory / target).exists():
                    raise RuntimeError(f"The {dependency.name} archive is missing {target}.")
            for destination in destinations:
                staged = directory / destination.relative_to(runtime)
                destination.parent.mkdir(parents=True, exist_ok=True)
                if staged.is_dir():
                    shutil.copytree(staged, destination, dirs_exist_ok=True)
                else:
                    staged.replace(destination)
            marker.touch()
