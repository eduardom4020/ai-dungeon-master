# Installs the music and sound models for the AI Dungeon Master (Windows, NVIDIA).
# Optional: without them the game plays, but worlds have no music or sounds of
# their own. Needs git, uv (installed by play.bat's setup), an NVIDIA card with
# 8 GB or more, and about 35 GB of disk. It takes a while (about 20 GB to download).
#
#   powershell -ExecutionPolicy Bypass -File scripts\setup-audio.ps1 [-Dir C:\AI]
#
# It puts, in -Dir (default: the folder that holds your models folder):
#   ace-step\            ACE-Step 1.5 (music, MIT) with its own Python environment
#   moss-tts\            MOSS-SoundEffect v2 code (sounds, Apache 2.0)
#   moss-sfx-venv\       its Python environment
#   <models>\moss-sfx-v2 its weights
# then adds them to launcher.json. Running it again skips what's already there.
param([string]$Dir = "")
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
$launcher = Join-Path $root "launcher.json"

# The versions this game was tested with (phase 8, 7 Dec 2026).
$AceCommit = "ca1e85fe9430179831e6bc6be790c332190a3866"
$MossCommit = "6d24d68d3cb785c9ce8b627e18e1ae83c162c7f0"

function Say($text, $color = "Gray") { Write-Host $text -ForegroundColor $color }
function Fail($text) { Say ""; Say "PROBLEM: $text" "Red"; exit 1 }
function Fwd($p) { return ($p -replace '\\', '/') }

if (-not (Test-Path $launcher)) { Fail "launcher.json isn't there yet. Run play.bat once first." }
$cfg = Get-Content $launcher -Raw | ConvertFrom-Json
$models = $cfg.env.ADM_MODELS_DIR -replace '/', '\'
if (-not $Dir) { $Dir = Split-Path -Parent $models }
foreach ($tool in @("git", "uv")) { if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) { Fail "$tool isn't installed." } }
$hf = @("tool", "run", "--from", "huggingface_hub[hf_xet]", "hf", "download")

function Clone($url, $dest, $commit) {
    if (-not (Test-Path (Join-Path $dest ".git"))) {
        git clone $url $dest
        if ($LASTEXITCODE -ne 0) { Fail "Could not download $url" }
    }
    git -C $dest fetch --quiet origin $commit 2>$null
    git -C $dest checkout --quiet $commit
}

# ---- music: ACE-Step 1.5 ----------------------------------------------------------------
Say "Music model (ACE-Step 1.5)" "Green"
$ace = Join-Path $Dir "ace-step"
Clone "https://github.com/ACE-Step/ACE-Step-1.5.git" $ace $AceCommit
Push-Location $ace
try {
    uv sync
    if ($LASTEXITCODE -ne 0) { Fail "Could not set up ACE-Step's Python environment." }
    if (-not (Test-Path "checkpoints\acestep-v15-turbo\model.safetensors")) {
        & uv @hf "ACE-Step/Ace-Step1.5" --local-dir checkpoints
        if ($LASTEXITCODE -ne 0) { Fail "Could not download ACE-Step's weights." }
    }
} finally { Pop-Location }

# ---- sounds: MOSS-SoundEffect v2 ------------------------------------------------------------
Say "Sound model (MOSS-SoundEffect v2)" "Green"
$moss = Join-Path $Dir "moss-tts"
Clone "https://github.com/OpenMOSS/MOSS-TTS.git" $moss $MossCommit
$venv = Join-Path $Dir "moss-sfx-venv"
$py = Join-Path $venv "Scripts\python.exe"
if (-not (Test-Path $py)) {
    uv venv -p 3.12 $venv
    if ($LASTEXITCODE -ne 0) { Fail "Could not make MOSS-SoundEffect's Python environment." }
}
Push-Location (Join-Path $moss "moss_soundeffect_v2")
try {
    uv pip install --python $py --extra-index-url https://download.pytorch.org/whl/cu128 --index-strategy unsafe-best-match -e ".[torch-cu128]"
    if ($LASTEXITCODE -ne 0) { Fail "Could not install MOSS-SoundEffect." }
} finally { Pop-Location }
$weights = Join-Path $models "moss-sfx-v2"
if (-not (Test-Path (Join-Path $weights "transformer"))) {
    & uv @hf "OpenMOSS-Team/MOSS-SoundEffect-v2.0" --local-dir $weights
    if ($LASTEXITCODE -ne 0) { Fail "Could not download MOSS-SoundEffect's weights." }
}

# ---- launcher.json ------------------------------------------------------------------------
$env_ = [ordered]@{}
foreach ($p in $cfg.env.PSObject.Properties) { $env_[$p.Name] = $p.Value }
$env_.ADM_MUSIC_PYTHON = (Fwd (Join-Path $ace ".venv\Scripts\python.exe"))
$env_.ADM_MUSIC_DIR = (Fwd $ace)
$env_.ADM_SFX_PYTHON = (Fwd $py)
$env_.ADM_SFX_MODEL = (Fwd $weights)
$cfg.env = $env_
$json = $cfg | ConvertTo-Json -Depth 5
[System.IO.File]::WriteAllText($launcher, $json, (New-Object System.Text.UTF8Encoding $false))
Say ""
Say "Music and sounds are ready. In the game: Create a world... > Music and sounds for a world I already made." "Green"
