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
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/simulation_timing_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Cross-speed simulation timing tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/spatial_index_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Spatial collision index tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/simulation_boundary_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Simulation command/snapshot boundary tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/hills_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Elevation, cliff and uphill movement tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/settlement_systems_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Save slots, skills, priority and research tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/schema_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Schema and placeholder tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/industry_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Graded goods and modular steelworks tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/daily_needs_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Daily needs and clock tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/sleep_schedule_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Settler sleep schedule tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/frontier_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Excavation, carts and metallurgy tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/production_ui_features_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Bottle accounting, digging focus, depletion and cheat tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/goods_accounting_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Rolling inventory accounting tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/add_cheat_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Add-goods cheat and pickup tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/research_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Research progression tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/cooking_bridge_recipe_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Cooking, bridge and typed recipe tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/landscape_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Landscape geometry tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/decoration_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Decoration culling, LOD and clearance tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/river_detail_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'River currents, debris and clearance tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/settler_priorities_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Settler priorities, fishing and avoidance tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/tools_needs_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Tool progression, bottles and timed needs tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/river_water_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'River drinking and physical water hauling tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/site_access_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Work slots, tent interiors, move holds and exploration tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot --script res://tests/shadow_menu_test.gd
    if ($LASTEXITCODE -ne 0) { throw 'Menu and shadow preference tests failed.' }
    & $GodotPath --headless --path $PSScriptRoot -- --smoke-test
    if ($LASTEXITCODE -ne 0) { throw 'Scene smoke test failed.' }
    if ($Render) {
        & $GodotPath --path $PSScriptRoot --script res://tests/industry_render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Industrial modules and graded goods UI tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/settlement_systems_render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Save browser, inspectors, research tree and moonlight tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/hills_render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Hill rendering and terrain picking tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/add_cheat_render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Cheat terminal and cargo rendering tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/resources_panel_render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Inventory panel and hematite rendering tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/river_detail_render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'River current and shoreline rendering tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/decoration_render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Grass and rock rendering tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/lighting_render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Lighting, contact shading and access marker tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/production_ui_render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Progress, skills, dig selector and terminal UI tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/frontier_render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Frontier rendering and cart controls tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Rendering tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/landscape_render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Landscape rendering tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/settler_features_render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Settler interaction rendering tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/site_access_render_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Worker stands, tent interiors and exploration rendering tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/shadow_menu_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Shadow menu rendering tests failed.' }
        & $GodotPath --path $PSScriptRoot --script res://tests/game_speed_test.gd
        if ($LASTEXITCODE -ne 0) { throw 'Game speed level, cap and day/night tests failed.' }
    }
} finally {
    $env:APPDATA = $rebirthPreviousAppData
}
