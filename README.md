# CVAT for Windows

Run [CVAT](https://github.com/cvat-ai/cvat) natively on Windows 11 x64 without Docker or WSL. Use the portable ZIP to annotate images and video locally on your PC.

[**Download CVAT for Windows (x64 ZIP)**](https://github.com/Arbazoo/cvat-windows/releases/latest/download/CVAT-Windows-x64.zip) · [Installation instructions](#install-and-run) · [Project website](https://arbazoo.github.io/cvat-windows/)

![CVAT for Windows with an animated car and person annotation demo](https://raw.githubusercontent.com/Arbazoo/cvat-windows/main/assets/readme/banner.gif?v=2)

This community distribution starts CVAT, PostgreSQL, Redis, and Open Policy Agent as native Windows processes.

## Install and run

Use 64-bit Windows 11 (x64), a writable folder with at least 3 GB available, and an internet connection for first launch. Setup downloads several pinned dependencies directly from their upstream distributors.

1. Download [CVAT-Windows-x64.zip](https://github.com/Arbazoo/cvat-windows/releases/latest/download/CVAT-Windows-x64.zip) from [GitHub Releases](https://github.com/Arbazoo/cvat-windows/releases) and extract it.
2. Open PowerShell in the extracted `CVAT-Windows` folder and run:

   ```powershell
   .\Start-CVAT.ps1
   ```

3. Wait for **CVAT is ready**, then open [http://localhost:3000/](http://localhost:3000/). Sign in as `cvatadmin` with the password in `state\admin-password`.

Keep the PowerShell window open while you work. Press **Ctrl+C** to stop CVAT. Later launches reuse the database and downloaded dependencies.

If PowerShell blocks the downloaded script, unblock that file and run it again:

```powershell
Unblock-File -LiteralPath .\Start-CVAT.ps1
.\Start-CVAT.ps1
```

## Data and troubleshooting

- `state\` contains uploads, annotations, the database, and local credentials. Stop CVAT before backing up the folder. Keep backups and credentials private.
- Service logs are in `state\logs\services\`. First-run setup writes to `setup.log`.
- Stop any other services using ports `3000`, `5432`, `8181`, `26379`, or `26666` before launching.
- If a first-run download fails, check the network connection and rerun the launcher. Completed downloads are reused.

## Scope

This release packages a CVAT 2.84.1 development snapshot for single-machine use over loopback. ClickHouse analytics and optional Nuclio model services are outside this setup. The Windows worker runs jobs without a timeout or cancellation once execution starts.

The repository contains the Windows launcher, dependency manifest, packaging script, and CVAT backend snapshot. The release download includes the built web UI and native runtimes. See [packaging](docs/packaging.md), [third-party notices](THIRD_PARTY_NOTICES.md), and the [MIT license](LICENSE).
