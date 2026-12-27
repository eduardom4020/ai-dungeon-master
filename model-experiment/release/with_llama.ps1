# Runs one Python script from poc\ against the game's own llama-server
# settings (launcher.json), then stops the server if this script started it.
#
#   .\with_llama.ps1 evals\judge_bench.py --set heldout
param([Parameter(Mandatory)][string]$Script, [Parameter(ValueFromRemainingArguments)][string[]]$Rest)
$repo = (Resolve-Path "$PSScriptRoot\..\..").Path
# ADM_LAUNCHER: another settings file, to test a model without changing the game's own
$cfg = Get-Content $(if ($env:ADM_LAUNCHER) { $env:ADM_LAUNCHER } else { "$repo\launcher.json" }) -Raw | ConvertFrom-Json
function Test-Up { try { (Invoke-RestMethod http://127.0.0.1:8080/health -TimeoutSec 2).status -eq "ok" } catch { $false } }
$srv = $null
if (-not (Test-Up)) {
    New-Item -ItemType Directory -Force "$repo\data\logs" | Out-Null
    $log = "$repo\data\logs\with-llama.log"
    $srv = Start-Process $cfg.llama_server -ArgumentList $cfg.llama_args -PassThru -WindowStyle Hidden `
           -RedirectStandardError $log -RedirectStandardOutput "$log.out"
    while (-not (Test-Up)) {
        if ($srv.HasExited) { Write-Output "llama-server died, see $log"; exit 1 }
        Start-Sleep -Milliseconds 300
    }
}
foreach ($p in $cfg.env.PSObject.Properties) { Set-Item "env:$($p.Name)" $p.Value }
$env:ADM_LLM_BACKEND = "llamacpp"; $env:PYTHONIOENCODING = "utf-8"; $env:HF_HUB_OFFLINE = "1"
$code = 1
try {
    Push-Location "$repo\poc"
    & "$repo\.venv\Scripts\python.exe" $Script @Rest
    $code = $LASTEXITCODE
} finally {
    Pop-Location
    if ($srv) { Stop-Process -Id $srv.Id -Force -ErrorAction SilentlyContinue }
}
exit $code
