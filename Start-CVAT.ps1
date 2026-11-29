$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot 'runtime\python\python.exe'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    Write-Error 'The bundled Python runtime is missing. Download and extract the Windows ZIP from the GitHub Releases page.'
}
& $python -E -B (Join-Path $PSScriptRoot 'run-cvat.py')
exit $LASTEXITCODE
