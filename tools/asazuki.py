"""PLH 35 exterior. All coordinates are before hull_scale, with the bow at -Z."""
from math import cos, sin, pi, hypot, atan2, degrees
from PIL import Image, ImageDraw
from model import box as b, beam, strip, tile, roundbox, dome
from fleet import lettering
from refit import rail

def italic(text,pt):
    def paint(d,w,h):
        src=Image.new('L',(w,h))
        lettering(text,pt,False,255)(ImageDraw.Draw(src),w,h)
        mask=src.transform(src.size,Image.Transform.AFFINE,(1,.18,-.09*h,0,1,0),Image.Resampling.BICUBIC)
        d.bitmap((0,0),mask,fill='#122f58')
    return paint

def paint():
    tile('shadow','#526171',24,24,1,3)
    tile('asazuki','#e8eced',128,46,1,3,italic('PLH35',38))
    tile('plhname','#e8eced',126,33,1,3,lettering('あさづき',28,True,'#142d4b'))
    tile('plhguard','#e8eced',286,40,1,3,italic('JAPAN COAST GUARD',29))
    def deck(d,w,h):
        ink='#fcf8dc'
        for x in range(14,w,12):
            for y in range(13,h,10):d.ellipse((x,y,x+1,y+1),fill='#1d4e48')
        for x in (6,w-7):
            d.line((x,4,x,h-5),fill=ink,width=2)
            for j in range(6,h-5,16):d.line((x, j, x, j+6),fill='#ecad3c',width=3)
        for y in (17,181):d.line((8,y,w-9,y),fill=ink,width=2)
        d.ellipse((17,62,143,134),outline='#ffcf51',width=4)
        d.line((80,3,80,62),fill=ink,width=2)
        d.line((80,134,80,h),fill=ink,width=2)
        for x in (64,96):d.line((x,83,x,113),fill=ink,width=6)
        d.line((64,98,96,98),fill=ink,width=6)
        for x in (20,140):
            for y in (46,150):d.line((x-7,y,x+7,y),fill=ink,width=2)
    tile('plhdeck','#42786c',160,212,2,0,deck)
    # The upper and lower white slots enter the S from opposite edges.
    def mark(s):
        def draw(d,w,h):
            for y in range(h):
                x=31-round(31*y/(h-1))
                lo=x+(23 if y<.68*h else 0)
                hi=x+(46 if y>.32*h else 69)
                for a,c in ((x,lo-6),(lo,hi),(hi+6,x+69)):
                    if a<=c:d.line((a if s>0 else w-1-a,y,c if s>0 else w-1-c,y),fill='#093879')
        return draw
    for s in (-1,1):tile('s'+str(s),'#e8eced',102,96,1,3,mark(s))
    def compass(d,w,h):
        for i in range(8):
            a=i*pi/4
            def p(r,t=0):return (38+r*cos(a+t),38+r*sin(a+t))
            d.polygon([p(0),p(10,-pi/8),p(34 if i%2==0 else 27),p(10,pi/8)],fill='white')
            d.polygon([p(0),p(34 if i%2==0 else 27),p(10,pi/8)],fill='#c3d9e6')
        d.ellipse((31,31,45,45),outline='white',width=2)
    tile('compass','#093879',76,76,1,4,compass)
    tile('seafoam','#437b6d',24,24,1,2)
    tile('ultramarine','#093879',22,22,1,4)
    def chock(d,w,h):
        d.rounded_rectangle((1,2,w-2,h-3),radius=9,fill='#182a39',outline='#b0bdc3',width=2)
        for x in (14,32,50):d.rounded_rectangle((x-4,11,x+4,19),radius=3,fill='#738593')
    tile('chock','#e8eced',64,24,1,0,chock)

def line(p,q,y,spacing=.66):
    n=max(1,round(hypot(p[0]-q[0],p[1]-q[1])/spacing))
    for dy in (.146,.293):strip(p,q,y+dy,.024,.025,'white')
    for i in range(n):
        b(p[0]+(q[0]-p[0])*i/n,y,p[1]+(q[1]-p[1])*i/n,.031,.31,.031,'white')

def stairs(x,y,z,dy,dz):
    for j in range(8):
        b(x,y+j*dy/8,z+(j+.5)*dz/8,.431,dy/8,abs(dz)/8+.035,'pearl',up='seafoam')
    for s in (-1,1):
        u=x+s*.224
        for t in (0,.29):beam((u,y+t,z),(u,y+t+dy,z+dz),.037,'white')
        for f in (0,.5,1):b(u,y+dy*f,z+dz*f,.031,.3,.031,'white')

def winch(x,y,z):
    b(x,y,z,.43,.055,.47,'shadow')
    roundbox(x,y+.051,z,.38,.074,'pearl')
    roundbox(x,y+.125,z,.26,.127,'iron')
    roundbox(x,y+.252,z,.365,.045,'white')

def strake(s,z,r,p,t,rake1,rake2):
    # Run narrow planks down the stem. Resolve the up vector (0,c,-a)
    # and the station tangent projected perpendicular to it into Bedrock XYZ.
    n=round((p-z)*8)
    dx=(t-r)*s
    dz=p-z
    for i in range(n):
        u=(i+.5)/n
        rake=rake1+u*(rake2-rake1)
        scale=hypot(1,rake)
        c,a=1/scale,rake/scale
        span=hypot(dx,dz*c)
        rot=tuple(map(degrees,(atan2(a,dz*c*c/span),atan2(c*dx,hypot(c*dz,a*dx)),atan2(a*dx,c*dz))))
        for low,high,col in ((.51,2.33,'pearl'),(-.91,.51,'rust')):
            y=(high+low)*.5
            length=scale*(high-low)+.009
            b(s*r+u*dx,y-length/2,z+dz*u+(2.33-y)*rake,.103,length,span/n+.003,col,rot)

def hull():
    # Each livery panel occupies its own run of shell plating. No floating decals.
    nodes=[(-13.4,.073),(-12.25,.629),(-10.34,1.261),(-8.85,1.595),
           (-5.21,2.074),(-2.23,2.275),(.06,2.275),(9.14,2.275),(16.21,2.268),
           (23.6,2.22),(27.15,2.031)]
    h=2.33
    for i,((z,r),(p,t)) in enumerate(zip(nodes,nodes[1:])):
        n=max(1,round(abs(t-r)*17))
        for a in range(n):
            u=(a+.5)/n
            zc=z+u*(p-z);w=r+(t-r)*u
            b(0,h-.152,zc,2*w,.152,(p-z)/n,'pearl',up='seafoam')
            if i>=3:
                b(0,.401,zc,2*w-.15,1.791,(p-z)/n,'pearl')
                b(0,-.909,zc,2*w,1.304,(p-z)/n,'rust')
            else:
                u0=(.516,.376,.143,0)
                lo=z+3.24*u0[i]
                hi=p+3.24*u0[i+1]
                b(0,-.909,lo+u*(hi-lo),2*w,.087,(hi-lo)/n,'rust')
        for s in (-1,1):
            def side(lo,hi,mat,x1=r,x2=t,z1=z,z2=p,**kwargs):
                strip((s*x1,z1),(s*x2,z2),lo,hi-lo,.104,mat,**kwargs)
            if i<3:
                angles=(.516,.376,.143,0)
                strake(s,z,r,p,t,angles[i],angles[i+1])
            else:
                side(-.91,.51,'rust')
                if i==5:side(.51,h,'pearl',sides='s'+str(s))
                elif i==6:
                    side(.51,.869,'pearl')
                    side(.869,1.715,'pearl',sides='plhguard')
                    side(1.715,h,'pearl')
                elif i==3:
                    side(.51,1.21,'pearl')
                    side(1.21,1.95,'pearl',sides='asazuki')
                    side(1.95,h,'pearl',sides='plhname')
                else:side(.51,h,'pearl')
            if i<5:
                rise=max(.105,.58-.05*(z+13.4))
                side(h-.006,h+rise,'pearl')
                strip((s*r,z),(s*t,p),h+rise,.043,.133,'white')
                if i in (0,1,3,4):
                    strip((s*(r+(t-r)*.39+.057),z+(p-z)*.39),
                          (s*(r+(t-r)*.66+.057),z+(p-z)*.66),h+rise-.204,.169,.027,'pearl',sides='chock')
                if i<2:line((s*r,z),(s*t,p),h+rise+.042)
            elif i<8:line((s*r,z),(s*t,p),h,1.01)
            else:
                for j in range(4 if i==8 else 2):
                    u=(j+.52)/(4 if i==8 else 2)
                    x=s*(r+(t-r)*u+.052);a=z+(p-z)*u
                    rot=(0,s*degrees(atan2(t-r,p-z)),0)
                    b(x,1.475,a,.066,.505,1.106,'charcoal',rot)
                    for dy in (1.48,1.668,1.87):b(x+s*.039,dy,a,.031,.032,1.118,'white',rot)
                    b(x+s*.039,1.52,a,.032,.429,.056,'white')
    # Close the leading edge, including the cap over the stem.
    for lo,hi,mat in [(-.91,.51,'rust'),(.51,2.33,'pearl')]:
        beam((0,lo,-13.4+.516*(2.33-lo)),(0,hi,-13.4+.516*(2.33-hi)),.132,mat)
    b(0,2.255,-13.388,.197,.676,.099,'pearl')
    b(0,-.89,26.998,4.068,1.4,.29,'rust')
    b(0,.51,27.037,4.066,1.82,.244,'pearl',up='seafoam')
    for s in (-1,1):
        b(s*1.185,1.422,27.173,1.093,.49,.045,'charcoal')
        for y in (1.53,1.74):b(s*1.185,y,27.201,1.106,.041,.037,'white')
        b(s*1.362,1.115,-9.962,.192,.433,.612,'light',(0,s*13,0))
        b(s*1.474,1.161,-9.979,.111,.306,.492,'charcoal',(0,s*13,0))
        beam((s*1.567,1.083,-10.112),(s*1.567,1.759,-9.817),.093,'iron')
        b(s*1.594,1.085,-10.142,.177,.103,.434,'iron',(-21,0,0))
        for z in (-9.6,-8.41):winch(s*.574,h,z)
        for j in range(10):
            b(s*.574,h+.011,-11.13+j*.149,.089 if j%2 else .143,.064,.111,'iron')
        for z in (-7.62,-6.29):
            for t in (-.126,.126):b(s*1.408,h,z+t,.126,.176,.113,'light')
            b(s*1.408,h+.176,z,.213,.044,.483,'white')
        # Cable guides and a low breakwater on the open foredeck.
        strip((0,-6.811),(s*1.274,-6.472),h,.23,.079,'pearl')
        for u in (.27,.64,1.016):
            beam((s*u,h,-6.479+.266*u),(s*u,h+.211,-6.811+.266*u),.044,'light')
        b(s*.618,h,-7.389,.443,.129,.556,'pearl',up='grille')
        b(s*.816,h+.102,-7.389,.058,.074,.484,'light')
        for j in range(3):b(s*.641,h+.005,-4.892+j*.314,.178,.639,.043,'light')
    b(0,h,-12.491,.042,1.103,.042,'light')
    for y in (2.98,3.32):b(0,y,-12.491,.356,.04,.051,'white')

def mast():
    for s in (-1,1):
        for z in (1.218,1.991):
            beam((s*.561,5.912,z),(s*.247,9.713,z),.069,'white')
            for j in range(5):
                y=5.95+.746*j
                beam((s*(.556-j*.062),y,z),(-s*(.494-j*.062),y+.746,z),.036,'white')
        for j in range(5):
            x=s*(.528-.062*j)
            beam((x,5.95+.746*j,1.218),(x,6.696+.746*j,1.991),.041,'light')
        beam((0,8.659,1.382),(s*1.73,9.275,1.382),.059,'pearl')
        b(s*1.842,9.34,1.602,.042,.526,.046,'iron',up='ruby')
        for x in (1.24,1.78):beam((s*x,5.945,1.64),(s*1.63,9.284,1.64),.013,'shadow')
        beam((s*.38,9.32,2),(s*.38,6.459,4.24),.014,'shadow')
        b(s*.867,9.327,1.581,.028,1.615,.028,'iron')
    for y,w in [(6.658,1.842),(7.966,1.614),(9.277,3.916)]:
        b(0,y,1.598,w,.077,1.024,'white',up='light')
        line((-w/2,1.094),(w/2,1.094),y+.077,.46)
        for s in (-1,1):line((s*w/2,1.094),(s*w/2,2.1),y+.077)
    for y,w in [(7.18,1.137),(8.496,1.462),(9.842,1.481),(10.391,1.056)]:
        b(0,y-.32,1.259,.156,.326,.563,'pearl')
        b(0,y,1.047,w,.079,.135,'white')
    b(0,9.362,1.496,.109,1.199,.134,'white')
    b(0,10.481,1.496,.047,.761,.052,'iron',up='ruby')

def wheelhouse():
    for y,w,z,l in [(2.33,3.751,2.559,10.942),(3.54,3.417,1.917,8.72)]:
        b(0,y,z,w,1.21,l,'pearl')
        b(0,y+1.154,z,w+.38,.088,l+.36,'white',up='seafoam')
        for s in (-1,1):
            x=s*(w/2+.021)
            for j in range(6):
                b(x,y+.639,z-l/2+1.17+j*.847,.052,.19,.312,'iron',sides='window')
            b(x,y+.086,z-l/2+.44,.082,.923,.447,'pearl',sides='door')
            line((x+s*.147,z-l/2),(x+s*.147,z+l/2),y+1.242,.856)
            for j in range(3):b(x,y+.297,z+l/2-.56-.721*j,.074,.656,.552,'pearl',sides='vent')
            b(s*1.418,y+.59,z-l/2-.033,.142,.132,.045,'shadow')
    for j in range(4):b(0,2.33+.155*j,-4.528,2.44-j*.196,.155,2.253-j*.176,'pearl',up='seafoam')
    b(0,2.95,-4.63,1.146,.106,1.071,'white',up='vent')
    for s in (-1,1):
        b(s*.984,2.481,-4.39,.074,.739,.074,'white')
        b(s*.984,3.018,-4.39,.149,.155,.144,'light')
    for s in (-1,1):
        stairs(s*1.389,2.33,-4.613,1.242,1.467)
        stairs(s*1.072,3.572,-3.094,1.21,1.372)
        b(s*1.073,4.647,-2.157,.547,.135,.902,'white',up='seafoam')
    # Cut-back corners, single sloped glazing band, rain brow, wing platforms.
    b(0,4.782,-.062,3.198,.579,3.251,'pearl')
    b(0,5.361,-.054,3.223,.452,3.266,'charcoal')
    b(0,5.813,-.075,3.436,.113,3.569,'white',up='seafoam')
    for j in range(-5,6):
        b(j*.286,5.362,-1.723,.268,.434,.075,'wind',(12,0,0))
        b(j*.286,5.581,-1.79,.278,.032,.071,'white')
    for s in (-1,1):
        b(s*1.774,4.783,-.018,.78,.321,2.272,'white',up='seafoam')
        b(s*1.793,4.721,-.009,.486,.154,1.899,'light',(0,0,s*23))
        b(s*1.835,5.105,.123,.484,.243,1.522,'pearl')
        b(s*1.835,5.348,.123,.49,.473,1.542,'charcoal')
        b(s*1.844,5.809,.113,.614,.117,1.676,'white',up='seafoam')
        for j in range(5):b(s*2.092,5.367,-.477+j*.299,.062,.398,.265,'wind',(0,0,s*10))
        strip((s*1.58,-1.667),(s*2.056,-.639),5.339,.459,.084,'wind')
        strip((s*1.58,-1.667),(s*2.056,-.639),5.821,.105,.146,'white')
        b(s*2.137,5.213,-.557,.092,.09,.176,'green' if s<0 else 'ruby')
        line((s*1.636,-1.771),(s*1.636,1.568),5.926)
        dome(s*1.151,5.926,1.031,.669)
        b(s*1.247,5.926,-1.067,.221,.234,.233,'pearl')
        b(s*1.247,6.16,-1.067,.254,.227,.337,'white',north='fan')
        for j in range(3):b(s*(.42+j*.237),5.93,-.452,.027,.911+.248*j,.025,'iron')
    line((-1.632,-1.766),(1.632,-1.766),5.926,.467)
    # Leave the lookout and its forward sightline clear, with the radar aft.
    b(0,5.926,0,.736,.40,.625,'white',up='seafoam')
    b(0,5.927,.743,.603,.371,.594,'pearl')
    dome(0,6.298,.743,.527)
    mast()

def davit(s,z,enclosed):
    x=s*1.98;y=3.582
    for dz in (-.91,.91):
        u=z+dz
        b(s*1.774,y-.09,u,.111,1.068,.121,'white')
        beam((s*1.774,y+.904,u),(s*1.92,y+1.244,u),.101,'white')
        b(s*2.016,y+1.188,u,.417,.109,.124,'white')
        b(s*2.102,y+.532,u,.026,.659,.029,'shadow')
        b(x,y-.014,u,.791,.08,.134,'shadow')
    mat='orange' if enclosed else 'pearl'
    for j in range(11):
        f=(j+.5)/11
        w=.731*sin(pi*f)**.43
        b(x,y+.061,z+(f-.5)*2.889,w,.307,.263,mat,up='shadow')
        if enclosed:b(x,y+.368,z+(f-.5)*2.889,w*.93,.379*sin(pi*f),.263,mat)
    b(x,y+.302,z,.762,.078,2.116,'iron')
    b(x,y+.387,z-.226,.63,.314,1.141,'white',sides='wind',north='wind')
    b(x,y+.701,z-.226,.656,.089,1.171,mat)

def aft():
    # Raised black exhaust lip with a white keyline over the blue compass panel.
    b(0,4.782,4.498,1.872,1.064,2.355,'pearl',sides='grille')
    b(0,5.846,4.498,1.727,1.134,2.156,'ultramarine')
    for s in (-1,1):
        b(s*.87,5.863,4.498,.021,1.094,1.145,'ultramarine',sides='compass')
        for dz in (-.499,.499):roundbox(s*.412,7.377,4.498+dz,.661,.219,'charcoal')
    b(0,6.98,4.498,1.783,.141,2.19,'white')
    b(0,7.121,4.498,1.914,.293,2.332,'charcoal',up='grille')
    b(0,2.33,9.081,2.431,1.612,3.839,'pearl',up='seafoam')
    for s in (-1,1):
        line((s*1.222,8.125),(s*1.222,10.797),3.942)
        b(s*1.217,2.493,9.65,.082,.739,.439,'pearl',sides='door')
        for i in range(4):
            b(s*1.891,2.481,1.289+i*.689,.098,.152,.413,'light')
        b(s*2.248,2.586,1.826,.082,.328,.307,'pearl',sides='fan')
    for s in (-1,1):
        davit(s,6.269,True)
        davit(s,9.416,False)
        for j in range(4):
            z=3.076+j*.644
            b(s*1.694,4.782,z,.453,.317,.486,'pearl')
            for t in (-.152,.152):b(s*1.698,4.79,z+t,.476,.324,.042,'light')
        for z in (8.32,9.61,10.92):winch(s*1.748,2.33,z)
    b(0,2.33,13.521,3.979,2.829,5.495,'pearl')
    b(0,5.159,13.521,4.162,.114,5.658,'white',up='seafoam')
    for s in (-1,1):
        line((s*2.037,10.719),(s*2.037,16.313),5.273)
        for j in range(7):
            z=11.245+.698*j
            b(s*2,4.692,z,.052,.193,.308,'pearl',sides='window')
            b(s*2.029,5.006,z,.132,.165,.061,'white',(0,0,s*28))
        for z in (11.526,13.281):b(s*2.002,3.901,z,.063,.39,1.17,'pearl',sides='vent')
        b(s*2.006,2.437,15.585,.074,.913,.523,'pearl',sides='door')
        b(s*.844,2.382,16.307,1.58,2.58,.12,'iron',south='rollup')
        b(s*1.785,4.633,16.378,.206,.131,.16,'gold')
        b(s*1.798,2.321,16.487,.228,.171,.454,'white')
        for j in range(12):
            z=16.784+j*.844
            b(s*2.063,2.347,z,.081,.053,.167,'gold' if j%2 else 'white')
            strip((s*2.022,z),(s*2.229,z),2.269,.049,.071,'light')
        b(s*2.21,2.197,21.62,.279,.054,9.994,'light',up='grille')
        line((s*1.114,11.241),(s*1.114,13.784),5.847)
    b(0,5.273,12.516,1.812,.478,2.119,'pearl',sides='vent')
    b(0,5.751,12.516,2.316,.096,2.693,'white',up='seafoam')
    dome(0,5.847,12.563,.832)
    b(0,5.277,15.569,2.393,.361,.732,'pearl',south='wind')
    b(0,5.638,15.569,2.537,.092,.786,'white')
    b(0,2.331,21.81,3.974,.049,9.46,'tar',up='plhdeck')
    b(-1.92,2.33,26.95,.053,1.326,.051,'white')
    b(-1.92,3.099,27.296,.034,.452,.69,'white',sides='flag_skin')

def model(k):
    hull()
    wheelhouse()
    aft()
