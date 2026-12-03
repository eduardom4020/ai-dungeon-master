# Phase 0, round 3: prompt_order on top of combo1 + IQ4_XS (scifi), then the
# quality gate (the Nov 30 eval suite) on that whole candidate.
Set-Location $PSScriptRoot
$iq4 = @{Model = "mistralai_Ministral-3-8B-Instruct-2512-IQ4_XS.gguf"}
.\run_test.ps1 -Tag combo2 -Server $iq4 -Worlds scifi -GameEnv @{ADM_PERF = "referee_cut,npc_stream,prompt_order"}
.\run_test.ps1 -Tag combo2 -Server $iq4 -Eval -Runs 2 -GameEnv @{ADM_PERF = "referee_cut,npc_stream,prompt_order"}
