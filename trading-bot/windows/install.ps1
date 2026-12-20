# Windows installer for the Binance Bitcoin bot (TESTNET / fake money by default).
# Run from the trading-bot folder:  powershell -ExecutionPolicy Bypass -File windows\install.ps1
# It: installs Python packages, saves your Binance keys for your Windows user only,
# does a dry run, and schedules the bot daily at 06:00 Pakistan time (after Binance's
# daily candle closes at 05:00 PKT). If the PC is off at 06:00, it runs as soon as it is on.
$ErrorActionPreference = "Stop"
$botDir = (Resolve-Path "$PSScriptRoot\..").Path
Set-Location $botDir

$py = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $py) { Write-Host "Python not found. Install it from https://www.python.org/downloads/ (tick 'Add python.exe to PATH'), then run this again."; exit 1 }
Write-Host "Using Python: $py"
& $py -m pip install --quiet --upgrade pandas numpy pytest

Write-Host "`nPaste your Binance TESTNET keys (from testnet.binance.vision). They are saved for your Windows user only."
$key = Read-Host "API Key"
$sec = Read-Host "Secret Key" -AsSecureString
$secPlain = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))
[Environment]::SetEnvironmentVariable("BINANCE_API_KEY", $key, "User")
[Environment]::SetEnvironmentVariable("BINANCE_API_SECRET", $secPlain, "User")
$env:BINANCE_API_KEY = $key; $env:BINANCE_API_SECRET = $secPlain

Write-Host "`nRunning tests..."
& $py -m pytest -q tests
if ($LASTEXITCODE -ne 0) { Write-Host "Tests failed - not scheduling."; exit 1 }

Write-Host "`nDry run (shows what it would do, sends nothing):"
& $py -m bot.binance_run --dry-run
if ($LASTEXITCODE -ne 0) { Write-Host "Dry run failed - check the keys and your internet, then run this again."; exit 1 }

New-Item -ItemType Directory -Force -Path "$botDir\logs" | Out-Null
$cmd = "/c cd /d `"$botDir`" && `"$py`" -m bot.binance_run >> logs\scheduled.log 2>&1"
$action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument $cmd
$triggers = @((New-ScheduledTaskTrigger -Daily -At "06:00"), (New-ScheduledTaskTrigger -AtLogOn))
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 10)
Register-ScheduledTask -TaskName "BinanceBitcoinBot" -Action $action -Trigger $triggers -Settings $settings -Force | Out-Null

Write-Host "`nDone. The bot now runs daily at 06:00 and whenever you log in (extra runs are harmless)."
Write-Host "Log of every run: $botDir\logs\binance_runs.jsonl"
Write-Host "Pause: create a file named STOP in $botDir   |   Remove: Unregister-ScheduledTask BinanceBitcoinBot"
