"""Run the geometry, script and audio checks against both published archives."""
import hashlib
from copy import deepcopy
import io
import json
from pathlib import Path
import re
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'tools'))
from joint_models import SEA, ROAD, AIR
from horizon import SHIPS
from project import extract
from render import unpack


def digest(value):
    data = json.dumps(value, sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(data).hexdigest()


def corners(model,group=None):
    bones=model['minecraft:geometry'][0]['bones']
    if group:bones=[b for b in bones if b['name']==group]
    return np.array([p+(a*u+b*v)/2 for p,n,u,v,*_ in unpack({'minecraft:geometry':[{'bones':bones}]})
                     for a in (-1,1) for b in (-1,1)])

def exteriors(name,bp,rp):
    old=json.loads((HERE/'fixtures/v2.6.json').read_text())
    edition='surface' if 'Surface' in name else 'dive'
    aircraft=['sh60k','f22','p1']+AIR
    ships=['shiranami','hayate','kuroshio','asahi','tender']+SEA
    for k in ships+aircraft+ROAD:
        path=f'entities/{k}.json'
        c=bp[path]['minecraft:entity']['components']
        if k in ('c2','p1'):
            ent=bp[path]['minecraft:entity']
            assert c['minecraft:physics']['has_gravity']
            assert c['minecraft:rideable']['seat_count']==(2 if k=='p1' else 1)
            assert c['minecraft:rideable']['on_rider_exit_event']=='realship:touchdown'
            assert not any('minecraft:'+n in c for n in ('movement.hover','free_camera_controlled','vertical_movement_action','can_fly'))
            assert 'minecraft:input_ground_controlled' in c and c['minecraft:movement']['value']==0
            for state in ('flight','clean','parked'):
                assert not ent['component_groups']['realship:'+state]['minecraft:physics']['has_gravity']
            assert ent['component_groups']['realship:released']['minecraft:physics']['has_gravity']
        else:
            original=deepcopy(bp[path])
            if k in SHIPS:
                ent=original['minecraft:entity']
                desc=ent['description']
                assert desc['properties'].pop('realship:distant')==dict(type='bool',default=False,client_sync=True)
                if not desc['properties']:del desc['properties']
                if k=='asazuki':
                    seat=ent['components']['minecraft:rideable']['seats'][0]
                    assert seat['position']==[0,8.1535,0]
                    seat['position'][1]=6.5636
            assert digest(original)==old[k][edition],k
        model=f'models/entity/{k}.geo.json'
        geo=rp[model]
        generation='.joint29' if k in SHIPS else '.joint28' if k in aircraft else '.joint27'
        assert geo['minecraft:geometry'][0]['description']['identifier'].endswith(generation),k
        bones=geo['minecraft:geometry'][0]['bones']
        before=old[k]['bones']
        reworked=k in ('sh60k','mh225','v22','ch47','p1','c2')
        if not reworked:assert [a['name'] for a in bones]==[a['name'] for a in before],k
        def shape(b):
            return digest([(c['origin'],c['size'],c.get('rotation')) for c in b['cubes']])
        assert any(shape(b)!=a['shape'] for a,b in zip(before,bones)),k
        previous_bones={a['name']:a for a in before}
        if reworked:
            rotors={'rotor','rotor_main','rotor_left','rotor_right','tailrotor','front','aft','tilt_left','tilt_right','ramp'}
            assert set(previous_bones)&rotors=={b['name'] for b in bones}&rotors
        for b in bones:
            if reworked and b['name'] not in rotors:continue
            a=previous_bones[b['name']]
            if (k,b['name'])!=('osumi','ramp'):assert a['pivot']==b['pivot'],k
            if b['name'] in ('gear','rotor','rotor_main','rotor_left','rotor_right','tailrotor','front','aft','lift'):
                assert shape(b)==a['shape'],(k,b['name'])
        pts=corners(geo)
        extents=np.ptp(pts,axis=0)
        previous=old[k]['extents']
        assert np.isfinite(pts).all()
        if k in ('c2','p1'):
            target=np.array([44.4,14.2,43.9] if k=='c2' else [35.4,12.1,38])
            assert np.max(abs(extents/extents[2]-target/target[2]))<.012,(k,extents)
            assert 23<extents[2]<28 and 0<pts[:,1].max()<9
            assert 'gear' in {b['name'] for b in bones}
            assert np.min(corners(geo,'gear')[:,1])==0
        else:
            assert abs(extents[2]-previous[2]) < (.65 if k in ships or reworked else .12),(k,extents)
            assert abs(extents[0]-previous[0]) < .23,k
        if k in aircraft:
            assert abs(pts[:,1].min())<.001,k
            assert sum(len(b['cubes']) for b in bones)<1600
            if k not in ('c2','p1'):assert abs(extents[1]-previous[1]) < .11,(k,extents)
            if k not in ('sh60k','mh225','v22','ch47'):
                assert 'minecraft:movement.hover' not in c and c['minecraft:physics']['has_gravity']
                assert 'gear' in {b['name'] for b in bones}
        if k=='mh225':
            assert c['minecraft:movement']['value']==c['minecraft:flying_speed']['value']==.063
            assert len(c['minecraft:rideable']['seats'])==2
        if k=='f35b':
            assert np.max(abs(pts[:,0])) < 3.05*1.3 and pts[:,1].max()+1.39<5.118
            assert 18.2<pts[:,2].min()+22.724 and pts[:,2].max()+22.724<33.15
        if k=='osumi':
            assert corners(geo,'ramp')[:,1].max() < .36+1.3*(3.09-.36)
        if k=='asazuki':
            # Check the actual top surface and free volume above the landing slot.
            y=.36+1.3*(2.38-.36)
            assert any(abs((c['origin'][1]+c['size'][1])/16-y)<.0001 and c['size'][2]>9*16*1.3 and c['size'][0]>3.95*16*1.3 for c in bones[0]['cubes'])
            # Test overlap of each bounding box with the landing prism. A single
            # uninterrupted pad spans the prism without any corners inside it.
            assert len(pts)==24*sum(len(b['cubes']) for b in bones)
            boxes=pts.reshape(-1,24,3)
            lo,hi=boxes.min(1),boxes.max(1)
            top=hi[(lo[:,0]<1.66*1.3)&(hi[:,0]>-1.66*1.3)&(lo[:,2]<24.8*1.3)&(hi[:,2]>18.5*1.3),1]
            assert abs(top.max()-y)<.0001
            # Empty forward cone from the lookout, even with a low seated
            # eye and the view tipped 18 degrees down towards the quay.
            seat=c['minecraft:rideable']['seats'][0]['position']
            for eyes in (.85,1.2,1.62):
                eye=np.array(seat)+[0,eyes,0]
                for yaw in np.radians(np.arange(-35,36,5)):
                    for pitch in np.radians([-18,-10,0,12]):
                        slope=np.array([np.sin(yaw),np.tan(pitch),-np.cos(yaw)])
                        slope[np.abs(slope)<1e-9]=1e-9
                        a,b=(lo-eye)/slope,(hi-eye)/slope
                        enter=np.maximum(0,np.minimum(a,b).max(1))
                        # The bow itself should remain visible below the horizon.
                        reach=6 if pitch<-.25 else 24
                        assert not np.any((np.maximum(a,b).min(1)>=enter)&(enter<reach)),(eyes,yaw,pitch)
    print(name,'26 models, fixed-wing physics, airframe ratios, rotors, gear and deck clearances OK',flush=True)

def ship_boats_and_rotors(name,bp,rp):
    craft=rp['models/entity/tender.geo.json']
    assert bp['entities/tender.json']['minecraft:entity']['components']['minecraft:rideable']['seat_count']==1
    for k,group in [('shiranami','midships'),('asahi','gallery')]:
        entity=bp['entities/'+k+'.json']['minecraft:entity']['description']
        assert entity['properties']['realship:tender_out']==dict(type='bool',default=False,client_sync=True)
        path='models/entity/'+k+'.geo.json'
        detail=rp[path]['minecraft:geometry'][0]['bones']
        slot=next(b for b in detail if b['name']=='tender')
        assert np.allclose(corners(rp[path],'tender'),corners(craft)+np.array(slot['pivot'])/16,atol=.00002)
        desc=rp['entity/'+k+'.entity.json']['minecraft:client_entity']['description']
        motion=rp['animations/'+k+'.animation.json']['animations'][desc['animations']['sailing']]
        assert motion['bones']['tender']['scale']=="query.property('realship:tender_out') ? 0.0 : 1.0"
    for k,parts in [('sh60k',['rotor','tailrotor']),('mh225',['rotor_main','tailrotor']),
                    ('ch47',['front','aft']),('v22',['rotor_left','rotor_right'])]:
        client=rp['entity/'+k+'.entity.json']['minecraft:client_entity']['description']
        key,=client['animations'].values()
        anim=rp['animations/'+('sh60k' if k=='sh60k' else 'joint')+'.animation.json']['animations'][key]
        assert anim['loop']
        for part in parts:
            value,=[x for x in anim['bones'][part]['rotation'] if x]
            if 'variable.angle' in value:
                angle,=[line for line in client['scripts']['pre_animation'] if line.startswith('variable.angle =')]
                value+=angle
            assert 'query.life_time' in value and 'has_player_rider' not in value and 'variable.rpm' not in value
    print(name,'two stowed launch meshes, hide-on-deployment and eight continuously animated rotors OK',flush=True)

def verify(name):
    data=extract(name)
    bp,rp=data['BP'],data['RP']
    exteriors(name,bp,rp)
    ship_boats_and_rotors(name,bp,rp)
    defs={d['minecraft:entity']['description']['identifier'] for path,d in bp.items() if path.startswith('entities/')}
    geo={g['description']['identifier']:g for path,d in rp.items() if path.startswith('models/') for g in d['minecraft:geometry']}
    assert len(defs)==29 and len(geo)==28+len(SHIPS)
    helper=bp['entities/horizon.json']['minecraft:entity']
    assert 'minecraft:transient' in helper['components']
    assert not helper['components']['minecraft:physics']['has_collision']
    assert not any(k in helper['components'] for k in ['minecraft:rideable','minecraft:loot','minecraft:is_collidable'])
    client=rp['entity/horizon.entity.json']['minecraft:client_entity']['description']
    arrays=rp['render_controllers/horizon.render_controllers.json']['render_controllers']['controller.render.realship.horizon']['arrays']
    assert arrays['geometries']['Array.hulls']==['Geometry.'+k for k in SHIPS]
    assert arrays['textures']['Array.skins']==['Texture.'+k for k in SHIPS]
    assert b'__SHIP_IDS__' not in bp['scripts/horizon.js']
    for k in SHIPS:
        src=rp['entity/'+k+'.entity.json']['minecraft:client_entity']['description']
        assert "realship:distant" in src['render_controllers'][0]['controller.render.default']
        assert client['textures'][k]==src['textures']['default']
        far=geo[client['geometry'][k]]
        assert far['description']['visible_bounds_width']>=2*(160+26+54)
        original=geo[src['geometry']['default']]
        full={digest(c) for b in original['bones'] for c in b['cubes']}
        visible={digest(c) for c in far['bones'][0]['cubes']}
        assert visible < full and len(visible)<.85*len(full),k
    star,trail=[rp[f'particles/comet_{key}.particle.json']['particle_effect']['components'] for key in ['star','trail']]
    assert star['minecraft:particle_initial_speed']==[0,36,0]
    assert star['minecraft:particle_motion_dynamic']['linear_acceleration']==[0,0,0]
    assert trail['minecraft:emitter_shape_point']['offset']==[0,'36 * variable.emitter_age',0]
    assert trail['minecraft:emitter_lifetime_once']['active_time']==star['minecraft:particle_lifetime_expression']['max_lifetime']
    tex=rp['textures/item_texture.json']['texture_data']
    for path,d in rp.items():
        if path.endswith('.png'):Image.open(io.BytesIO(d)).verify()
        if path.startswith('entity/'):
            desc=d['minecraft:client_entity']['description']
            assert desc['identifier'] in defs
            assert desc['textures']['default']+'.png' in rp
            g=geo[desc['geometry']['default']]
            bones=[x['name'] for x in g['bones']]
            assert len(set(bones))==len(bones)
            for b in g['bones']:
                assert not b.get('parent') or b['parent'] in bones
                for c in b.get('cubes',[]):
                    assert min(c['size'])>=0
                    if desc['identifier']!='realship:deck_support':
                        assert min(c['size'])>0
                        for uv in c['uv'].values():
                            for a,delta,limit in zip(uv['uv'],uv['uv_size'],[g['description']['texture_width'],g['description']['texture_height']]):assert min(a,a+delta)>=0 and max(a,a+delta)<=limit
        if path.startswith('sounds/') and path.endswith('.ogg'):
            assert d[:4]==b'OggS' and b'vorbis' in d
    for sound in rp['sounds/sound_definitions.json']['sound_definitions'].values():
        for path in sound['sounds']:assert (path if isinstance(path,str) else path['name'])+'.ogg' in rp
    kits=0
    for path,d in bp.items():
        if path.endswith('.js'):
            assert b'__DIVE__' not in d
            subprocess.run(['node','--check','--input-type=module'],input=d,check=True)
            for ref in re.findall(rb'"\./(\w+\.js)"',d):assert 'scripts/'+ref.decode() in bp
        if path.startswith('items/'):
            item=d['minecraft:item'];com=item['components']
            icon=com['minecraft:icon']['textures']['default']
            assert tex[icon]['textures']+'.png' in rp
            for l in ['en_US','ja_JP']:assert (com['minecraft:display_name']['value']+'=').encode() in rp['texts/'+l+'.lang']
            if 'minecraft:entity_placer' in com:
                kits+=1
                assert com['minecraft:entity_placer']['entity'] in defs
        if path.startswith('entities/'):
            e=d['minecraft:entity']
            for event in e.get('events',{}).values():
                for key in ['add','remove']:
                    for key2 in event.get(key,{}).get('component_groups',[]):assert key2 in e['component_groups']
    assert kits==25
    assert bp['manifest.json']['dependencies'][0]['uuid']==rp['manifest.json']['header']['uuid']
    for key in ['BP','RP']:assert data[key]['manifest.json']['header']['version']==[2,9,6+int('Surface' not in name)]
    print(name,'25 kits, 29 entities including helpers, 9 distant hulls, vertical lights, UVs and localization OK',flush=True)


if __name__ == '__main__':
    for name in ('Joint-v2.9.7', 'Joint-Surface-v2.9.6'):
        verify(name)
    for name in ('deck','raptor','sailing','joint','engine','harbor'):
        subprocess.run(['node', HERE / f'test_{name}.mjs'],check=True)
    for name in ('joint','raptor','engine','harbor'):
        subprocess.run(['node', HERE / f'test_{name}.mjs', '--surface'],check=True)
    subprocess.run([sys.executable, HERE / 'test_engines.py'],check=True)
