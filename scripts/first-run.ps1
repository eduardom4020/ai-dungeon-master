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

# Godot's import cache (game\.godot, not in git) holds the list of the game's
# script classes. A fresh clone has none, and an update can add classes: the
# window then can't load main.gd. Import the project when a script is newer
# than the cache (the release gate's clean install found this, 7 Dec 2026).
$cache = Join-Path $root "game\.godot\global_script_class_cache.cfg"
$newest = Get-ChildItem (Join-Path $root "game") -Recurse -Filter "*.gd" -File |
          Where-Object { $_.FullName -notmatch "\\.godot\\" } | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($cfg.godot -and (Test-Path $cfg.godot) -and
    (-not (Test-Path $cache) -or ($newest -and $newest.LastWriteTime -gt (Get-Item $cache).LastWriteTime))) {
    Write-Host "Preparing the game's files (once after an install or an update: a few seconds)..." -ForegroundColor Green
    $console = $cfg.godot -replace "win64\.exe$", "win64_console.exe"
    $exe = if (Test-Path $console) { $console } else { $cfg.godot }
    New-Item -ItemType Directory -Force (Join-Path $root "data") | Out-Null
    & $exe --headless --path (Join-Path $root "game") --import *> (Join-Path $root "data\godot-import.log")
    if (-not (Test-Path $cache)) { Write-Host "PROBLEM: Godot couldn't prepare the game's files. See data\godot-import.log" -ForegroundColor Red; exit 1 }
    (Get-Item $cache).LastWriteTime = Get-Date  # Godot leaves it alone when nothing changed
}
