[CmdletBinding()]
param(
    [ValidateSet("flow_first", "strict")]
    [string]$WorkflowMode = "flow_first"
)

$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"
$Root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$Candidates = @(
    (Join-Path $Root ".venv\Scripts\python.exe"),
    (Join-Path $Root ".venv\bin\python.exe"),
    (Join-Path $Root ".venv\bin\python")
)
$Python = $Candidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $Python) {
    throw "Virtual environment Python was not found. Run .\scripts\bootstrap.ps1 first."
}

& $Python (Join-Path $PSScriptRoot "run_demo.py") --workflow-mode $WorkflowMode
exit $LASTEXITCODE
