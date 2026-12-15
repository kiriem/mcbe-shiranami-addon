"""Coast Guard Super Puma for the Joint pack. Local origin below the pilot."""
from math import cos, sin, radians
from model import tile, box as b, beam, bone, roundbox, strip
from airframes import band, axle, AIR_SCALE, seal
from fleet import lettering

def paint():
    tile('cgblue','#075cb2',24,24,1,6)
    tile('cgstripe','#27a6d8',24,24,1,3)
    tile('cgmark','#f3f6f3',196,28,0,0,lettering('JAPAN COAST GUARD',23,False,'#112c51'))
    tile('cgjp','#f3f6f3',122,32,0,0,lettering('海上保安庁',25,True,'#162f50'))
    tile('cgroundel','#f3f6f3',44,44,0,0,seal)
    tile('cgnumber','#f3f6f3',82,27,0,0,lettering('MH225',24,False,'#172d49'))

def model(k):
    # A curved lower nose, eyebrow glazing, chin windows and a swept windscreen.
    for z,w,h,y,l in [(-1.554,.44,.26,.81,.151),(-1.383,.83,.45,.85,.192),
                     (-1.18,1.08,.63,.885,.214),(-.968,1.23,.759,.91,.21),
                     (-.72,1.33,.85,.934,.286)]:
        band(0,y,z,w,h,l,'white')
    band(0,.835,-.123,1.41,.785,.91,'white')
    b(0,1.187,-.058,1.34,.519,.775,'glass')
    b(0,1.69,-.067,1.31,.095,.935,'white')
    b(0,1.772,.005,1.15,.101,.73,'white')
    b(0,1.151,-.818,.045,.728,.051,'tire',(-42,0,0))
    for s in (-1,1):
        b(s*.299,1.139,-.77,.536,.706,.06,'glass',(-41,-s*9,0),north='wind')
        b(s*.61,1.213,-.592,.047,.566,.458,'glass',(0,18*s,0),sides='wind')
        b(s*.679,1.153,-.148,.042,.549,.636,'tire',sides='wind')
        b(s*.66,.82,-.672,.036,.335,.329,'glass',(0,17*s,0),sides='window')
        b(s*.513,.753,-1.112,.04,.294,.217,'glass',(0,32*s,0),sides='wind')
        b(s*.387,1.696,-.266,.452,.046,.384,'glass',(-6,0,0),up='window')
        b(s*.703,.836,-.067,.033,.061,.184,'iron')
        b(s*.697,1.111,.214,.055,.589,.05,'white')
        beam((s*.567,1.144,-1.059),(s*.146,1.273,-1.059),.021,'charcoal')
    roundbox(0,.372,-1.086,.312,.191,'cloud')
    b(0,.415,-1.241,.166,.136,.055,'glass',north='fan')
    # Cabin cross section and a double waterline stripe.
    band(0,1.09,1.521,1.494,1.427,2.38,'white')
    band(0,1.176,2.941,1.381,1.215,.46,'white')
    band(0,1.237,3.386,1.133,.902,.43,'white')
    for s in (-1,1):
        x=.752*s
        b(x,.771,1.518,.03,.195,2.385,'white',sides='cgmark')
        for z in (.345,.816,1.288,2.709):
            b(x,.994,z,.019,.452,.022,'edge')
        for z in (.581,1.053,1.527,1.994,2.461):
            b(x,1.025,z,.052,.397,.373,'iron')
            b(s*.785,1.056,z,.018,.336,.309,'glass',sides='window')
        b(s*.695,1.462,1.98,.102,.039,1.897,'light')
        b(s*.794,.998,1.406,.049,.034,.158,'iron')
        for z,w,l in ((-.135,.653,.897),(1.52,.671,2.38),(2.94,.608,.46),(3.385,.512,.431)):
            b(s*w,.581+(z>2.8)*.179+(z>3.2)*.148,z,.113,.117,l,'cgblue')
            b(s*w,.711+(z>2.8)*.179+(z>3.2)*.148,z,.109,.042,l,'cgstripe')
        b(s*.706,.616,-.053,.021,.193,.734,'white',sides='cgnumber')
        # Side sponsons, landing lights, steps and main landing gear.
        band(s*.793,.526,2.327,.414,.383,1.236,'cloud')
        band(s*.779,.56,1.608,.351,.274,.202,'white')
        b(s*1.005,.495,2.291,.025,.089,1.133,'cgblue')
        b(s*.879,.621,1.687,.13,.097,.092,'green' if s<0 else 'ruby')
        b(s*.865,.223,2.31,.087,.212,.101,'iron')
        axle(s*.902,2.31,.324,.148)
        b(s*.846,.353,.801,.121,.047,1.246,'iron')
        for z in (.272,1.337):b(s*.7,.374,z,.334,.044,.055,'edge')
        # Twin engine cowlings and exhausts.
        band(s*.377,1.886,1.61,.576,.56,1.888,'cloud')
        band(s*.369,1.88,.501,.533,.411,.374,'white')
        b(s*.369,1.768,.302,.406,.243,.042,'charcoal',north='vent')
        b(s*.643,1.795,1.918,.065,.221,.562,'iron',sides='vent')
        band(s*.396,1.909,2.62,.414,.352,.424,'edge')
        b(s*.396,1.787,2.854,.276,.252,.038,'tire',south='fan')
    # Rescue winch with a cable guide and a small stowed hook.
    b(.771,1.583,1.777,.448,.074,.13,'iron')
    band(.979,1.656,1.76,.255,.249,.367,'white')
    b(.981,1.282,1.76,.031,.281,.033,'iron')
    b(.981,1.202,1.76,.069,.098,.088,'gold')
    b(.981,1.196,1.8,.052,.037,.128,'iron')
    b(0,.112,-.692,.09,.428,.098,'light')
    for s in (-1,1):axle(s*.081,-.691,.26,.097)
    # Taper the tail boom and paint the rising blue cheatline on both sides.
    for i in range(10):
        z=3.696+i*.19
        band(0,1.336+.026*i,z,.76-.048*i,.637-.042*i,.19,'white')
    for s in (-1,1):
        strip((s*.391,3.603),(s*.149,5.5),1.254,.077,.037,'cgblue')
        b(s*.562,1.18,3.37,.039,.183,.441,'white',sides='cgroundel')
        b(s*.652,1.488,2.846,.045,.188,.809,'white',sides='cgjp')
    z0=1.15
    radius=8.1*AIR_SCALE
    tail=.856
    zt=z0+19.5*AIR_SCALE-radius-tail
    yt=4.97*AIR_SCALE-tail
    b(0,1.106,5.781,.245,1.488,.593,'white',(-34,0,0))
    b(0,2.324,6.162,.258,.237,.652,'cgblue',(-8,0,0))
    b(0,2.53,6.31,.112,.081,.103,'ruby')
    b(0,1.438,5.547,1.893,.068,.422,'white')
    for s in (-1,1):b(s*.903,1.433,5.547,.1,.083,.427,'cgblue')
    b(0,yt-.064,zt,.538,.128,.141,'iron')
    b(0,1.469,5.981,.198,.419,.491,'white')
    roundbox(0,2.007,z0,.614,.225,'white')
    roundbox(0,2.204,z0,.255,.112,'edge')
    roundbox(0,2.261,z0,.101,.247,'iron')
    for s in (-1,1):
        beam((s*.23,2.15,z0),(s*.071,2.419,z0),.036,'light')
    # Separate pivots keep both rotor discs centred through bank and pitch.
    y=2.474
    bone('rotor_main',(0,y,z0),'base')
    roundbox(0,y-.05,z0,.366,.114,'edge')
    roundbox(0,y+.057,z0,.263,.064,'white')
    for i in range(5):
        angle=36+72*i
        for a,c,w,h,mat in [(.106,.36,.092,.077,'iron'),(.36,.54,.103,.05,'light'),
                            (.54,radius-.226,.148,.03,'charcoal'),
                            (radius-.226,radius-.151,.15,.034,'white'),
                            (radius-.151,radius-.001,.145,.032,'gold')]:
            r=(a+c)/2
            b(sin(radians(angle))*r,y-h/2,z0+cos(radians(angle))*r,w,h,c-a,mat,(0,angle,0))
    bone('tailrotor',(-.257,yt,zt),'base')
    for i in range(4):
        angle=18+90*i
        for a,c,color in ((.04,.598,'charcoal'),(.598,.718,'ruby'),(.718,.798,'white'),(.798,tail-.002,'ruby')):
            r=(a+c)/2
            b(-.257,yt+r*cos(radians(angle))-(c-a)/2,zt-r*sin(radians(angle)),.036,c-a,.093,color,(angle,0,0))
    b(-.283,yt-.072,zt,.082,.144,.144,'light')
