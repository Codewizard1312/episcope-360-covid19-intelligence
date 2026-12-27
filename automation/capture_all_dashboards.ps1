$ErrorActionPreference = 'Continue'
Add-Type -AssemblyName System.Windows.Forms, System.Drawing, UIAutomationClient, UIAutomationTypes
$sig = '[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow); [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);'
Add-Type -MemberDefinition $sig -Name Win32Cap -Namespace Win32 -ErrorAction SilentlyContinue

$tbLogDir = Join-Path (Get-Location).Path "automation\tableau_logs"
$shotDir = Join-Path (Get-Location).Path "assets\screenshots"
New-Item -ItemType Directory -Force -Path $tbLogDir, $shotDir | Out-Null

# Portability test: copy TWBX into isolated temp folder with NO data/ sibling!
$tmpDir = Join-Path $env:TEMP "EpiScope360_PortabilityTest"
New-Item -ItemType Directory -Force -Path $tmpDir | Out-Null
$tmpTwbx = Join-Path $tmpDir "EpiScope_360_FINAL.twbx"
Copy-Item "tableau\EpiScope_360_FINAL.twbx" $tmpTwbx -Force
Write-Output "Portability test TWBX copied to: $tmpTwbx"

$tableauExe = "C:\Program Files\Tableau\Tableau 2026.2\bin\tableau.exe"
$proc = Start-Process -FilePath $tableauExe -ArgumentList "-DLogDir=`"$tbLogDir`" `"$tmpTwbx`"" -PassThru
Write-Output "Launched PID $($proc.Id) on portable TWBX..."

$deadline = (Get-Date).AddSeconds(60)
while ((Get-Date) -lt $deadline) {
  Start-Sleep -Seconds 3
  $p = Get-Process -Id $proc.Id -ErrorAction SilentlyContinue
  if ($p -and $p.MainWindowTitle -match "EpiScope") {
    Write-Output "Loaded! Title: $($p.MainWindowTitle)"
    break
  }
}
Start-Sleep -Seconds 10
$p = Get-Process -Id $proc.Id -ErrorAction SilentlyContinue
if (-not $p) { Write-Output "ERROR: Process exited early"; exit 1 }

# Maximize and enter Presentation Mode (F7)
[Win32.Win32Cap]::ShowWindow($p.MainWindowHandle, 3) | Out-Null
[Win32.Win32Cap]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
Start-Sleep -Seconds 2
[System.Windows.Forms.SendKeys]::SendWait("{F7}")
Start-Sleep -Seconds 4

$names = @(
  "DB_01_Executive_Command",
  "DB_02_Transmission_Intel",
  "DB_03_Mortality_Severity",
  "DB_04_WHO_Regional_Intel",
  "DB_05_Country_Benchmarking",
  "DB_06_India_Intelligence",
  "DB_07_Pandemic_Waves",
  "DB_08_Geographic_Risk",
  "DB_09_Statistical_Anomalies",
  "DB_10_Historical_Forecasting",
  "DB_11_Trend_Decline",
  "DB_12_Data_Quality_Gov"
)

$bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
for ($i = 0; $i -lt $names.Count; $i++) {
  $outFile = Join-Path $shotDir "$($names[$i]).png"
  $bmp = New-Object System.Drawing.Bitmap($bounds.Width, $bounds.Height)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
  $bmp.Save($outFile, [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $bmp.Dispose()
  Write-Output "Captured [$($i+1)/12]: $outFile"
  if ($i -lt ($names.Count - 1)) {
    # Advance to next sheet/dashboard tab inside Tableau Presentation Mode
    [System.Windows.Forms.SendKeys]::SendWait("^{PGDN}")
    Start-Sleep -Seconds 3
  }
}

# Exit presentation mode & close test instance cleanly
[System.Windows.Forms.SendKeys]::SendWait("{ESC}")
Start-Sleep -Seconds 1
$memMB = [math]::Round((Get-Process -Id $proc.Id -ErrorAction SilentlyContinue).WorkingSet64/1MB, 1)
Write-Output "Portable TWBX test WorkingSet_MB: $memMB"
Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
Write-Output "Closed test PID $($proc.Id). Left pre-existing user Tableau PIDs untouched."
