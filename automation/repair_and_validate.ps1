param([string]$WorkbookPath = "tableau\EpiScope_360_FINAL.twb")
$ErrorActionPreference = 'Stop'
Write-Output "=== EpiScope 360 Repair & Validate Orchestrator ==="
python automation\run_validation.py
if ($LASTEXITCODE -ne 0) {
  Write-Output "Structural validation FAILED. Rebuilding workbook..."
  python -m src.build_tableau_workbook
  python automation\run_validation.py
}
powershell -ExecutionPolicy Bypass -File automation\tableau_runtime_validation.ps1 -WorkbookPath $WorkbookPath
