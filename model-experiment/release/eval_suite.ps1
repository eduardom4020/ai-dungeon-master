# The eval scenarios one after the other on one llama-server, results to a log.
# Runs on its own (start it with Start-Process for a long night):
#
#   .\eval_suite.ps1 -Tag qwen [-Runs 2] [-Poc <another copy of poc>] [-Scenarios refusals,lore]
param([string]$Tag = "suite", [int]$Runs = 2, [string]$Poc = "",
      [string]$Scenarios = "refusals,tavern_night,companions,witnesses,lore", [string]$Config = "")
$repo = (Resolve-Path "$PSScriptRoot\..\..").Path
if (-not $Poc) { $Poc = "$repo\poc" }
if (-not $Config) { $Config = "$repo\launcher.json" }
$cfg = Get-Content $Config -Raw | ConvertFrom-Json
$log = "$repo\data\logs\suite-$Tag.log"
"start $(Get-Date -Format s)" | Out-File $log -Encoding utf8
$srv = Start-Process $cfg.llama_server -ArgumentList $cfg.llama_args -PassThru -WindowStyle Hidden `
       -RedirectStandardError "$repo\data\logs\suite-llama.log" -RedirectStandardOutput "$repo\data\logs\suite-llama.out"
while ($true) {
    try { if ((Invoke-RestMethod http://127.0.0.1:8080/health -TimeoutSec 2).status -eq "ok") { break } } catch {}
    if ($srv.HasExited) { "llama-server died" | Out-File $log -Append -Encoding utf8; exit 1 }
    Start-Sleep -Milliseconds 300
}
foreach ($p in $cfg.env.PSObject.Properties) { Set-Item "env:$($p.Name)" $p.Value }
$env:ADM_LLM_BACKEND = "llamacpp"; $env:PYTHONIOENCODING = "utf-8"; $env:HF_HUB_OFFLINE = "1"
try {
    Push-Location $Poc
    foreach ($sc in $Scenarios.Split(",")) {
        "=== $sc" | Out-File $log -Append -Encoding utf8
        & "$repo\.venv\Scripts\python.exe" evals\run_eval.py --scenario $sc --runs $Runs --label "$Tag-$sc" 2>$null |
            Out-File $log -Append -Encoding utf8
    }
} finally {
    Pop-Location
    Stop-Process -Id $srv.Id -Force -ErrorAction SilentlyContinue
    "end $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
}
