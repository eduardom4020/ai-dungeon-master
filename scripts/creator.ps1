# The world Creator, in the terminal (the same Creator as "Create a world..." in the game window).
# Run it with creator.bat in the project folder: a menu asks what to do.
# It starts the AI by itself, runs the Creator, and stops the AI at the end.
#   creator.bat                     the menu
#   creator.bat --new --name x      (anything after creator.bat goes straight to poc/create_session.py)
#   creator.bat --setup             run the setup again
# From Git Bash or WSL: ./creator.sh (the same, run through Windows).
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
$launcher = Join-Path $root "launcher.json"
$py = Join-Path $root ".venv\Scripts\python.exe"

function Say($text, $color = "Gray") { Write-Host $text -ForegroundColor $color }
function Fail($text) {
    Say ""
    Say "PROBLEM: $text" "Red"
    exit 1
}
function Healthy {
    try { return (Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:8080/health" -TimeoutSec 2).StatusCode -eq 200 }
    catch { return $false }
}

. (Join-Path $PSScriptRoot "first-run.ps1") @args  # the first time: sets this PC up
if (-not (Test-Path $cfg.llama_server)) { Fail "llama-server isn't where launcher.json says ($($cfg.llama_server)). Run: creator.bat --setup" }
foreach ($p in $cfg.env.PSObject.Properties) { [Environment]::SetEnvironmentVariable($p.Name, [string]$p.Value, "Process") }
$env:PYTHONIOENCODING = "utf-8"

# ---- what to do ----------------------------------------------------------------------------
$creatorArgs = @($rest)
if ($creatorArgs.Count -eq 0) {
    Say ""
    Say "AI Dungeon Master: the world Creator" "Green"
    Say ""
    Say "  1  A new world, from a few questions (no preparation needed)"
    Say "  2  A world from my own notes (a folder of text or Markdown pages)"
    Say "  3  Change the look of a world I already made"
    Say ""
    $choice = (Read-Host "Type 1, 2 or 3 and press Enter").Trim()
    switch ($choice) {
        "1" {
            $name = (Read-Host "A short name for the world (for example: haunted-harbour)").Trim()
            if (-not $name) { $name = "my-world" }
            $creatorArgs = @("--new", "--name", $name)
        }
        "2" {
            $wiki = (Read-Host "The full path of your notes folder").Trim().Trim('"')
            if (-not (Test-Path $wiki -PathType Container)) { Fail "I can't find the folder $wiki" }
            $name = (Read-Host "A short name for the world").Trim()
            if (-not $name) { $name = Split-Path -Leaf $wiki }
            $creatorArgs = @("--wiki", $wiki, "--name", $name)
        }
        "3" {
            Say ""
            Say "Your worlds:"
            Push-Location (Join-Path $root "poc")
            try { & $py play.py --sessions | Select-String -Pattern "^\s\s(\S+)" | ForEach-Object { Say ("   " + $_.Matches[0].Groups[1].Value) } }
            finally { Pop-Location }
            $id = (Read-Host "Which world? (type its id exactly as shown)").Trim()
            if (-not $id) { Fail "No world chosen." }
            $creatorArgs = @("--style", $id)
        }
        default { Fail "Please type 1, 2 or 3." }
    }
}

# ---- the AI (llama-server), unless it is already running -----------------------------------
$server = $null
if (-not (Healthy)) {
    Say ""
    Say "Starting the AI (about 15 to 30 seconds)..." "Green"
    $largs = $cfg.llama_args | ForEach-Object { if ("$_" -match '\s') { '"' + $_ + '"' } else { "$_" } }
    $log = Join-Path $root "data\logs"
    New-Item -ItemType Directory -Force -Path $log | Out-Null
    $server = Start-Process -FilePath $cfg.llama_server -ArgumentList $largs -WindowStyle Hidden -PassThru `
        -RedirectStandardError (Join-Path $log "llama-server-creator.log") -RedirectStandardOutput (Join-Path $log "llama-server-creator.out")
    $waited = 0
    while (-not (Healthy)) {
        if ($server.HasExited) { Fail "The AI stopped while starting. See data\logs\llama-server-creator.log" }
        if ($waited -ge 240) { Stop-Process -Id $server.Id -Force; Fail "The AI took too long to start. See data\logs\llama-server-creator.log" }
        Start-Sleep -Seconds 1
        $waited += 1
    }
}

# ---- the Creator ---------------------------------------------------------------------------
Say ""
Push-Location (Join-Path $root "poc")
try {
    & $py create_session.py @creatorArgs
    $code = $LASTEXITCODE
} finally {
    Pop-Location
    if ($server -and -not $server.HasExited) { Stop-Process -Id $server.Id -Force }
}
if ($code -eq 0 -and $creatorArgs -notcontains "--help") {
    Say ""
    Say "Done. Double-click play.bat: your world is on the start screen." "Green"
}
exit $code
