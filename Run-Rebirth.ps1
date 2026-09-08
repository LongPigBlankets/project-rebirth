param([string]$GodotPath)

$ErrorActionPreference = 'Stop'
if (-not $GodotPath) {
    $rebirthGodotCommand = Get-Command godot, godot4 -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($rebirthGodotCommand) {
        $GodotPath = $rebirthGodotCommand.Source
    } else {
        $GodotPath = Join-Path $env:USERPROFILE 'Downloads\Godot_v4.6.2-stable_win64.exe\Godot_v4.6.2-stable_win64.exe'
    }
}
if (-not (Test-Path -LiteralPath $GodotPath -PathType Leaf)) {
    throw 'Godot was not found. Supply -GodotPath with a Godot 4.6+ executable, or import project.godot in the editor.'
}
& $GodotPath --path $PSScriptRoot
