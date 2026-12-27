# One-time setup for the AI Dungeon Master (Windows). play.bat and creator.bat
# run it by themselves the first time; "play.bat --setup" runs it again. It:
#   1. builds the game service (a Python environment in .venv, then service.exe);
#   2. writes launcher.json, the file that tells the game where everything is;
#   3. offers two desktop shortcuts: the game, and the world Creator.
# Running it again rebuilds the service and keeps your answers.
#
# Optional, to skip the questions (scripts, tests):
#   -Godot "C:\...\Godot_v4.7.2-stable_win64.exe" -LlamaServer "C:\...\llama-server.exe" -Models "C:\AI\models"
#   -SkipBuild      only write launcher.json
#   -Shortcuts yes|no   (and -ShortcutDir <folder>: where, instead of the desktop)
param(
    [string]$Godot = "",
    [string]$LlamaServer = "",
    [string]$Models = "",
    [switch]$SkipBuild,
    [string]$Shortcuts = "",
    [string]$ShortcutDir = ""
)
# Continue: uv and pip write progress to stderr, which Windows PowerShell would
# otherwise treat as errors. Each step checks its own result instead.
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
$launcher = Join-Path $root "launcher.json"

function Say($text, $color = "Gray") { Write-Host $text -ForegroundColor $color }
function Fail($text) {
    Say ""
    Say "PROBLEM: $text" "Red"
    exit 1
}
function Ask-Path($question, $current, $mustBeFile) {
    while ($true) {
        if ($current) { Say "$question" "Cyan"; Say "  (press Enter to keep: $current)" }
        else { Say "$question" "Cyan" }
        $answer = (Read-Host "  ").Trim().Trim('"')
        if ($answer -eq "" -and $current) { $answer = $current }
        if ($answer -ne "" -and (Test-Path $answer)) {
            if ($mustBeFile -and -not (Test-Path $answer -PathType Leaf)) { Say "  That is a folder; I need the file itself." "Yellow"; continue }
            if (-not $mustBeFile -and -not (Test-Path $answer -PathType Container)) { Say "  That is a file; I need the folder." "Yellow"; continue }
            return (Resolve-Path $answer).Path
        }
        Say "  I can't find that. Copy the full path (in File Explorer: Shift + right-click > Copy as path) and paste it here." "Yellow"
    }
}

Say ""
Say "AI Dungeon Master: setup" "Green"
Say "Project folder: $root"

# ---- 1. the game service ---------------------------------------------------------------
if (-not $SkipBuild) {
    Say ""
    Say "Building the game service (5 to 10 minutes the first time)..." "Green"
    $venv = Join-Path $root ".venv"
    $py = Join-Path $venv "Scripts\python.exe"
    $uv = Get-Command uv -ErrorAction SilentlyContinue
    if (-not (Test-Path $py)) {
        if ($uv) {
            Say "Making a Python 3.12 environment with uv..."
            & uv venv --python 3.12 $venv
        } else {
            $made = $false
            $pyl = Get-Command py -ErrorAction SilentlyContinue
            if ($pyl) {
                & py -3.12 -c "print()" 2>$null
                if ($LASTEXITCODE -eq 0) { & py -3.12 -m venv $venv; $made = $true }
            }
            if (-not $made) {
                $sys = Get-Command python -ErrorAction SilentlyContinue
                if (-not $sys) { Fail "Python is not installed. Install Python 3.12 from python.org (tick 'Add python.exe to PATH'), or install uv (https://docs.astral.sh/uv/), then run play.bat again." }
                $ver = (& python -c "import sys; print('%d.%d' % sys.version_info[:2])")
                if ($ver -ne "3.12") { Say "Note: Python $ver found; the game is tested with 3.12. Trying anyway." "Yellow" }
                & python -m venv $venv
            }
        }
        if (-not (Test-Path $py)) { Fail "Could not make the Python environment in .venv." }
    }
    Say "Installing the game service's packages..."
    if ($uv) { & uv pip install --python $py -r (Join-Path $root "build\requirements-service.txt") }
    else { & $py -m pip install --upgrade pip --quiet; & $py -m pip install -r (Join-Path $root "build\requirements-service.txt") }
    if ($LASTEXITCODE -ne 0) { Fail "Installing the packages failed (see the messages above). Check your internet connection and run play.bat again." }
    Say "Building service.exe..."
    Push-Location $root
    try {
        & $py -m PyInstaller build\service.spec --noconfirm --distpath build\dist --workpath build\work --log-level ERROR
        if ($LASTEXITCODE -ne 0) { Fail "The build failed (see the messages above)." }
    } finally { Pop-Location }
    Say "The game service is built: build\dist\service\service.exe" "Green"
}

# ---- 2. launcher.json --------------------------------------------------------------------
Say ""
Say "Where things are on this PC" "Green"
$old = $null
if (Test-Path $launcher) { $old = Get-Content $launcher -Raw | ConvertFrom-Json }
$oldModels = ""
if ($old -and $old.env -and $old.env.ADM_MODELS_DIR) { $oldModels = $old.env.ADM_MODELS_DIR }

if (-not $Godot) { $Godot = Ask-Path "Where is Godot? (the file Godot_v4.7.2-stable_win64.exe)" $(if ($old) { $old.godot } else { "" }) $true }
if (-not $LlamaServer) { $LlamaServer = Ask-Path "Where is llama-server.exe? (inside the llama.cpp folder you unzipped)" $(if ($old) { $old.llama_server } else { "" }) $true }
if (-not $Models) { $Models = Ask-Path "Where is your models folder? (the one with qwen3.5, kokoro and embed inside)" $oldModels $false }
foreach ($p in @($Godot, $LlamaServer, $Models)) { if (-not (Test-Path $p)) { Fail "Not found: $p" } }

# the model the game is tuned for: Qwen3.5 **9B**, Q4_K_M first, then any other build of it;
# then Ministral 3 8B, the model before it (English only); anything else last
$all = @(Get-ChildItem -Path $Models -Filter "*.gguf" -Recurse -ErrorAction SilentlyContinue | Where-Object { $_.Name -notmatch "mmproj" })
$gguf = $all | Sort-Object @{ Expression = {
        $n = $_.Name.ToLower()
        $qwen = $n -match "qwen3\.5" -and $n -match "9b"
        if ($qwen -and $n -match "q4_k_m") { 0 } elseif ($qwen) { 1 } elseif ($n -match "ministral" -and $n -match "8b") { 2 } else { 3 } } }, Name | Select-Object -First 1
if ($gguf -and $gguf.Name -notmatch "qwen3\.5.*9b") { Say "Note: Qwen3.5 9B not found; using $($gguf.Name). The game is tuned for Qwen3.5 9B, and other languages than English need it." "Yellow" }
if (-not $gguf) { Fail "No model file (.gguf) in $Models. Put the Qwen3.5 9B .gguf in $Models\qwen3.5\ and run play.bat again." }
if (-not (Test-Path (Join-Path $Models "kokoro"))) { Say "Note: no kokoro folder in ${Models}: the game will run without voices." "Yellow" }
if (-not (Test-Path (Join-Path $Models "embed"))) { Say "Note: no embed folder in ${Models}: the game needs it to read the world's pages." "Yellow" }

if (-not (Test-Path (Join-Path $Models "embed\granite-embedding-97m-multilingual-r2"))) { Say "Note: no granite-embedding-97m-multilingual-r2 in $Models\embed: only English can be played." "Yellow" }
if (-not (Test-Path (Join-Path $Models "supertonic-3"))) { Say "Note: no supertonic-3 folder in ${Models}: languages other than English will have no voice." "Yellow" }

function Fwd($p) { return ($p -replace '\\', '/') }

# The audio models (optional, phase 8): ACE-Step for music, MOSS-SoundEffect for
# sounds. scripts\setup-audio.ps1 installs them next to the models folder.
$audioRoot = Split-Path -Parent $Models
$audio = [ordered]@{}
$ace = Join-Path $audioRoot "ace-step"
if ($old -and $old.env -and $old.env.ADM_MUSIC_DIR) { $ace = $old.env.ADM_MUSIC_DIR }
if ((Test-Path (Join-Path $ace ".venv\Scripts\python.exe")) -and (Test-Path (Join-Path $ace "checkpoints\acestep-v15-turbo"))) {
    $audio.ADM_MUSIC_PYTHON = (Fwd (Join-Path $ace ".venv\Scripts\python.exe"))
    $audio.ADM_MUSIC_DIR = (Fwd $ace)
}
$mossPy = Join-Path $audioRoot "moss-sfx-venv\Scripts\python.exe"
$mossModel = Join-Path $Models "moss-sfx-v2"
if ($old -and $old.env -and $old.env.ADM_SFX_PYTHON) { $mossPy = $old.env.ADM_SFX_PYTHON; $mossModel = $old.env.ADM_SFX_MODEL }
if ((Test-Path $mossPy) -and (Test-Path (Join-Path $mossModel "model_index.json"))) {
    $audio.ADM_SFX_PYTHON = (Fwd $mossPy)
    $audio.ADM_SFX_MODEL = (Fwd $mossModel)
}
if ($audio.Count -lt 4) { Say "Note: the music and sound models aren't installed, so worlds play without their own music. To add them: scripts\setup-audio.ps1" "Yellow" }

$cfg = [ordered]@{
    godot        = (Fwd $Godot)
    llama_server = (Fwd $LlamaServer)
    llama_args   = @("-m", (Fwd $gguf.FullName), "-ngl", "99", "-c", "6144", "-np", "1", "-fa", "on",
                     "-ctk", "f16", "-ctv", "f16", "--jinja", "--host", "127.0.0.1", "--port", "8080")
    service      = (Fwd (Join-Path $root "build\dist\service\service.exe"))
    service_args = @()
    env          = [ordered]@{
        ADM_MODELS_DIR  = (Fwd $Models)
        ADM_DATA_DIR    = (Fwd (Join-Path $root "data"))
        ADM_SAMPLES_DIR = (Fwd (Join-Path $root "campaigns"))
    }
    port         = 47811
}
foreach ($k in $audio.Keys) { $cfg.env[$k] = $audio[$k] }
$json = $cfg | ConvertTo-Json -Depth 5
[System.IO.File]::WriteAllText($launcher, $json, (New-Object System.Text.UTF8Encoding $false))  # no BOM: Godot reads it
Say "Saved: $launcher" "Green"
Say "  model: $($gguf.Name)"

# ---- 3. desktop shortcuts --------------------------------------------------------------------
if ($Shortcuts -eq "") {
    Say ""
    $Shortcuts = (Read-Host "Put two shortcuts on your desktop, 'AI Dungeon Master' and 'AI Dungeon Master Creator'? (Y/n)").Trim()
}
if ($Shortcuts -eq "" -or $Shortcuts -match "^(y|yes)$") {
    $dir = if ($ShortcutDir) { $ShortcutDir } else { [Environment]::GetFolderPath("Desktop") }
    $shell = New-Object -ComObject WScript.Shell
    foreach ($sc in @(@("AI Dungeon Master", "play.bat", "Play the AI Dungeon Master"),
                      @("AI Dungeon Master Creator", "creator.bat", "Make a world for the AI Dungeon Master"))) {
        $lnk = $shell.CreateShortcut((Join-Path $dir ($sc[0] + ".lnk")))
        $lnk.TargetPath = Join-Path $root $sc[1]
        $lnk.WorkingDirectory = $root
        $lnk.IconLocation = "$Godot,0"
        $lnk.Description = $sc[2]
        $lnk.Save()
    }
    Say "Shortcuts made in $dir" "Green"
}
Say ""
Say "All set." "Green"
