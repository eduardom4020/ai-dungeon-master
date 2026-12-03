# Phase 0 (milestone 1): start llama-server (llama.cpp) for a speed test.
# The game then talks to it with: $env:ADM_LLM_BACKEND="llamacpp"
#
#   .\llama-server.ps1                         # 8B, CUDA, ctx 6144, flash attention, f16 KV
#   .\llama-server.ps1 -Kv q8_0                # quantized KV cache
#   .\llama-server.ps1 -Build vulkan
#   .\llama-server.ps1 -Draft                  # speculative decoding with the 3B as draft
#   .\llama-server.ps1 -Spec ngram-simple      # draft-free speculation (n-grams from the context)
#   .\llama-server.ps1 -Extra "--cache-ram","0"
#
# Models: Mistral's own GGUF files (huggingface.co/mistralai/Ministral-3-*-GGUF)
# in C:\AI\models\ministral-3. Ollama's blobs can't be used: they bundle the
# vision encoder in a layout llama.cpp rejects ("expected 531 tensors, got 309").
# -Model 8b, 3b, or a file name in that folder. llama.cpp: C:\AI\llama.cpp\<build>.
param(
    [string]$Build = "cuda",
    [string]$Release = "b12923",
    [int]$Ctx = 6144,
    [string]$Kv = "f16",
    [string]$Fa = "on",
    [int]$Slots = 1,
    [switch]$Draft,
    [string]$Spec = "",
    [int]$DraftMax = 8,
    [string]$Model = "8b",
    [string[]]$Extra = @(),
    [int]$Port = 8080
)
$dir = "C:\AI\models\ministral-3"
$gguf = @{ "8b" = "$dir\Ministral-3-8B-Instruct-2512-Q4_K_M.gguf"; "3b" = "$dir\Ministral-3-3B-Instruct-2512-Q4_K_M.gguf" }
if (-not $gguf.ContainsKey($Model)) { $gguf[$Model] = "$dir\$Model" }
$exe = "C:\AI\llama.cpp\$Release\$Build\llama-server.exe"
$srvArgs = @("-m", $gguf[$Model], "-ngl", "99", "-c", "$Ctx", "-np", "$Slots", "-fa", $Fa,
          "-ctk", $Kv, "-ctv", $Kv, "--jinja", "--host", "127.0.0.1", "--port", "$Port", "--metrics")
if ($Draft) { $srvArgs += @("-md", $gguf["3b"], "-ngld", "99", "--spec-type", "draft-simple", "--spec-draft-n-max", "$DraftMax",
                            "-ctkd", $Kv, "-ctvd", $Kv) }
if ($Spec) { $srvArgs += @("--spec-type", $Spec) }
$srvArgs += $Extra
Write-Host "$exe $($srvArgs -join ' ')"
& $exe @srvArgs
