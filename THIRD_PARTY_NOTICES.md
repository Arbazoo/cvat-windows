# Third-party notices

This is an independent Windows distribution of CVAT. The CVAT backend and web UI derive from [cvat-ai/cvat commit `0b052396b478`](https://github.com/cvat-ai/cvat/tree/0b052396b47852c776ef13bb70a18c73c7e61def) under the MIT license. The original copyright and license text is preserved in [LICENSE](LICENSE).

The Windows archive retains the upstream notices included with its components, including Python package notices under `runtime/python/Lib/site-packages/` and web dependency notices alongside the generated assets.

| Shipped component | Upstream source and notices |
| --- | --- |
| Python 3.12.16 | [CPython](https://github.com/python/cpython/tree/v3.12.16), `runtime/python/LICENSE.txt` |
| PostgreSQL 15.20 | [PostgreSQL source](https://www.postgresql.org/ftp/source/v15.20/), `runtime/postgres/server_license.txt` and `commandlinetools_3rd_party_licenses.txt` |
| Redis for Windows 5.0.14.1 | [tporadowski/redis](https://github.com/tporadowski/redis/releases/tag/v5.0.14.1), `runtime/redis/COPYING` |
| Open Policy Agent 1.12.2 | [open-policy-agent/opa](https://github.com/open-policy-agent/opa/releases/tag/v1.12.2), `runtime/OPA-LICENSE` |
| Datumaro | [openvinotoolkit/datumaro commit `53eb9d10`](https://github.com/openvinotoolkit/datumaro/tree/53eb9d10d699233496f5ec2f76fbdbfe1c17da1a), notices in the Python distribution |
| MinGW runtime DLLs | [MSYS2 UCRT64 GCC runtime](https://packages.msys2.org/package/mingw-w64-ucrt-x86_64-gcc-libs) and [winpthreads](https://packages.msys2.org/package/mingw-w64-ucrt-x86_64-libwinpthread), `runtime/7zip/licenses/` |

On first launch, the portable archive retrieves [Poppler for Windows](https://github.com/oschwartz10612/poppler-windows/releases/tag/v26.09.0-0), [7-Zip for UCRT64](https://packages.msys2.org/package/mingw-w64-ucrt-x86_64-7zip), [PyAV](https://pypi.org/project/av/16.0.1/), [OpenCV headless](https://pypi.org/project/opencv-python-headless/4.13.0.92/), and [psycopg2-binary](https://pypi.org/project/psycopg2-binary/2.9.12/) from the pinned origins in `windows_dependencies.py`. Those packages include their respective third-party notices.
