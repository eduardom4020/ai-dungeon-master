# Milestone 1 foundation: the whole game (Godot window -> frozen service ->
# llama-server) replaying a Phase 0 playtest's inputs. Godot logs, per turn,
# when the first text appeared and when the first audio started playing.
#   .\godot_autoplay.ps1 -World scifi -Turns 50 [-Audible]
param(
    [ValidateSet("scifi", "ledger")][string]$World = "scifi",
    [int]$Turns = 50,
    [string]$Tag = "godot",
    [switch]$Audible,
    [string[]]$Extra = @()   # more client args, e.g. "--skip-after=1.5"
)
$repo = (Resolve-Path "$PSScriptRoot\..\..").Path
$worlds = @{
    "scifi"  = @("scifi-thriller-d445", "data\playtests\scifi-thriller-d445-s20261130-211124.jsonl")
    "ledger" = @("ledger-of-fog-765b", "data\playtests\ledger-of-fog-765b-s20261130-220644.jsonl")
}
$id, $replay = $worlds[$World]
$godot = "C:\AI\godot\4.7.2\Godot_v4.7.2-stable_win64_console.exe"
$out = "$repo\data\foundation-$Tag-$World"
& ollama stop ministral-3:8b-instruct-2512-q4_K_M 2>$null
$a = @("--path", "`"$repo\game`"", "--", "`"--config=$repo\data\launcher.json`"", "--world=$id",
       "`"--autoplay=$repo\$replay`"", "--turns=$Turns", "`"--log=$out.jsonl`"")
if ($Audible) { $a += "--audible" }
$a += $Extra
$g = Start-Process $godot -ArgumentList $a -PassThru -RedirectStandardOutput "$out.out" -RedirectStandardError "$out.err"
if (-not $g.WaitForExit(($Turns * 60 + 300) * 1000)) { Write-Host "timed out"; Stop-Process -Id $g.Id -Force }
Get-Content "$out.out" -Tail 2
Get-Process llama-server, service -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "left running: $($_.Name) $($_.Id)" }
