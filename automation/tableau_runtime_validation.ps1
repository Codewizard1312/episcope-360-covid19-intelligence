param(
  [string]$WorkbookPath = "tableau\EpiScope_360_FINAL.twb",
  [int]$WaitSeconds = 35
)
$ErrorActionPreference = 'Continue'
Add-Type -AssemblyName System.Windows.Forms, System.Drawing, UIAutomationClient, UIAutomationTypes

$absWb = (Resolve-Path $WorkbookPath).Path
$tableauExe = "C:\Program Files\Tableau\Tableau 2026.2\bin\tableau.exe"
$logDir = Join-Path $env:USERPROFILE "Documents\My Tableau Repository\Logs"
$shotDir = Join-Path (Get-Location).Path "automation\runtime_screenshots"
New-Item -ItemType Directory -Force -Path $shotDir | Out-Null

# Record existing Tableau PIDs and log timestamps (NEVER kill existing user sessions!)
$existingPids = @(Get-Process -Name tableau -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id)
$beforeTime = Get-Date
Write-Output "Existing Tableau PIDs (preserved untouched): $($existingPids -join ', ')"
Write-Output "Launching Tableau 2026.2 on: $absWb"

$proc = Start-Process -FilePath $tableauExe -ArgumentList "`"$absWb`"" -PassThru
Write-Output "Launched PID: $($proc.Id)"

$deadline = (Get-Date).AddSeconds($WaitSeconds)
$foundTitle = ""
while ((Get-Date) -lt $deadline) {
  Start-Sleep -Seconds 3
  $p = Get-Process -Id $proc.Id -ErrorAction SilentlyContinue
  if (-not $p) {
    Write-Output "Process $($proc.Id) exited early!"
    break
  }
  if ($p.MainWindowTitle -and $p.MainWindowTitle -match "EpiScope|Error|Tableau|Warning") {
    $foundTitle = $p.MainWindowTitle
    if ($p.MainWindowTitle -match "EpiScope") {
      Write-Output "Workbook loaded in window: $foundTitle"
      Start-Sleep -Seconds 8
      break
    }
  }
}

# Enumerate any dialogs owned by PID (check for error dialogs!)
$p = Get-Process -Id $proc.Id -ErrorAction SilentlyContinue
if ($p) {
  Write-Output "Final MainWindowTitle: $($p.MainWindowTitle)"
  Write-Output "WorkingSet_MB: $([math]::Round($p.WorkingSet64/1MB,1))"
  try {
    $bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap($bounds.Width, $bounds.Height)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
    $shotPath = Join-Path $shotDir "tableau_runtime_capture.png"
    $bmp.Save($shotPath, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Write-Output "Captured screenshot: $shotPath"
  } catch {
    Write-Output "Screenshot error: $($_.Exception.Message)"
  }
  # Check UI Automation text for any error dialog messages
  try {
    $root = [System.Windows.Automation.AutomationElement]::RootElement
    $cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ProcessIdProperty, $proc.Id)
    $wins = $root.FindAll([System.Windows.Automation.TreeScope]::Children, $cond)
    Write-Output "UI Automation top-level windows for PID $($proc.Id): $($wins.Count)"
    foreach ($w in $wins) {
      Write-Output "  WIN: '$($w.Current.Name)' class='$($w.Current.ClassName)'"
      $tcond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Text)
      $txts = $w.FindAll([System.Windows.Automation.TreeScope]::Descendants, $tcond)
      $shown = 0
      foreach ($t in $txts) {
        if ($t.Current.Name -and $shown -lt 25) {
          Write-Output "    TXT: $($t.Current.Name)"
          $shown++
        }
      }
    }
  } catch {
    Write-Output "UIA inspect error: $($_.Exception.Message)"
  }
}

# Scan newest Tableau logs for errors/warnings mentioning EpiScope or XML parse errors
Write-Output "=== NEW TABLEAU LOGS SINCE $($beforeTime.ToString('HH:mm:ss')) ==="
$logs = Get-ChildItem $logDir -Filter "log*.txt" -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -ge $beforeTime.AddSeconds(-5) } | Sort-Object LastWriteTime -Descending
foreach ($lf in ($logs | Select-Object -First 2)) {
  Write-Output "--- $($lf.Name) ($($lf.Length) bytes, $($lf.LastWriteTime)) ---"
  Get-Content $lf.FullName -Tail 250 | Where-Object {
    $_ -match '"sev":"(error|fatal|warn)"' -or $_ -match 'EpiScope|parse|invalid|unable to|Error Code|missing|Unknown'
  } | Select-Object -Last 35
}
Write-Output "NOTE: Leaving PID $($proc.Id) running for inspection unless explicitly closed."
