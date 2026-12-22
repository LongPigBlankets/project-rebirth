"""Build the module concept briefs and account for every temporary production order."""
import csv, json, re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'docs/asset-workflow/reviews/production-module-pass'
ORDERS=list(csv.DictReader((ROOT/'docs/design/production-orders.csv').open(encoding='utf-8-sig')))
LEVELS=json.loads((ROOT/'data/catalog/style_tokens.json').read_text())['tech_levels']
MIN_MODULE_AREA_M2=80

def check_plots(f):
    plots=f.get('plots',[f['plot']]*len(f['grades']))
    if len(plots)!=len(f['grades']):
        raise ValueError(f"{f['id']} needs one footprint per grade")
    for grade,(w,d,h) in enumerate(plots,1):
        if min(w,d,h)<=0 or w*d<MIN_MODULE_AREA_M2:
            raise ValueError(f"{f['id']} G{grade} needs at least {MIN_MODULE_AREA_M2} m², got {w} × {d} m")
    return plots

families=[]
def module(key,title,plot,stations,reason,ports,motion,*grades):
    families.append(dict(id=key,title=title,plot=plot,stations=stations.split('|'),reason=reason,ports=ports,motion=motion,grades=grades))
module('mill','Grain and feed mill',(12,15,11),'Feed mill|Grain mill|Pasta works',
       'Stone grinding and a separate feed line share grain receiving. Powered mixing, precise dosing and drying justify one upgrade.',
       'West grain, east separate feed intake, front bag collection, rear water at G2','turn shaft and metering wheel, fill sacks, advance pasta rack',
       (2,'Flour, roughage and crushed grain feed','Two 2.5 m diameter timber silos behind the mill reach the chimney cap. The rear yard extends the original 10 m plot by 3 m. Stone walls and timber, slate gable roof with dormer sack hoist, millstone, brass bearing cups, belt wheel and feed chute.'),
       (4,'Adds pasta, egg noodles and fortified feed','Pale steel mill with a shallow gable and straw stripe. Two freestanding 4 m diameter steel silos behind the mill finish 2 m above the elevator head. A 5 m rear extension gives the silos clearance for inspection. Grain elevator, yellow access deck, mixer, pasta press, tray trolley and dust collection.'))
families[-1]['plots']=[(12,13,8),(12,15,11)]
module('kitchen','Community kitchen',(20,16,8),'Kitchen',
       'An open hearth grows into a brick canteen and then a food hall. Shared tables and shaded terraces keep dining separate from the serving queue. The seating counts are design targets for the models.',
       'South serving counter, west provisions, rear water, east wash return. Preserve the existing hearth centres','stir pot, open oven door, vent steam under the hood',
       (1,'Cook basics and simple dishes','A 10 × 8 m field kitchen with a central hearth, sheltered prep and storage bays and a five-seat timber bench at a shared table on the forecourt. Open hand-hewn timber shelter, steep plank roof, low stone cook hearth, single black hanging cauldron, work table, baskets, barrel.'),
       (3,'Adds multi-pan and mixed dishes','Brick canteen with four outdoor tables and sixteen seats beneath canvas umbrellas. Tall steel-framed windows span the upper front. Metal canopy, metal hood and black flue, two cast ranges, chopping counters with utensils, wide serving hatch with folding awning, glazed clerestory and black lighting cables.'),
       (4,'Adds elaborate meals and feast service','A 12 m servery connects to a glazed two-storey dining wing. Six tables on each floor and four on the terrace seat 64. Two clipped corners shape the plan. Post-war food hall, warm cream and straw yellow steel fascia, broad kitchen opening, three stainless ranges, exhaust hoods, three roof extractor cowls, pass counter and metal trays.'))
families[-1]['plots']=[(10,8,5),(10,10,6),(20,16,8)]
families[-1]['seats']=[5,16,64]
module('fields','Field farm',(24,20,6),'Field|Irrigated paddy|Trellis|Plantation|Pasture|Farming and gathering',
       'Gardens already grow all ten crops. Keep those routes. A field farm only earns its space if bulk irrigation and harvesting save labour per unit. This optional design trades a fixed 480 m² plot and extra equipment for larger batches. Crop grades stay the same.',
       'South gate and produce pad, west water, east crop bins, north covered inputs','move irrigation and pump drive, open header gates, fill harvest bins',
       (2,'Base and organic harvests, shade-grown mushrooms','An 8 × 8 m block of grains, legumes and oil crops with a fallow margin, low split rail fence, timber slate-roof utility shed, shaded trays, hand pump, manure cart, brass tap.'),
       (3,'Adds chemical dressing and flooded paddy cultivation','A 12 × 12 m growing block with bunded flooded rice rows, inlet sluice, electrified brick pump house, black cable over timber poles, pipe headers, fertiliser drums, modest hop trellis.'),
       (5,'Adds advanced precision dressing for all crops','A 16 × 16 m block of open crop beds, moving overhead irrigation boom spanning on ground rails, flat white automated fertigation hut, tiny teal lamps, straw yellow crop totes, drip manifolds. No greenhouse.'))
families[-1]['beds']=[8,12,16]
module('farm','Livestock and dairy farm',(24,20,9),'Dairy|Dairy herd|Poultry yard|Farming and gathering',
       'Dairy and poultry share a feed store, water and yard. Keep raw animal handling, fish water and food finishing in distinct sanitary zones. A pond is an alternative rear pen layout.',
       'West feed store, north fresh water, front milk collection, east isolated waste drain','turn churn, move feeder auger and cycle milk pump',
       (2,'Egg collection, grazing dairy herd and butter','Red brown timber dairy barn with stone footings, slate roof, open shaded milking stalls, small fenced paddock with a cow and separate chicken coop, real wood butter churn and milk cans.'),
       (4,'Adds fed livestock, meat and hides, cheese, managed egg production and fed fish','Dairy with open milking stalls and a separate glazed clean processing bay, closed stainless milk cooler and pipework, feed silo, poultry run, lined outdoor fish raceway at rear, steel low pitch roof with straw stripe, yellow guard rails.'))
module('fermentation','Sugar and fermentation works',(16,14,10),'Mill|Bottling|Brewery|Winery|Fermentation',
       'Juice extraction, evaporation and controlled fermentation share a wash house, heat, tanks and bottling. Keep vinegar cultures segregated. Industrial ethanol still runs through the installed distillation equipment.',
       'West crop intake, north water and heat, front bottles, east drain','turn cane rolls, circulate vat liquid and index bottle conveyor',
       (2,'Cane sugar, fruit wine, basic ale, vinegar and starter culture','Victorian red brick sugar and brew house, slate roof with exposed beams, cane crusher rollers with side hopper, copper kettle under vent hood, wooden fermentation vats, short flue and loading doors with barrels.'),
       (4,'Adds beet diffusion, controlled cultures, hopped and selected brews, selected wine and carbonation','1970s cream steel brewery and sugar works with straw bands, tall stainless conical fermenters, insulated steam pipes, safety-yellow catwalk, outside steel beet washer and covered bottle conveyor with green bottles.'))
module('preserves','Preserving house and cannery',(14,12,7),'Smokehouse|Preserving|Pickling|Cannery|Packing',
       'Curing, drying, bottling and canning share receiving and packing. Restrict this line to food and keep fresh preparation apart from the cooked discharge.',
       'West raw bench, north wash water and heat, east waste, front sealed goods','smoke from active flue, rotate can seamer and move tray conveyor',
       (2,'Salt, cure, smoke, pickle and dry fruit, vegetables, fish and meat','Brick smokehouse with paired brick flues, slate roofs, timber canopy with open hanging racks of smoked fish and herbs, salt barrel, pickle crocks, preserving kettle and wooden packing tables.'),
       (4,'Adds sealed tins, mixed meals and packed rations','Postwar cannery, enamelled cream cladding and ochre stripe, low pitch roof, open front packing bay with twin horizontal pressure retorts on legs with circular locking doors, steam headers, stacks of silver tins on a conveyor and a yellow seamer.'))
module('textiles','Textile and garment works',(16,12,9),'Spinning|Loom|Tailor|Tailor and jeweller',
       'One spinning, weaving and garment hall with clean cutting tables replaces separate thread and weaving shops. The finishing bench fits jewellery and trims the fur coat for Luxury Goods.',
       'West fibre bales, east cloth and garment racks, north power, south service door','spin bobbins, drive shuttle and advance cloth across rollers',
       (2,'Spun thread, plain woven fabric and simple clothing','Early industrial brick mill with steep slate roof, open loom bay, timber frame loom with visible thread and hanging cream woven cloth, tall spinning bobbins, overhead line shaft, brass lamps, wool bales.'),
       (3,'Adds denser fabrics, cold-weather layers and sewn protective clothing','Electrified pre-war weaving shed, sawtooth roof and brick piers, long green power looms, large flywheel, overhead motor with black wiring and hanging lights, cutting table with blue fabric rolls.'),
       (5,'Adds technical laminates, advanced protective clothing and luxury finishing','Clean automated textile hall with panel parapet and teal status lamps, computerised jacquard gantry weaving a striped textile, fabric roll lift, enclosed garment cutting bed, small enclosed fine finishing room.'))
module('leather','Tannery and leatherworks',(12,10,7),'Tannery|Leatherworker',
       'Hide treatment and finished leather share a yard but have separate wet and dry rooms. The upgrade adds powered drum finishing and precision stitching.',
       'Hides west, clean bench east, north wash water and isolated effluent, front collection','rotate tanning drum and drive sewing treadle',
       (2,'Salt-cured leather and simple leather goods','Stone and ochre timber tannery with gabled slate roof, open timber beamhouse, oak steeping vats with iron hoops, two natural hides stretched on frames, trestle and hand stitching bench.'),
       (4,'Adds dyed leather and fitted goods G2–G3','1970s red brick and steel tannery, low roof, large horizontal wood tanning drum with steel hoops on geared trunnions, covered trough with drain, glazed dry sewing room with sewing machines and russet leather rolls, yellow guard.'))
module('paper','Timber, pulp and packaging works',(18,14,10),'Sawpit|Chipper|Paper mill|Board mill|Print and binding workshop|Packing workshop',
       'A shared woodyard feeds dry conversion and wet pulping. Bookbinding and carton finishing can use recovered stock before a wet line is built.',
       'West log and bale entry, north steam and water, east effluent, south dry goods','run saw and chipper, feed sheet rollers and index cutter',
       (2,'Sawn lumber, chips from logs and offcuts, hand cut cartons and short-run binding','Timber sawmill with high slate truss canopy, horizontal log carriage and blade guard, neatly stickered lumber, timber chute to chip bin, separate enclosed brick paper finishing bay with a book press and folded cardboard.'),
       (4,'Adds repulping, new sheets and board, die-cut packaging and batch printing','Wide post-war board mill. A steel chip conveyor rises to a covered pulper. Stainless drying roller train feeds a large white paper reel at open front. Corrugated cardboard packs and press in separate bay, twin rear tanks and yellow grated access platforms.'))
module('insulation','Insulation works',(14,10,8),'Insulation works',
       'One finishing line cuts and packs insulating mats. The hot glass and closed resin cells are isolated. A powered enclosure justifies one upgrade, not a building per feedstock.',
       'West dry feed, north power and hot service, east extraction, front finished rolls','turn felting rollers and advance cutting carriage',
       (2,'Press grasses and forestry residues into fibre mats','Straw-filled timber press shop with wood truss slate roof, stacked dry fibres, broad twin wooden rollers, brass screw platen, bundled mats underneath open bay and flat carts.'),
       (5,'Adds glass fibre, thermoset and advanced silica insulation','Contemporary clean steel facility, grey cladding, flat parapet roof, insulated high heat cell, extraction cyclone with supported broad duct, three teal status lights, guarded roller conveyor dispensing thick golden mineral wool rolls and cut white panels.'))
module('garage','Vehicle assembly garage',(18,14,9),'Garage|Transport|Assembly|Fleet conversion|Vehicle overhaul',
       'Axle, chassis, driveline and electrical bays share a vehicle lift. Recovery and repairs to passenger vehicles remain in situ. Workshop cart assembly is an early alternative.',
       'South drive-through, west parts dock, rear power, east vehicle clearance','cycle motor hoist, lift chassis, index wheel trolley',
       (3,'Hand carts, motorised carts, regular cars, pickups and early fleet conversions','Electrified brick motor works with northlight roof, overhead chain hoist on steel I-beam, exposed motor on trolley, axle bench and four-door 1930s saloon chassis on stands and black cable.'),
       (4,'Adds lorries, heavier conversions and hybrid fitting','Low-pitched industrial garage with muted blue cladding, tall roller doors, yellow twin-post lift supporting a blue pickup, tyre stacks, steel tool cabinets and overhead travelling crane.'),
       (5,'Adds electric assembly and advanced fleet conversion','Modern ceramic grey vehicle plant with blue trim and flat parapet, open electrically isolated bay with battery sled, two orange articulated arms beside silver unfinished car body, teal stack lights and enclosed electronics room.'))
module('rail','Rail and heavy assembly works',(30,20,12),'Rail works|Heavy assembly yard',
       'A gantry and bogie pit build rolling stock and handle heavy crane chassis. This also gives heavy assemblies an alternative to the existing assembly line.',
       'West steel, north services, east assembly apron and an east–west rail exit','move bridge hoist along runway, raise hook block and drive wheel lathe',
       (3,'Wagons and coal locomotives','Long masonry locomotive shed, four glazed sawteeth, full-width folding doors, black steam locomotive boiler on wheeled frame protruding from end doors, open front shows trussed crane, stacked flanged railway wheels and chain block.'),
       (5,'Adds diesel and electric locomotives and heavy crane assembly','Modern tall grey and blue rolling-stock hall with three rows of roof units and a raised full-width shutter, boxy electric locomotive body over bogies on rails, yellow double-girder gantry with cable reel and hook, crane boom fabrication jig, flat roof vents and teal indicators.'))
families[-1]['plots']=[(30,20,12),(30,22,12)]
module('marine','Shipworks and waterfront fit-out',(240,80,54),'Shipyard',
       'A ship-only building would have two orders. This is the waterfront installation of the rail and heavy assembly works. It shares the same crane, plate work and workshop. The slipway replaces the track apron on shore, without adding another building ladder.',
       'Clear 180 × 30 m container ship slot with an east slipway terminating at water, north steel and south fitting dock, rear power','travel slings and wind slipway winch',
       (4,'Diesel and electric hull fitting on the shared heavy works line','Waterfront version of heavy vehicle yard with inclined launch rails under a 180 × 30 m container ship with dark steel sides, red antifouling, forward container bays and the command centre aft, two yellow portal cranes and access scaffolds clearing the mast, a taller blue fitting shop with offices on the right, mooring bollards. Show only a narrow water strip at the launch end.'))
families[-1]['ship_slot']=[180,30]
module('hangar','Aviation and drone hangar',(100,40,10),'Hangar|Fleet depot refit|Drone assembly',
       'Flight control, airframe assembly and drone integration share a clear-span bay, test bench and overhead lifting. Drone recovery stays in the workshop.',
       '24 × 20 m hangar and apron with a 100 m unmarked asphalt strip running east–west across the front of the hangar, west parts, north power, east avionics room','index hoist, test a propeller and move inspection lamp',
       (3,'First flying vehicle and conventional airframes','Early hangar, exposed arched steel trusses, brick footings, ribbed metal curved roof, wide doors retracted. Fabric-covered single engine high wing monoplane inside facing out, timber propeller, wheeled tool trolley and spares rack.'),
       (5,'Adds G2–G3 aircraft, drone assembly and refit','Clean modern wide hangar with telescoping doors, flat blue-trim roof, small twin engine aircraft with slender wings, workstand below one engine, distinct side electronics bay with large industrial survey quadcopter, hanging work lights and teal indicators.'))
families[-1]['airstrip']=[100,18]
module('oil','Oil and gas wellhead',(30,30,15),'Production wellhead',
       'Each well occupies a 30 × 30 m pad. The pumpjack at full lift and the closed gas train each reach 15 m. Upgrading changes lift and gas handling. Deposits determine oil grade, not the building.',
       'South inspection path, west heat input, east oil outlet and G2 rear gas and wastewater outlets','move walking beam with crank and counterweights or cycle separator valves',
       (3,'Heated viscous crude and liquid-only wells','Early industrial oil pad with red-brown working horsehead pumpjack on massive steel A-frame, polished sucker rod, paired crank weights and belt drive, small riveted receiver, steam pipe and insulated manifold, brick motor shed.'),
       (4,'Extracts methane and ethane together with a separate produced-water outlet. Also recovers helium on the specialised order. All four crude grades remain deposit-dependent','Post-war well pad with flanged valve tree, large horizontal white separator on saddles with gauges, vertical scrubber, insulated flowlines on supports to the edge, pale control hut, olive green stripe, yellow access rail and checkerplate stairs.'))
module('water','Water treatment facility',(18,14,8),'Water Treatment Facility',
       'Clarification, sludge dewatering and biological polishing are distinct stages. Collect sanitation return at the inlet. Keep the oil recovery line separate.',
       'West dirty inlet, east clean outlet, rear sludge collection, front sampling and service aisle','turn clarifier rake, aerate, cycle filter press',
       (3,'Sanitation return, settling, clarification, coal fines and sludge pressing','Brick pump house and 8.96 m diameter circular concrete settling basin with green-grey water, riveted radial scraper bridge, entry screen, pipe elbows and red wheels, black motor cables and small plate press.'),
       (4,'Adds biological and nutrient-assisted treatment','Postwar municipal plant, larger 11.2 m diameter circular settling tank with yellow steel radial scraper bridge, adjoining rectangular aerated basins, low green-striped pump house, blue pipe manifolds and plate filter press.'))
families[-1].update(plots=[(18,14,8),(22,20,8)],clarifier_diameters_m=[8.96,11.2])
module('waste','Waste treatment plant',(15,10,8),'Waste Treatment Plant',
       'Sorting provides a clean organic fraction for a segregated compost bay. Isolate the heated oil-recovery train from the open sort area. No selectable recovery bias.',
       'South rubbish tipping pad, separate east sorted bins, bunded west oil connections, rear sludge outlet','run picking belt and drum, turn compost aerator, cycle sealed oil pump',
       (3,'Mixed rubbish and electronic sorting plus three organic compost routes','Pre-war sorting works with raised steel tipping hopper, inclined cleated conveyor to a rotary perforated trommel, scrap and bottle bins under chutes, separate walled compost bays, brick and sawtooth lean-to, visible drive and black cable.'),
       (5,'Adds filtration and recovery of heavy oil with toxic sludge','Modern automated materials recovery plant retaining conveyor, rotating drum, sorted skips and compost bays, new separate concrete containment bund with two oil tanks, cylindrical filter, pipe rack, pump and sludge tote, green stripe and yellow rails.'))
families[-1]['plots']=[(15,10,8),(30,15,9)]
module('valve','Liquid valve',(10,8,3),'Liquid Valve',
       'Six waste streams share one outlet. A shore pump and longer pier quadruple capacity without changing the streams.',
       'North pipe connection, south riprap shore outlet, east handwheel access','move stem and wheel and show a discharge only when active',
       (2,'One unit per hour for Black Water, Oil Waste, Sludge, Sour Water, Toxic Sludge and Wastewater','Shoreline industrial valve with stepped service access and reinforced banks. One large weathered cast iron pipe runs from the back through two bolted flanges and a vertical gate valve with red horizontal spoked handwheel and exposed rising stem to a projecting open outfall over a narrow strip of water. Masonry headwall, bed of stones, iron access grating with tubular rail and small black-cabled limit switch. No building.'),
       (5,'Four units per hour for the same six streams','Onshore twin-pump house with glazed side windows, ventilated roof, two flanged pump sets joining a broad steel discharge pipe on concrete piers. Extend a railed inspection catwalk 12 m over the water.'))
families[-1].update(plots=[(10,8,3),(10,20,7)],throughput=[1,4])
module('maintenance','Operations and maintenance centre',(20,12,7),'O&M Centre G1|O&M Centre G2|O&M Centre G3|Workshop repair',
       'Share workshop attachments and allow repair of industrial, medical and farm robots in equipped service bays. Existing workshop and mechanic requirements remain. Maintenance coverage is a local service. Increasing radius, tooling and server control justify the agreed three grades.',
       'Front parts and service, west supplies, rear power, east dispatch rack','rotate tool bench, wind hose reel and light dispatch panel',
       (3,'Local G1 coverage and basic tool dispatch','Brick repair shop with sawtooth skylight strip, open bay with dark blue bench and vice, large steel spares shelf, grease drum, red hose reel, hanging black cabled lamps, mechanical dispatch map. Separate one-vehicle garage with timber doors.'),
       (4,'Regional G2 service with powered handling and assisted repairs','1970s blue steel service depot, open roller door, yellow monorail hoist lifting gearbox, welding trolley and gas cylinders chained upright, tool boards, large wall hose reel and glazed dispatch office. Single roller-shutter vehicle garage.'),
       (5,'Wider G3 server-assisted coverage and specialist robot service','Modern diagnostic depot with grey flat parapet and blue trim, open lab, deactivated industrial robot on turntable being serviced, teal monitors, glazed side control room with server racks, compact communications mast. Two storeys with a double garage, upper dispatch studio and open rooftop workshop with a lifting beam and rear stair access.'))
families[-1]['plots']=[(20,12,7),(20,12,7),(24,18,14)]
module('data','Data centre',(20,20,9),'Data Centre G1|Server assembly',
       'A single TL5 centre with an isolated server commissioning and burn-in room also accepts the three server integration orders. Existing electronics assembly remains an independent host, so bringing 100 servers to build this centre never requires a second centre.',
       'South loading airlock, west dual power entry, north cooling plant, east dry service lane','spin cooling fans and alternate server activity LEDs',
       (5,'100 installed servers and 100 Compute per operating cycle, plus optional commissioning of server G2–G4','Modern 20 metre square secure computer building, pale insulated panel walls, dark graphite flat parapet, recessed loading airlock and glazed commissioning room, glimpse of orderly black server aisles, three large banks of rooftop air coolers with visible individual fans, silver insulated return pipes, separate electrical yard with switch cabinets and subtle teal status lighting.'))

from industrial_orders import SIZES, generate
module('industrial_farm','Industrial Farm',(100,50,17),'Industrial Farm',
       'Bulk harvests use the same crop grades as gardens. Each planted square metre yields 25% more per matching cycle. Corn supplies Grains and cotton supplies Fibre Crops. A crew can collect output in the yard by pickup or lorry.',
       'West water inlet 4 m north of centre at 0.35 m. Front left 20 × 6 m yard for two crane stations',
       'slew the loader arms at collection and traverse the spray boom during irrigation',
       (4,'One operator, base harvests and organic or chemical dressing','72 × 40 m cultivated. Cream ribbed pump house with yellow trim, water and fertiliser tanks, three grain bins with elevator. Sprinkler risers and surface lines.'),
       (5,'Automated harvests with advanced fertiliser options','78 × 48 m cultivated. Glazed control room, two elevated grain hoppers and a long travelling spray boom. TL5+ automation.'))
families[-1].update(growing=SIZES,independent=True)
def farm_lines(items):
    return ' + '.join(f"{t['qty']} × "+t['good'].replace('_',' ').title()+' G'+str(t.get('grade',t.get('min_grade',1)))+('+' if 'min_grade' in t else '') for t in items)
for r in generate()[1]:
    ORDERS.append({'Game ID':r['id'],'Order':r['name'],'Inputs':farm_lines(r['consumes']),'Outputs':farm_lines(r['produces']),
                   'Proposed station or process':'Industrial Farm','Temporary host':'no','Can select at':r['building_type']})
