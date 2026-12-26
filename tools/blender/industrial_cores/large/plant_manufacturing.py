"""Restored TL3 manufacturing works, 40 by 120 metres."""
from manufacturing_line import assembly, machining, transfer_stations
from manufacturing_hall import halls, finish
from manufacturing_imports import imports, import_markers

def build(m):
    m.window_bays=[]
    machining(m)
    assembly(m)
    halls(m)
    imports(m)
    m.front=(.385,-1,.368)
    m.detail=((.334,-1,.493),(0,-44,5.29),39.5)
