# Phase 0, round 1: one change at a time vs llamacpp-cuda-f16, scifi world only.
Set-Location $PSScriptRoot
while (Get-Process llama-server -ErrorAction SilentlyContinue) { Start-Sleep 10 }  # test 1 still running
.\run_test.ps1 -Tag kv-q8 -Server @{Kv = "q8_0"} -Worlds scifi
.\run_test.ps1 -Tag referee-cut -Worlds scifi -GameEnv @{ADM_PERF = "referee_cut"}
.\run_test.ps1 -Tag npc-stream -Worlds scifi -GameEnv @{ADM_PERF = "npc_stream"}
.\run_test.ps1 -Tag spec-ngram -Server @{Spec = "ngram-simple"} -Worlds scifi
.\run_test.ps1 -Tag draft-3b -Server @{Draft = $true; Kv = "q8_0"} -Worlds scifi
