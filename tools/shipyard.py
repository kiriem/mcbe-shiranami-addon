"""Distinct topsides and silhouettes for the four Joint vessels."""
from math import pi, sin, cos
from model import box as b, strip, beam, dome, roundbox, bone, tile
from refit import chine, launch, rail, bridge
from asazuki import line, winch

def paint():
    def spot(d,w,h):
        for x in range(8,w,9):
            for y in range(7,h,9):d.rectangle((x,y,x+1,y+1),fill='#3c505c')
        for s in (-1,1):
            for t in (-1,1):
                d.line((70+s*17,70+t*17,70+s*67,70+t*67),fill='#f2be5c',width=2)
            d.line((70,70+s*32,70,70+s*62),fill='#f4f3db',width=3)
            for z in range(7,136,18):d.line((70+62*s,z,70+62*s,z+8),fill='#eeeede',width=2)
        for r,c in [(25,'#efeee0'),(22,'#ee6b4a'),(19,'#efeee0')]:
            d.ellipse((70-r,70-r,70+r,70+r),outline=c,width=2)
        d.line((43,70,97,70),fill='#fff8eb',width=1)
        d.line((70,43,70,97),fill='#fff8eb',width=1)
    tile('pad','#52616a',140,140,2,5,spot)

def ship(k,nodes,h):
    chine(k,nodes,h)
    for s in (-1,1):
        z=nodes[1][0]
        strip((s*.46,z-.433),(s*.822,z+1.706),h,.048,.089,'iron')
        winch(s*.77,h,z+1.672)
        for u in (z-.057,z+.329):
            b(s*.441,h,u,.157,.163,.165,'rear')
        # Small recessed fairleads above the boot stripe.
        for i in range(3):
            u=z+.7+.43*i
            w=nodes[1][1]+(nodes[2][1]-nodes[1][1])*(u-z)/(nodes[2][0]-z)
            b(s*(w+.052),h-.33,u,.08,.113,.194,'charcoal')
    {'osumi':osumi,'shirase':shirase,'mogami':mogami}[k](h)

def mogami(h):
    # Long planar shoulders fair into the hangar, with a raked forward wall.
    for j in range(10):
        b(0,h+.26*j,1.459+.068*j,4.87-.147*j,.26,10.73-.161*j,'rear')
    b(0,h-.166,-3.301,3.803,3.067,.169,'rear',(-29,0,0))
    for s in (-1,1):
        b(s*2.185,h-.033,1.848,.176,2.685,9.205,'rear',(0,0,-s*14))
        strip((s*1.765,-3.837),(s*2.486,-2.533),h,.954,.125,'hull')
        for z in (-1.491,1.558,4.608):
            b(s*2.457,h+.164,z,.066,.952,2.103,'slate',(0,0,-s*14))
            b(s*2.476,h+.225,z,.071,.835,1.986,'rear',(0,0,-s*14))
            for t in (-1,1):b(s*2.49,h+.491,z+t*1.197,.075,.136,.124,'charcoal')
        for z in (3.482,4.989):
            b(s*1.998,h+2.149,z,.102,.343,1.266,'slate',(0,0,-s*14),sides='grille')
        for j in range(4):
            z=3.649+j*1.223
            b(s*1.553,h+2.257,z,.044,1.563+.327*(j%2),.044,'iron',(-12,0,0))
        b(s*1.741,h+2.512,-.346,.12,.099,.179,'green' if s<0 else 'ruby')
    b(0,h+2.59,-.259,3.524,.361,3.61,'rear')
    b(0,h+2.951,-.298,3.529,.389,3.664,'charcoal')
    b(0,h+3.34,-.322,3.747,.095,3.893,'hull',up='slate')
    for j in range(-5,6):b(.315*j,h+2.97,-2.161,.286,.349,.081,'wind',(12,0,0))
    for s in (-1,1):
        for j in range(8):b(s*1.784,h+2.973,-1.86+j*.409,.074,.348,.378,'wind',(0,0,s*9))
        dome(s*1.334,h+2.62,2.996,.572)
    # Narrow, faceted cone and smooth spindle, without a tiered wedding-cake profile.
    for j in range(13):
        r=2.618-.155*j
        b(0,h+2.577+j*.328,1.297,r,.328,r*.966,'rear')
    for s in (-1,1):
        b(s*.844,h+2.68,1.297,.097,4.271,.834,'rear',(0,0,-s*13.2))
        b(0,h+2.676,1.297+s*.824,.842,4.269,.106,'rear',(s*13,0,0))
        for j in range(3):
            b(s*(1.07-j*.201),h+3.512+.883*j,1.266,.081,.541,.566,'hull',(0,0,-s*13))
    roundbox(0,h+6.822,1.297,1.097,.196,'slate')
    roundbox(0,h+7.018,1.297,.589,.249,'rear')
    for j in range(5):roundbox(0,h+7.267+j*.369,1.297,.447-.047*j,.369,'rear')
    b(0,h+9.112,1.297,.102,.211,.105,'light',up='ruby')
    for j in range(6):
        b(0,h+.39*j,9.243-.074*j,4.718-.178*j,.39,7.037-.157*j,'hull',up='slate')
    for s in (-1,1):
        b(s*2.155,h-.038,9.061,.152,2.435,6.224,'rear',(0,0,-s*12))
        strip((s*2.39,12.938),(s*2.164,20.267),h-.099,.39,.099,'rear')
        for j in range(6):b(s*(2.358-.036*j),h+.194,13.359+j*1.229,.123,.121,.148,'light')
        b(s*1.674,h+.033,12.762,.228,1.782,.211,'slate',south='door')
        b(s*1.661,h+1.928,12.735,.176,.174,.243,'gold')
    b(0,h+.032,12.782,3.014,2.095,.124,'slate',south='rollup')
    b(0,h+2.13,12.292,3.594,.172,1.267,'rear')
    for j in range(3):b(0,h+2.34+.123*j,10.192,1.661-j*.179,.123,1.453,'rear',up='vent')
    b(0,h,16.933,4.027,.037,5.413,'tar',up='pad')
    for j in range(4):b(0,h+.115*j,-6.624,2.091-.21*j,.115,2.496-.2*j,'slate',up='plate21')

def osumi(h):
    for j in range(3):b(1.498,h,-7.246+7.593*j,4.069,.024,7.593,'tar',up='lane')
    for dz in (17.23,26.661):b(0,h,dz,7.303,.033,9.339,'tar',up='pad')
    b(0,h,21.943,7.448,.038,.095,'rescue')
    b(0,h,-9.918,4.088,.04,3.989,'rear',up='plate21')
    for s in (-1,1):
        b(s*2.044,h,-9.917,.069,.054,4.053,'white')
        b(0,h,-9.917+s*1.982,4.077,.054,.067,'white')
        for z in (15.096,17.174,19.252,24.656,26.734,28.812):
            x=s*(4.227-(z-12)*.0145)
            b(x,h-.739,z,.102,.488,1.669,'charcoal')
            b(x+s*.041,h-.693,z,.074,.044,1.639,'light')
            for t in (-1,1):b(x+s*.043,h-.676,z+t*.454,.044,.406,.038,'rear')
        for z in (-5.44,10.952):
            b(s*4.196,h-1.264,z,.121,1.046,4.439,'charcoal')
            b(s*4.257,h-1.284,z,.439,.086,4.511,'rear')
            launch(s*4.202,h-1.223,z,s,'rear')
            for t in (-1,1):
                b(s*4.315,h-1.224,z+t*1.637,.093,.922,.101,'light')
                beam((s*4.38,h-.286,z+t*1.641),(s*4.38,h-.52,z+t*1.149),.081,'rear')
        b(s*2.966,h-1.568,32,.64,1.188,.133,'slate',south='vent')
    x=-2.04
    b(x,h,2.607,2.593,1.338,11.687,'hull')
    b(x,h+1.338,1.524,2.277,1.193,8.591,'hull')
    bridge(x,h+2.531,-.584,2.715,3.868,'hull',7)
    for s in (-1,1):
        for j in range(7):b(x+s*1.303,h+.133,-2.486+j*1.654,.095,.987,.721,'hull',sides='door' if j%3==0 else 'vent')
        rail((x+s*1.246,-2.813),(x+s*1.246,8.325),h+1.338)
        for j in range(5):roundbox(x+s*.893,h+2.531,1.776+j*.423,.383,.392,'light')
        b(x+s*.956,h+1.713,6.91,.649,.756,1.427,'rear',sides='vent')
        b(x+s*1.174,h+2.537,7.325,.047,2.468,.048,'iron')
        for i in range(3):
            b(x+s*.463,h+4.289,3.718+.514*i,.538,.422,.438,'charcoal',up='grille')
    b(x,h+2.531,4.223,1.89,1.355,2.483,'rear',sides='grille')
    b(x,h+3.886,4.223,2.021,.403,2.559,'charcoal',up='grille')
    b(x,h+2.502,6.795,2.485,.592,2.093,'rear',sides='wind',south='wind')
    b(x,h+3.094,6.795,2.642,.133,2.238,'hull')
    for i in range(10):b(x,h+3.667+.419*i,.886,1.194-.084*i,.419,1.273-.072*i,'rear')
    for j in range(3):
        y=h+5.061+j*1.225
        w=2.874-.551*j
        b(x,y,.821,w,.112,1.407,'slate')
        line((x-w/2,.147),(x+w/2,.147),y+.112)
        for s in (-1,1):beam((x,y-.78,.642),(x+s*(w/2-.094),y,.642),.069,'light')
        b(x,y+.076,.082,.117,.193,.398,'rear')
        b(x,y+.23,-.041,w*.648,.156,.141,'light')
    b(x,h+7.81,.781,.12,1.885,.116,'iron',up='ruby')
    # Gate within the transom. The hinge stays at the sill as the gate opens.
    b(0,.422,32.042,4.692,2.488,.124,'charcoal',south='grille')
    bone('ramp',(0,.474,32.211),'base')
    b(0,.474,32.211,4.473,2.351,.168,'rear',north='floor',south='rollup')
    for s in (-1,1):b(s*2.229,.474,32.211,.128,2.38,.23,'iron')
    b(0,2.774,32.211,4.568,.113,.261,'gold',south='hazard')

def crane(x,h,z,dz,lift):
    roundbox(x,h,z,.892,1.019,'pearl')
    roundbox(x,h+1.019,z,1.016,.194,'light')
    b(x,h+1.213,z,.873,1.151,.871,'pearl',sides='window')
    b(x,h+2.364,z,.947,.098,.975,'white')
    for s in (-1,1):
        u=x+s*.269
        beam((u,h+1.48,z),(u,h+1.48+lift,z+dz),.157,'pearl')
        beam((u,h+2.425,z),(u,h+1.48+lift,z+dz),.029,'iron')
        beam((u,h+1.937,z),(u,h+1.48+lift*.49,z+dz*.49),.056,'light')
    b(x,h+1.426+lift,z+dz,.707,.148,.202,'white')
    b(x,h+.611,z+dz,.031,lift+.864,.033,'iron')
    b(x,h+.545,z+dz,.178,.133,.156,'gold')

def shirase(h):
    # Blanc forebridge with small scuttles and an orange, multi-flue funnel.
    b(0,h,.68,5.973,3.068,9.447,'pearl')
    b(0,h+3.009,.68,6.277,.077,9.592,'white',up='slate')
    bridge(0,h+3.086,-1.935,5.746,4.583,'pearl',13)
    for s in (-1,1):
        for j in range(6):
            for i in range(3):
                b(s*3.003,h+.649+.896*i,-3.484+j*1.056,.057,.149,.184,'shadow',sides='window')
        b(s*2.983,h+.465,-2.79,.124,.344,1.816,'pearl',sides='vent')
        line((s*3.09,-3.934),(s*3.09,5.371),h+3.086)
        for i in range(3):
            b(s*3.04,h+.89*i,4.161,.646,.079,2.384,'white')
            line((s*3.322,3.039),(s*3.322,5.303),h+.078+.89*i)
        crane(s*2.217,h,-5.017,-3.717,1.359)
        b(s*1.333,h+1.796,-4.058,1.991,.518,.084,'pearl',north='shipname')
        b(s*1.704,h,-6.729,1.018,.361,2.312,'rear',up='grille')
    for j in range(3):
        y=h+3.065+j*1.736
        col='pearl' if j==0 else 'charcoal'
        b(0,y,1.77,1.103-.274*j,1.736,1.139-j*.247,col)
        b(0,y+1.71,1.77,3.718-j*.935,.106,1.379,col)
        rail((-1.74+.445*j,1.096),(1.74-.445*j,1.096),y+1.816,.454)
    b(0,h+8.272,1.77,.105,1.618,.116,'charcoal',up='ruby')
    for s in (-1,1):
        dome(s*1.546,h+4.23,-.713,.731)
        beam((s*2.68,h+3.092,1.331),(s*.414,h+8.146,1.331),.019,'iron')
        b(s*2.109,h+4.23,-2.792,.035,1.427,.04,'iron')
    b(0,h,7.426,5.024,3.847,5.387,'pearl',up='slate')
    b(0,h+3.395,6.47,4.562,2.364,2.562,'rescue')
    b(0,h+5.759,6.47,4.68,.396,2.652,'charcoal',up='grille')
    for x in (-1.829,-1.106,-.371,.371,1.106,1.829):roundbox(x,h+6.155,6.494,.483,.471,'charcoal')
    b(0,h,12.491,5.355,2.347,5.156,'pearl',up='slate')
    for s in (-1,1):
        for j in range(5):
            z=5.415+j*.864
            b(s*2.537,h+2.673,z,.089,.379,.614,'pearl',sides='vent')
            b(s*2.549,h+.194,z,.102,.649,.497,'pearl',sides='door' if j%2 else 'grille')
        for z in (6.219,8.937,13.532):
            launch(s*3.064,h+1.046,z,s,'orange')
            for dz in (-1.011,1.011):
                b(s*2.647,h+.866,z+dz,.156,1.253,.129,'white')
                b(s*2.931,h+2.089,z+dz,.699,.089,.118,'white')
                b(s*3.182,h+1.556,z+dz,.033,.539,.035,'iron')
        b(s*2.739,h,10.911,.331,3.856,1.962,'pearl')
        for j in range(2):
            z=10.446+j*.912
            for i in range(6):
                b(s*2.928,h+.262+.574*i,z,.088,.529,.786,'blue')
                b(s*2.977,h+.296+.574*i,z,.022,.035,.528,'light')
        crane(s*1.891,h+2.347,13.813,-4.315,.369)
        b(s*1.166,h+.012,15.089,2.128,2.074,.112,'iron',south='rollup')
        line((s*2.601,11.726),(s*2.601,15.016),h+2.347)
        for z in (6.714,10.492,13.602,16.836,19.62,22.404):
            x=3.692-max(0,z-15)*.061
            b(s*x,h-.896,z,.169,.593,2.384,'shadow',sides='grille')
            for j in range(2):b(s*(x+.088),h-.823+j*.184,z,.047,.042,2.394,'light')
        b(s*3.101,h+1.736,-3.807,.19,.114,.275,'ruby' if s>0 else 'green')
    b(0,h,19.458,5.915,.041,7.622,'tar',up='pad')

def duct(x):
    for j in range(20):
        theta=pi*j/10
        u=x+1.237*sin(theta);v=2.315+1.237*cos(theta)
        for z,w,mat in [(3.612,.523,'rear'),(3.947,.149,'rescue')]:
            b(u,v-.066,z,.391,.132,w,mat,(0,0,j*18))
        if j%2==0:beam((x,2.315,3.24),(u,v,3.24),.035,'iron')
    for j in range(8):
        theta=pi*j/4
        b(x+.675*sin(theta),2.295+.675*cos(theta),3.24,.556,.039,.032,'iron',(0,0,j*45))
    b(x,2.119,3.247,.396,.398,.247,'iron',north='fan')

def cushion():
    b(0,-.202,.5,6.855,.872,10.97,'tire')
    for s in (-1,1):
        for j in range(18):
            z=-4.678+j*.606
            x=s*(3.517-.081*max(0,abs(z-.5)-4.22))
            b(x,.232,z,.472,.411,.598,'rubber')
            b(x,.553,z,.363,.312,.598,'tire',(0,0,-s*31))
        for j in range(5):
            x=s*(.326+.641*j)
            b(x,.431,-5.017,.631,.713-j*.089,.623,'tire',(22,0,0))
        b(s*2.533,2.829,-2.829,.714,.273,.516,'rear',north='window')
        b(s*2.533,3.102,-2.829,.812,.078,.589,'light')
        b(s*2.384,3.94,-1.412,.933,.096,.107,'rear')
        for z in (.617,1.437):
            b(s*2.465,2.296,z,1.206,.45,.638,'rear',up='grille')
        b(s*2.43,2.746,1.405,.764,.462,.731,'iron',south='fan')
        b(s*2.91,1.574,-4.133,.336,.362,.213,'rear',north='fan')
    b(0,1.08,-4.949,3.411,.642,.167,'rear')
    b(.825,1.238,-5.051,1.392,.455,.059,'hull',north='lcac')
    b(-.828,1.333,-5.048,1.444,.167,.062,'iron',north='hazard')
