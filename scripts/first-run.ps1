# Shared by play.ps1 and creator.ps1: runs the one-time setup (setup.ps1) when
# this PC isn't set up yet, or when the player asks with --setup. Dot-sourced:
#   . (Join-Path $PSScriptRoot "first-run.ps1") @args
# It expects $root, $launcher and $args, and leaves $rest (the arguments
# without --setup) and $cfg (launcher.json, read).
$rest = @($args | Where-Object { $_ -ne "--setup" })
$py = Join-Path $root ".venv\Scripts\python.exe"
$service = Join-Path $root "build\dist\service\service.exe"
$asked = $args -contains "--setup"
$built = (Test-Path $py) -and (Test-Path $service)
if ($asked -or -not $built -or -not (Test-Path $launcher)) {
    Write-Host ""
    if (-not $asked) { Write-Host "First, a one-time setup for this PC." -ForegroundColor Green }
    if ($asked -or -not $built) { & (Join-Path $PSScriptRoot "setup.ps1") }
    else { & (Join-Path $PSScriptRoot "setup.ps1") -SkipBuild }
    if (-not (Test-Path $launcher) -or -not (Test-Path $service)) {
        Write-Host ""
        Write-Host "PROBLEM: the setup didn't finish (see the messages above)." -ForegroundColor Red
        exit 1
    }
    Write-Host ""
}
$cfg = Get-Content $launcher -Raw | ConvertFrom-Json
