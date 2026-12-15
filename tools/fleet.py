"""Other members of the fleet, in the same coordinate system as Shiranami."""
from math import sin, cos, radians, pi, degrees, atan2, hypot
from pathlib import Path
from PIL import ImageFont
import model as m
from model import tile, bone, vec, box, strip, beam, rail, roundbox, dome
from scale import resize

# Atago hull 44.901 blocks / 165 m. Exclude flag and fenders from PL93 dimensions.
PL_SCALE=44.901/165
PL_FACTORS=(11.5*PL_SCALE/3.506,.825,96*PL_SCALE/28.536)
PL_HELM=.36+(4.955-.36)*PL_FACTORS[1]

def stencil(label, ink, offset=0):
    digits={'0':'111101101101111','1':'010110010010111','2':'111001111100111',
            '3':'111001111001111','4':'101101111001001','6':'111100111101111',
            '7':'111001010010010','8':'111101111101111','9':'111101111001111'}
    def draw(d,w,h):
        for n,c in enumerate(label):
            for i,p in enumerate(digits[c]):
                if p=='1':
                    x,y=offset+4+24*n+(i%3)*6,5+(i//3)*6
                    d.rectangle((x,y,x+5,y+5),fill=ink)
    return draw

def rubber(d,w,h):
    for y in range(0,h,12):
        for x in range((y//12%2)*9-18,w,18):
            d.rectangle((x,y,x+17,y+11),outline='#303a43')
            d.point((x+2,y+2),fill='#54626b')
def paintdeck(n):
    # Five contiguous deck panels, looking aft from the bow. Keep the
    # centreline and edge stripes on the same surface as the deck paint.
    def draw(d,w,h):
        white='#f3f3e9'
        amber='#f5bd37'
        cx,cy=99,h//2
        for x in range(3,w,7):
            for y in range(3,h,7):
                d.point((x,y),fill='#2a353b')
                d.point((x+1,y+1),fill='#73808a')
        for x in (4,48,149):
            d.line((x,0,x,h),fill=white,width=2)
        for x in (8,44,145):
            for y in range(0,h,9):
                d.line((x-1,y,x+1,y+4),fill='#ccd0ce',width=2)
        for x in (63,135):
            d.line((x,0,x,h),fill='#d2d7d2')
        for y in (8,35,137,164):
            for x in (49,140):
                d.line((x,y,x+8,y),fill=white,width=2)
        # Painted alignment bars, a broken ring, an individual spot number.
        for start_angle in (8,98,188,278):
            d.arc((cx-28,cy-28,cx+28,cy+28),start_angle,start_angle+74,fill=white,width=2)
        for x in (cx-17,cx+17):
            d.line((x,cy-9,x,cy+9),fill=white,width=3)
        d.line((cx-45,cy,cx+45,cy),fill=white,width=2)
        for y in (cy-17,cy+17):
            d.line((cx-10,y,cx+10,y),fill=white,width=2)
        d.line((cx,0,cx,h),fill=amber,width=3)
        for dy in range(0,h,29):
            d.rectangle((cx-7,dy,cx-5,dy+11),fill=white)
        font=next(iter(Path('/System/Library/Fonts/Supplemental').glob('Arial Bold.ttf')),
                  '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
        d.text((58,cy-13),str(n),anchor='mm',font=ImageFont.truetype(str(font),14),fill=white)
    return draw

def elevator(d,w,h):
    d.rectangle((0,0,w-1,h-1),outline='#253241',width=5)
    d.rectangle((6,6,w-7,h-7),outline='#c8c9bf',width=2)
    for x in range(12,w-10,16):
        for y in range(12,h-10,16):d.ellipse((x,y,x+2,y+2),fill='#253343')
    for x in range(10,w-8,14):
        for y in (0,h-6):d.line((x,y,x+5,y+5),fill='#ffc454',width=4)
    for x in (18,w-18):
        for y in (19,h-19):
            d.line((x,y,x,y+(16 if y==19 else -16)),fill='white',width=3)
            d.line((x,y,x+(16 if x==18 else -16),y),fill='white',width=3)

tile('rubber','#313d47',144,48,3,9,rubber)
# Uniform caps avoid competing grain patterns at the ends of the radial strips.
tile('forecap','#26313b',16,16,0)
tile('aftcap','#323e49',16,16,0)
tile('slate','#374755')
tile('graphite','#1c252d')
tile('brass','#bc8440')
tile('ice','#e2eeee',64,48,2,16)
tile('stripe','#0273a6')
tile('subno','#263039',76,40,2,4,stencil('603','#d9d9c9'))
tile('cno','#8696a4',76,40,2,6,stencil('183','#f9f7ea'))

tile('lift','#505b65',160,192,2,0,elevator)
tile('deckno','#495660',76,40,2,0,stencil('83','#f5f4e8',12))
tile('panel','#1b303c',64,32,2,0,m.vents)
tile('walk','#44515b',32,128,3,0,lambda d,w,h: [d.line((i,0,i,h),fill='#aab0a9') for i in (1,30)])

def lettering(label,size,jp=False,ink='#17345d'):
    def draw(d,w,h):
        fonts=Path('/System/Library/Fonts')
        paths=sorted(fonts.glob('*角* W6.ttc')) if jp else [fonts/'Supplemental/Arial Bold.ttf']
        paths+=[Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc' if jp else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')]
        font_path=next(path for path in paths if path.exists())
        for pt in range(size,5,-1):
            f=ImageFont.truetype(str(font_path),pt)
            x,y,r,b=d.textbbox((0,0),label,font=f)
            if r-x<w-6 and b-y<h-4:break
        d.text(((w-r-x)//2,(h-y-b)//2),label,font=f,fill=ink)
    return draw

def jcg_deck(d,w,h):
    cx,cy=w//2,h//2
    d.rectangle((6,7,w-7,h-8),outline='#ecede3',width=3)
    for s in (-1,1):
        d.line((cx,cy+s*61,cx,cy+s*105),fill='#fdfce8',width=3)
        d.line((cx+16*s,cy-24,cx+16*s,cy+24),fill='#fdfce8',width=7)
        for y in range(15,h-15,17):
            d.line((cx+s*63,y,cx+s*63,y+9),fill='#ffc444',width=3)
    d.line((cx-16,cy,cx+16,cy),fill='#fdfce8',width=7)
    d.ellipse((cx-54,cy-54,cx+54,cy+54),outline='#ffce56',width=5)
def ports(d,w,h):
    for x in range(9,w-9,22):
        d.rounded_rectangle((x,10,x+11,19),radius=2,fill='#233446',outline='#708697')
        d.line((x+2,12,x+9,12),fill='#4b7987')
tile('plfloor','#6e898d')
tile('pno','#e2eeee',132,48,2,16,lettering('PL93',29))
tile('jcg','#e2eeee',264,36,1,5,lettering('JAPAN COAST GUARD',27))
tile('jcg_jp','#e2eeee',157,56,2,6,lettering('海上保安庁',34,True))
# Uniform paint avoids repeated vertical gradients across narrow bow sections.
tile('plskin','#e2eeee',98,42,2,4,lambda d,w,h: d.rectangle((0,0,w-1,h-1),fill='#e2eeee'))
tile('ports','#e2eeee',108,32,1,8,ports)
tile('pldeck','#44766b',144,230,3,0,jcg_deck)

# Reuse the open space below the lettering in the existing 1024px atlas.
saved_row=m.tx,m.ty,m.row
m.tx,m.ty,m.row=0,810,0
for n in range(1,6):
    tile('landing'+str(n),'#495660',154,172,2,0,paintdeck(n))
m.tx,m.ty,m.row=0,378,0
tile('izfloor','#495660',48,48,2,0)
tile('izside','#8696a4',48,48,1,6)
tile('funnel','#252f37',72,42,1,4,lambda d,w,h:[d.line((3,y,w-4,y),fill='#101920',width=3) for y in range(3,h,6)])
tile('hinomaru','#cbd4d9',32,32,0,0,lambda d,w,h:d.ellipse((4,4,27,27),fill='#af343d'))
tile('izliftline','#47515d',64,24,0,0,lambda d,w,h:[d.line((x,0,x+12,h),fill='#e8c953',width=6) for x in range(-16,w,16)])
tile('izstern','#8696a4',122,34,1,4,lettering('いずも',26,True,'#f4f4e9'))
m.tx,m.ty,m.row=saved_row
# Check the six-pixel anti-bleed margins as well as the UV rectangles.
for i,(key,(x,y,w,h)) in enumerate(m.tiles.items()):
    for other,(a,b,u,v) in list(m.tiles.items())[:i]:
        assert x+w+2*m.PAD<=a or a+u+2*m.PAD<=x or y+h+2*m.PAD<=b or b+v+2*m.PAD<=y,(key,other)
original_bones=m.bones

def start(tail,front):
    m.bones=[]
    bone('ship',parent=None)
    m.group['locators']={k:vec((a*x,y,z)) for (x,y,z),keys in [(tail,('port','starboard')),(front,('bow_left','bow_right'))] for a,k in zip((1,-1),keys)}

def end(key,bounds):
    geo=m.geometry()
    geo['minecraft:geometry'][0]['description'].update(identifier='geometry.realship.'+key,
        visible_bounds_width=bounds,visible_bounds_height=22,visible_bounds_offset=[0,4,0])
    m.bones=original_bones
    m.group=original_bones[-1]
    return geo

def flag(x,y,z):
    box(x,y,z,.062,1.51,.062,'steel')
    box(x,y+1.51,z,.08,.08,.08,'gold')
    bone('ensign',(x,y+1.05,z))
    box(x,y+.83,z+.47,.032,.63,.94,'white',sides='flag')

def helm(xs,y):
    for x in xs:
        box(x,y,0,.59,.16,.58,'black')
        box(x,y+.16,.28,.59,.45,.1,'dark')
        box(x,y,-.74,.68,.53,.3,'shadow',south='glass2',up='black')

def kuroshio():
    start((.41,.46,15.41),(1.32,.46,-8.62))
    # Longitudinal sections of a rounded, sixteen-sided pressure hull.
    nose=[(-10.45+3.25*(1-cos(i*pi/24)),max(.06,1.82*sin(i*pi/24))) for i in range(13)]
    tail=[(7.4+i*.57,1.82*(1-(i/14)**1.38)**1.21+.018) for i in range(1,14)]
    stations=nose+[(-3.2,1.83),(1.8,1.835),(7.4,1.82)]+tail
    for j,((a,p),(b,q)) in enumerate(zip(stations,stations[1:])):
        r=.5*(p+q)
        for k in range(8):
            mat='graphite' if j<5 or j>=26 else 'rubber'
            box(0,-.11-r,(a+b)/2,2*r*.19891,r*2,b-a+0.00055*k,mat,(0,0,22.5*k),
                north='forecap' if j<15 else '',south='aftcap' if j>=13 else '')
    bone('casing')
    for z,w,length,y in [(-7.44,.76,1.1,1.804),(-5.5,1.05,2.8,1.837),(-.4,1.29,7.4,1.87),
                         (5.2,1.17,3.8,1.87),(7.6,.97,1,1.794),(8.59,.75,1,1.67)]:
        box(0,y-.26,z,w,.26,length,'graphite',up='walk')
    for side in (-1,1):
        for i in range(21):
            box(side*1.50,.934,i*.67-6.76,.065,.093,.42,'graphite',(0,0,-side*37))
        for z in (-5.8,4.8):
            box(side*.37,1.83,z,.16,.13,.34,'black')
        # Contrasting deck rescue markers.
        for z in (-3.14,6.83):
            box(side*.5,1.865,z,.056,.05,.5,'gold')
    for z in (-3.14,6.83):
        roundbox(0,1.87,z,.82,.08,'gold')
        roundbox(0,1.95,z,.68,.085,'graphite')
        box(0,2.035,z,.46,.04,.07,'light')
    bone('sail')
    for z,w,length,h in [(-1.78,.58,.47,2.06),(-1.39,.98,.5,2.34),(-.28,1.25,1.87,2.52),
                         (.94,1.12,.61,2.4),(1.49,.93,.51,2.12),(1.95,.72,.44,1.57),(2.42,.48,.51,.87)]:
        box(0,1.76,z,w,h,length,'graphite',up='slate')
    for s in (-1,1):
        strip((s*.275,-1.999),(s*.624,-1.18),1.79,2.08,.14,'black')
        box(s*.63,3.39,-.31,.04,.625,1.18,'black',sides='subno')
        box(s*.64,3.23,-.33,.05,.048,1.68,'shadow')
        box(s*.64,4.05,-.12,.07,.092,.96,'black',sides='glass3')
        box(s*.59,3.86,1,.095,.09,.24,'ruby' if s>0 else 'green')
        box(s*1.21,2.79,.07,1.36,.138,1.04,'graphite',up='slate')
        box(s*2.08,2.803,.14,.42,.106,.81,'graphite')
        for i in range(6):
            box(s*.578,2.02+i*.22,.99,.073,.035,.29,'shadow')
    box(0,3.8,-1.665,.89,.24,.13,'black',north='glass3')
    helm([0],4.28)
    for x,z,w,y,mat in [(-.37,1.27,.13,5.95,'dark'),(.33,1.49,.155,5.35,'black'),(0,1.07,.14,6.37,'steel')]:
        box(x,3.84,z,w,y-3.84,w,mat)
        box(x,y-.19,z,w+.08,.23,w+.06,'graphite',north='glass2')
        box(x,y+.04,z,w,.06,w,'light')
    bone('tail')
    for ang in (45,-45):
        box(0,-2.25,12.98,.156,4.28,1.04,'graphite',(0,0,ang))
        box(0,-1.66,12.19,.19,3.1,.56,'black',(0,0,ang))
    box(0,-.44,15,.36,.36,.98,'dark')
    bone('screw',(0,-.29,15.44))
    for i in range(7):
        angle=i*360/7
        box(.33*sin(radians(angle)),-.29+.33*cos(radians(angle))-.29,15.44,.19,.58,.087,'brass',(0,0,angle+17))
    box(0,-.41,15.53,.24,.24,.22,'brass')
    return end('kuroshio',36)

def surface(nodes,cx,y,mat,cap,*,forebody=False):
    for k,((a,wa),(b,wb)) in enumerate(zip(nodes,nodes[1:])):
        steps=max(1,round(abs(wb-wa)*5))
        for j in range(steps):
            w=wa+(wb-wa)*(j+.5)/steps
            z=a+(b-a)*(j+.5)/steps
            box(cx,-.78,z,max(.15,1.6*w),1.15,(b-a)/steps,'red',down='keel')
            box(cx,.36,z,max(.18,2*w-.24),y-.36,(b-a)/steps,mat,up=cap)
        for s in (-1,1):
            def line(d):
                return (cx+s*(wa-d),a),(cx+s*(wb-d),b)
            strip(*line(.12),.15,.426,.31,'boot')
            strip(*line(.122),.576,y-.623,.31,mat,sides='pno' if forebody and k==0 else mat,up=cap)
            if not forebody or k>=2:
                strip(*line(.044),y-.024,.069,.14,'light')
    ends=[(nodes[-1][0]+.0315,nodes[-1][1])]
    if not forebody:ends.insert(0,(nodes[0][0]-.0315,nodes[0][1]))
    for z,w in ends:
        box(cx,.19,z,2*w,.394,.063,'boot')
        box(cx,.584,z,2*w,y-.588,.063,mat,up=cap)

def pl_bow():
    """PL93 forebody, meeting the parallel hull at the forward number panel."""
    # Rake the stem from the boot stripe up to the raised foredeck.
    def stem(y):
        return -9.065-.58*(y-.36)
    seam=-8.10
    for low,high,steps,mat in [(-.78,.15,6,'red'),(.15,.576,5,'boot'),(.576,2.244,24,'plskin')]:
        for j in range(steps):
            y=low+j*(high-low)/steps
            h=(high-low)/steps
            tip=stem(y+.5*h)
            # A narrow spine and two thin, angled shells form each waterline.
            # The shells overlap the number panel just inside its forward edge.
            x=.679 if low>=0 else .48+.199*(j+1)/steps
            for s in (-1,1):
                strip((s*.006,tip+.025),(s*x,seam+.015),y,h,.174,mat)
    # One diagonal edge smooths the steps, including when viewed in profile.
    for a,b,mat in [(-.65,.15,'red'),(.15,.576,'boot'),(.576,2.259,'plskin')]:
        beam((0,a,stem(a)),(0,b,stem(b)),.16,mat)
    # Tapered deck infill under the cap rail. Keep all panel edges inside the hull.
    for i in range(10):
        z=-9.90+i*.19
        box(0,1.825,z,.091+i*.131,.115,.19,'ice',up='plfloor')
    box(0,1.863,-8.149,1.281,.076,.131,'ice',up='plfloor')
    # A shallow sheer line, continuous cap rails and open stanchions.
    stations=[(-10.242,.046,2.302),(-8.10,.74,2.128),(-5.4,1.29,2.005),(-2.3,1.64,1.985)]
    for s in (-1,1):
        for (z,x,y),(end,w,top) in zip(stations,stations[1:]):
            def line(dy,h,t,paint,inset=0):
                dx,dz=s*(w-x),end-z
                run=hypot(dx,dz)
                box(s*((w+x)/2-inset),(y+top-h)/2+dy,(z+end)/2,t,h,hypot(run,top-y),
                    paint,(degrees(atan2(top-y,run)),degrees(atan2(dx,dz)),0))
            depth=.341 if z < -9 else (.256 if z < -7 else .15)
            line(-depth/2,depth,.146,'ice',.019)
            line(-.012,.043,.144,'light',.015)
            for dy in (.151,.305):
                line(dy,.025,.028,'light',.04)
            posts=round((end-z)/.52)
            for n in range(posts):
                f=n/posts
                box(s*(x+(w-x)*f-.04),y+(top-y)*f-.004,z+(end-z)*f,.029,.321,.029,'light')
        box(s*1.6,1.974,-2.30,.03,.344,.031,'light')
        # A short, low guide at the waterline, ending at the angled stem.
        strip((s*.083,stem(.599)-.016),(s*.796,seam+.009),.575,.046,.034,'stripe')
        # Fairleads set into the forward shoulder, each with a dark recess.
        for dx,dy,width,height,depth,paint in [(0,0,.064,.208,.32,'light'),(.026,.008,.051,.139,.235,'boot')]:
            box(s*(.706+dx),1.566+dy,-8.263,width,height,depth,paint,(0,s*22.0,0))
        box(s*.74,1.523,-8.22,.067,.085,.227,'steel',(0,s*22.0,0))
        # Guide tracks and paired deck fittings.
        strip((s*.126,-9.698),(s*.459,-7.63),1.941,.034,.065,'shadow')
        box(s*.269,1.94,-8.517,.281,.068,.359,'light',up='steel')
        for dz in (-.087,.087):
            box(s*.269,2.008,-8.517+dz,.096,.118,.094,'dark')
            box(s*.269,2.126,-8.517+dz,.126,.024,.117,'light')
        roundbox(s*.45,1.94,-7.45,.29,.182,'white')
        box(s*.48,2.122,-7.45,.21,.068,.21,'dark')
    box(0,2.193,-10.228,.145,.11,.17,'light')
    box(0,2.302,-10.235,.05,.318,.037,'light')
    box(0,1.94,-9.801,.074,1.023,.073,'light')
    box(0,2.937,-9.801,.101,.122,.104,'white')
    box(0,2.609,-9.801,.345,.045,.066,'steel')

def hayate():
    # PL93. Keep the old entity key so existing boats take on the refit.
    start((1.34,.46,18.21),(.71,.46,-8.03))
    nodes=[(-8.10,.74),(-5.4,1.29),(-2.3,1.64),(.25,1.72),
           (7.29,1.72),(11.32,1.71),(15.67,1.65),(18.16,1.54)]
    surface(nodes,0,1.94,'ice','plfloor',forebody=True)
    pl_bow()
    for s in (-1,1):
        for i,((a,x),(b,w)) in enumerate(zip(nodes,nodes[1:])):
            if 2<=i<5: rail((x*s,a),(w*s,b),1.985)
            if i>=5:
                strip((s*x,a),(s*w,b),1.86,.125,.21,'shadow',up='vent')
            strip((s*(x+.044),a),(s*(w+.044),b),.573,.047,.032,'stripe')
        # Three parallel Japan Coast Guard slashes, then the bilingual wordmark.
        for j in range(3):
            box(s*1.77,.69,.85+.438*j,.069,1.242,.31,'stripe',(-24,0,0))
        box(s*1.762,1.064,4.85,.064,.46,4.28,'ice',sides='jcg')
        box(s*1.752,1.62,4.88,.061,.194,4.23,'ice',sides='ports')
        for a,b,x,w in [(7.85,10.52,1.718,1.712),(12.26,15.5,1.697,1.653)]:
            strip((s*(x+.05),a),(s*(w+.05),b),1.1,.44,.055,'ice',sides='ports')
        for z in (-3.27,2.452,7.344,10.944,12.1,16.37):
            x=1.626 if z<0 else 1.8 if z<12 else 1.728
            box(s*x,.99,z,.107,.64,.155,'boot')
        for z in (-6.77,-3.43,9.81):
            x=.65 if z<-6 else 1.29
            box(s*x,1.94,z,.236,.1,.382,'white')
            for dz in (-.113,.113): box(s*x,2.04,z+dz,.106,.14,.104,'dark')
    # Foredeck machinery, a stepped breakwater, raised accommodation deck.
    roundbox(0,1.94,-5.82,1.22,.19,'steel')
    roundbox(0,2.13,-5.82,.94,.31,'ice')
    box(0,2.44,-5.74,.736,.415,.77,'ice',north='panel',up='white')
    box(0,2.855,-5.69,.59,.078,.577,'white')
    box(0,1.94,-4.331,1.08,.098,.662,'light',up='hatch')
    for s in (-1,1):
        strip((0,-3.855),(s*1.32,-3.28),1.94,.347,.074,'ice')
        for r in (.44,.88,1.14):
            beam((r*s,1.94,-3.38+r*.44),(r*s,2.27,-3.84+r*.44),.054,'light')
    bone('house')
    box(0,1.94,2.22,2.68,1.088,9.04,'ice',sides='ports',up='plfloor')
    for s in (-1,1):
        for z in (-1.81,.45,2.37,4.42,6.122):
            box(1.359*s,2.021,z,.118,.079,.244,'light')
        beam((s*.297,2.656,10.645),(s*.297,4.22,10.645),.079,'ice')
        box(s*.297,4.22,10.645,.148,.109,.142,'ruby' if s>0 else 'green')
    box(0,1.94,-2.43,1.72,1.088,.63,'ice',north='ports')
    box(0,3.028,.65,2.24,1.025,5.54,'ice',sides='ports',north='ports')
    box(0,3.028,4.69,2.104,.778,2.54,'white',sides='vent',up='plfloor')
    for s in (-1,1):
        strip((s*.82,-2.7),(s*1.313,-2.251),1.94,1.076,.11,'ice')
        box(s*1.38,2.06,3.85,.092,.83,2.465,'ice',sides='jcg_jp')
        for z in (-1.51,1.034,5.98):
            box(1.372*s,1.94,z,.082,.88,.42,'ice',sides='door')
        box(1.32*s,2.966,1.88,.374,.087,8.33,'ice',up='plfloor')
        rail((1.48*s,-2.21),(1.48*s,5.991),3.053)
        for z in (-1.87,-.4,1.61,3.47,5.6):
            beam((s*1.31,2.71,z),(s*1.48,2.977,z),.057,'light')
        box(1.145*s,3.055,1.27,.094,.881,.51,'ice',sides='door')
        box(1.527*s,3.086,.65,.052,.362,.362,'',sides='life')
        box(1.527*s,3.086,5.26,.052,.362,.362,'',sides='life')
    # Glazed wheelhouse with faceted corners, visor, bridge wings and roof console.
    box(0,4.053,-.42,2.97,.171,3.5,'white',up='plfloor')
    box(0,4.224,-.264,2.532,.58,2.66,'ice',sides='glass5')
    box(0,4.208,-1.773,1.94,.625,.398,'ice',(9,0,0),north='glass7')
    for s in (-1,1):
        strip((s*.921,-1.925),(s*1.248,-1.54),4.224,.58,.124,'ice',sides='glass2')
        box(s*1.388,4.224,-.28,.284,.29,1.765,'ice',up='dark')
        box(s*1.54,4.403,-.976,.127,.115,.24,'ruby' if s>0 else 'green')
        box(s*1.43,4.66,.68,.071,1.43,.071,'steel')
        box(s*1.43,6.09,.68,.04,.59,.04,'boot')
        rail((s*1.32,-2.002),(s*1.32,1.079),4.955)
        box(s*1.101,4.955,-1.453,.21,.22,.25,'ice')
        box(s*1.101,5.175,-1.453,.261,.209,.298,'white',north='glass2')
        box(s*1.002,4.845,1.617,.25,.526,.254,'steel')
        dome(s*1.002,5.371,1.617,.58)
    box(0,4.804,-.426,2.813,.151,3.31,'ice',up='plfloor')
    rail((-1.32,-2.041),(1.32,-2.041),4.955)
    bone('tower')
    box(0,4.053,1.882,1.44,.792,1.582,'ice',sides='vent')
    for s in (-1,1):
        beam((s*.57,4.845,1.997),(s*.101,8.983,1.997),.134,'white')
        for i in range(3):
            beam((s*(.53-i*.115),5.218+i,1.997),(-s*(.417-i*.115),6.218+i,1.997),.064,'light')
        beam((s*.41,5.932,1.997),(s*1.46,6.65,1.997),.073,'white')
        for x,y,h in [(1.46,6.65,.93),(.88,7.81,1.075),(.52,8.83,.64)]:
            box(s*x,y,1.99,.052,h,.053,'boot')
            box(s*x,y+h,1.99,.072,.124,.072,'white')
    for y,w in [(6.642,3.188),(7.79,2.21),(8.799,1.21)]:
        box(0,y,1.99,w,.12,.29,'ice',up='light')
    beam((0,4.84,2.509),(0,8.82,2.019),.165,'steel')
    box(0,6.646,1.541,.51,.12,1.03,'light')
    box(0,6.766,1.178,.206,.213,.206,'dark')
    box(0,7.791,2.307,.35,.124,.906,'ice')
    box(0,7.915,2.645,1.573,.13,.168,'white')
    box(0,8.919,1.99,.141,.944,.141,'light')
    box(0,9.863,1.99,.179,.119,.17,'ruby')
    bone('scanner',(0,6.98,1.178),'tower')
    box(0,6.98,1.178,1.914,.14,.167,'white')
    bone('launches')
    # Twin white exhausts with dark caps, an open work deck and boat cradles.
    for s in (-1,1):
        box(s*.698,3.803,4.92,.724,1.28,1.36,'ice',(-8,0,0),sides='vent')
        box(s*.698,5.002,5.03,.788,.382,1.38,'boot',up='black')
        box(s*.698,5.384,5.03,.505,.098,.943,'black',up='panel')
        for z in (3.46,4.022):
            box(s*1.265,3.814,z,.656,.314,.324,'white',sides='light')
            box(s*1.265,3.805,z,.091,.335,.34,'shadow')
        for z in (7.01,9.36):
            box(.941*s,1.94,z,1.077,.347,.14,'light')
            beam((.361*s,1.94,z),(.361*s,3.52,z),.103,'ice')
            beam((.361*s,3.52,z),(1.221*s,3.909,z),.135,'ice')
            box(1.182*s,2.61,z,.033,1.243,.033,'rope')
        x=1.059*s
        box(x,2.287,8.175,.992,.34,2.952,'orange',up='boot')
        box(x,2.319,6.574,.609,.265,.25,'orange')
        box(x,2.627,7.964,.808,.453,1.238,'ice',sides='glass3',north='glass2')
        box(x,3.08,7.964,.856,.067,1.39,'white')
        box(x,2.628,9.562,.332,.305,.289,'dark')
    box(0,1.94,10.552,2.467,.719,.865,'ice',south='ports',up='plfloor')
    box(0,2.659,10.49,.926,.441,.597,'ice',south='glass3')
    bone('landing')
    box(0,1.94,14.914,3.192,.107,6.123,'steel',up='pldeck')
    for s in (-1,1):
        for z in (12.13,13.58,14.92,16.32,17.71):
            box(1.545*s,2.047,z,.114,.048,.102,'gold')
        strip((1.61*s,11.77),(1.61*s,17.97),1.781,.132,.28,'light',up='vent')
    flag(-1.438,1.94,18.049)
    resize(m.bones,PL_FACTORS,waterline=.36)
    bone('helm')
    helm([-.455,.455],PL_HELM)
    return end('hayate',39)

def helicopter(x,z,moving):
    y=IZ_DECK
    bone('helicopter' if moving else 'parked')
    for s in (-1,1):
        for a in (-.83,.8):
            box(x+s*.48,y,z+a,.165,.27,.25,'black')
            box(x+s*.44,y+.19,z+a,.082,.28,.095,'light')
        box(x+s*.65,y+.76,z+.11,.092,.37,1.33,'white',sides='glass3')
        box(x+s*.65,y+.46,z+.11,.094,.17,1.37,'steel')
        box(x+s*.647,y+.652,z+.989,.047,.414,.414,'white',sides='hinomaru')
        box(x+s*.498,y+1.39,z+.45,.33,.31,1.4,'hull',north='panel',south='black')
    box(x,y+.37,z,1.27,.98,2.68,'white',up='hull')
    box(x,y+.46,z-1.48,1.05,.81,.68,'steel',north='glass2',sides='glass2')
    box(x,y+.49,z-1.92,.75,.36,.27,'steel')
    box(x,y+.67,z+2.6,.315,.31,3.14,'white',(-8,0,0))
    box(x,y+.93,z+3.83,1.62,.09,.45,'steel')
    box(x,y+.96,z+4.05,.13,.99,.43,'steel',(-16,0,0))
    box(x-.137,y+1.37,z+4.08,.068,.094,.91,'black',(32,0,0))
    box(x-.138,y+1.37,z+4.08,.074,.094,.91,'black',(-58,0,0))
    box(x,y+1.33,z,.18,.59,.18,'shadow')
    if moving:
        bone('rotor',(x,y+1.93,z),'helicopter')
        for a in (18,108):
            box(x,y+1.89+a*.0003,z,.139,.057,6.7,'black',(0,a,0))
            for s in (-1,1):
                box(x+s*sin(radians(a))*3.24,y+1.884+a*.0003,z+s*cos(radians(a))*3.24,.149,.075,.18,'gold',(0,a,0))
    else:
        for s in (-1,1):
            strip((x+s*.1,z),(x+s*.47,z+3.33),y+1.9,.059,.19,'black')
    box(x,y+1.967,z,.36,.11,.36,'steel')
    centre=vec((x,y,z))
    for part in (m.bones[-2:] if moving else m.bones[-1:]):
        def local(p):return [round(b+.787*(a-b),4) for a,b in zip(p,centre)]
        part['pivot']=local(part['pivot'])
        for cube in part['cubes']:
            cube['origin']=local(cube['origin'])
            cube['size']=[round(a*.787,4) for a in cube['size']]
            if 'pivot' in cube:cube['pivot']=local(cube['pivot'])

IZ_CENTRE=3.45
IZ_HALF=5.17
IZ_DECK=4.44
IZ_HELM=8.88

def izumo_hull():
    cx=IZ_CENTRE
    m.bones=[]
    bone("ship",parent=None)
    m.group['locators']={k:vec((cx+s*w,.46,z)) for k,s,w,z in [
        ('bow_left',1,1.42,-21.6),('bow_right',-1,1.42,-21.6),
        ('port',1,3.39,40.73),('starboard',-1,3.39,40.73)]}
    # A raked stem with a narrow waterline under an overhanging deck.
    for y0,y1,steps,colour in [(-1.55,.13,5,'red'),(.13,.58,3,'boot'),(.58,4.06,14,'izside')]:
        h=(y1-y0)/steps
        for j in range(steps):
            y=y0+j*h
            tip=-24.48-.483*(y+h/2)
            width=1.83+.22*(y+h/2)
            for s in (-1,1):
                strip((cx,tip),(cx+s*width,-18.91),y,h,.194,colour)
        beam((cx,y0,-24.48-.483*y0),(cx,y1,-24.48-.483*y1),.138,colour)
    # The upper side plates flare out towards the catwalks.
    nodes=[(-19,1.9,2.71),(-12,3.13,4.29),(-5,3.56,4.70),(22,3.61,4.71),
           (32,3.58,4.60),(40.63,3.32,4.21)]
    for (a,u,p),(b,v,q) in zip(nodes,nodes[1:]):
        for s in (-1,1):
            def join(w,t):return (cx+w*s,a),(cx+t*s,b)
            strip(*join(u-.24,v-.24),-1.52,1.7,.54,'red')
            strip(*join(u,v),.12,.46,.252,'boot')
            for j in range(2):
                f=(j+.5)/2
                w=u+(p-u)*f
                t=v+(q-v)*f
                strip(*join(w,t),.51+1.72*j,1.884,.241,'izside',flare=s*degrees(atan2((p-u+q-v)/2,3.44)))
            strip(*join(p,q),3.59,.43,.21,'steel',sides='plating')
        for j in range(4):
            f=(j+.5)/4
            z=a+(b-a)*f
            width=(u+(v-u)*f)*2
            box(cx,-1.65,z,width-.56,1.82,(b-a)/4,'red',down='keel')
            box(cx,.17,z,width-.6,3.85,(b-a)/4,'hull')
    # Close the underside at the bow and the narrowing transom.
    for i in range(10):
        box(cx,-1.61,-23.78+(i+.5)*.478,.135+i*.314,.245,.478,'keel')
    box(cx,-1.58,40.548,6.387,1.82,.167,'red')
    for s in (-1,1):
        # Port and starboard pennant panels, hawse recesses and forward gallery.
        strip((cx+s*.91,-23.06),(cx+s*2.31,-19.21),1.226,1.372,.152,'izside',flare=s*10,sides='cno')
        box(cx+s*1.02,2.61,-23.76,.198,.454,.545,'shadow',(0,s*19,0))
        box(cx+s*1.10,2.73,-23.76,.108,.232,.373,'black',(0,s*19,0))
        strip((cx+s*.47,-25.01),(cx+s*2.64,-18.97),3.46,.31,.217,'shadow')
        for i in range(7):
            z=-25.4+i*1.25
            inner=.179+.445*i
            outer=3.267+min(i,5)*.311
            beam((cx+s*inner,3.29,z),(cx+s*outer,4.056,z),.137,'shadow')
            beam((cx+s*(inner+.06),3.29,z),(cx+s*(inner+.06),4.044,z),.106,'steel')
    # Transom, stern aperture, name and open ledges.
    box(cx,.14,40.648,6.79,.46,.191,'boot')
    box(cx,.60,40.66,6.91,1.28,.198,'izside')
    box(cx,1.88,40.66,7.61,1.18,.205,'izside')
    box(cx,3.06,40.66,8.45,1.015,.209,'izside')
    box(cx,1.06,40.8,3.79,2.37,.16,'shadow',south='hangar')
    box(cx,.944,40.885,4.37,.147,.34,'dark')
    box(cx,3.49,40.832,1.84,.501,.16,'izside',south='izstern')
    for s in (-1,1):
        box(cx+s*2.921,2.13,40.78,1.365,.74,.126,'slate')
        rail((cx+s*2.236,40.884),(cx+s*3.62,40.884),2.14)

def izumo_gallery():
    cx=IZ_CENTRE
    bone('gallery')
    for s in (-1,1):
        # Narrow external walkways, recessed bays and canisters.
        for z in [-15,-9,-3,3,9,15,21,27,33,38]:
            if s<0 and z==27:continue
            x=cx+s*5.11
            box(x,3.747,z,.62,.254,4.1,'steel',up='walk')
            rail((x+s*.315,z-2.05),(x+s*.315,z+2.05),4.001)
            for i in (-1,0,1):
                beam((cx+s*(4.46 if -10<z<33 else 3.95),3.111,z+i*1.625),
                     (x+s*.211,3.76,z+i*1.625),.121,'shadow')
            if z in (-9,3,15,33):
                for i in range(5):
                    box(x,3.999,z-1.48+i*.74,.385,.326,.574,'ivory')
                    box(x,4.004,z-1.48+i*.74,.401,.335,.061,'shadow')
            else:
                box(x,3.436,z,.34,.319,2.1,'dark',sides='vent')
        for z in (-6.15,8.14,18.17):
            x=cx+4.223*s
            box(x,1.438,z,.661,1.68,4.56,'shadow',sides='graphite')
            box(x+s*.245,1.426,z,1.098,.134,4.77,'light',up='walk')
            box(x+s*.361,3.08,z,.731,.143,4.89,'steel')
            for k in (-1,1):
                box(x+s*.369,1.508,z+k*2.248,.57,1.635,.149,'steel')
                box(x+s*.394,1.646,z+k*1.43,.127,1.438,.104,'light')
            box(x+s*.411,1.82,z,.379,.346,3.332,'steel',up='dark')
            box(x+s*.411,1.78,z,.408,.129,3.473,'boot')
            box(x+s*.417,2.141,z+.203,.414,.427,1.351,'light',sides='glass3')
            rail((x+s*.779,z-2.32),(x+s*.779,z+2.32),1.56)
            box(x+s*.794,1.694,z+.91,.039,.348,.348,'',sides='life')
        for z in (-11.3,1,12.98,30,36):
            x=cx+s*(4.367 if -10<z<33 else 4.108)
            box(x,2.795,z,.25,.64,1.924,'shadow',sides='vent')
    # Projecting starboard lift and its open supporting frame.
    x=cx-5.119
    box(x,3.84,26.61,1.881,.414,5.71,'steel',up='lift')
    box(x-.91,4.204,26.61,.194,.067,5.71,'steel',up='izliftline')
    rail((x-.971,23.75),(x-.971,29.47),4.254)
    for i in range(5):
        beam((x+.93,2.419,24.1+i*1.25),(x-.84,3.818,24.1+i*1.25),.154,'shadow')
    for z in (23.59,29.64):
        box(x+.296,1.48,z,.451,2.68,.318,'steel')

def izumo_deck():
    cx=IZ_CENTRE
    d=IZ_DECK
    bone('flightdeck')
    # Edge-to-edge painted slabs. No underlying coplanar face.
    for i in range(5):
        box(cx,4.02,-14.75+i*11.50,IZ_HALF*2,d-4.02,11.5,'steel',up='landing'+str(i+1),sides='plating')
    box(cx,4.02,39,IZ_HALF*2,d-4.02,4,'steel',up='izfloor')
    # Trapezoidal forward end merging into the parallel deck.
    for i in range(16):
        box(cx,4.02,-26.5+(i+.5)*.375,6.12+i*.249,d-4.02,.375,'steel',up='izfloor')
    for s in (-1,1):
        strip((cx+3.065*s,-26.44),(cx+5.021*s,-20.48),4.016,.443,.31,'steel',up='izfloor')
        strip((cx+2.962*s,-26.36),(cx+4.884*s,-20.53),4.459,.025,.105,'white')
        box(cx+s*4.91,d,38.913,.116,.024,3.824,'white')
        for i in range(28):
            box(cx+s*5.157,d-.034,-19.93+i*2.182,.113,.089,.184,'gold' if i%4 else 'white')
    # Continuous yellow stripe; the bow and stern read 83, the hull reads 183.
    for z,l in [(-23.50,6),(39,4)]:
        box(cx+1.51,d,z,.19,.023,l,'gold')
    box(cx-.927,d,-24.596,3.66,.036,2.732,'izfloor',up='deckno')
    box(cx-2.705,d,38.994,3.45,.036,2.47,'izfloor',(0,180,0),up='deckno')
    for x in (cx-4.02,cx+3.12):
        box(x,d,40.696,1.71,.038,.202,'white')
    # Forward aircraft lift and a smaller aft handling area.
    box(.603,d,-12.02,4.022,.032,5.762,'izfloor',up='lift')
    box(-.155,d,26.61,3.055,.036,5.65,'izfloor',up='lift')
    for i in range(8):
        box(1.522,d,26.6+(i-3.5)*.713,.24,.047,.377,'gold')
    # Small galleries at opposite ends of the deck.
    for s,z in ((-1,-18.1),(1,36.8)):
        x=cx+s*5.068
        box(x,3.854,z,1.603,.45,3.588,'steel',up='deck')
        rail((x+s*.79,z-1.76),(x+s*.79,z+1.76),4.304)
        dome(x+s*.354,4.334,z,.845)

def izumo_island():
    bone('island')
    # Long island at the right edge of the deck with galleries on both sides.
    box(0,IZ_DECK,5.24,2.531,1.992,17.04,'steel',sides='plating',up='deck',north='plating',south='plating')
    box(0,6.432,5.18,2.426,.184,17.22,'light',up='deck')
    box(0,6.616,-.264,2.24,1.072,4.879,'steel',north='plating')
    for s in (-1,1):
        for z in (-1.861,2.35,5.56,9.461,12.15):
            box(s*1.266,4.929,z,.097,1.014,1.744,'steel',sides='vent' if z>0 else 'glass5')
        for z in (.152,3.928,7.371,10.935):
            box(s*1.275,4.478,z,.086,1.257,.565,'hull',sides='door')
        for z in (1.31,8.129,12.86):
            box(s*1.293,5.653,z,.109,.43,.43,'',sides='life')
        rail((s*1.285,-2.989),(s*1.285,13.667),6.616)
        box(s*1.15,6.801,-.724,.078,.664,2.204,'hull',sides='glass5')
    # Faceted bridge front, dark window belt and overhanging sun visor.
    for y,h,w,tone in [(7.688,.189,3.12,'light'),(7.877,.659,2.968,'steel'),(8.536,.184,3.23,'light')]:
        glass=h==.659
        box(0,y,-.277,w,h,4.221,tone,sides='glass7' if glass else tone,up='deck')
        box(0,y,-2.692,1.94,h,.611,tone,north='glass5' if glass else tone,up='deck')
        for s in (-1,1):
            strip((s*.92,-2.926),(s*(w/2-.069),-2.341),y+.003,h-.006,.171,tone,sides='glass2' if glass else tone)
    helm([-.54,.54],IZ_HELM-.16)
    rail((-1.54,-2.367),(1.54,-2.367),8.72)
    for s in (-1,1):
        rail((s*1.54,-2.34),(s*1.54,1.819),8.72)
        box(s*1.58,8.053,-1.918,.22,.149,.295,'ruby' if s>0 else 'green')
        box(s*1.439,8.682,.477,.248,.512,.374,'steel')
        box(s*1.526,9.152,.477,.082,1.253,.079,'shadow')
    # Two unequal funnel housings, dark recessed tops and light-coloured domes.
    for j,z in enumerate((4.859,9.608)):
        h=1.912-.188*j
        box(-.047,6.616,z,1.83,h,2.424,'steel',sides='vent')
        for s in (-1,1):
            box(.868*s-.049,6.673,z,.313,h-.129,2.488,'steel',(0,0,-s*8),sides='vent')
            box(-.047+s*.524,6.647,z+1.226,.161,h-.12,.131,'light')
        box(-.083,6.616+h,z,1.874,.138,2.578,'light')
        box(-.158,6.746+h,z,1.7,.431,2.334,'dark',(0,0,-9),up='funnel')
        for off in (-.56,.56):
            box(-.262,7.109+h,z+off,1.263,.207,.906,'black',(0,0,-9),up='funnel')
    box(0,6.616,7.367,1.772,.803,1.516,'steel',sides='plating')
    dome(.127,7.419,7.367,1.232)
    # Aft-facing control room.
    box(0,6.616,12.421,2.134,.73,2.646,'steel')
    box(.085,7.346,12.543,2.643,.646,2.723,'hull',south='glass7',sides='glass5')
    box(.085,7.992,12.543,2.833,.163,2.921,'light',up='deck')
    rail((-1.308,13.879),(1.421,13.879),8.155)
    dome(.09,8.155,12.144,1.102)
    for s in (-1,1):
        box(s*1.09,8.155,12.907,.108,.784,.108,'steel')
        box(s*1.09,8.939,12.907,.052,1.188,.052,'graphite')
    bone('tower')
    box(0,6.616,2.69,1.821,2.662,1.714,'steel',sides='plating')
    for s in (-1,1):
        for y,z,r in ((7.961,2.634,.837),(9.511,2.172,.984)):
            x=s*(1.305 if y<9 else .858)
            box(x,y-.118,z,1.021,.118,.93,'hull')
            beam((s*.78,y-.761,z),(x,y,z),.134,'shadow')
            dome(x,y,z,r)
        beam((s*.822,9.194,2.767),(s*.151,13.756,2.767),.139,'light')
        for i in range(4):
            beam((s*(.79-i*.158),9.496+i*1.03,2.767),(-s*(.62-i*.158),10.53+i*1.03,2.767),.062,'shadow')
        for z in (2.409,3.012):
            box(s*1.979,11.511,z,.055,1.201,.055,'dark')
        beam((s*.457,10.673,2.709),(s*1.924,11.532,2.709),.08,'steel')
    for y,w in ((9.399,2.65),(10.792,2.181),(11.495,4.278),(12.389,2.019),(13.71,1.135)):
        box(0,y,2.741,w,.112,.719,'steel',up='deck')
    box(0,13.822,2.767,.142,1.442,.142,'dark')
    box(0,15.264,2.767,.146,.114,.146,'ruby')
    box(0,12.394,2.036,.566,.185,1.647,'steel')
    box(0,12.579,1.462,.236,.415,.236,'dark')
    bone('scanner',(0,12.994,1.462))
    box(0,12.994,1.462,2.571,.197,.206,'light')

def asahi():
    # DDH-183. Keep the former entity key and bridge origin for old worlds.
    izumo_hull()
    izumo_gallery()
    izumo_deck()
    izumo_island()
    helicopter(.04,-6.99,False)
    helicopter(4.96,19.75,True)
    bone('stern')
    flag(-.913,IZ_DECK,40.476)
    return end('asahi',88)
