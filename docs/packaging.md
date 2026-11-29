# Packaging a Windows release

Build from a prepared Windows x64 folder containing the bundled `runtime/` and prebuilt `web/` directories. The launcher uses Python 3.12 and the snapshot in `server/`. See the [third-party notices](../THIRD_PARTY_NOTICES.md) for the upstream revisions and runtime sources.

From the project root, run:

```powershell
.\runtime\python\python.exe -E -B .\scripts\package-windows.py
Get-FileHash -Algorithm SHA256 .\dist\CVAT-Windows-x64.zip
```

The script writes `dist/CVAT-Windows-x64.zip`. It selects the release files explicitly and leaves out the local `state/` directory. It also leaves out the packages listed in `windows_dependencies.py`, which the launcher downloads and verifies on first use.

Before publishing, extract the ZIP to a separate writable directory. Launch CVAT, verify administrator sign-in with the newly generated password, and check that the initial task list is empty. Restart and confirm the same data directory is reused. Publish the ZIP and its SHA-256 checksum together.

To reproduce the upstream CVAT source checkout, use commit [`0b052396b478`](https://github.com/cvat-ai/cvat/tree/0b052396b47852c776ef13bb70a18c73c7e61def). The prebuilt web assets come from that snapshot. This bundle resolves the ONNX Runtime Web fallback path against the local HTTP origin and ships a Windows build of the Datumaro Rust extension with remapped compiler paths.
