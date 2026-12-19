"""Build combined Bedrock packs from source templates and Joint scripts."""
import io,json,hashlib
from copy import deepcopy
import motors, aviation
from PIL import Image,ImageDraw
from project import (ROOT, SCRIPTS, DIST, CACHE, VERSIONS, archive, release_path,
                     templates, surface_variant)
import joint_models as j
import cic,hull_scale,air_scale,tender,horizon
from joint_models import m,a,NAMES,SEA,AIR,ROAD,SPECS,b,bone
from joint_gallery import gallery
def js(d):return json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
def png(im):
    buf=io.BytesIO();im.save(buf,format='PNG');return buf.getvalue()
def add(d,k,val):d.setdefault(k,{}).update(val)
def prop(d,k):
    add(d['description'],'properties',{'realship:'+k:dict(type='bool',default=False,client_sync=True)})
def parking(e):
    groups=e.setdefault('component_groups',{})
    events=e.setdefault('events',{})
    jet='realship:ground' in groups
    for ev in events.values():
        if jet:ev['remove']['component_groups'].append('realship:parked')
    for on in (True,False):
        group='realship:'+('parked' if on else 'released')
        orig=e['components']['minecraft:physics']
        groups[group]={'minecraft:physics':dict(orig,has_gravity=False) if on else orig,'minecraft:variant':{'value':0}}
        events['realship:'+('park' if on else 'release')]={'remove':{'component_groups':['realship:'+x for x in (['ground','flight','clean'] if jet else [])+(['released'] if on else ['parked'])]},'add':{'component_groups':[group]}}
    if jet:
        for ev in ['lift','touchdown','gear_up','gear_down']:
            events['realship:'+ev]['remove']['component_groups'].append('realship:released')

def entity(bp,k):
    jet=k in ('f15j','f35b','blue','c2')
    src='f22' if jet else 'sh60k' if k in AIR else 'shiranami'
    v=deepcopy(bp['entities/'+src+'.json'])
    e=v['minecraft:entity']
    e['description']['identifier']='realship:'+k
    c=e['components']; ride=c['minecraft:rideable']
    y,r,w,h=SPECS[k]
    seat={'osumi':-2.04,'lcac':-2.401}.get(k,0)
    ride.update(seat_count=1,seats=[dict(position=[seat,y,0],min_rider_count=0,max_rider_count=1,third_person_camera_radius=r)])
    if k=='mh225':
        ride.update(seat_count=2,seats=[dict(position=[s*.315,y,0],min_rider_count=i*2,max_rider_count=2,third_person_camera_radius=r) for i,s in enumerate((-1,1))])
    c['minecraft:collision_box']=dict(width=w,height=h)
    c['minecraft:loot']['table']='loot_tables/entities/'+k+'.json'
    if k in SEA:
        if k in ['lcac','shirase']:c['minecraft:movement']['value']=.185
    if k in ROAD:
        c['minecraft:type_family']['family']=['realship_ground','inanimate']
        ride['interact_text']='action.interact.realship_drive'
        c['minecraft:movement']['value']=.146 if k=='tug' else .235
        c['minecraft:body_rotation_always_follows_head']={}
        if k!='amphib':
            for key in ['navigation.walk','behavior.rise_to_liquid_level','underwater_movement']:c.pop('minecraft:'+key)
        if k=='truck':c['minecraft:inventory']={'container_type':'chest','inventory_size':27,'private':False}
    if k in ['v22','ch47']:
        speed={'v22':.069,'ch47':.049}[k]
        for key in ('movement','flying_speed'):c['minecraft:'+key]['value']=speed
    if k in ('c2','ch47','osumi','lcac','v22'):prop(e,'open')
    if k=='blue':prop(e,'formation')
    bp['entities/'+k+'.json']=v
    for sub in ['items','loot_tables/entities']:
        bp[sub+'/'+k+'.json']=json.loads(js(bp[sub+'/f22.json']).replace(b'f22',k.encode()))
    if k in SEA:
        item=bp['items/'+k+'.json']['minecraft:item']['components']
        item['minecraft:liquid_clipped']=True
        if k not in ['lcac','shirase']:
            for flag in ['use_on','dispense_on']:
                item['minecraft:entity_placer'][flag]=['minecraft:water','minecraft:flowing_water']

def patrol_controls(bp,rp):
    # Use the fixed-wing event groups, keeping the two seats, kit and hitbox.
    p1=bp['entities/p1.json']['minecraft:entity']
    proto=bp['entities/f22.json']['minecraft:entity']
    old=p1['components']
    p1['components']=deepcopy(proto['components'])
    for key in ('collision_box','health','loot','rideable'):
        p1['components']['minecraft:'+key]=old['minecraft:'+key]
    p1['components']['minecraft:rideable']['on_rider_exit_event']='realship:touchdown'
    for key in ('component_groups','events'):
        p1[key]=deepcopy(proto[key])
    scripts=rp['entity/p1.entity.json']['minecraft:client_entity']['description']['scripts']
    scripts['pre_animation']=[line.replace('variable.airborne && query.ground_speed > 2.0','query.variant == 2')
                              for line in scripts['pre_animation']]

def office(bp,rp,tex):
    m.bones=[];bone('base',parent=None)
    b(0,-.13,0,5.62,.13,7.28,'tar',up='floor')
    b(0,3.03,0,5.62,.179,7.28,'slate',down='iron')
    for s in (-1,1):
        b(0,0,s*3.57,5.6,3.03,.145,'hull',north='door' if s>0 else 'vent')
        b(s*2.711,0,0,.188,3.04,7.156,'mist',sides='vent')
        b(s*2.383,0,0,.711,.927,6.55,'slate',up='panel22')
        b(s*1.701,2.931,0,.179,.104,6.38,'light')
        for i in range(5):
            b(s*2.472,1.064,i*1.23-2.551,.258,.924,1.122,'iron',(0,0,-s*11),sides='gauge')
            b(s*2.533,2.162,i*1.23-2.551,.175,.378,1.16,'rear',sides='grille')
        b(s*1.27,1.214,-3.372,1.884,1.278,.175,'tire',south='gauge')
        b(s*1.214,0,-3.121,2.102,1.094,.566,'slate',up='gauge')
    for s in (-1,1):
        for j2 in range(5):
            z=-2.52+j2*1.23
            b(s*2.217,.941,z,.326,.054,1.049,'charcoal',up='gauge')
            for j3 in range(4):b(s*2.034,.977,z-.329+j3*.21,.088,.052,.112,['ruby','green','lemon','light'][j3])
        b(s*1.43,0,-1.64,.16,.579,.157,'iron')
        b(s*1.43,.528,-1.64,.538,.136,.528,'ocean')
        b(s*1.43,.61,-1.389,.552,.59,.132,'ocean',(-12,0,0))
        b(s*1.43,.984,-3.126,1.987,.213,.596,'rear',(16,0,0),up='gauge')
    geo=a.finish('office',12)
    rp['models/entity/office.geo.json']=geo
    obj=deepcopy(bp['entities/deck_support.json'])
    e=obj['minecraft:entity'];e['description']['identifier']='realship:office'
    c=e['components']
    for key in ['minecraft:is_collidable','minecraft:spell_effects']:c.pop(key)
    c['minecraft:physics']['has_collision']=False
    c['minecraft:collision_box']={'width':.01,'height':.01}
    bp['entities/office.json']=obj
    rp['entity/office.entity.json']=client('office',tex)
def client(k,tex):
    desc=dict(identifier='realship:'+k,materials={'default':'entity_alphatest'},textures={'default':tex},geometry={'default':'geometry.realship.'+k},render_controllers=['controller.render.default'])
    return {'format_version':'1.10.0','minecraft:client_entity':{'description':desc}}
def ease(scripts,var,condition,rate):
    scripts['initialize'].append('variable.'+var+' = 0.0;')
    scripts['pre_animation'].append(f'variable.{var} = math.clamp(variable.{var} + (({condition}) ? 1.0 : -1.0) * query.delta_time * {rate}, 0.0, 1.0);')
def animation(rp,k,tex,geo,anims):
    entry=client(k,tex)
    d=entry['minecraft:client_entity']['description']
    if k in ROAD:
        d['geometry']['default']=geo['minecraft:geometry'][0]['description']['identifier']='geometry.realship.'+k+'.joint27'
    names={x['name'] for x in geo['minecraft:geometry'][0]['bones']}
    key='animation.realship.joint.'+k
    d['animations']={'motion':key}
    scripts=d['scripts']={'animate':['motion'],'initialize':[],'pre_animation':[]}
    motions={'base':{'scale':'(query.has_player_rider && query.distance_from_camera < '+str(SPECS[k][0]+2.7)+') ? 0.0 : 1.0'}}
    if k in SEA:
        motions['base']={'rotation':[0,0,'query.is_in_water * math.clamp(query.ground_speed - 0.2,0.0,1.0) * math.sin(query.life_time * 60.0) * 0.32']}
    def turn(name,axis,value):
        row=[0,0,0];row[axis]=value;motions.setdefault(name,{})['rotation']=row
    if k in AIR:
        scripts['initialize']+=['variable.bank = 0.0;','variable.pitch = 0.0;']
        for name,src,limit in [('pitch','-query.vertical_speed * 1.15',10),('bank','-query.yaw_speed * 0.19',21)]:
            scripts['pre_animation'].append(f'variable.{name} = math.lerp(variable.{name}, (query.has_player_rider && !query.is_on_ground) ? math.clamp({src}, -{limit}.0, {limit}.0) : 0.0, math.min(1.0, query.delta_time * 4.0));')
        motions['base']['rotation']=['variable.pitch',0,'variable.bank']
    if 'gear' in names:
        ease(scripts,'up','query.variant == 2',1.4)
        motions['gear']={'scale':'1.0 - variable.up','position':[0,'variable.up * 5.0',0]}
    if 'ramp' in names:
        ease(scripts,'door',"query.property('realship:open')",.84)
        turn('ramp',0,'variable.door * -'+('48.0' if k=='c2' else '92.0' if k=='osumi' else '121.0' if k in SEA else '103.0'))
    if k=='blue':
        for name in ('wing0','wing2'):motions[name]={'scale':"query.property('realship:formation') ? 1.0 : 0.0"}
    if k=='mh225':turn('tailrotor',0,'math.mod(query.life_time * 1350.0,360.0)')
    if k=='v22':
        ease(scripts,'forward','query.has_player_rider && !query.is_on_ground && query.ground_speed > 6.0',.55)
        for n in ['left','right']:turn('tilt_'+n,0,'variable.forward * 88.0')
    for i,name in enumerate(sorted(n for n in names if n in ('front','aft') or n.startswith(('rotor_','fan_')))):
        spin=f'math.mod(query.life_time * {860*(-1)**i}.0,360.0)'
        if k=='lcac':spin='query.has_player_rider ? '+spin+' : 0.0'
        turn(name,2 if k=='lcac' else 1,spin)
    for field in ('initialize','pre_animation'):
        if not scripts[field]:del scripts[field]
    anims[key]=dict(loop=True,bones=motions)
    rp['entity/'+k+'.entity.json']=entry
    rp['models/entity/'+k+'.geo.json']=geo

def izumo(bp,rp):
    prop(bp['entities/asahi.json']['minecraft:entity'],'lowered')
    g=rp['models/entity/asahi.geo.json']['minecraft:geometry'][0]
    g['bones']=[n for n in g['bones'] if n['name'] not in ('helicopter','rotor','parked')]
    bones={n['name']:n['cubes'] for n in g['bones']}
    for c in bones['ship']:
        if c['size'][1]==61.6 and c['origin'][1]==2.72 and c['origin'][2]<30*16 and sum([c['origin'][2],c['size'][2]])>9*16:c['size'][1]=.52*16
    slab=bones['flightdeck'].pop(3)
    assert slab['origin'][2]==14*16
    cx=3.45
    orig=m.bones;m.bones=[]
    bone('hangar')
    b(cx,1.062,19.75,6.55,.035,11.5,'izfloor')
    for z,l in [(11.55,4.9),(27.75,4.5)]:
        b(cx,.72,z,6.75,.42,l,'steel',up='izfloor')
    for s in (-1,1):
        x=cx+4.223*s
        b(x,4.02,19.75,1.894,.42,11.5,'steel',up='izfloor')
        b(cx+s*3.363,1.14,19.61,.15,2.88,20.78,'hull',sides='plating')
        for n in range(10):
            z=10.251+2.034*n
            b(cx+s*3.214,1.14,z,.178,2.82,.204,'steel')
            b(cx+s*3.177,1.157,z,.224,.441,.235,'gold')
            b(cx+s*3.274,1.196,z+.856,.075,1.897,.895,'steel',sides='door' if n%3==0 else 'vent')
            b(cx+s*3.114,3.794,z,.195,.136,1.886,'white')
        b(cx,1.14,19.51+s*10.22,6.538,2.879,.133,'hull',north='vent',south='vent')
    bone('lift')
    # Crop the painted slab rather than stretching deck markings across the lift.
    frac=6.55*16/slab['size'][0]
    for f in ('up','down','north','south'):
        face=slab['uv'][f];face['uv'][0]+=face['uv_size'][0]*(1-frac)/2;face['uv_size'][0]*=frac
    slab['origin'][0]=(cx-3.275)*16;slab['size'][0]=6.55*16
    m.group['cubes'].append(slab)
    for s in (-1,1):
        b(cx,4.44,19.75+s*5.575,6.49,.021,.23,'gold',up='izliftline')
    g['bones']+=m.bones;m.bones=orig
    d=rp['entity/asahi.entity.json']['minecraft:client_entity']['description']
    g['description']['identifier']=d['geometry']['default']='geometry.realship.asahi.joint2'
    scripts=d['scripts'];scripts.update(initialize=[],pre_animation=[])
    ease(scripts,'down',"query.property('realship:lowered')",.5)
    bones=rp['animations/asahi.animation.json']['animations']['animation.realship.asahi']['bones']
    bones.pop('rotor');bones['lift']={'position':[0,'-52.8 * variable.down',0]}

def effects(rp):
    for key,col,size,life,vel in [
        ('spray',[.69,.9,1],.63,.72,.64),('trail',[.94,.99,1],.51,1.92,.12),
        ('crimson',[1,.125,.185],.65,2.15,.08),('azure',[.046,.407,.99],.65,2.15,.08),
        ('white',[1,1,1],.65,2.15,.08),('exhaust',[1,.438,.093],.39,.185,0),
        ('port',[1,.046,.065],.213,.365,0),('starboard',[.015,1,.462],.213,.365,0),('lamp',[1,.951,.71],.251,.365,0)]:
        entry=deepcopy(rp['particles/comet_star.particle.json'])
        d=entry['particle_effect'];d['description']['identifier']='realship:'+key
        c=d['components']
        c['minecraft:particle_initial_speed']=[0,vel,0]
        c['minecraft:particle_motion_dynamic']={'linear_acceleration':[0,-.85 if key=='spray' else 0,0]}
        c['minecraft:particle_lifetime_expression']['max_lifetime']=life
        c['minecraft:particle_appearance_billboard']['size']=[size,size]
        c['minecraft:particle_appearance_tinting']['color']=col+['1.0 - variable.particle_age / variable.particle_lifetime']
        if life>.5:d['description']['basic_render_parameters']['material']='particles_blend'
        rp['particles/joint_'+key+'.particle.json']=entry
    motors.install(rp)

def kit(bp,rp,k,labels,ingredients):
    special=k not in NAMES
    if special:
        item=deepcopy(bp['items/horn.json'])
        d=item['minecraft:item'];d['description']['identifier']='realship:'+k
        c=d['components'];c.pop('minecraft:cooldown')
        c['minecraft:interact_button']='action.interact.realship_'+k
        c['minecraft:custom_components']=['realship:'+k]
        c['minecraft:display_name']['value']='item.realship:'+k+'.name'
        c['minecraft:icon']['textures']['default']='realship_'+k
        bp['items/'+k+'.json']=item
        im=Image.new('RGBA',(64,64));dr=ImageDraw.Draw(im)
        dr.rounded_rectangle((7,2,56,61),6,'#132532','#94afbb',3)
        dr.rectangle((13,10,50,47),'#143f50' if k=='terminal' else '#405065')
        if k=='terminal':
            for y in [15,25,35]:dr.rectangle((17,y,45,y+4),'#79eed6')
        else:
            for y in (13,22,31,40):dr.rectangle((30,y,33,y+5),'white')
            for x in (16,45):dr.rectangle((x,13,x+2,44),'#f6bd4c')
        dr.rectangle((26,52,37,54),'#f9ba45')
    else:
        im=Image.open(CACHE/(k+'.png')).convert('RGBA')
        if k in SEA:
            from render import render
            im=render(j.model(k),m.atlas,400,330,(-1,.57,-1.57),sea=False,waterline=-5)
        im=im.crop(im.getbbox())
        im.thumbnail((64,64),Image.Resampling.LANCZOS)
        thumb=Image.new('RGBA',(64,64));thumb.paste(im,((64-im.width)//2,(64-im.height)//2));im=thumb
    rp['textures/items/'+k+'.png']=png(im)
    rp['textures/item_texture.json']['texture_data']['realship_'+k]={'textures':'textures/items/'+k}
    itemid='realship:'+k+('' if special else '_kit')
    for lang,label in zip(['ja_JP','en_US'],labels):
        path='texts/'+lang+'.lang'
        msg=('action.interact.realship_'+k+'='+label if special else 'entity.realship:'+k+'.name='+label)
        rp[path]+=('\n'+msg+'\nitem.'+itemid+'.name='+label+('' if special else '（設置用）' if lang=='ja_JP' else ' kit')+'\n').encode()
    recipe=deepcopy(bp['recipes/horn.json']);r=recipe['minecraft:recipe_shapeless']
    r['description']['identifier']=itemid;r['result']['item']=itemid
    r['ingredients']=[dict(item='minecraft:'+i) for i in ingredients];r['unlock']=r['ingredients'][:1]
    bp['recipes/'+k+'.json']=recipe

def combine(dive):
    packs=templates('Shiranami')
    if not dive:
        surface_variant(packs['BP'])
    air=templates('Aviation')
    ver=list(VERSIONS[dive])
    v='.'.join(map(str,ver))
    for t,d in packs.items():
        for path,data in air[t].items():
            if path.endswith('.lang'):d[path]+=b'\n'+data
            elif path=='textures/item_texture.json':d[path]['texture_data'].update(data['texture_data'])
            elif path not in d:d[path]=data
            else:assert path in ['manifest.json','pack_icon.png','texts/languages.json'],path
        manifest=d['manifest.json']
        for obj in [manifest['header']]+manifest['modules']+manifest.get('dependencies',[]):
            if 'uuid' in obj:obj['version']=ver
        manifest['header'].update(name='しらなみ統合版 '+t+' '+('潜航' if dive else '水上')+' v'+v,description='SHIRANAMI  /  JOINT   •   陸 海 空  25 種',min_engine_version=[1,21,130 if dive else 110])
    bp,rp=packs['BP'],packs['RP']
    bp['manifest.json']['dependencies'].append(dict(module_name='@minecraft/server-ui',version='1.3.0'))
    for language,text in [('ja_JP','運転する'),('en_US','Drive')]:rp['texts/'+language+'.lang']+=('\naction.interact.realship_drive='+text+'\n').encode()
    patrol_controls(bp,rp)
    izumo(bp,rp)
    j.refit.legacy(rp)
    cic.cut(rp)
    aircraft,skin=aviation.build()
    data=png(skin)
    air_tex='textures/entity/realship/air28_'+hashlib.sha256(data).hexdigest()[:12]
    rp[air_tex+'.png']=data
    for k in ('sh60k','p1'):
        rp['models/entity/'+k+'.geo.json']=aircraft[k]
        rp['entity/'+k+'.entity.json']['minecraft:client_entity']['description']['textures']['default']=air_tex
    for k in ('sh60k','p1','f22'):
        image=Image.open(CACHE/(k+'.png')).convert('RGBA')
        image=image.crop(image.getbbox())
        image.thumbnail((64,64),Image.Resampling.LANCZOS)
        icon=Image.new('RGBA',(64,64))
        icon.paste(image,((64-image.width)//2,(64-image.height)//2))
        rp['textures/items/realship_'+k+'.png']=png(icon)
    with a.fresh_atlas():
        j.paint()
        texture=png(m.atlas)
        tex='textures/entity/realship/joint_'+hashlib.sha256(texture).hexdigest()[:12]
        rp[tex+'.png']=texture
        anims={}
        office(bp,rp,tex)
        dyes='gray light_gray black orange cyan light_blue white purple green blue lime brown yellow red pink magenta'.split()
        recipes=[[dye+'_dye'] for dye in dyes]+[['white_dye','blue_dye'],['feather','blue_dye']]
        assert len(recipes)==len(NAMES)
        for k,extra in zip(NAMES,recipes):
            entity(bp,k)
            if k in aircraft:
                animation(rp,k,air_tex,aircraft[k],anims)
            else:
                animation(rp,k,tex,j.model(k),anims)
            kit(bp,rp,k,NAMES[k],['iron_block','compass',*extra])
        rp['animations/joint.animation.json']={'format_version':'1.8.0','animations':anims}
    for k in AIR+ROAD+['p1','sh60k','f22']:parking(bp['entities/'+k+'.json']['minecraft:entity'])
    kit(bp,rp,'terminal',('運用端末','Operations'),['compass','copper_ingot'])
    kit(bp,rp,'airport',('基地設営','Build base'),['compass','brick'])
    effects(rp)
    for f in sorted(SCRIPTS.glob('*.js')):
        bp['scripts/'+f.name]=f.read_bytes().replace(b'__DIVE__',str(dive).lower().encode()).replace(b'__VERSION__',v.encode())
    hull_scale.enlarge(bp,rp)
    air_scale.enlarge(bp,rp)
    tender.install(bp,rp)
    horizon.install(bp,rp)
    DIST.mkdir(exist_ok=True)
    target=release_path(dive)
    target.write_bytes(archive({'Joint_'+t+'.mcpack':archive({k:js(val) if k.endswith('.json') else val for k,val in d.items()}) for t,d in packs.items()}))
    print(target.name,target.stat().st_size)
if __name__=='__main__':
    sources=list((ROOT/'tools').glob('*.py'))
    def stale(k):
        icon=CACHE/(k+'.png')
        return not icon.exists() or any(p.stat().st_mtime>icon.stat().st_mtime for p in sources)
    if any(map(stale,[*NAMES,'p1','sh60k','f22'])):
        gallery(refresh=True)
    for dive in (False,True):
        combine(dive)
