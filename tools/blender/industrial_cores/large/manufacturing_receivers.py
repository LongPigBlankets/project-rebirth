"""Create interchangeable manufacturing wall inserts for the game export."""
from fabrication import Studio, PLAN, padfloor, transfer_stations, steel, finish, bpy
import plant_manufacturing as plant
import manufacturing_hall
import electric_transfer

class Factory(Studio):
    split_receivers=True
    insert=''

    def begin_receiver(self,side,y):
        self.insert=('Wide' if (side,y) in self.wide_stations else 'Regular')
        self.insert+=('W' if side<0 else 'E')+('N' if y>0 else 'S')
        self.group('Wall')

    def end_receiver(self,side):
        self.insert=''
        self.group('Perimeter / %d'%side)

    def group(self,name,pivot=None):
        if self.insert:
            name=('WindowPane' if name=='Window glass' else 'Panel')+self.insert
        super().group(name,pivot)

def game_core():
    PLAN.append(dict(id='manufacturing',grades=[[3]],plot=[40,120,60],motion='Assembly'))
    m=Factory('manufacturing',1)
    m.name='manufacturing'
    m.key='manufacturing_large'
    m.wide_stations=set()
    padfloor(m)
    transfer_stations(m)
    plant.build(m)
    add_inserts(m)
    m.finish()
    steel()
    finish()
    sc=bpy.context.scene
    sc['model']='manufacturing'
    plant.import_markers(sc)
    for name,point in m.ends.items():
        ob=bpy.data.objects.new('Station_'+name,None)
        sc.collection.objects.link(ob)
        ob.location=point
    bpy.context.view_layer.update()
    return sc

def add_inserts(m,vertical=False):
    # Keep the regular facade. From the second pass retain just the wide
    # openings, clerestories and conveyors, omitting all common structure.
    common=m.parts
    m.parts={}
    m.wide_stations={(s,y) for s in (-1,1) for y in (-30,30)}
    manufacturing_hall.walls(m,front_only=vertical)
    if vertical:
        from manufacturing_vertical import north_slot
        for side in (-1,1):north_slot(m,side)
    for key,mesh in m.parts.items():
        if key.startswith(('PanelWide','WindowPaneWide')):common[key]=mesh
    m.parts=common
    for side,y in sorted(m.wide_stations):
        key=('west' if side<0 else 'east')+('_north' if y>0 else '_south')
        regular='Transfer station / '+key
        m.parts['Regular'+key]=m.parts.pop(regular)
        electric_transfer.transfer(m,True,side,y)
        m.parts['Wide'+key]=m.parts.pop(regular)
