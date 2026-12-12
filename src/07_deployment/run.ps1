$ErrorActionPreference = "Stop"

$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"

$root = $PSScriptRoot
$repoRoot = Resolve-Path (Join-Path $root "..\..")

$localPython = Join-Path $root ".venv\Scripts\python.exe"
$repoPython = Join-Path $repoRoot ".venv\Scripts\python.exe"

if (Test-Path $localPython) {
    $python = $localPython
} elseif (Test-Path $repoPython) {
    $python = $repoPython
} else {
    $python = "python"
}

Write-Host "Repository: $repoRoot"
Write-Host "Starting Streamlit with: $python"

# Streamlit discovers .streamlit/config.toml relative to the working directory.
Set-Location $root
& $python -m streamlit run (Join-Path $root "app.py") @args
