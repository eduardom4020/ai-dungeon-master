# Phase 0: one speed test = llama-server with the given settings + the
# 50-turn replayed playtest on each world. Logs: data\playtests\*-<tag>.jsonl
#
#   .\run_test.ps1 -Tag llamacpp-cuda -Server @{}
#   .\run_test.ps1 -Tag kv-q8 -Server @{Kv="q8_0"} -Worlds scifi
#   .\run_test.ps1 -Tag combo -Eval -GameEnv @{ADM_PERF="..."}   # the quality gate:
#       the Nov 30 eval suite (4 scenarios x -Runs) instead of the playtests
param(
    [Parameter(Mandatory)][string]$Tag,
    [hashtable]$Server = @{},
    [string[]]$Worlds = @("scifi", "ledger"),
    [int]$Turns = 50,
    [hashtable]$GameEnv = @{},
    [switch]$Eval,
    [int]$Runs = 2,
    [string[]]$Scenarios = @("refusals", "companions", "witnesses", "tavern_night"),
    [string]$Only = ""
)
$repo = Resolve-Path "$PSScriptRoot\..\.."
$replays = @{
    "scifi"  = @("scifi-thriller-d445", "data\playtests\scifi-thriller-d445-s20261130-211124.jsonl")
    "ledger" = @("ledger-of-fog-765b", "data\playtests\ledger-of-fog-765b-s20261130-220644.jsonl")
}
# Ollama must not hold the GPU during a llama-server test.
& ollama stop ministral-3:8b-instruct-2512-q4_K_M 2>$null
& ollama stop ministral-3:3b-instruct-2512-q4_K_M 2>$null
$log = "$repo\data\perf-$Tag-server.log"
$t0 = Get-Date
$srv = Start-Process powershell -ArgumentList (@("-NoProfile", "-File", "`"$PSScriptRoot\llama-server.ps1`"") +
        ($Server.GetEnumerator() | ForEach-Object { if ($_.Value -is [bool]) { "-$($_.Key)" } else { "-$($_.Key)"; "$($_.Value)" } })) `
        -RedirectStandardError $log -RedirectStandardOutput "$log.out" -PassThru -WindowStyle Hidden
while ($true) {
    try { if ((Invoke-RestMethod http://127.0.0.1:8080/health -TimeoutSec 2).status -eq "ok") { break } } catch {}
    if ($srv.HasExited) { Write-Host "server died, see $log"; exit 1 }
    Start-Sleep -Milliseconds 250
}
Write-Host ("server ready in {0:N1}s" -f ((Get-Date) - $t0).TotalSeconds)
$env:ADM_LLM_BACKEND = "llamacpp"; $env:PYTHONIOENCODING = "utf-8"; $env:HF_HUB_OFFLINE = "1"
$env:ADM_PERF = "none"  # the baseline: no experiments (a queue doesn't inherit the previous test's)
foreach ($k in $GameEnv.Keys) { Set-Item "env:$k" $GameEnv[$k] }
try {
    if ($Eval) {
        Push-Location "$repo\poc"
        foreach ($sc in $Scenarios) {
            $onlyArgs = if ($Only) { @("--only", $Only) } else { @() }
            python evals\run_eval.py --scenario $sc --runs $Runs --label "gate-$Tag-$sc" @onlyArgs *> "$repo\data\eval-gate-$Tag-$sc.log"
            Get-Content "$repo\data\eval-gate-$Tag-$sc.log" -Tail 1
        }
        Pop-Location
        $Worlds = @()
    }
    foreach ($w in $Worlds) {
        $id, $rp = $replays[$w]
        python "$repo\poc\evals\playtest.py" --world $id --turns $Turns --character "x" --replay "$repo\$rp" --tag $Tag *> "$repo\data\perf-$Tag-$w.log"
        Get-Content "$repo\data\perf-$Tag-$w.log" -Tail 1
    }
} finally {
    Get-Process llama-server -ErrorAction SilentlyContinue | Stop-Process -Force
    Stop-Process -Id $srv.Id -Force -ErrorAction SilentlyContinue
}
