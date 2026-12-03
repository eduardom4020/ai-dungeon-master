# Phase 0, round 2: the kept changes (referee_cut + npc_stream) as the new
# reference, then server-side variants on top of it. Scifi world only.
Set-Location $PSScriptRoot
$keep = @{ADM_PERF = "referee_cut,npc_stream"}
.\run_test.ps1 -Tag combo1 -Worlds scifi -GameEnv $keep
.\run_test.ps1 -Tag combo1-vulkan -Server @{Build = "vulkan"} -Worlds scifi -GameEnv $keep
$iq4 = "C:\AI\models\ministral-3\mistralai_Ministral-3-8B-Instruct-2512-IQ4_XS.gguf"
while (-not (Test-Path $iq4) -or (Get-Item $iq4).Length -lt 4400MB) { Start-Sleep 15 }
Start-Sleep 20  # let the download finish writing
.\run_test.ps1 -Tag combo1-iq4xs -Server @{Model = "mistralai_Ministral-3-8B-Instruct-2512-IQ4_XS.gguf"} -Worlds scifi -GameEnv $keep
