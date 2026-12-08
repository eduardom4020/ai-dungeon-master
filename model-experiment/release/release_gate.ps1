# Milestone 1 release gate (phase 10): the whole game through the Godot window,
# 50 turns per world, then the eval suite on the game's own llama-server
# settings (launcher.json). Logs and results go to data\release-<tag>-*.
#
#   .\release_gate.ps1                       # everything
#   .\release_gate.ps1 -Worlds lanternfall   # one world, no evals
#   .\release_gate.ps1 -Worlds @() -Eval     # evals only
param(
    [string]$Tag = "gate",
    [string[]]$Worlds = @("scifi", "ledger", "lanternfall"),
    [int]$Turns = 50,
    [switch]$Eval,
    [int]$Runs = 2,
    [string[]]$Scenarios = @("refusals", "companions", "witnesses", "tavern_night", "lore")
)
$repo = (Resolve-Path "$PSScriptRoot\..\..").Path
$cfg = Get-Content "$repo\launcher.json" -Raw | ConvertFrom-Json
$godot = $cfg.godot -replace "win64\.exe$", "win64_console.exe"
# world id, replayed inputs, the client's per-turn checks. Sci-fi sends each
# turn as soon as the last is done (the worst case for the voice, as in the
# foundation gate); --ui-test waits for every reveal, which since phase 9
# follows the voice, so Lanternfall plays at a reader's pace.
$plays = @{
    "scifi"       = @("scifi-thriller-d445", "data\playtests\scifi-thriller-d445-s20261130-211124.jsonl", "--no-checks")
    "ledger"      = @("ledger-of-fog-765b", "data\playtests\ledger-of-fog-765b-s20261130-220644.jsonl", "--voice-test")
    "lanternfall" = @("lanternfall", "model-experiment\release\lanternfall-inputs.jsonl", "--ui-test")
}
& ollama stop ministral-3:8b-instruct-2512-q4_K_M 2>$null
foreach ($w in $Worlds) {
    $id, $replay, $checks = $plays[$w]
    $out = "$repo\data\release-$Tag-$w"
    $svcLog = "$repo\data\logs\service.log"
    $mark = if (Test-Path $svcLog) { (Get-Item $svcLog).Length } else { 0 }
    $a = @("--path", "`"$repo\game`"", "--", "`"--config=$repo\launcher.json`"", "--world=$id",
           "`"--autoplay=$repo\$replay`"", "--turns=$Turns", "`"--log=$out.jsonl`"", $checks,
           "`"--screenshot=$out.png`"")
    $t0 = Get-Date
    $g = Start-Process $godot -ArgumentList $a -PassThru -RedirectStandardOutput "$out.out" -RedirectStandardError "$out.err"
    if (-not $g.WaitForExit(($Turns * 90 + 600) * 1000)) { Write-Host "$w timed out"; Stop-Process -Id $g.Id -Force }
    Write-Host ("{0}: exit {1} in {2:N0} min" -f $w, $g.ExitCode, ((Get-Date) - $t0).TotalMinutes)
    Get-Content "$out.out" -Tail 3
    # this run's part of the service log (the [mix] and [voice] lines)
    if (Test-Path $svcLog) {
        $fs = [IO.File]::Open($svcLog, "Open", "Read", "ReadWrite"); $fs.Seek($mark, "Begin") | Out-Null
        $sr = New-Object IO.StreamReader($fs, [Text.Encoding]::UTF8); $sr.ReadToEnd() | Set-Content "$out.service.log" -Encoding utf8; $sr.Close()
    }
    Get-Process llama-server, service -ErrorAction SilentlyContinue | ForEach-Object {
        Write-Host "left running: $($_.Name) $($_.Id)"; Stop-Process -Id $_.Id -Force }
}
if ($Eval) {
    $log = "$repo\data\release-$Tag-llama.log"
    $srv = Start-Process $cfg.llama_server -ArgumentList $cfg.llama_args -PassThru -WindowStyle Hidden `
           -RedirectStandardError $log -RedirectStandardOutput "$log.out"
    while ($true) {
        try { if ((Invoke-RestMethod http://127.0.0.1:8080/health -TimeoutSec 2).status -eq "ok") { break } } catch {}
        if ($srv.HasExited) { Write-Host "llama-server died, see $log"; exit 1 }
        Start-Sleep -Milliseconds 250
    }
    $env:ADM_LLM_BACKEND = "llamacpp"; $env:PYTHONIOENCODING = "utf-8"; $env:HF_HUB_OFFLINE = "1"
    Remove-Item env:ADM_PERF -ErrorAction SilentlyContinue  # the game's own speed settings (agents.PERF_DEFAULT)
    foreach ($p in $cfg.env.PSObject.Properties) { Set-Item "env:$($p.Name)" $p.Value }
    try {
        Push-Location "$repo\poc"
        foreach ($sc in $Scenarios) {
            python evals\run_eval.py --scenario $sc --runs $Runs --label "release-$Tag-$sc" *> "$repo\data\release-$Tag-eval-$sc.log"
            Write-Host "$sc :"; Get-Content "$repo\data\release-$Tag-eval-$sc.log" -Tail 1
        }
        Pop-Location
    } finally {
        Stop-Process -Id $srv.Id -Force -ErrorAction SilentlyContinue
        Get-Process llama-server -ErrorAction SilentlyContinue | Stop-Process -Force
    }
}
