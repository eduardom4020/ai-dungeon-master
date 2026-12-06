# Opens the game window. Run it with play.bat in the project folder (or the
# "AI Dungeon Master" desktop shortcut). The first time, it sets this PC up.
#   play.bat                      the start screen (Continue, or a new game per world)
#   play.bat --world=ashwick      a new game in that world straight away
#   play.bat --resume=last        your last game straight away
#   play.bat --setup              run the setup again (moved something, or updated the project)
# Anything else after play.bat is passed to the game (see game/README.md).
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
$launcher = Join-Path $root "launcher.json"

function Fail($text) {
    Write-Host ""
    Write-Host "PROBLEM: $text" -ForegroundColor Red
    exit 1
}

. (Join-Path $PSScriptRoot "first-run.ps1") @args
if (-not $cfg.godot -or -not (Test-Path $cfg.godot)) { Fail "Godot isn't where launcher.json says ($($cfg.godot)). Run: play.bat --setup" }
if (-not (Test-Path $cfg.llama_server)) { Fail "llama-server isn't where launcher.json says ($($cfg.llama_server)). Run: play.bat --setup" }

# the full path to the game's folder: it works from wherever this is started
$gameArgs = @("--path", (Join-Path $root "game"), "--", "--config=$launcher") + $rest
Write-Host "Opening the game window... (the first start takes 15 to 30 seconds while the AI loads)" -ForegroundColor Green
& $cfg.godot @gameArgs
