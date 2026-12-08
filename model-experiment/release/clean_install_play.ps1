# Release gate: play a fresh clone (made by setup.ps1 from GitHub, with its own
# empty data folder) through its own launcher.json, so the sample worlds are
# installed and indexed from scratch.
#   .\clean_install_play.ps1 -Clone C:\path\to\clone [-World ashwick] [-Turns 15]
param([Parameter(Mandatory)][string]$Clone, [string]$World = "ashwick", [int]$Turns = 15)
$here = $PSScriptRoot
$cfg = Get-Content "$Clone\launcher.json" -Raw | ConvertFrom-Json
$godot = $cfg.godot -replace "win64\.exe$", "win64_console.exe"
$out = "$Clone\data\clean-play-$World"
New-Item -ItemType Directory -Force "$Clone\data" | Out-Null
$a = @("--path", "`"$Clone\game`"", "--", "`"--config=$Clone\launcher.json`"", "--world=$World",
       "`"--autoplay=$here\$World-inputs.jsonl`"", "--turns=$Turns", "`"--log=$out.jsonl`"", "--ui-test")
$g = Start-Process $godot -ArgumentList $a -PassThru -RedirectStandardOutput "$out.out" -RedirectStandardError "$out.err"
if (-not $g.WaitForExit(($Turns * 120 + 600) * 1000)) { Write-Host "timed out"; Stop-Process -Id $g.Id -Force }
Get-Content "$out.out" -Tail 2
Get-Process llama-server, service -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "left running: $($_.Name)"; Stop-Process -Id $_.Id -Force }
