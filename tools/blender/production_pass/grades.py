"""Proposed minimum workshop grade, independent of output grade and live gates."""
import re

def first_grade(key,row):
    title=row['Order']
    station=row['Proposed station or process']
    def matches(pattern):
        return re.search(pattern,title,re.I) is not None
    def two(pattern):
        return 2 if matches(pattern) else 1
    g=int((re.search(r' G(\d)\b',title) or [None,1])[1])
    if key=='industrial_farm':return int(row['Can select at'][-1])
    if key=='mill':return two('G3|Dry Carbs')
    if key=='kitchen':return 1 if matches('Reheat meal|Thaw') else (g+1)//2
    if key=='fields':return 3 if matches('Advanced dressing') else two('Chemical dressing|^Rice ')
    if key=='farm':return two('Fed |Slaughter|Cheese|Collect eggs')
    if key=='fermentation':return two('Selected |Hopped |Bottling|Beet |Ferments G3')
    if key=='preserves':return two('^Tinned|^Rations')
    if key=='textiles':
        if g>=3 or matches('Luxury Goods'):return 3
        return two('G2|Protective|Cold Weather')
    if key=='leather':return two('Leather G3|Leather Goods G[23]')
    if key=='paper':return two('Print a batch|Cardboard G2|Die-cut|Paper G2')
    if key=='insulation':return two('G[234]')
    if key=='garage':
        if matches('Car G4|Military Vehicles G[34]'):return 3
        return two('Lorry|Car G3|Military Vehicles G2|Chassis G3')
    if key=='rail':return two('Locomotive G[34]|Construction Equipment')
    if key=='hangar':return two('Flying Vehicles G[23]|Drones')
    if key=='oil':return two('^Methane')
    if key=='water':return two('Biological|Nutrient')
    if key=='waste':return two('Recover oil')
    if key=='maintenance':
        if station=='Workshop repair':return 3 if matches('Medical') else 2
        return g
    if key in ('data','valve','marine'):return 1
    raise KeyError(key)
