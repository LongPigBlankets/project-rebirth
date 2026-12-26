"""Local surface treatments for the four metallurgical bays."""
from metal_bay_kit import *

palette.update(blast='615954', burner='724B36', fireclay='C68558', pool='F88026',
               leach='337677', froth='B1CBC0', mud='9E4627', liquor='98714A',
               ceramicWhite='DED3BD', slag='423E3B', brassTap='B48C52')
metals.update(['blast','burner','leach','brassTap'])

def coatings():
    # Physical scale in metres. Weather streaks follow gravity, rolled metal
    # follows the courses instead. Keep noise phase common across adjoining panels.
    for key,mat in matcache.items():
        k=key.split(':')[0]
        ns=mat.node_tree.nodes
        wire=mat.node_tree.links.new
        bs=ns.get('Principled BSDF')
        def node(kind,x,y):
            n=ns.new('ShaderNode'+kind);n.location=(x,y);return n
        if k in ('kiln','blast','burner','ironScale','brake','iron'):
            stretch,rough,relief=(1.4,1.4,.26),(.39,.81),.008
            tint=[(.15,(.21,.22,.24)),(.45,(.79,.77,.75)),(.68,(1.54,1.22,.97)),(.78,(1.95,1.09,.61))]
        elif k in ('mill','gantry','gantryweb','green','leach','china','navy','yellow'):
            stretch,rough,relief=(2,2,.33),(.31,.66),.003
            tint=[(.18,(.32,.29,.24)),(.37,(.69,.73,.72)),(.67,(1.18,)*3)]
        elif k in ('concrete','paving','clay','fireclay'):
            stretch,rough,relief=(.45,.45,.22),(.58,.95),.012
            tint=[(.23,(.41,.39,.36)),(.45,(.81,.79,.75)),(.77,(1.12,)*3)]
        elif k in ('galv','inox','steel','cathode','copper','contact','brassTap'):
            stretch,rough,relief=(.46,.46,4.7),(.21,.46),.002
            tint=[(.25,(.62,.64,.65)),(.66,(1.19,)*3)]
            bs.inputs['Anisotropic'].default_value=.32
        elif k in ('jade','bath','liquor'):
            stretch,rough,relief=(.18,.11,.2),(.12,.27),.008
            tint=[(.21,(.24,.34,.31)),(.61,(.76,.81,.76)),(.74,(1.31,1.33,1.26))]
            bs.inputs['Metallic'].default_value=.21
            bs.inputs['Coat Weight'].default_value=.52
            bs.inputs['Coat Roughness'].default_value=.13
        elif k=='pool':
            heat=node('ValToRGB',-260,-480)
            stops=heat.color_ramp.elements
            for e,p,c in [(stops[0],.19,(.052,.006,.001,1)),(stops[1],.72,(1,.48,.045,1)),(stops.new(.38),.38,(.92,.045,.001,1))]:
                e.position=p;e.color=c
            grain=next(n for n in ns if n.type=='TEX_NOISE')
            grain.inputs['Scale'].default_value=1.95
            wire(grain.outputs[0],heat.inputs[0]);wire(heat.outputs[0],bs.inputs['Emission Color'])
            bs.inputs['Emission Strength'].default_value=3.9
            bs.inputs['Roughness'].default_value=.31
            continue
        else:continue
        grain=next((n for n in ns if n.type=='TEX_NOISE'),None)
        if not grain:continue
        stretch_node=node('VectorMath',-905,215);stretch_node.operation='MULTIPLY'
        stretch_node.inputs[1].default_value=stretch
        wire(ns.get('Texture Coordinate').outputs['Object'],stretch_node.inputs[0])
        wire(stretch_node.outputs[0],grain.inputs['Vector'])
        remap=node('MapRange',-185,-290)
        for i,v in enumerate([.29,.71,*rough],1):remap.inputs[i].default_value=v
        wire(grain.outputs[0],remap.inputs[0]);wire(remap.outputs[0],bs.inputs['Roughness'])
        for n in ns:
            if n.type=='VALTORGB':
                stops=n.color_ramp.elements
                for i,(p,f) in enumerate(tint):
                    e=stops[i] if i<len(stops) else stops.new(p)
                    e.position=p;e.color=(*(a*b for a,b in zip(mat.diffuse_color,f)),1)
            if n.type=='BUMP':
                n.inputs['Distance'].default_value=relief
                if k in ('jade','bath','liquor'):
                    n.inputs['Strength'].default_value=.16
                    ripple=n.inputs['Height'].links[0].from_node
                    ripple.inputs['Scale'].default_value=5.6
