"""Joint 2.8 airframe skins. Dimensions here precede the common aircraft scale.
Each station is (longitudinal position, half beam, underside, crown). Smooth
cylindrical panels and swept alpha-tested wing surfaces use only Bedrock cubes.
"""
from math import atan2, cos, degrees, hypot, pi, sin, tan
import numpy as np
import model as m
from model import box, bone, tile, beam, roundbox
from fleet import lettering
import airframes as air
import mh225


def oriented(center, size, axis, across, mat, **faces):
    """Align local Z to a 3D line, X to a projected edge, Y to the normal."""
    w = np.array(axis, dtype=float)
    w /= np.linalg.norm(w)
    v = np.cross(w, across)
    v /= np.linalg.norm(v)
    u = np.cross(v, w)
    angles = (atan2(-v[2], w[2]), atan2(-u[2], hypot(u[0], u[1])), atan2(-u[1], u[0]))
    x,y,z = center
    box(x, y-size[1]/2, z, *size, mat, tuple(map(degrees, angles)), **faces)


def spar(p, q, size, mat, height=None):
    a,b = np.array(p), np.array(q)
    d = b-a
    oriented((a+b)*.5, (size,height or size,np.linalg.norm(d)+.003), d,
             (d[2],0,-d[0]) if d[0] or d[2] else (1,0,0), mat)


def shell(stations, mat, n=16, x=0, glazing=None, lower=None, omit=None):
    """Fit a solid thickness inside each tangent panel, including the underside.
    Keep every longitudinal seam on its own edge, avoiding coplanar end caps.
    """
    assert all(r>0 and hi>lo for _,r,lo,hi in stations)
    for j, (a,b) in enumerate(zip(stations,stations[1:])):
        for i in range(n):
            t=2*pi*i/n
            if omit and omit(j,t):
                continue
            sx,cy=sin(t),cos(t)
            def station(row):
                z,r,lo,hi=row
                p=np.array([x+r*sx,(lo+hi+(hi-lo)*cy)/2,z])
                u=np.array([r*cy,-(hi-lo)*.5*sx,0])
                return p,u
            p,u=station(a)
            q,w=station(b)
            tangent=u+w
            length=np.linalg.norm(q-p)
            normal=np.cross(q-p,tangent)
            normal/=np.linalg.norm(normal)
            width=2*tan(pi/n)*max(np.linalg.norm(u),np.linalg.norm(w))
            thick=min(width*.32,length*.36,.078)
            paint=mat if not lower or cy>-.37 else lower
            if glazing:
                paint=glazing(j,i,paint)
            oriented((p+q-normal*thick)*.5, (width+.004,thick,length+.008),
                     q-p,tangent,paint)


def tube(x,y,z,r,l,mat,n=12):
    shell([(z-l*.5,r,y-r,y+r),(z+l*.5,r,y-r,y+r)],mat,n,x)


def disk(x,y,z,d,texture):
    box(x,y-d*.5,z,d,d,.012,'',north=texture,south=texture)


def paint():
    air.textures()
    mh225.paint()
    for k,c in [('transport','#acbcca'),('fin','#94a9bc'),('liner','#c7d3da'),('olive','#556247'),
                ('forest','#374531'),('leaf','#818467'),('alloy','#778595'),('intake','#263542'),
                ('smoke','#153448'),('smoke2','#214b64'),('rim28','#ced7db'),('blue28','#104087')]:
        tile(k,c,32,32,1,4)
    tile('roundel28',None,64,64,0,0,air.seal)
    def inlet(d,w,h):
        d.ellipse((1,1,w-2,h-2),'#15202b','#9ba8b0',width=4)
        for i in range(32):
            a=i*pi/16
            d.polygon([(48+r*sin(a+dt),48+r*cos(a+dt)) for r,dt in
                       [(11,0),(34,.22),(42,.21),(42,.27),(27,.28),(11,.11)]],
                      '#475561' if i%2 else '#566470')
        d.ellipse((40,40,56,56),'#202b32','#87979b',width=2)
        d.arc((43,43,53,53),20,292,fill='white',width=2)
    tile('turbine28',None,96,96,0,0,inlet)
    def porthole(d,w,h):
        d.ellipse((0,0,w-1,h-1),'#344356','#9ca8aa',width=2)
        d.ellipse((4,4,w-5,h-5),'#102435','#53697a',width=2)
        d.arc((7,7,w-8,h-8),189,309,'#96b7cb',width=3)
    tile('port28',None,48,48,0,0,porthole)
    for key,label in [('jasdf','航空自衛隊'),('jmsdf','海上自衛隊'),('coast28','海上保安庁'),
                      ('cnumber','68-1203'),('csmall','203'),('pnumber','5507'),('psmall','07'),
                      ('hnumber','8421'),('cgj','JAPAN COAST GUARD'),('cgname','MH225')]:
        tile(key,None,228 if len(label)>7 else 164 if len(label)>3 else 80,36,0,0,
             lettering(label,31,any(ord(c)>127 for c in label),'#253a4f'))
    tile('tail47n',None,130,36,0,0,lettering('JG  529',30,False,'#d3c793'))
    tile('hazard28','#3e4851',80,16,0,0,
         lambda d,w,h:[d.polygon([(x,0),(x+6,0),(x-4,h),(x-10,h)],'#f7be40') for x in range(0,95,16)])


def side(s,x,y,z,l,h,tex):
    box(s*x,y-h/2,z,.009,h,l,'',sides=tex)


def wing(key,root,tip,thick,mat,color,mark=False):
    """Continuous planform with dihedral, panel lines, ailerons and navigation lights."""
    a,y,front,rear=root
    b,yt,lead,trail=tip
    lo,hi=min(front,lead),max(rear,trail)
    w,h=(314,174) if mark else (164,88)
    span=hypot(yt-y,b-a)
    def surface(d,W,H):
        def xy(u,v):
            return round((W-1)*u),round((H-1)*(hi-v)/(hi-lo))
        def along(f,t):
            return (1-t)*(front+(lead-front)*f)+t*(rear+(trail-rear)*f)
        d.polygon([xy(0,front),xy(1,lead),xy(1,trail),xy(0,rear)],color)
        for f in [.19,.39,.52,.71,.93]:
            d.line([xy(f,along(f,.04)),xy(f,along(f,.99))],'#91a5b5')
        for t in [.055,.78,.95]:
            d.line([xy(0,along(0,t)),xy(1,along(1,t))],'#74899b',width=1)
        if mark:
            cx,cy=xy(.70,along(.70,.49))
            rx=.055*W
            ry=rx*span/W*H/(hi-lo)
            d.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),'#bb1834','#f1f4ef',width=2)
    if key not in m.tiles:
        tile(key,None,w,h,0,0,surface)
    for s in [-1,1]:
        box(s*(a+b)/2,(y+yt-thick)/2,(lo+hi)/2,span,thick,hi-lo,'',
            (0,0,-s*degrees(atan2(yt-y,b-a))),up=key,down=key)
        uv=m.group['cubes'][-1]['uv']
        for face in ['up','down']:
            for index,flip in enumerate((s<0,face=='down')):
                if flip:
                    d=uv[face]
                    d['uv'][index]+=d['uv_size'][index]
                    d['uv_size'][index]*=-1
        for j,(start,end) in enumerate([(front,lead),(rear,trail)]):
            spar((s*a,y,start),(s*b,yt,end),thick*(.68 if j else 1.02),
                 mat if j else 'alloy',thick*(.93 if j else 1.12))
        box(s*b,yt-thick*.5,(lead+trail)*.5,thick,thick,trail-lead,mat)
        if mark:
            box(s*b,yt-.04,lead+.05,.105,.087,.165,'ruby' if s>0 else 'green')
            for f in [.30,.55,.79]:
                xx=s*(a+f*(b-a))
                yy=y+(yt-y)*f-thick
                zz=rear+(trail-rear)*f
                box(xx,yy-.061,zz-.23,.104,.128,.84,mat)
                box(xx,yy-.05,zz+.22,.063,.066,.18,'edge',(-12,0,0))


def fin(x,low,high,mat,width=.13):
    y1,z1,z2=low
    y2,z3,z4=high
    # Horizontal cores stay behind continuous leading and trailing edges.
    steps=36 if y2-y1>1 else 14
    for i in range(steps):
        f=(i+.5)/steps
        a=z1+f*(z3-z1)
        b=z2+f*(z4-z2)
        box(x,y1+(y2-y1)*i/steps,(a+b)/2,width,(y2-y1)/steps,b-a,mat)
    for z,u in [(z1,z3),(z2,z4)]:
        spar((x,y1,z),(x,y2,u),width+.005,mat)
    spar((x,y1,z2-.20),(x,y2,z4-.14),width+.008,'edge',.023)
    box(x,y2,(z3+z4)/2,width+.018,.064,z4-z3,mat)


def pod(x,y,z,r,mat):
    # Smooth lip, recessed fan face, cowling shoulders and a tapered exhaust.
    def rows(values):
        return [(z+d*r,w*r,y-w*r,y+w*r) for d,w in values]
    shell(rows([(0,.905),(.17,1),(.55,1),(2.02,.963),(2.51,.80)]),mat,16,x)
    shell(rows([(-.02,.91),(.03,.843),(.29,.83)]),'iron',16,x)
    tube(x,y,z+.036*r,.925*r,.105*r,'rim28',18)
    disk(x,y,z+.168*r,1.765*r,'turbine28')
    for a,b,rr,c in [(2.39,2.9,.73,'alloy'),(2.91,3.34,.58,'charcoal')]:
        shell(rows([(a,rr),(b,rr-.126)]),c,14,x)
    disk(x,y,z+3.308*r,.954*r,'port28')
    tube(x,y,z+.652*r,1.009*r,.033*r,'rear')


def wheels(heavy):
    bone('gear',(0,1.12,4.5) if heavy else (0,1.617,4.237),'base')
    y=.32 if heavy else .243
    for s in (-1,1):
        air.axle(s*.126,-.51,.476 if heavy else .392,.165)
        x=s*(1.325 if heavy else 1.42)
        z=6.45 if heavy else 6.62
        for dz in ((-.75,0,.75) if heavy else (-.31,.31)):
            for dx in (-.128,.128):
                air.axle(x+dx,z+dz,2*y,.192 if heavy else .158)
        box(x,y-.06,z,.16,.134,1.68 if heavy else .82,'iron')
        box(x,y,z,.143,1.318,.16,'rim28')
        beam((x,y+.071,z),(x,1.04,z-.518),.081,'edge')
        beam((x,y+.117,z),(s*.7,1.35,z),.093,'alloy')
    box(0,.181,-.51,.132,.923,.129,'edge')
    beam((0,.25,-.51),(0,1.029,.081),.085,'iron')
    box(0,.439,-.602,.214,.111,.064,'white')


def transport(k):
    heavy=k=='c2'
    mat='transport' if heavy else 'liner'
    # Nose, windscreen break, pressure cabin, upswept tail.
    rows=([
        (-3.27,.082,1.80,1.96),(-3.14,.48,1.54,2.22),(-2.81,.849,1.25,2.432),
        (-2.19,1.199,.98,2.65),(-1.31,1.421,.735,2.842),(-.574,1.572,.597,3.476),
        (.39,1.68,.486,3.886),(1.7,1.728,.437,3.954),(8.3,1.728,.437,3.954),
        (9.53,1.697,.468,3.946),(10.495,1.587,.54,3.921),
        (11.74,1.28,1.855,3.898),(13.54,.846,2.911,3.948),(15.3,.465,3.47,4.075),
        (16.6,.156,3.809,4.156),(16.82,.035,3.922,4.064)
    ] if heavy else [
        (-3.61,.061,1.61,1.736),(-3.473,.315,1.409,1.976),(-3.134,.605,1.229,2.197),
        (-2.4,.88,1.055,2.416),(-1.602,1.048,.892,2.541),(-.597,1.159,.848,3.018),
        (.52,1.212,.838,3.209),(1.467,1.221,.838,3.251),(10.453,1.221,.838,3.251),
        (11.861,1.179,.894,3.247),(13.286,1.05,1.103,3.232),(14.86,.825,1.511,3.212),
        (16.42,.522,2.056,3.136),(17.825,.255,2.432,3.008),(18.41,.085,2.69,2.896)
    ])
    def glass(j,i,c):
        if not heavy and j<3:return 'nose'
        # Continuous curved wraparound glazing with separate structural mullions.
        if j==4 and min(i,24-i)<=4:return 'smoke' if i%2 else 'smoke2'
        return c
    shell(rows,mat,24,glazing=glass,lower='belly',
          omit=lambda j,t:heavy and j in (10,11) and cos(t)<-.42)
    box(0,rows[0][2],rows[0][0],.102,rows[0][3]-rows[0][2],.081,mat if heavy else 'nose')
    for t in [-4.45,-3,-1.5,0,1.5,3,4.45]:
        a=t*pi/12
        spar(*[(r*sin(a),(hi+lo+(hi-lo)*cos(a))/2,z) for z,r,lo,hi in rows[4:6]],
             .064 if heavy else .047,mat)
    for s in [-1,1]:
        r=1.728 if heavy else 1.221
        for i in range(2):
            x=s*(1.483 if heavy else 1.062)
            box(x,2.633 if heavy else 2.355,-.339+i*.477,.093,.479 if heavy else .381,.45,
                'smoke',(0,s*4,s*24),sides='wind')
        for z in ([1.69,9.05] if heavy else [1.56,11.18]):
            side(s,r+.008,2.08,z,.722,1.317,'door')
        side(s,r+.017,2.356 if heavy else 2.157,3.264,1.88,.353,'jasdf' if heavy else 'jmsdf')
        side(s,r+.011,2.119,7.998 if heavy else 9.52,.808,.808,'roundel28')
        side(s,1.638 if heavy else 1.201,1.977 if heavy else 1.811,-.159,.611,.31,'csmall' if heavy else 'psmall')
        if heavy:
            shell([(1.97,.067,1.12,1.247),(2.781,.342,.762,1.664),(3.94,.479,.568,1.779),
                   (8.06,.479,.568,1.779),(9.639,.224,1.032,1.49),(10.1,.045,1.32,1.42)],
                  'fin',12,1.539*s)
            for z in (4.03,5.16,6.39,7.586):
                side(s,2.018,1.163,z,.78,.167,'vent')
            box(s*4.23,2.435,4.527,.249,1.02,1.493,mat,(-18,0,0))
            pod(s*4.23,2.029,2.16,.853,mat)
            side(s,.101,5.892,14.937,1.312,.335,'cnumber')
            side(s,.103,5.283,14.991,.529,.525,'roundel28')
        else:
            for z in (2.14,4.692,6.861,10.389):side(s,r+.018,2.061,z,.289,.289,'port28')
            for x,z in ((3.328,2.749),(6.501,4.331)):
                box(s*x,1.245+(x-3.328)*.059,z+1.047,.143,.428,.951,'rear',(-17,0,0))
                pod(s*x,1.009+(x-3.328)*.062,z,.441,mat)
            side(s,.086,4.594,15.69,1.235,.331,'pnumber')
    for z in ((.97,10.08) if heavy else (2.45,7.43,10.018)):
        box(0,3.848 if heavy else 3.183,z,.083,.237,.218,mat,(-26,0,0))
    box(0,4.152 if heavy else 3.212,4.067,.092,.098,.11,'ruby')
    if heavy:
        wing('high',(1.06,3.611,1.94,7.447),(10.38,3.106,7.013,8.719),.16,mat,'#a9bbcb',True)
        wing('top',(.03,6.426,13.223,16.501),(4.05,6.595,15.973,17.233),.115,mat,'#9cacc0')
        fin(0,(3.611,10.601,16.349),(6.575,14.03,16.019),'fin',.187)
        shell([(1.12,.44,3.711,3.916),(2.557,1.42,3.25,4.192),(7.857,1.478,3.239,4.153),
               (9.433,.349,3.82,3.954)],mat,14)
        bone('ramp',(0,.54,10.5),'base')
        shell(rows[10:13],mat,24,lower='belly',omit=lambda j,t:cos(t)>=-.42)
        # The back of the ramp is narrower at the tail. Keep the floor above
        # both lower station lines, so no corners pierce the curved exterior.
        for z,y,d,w,angle in [(11.119,1.461,1.791,1.33,46.58),(12.644,2.629,2.064,1.054,30.4)]:
            box(0,y-.041,z,w,.061,d,'belly',(angle,0,0),up='hull')
        box(0,3.025,13.423,.969,.081,.078,'iron',(30,0,0),south='hazard28')
        m.group=m.bones[0]
        box(0,1.645,10.37,2.634,1.406,.041,'iron',south='hull')
        box(0,3.041,10.37,1.814,.419,.046,'belly',south='hull')
        box(0,.761,10.37,1.45,.891,.052,'iron',south='hull')
    else:
        wing('low',(.68,1.465,3.447,8.303),(10.969,2.119,7.348,8.653),.155,mat,'#c2cfd6',True)
        wing('tail',(.08,2.687,13.535,16.725),(3.751,2.93,15.863,17.107),.095,mat,'#bdcdd8')
        fin(0,(3.057,12.699,16.788),(7.314,15.896,17.322),'skin',.159)
        tube(0,2.789,18.901,.094,2.28,'rear',10)
        disk(0,2.789,20.038,.178,'port28')
    wheels(heavy)


def cabin(rows, mat, door, large=False):
    """Wrap pilot and chin glazing around a narrow nose and rake its frames."""
    def glass(j,i,c):
        az=min(i,16-i)
        if j==3 and az<=3:return 'smoke2' if az%2 else 'smoke'
        if j==2 and az in (3,4):return 'smoke'
        if j==4 and az in (3,4):return 'smoke'
        return c
    shell(rows,mat,16,glazing=glass)
    z,r,lo,hi=rows[0]
    box(0,lo,z,r*1.87,hi-lo,.055,mat)
    for i in [-3.5,-1.5,0,1.5,3.5]:
        a=i*pi/8
        spar(*[(r*sin(a),(hi+lo+(hi-lo)*cos(a))/2,z) for z,r,lo,hi in rows[3:5]],.041,door)
    for s in (-1,1):
        for idx in (4,5):
            z,r,lo,hi=rows[idx]
            spar((s*(r+.021),(lo+hi)/2-.035,z),(s*r*.873,lo+.789*(hi-lo),z),.037,mat)
        z,r,lo,hi=rows[5]
        box(s*r,(lo+hi)/2-.108,z-.134,.044,.033,.139,'iron')
        za,ra,la,ha=rows[4]
        spar((s*ra*.815,la+.791*(ha-la),za),(s*r*.815,lo+.791*(hi-lo),z),.048,mat)
        # Side posts connect the lower corners of the pilot's windows.
        spar((s*ra,(la+ha)/2-.025,za),(s*r,(lo+hi)/2-.025,z),.034,mat)
        if large:
            side(s,r+.034,1.513,.547,.35,.256,'vent')


def wheel(x,z,d,h,diagonal=0):
    air.axle(x,z,d,.128)
    spar((x,d*.51,z),(x-diagonal,h,z),.086,'iron')
    spar((x,d*.58,z),(x-diagonal,h,z+.318),.052,'edge')


def rescue(k):
    coast=k=='mh225'
    mat='white' if coast else 'cloud'
    # Reuse the original authored blade geometry and pivots. The new fuselage
    # can be inspected with gear down without affecting ship deck attachment.
    m.bones=[]
    if coast:
        bone('base',parent=None)
        mh225.model(k)
    else:
        air.sh60k()
    moving=[b for b in m.bones if b['name'] in ('rotor','rotor_main','tailrotor','tailhub')]
    for b in moving:b['parent']='base'
    m.bones=[]
    bone('base',parent=None)
    r=.726 if coast else .635
    end=2.783 if coast else 2.147
    rows=[(-1.644 if coast else -1.43,.068,.726,.89),(-1.449 if coast else -1.331,.334,.571,1.018),
          (-1.163,.516,.425,1.168),(-.938,.596,.366,1.242),(-.408,r*.955,.336,1.738),
          (.336,r,.31,1.805),(end,r,.31,1.805),(end+.51,r*.851,.518,1.751),
          (end+.956,r*.53,.882,1.644),(end+1.201,.252,1.033,1.548)]
    if not coast:
        rows=[(z,w,lo+.038,hi-min(.129,(hi-lo)*.36)) for z,w,lo,hi in rows]
    cabin(rows,mat,'light')
    tail_y=1.53 if coast else 1.594
    shell([(end+.802,.352,.957,1.603),(end+1.284,.274,1.087,1.602),
           (5.441,.165,tail_y-.159,tail_y+.159),(5.883,.109,tail_y-.115,tail_y+.123)],
          mat if coast else 'belly',12)
    if coast:
        fin(0,(1.345,5.325,5.943),(2.531,6.012,6.537),'white',.156)
        box(0,2.373,6.233,.202,.142,.593,'cgblue',(-12,0,0))
        box(0,1.411,5.576,1.914,.065,.391,'white')
        box(0,1.752,6.361,.558,.094,.144,'iron')
        beam((0,1.575,5.742),(0,1.818,6.376),.142,'white')
        for s in [-1,1]:
            box(s*.889,1.399,5.576,.129,.086,.391,'cgblue')
            wheel(s*.097,-.698,.286,.511)
        # Chin fairing and an inset dark observation pane.
        roundbox(0,.252,-1.047,.332,.251,'cloud')
        box(0,.327,-1.206,.185,.133,.073,'glass',north='window')
    else:
        fin(0,(1.479,5.377,6.074),(2.382,6.045,6.499),'belly',.174)
        box(0,1.411,5.343,2.035,.076,.662,'belly')
        for s in [-1,1]:
            box(s*.973,1.402,5.343,.091,.104,.662,'gold')
            wheel(s*.071,2.672,.266,1.061)
        for i in range(14):
            t=i*2*pi/14
            box(.271*sin(t),.202,-.807+.271*cos(t),.129,.214,.101,'belly',(0,degrees(t),0))
        roundbox(0,.189,-.807,.482,.232,'belly')
        roundbox(0,.171,-.807,.389,.041,'edge')
    for s in (-1,1):
        # Sliding doors, glazing, rails and step brackets.
        for z in [.365,1.238,end-.047]:
            box(s*(r+.009),.765,z,.031,.702,.021,'rear')
        for z in ([.606,1.069,1.53,1.985,2.475] if coast else [.557,1.048,1.52,2.035]):
            box(s*(r+.018),.994,z,.046,.412,.401 if coast else .439,'iron')
            box(s*(r+.047),1.021,z,.024,.357,.347 if coast else .391,'smoke',sides='window')
        side(s,r+.044,.862,(end+.36)/2,end-.492,.194,'cgj' if coast else 'jmsdf')
        side(s,r*.974,1.087,end+.301,.329,.329,'roundel28')
        for yy in (.74,1.431):
            box(s*r,yy,(end+.402)*.5,.118,.035,end-.351,'light' if coast else 'edge')
        box(s*(r+.066),.916,1.331,.044,.043,.122,'iron')
        box(s*(r+.123),.324,.77,.084,.054,1.272,'iron')
        for z in (.236,1.293):
            box(s*r,.342,z,.386,.049,.06,'alloy')
        # Twin cowlings follow the curvature above the roof.
        shell([(.161,.138,1.661,1.96),(.407,.267,1.563,2.064),
               (1.776,.277,1.587,2.117),(2.317,.208,1.684,2.067),
               (2.551,.171,1.757,2.026)],'cloud' if coast else 'belly',12,s*.421)
        disk(s*.421,1.812,.159,.316,'turbine28')
        tube(s*.42,1.892,2.542,.149,.354,'iron')
        disk(s*.42,1.892,2.724,.299,'port28')
        side(s,.697,1.792,1.684,.577,.199,'vent')
        box(s*.661,1.804,.703,.098,.082,.159,'ruby' if s>0 else 'green')
        if coast:
            side(s,r+.03,.862,-.015,.56,.135,'cgname')
            side(s,.731,1.355,end+.241,.557,.12,'coast28')
            for off,w,c in [(0,.098,'cgblue'),(.118,.033,'cgstripe')]:
                spar((s*.591,.623+off,-.862),(s*.698,.616+off,.328),.043,c,w)
                box(s*.694,.561+off,1.552,.08,w,2.448,c)
                spar((s*.711,.61+off,end),(s*.333,1.226+off,3.717),.046,c,w)
            spar((s*.318,1.224,3.711),(s*.152,1.528,5.59),.04,'cgblue',.07)
            shell([(1.47,.044,.461,.549),(1.872,.219,.305,.714),(2.633,.226,.301,.709),
                   (3.13,.093,.591,.74),(3.225,.039,.658,.727)],'cloud',12,s*.803)
            box(s*1.012,.469,2.23,.051,.078,.767,'cgblue')
            wheel(s*.847,2.231,.312,.537)
        else:
            side(s,.663,.865,.018,.382,.192,'hcode')
            spar((s*.267,1.329,3.742),(s*.221,1.42,4.483),.029,'belly',.211)
            box(s*.251,1.262,4.027,.037,.147,.585,'',(0,-s*5,0),sides='hnumber')
            wheel(s*.905,.382,.355,.62,s*.4)
            box(s*.738,.432,.476,.408,.134,.461,'belly')
            box(s*.699,.469,1.584,.089,.044,1.121,'edge')
    # Hoist, grab rail and hub. Nothing here is driven by the pilot animation.
    box(r+.105,1.502,1.221,.382,.086,.166,'alloy')
    disk(r+.282,1.594,1.054,.245,'port28')
    disk(r+.282,1.594,1.394,.245,'port28')
    tube(r+.282,1.594,1.225,.131,.339,mat)
    box(r+.283,1.222,1.187,.027,.241,.03,'iron')
    box(r+.283,1.167,1.185,.064,.08,.103,'gold')
    yy,zz=np.array(moving[0]['pivot'])[1:]/16
    roundbox(0,1.712,zz,.702,.32,'belly')
    roundbox(0,1.975,zz,.35,.134,'alloy')
    roundbox(0,2.082,zz,.123,yy-2.04,'iron')
    for s in [-1,1]:
        beam((s*.19,2.025,zz),(s*.078,yy-.044,zz),.032,'light')
    m.bones.extend(moving)


def tandem(k):
    twin=k=='ch47'
    mat='olive' if twin else 'skin'
    accent='forest' if twin else 'rear'
    # Deliberately different glazing profiles and fuselage depths.
    cabin([(-1.78 if twin else -2.012,.096,.822,1.021),
           (-1.644,.416,.638,1.217),(-1.381,.732,.451,1.408),(-1.188 if twin else -1.022,.875,.408,1.532),
           (-.69 if twin else -.379,.956,.38,2.282 if twin else 2.156),(.313,.991,.392,2.51),
           (5.904,.991,.392,2.51),(6.736,.896,.539,2.484),(6.844,.794,.634,2.34)],
          mat,accent,True)
    for s in (-1,1):
        for z in (.928,1.714,2.644,3.692,4.74,5.657):
            side(s,1.009,1.537,z,.399,.399,'port28')
        for z in (.4,1.247,5.901):
            box(s*.982,1.082,z,.061,.824,.029,accent)
        side(s,1.027,1.562,3.167,.338,.338,'roundel28')
        box(s*1.006,1.887,3.108,.065,.047,5.586,accent)
        box(s*1.03,.605,.765,.253,.061,.746,'alloy')
        wheel(s*.953,5.401,.413,.963)
        shell([(.073,.081,.803,1.014),(.619,.206,.642,1.118),
               (1.276,.304,.497,1.279),(5.623,.304,.497,1.279),
               (6.432,.154,.789,1.128),(6.66,.038,.895,1.029)],mat,12,s*.99)
        if twin:
            wheel(s*.986,.928,.402,.947)
            for z in [1.639,3.824,5.153]:
                shell([(z,.318,.487,1.289),(z+.058,.318,.487,1.289)],accent,12,s*.99)
            shell([(4.42,.22,2.381,2.841),(4.669,.352,2.27,2.983),
                   (5.789,.348,2.267,2.986),(6.416,.294,2.331,2.932)],accent,12,s*.799)
            for z in (4.443,6.423):disk(s*.799,2.62,z,.527,'turbine28')
            tube(s*.799,2.639,6.277,.301,.372,'iron')
            disk(s*.799,2.639,6.476,.558,'port28')
            side(s,.576,3.214,5.976,.816,.182,'tail47n')
        else:
            wheel(s*.095,-.672,.369,.739)
            fin(2.42*s,(1.544,6.363,7.628),(3.4,7.036,7.726),'rear',.143)
            box(s*2.428,3.417,7.432,.158,.075,.58,'ruby' if s>0 else 'green')
    box(0,.63,6.729,1.61,1.685,.034,'intake')
    bone('ramp',(0,.54,6.77),'base')
    box(0,.54,6.796,1.67,1.788,.105,accent,south='hull' if not twin else 'forest')
    box(0,.551,6.854,1.654,.131,.064,'iron',south='hazard28')
    for s in [-1,1]:box(s*.845,.546,6.799,.101,1.79,.184,mat)
    m.group=m.bones[0]
    from joint_models import rotor
    if twin:
        shell([(-.81,.156,2.053,2.287),(-.38,.463,2.083,2.927),
               (.258,.448,2.206,2.999),(1.407,.219,2.376,2.597)],'olive',12)
        shell([(3.964,.184,2.372,2.613),(4.835,.51,2.289,3.139),
               (5.868,.585,2.21,3.637),(6.681,.452,2.153,3.696),(7.156,.12,2.873,3.403)],'olive',12)
        box(0,2.476,2.98,.467,.135,4.282,'leaf')
        for y,z in [(3.338,.089),(4.018,6.42)]:
            roundbox(0,y-.468,z,.366,.127,'iron')
            roundbox(0,y-.354,z,.16,.417,'edge')
        rotor('front',0,3.338,.089,'base',4.941,3)
        rotor('aft',0,4.018,6.42,'base',4.941,3)
    else:
        wing('tiltwing',(.31,2.496,2.079,4.291),(4.92,2.517,2.64,3.717),.141,mat,'#afc3cf')
        wing('tiltfin',(.02,2.161,6.217,7.688),(2.418,2.183,6.534,7.647),.101,mat,'#afc3cf')
        for s,n in [(-1,'left'),(1,'right')]:
            x=s*4.93
            bone('tilt_'+n,(x,2.52,3.025),'base')
            for i in range(14):
                a=i*2*pi/14
                for y,h,r,d,t in [(1.352,.486,.32,.44,'iron'),(1.803,1.744,.43,.43,'rear'),
                                  (3.487,.574,.44,.288,'skin')]:
                    length=hypot(h,d-r)
                    oriented((x+(r+d)*.5*sin(a),y+h/2,3.025+(r+d)*.5*cos(a)),
                             (.462*max(d,r),.063,length+.007),((d-r)*sin(a),h,(d-r)*cos(a)),
                             (-cos(a),0,sin(a)),t)
            roundbox(x,3.932,3.025,.51,.179,'alloy')
            roundbox(x,4.043,3.025,.196,.503,'iron')
            roundbox(x,1.311,3.025,.664,.101,'charcoal')
            box(x,2.887,2.595,.566,.419,.148,'iron',north='vent')
            side(s,5.422,2.463,3.025,.446,.446,'roundel28')
            rotor('rotor_'+n,x,4.58,3.025,'tilt_'+n,3.346,3)


def helicopter(k):
    if k in ('sh60k','mh225'):
        rescue(k)
    else:
        tandem(k)


REBUILT=('c2','p1','sh60k','mh225','ch47','v22')


def build():
    """Return models and a shared, independent atlas for the six large airframes."""
    with air.fresh_atlas():
        paint()
        models={}
        for k in REBUILT:
            m.bones=[]
            bone('base',parent=None)
            if k in ('c2','p1'):
                transport(k)
            else:
                helicopter(k)
            if k in ('p1','sh60k'):
                # Original clients hide the pilot's shell at first-person distance.
                root=m.bones[0]
                root.update(name='cockpit_shell',parent='airframe')
                for child in m.bones[1:]:
                    if child['parent']=='base':child['parent']='airframe'
                pivot=(0,1.769 if k=='p1' else .497,0)
                m.bones.insert(0,dict(name='airframe',pivot=m.vec(pivot),cubes=[]))
            models[k]=air.finish(k,48 if k in ('c2','p1') else 28)
        return models,m.atlas


def swept_tail(x0,x1,low,high,mat,w,cap=None):
    # Follow the cant of the fin, including both continuous edge caps.
    y0,a,b=low
    y1,c,d=high
    angle=degrees(atan2(x1-x0,y1-y0))
    step=(y1-y0)/28
    for i in range(28):
        f=(i+.5)/28
        fore=a+f*(c-a)
        aft=b+f*(d-b)
        box(x0+(x1-x0)*f,y0+i*step,(fore+aft)/2,w,step*1.24,aft-fore,mat,(0,0,angle))
    for z,u in ((a,c),(b,d)):
        p=np.array((x0,y0,z))
        q=np.array((x1,y1,u))
        oriented(.5*(p+q),(w+.004,.092,np.linalg.norm(q-p)),q-p,(y1-y0,x0-x1,0),mat)
    box(x1,y1,(c+d)*.5,w+.015,.034,d-c+.028,cap or mat,(0,0,angle))
