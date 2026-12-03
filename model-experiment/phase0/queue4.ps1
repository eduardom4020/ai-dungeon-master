# Phase 0, round 4: is the one missed "someone entered the room" claim in the
# combo2 gate noise, or a regression? The invented-fact and recall turns of
# tavern_night, 5 runs each, on combo2 and on a control (llama-server with
# Mistral's Q4_K_M and no experiments).
Set-Location $PSScriptRoot
$only = "t04,t05,t06,t08,t11,t12,t15"
.\run_test.ps1 -Tag combo2-claims -Server @{Model = "mistralai_Ministral-3-8B-Instruct-2512-IQ4_XS.gguf"} -Eval -Runs 5 `
    -Scenarios tavern_night -Only $only -GameEnv @{ADM_PERF = "referee_cut,npc_stream,prompt_order"}
.\run_test.ps1 -Tag control-claims -Eval -Runs 5 -Scenarios tavern_night -Only $only
