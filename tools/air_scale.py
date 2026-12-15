"""Joint 2.4. Scale aircraft around the tire contact plane, including attachments."""
import json
import re
from joint_models import AIR
from scale import resize

AIRCRAFT=['sh60k','p1','f22']+AIR
ROTORS=("sh60k","ch47","v22","mh225")
SIZES={k:1.35 if k in ROTORS else 1.15 for k in AIRCRAFT}
ROTOR_SPEED=1.5

def view_range(expr,scaled):
    return re.sub(r'(query\.distance_from_camera < )([0-9.]+)',
                  lambda m:m[1]+str(scaled(float(m[2]))),expr)

def enlarge(bp,rp):
    animations={key:value for path,file in rp.items() if path.startswith('animations/')
                for key,value in file['animations'].items()}
    for k,size in SIZES.items():
        def scaled(n):return round(n*size,5)
        geo=rp[f'models/entity/{k}.geo.json']['minecraft:geometry'][0]
        client=rp[f'entity/{k}.entity.json']['minecraft:client_entity']['description']
        resize(geo['bones'],(size,)*3)
        desc=geo['description']
        desc['identifier']=client['geometry']['default']=f'geometry.realship.{k}.joint28'
        for field in ('visible_bounds_width','visible_bounds_height'):
            desc[field]=scaled(desc[field])
        desc['visible_bounds_offset']=list(map(scaled,desc['visible_bounds_offset']))

        # Original Aviation models hide the cockpit via clear_view. Joint models
        # switch visibility on the base bone. Both use camera distance in blocks.
        scripts=client['scripts']
        if k=='sh60k':
            # The original pack ramps rpm down when unoccupied. Keep both
            # rotors in phase at the normal flight rate, even while parked.
            scripts['initialize']=[v for v in scripts['initialize'] if not v.startswith(('variable.rpm =','variable.angle ='))]
            scripts['pre_animation']=[v for v in scripts['pre_animation'] if not v.startswith(('variable.rpm =','variable.angle ='))]
            scripts['pre_animation'].append('variable.angle = math.mod(query.life_time * 537.0, 360.0);')
        if 'pre_animation' in scripts:
            scripts['pre_animation']=[view_range(expr,scaled) for expr in scripts['pre_animation']]
        for key in client['animations'].values():
            bones=animations[key]['bones']
            if 'scale' in bones.get('base',{}):
                bones['base']['scale']=view_range(bones['base']['scale'],scaled)
            if 'gear' in bones:
                travel=bones['gear']['position']
                travel[1]=f'({travel[1]}) * {size}'

        components=bp[f'entities/{k}.json']['minecraft:entity']['components']
        box=components['minecraft:collision_box']
        for field in ('width','height'):
            box[field]=scaled(box[field])
        for seat in components['minecraft:rideable']['seats']:
            seat['position']=list(map(scaled,seat['position']))
            seat['third_person_camera_radius']=scaled(seat['third_person_camera_radius'])
        if k in ROTORS:
            for field in ('minecraft:movement','minecraft:flying_speed'):
                speed=components[field]
                speed['value']=round(speed['value']*ROTOR_SPEED,6)

    token='const aircraftScale = {};'
    src=bp['scripts/deck.js'].decode()
    assert src.count(token)==1
    ratios={'realship:'+k:size for k,size in SIZES.items()}
    bp['scripts/deck.js']=src.replace(token,'const aircraftScale = '+json.dumps(ratios)+';').encode()
