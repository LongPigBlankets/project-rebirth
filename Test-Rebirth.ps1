param([string]$GodotPath, [switch]$Render)

$ErrorActionPreference = 'Stop'
if (-not $GodotPath) {
    $GodotPath = Join-Path $env:USERPROFILE 'Downloads\Godot_v4.6.2-stable_win64.exe\Godot_v4.6.2-stable_win64_console.exe'
}
if (-not (Test-Path -LiteralPath $GodotPath -PathType Leaf)) {
    throw 'Supply -GodotPath with a Godot 4.6+ console executable.'
}
$rebirthPreviousAppData = $env:APPDATA
try {
    $env:APPDATA = Join-Path $PSScriptRoot '.runtime'
    New-Item -ItemType Directory -Force -Path $env:APPDATA | Out-Null
    & $GodotPath --headless --path $PSScriptRoot --editor --import --quit
    if ($LASTEXITCODE -ne 0) { throw 'Godot import failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/simulation_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Simulation tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/schema_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Schema and placeholder tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/daily_needs_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Daily needs and clock tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/research_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Research progression tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/cooking_bridge_recipe_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Cooking, bridge and typed recipe tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/landscape_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Landscape geometry tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot -- --smoke-test
    if ($LASTEXITCODE -ne 0) { throw 'Scene smoke test failed.' }
    if ($Render) {
        & $GodotPath --path $PSScriptRoot --script res://tests/render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Rendering tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/landscape_render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Landscape rendering tests failed.' }
    }
} finally {
    $env:APPDATA = $rebirthPreviousAppData
}
