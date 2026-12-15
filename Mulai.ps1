$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (-not (Test-Path -LiteralPath '.venv\Scripts\python.exe')) {
    throw 'Environment belum ada. Ikuti docs/RUNBOOK.md untuk instalasi.'
}
& '.\.venv\Scripts\python.exe' 'run.py' @args
