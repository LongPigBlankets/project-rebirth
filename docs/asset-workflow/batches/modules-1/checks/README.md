# Coordinator checks

`open_ends_check.py` lists tube and cylinder ends that touch nothing: no other part within 6 cm, not on the footprint edge, not within 25 cm of a port marker. Run it on a built `.blend`:

    PORTS=$(python3 -c "import json;m=json.load(open('<build>/<id>_metrics.json'));print(json.dumps([v for k,v in m['markers'].items() if k.startswith('Port_')]))")
    /Applications/Blender.app/Contents/MacOS/Blender --background <build>/<id>.blend --python .asset-image/batches/modules-1/checks/open_ends_check.py -- <HALF_X> <HALF_Z> "$PORTS" <out.json>

Expected hits are vents and stack tops open to air, bolt heads, cylinder bodies and stubs buried inside headers. Any process pipe whose end hangs in the air or stops short of the edge is a defect: connect it to its equipment, or take it to the footprint edge with a proper flanged or capped connection.
