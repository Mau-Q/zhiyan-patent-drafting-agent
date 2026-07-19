[CmdletBinding()]
param(
    [string]$Python,
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$BootstrapArgs
)

$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"
$Root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$Script = Join-Path $PSScriptRoot "bootstrap.py"

function Invoke-BootstrapPython {
    param(
        [string]$Executable,
        [string[]]$Prefix
    )
    & $Executable @Prefix $Script @BootstrapArgs
    $Code = $LASTEXITCODE
    if ($null -eq $Code) {
        $Code = 1
    }
    exit $Code
}

if ($Python) {
    Invoke-BootstrapPython -Executable $Python -Prefix @()
}

$PyLauncher = Get-Command py.exe -ErrorAction SilentlyContinue
if ($PyLauncher) {
    & $PyLauncher.Source -3 -c "import sys; raise SystemExit(0 if (3, 12) <= sys.version_info[:2] < (3, 15) else 1)"
    if ($LASTEXITCODE -eq 0) {
        Invoke-BootstrapPython -Executable $PyLauncher.Source -Prefix @("-3")
    }
}

$PythonCommand = Get-Command python.exe -ErrorAction SilentlyContinue
if ($PythonCommand) {
    Invoke-BootstrapPython -Executable $PythonCommand.Source -Prefix @()
}

throw "Python 3.12, 3.13, or 3.14 was not found. Install native Windows CPython first."
