"""Small fittings for legacy craft and Joint airframes and vehicles."""
from math import cos, sin, pi
import model as m
from model import box as b, beam, strip, roundbox
from airframes import band,edge_line

def legacy(k,g):
    if k=='hayate':
        # Connect the bars of the PL into an S. Work in
        # the pre-PL93 coordinates, then apply the same conversion as fleet.py.
        from fleet import PL_FACTORS
        from scale import resize
        original=m.group
        m.group={'cubes':[],'pivot':[0,0,0]}
        hull=next(u for u in g['bones'] if u['name']=='ship')
        bars=[c for c in hull['cubes'] if c['uv'].get('up',{}).get('uv')==m.tiles['stripe'][:2]
              and c['size'][1]>16 and c.get('rotation',[0])[0]<-20]
        assert len(bars)==6
        for c in bars:hull['cubes'].remove(c)
        for s in (-1,1):
            for j in range(3):
                b(s*1.784,.603,.836+.411*j,.059,1.439,.331,'blue',(-21,0,0))
            for z,y in ((1.205,1.417),(1.689,.779)):
                b(s*1.784,y,z,.057,.448,.243,'blue',(-21,0,0))
            for z in (7.01,9.36):
                beam((s*.381,2.951,z),(s*.818,3.726,z),.059,'light')
                b(s*1.194,3.825,z,.154,.158,.187,'shadow')
                b(s*1.197,3.211,z,.077,.182,.098,'gold')
            for z in (4.72,5.364):roundbox(s*.698,5.474,z,.381,.167,'black')
            for j in range(4):
                beam((s*.381,4.878+j*.835,2.468-.091*j),(s*.381,5.713+j*.835,1.992),.034,'light')
            beam((s*.72,4.812,3.906),(s*.72,7.803,2.063),.019,'rope')
            for z in (11.997,13.452,14.896,16.34):
                b(s*1.772,1.921,z,.347,.048,1.313,'white',up='vent')
                b(s*1.904,1.953,z,.043,.058,1.344,'light')
            for j in range(3):
                b(s*(.478+j*.231),4.953,-1.564,.038,.816+j*.185,.042,'steel')
            b(s*.872,4.954,-1.211,.241,.202,.212,'ice')
            b(s*.872,5.156,-1.211,.282,.206,.299,'white',north='glass2')
        resize([m.group],PL_FACTORS,.36)
        original['cubes'].extend(m.group['cubes'])
        m.group=original
        return
    for s in (-1,1):
        if k=='shiranami':
            # Catwalk brackets, louvers, outboard canister straps and ladders.
            for z in (5.65*1.12,10.28*1.12):
                b(s*1.54,3.644,z,.091,.714,1.446,'steel',(0,0,-s*11.6),sides='vent')
                for dz in (-.926,.922):
                    beam((s*1.236,4.323,z+dz),(s*1.55,4.781,z+dz),.064,'light')
                for dx in (-.147,.147):b(s*1.58,3.48,z+dx,.042,1.276,.038,'light')
                for j in range(6):b(s*1.59,3.577+j*.203,z,.041,.038,.303,'light')
            for z in (4.66,5.23,10.61,11.18,11.75):
                z*=1.12
                for j in (-1,1):b(s*2.17,2.541,z+j*.126,.784,.399,.038,'shadow')
            for j in range(7):
                x=s*(2.704-j*.016)
                z=19.986+j*1.194
                b(x,2.182,z,.406,.062,1.116,'steel',up='vent')
                b(x+s*.183,2.23,z,.058,.061,1.152,'light')
            for z in (13.277,16.597):
                b(s*1.973,3.751,z,.171,.361,.432,'steel',sides='vent')
            beam((s*1.482,6.871,1.22),(s*1.482,4.794,6.28),.018,'rope')
        elif k=='asahi':
            for z in (4.859,9.608):
                for j in range(4):b(s*1.023,6.834+.316*j,z,.119,.063,2.23,'light')
            for z in (-2.048,-.916,.198,1.312,11.614,12.971):
                y=7.67 if z<2 else 7.323
                beam((s*1.142,y-.493,z),(s*1.438,y,z),.077,'steel')
            for z in (3.321,7.46,11.316):
                for j in range(3):
                    b(s*1.412,6.622,z+.393*j,.571,.311,.314,'ivory')
                    b(s*1.419,6.617,z+.393*j,.117,.334,.33,'shadow')
            for j in range(5):
                z=-1.883+.785*j
                b(s*1.472,8.723,z,.031,.646+.193*(j%3),.033,'shadow')
            for z in (-10.73,-4.01,27.714,36.393):
                x=3.45+s*5.119
                b(x,3.188,z,.514,.11,1.961,'steel',up='vent')
                b(x+s*.25,3.292,z,.029,.447,1.941,'',sides='rail3')
                for dz in (-.764,.764):
                    beam((x-s*.281,2.679,z+dz),(x+s*.213,3.188,z+dz),.08,'light')
        elif k=='kuroshio':
            # Narrow coaming around the sail and inset dark drainage slots.
            strip((s*.506,-2.311),(s*.732,-.821),1.71,.209,.144,'graphite')
            strip((s*.742,.351),(s*.281,2.783),1.716,.187,.158,'graphite')
            for j in range(17):
                z=-6.347+.821*j
                b(s*1.21,1.226,z,.06,.094,.442,'black',(0,0,-s*43))
            for z in (-4.247,4.248,5.916):
                b(s*.273,1.864,z,.304,.029,.431,'slate',up='hatch')
            for z in (-1.117,.373):b(s*.601,4.21,z,.091,.131,.071,'black')
            for i in range(3):
                b(s*.603,2.931,-.461+.229*i,.079,.088,.128,'shadow')
            strip((s*.616,-.496),(s*2.221,-.249),2.823,.062,.061,'slate')
        elif k=='p1':
            for x,z in ((2.599,3.309),(5.587,4.488)):
                for dz in (-.302,.284):
                    b(x*s,1.324,z+dz,.461,.082,.071,'rear')
            for x,z in ((3.18,7.442),(5.278,7.621),(7.433,7.856)):
                band(x*s,1.607,z,.201,.216,1.314,'belly')
                beam((x*s,1.573,z+.594),(x*s,1.648,z+1.014),.092,'haze')
            edge_line(s*4.284,7.197,s*9.204,7.674,1.85,.016,.033,'edge')
            b(s*1.237,1.89,2.305,.079,.827,.474,'skin',sides='door')
            for z in (2.215,2.387):b(s*1.202,1.617,z,.18,.045,.069,'light')
        elif k=='sh60k':
            for z in (.468,1.335):
                b(s*.721,1.495,z,.105,.041,.072,'light')
            b(s*.563,1.693,1.503,.112,.127,.771,'edge',sides='vent')
            b(s*.534,1.763,1.606,.177,.054,.647,'cloud')
            beam((s*.818,.716,.373),(s*.818,.427,.833),.044,'light')
            beam((s*.431,1.685,2.367),(s*.431,1.511,3.207),.029,'edge')
            b(s*.321,1.316,3.011,.076,.121,.101,'cloud')
            for j in (0,1):b(s*.699,.763,1.067+j*.569,.062,.042,.17,'iron')
            if s==1:
                b(.751,1.504,1.313,.364,.062,.085,'edge')
                band(.899,1.551,1.308,.214,.174,.302,'cloud')
                b(.905,1.268,1.316,.039,.195,.039,'iron')
                b(.906,1.219,1.331,.062,.081,.092,'gold')
        else:
            for j in range(5):
                b(s*.777,1.363,1.348+j*.475,.521,.016,.032,'fog')
            edge_line(s*1.202,3.22,s*2.369,3.991,1.23,.018,.041,'lead')
            for z in (4.572,5.071,5.57):
                b(s*.543,1.445-(z-4.572)*.097,z,.374,.022,.054,'mist',(-6,0,0))
            b(s*.379,1.426,.167,.041,.076,.232,'mist')
            beam((s*.279,2.006,-.161),(s*.279,2.053,.448),.03,'rim')
            b(s*.996,.776,6.241,.102,.25,.662,'lead',sides='panel22')

def ring(x,y,z,r,width,depth,mat,n=16):
    for i in range(n):
        angle=i*2*pi/n
        b(x+r*sin(angle),y+r*cos(angle)-width/2,z,2*r*sin(pi/n)*1.025,width,depth,mat,(0,0,i*360/n))

def aircraft(k):
    for s in (-1,1):
        if k=='mh225':
            # Door guides, float seams and a curved trailing edge on the sponsons.
            b(s*.75,.764,1.968,.05,.026,1.492,'cgblue')
            for z in (1.311,2.677):
                b(s*.783,.764,z,.035,.682,.029,'light')
                b(s*.79,1.293,z,.045,.071,.061,'edge')
            for j in range(4):
                band(s*(.779-j*.027),.546+j*.026,3.017+j*.157,.366-j*.065,.293-j*.046,.158,'cloud')
            for j in range(3):
                b(s*.568,2.044,1.593+j*.199,.135,.05,.064,'edge')
            beam((s*.334,1.585,3.645),(s*.334,1.727,3.09),.039,'white')
            b(s*.356,1.582,3.432,.121,.055,.318,'white')
            for z in (.715,1.226):b(s*.853,.381,z,.137,.067,.036,'light')
            strip((s*.308,-1.429),(s*.536,-1.088),.836,.068,.034,'cgblue')
            b(s*.204,.804,-1.559,.131,.114,.108,'rear',north='light')
        elif k=='ch47':
            # Large tanks, cabin step, panel breaks and the raised aft pylon.
            for j in range(9):
                f=(j+.5)/9
                r=sin(pi*f)**.46
                band(s*1.01,.947,1.242+5.273*f,.568*r,.936*r,5.273/9,'leaf' if j in (1,4,5,8) else 'olive')
            for z in (2.149,3.598,5.102):
                band(s*1.011,.947,z,.578,.894,.063,'forest')
            b(s*1.073,1.97,3.832,.068,.159,4.99,'forest')
            for z in (1.201,2.921,4.741,5.983):b(s*1.109,1.982,z,.084,.138,.293,'leaf')
            b(s*.851,2.432,5.191,.401,.199,1.337,'forest',sides='motor')
            ring(s*.834,2.641,6.326,.287,.055,.146,'iron',12)
            b(s*.833,2.416,6.366,.451,.443,.073,'tire',south='fan')
            beam((s*.568,2.492,4.481),(s*.568,3.052,5.567),.11,'olive')
            b(s*.617,2.058,-.583,.18,.041,.415,'forest')
            b(s*1.019,.522,.898,.239,.071,.728,'iron')
            for z in (.593,1.203):b(s*.992,.561,z,.047,.221,.061,'iron')
        elif k=='v22':
            b(s*1.134,1.303,4.779,.104,.279,1.532,'rear',sides='vent')
            for j in range(5):
                band(s*(.902-.138*j),1.907+.059*j,6.776+.163*j,.306,.477,.198,'mist')
            b(s*2.431,2.024,7.643,.203,1.265,.071,'rear',(13,0,0))
            b(s*2.424,3.427,7.387,.186,.092,.71,'iron',up='ruby' if s>0 else 'green')
            edge_line(s*1.122,2.602,s*4.72,2.844,2.545,.025,.18,'rear')
            for x in (1.549,2.393,3.517,4.081):b(s*x,2.346,3.131,.061,.229,.822,'rear')
            # Follow the animated nacelle, not the fuselage, through conversion.
            m.group=next(a for a in m.bones if a['name']==('tilt_left' if s<0 else 'tilt_right'))
            x=s*4.93
            for j in range(4):
                roundbox(x,3.602+j*.145,3.025,.908-.097*j,.145,'rear')
                roundbox(x,1.324+j*.129,3.025,.709+.054*j,.129,'iron' if j<2 else 'rear')
            b(x+s*.424,1.997,3.035,.068,.517,.639,'slate',sides='vent')
            b(x,2.896,2.537,.672,.429,.136,'iron',north='grille')
            m.group=m.bones[0]
        elif k=='c2':
            x=s*4.326
            ring(x,2.079,2.319,.778,.084,.211,'light')
            ring(x,2.079,2.319,.68,.111,.188,'iron')
            b(x,1.463,2.264,1.228,1.223,.047,'charcoal',north='fan')
            b(x,1.993,2.226,.176,.173,.096,'light')
            for j in range(4):band(x,2.079,4.909+j*.132,1.109-j*.143,1.109-j*.143,.137,'iron',south='tire')
            for z in (2.945,4.302):b(x+s*.787,1.752,z,.042,.687,.08,'rear')
            b(s*1.675,1.662,8.822,.138,1.635,.882,'skin',sides='door')
            for j in range(6):
                b(s*1.851,1.205,4.279+j*.757,.282,.093,.668,'rear')
            for x,z in ((2.846,6.95),(5.759,7.465),(8.158,7.875)):
                band(s*x,3.716,z,.257,.347,1.243,'belly')
                band(s*x,3.716,z+.781,.184,.222,.426,'rear')
            edge_line(s*1.911,6.213,s*10.861,7.938,3.928,.022,.059,'rear')
            b(s*.129,7.463,15.104,.063,.142,1.241,'iron')
        else:
            jet(k,s)
    if k=='ch47':
        b(0,2.507,2.766,.461,.178,4.845,'olive')
        b(0,2.679,2.83,.236,.068,4.242,'leaf')
        for z in (.646,1.754,3.287,4.624):b(0,2.743,z,.26,.033,.057,'forest')
    if k=='mh225':
        b(0,1.663,3.588,.053,.372,.123,'white',(19,0,0))
        roundbox(0,1.854,.029,.132,.114,'ruby')

def jet(k,s):
    if k=='blue':
        # Sweep the blue underside into the tip and frame both cockpit sections.
        edge_line(s*.799,1.566,s*2.713,2.663,1.017,.036,.201,'blue')
        edge_line(s*1.014,3.428,s*2.644,3.261,1.026,.018,.103,'blue')
        edge_line(s*.812,2.064,s*1.927,2.842,1.023,.037,.111,'blue')
        strip((s*.339,-.968),(s*.516,-.19),.832,.131,.069,'blue')
        strip((s*.516,-.19),(s*.564,.766),.829,.146,.081,'blue')
        b(s*.371,1.286,.413,.044,.339,.056,'pearl')
        b(s*.078,1.779,4.623,.029,.111,1.394,'pearl')
        ring(s*.312,.831,5.998,.212,.062,.152,'iron',12)
    elif k=='f15j':
        b(s*.886,.967,.977,.586,.548,.229,'rear',(-21,0,0),north='grille')
        b(s*.886,1.482,.871,.673,.073,.616,'skin',(9,0,0))
        strip((s*1.112,.863),(s*1.317,2.284),.951,.545,.109,'rear')
        edge_line(s*1.147,1.966,s*3.363,4.521,1.41,.023,.078,'rear')
        for j in range(9):
            f=(j+.5)/9
            band(s*.478,1.274,4.121+f*3.826,.781,.531+.23*sin(pi*f),3.826/9,'skin' if j<7 else 'rear')
        ring(s*.478,1.091,8.521,.309,.071,.173,'iron')
        for j in range(3):
            b(s*.862,1.538+j*.34,7.891,.076,.286,.064,'slate')
        b(s*.817,2.836,7.559,.141,.09,.944,'slate')
        b(s*1.09,1.218,1.633,.101,.235,.594,'slate',sides='flag_skin')
    else:
        edge_line(s*.912,1.446,s*2.85,3.692,1.238,.022,.086,'fog')
        edge_line(s*1.393,4.414,s*2.745,4.032,1.238,.023,.04,'lead')
        for j in range(3):
            edge_line(s*(1.251+.417*j),3.562+.149*j,s*(1.584+.417*j),3.984+.111*j,1.236,.022,.052,'fog')
        strip((s*.711,.107),(s*1.134,1.176),.957,.164,.081,'mist')
        b(s*1.065,.911,1.144,.16,.248,.584,'ash',(0,-s*18,0),sides='panel22')
        for j in range(5):b(s*.436,1.591,1.233+j*.143,.059,.079,.083,'mist')
        b(s*1.469,2.657,5.595,.132,.067,.905,'mist')
        if s==1:ring(0,.949,6.752,.406,.081,.162,'rim')

def road(k):
    for s in (-1,1):
        if k=='amphib':
            for z in (.804,1.924,2.817):
                b(s*1.166,1.884,z,.149,.172,.066,'iron')
            b(s*1.22,2.034,1.792,.053,.057,2.223,'light')
            b(s*.623,1.324,-1.734,.188,.107,.207,'iron')
            beam((s*.618,1.409,-1.739),(s*.618,1.486,-2.274),.069,'iron')
            b(s*.783,1.504,-1.047,.559,.049,.058,'tire',(0,0,s*12))
            ring(s*.741,1.226,3.372,.23,.044,.083,'forest',12)
            continue
        big=k in ('truck','tanker')
        x=s*(1.094 if big else .913 if k=='tug' else .999)
        z=-1.412 if big else -1.556 if k=='tug' else -2.126
        b(x*.823,.397,z-.12,.101,.103,.248,'iron')
        b(x*.819,.374,z-.196,.165,.068,.096,'light')
        if k!='tug':
            y=1.06 if big else .91 if k=='medic' else .82
            b(x,y-.171,.624,.047,.446,.043,'forest')
            for j in range(2):b(x,y-.109+j*.256,-.589,.072,.064,.12,'leaf')
            b(x,y-.21,.076,.282,.064,.762,'iron',up='grille')
            beam((x,-.004+y,-.617),(x+s*.208,.529+y,-.617),.031,'iron')
            b(x*.714,y+.928,z+.046 if big else -.942,.142,.074,.134,'orange')
        if k=='hmv':
            for j in range(4):
                b(x*.962,1.126,.899+j*.378,.044,.187,.049,'forest')
            b(x*.955,1.349,1.488,.083,.066,1.335,'forest')
            b(s*.743,1.839,1.423,.419,.083,1.542,'leaf',(0,0,s*9))
            b(s*.41,1.352,2.192,.581,.427,.063,'leaf',south='window')
            b(s*.659,.747,2.191,.119,.208,.138,'forest')
        elif k=='truck':
            for j in range(3):
                dz=1.576+j*.958
                b(x*.951,2.081,dz,.052,.328,.687,'forest',sides='window')
                b(x*.965,2.414,dz,.079,.068,.802,'leaf')
                for t in (-1,1):beam((x,1.621,dz+t*.288),(x,1.873,dz),.03,'sand')
            for i in range(3):b(s*.743,1.242+i*.125,4.89,.093,.04,.07,'leaf')
            b(s*.882,1.697,4.123,.059,.807,.065,'forest')
            b(s*.889,.313,4.584,.47,.428,.067,'rubber')
        elif k=='tanker':
            # Hose loop on each rear flank and small lockable service boxes.
            for i in range(14):
                a=2*pi*i/14
                b(s*1.054,2.114+.337*cos(a),3.579+.337*sin(a),.083,.067,.162,'tire',(-360*i/14,0,0))
            b(x,2.424,3.626,.083,.103,.24,'light')
            b(x,.607,2.074,.129,.372,.53,'forest',sides='motor')
            for j in range(3):b(x,.652+j*.099,1.274,.101,.042,.741,'iron')
            b(s*.661,2.881,2.784,.073,.049,3.241,'light')
        elif k=='medic':
            b(s*.474,1.894,3.14,.627,.298,.069,'leaf',south='window')
            b(s*.875,2.276,3.084,.194,.097,.117,'ruby')
            b(x,.744,2.791,.127,.314,.281,'iron',sides='grille')
            b(s*.774,2.421,1.919,.061,.104,1.951,'leaf')
            b(s*.68,2.057,-.242,.092,.099,.309,'white')
        else:
            b(s*.856,.771,1.283,.164,.31,.611,'lemon',sides='motor')
            b(s*.678,.688,-.937,.283,.178,.135,'lemon',north='light')
            b(s*.729,1.301,1.281,.105,.365,.132,'iron')
            b(s*.644,2.087,1.018,.237,.162,.131,'iron',north='light')
            b(s*.654,.239,1.844,.286,.361,.083,'rubber')
            b(s*.226,.585,1.934,.232,.114,.362,'lemon')
    if k=='amphib':
        b(0,1.36,-1.795,1.457,.103,.267,'leaf',up='motor')
        b(0,1.424,-2.227,1.354,.082,.094,'iron')
    if k=='tug':
        b(0,.528,2.049,.11,.262,.111,'iron',up='light')
        b(0,2.215,1.182,.953,.084,.231,'iron')
        b(0,2.292,1.182,.665,.099,.186,'orange')
