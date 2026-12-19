"""Build lightweight, non-interactive hulls for the single-player distant view."""
import json
from copy import deepcopy
from math import hypot

from joint_models import SEA

SHIPS=['shiranami','asahi','hayate','kuroshio',*SEA]


def silhouette(model):
    # Keep exterior plating, windows, deck markings, superstructure, masts and
    # the larger fittings. Omit the CIC, stowed craft, tiny rails and rivets.
    cubes=[]
    for part in model['bones']:
        if part['name'].startswith('cic') or part['name']=='tender':
            continue
        for cube in part['cubes']:
            a,b,c=sorted(v/16 for v in cube['size'])
            upright=cube['size'][1]/16
            if b*c>=.24 or c>2 or (c>1.15 and a>.064) or upright>.78:
                cubes.append(cube)
    return [{'name':'horizon','pivot':[0,0,0],'cubes':cubes}]


def install(bp,rp):
    # One helper type, one material. Only one geometry and its corresponding
    # original atlas are rendered per anchor.
    obj=deepcopy(bp['entities/office.json'])
    e=obj['minecraft:entity']
    e['description']['identifier']='realship:horizon'
    e['description']['properties']={
        'realship:hull':dict(type='int',range=[0,len(SHIPS)-1],default=0,client_sync=True),
        'realship:ready':dict(type='bool',default=False,client_sync=True),
        **{'realship:d'+a:dict(type='float',range=[-224,224],default=0,client_sync=True) for a in 'xyz'}
    }
    c=e['components']
    c['minecraft:type_family']['family']=['realship_horizon','inanimate']
    c['minecraft:body_rotation_always_follows_head']={}
    c['minecraft:collision_box']={'width':0,'height':0}
    e['component_groups']['realship:temporary']['minecraft:timer']['time']=3
    bp['entities/horizon.json']=obj
    geometry,textures={},{}
    for key in SHIPS:
        ent=bp['entities/'+key+'.json']['minecraft:entity']
        ent['description'].setdefault('properties',{})['realship:distant']=dict(type='bool',default=False,client_sync=True)
        client=rp['entity/'+key+'.entity.json']['minecraft:client_entity']['description']
        model=rp['models/entity/'+key+'.geo.json']['minecraft:geometry'][0]
        desc=model['description']
        # Keep the whole hull in the culling volume at oblique headings.
        # Bounds do not alter movement, interaction or collision.
        width=desc['visible_bounds_width']
        desc.update(visible_bounds_width=round(hypot(width,20)+12,1),
                    visible_bounds_height=max(56,round(width*1.12,1)))
        desc['identifier']=client['geometry']['default']='geometry.realship.'+key+'.joint29'
        assert client['render_controllers']==['controller.render.default']
        client['render_controllers']=[{'controller.render.default':
            "!query.property('realship:distant') || query.has_player_rider || query.distance_from_camera < 30.0"}]
        # A stationary anchor is always close to the viewer. Its visible bounds
        # include the maximum offset, plus Izumo's aft overhang.
        identifier='geometry.realship.horizon.'+key
        far=dict(description=dict(desc,identifier=identifier,visible_bounds_width=496,visible_bounds_height=448,
                                  visible_bounds_offset=[0,0,0]),bones=silhouette(model))
        rp['models/entity/horizon_'+key+'.geo.json']={'format_version':'1.12.0','minecraft:geometry':[far]}
        geometry[key]=identifier
        textures[key]=client['textures']['default']

    controller='controller.render.realship.horizon'
    anim='animation.realship.horizon'
    geometry['default']=geometry[SHIPS[0]]
    textures['default']=textures[SHIPS[0]]
    client=dict(identifier='realship:horizon',materials={'default':'entity_alphatest'},textures=textures,geometry=geometry,
                animations={'place':anim},scripts={'animate':['place']},
                render_controllers=[{controller:"query.property('realship:ready')"}])
    rp['entity/horizon.entity.json']={'format_version':'1.10.0','minecraft:client_entity':{'description':client}}
    index="[query.property('realship:hull')]"
    arrays={'geometries':{'Array.hulls':['Geometry.'+key for key in SHIPS]},
            'textures':{'Array.skins':['Texture.'+key for key in SHIPS]}}
    render=dict(arrays=arrays,geometry='Array.hulls'+index,materials=[{'*':'Material.default'}],textures=['Array.skins'+index])
    rp['render_controllers/horizon.render_controllers.json']={'format_version':'1.8.0','render_controllers':{controller:render}}
    # Inverse yaw, then convert world blocks to model pixels (+Z aft).
    x,y,z=["query.property('realship:d"+a+"')" for a in 'xyz']
    co,si='math.cos(query.body_y_rotation)','math.sin(query.body_y_rotation)'
    pos=[f'16.0 * ({co} * {x} + {si} * {z})',f'16.0 * {y}',f'16.0 * ({si} * {x} - {co} * {z})']
    rp['animations/horizon.animation.json']={'format_version':'1.8.0','animations':{
        anim:dict(loop=True,bones={'horizon':{'position':pos}})}}
    src=bp['scripts/horizon.js']
    assert src.count(b'__SHIP_IDS__')==1
    bp['scripts/horizon.js']=src.replace(b'__SHIP_IDS__',json.dumps(['realship:'+k for k in SHIPS]).encode())
