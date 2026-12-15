"""2.1 silhouette, deck fittings, coachwork and airframe finishes, in block units."""
from math import sin,cos,pi,atan2,degrees,hypot
import model as m
from model import box as b,beam,strip,bone,tile
from airframes import band
from fleet import lettering

def paint():
    def plating(d,w,h):
        for x in (0,48,96):d.line((x,1,x,h-1),fill='#758694')
        for y in (5,h-6):
            d.line((0,y,w-1,y),fill='#95a5b0')
            for x in range(4,w,8):d.rectangle((x,y,x+1,y+1),fill='#667582')
    tile('plate21','#8497a6',144,56,1,12,plating)
    def shutter(d,w,h):
        d.rectangle((2,2,w-3,h-3),fill='#667789',outline='#34475b',width=5)
        for y in range(9,h-8,7):d.line((9,y,w-10,y),fill='#495b68',width=2)
        for x in range(9,w-16,14):d.rectangle((x,h-16,x+6,h-11),fill='#f2be5a')
    tile('rollup','#bcc8ce',120,90,1,7,shutter)
    def hazard(d,w,h):
        for x in range(-14,w,23):d.line((x,0,x+15,h-1),fill='#edb134',width=9)
    tile('hazard','#222c31',115,16,1,0,hazard)
    def walkway(d,w,h):
        for i in range(6,w,9):
            for j in range(4,h,9):d.rectangle((i,j,i+1,j+1),fill='#304156')
        for x in (3,w-5):d.line((x,0,x,h-1),fill='#eee9d8',width=2)
        for j in range(0,h,22):d.line((w//2,j,w//2,j+12),fill='#ffc767',width=2)
    tile('lane','#50606e',100,202,2,4,walkway)
    def motor(d,w,h):
        d.rectangle((1,1,w-2,h-2),outline='#202a27',width=2)
        for x in (8,w-9):
            for y in (7,h-7):d.ellipse((x-2,y-2,x+2,y+2),fill='#939c87')
        for y in range(11,h-8,5):d.line((14,y,w-15,y),fill='#2a3531',width=2)
    tile('motor','#57644e',72,44,2,8,motor)
    def cover(d,w,h):
        for y in range(0,h,10):d.line((0,y,w-1,y),fill='#647052')
        for x in range(4,w,13):
            d.line((x,h-14,x+4,h-4,x+8,h-14),fill='#323d37',width=2)
        d.line((0,5,w,5),fill='#a0a782')
    tile('canvas','#737d60',90,64,1,19,cover)
    def paintline(d,w,h):
        d.line((5,h-4,w-6,h-4),fill='#586977',width=2)
        for x in range(3,w,12):d.line((x,4,x+5,4),fill='#5d6d7a')
    tile('jetline','#98a9b7',96,24,1,2,paintline)
    for k,label,col,ink in [('shore','しらせ','#f06b29','#ffffff'),('airlift','航空自衛隊','#bccbd5','#253749'),('rescuetag','RESCUE','#e4d271','#1e262b'),('bluebar','Blue Impulse','#145eb3','#ffffff'),('stencil','06  271','#273530','#e6e7db'),('cargotag','CARGO','#394b45','#fffadf')]:
        tile(k,col,178 if len(label)>6 else 128,37,1,0,lettering(label,26,any(ord(c)>128 for c in label),ink))
    def wheel(d,w,h):
        d.ellipse((2,2,61,61),fill='#343e3d',outline='#161c20',width=4)
        d.ellipse((7,7,56,56),fill='#667154',outline='#a2ac8d',width=2)
        for i in range(8):
            x,y=32+16*cos(i*pi/4),32+16*sin(i*pi/4)
            d.ellipse((x-2,y-2,x+2,y+2),fill='#20252a')
        d.ellipse((23,23,40,40),fill='#3a4238',outline='#949e86')
    tile('hub','#171e20',64,64,1,0,wheel)
    def porthole(d,w,h):
        d.ellipse((1,1,w-2,h-2),fill='#101d2a',outline='#95a299',width=2)
        d.ellipse((5,5,w-6,h-6),fill='#234765')
        d.polygon([(8,21),(11,11),(23,8)],fill='#6794a9')
    tile('roundport','#53604b',32,32,1,4,porthole)

def rail(p,q,h,spacing=1.05):
    n=max(1,round(hypot(p[0]-q[0],p[1]-q[1])/spacing))
    for dy in (.226,.433):strip(p,q,h+dy,.041,.034,'light')
    for i in range(n):
        b(p[0]+(q[0]-p[0])*i/n,h,p[1]+(q[1]-p[1])*i/n,.049,.456,.049,'rear')

def chine(k,nodes,h):
    ice=k=='shirase'
    steel='rescue' if ice else 'rear'
    knuckle=1.142 if k=='mogami' else .574
    # A broad continuous upper strake, meeting the angled bottom at a hard chine.
    for idx,((z0,r),(z1,t)) in enumerate(zip(nodes,nodes[1:])):
        n=max(2,round(abs(t-r)*9))
        for j in range(n):
            u=(j+.5)/n
            w=r+(t-r)*u;z=z0+(z1-z0)*u;l=(z1-z0)/n
            b(0,h-.113,z,2*w,.113,l,steel,up='tar')
            if idx:
                b(0,.398,z,1.73*w,h-.511,l,steel)
                b(0,-1.074,z,max(.12,2*w-.768),1.477,l,'rust')
            else:
                start=z0+(1.121 if ice else 2.324)
                b(0,-1.064,start+u*(z1-start),max(.144,2*w-.581),.099,(z1-start)/n,'rust')
        for s in (-1,1):
            # Only the stem has a strongly raked leading edge.
            def span(y):
                spread=.075 if k=='mogami' else -.09
                if y<knuckle:spread-=(knuckle-y)*.148
                else:spread*=(h-y)/(h-knuckle)
                return (s*(max(.063,r+spread)),z0+max(0,(h-y)/(h+1.08))*(1.121 if ice else 2.324)*(not idx)),(s*(t+spread),z1)
            sections=[(-1.08,.22,'rust'),(.22,.407,'tire'),(.407,knuckle,steel),(knuckle,h,steel)]
            for lo,hi,col in sections:
                steps=max(1,round((hi-lo)*8)) if idx==0 else 1
                for j in range(steps):
                    dy=(hi-lo)/steps; y=lo+dy*(j+.5)
                    flare=degrees(atan2(span(hi)[1][0]-span(lo)[1][0],hi-lo))
                    strip(*span(y),y-dy*.5-.019,dy+.033,.127,col,flare=flare)
            p=(s*r,z0);q=(s*t,z1)
            strip(p,q,h-.099,.108,.146,steel,up='rear')
            rail(p,q,h,1.27)
            if idx==1:
                y=h-.905
                a,d=span(y)
                u=.327 if ice else .363
                length=1.072 if k=='mogami' else 2.561
                def pos(f):return (a[0]+s*.087+(d[0]-a[0])*f,z0+(z1-z0)*f)
                flare=degrees(atan2(span(h)[1][0]-span(knuckle)[1][0],h-knuckle))
                strip(pos(u-length/(z1-z0)/2),pos(u+length/(z1-z0)/2),y-.382,.764,.032,steel,flare=flare,sides=k)
            if idx==0 and s==1:
                for lo,hi,tone in [(-1.08,.378,'rust'),(.378,h,steel)]:
                    u=span(lo)[0][1];v=span(hi)[0][1]
                    b(0,(lo+hi-hypot(hi-lo,v-u))/2,(u+v)/2,2*r+.027,hypot(hi-lo,v-u),.122,tone,(degrees(atan2(u-v,hi-lo)),0,0))
    z,w=nodes[-1]
    b(0,.32,z-.117,w*1.966,h-.356,.228,steel)
    b(0,-1.07,z-.121,w*1.8,1.392,.225,'rust')
    if k=='mogami':
        b(0,.781,z+.047,w*1.201,h-.954,.096,'iron',south='rollup')
        b(0,.613,z+.199,w*1.66,.189,.464,'iron')
    for s in (-1,1):
        for z0 in (nodes[1][0]+.86,z-.933):
            x=s*(nodes[1][1] if z0<0 else w)*.676
            b(x,h,z0,.513,.065,.766,'iron')
            for dz in (-.192,.192):
                b(x,h+.05,z0+dz,.16,.21,.16,'rear')
                b(x,h+.243,z0+dz,.223,.047,.223,'light')
        for j in range(6):
            b(s*w*.943,h+.01,z-.312-j*.753,.121,.1,.196,'gold' if j%2 else 'white')
    b(0,h,nodes[0][0]+.87,.054,1.378,.054,'iron')
    b(-w*.88,h,z-.186,.066,1.786,.066,'iron')
    b(-w*.88,h+1.121,z+.287,.035,.574,.966,'white',sides='flag_skin')

def bridge(x,y,z,w,l,color,n=9):
    b(x,y,z,w,.46,l,color)
    b(x,y+.46,z,w+.084,.575,l+.097,'charcoal')
    b(x,y+1.035,z,w+.283,.109,l+.33,color,up='tar')
    for sign in (-1,1):
        for i in range(n):
            b(x+w*((i+.5)/n-.5),y+.495,z+sign*(l/2+.067),w/n-.047,.505,.097,'wind',(-sign*9,0,0))
        for i in range(5):
            b(x+sign*(w/2+.06),y+.495,z+l*((i+.5)/5-.5),.093,.505,l/5-.055,'wind',(0,0,sign*8))
        b(x+sign*(w/2+.133),y+.776,z-.732,.12,.123,.235,'ruby' if sign>0 else 'green')
        b(x+sign*(w/2+.114),y-.08,z,.513,.124,l+.736,'rear')
        rail((x+sign*(w/2+.353),z-l/2-.31),(x+sign*(w/2+.353),z+l/2+.31),y+.044,.67)
        b(x+sign*w*.387,y+1.144,z-.603,.068,1.062,.067,'iron')
        band(x+sign*w*.273,y+1.489,z+.534,.541,.706,.532,'white')

def launch(x,y,z,s,color):
    for j in range(7):
        f=(j+.5)/7
        b(x,y+.057*j,z,.635+sin(pi*f)*.353,.057,2.15+sin(pi*f)*.74,color)
    b(x,y+.4,z,.696,.202,1.19,'light',sides='wind')
    b(x,y+.602,z,.739,.082,1.211,color)
    for t in (-1,1):
        b(x,y-.174,z+t*.895,1.07,.185,.135,'iron')
        beam((x-.619*s,y-.121,z+t*.895),(x-.144*s,y+.887,z+t*.895),.074,'rear')
def road(k,w,y,r,front,rear,axles):
    large=k in ('truck','tanker')
    recovery=k=='tug'
    med=k=='medic'
    # Frame rails and a solid cowl below the windscreen.
    b(0,.536,(rear+front)*.5,w-.326,.344,rear-front,'forest' if not recovery else 'iron')
    b(0,.634,.024,w-.294,max(.099,y-.413),1.615,'olive' if not recovery else 'lemon')
    if large:
        b(0,.72,-1.403,1.909,.61,.077,'iron',north='grille')
        for j in (-1,0,1):b(j*.37,.751,-1.454,.044,.538,.062,'light')
    if not recovery:
        z=-1.22 if large else -.78
        b(0,y+.258,z,.048,.684,.115,'forest',(-12,0,0))
        b(0,.636,(front+z)/2,w-.211,y-.545,z-front+.124,'olive')
        b(0,.505,front-.199,.511,.145,.023,'forest',north='stencil')
        for s in (-1,1):
            x=s*(w*.5-.082)
            b(x,y+.286,z,.115,.69,.112,'forest',(-12,0,0))
            b(x,y+.251,(z-.548)/2,.116,.686,-z-.429,'forest',sides='wind')
            b(x+s*.031,y+.309,.072,.115,.59,.078,'olive')
            b(x+s*.052,y-.204,-.58,.112,.522,.066,'forest')
            b(x+s*.044,y-.038,-.538,.136,.069,.133,'orange')
            for a in (0,.211):b(x+s*.03,y-.127+a,-.393,.109,.047,.118,'iron')
            b(x,y+.255,.662,.14,.68,.103,'forest')
            # Wipers and hood locks.
            b(.413*s,y+.387,z-.123,.611,.027,.044,'tire',(0,0,s*9))
            b(.582*s,y+.269,z-.13,.032,.226,.028,'tire',(0,0,s*29))
            b(.586*s,y-.022,front-.083,.451,.235,.073,'iron')
            b(.59*s,y+.005,front-.129,.291,.152,.044,'light')
            b(.775*s,.394,front-.124,.071,.224,.221,'iron')
            if not large:b(s*.611,y+.194,-1.526,.082,.066,.408,'forest',(6,0,0))
        if med or large or k=='hmv':
            b(0,.586,(rear+.684)/2,w-.319,.543,rear-.634,'olive')
    for s in (-1,1):
        for axle in axles:
            x=s*(w/2+.129)
            b(x,r*.338,axle,.041,1.324*r,1.324*r,'rubber',sides='hub')
            b(x+s*.028,r*.813,axle,.071,r*.374,r*.374,'forest')
            b(x-s*.186,.18,axle+r*1.177,.365,.469,.054,'rubber',(-6,0,0))
        b(s*w*.35,.508,rear+.114,.373,.169,.088,'iron')
        b(s*w*.35,.542,rear+.159,.249,.117,.052,'ruby')
    b(0,.488,rear+.168,.546,.139,.037,'iron',south='stencil')
    if k=='truck':
        for s in (-1,1):
            for j in range(3):
                b(s*1.012,1.732,1.598+j*.922,.04,.855,.862,'leaf',sides='canvas')
                b(s*1.073,1.166,1.598+j*.922,.06,.061,.231,'light')
            b(s*.945,2.57,2.528,.225,.214,3.078,'leaf',(0,0,-s*38))
            b(s*.878,.534,1.361,.404,.481,1.183,'forest',sides='motor')
        b(0,1.748,4.084,1.702,.742,.049,'charcoal')
        b(0,2.481,4.132,1.889,.179,.174,'leaf')
        b(0,1.289,4.894,.813,.265,.049,'forest',south='cargotag')
    elif k=='tanker':
        for x in (.324,.847):b(x,1.198,4.817,.059,1.586,.064,'iron')
        for j in range(2):
            b(0,2.874,1.785+j*1.962,.553,.105,.595,'forest')
            b(0,2.968,1.785+j*1.962,.409,.058,.463,'iron')
        for s in (-1,1):
            b(s*.619,2.719,2.847,.323,.073,3.47,'iron',up='grille')
            rail((s*.713,1.249),(s*.713,4.461),2.767,.887)
            b(s*1.056,1.723,2.747,.032,.074,3.127,'lemon')
            b(s*.886,.564,1.576,.499,.515,1.533,'leaf',sides='motor')
            b(s*.829,1.244,4.728,.179,.184,.229,'rescue')
    elif med:
        b(0,1.962,-.232,1.556,.117,.259,'iron')
        for s in (-1,1):
            b(s*.486,1.035,3.061,.884,1.214,.086,'leaf',south='aid')
            for j in range(2):b(s*.891,1.178+j*.73,3.124,.111,.066,.074,'iron')
            b(s*.137,1.31,3.13,.067,.169,.103,'charcoal')
            b(s*1.045,1.171,1.878,.052,.066,2.268,'white')
            b(s*1.061,2.139,1.881,.063,.059,2.25,'light')
            b(s*.519,2.053,-.238,.421,.124,.263,'ruby')
        b(0,.662,3.192,1.634,.126,.4,'iron',up='grille')
        b(0,2.43,1.719,.85,.082,1.245,'forest',up='motor')
    elif k=='hmv':
        # Full canvas back with separate side entrances and roof bows.
        b(0,1.358,1.447,1.896,.438,1.469,'leaf',sides='canvas',south='wind')
        b(0,1.79,1.436,1.895,.117,1.542,'leaf')
        for s in (-1,1):
            b(s*.958,1.468,1.425,.047,.279,.841,'leaf',sides='window')
            for z in (.849,1.988):b(s*.966,1.091,z,.063,.792,.07,'forest')
            b(s*.916,1.099,1.411,.139,.218,1.198,'olive')
        b(0,1.09,2.424,.556,.543,.049,'tire',south='hub')
    elif recovery:
        b(0,.859,.196,.836,.115,.642,'charcoal')
        b(0,1.032,-.556,1.451,.182,.33,'iron',up='gauge')
        for s in (-1,1):
            b(s*.716,.687,.123,.228,.317,1.437,'lemon')
            b(s*.716,1.101,.166,.042,.059,.997,'iron')
            for z in (-.303,.63):b(s*.716,.948,z,.041,.213,.041,'iron')
            b(s*.659,.899,1.764,.284,.084,.052,'ruby')
            b(s*.787,1.071,1.265,.076,1.076,.075,'iron')
        b(0,2.141,1.179,1.714,.079,.314,'lemon')
        b(0,.61,-1.611,1.597,.151,.047,'iron',north='hazard')
        b(0,.501,1.892,1.581,.172,.031,'iron',south='hazard')

def amphib():
    # Six-wheel amphibious coachwork with a high bow, sealed roof and rear step.
    for j in range(6):
        b(0,.423+j*.138,.592-j*.046,1.817+j*.139,.138,4.489+j*.166,'forest' if j<2 else 'olive')
    b(0,.724,-1.98,2.209,.902,.211,'leaf',(35,0,0),north='motor')
    b(0,1.229,-.877,2.313,.123,2.638,'leaf',(4,0,0))
    b(0,1.272,1.224,2.283,.638,3.994,'olive')
    b(0,1.933,1.242,2.067,.157,3.886,'leaf')
    b(0,1.497,-.792,2.13,.544,.14,'forest',(-21,0,0))
    b(0,1.999,1.324,1.636,.158,1.693,'forest',up='motor')
    for s in (-1,1):
        b(s*.496,1.522,-.92,.912,.411,.083,'wind',(-21,0,0))
        b(s*1.105,1.604,-.138,.154,.326,.779,'forest',sides='wind')
        b(s*1.175,1.051,.42,.26,.225,5.314,'leaf')
        b(s*1.199,1.257,1.759,.237,.489,2.228,'forest',sides='motor')
        b(s*.867,1.243,-2.194,.313,.177,.174,'iron',north='light')
        b(s*.741,1.019,3.153,.411,.446,.406,'iron',south='fan')
        b(s*.856,1.62,3.219,.233,.118,.147,'ruby')
        b(s*.806,2.064,2.421,.052,.972,.053,'iron')
        for a in range(3):
            b(s*1.15,1.743,.926+a*.833,.076,.133,.47,'charcoal',sides='wind')
            b(s*1.245,1.284,.722+a*.833,.081,.416,.057,'olive')
        for z in (-1.077,.574,2.264):
            b(s*1.108,.39,z,.433,.142,.153,'iron')
            b(s*1.152,.176,z,.345,.548,.731,'rubber')
            b(s*1.152,.078,z,.337,.737,.521,'rubber')
            b(s*1.326,.154,z,.052,.598,.598,'rubber',sides='hub')
            for i in range(14):
                a=2*pi*i/14
                b(s*1.127,.406+.404*cos(a),z+.404*sin(a),.354,.084,.197,'rubber',(-i*360/14,0,0))
    b(0,.849,3.261,.858,1.071,.121,'olive',south='motor')
    b(0,.648,3.419,1.207,.108,.375,'iron')
    for s in (-1,1):b(s*.491,.669,3.286,.117,.289,.121,'forest')
    b(0,1.32,-.761,2.129,.32,.417,'olive')

def faired_jet(k,y,w,rear,base,trim):
    small=k=='blue'; single=k=='f35b'
    # Tapered shoulders, spine and canopy. Avoid a flat-sided central beam.
    profile=[(-.418,.95,.665),(.518,1.03,.803),(1.515,1.225,.891),
             (rear*.562,1.29,.798),(rear-1.557,1.081,.718),(rear,.646 if single else .91,.566)]
    for (z,r,h),(p,u,g) in zip(profile,profile[1:]):
        for i in range(4):
            f=(i+.5)/4
            band(0,y-.049,z+f*(p-z),w*(r+(u-r)*f),w*(h+(g-h)*f),(p-z)/4,base)
    for i in range(9):
        f=(i+.5)/9
        z=.403+f*(rear*.743-.403)
        b(0,y+.178,z,.778-.496*f,.52-.362*f,(rear*.743-.403)/9,trim)
    length=2.354 if small else 1.662
    mat='amber' if single else 'wind'
    from aviation import shell
    shell([(-.731+t*length,.34*f,y+.235,y+.308+.565*f)
           for t,f in [(0,.17),(.15,.688),(.38,.998),(.58,.983),(.82,.756),(1,.229)]],
          'bronze' if single else 'glass',12,lower=trim)
    for s in (-1,1):
        b(s*.362,y+.268,.01 if not small else .441,.051,.111,length*.738,'lead')
        beam((s*.24,y+.478,-.643),(s*.24,y+.837,-.278),.039,trim)
        beam((s*.248,y+.771,length-1.016),(s*.248,y+.384,length-.68),.051,trim)
        # Intake lips, sloped roots, and two separate tapering side ducts.
        x=w*.575
        band(s*x,y+.023,1.199,.514,.708,.78,trim,north='vent')
        for i in range(7):
            t=(i+.5)/7
            z=1.53+t*(rear-1.53)
            band(s*x*(1-.316*t*t),y-.041,z,.606-.166*t,.632-.148*t,(rear-1.53)/7,trim if i<4 else base)
        strip((s*.451,.185),(s*(x+.242),1.432),y+.137,.102,.099,trim)
        strip((s*(x+.218),1.344),(s*(x+.292),3.529),y+.216,.066,.092,trim)
        if small:
            b(s*.851,y-.202,2.526,.081,.299,2.219,'blue',sides='bluebar')
            b(s*.373,y+.234,.378,.052,.619,.045,'blue',(11,0,0))
            b(s*1.382,y+.147,2.721,.181,.023,1.278,'blue',(0,0,0))
        elif single:
            b(s*.914,y+.146,3.105,.326,.084,1.494,'ash',up='panel22')
            b(s*.321,y+.563,1.902,.145,.043,.587,'slate')
        else:
            b(s*.565,y+.062,.402,.04,.207,.239,'light',sides='flag_skin')
            b(s*.732,y+.259,5.535,.347,.081,2.311,'rear',up='jetline')
        if not small:b(s*.544,y+.027,-.201,.058,.084,.251,'slate',sides='rescuetag')
    if small:
        b(0,y+.838,.376,.518,.047,.064,'blue')
    b(0,y+.21,-.553,.43,.458,.07,mat,(-36,0,0))

def cabin_shape(k,w,h,z,mat,accent,y):
    from airframes import axle
    heavy=k=='c2';tandem=k=='ch47'
    cabin=(z+1.27)/2;length=z-1.27
    # Thin front brows and a stepped compound nose instead of flat front panes.
    for i in range(15):
        t=(i+.5)/15
        d=(1-t*t)**.61
        band(0,y-t*.453,-1.05-t*w*.65,w*d,h*d*.945,w*.65/15,mat)
    for s in (-1,1):
        b(s*w*.183,y+h*.088,-.976-w*.426,w*.327,h*.178,.123,'wind',(-33,-s*18,0))
        b(s*w*.198,y+h*.168,-.938-w*.36,w*.354,.116,.391,mat,(-26,-s*18,0))
        strip((s*w*.338,-1.103-w*.359),(s*w*.51,-.438),y+h*.091,h*.21,.087,'wind',flare=-s*13)
        b(s*w*.497,y+h*.057,-.003,.109,h*.226,.821,'wind')
        b(s*w*.496,y+h*.051,.407,.108,h*.242,.091,mat)
        b(s*w*.464,y-.396,-1.061,.124,.219,.27,'light')
        # Angled sections provide a continuous rounded shell around the open hold.
        b(s*(w*.5-.081),.47+h*.148,cabin,.162,h*.648,length,mat)
        for upper in (False,True):
            ybase=.47+h*(.788 if upper else .042)
            b(s*(w*.437),ybase,cabin,.187,h*(.19 if upper else .15),length,mat,
              (0,0,s*(-34 if upper else 34)))
        b(s*w*.304,.491+h*.879,cabin,w*.212,h*.096,length,mat)
        b(s*w*.304,.475,cabin,w*.239,h*.108,length,accent)
        b(s*(w*.5+.023),y+.17,.993,.089,.788,.462,mat,sides='door' if not tandem else 'roundport')
        for j in range(6):
            b(s*(w/2+.022),y-.04,1.76+(z-2.5)*j/6,.08,.346,.36,accent,sides='roundport' if tandem else 'window')
        b(s*(w/2+.024),y-.514,z-1.02,.07,.442,.442,mat,sides='flag_skin')
        if heavy:
            b(s*1.731,y+.337,3.619,.044,.458,2.174,mat,sides='airlift')
            for i in range(4):
                b(s*1.591,.861,4.733+i*1.412,.328,.286,1.314,'slate',sides='vent')
        for i in range(8):
            t=(i+.5)/8
            band(s*w*.503,.946,z*(.33+t*.587),(.437 if not heavy else .796)*(.54+.46*sin(pi*t)),.573+.305*sin(pi*t),z*.587/8,accent)
        for station in ([.23,z*.566,z*.652,z*.738] if heavy else [.178,z*.815]):
            x=s*(w*.555 if station>.3 else (.731 if tandem else .151))
            axle(x,station,.536 if heavy else .421,.176)
            b(x,.205,station,.106,.638,.109,'iron')
            beam((x,.318,station),(x,.836,station+.321),.059,'light')
            if heavy and station>.3:axle(x+s*.194,station,.536,.159)
        b(s*w*.387,.813,1.871,.447,.083,1.106,'rear')
    b(0,.444,cabin,w*.783,.145,length,accent,up='floor')
    b(0,.34+h,cabin,w*.633,.145,length,mat)
    b(0,h+.481,.693,.092,.123,.125,'ruby')
    for dz in (2.395,3.764,4.979):
        b(0,h+.47,dz,.063,.288,.164,accent,(-24,0,0))
    # A raked bridge between the two front panes, sunk into the nose.
    for side in (-1,1):
        b(side*w*.146,y+h*.041,-1.038-w*.451,w*.288,h*.197,.123,'wind',(-33,-side*14,0))
    beam((0,y+.019*h,-1.063-w*.515),(0,y+.242*h,-1.033-w*.359),.069,mat)
    for s in (-1,1):
        b(s*w*.292,y-.184,-1.116-w*.506,.239,.087,.174,'light')
        if tandem:
            strip((s*.683,-1.829),(s*.865,-.464),y-.527,.378,.112,'wind')
            b(s*.624,2.331,2.867,.117,.198,4.106,'forest')
            b(s*.867,2.62,6.25,.633,.421,.659,'charcoal',south='vent')
        elif heavy:
            b(s*1.024,3.699,4.827,.934,.424,4.821,'skin',up='hull')
            strip((s*1.618,3.384),(s*8.92,6.782),3.953,.038,.068,'haze')
            b(s*4.327,1.451,2.287,1.039,1.189,.096,'tire',north='fan')
            for x in (2.826,5.955,7.992):
                b(s*x,3.654,6.832+x*.156,.22,.242,.982,'rear',(-7,0,0))
        else:
            b(s*1.076,1.129,3.117,.243,.319,1.394,'rear',sides='vent')
            b(s*1.021,1.915,2.661,.146,.24,1.651,'slate',sides='vent')
            b(s*1.048,1.092,5.541,.151,.491,.492,mat,sides='flag_skin')
            b(s*2.427,3.469,7.395,.197,.088,.748,'iron')

def old_ship(k):
    # Use the original, separately packed fleet UVs.
    for s in (-1,1):
        if k=='asahi':
            x=3.45+s*5.129
            # Recessed edge lights and folding catch-net frames, clear of the runway.
            for z in (-15.52,-9.5,1.18,16.28,23.56,32.557):
                b(x+s*.226,4.008,z,.711,.064,3.826,'steel',up='vent')
                b(x+s*.586,4.066,z,.071,.072,3.877,'light')
                for dz in (-1.791,0,1.791):
                    beam((x-s*.475,3.292,z+dz),(x+s*.512,4.034,z+dz),.075,'steel')
                b(x+s*.558,4.119,z,.117,.048,.277,'gold')
            for z in (10.866,12.09,26.877,28.066):
                b(3.45+s*3.159,1.31,z,.121,.421,.741,'shadow',sides='vent')
                b(3.45+s*3.152,2.212,z,.16,.126,.491,'orange')
            for i in range(3):
                b(s*1.289,4.802,2.311+i*1.062,.179,.596,.671,'light',sides='glass2')
        elif k=='shiranami':
            for z in (20.436,23.086,25.826):
                x=s*(2.68-.031*(z-20.436))
                b(x,1.83,z,.399,.126,1.264,'steel',up='vent')
                b(x+s*.149,2.056,z,.123,.404,.442,'hull',sides='life')
                for dz in (-.49,.49):
                    beam((x-.25*s,1.377,z+dz),(x+.17*s,1.814,z+dz),.065,'light')
            for i in range(3):
                b(s*2.086,2.676,14.132+i*.815,.218,.491,.602,'light',sides='plating')
                b(s*2.214,2.767,14.132+i*.815,.061,.123,.393,'shadow')
            for z in (1.16,2.316,3.581):
                b(s*2.732,1.715,z,.194,.196,.364,'shadow',sides='vent')
        elif k=='hayate':
            for i in range(4):
                z=11.653+i*1.259
                x=s*(1.512-i*.033)
                b(x,1.337,z,.333,.078,1.183,'white',up='vent')
                for dz in (-.485,.485):beam((x-.148*s,.993,z+dz),(x+.119*s,1.334,z+dz),.057,'light')
            for z in (-5.63,-4.697):
                x=s*(1.083 if z< -5 else 1.223)
                b(x,1.677,z,.379,.066,.574,'ice')
                for dz in (-.14,.14):
                    b(x,1.732,z+dz,.103,.221,.124,'steel')
                    b(x,1.948,z+dz,.159,.034,.16,'white')
            for z in (6.657,8.251):
                b(s*1.389,2.169,z,.091,.145,.358,'boot')
            b(s*1.363,2.366,7.174,.103,.265,.267,'orange',sides='life')
            b(s*.947,2.652,7.106,.564,.076,.726,'orange')
            b(s*1.328,3.78,-1.392,.111,.136,.168,'ruby' if s>0 else 'green')
        else:
            # Fair the raised walkway into the hull and add inset handholds.
            for z,l,w,y in [(-5.58,2.724,.515,1.804),(-.333,7.224,.637,1.839),(5.181,3.602,.572,1.838)]:
                b(s*w,y-.161,z,.176,.197,l,'graphite',(0,0,-s*38))
            for z in (-5.929,-4.802,-3.97,3.713,4.789,5.892):
                b(s*.46,1.85,z,.116,.038,.392,'black')
            for i in range(8):
                b(s*.576,2.167+.235*i,.916,.158,.047,.367,'slate')
            b(s*.614,3.973,-.269,.089,.052,1.191,'slate')
            strip((s*.232,-1.984),(s*.55,-1.32),3.907,.161,.144,'slate')
            b(s*1.492,2.817,.448,.877,.118,.213,'slate')
            b(s*2.205,2.802,.122,.147,.119,.754,'black')

def old_air(k):
    from airframes import edge_line,HELI_Z
    for s in (-1,1):
        if k=='p1':
            # Fairings close the angle between the cabin and wing.
            for i in range(6):
                b(s*(1.22+i*.102),1.726,5.44+.177*i,.127,.485-i*.058,5.011-i*.331,'skin')
            for j in range(3):
                b(s*.718,3.161,3.112+j*2.837,.169,.118,.435,'rear')
            for x,z in ((2.599,3.309),(5.587,4.488)):
                b(x*s,1.549,z+.07,.352,.178,1.031,'haze',up='vent')
            edge_line(s*4.291,5.076,s*9.45,7.345,1.856,.013,.038,'haze')
            edge_line(s*1.365,3.827,s*3.992,4.93,1.907,.014,.052,'haze')
            b(s*1.77,1.125,6.252,.123,.515,1.049,'belly')
            b(s*1.799,1.187,6.253,.112,.102,.773,'rear')
            for i in range(4):b(s*1.198,2.119,6.609+.948*i,.083,.075,.423,'rear')
        elif k=='sh60k':
            # Passenger door runners, step grating and upper cabin fairings.
            for z in (1.038,2.162):
                beam((s*.663,.624,z*HELI_Z),(s*.811,.439,z*HELI_Z),.043,'iron')
            b(s*.778,.434,1.71*HELI_Z,.146,.043,1.228*HELI_Z,'iron',up='vent')
            b(s*.715,.811,.978*HELI_Z,.051,.168,.043,'edge')
            b(s*.71,.879,1.852*HELI_Z,.041,.043,.713,'rear')
            b(s*.667,1.498,.722,.192,.124,.801,'haze',sides='vent')
            for i in range(3):
                b(s*.468,1.888,1.119+.237*i,.314,.033,.062,'haze')
            b(s*.777,.617,.641,.173,.052,.128,'ruby' if s>0 else 'green')
            strip((s*.271,2.941),(s*.143,3.801),1.476,.042,.036,'edge')
        else:
            # Canopy gasket and a narrow sloped transition to the spine.
            b(s*.348,1.416,.381,.074,.095,.671,'lead')
            beam((s*.278,1.969,.487),(s*.278,1.493,1.241),.073,'mist')
            strip((s*.437,1.787),(s*.496,4.262),1.487,.019,.068,'fog')
            strip((s*.644,1.711),(s*.69,4.379),1.472,.021,.059,'lead')
            b(s*.815,1.348,2.342,.27,.033,.677,'mist',up='panel22')
            for i in range(4):
                b(s*1.103,.924,1.451+.114*i,.026,.155,.052,'rim',(-18,0,0))
            edge_line(s*1.384,5.878,s*2.288,6.743,1.121,.015,.047,'lead')
            edge_line(s*1.321,4.991,s*2.831,4.38,1.218,.013,.047,'fog')
            b(s*1.156,1.332,5.496,.22,.051,.582,'slate',up='panel22')

def legacy(rp):
    import airframes as a
    def extra(k,air):
        g=rp['models/entity/'+k+'.geo.json']['minecraft:geometry'][0]
        d=rp['entity/'+k+'.entity.json']['minecraft:client_entity']['description']
        saved=m.bones,m.group
        m.bones=[]
        bone('finish21',parent='airframe' if air else 'ship')
        (old_air if air else old_ship)(k)
        import finish27
        finish27.legacy(k,g)
        g['bones'].extend(m.bones)
        m.bones,m.group=saved
        d['geometry']['default']=g['description']['identifier']='geometry.realship.'+k+'.refit21'
    for k in ['kuroshio','shiranami','asahi','hayate']:extra(k,False)
    with a.fresh_atlas():
        a.textures();a.raptor_paint()
        rp['models/entity/f22.geo.json']=a.f22()
        extra('f22',True)
