"""A launch shared by both ship models and the independent rideable entity."""
from copy import deepcopy
from math import sin,cos,pi
import model as m
from hull_scale import RATIO
from scale import resize
from model import box as b, beam, strip, roundbox

def craft():
    saved=m.bones,m.group
    m.bones=[]
    m.bone('ship',parent=None)
    # The helm is over the origin. A low console keeps the sight line clear.
    sections=[(-2.41,.076),(-2.16,.339),(-1.69,.587),(-1.27,.677),(1.41,.677),(1.72,.559)]
    for i,((z,w),(end,u)) in enumerate(zip(sections,sections[1:])):
        n=4 if i!=3 else 1
        for j in range(n):
            width=w+(u-w)*(j+.5)/n
            length=(end-z)/n
            center=z+(j+.5)*length
            b(0,.061,center,width*1.19,.177,length,'black')
            b(0,.238,center,width*1.55,.246,length,'shadow',up='deck')
        for s in (-1,1):
            def edge(scale,y,h,t,color):
                strip((s*w*scale,z),(s*u*scale,end),y,h,t,color)
            edge(.78,.265,.285,.134,'dark')
            edge(.95,.446,.265,.195,'black')
            edge(1,.533,.079,.175,'orange')
            edge(.964,.71,.036,.132,'shadow')
            if i in (2,3):
                edge(.89,.731,.027,.028,'light')
    for s in (-1,1):
        for z in (-1.35,-.48,.46,1.32):
            b(s*.639,.445,z,.266,.287,.071,'dark')
            b(s*.642,.73,z,.142,.035,.104,'light')
        b(s*.355,.482,1.17,.306,.132,.611,'steel',up='orange')
        b(s*.459,.477,.751,.056,.917,.056,'light')
        beam((s*.459,1.382,.751),(s*.459,.661,1.254),.046,'steel')
        b(s*.463,1.42,.751,.112,.074,.105,'ruby' if s>0 else 'green')
        b(s*.294,.837,-.501,.035,.352,.038,'light',(-13,0,0))
        b(s*.466,.738,-1.419,.039,.143,.042,'steel')
        strip((s*.466,-1.419),(s*.282,-1.979),.858,.033,.037,'light')
    b(0,.482,-1.566,.774,.148,.595,'steel',up='hatch')
    roundbox(0,.546,-2.115,.14,.113,'light')
    b(0,.484,-.478,.61,.391,.381,'light',up='black')
    b(0,.874,-.497,.552,.267,.044,'black',(-13,0,0),north='glass3',south='glass3')
    b(0,.48,.108,.372,.183,.387,'dark',up='orange')
    b(0,.553,.296,.382,.316,.093,'black')
    b(0,1.385,.751,.979,.055,.085,'steel')
    b(0,1.437,.752,.036,.189,.036,'dark')
    roundbox(0,1.622,.751,.082,.071,'white')
    b(0,.27,1.639,1.018,.379,.125,'dark')
    b(0,.002,1.871,.237,.659,.238,'black')
    b(0,.568,1.853,.432,.384,.521,'dark',up='black',south='vent')
    b(0,.74,1.855,.443,.063,.532,'orange')
    # Looped grab lines, console wheel and the folding stern boarding ladder.
    for s in (-1,1):
        x=s*.784
        for z in (-1.343,-.47,.456):
            for a in (0,1):
                beam((x,.659,z+.89*a),(x,.531,z+.445),.026,'rope')
            b(x,.607,z,.066,.091,.109,'light')
        b(s*.474,.425,1.769,.042,.272,.047,'steel')
        b(s*.286,.795,-.334,.041,.121,.143,'black')
    for j in range(8):
        b(.119*sin(j*pi/4),.787+.119*cos(j*pi/4),-.226,.101,.028,.032,'black',(0,0,45*j))
    b(0,.773,-.24,.197,.037,.081,'steel')
    for x in (-.556,-.307):b(x,.208,1.789,.042,.437,.042,'steel')
    for y in (.242,.399,.556):b(-.43,y,1.789,.26,.032,.046,'light')
    geo=m.geometry()
    m.bones,m.group=saved
    geo['minecraft:geometry'][0]['description'].update(identifier='geometry.realship.tender.joint27',
        visible_bounds_width=8,visible_bounds_height=6,visible_bounds_offset=[0,1,0])
    return geo

def install(bp,rp):
    geo=craft()
    ratio=RATIO/1.5
    resize(geo['minecraft:geometry'][0]['bones'],(ratio,)*3,.36)
    geo['minecraft:geometry'][0]['bones'][0]['pivot']=[0,0,0]
    rp['models/entity/tender.geo.json']=geo
    obj=deepcopy(bp['entities/hayate.json'])
    e=obj['minecraft:entity']
    e['description']['identifier']='realship:tender'
    c=e['components']
    del c['minecraft:loot']
    c['minecraft:collision_box']=dict(width=1.12,height=.69)
    c['minecraft:rideable'].update(seat_count=1,seats=[dict(position=[0,.62,0],
        min_rider_count=0,max_rider_count=1,third_person_camera_radius=7)])
    bp['entities/tender.json']=obj
    client=rp['entity/asahi.entity.json']['minecraft:client_entity']['description']
    rp['entity/tender.entity.json']={'format_version':'1.10.0','minecraft:client_entity':{'description':dict(
        identifier='realship:tender',materials={'default':'entity_alphatest'},textures=client['textures'],
        geometry={'default':'geometry.realship.tender.joint27'},render_controllers=['controller.render.default'])}}
    for lang,name in [('ja_JP','搭載艇'),('en_US','Ship’s tender')]:
        rp['texts/'+lang+'.lang']+=('\nentity.realship:tender.name='+name+'\n').encode()

    # Replace only one decorative launch on each hull. These offsets refer to
    # the already scaled models. Both atlases share the original marine tiles.
    for k,section,first,center,anchor in [('shiranami','midships',77,12.919,(3.51,3.825,12.92)),
                                          ('asahi','gallery',246,12.21,(12.84,2.18,12.21))]:
        g=rp['models/entity/'+k+'.geo.json']['minecraft:geometry'][0]
        cubes=next(b['cubes'] for b in g['bones'] if b['name']==section)
        old=cubes[first]
        assert abs((old['origin'][2]+old['size'][2]/2)/16-center*ratio)<.01
        assert old['origin'][0]>0 and old['size'][2]>64*ratio
        del cubes[first:first+3]
        if k=='shiranami':
            # Move the diagonal cradle arms behind the inflatable collar.
            for j in [74,76]:
                cube=cubes[j]
                cube['origin'][0]=2.684*16*ratio
                cube.pop('pivot');cube.pop('rotation')
        else:
            # The inboard rail and lifering would cut through the deployed bay.
            del cubes[first:first+2]
        anchor=tuple(v*ratio for v in anchor)
        part=deepcopy(geo['minecraft:geometry'][0]['bones'][0])
        part.update(name='tender',parent='ship',pivot=m.vec(anchor))
        for cube in part['cubes']:
            for field in ('origin','pivot'):
                if field in cube:cube[field]=[round(a+b,4) for a,b in zip(cube[field],part['pivot'])]
        g['bones'].append(part)
        desc=rp['entity/'+k+'.entity.json']['minecraft:client_entity']['description']
        ent=bp['entities/'+k+'.json']['minecraft:entity']['description']
        ent.setdefault('properties',{})['realship:tender_out']=dict(type='bool',default=False,client_sync=True)
        anim=rp['animations/'+k+'.animation.json']['animations'][desc['animations']['sailing']]
        anim['bones']['tender']={'scale':"query.property('realship:tender_out') ? 0.0 : 1.0"}
