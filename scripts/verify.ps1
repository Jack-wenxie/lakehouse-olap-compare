param(
  [string]$Python = "python",
  [switch]$SkipDocker
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$Root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:PYTHONPATH = (Join-Path $Root "src")

function Invoke-NativeStep {
  param(
    [string]$Name,
    [scriptblock]$Body
  )
  Write-Host "[verify] $Name"
  & $Body
  if ($LASTEXITCODE -ne 0) {
    throw "$Name failed with exit code $LASTEXITCODE"
  }
}

if (($Python -match '[\\/:]') -and -not (Test-Path -LiteralPath $Python)) {
  throw "Python interpreter not found: $Python"
}
if (($Python -notmatch '[\\/:]') -and -not (Get-Command $Python -ErrorAction SilentlyContinue)) {
  throw "Python command not found on PATH: $Python"
}

Invoke-NativeStep "python imports" {
  & $Python -c "import duckdb, pyarrow, pyiceberg; print('imports ok')"
}

if (-not $SkipDocker) {
  Invoke-NativeStep "docker image manifest" {
    & $Python -m lakehouse_olap_compare.docker_manifest --root $Root
  }
}

Invoke-NativeStep "workload and benchmark" {
  & $Python -m lakehouse_olap_compare.benchmark --root $Root
}

Invoke-NativeStep "golden assertions and artifact manifest" {
  & $Python -m lakehouse_olap_compare.verify_outputs --root $Root
}

Write-Host "[verify] PASS"
