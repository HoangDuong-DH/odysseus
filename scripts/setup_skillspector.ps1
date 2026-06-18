# scripts/setup_skillspector.ps1
# Install the vendored SkillSpector scanner into its own isolated venv so its
# heavy LangGraph/LangChain dependency tree never enters the Odysseus env.
# Run once:  powershell -ExecutionPolicy Bypass -File scripts\setup_skillspector.ps1

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$dir  = Join-Path $root "integrations\skillspector"
$venv = Join-Path $dir ".venv"
$py   = Join-Path $venv "Scripts\python.exe"

if (-not (Test-Path $dir)) {
    Write-Error "SkillSpector not found at $dir. Clone it into integrations\skillspector first."
    exit 1
}

Write-Host "Creating isolated venv at $venv ..."
python -m venv $venv

Write-Host "Upgrading pip ..."
& $py -m pip install --upgrade pip

Write-Host "Installing skillspector (editable) ..."
& $py -m pip install -e $dir

Write-Host "Verifying ..."
& $py -m skillspector.cli --version

Write-Host "`nDone. SkillSpector is installed in its own venv."
Write-Host "Odysseus will auto-detect it via services\security\skillspector_service.py."
