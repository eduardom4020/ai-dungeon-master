# Milestone 1 foundation: the game service on its own (no Godot), measured
# at the WebSocket by evals/service_client.py.
#   .\service_test.ps1 -Turns 10 [-Exe <frozen service.exe>] [-Tag name]
param(
    [int]$Turns = 10,
    [string]$Exe = "",
    [string]$Tag = "service",
    [string]$World = "scifi-thriller-d445",
    [string]$Replay = "data\playtests\scifi-thriller-d445-s20261130-211124.jsonl",
    [int]$Port = 47811
)
$repo = Resolve-Path "$PSScriptRoot\..\.."
$py = "C:\AI\adm-service\venv\Scripts\python.exe"
$env:ADM_MODELS_DIR = "C:\AI\models"; $env:PYTHONIOENCODING = "utf-8"; $env:ADM_DATA_DIR = "$repo\data"
Remove-Item env:ADM_PERF, env:ADM_LLM_BACKEND -ErrorAction SilentlyContinue  # the defaults
& ollama stop ministral-3:8b-instruct-2512-q4_K_M 2>$null
$llm = Start-Process powershell -ArgumentList "-NoProfile", "-File", "`"$repo\model-experiment\phase0\llama-server.ps1`"",
    "-Model", "mistralai_Ministral-3-8B-Instruct-2512-IQ4_XS.gguf" `
    -RedirectStandardError "$repo\data\foundation-$Tag-llm.log" -RedirectStandardOutput "$repo\data\foundation-$Tag-llm.out" -PassThru -WindowStyle Hidden
while ($true) { try { if ((Invoke-RestMethod http://127.0.0.1:8080/health -TimeoutSec 2).status -eq "ok") { break } } catch {}; Start-Sleep -Milliseconds 250 }
$token = -join ((1..32) | ForEach-Object { "{0:x}" -f (Get-Random -Maximum 16) })
$t0 = Get-Date
if ($Exe) { $svc = Start-Process $Exe -ArgumentList "--port", "$Port", "--token", $token -PassThru -WindowStyle Hidden `
              -RedirectStandardOutput "$repo\data\foundation-$Tag-svc.out" -RedirectStandardError "$repo\data\foundation-$Tag-svc.err" }
else { $svc = Start-Process $py -ArgumentList "`"$repo\poc\service.py`"", "--port", "$Port", "--token", $token -PassThru -WindowStyle Hidden `
              -RedirectStandardOutput "$repo\data\foundation-$Tag-svc.out" -RedirectStandardError "$repo\data\foundation-$Tag-svc.err" }
while (-not (Select-String -Path "$repo\data\foundation-$Tag-svc.out" -Pattern "SERVICE READY" -Quiet -ErrorAction SilentlyContinue)) {
    if ($svc.HasExited) { Write-Host "service died:"; Get-Content "$repo\data\foundation-$Tag-svc.err" -Tail 20; break }
    Start-Sleep -Milliseconds 200
}
Write-Host ("service ready in {0:N1}s" -f ((Get-Date) - $t0).TotalSeconds)
try {
    & $py "$repo\poc\evals\service_client.py" --port $Port --token $token --world $World --replay "$repo\$Replay" `
        --turns $Turns --out "$repo\data\foundation-$Tag.jsonl" --wav-dir "$repo\data\foundation-$Tag-wav"
} finally {
    Stop-Process -Id $svc.Id -Force -ErrorAction SilentlyContinue
    Get-Process llama-server -ErrorAction SilentlyContinue | Stop-Process -Force
    Stop-Process -Id $llm.Id -Force -ErrorAction SilentlyContinue
}
