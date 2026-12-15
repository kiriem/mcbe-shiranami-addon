"""Resize the nine parent ships about their common waterline."""
import json
from scale import resize
from joint_models import SEA

RATIO=1.3
def enlarge(bp,rp):
    ratios={}
    for k in ['shiranami','asahi','hayate','kuroshio']+SEA:
        sx=sy=sz=RATIO
        ratios['realship:'+k]=[sx,sy,sz]
        d=rp['entity/'+k+'.entity.json']['minecraft:client_entity']['description']
        g=rp['models/entity/'+k+'.geo.json']['minecraft:geometry'][0]
        def y(t):return round((t-.36)*sy+.36,5)
        # Preserve physical headroom and seat size of the room, translate it
        # inside the enlarged void. Place its origin at the new world datum.
        room=[p for p in g['bones'] if p['name'].startswith('cic')]
        resize([p for p in g['bones'] if p not in room],(sx,sy,sz),.36)
        for part in room:
            for element in [part,*part['cubes']]:
                for field in ('origin','pivot'):
                    if field not in element:continue
                    pos=element[field]
                    pos[1]=round(pos[1]+16*(y(1.2)-1.2),4)
                    pos[2]=round(pos[2]+16*(sz-1)*16.21,4)
        # Origin of a non-rotating parent remains the entity anchor.
        for p in g['bones']:
            if 'parent' not in p:p['pivot']=[0,0,0]
        if k=='shiranami':
            # The long tails overhang the smaller apron. Shift the flagstaff
            # alongside the rail and leave the middle of the transom clear.
            parts={b['name']:b for b in g['bones']}
            flag=parts['ensign']
            for item in [flag,*flag['cubes'],*parts['hangar']['cubes'][83:85]]:
                for field in ('origin','pivot'):
                    if field in item:item[field][0]+=2.53*16
            for c in parts['ship']['cubes']:
                if c['origin'][2]/16>26*sz and c['size'][2]/16>4 and c.get('rotation',[0,0])[1]==90:
                    c['size'][1]=.04*16
        desc=g['description']
        desc['identifier']=d['geometry']['default']='geometry.realship.'+k+'.joint27'
        desc.update(visible_bounds_width=round(desc["visible_bounds_width"]*sx+4,1),visible_bounds_height=round(38*sy,1),visible_bounds_offset=[0,round(4*sy,2),0])
        e=bp['entities/'+k+'.json']['minecraft:entity']['components']
        for seat in e['minecraft:rideable']['seats']:
            x,h,z=seat['position']
            if k=='shirase':h=7.192
            if k=='lcac':h=2.926
            if k=='mogami':h=6.082
            seat['position']=[round(x*sx,4),y(h),round(z*sz,4)]
            seat['third_person_camera_radius']=round(seat['third_person_camera_radius']*RATIO,1)
        # Bedrock collisions are axis aligned. Keep the central boarding
        # volume compact so a long hull can turn in coastal water.
        box=e['minecraft:collision_box']
        box['height']=min(12,y(box['height']))
        box['width']=min(10,round(box['width']*sx,2))
        if k=='asahi':
            motion=rp['animations/asahi.animation.json']['animations']['animation.realship.asahi']['bones']
            motion['lift']['position'][1]=f'{round(-3.3*16*sy,5)} * variable.down'
    name='scripts/deck.js'
    src=bp[name].decode()
    assert 'const hullScale = {};' in src
    bp[name]=src.replace('const hullScale = {};','const hullScale = '+json.dumps(ratios)+';').encode()
    # Keep legacy decorative light effects in the same ship-local positions.
    path='scripts/lights.js'
    src=bp[path].decode()
    src=src.replace('const [ahead,above,side]=decks.get(ship.typeId);',
        f'const [ahead,above,side]=decks.get(ship.typeId).map((v,i)=>i===1 ? .36+(v-.36)*{RATIO} : v*{RATIO});')
    bp[path]=src.encode()
    return ratios
