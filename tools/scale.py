"""Resize exported Bedrock geometry in model space, keeping pivots and foam aligned."""
from math import atan2, cos, degrees, hypot, radians, sin

def resize(bones, factors, waterline=0):
    def point(p):
        return [round((v-a)*s+a,4) for v,s,a in zip(p,factors,(0,16*waterline,0))]
    for bone in bones:
        bone['pivot']=point(bone['pivot'])
        for name,pos in bone.get('locators',{}).items():
            bone['locators'][name]=point(pos)
        for cube in bone['cubes']:
            old=cube['size']
            center=point([o+d/2 for o,d in zip(cube['origin'],old)])
            dims=[d*s for d,s in zip(old,factors)]
            if 'rotation' in cube:
                # Keep the endpoints of each diagonal strut, rail or pane attached.
                rot=cube['rotation']
                if factors[0]==factors[1]==factors[2]:
                    # Uniform resizing preserves every local rotation.
                    pass
                elif rot[0] and rot[1] and not rot[2]:
                    # Rail rising in Y while following the hull in plan.
                    pitch,yaw=map(radians,rot[:2])
                    dx,dy,dz=(factors[0]*sin(yaw)*cos(pitch), factors[1]*sin(pitch),
                              factors[2]*cos(yaw)*cos(pitch))
                    rot[:2]=[round(degrees(atan2(dy,hypot(dx,dz))),5),round(degrees(atan2(dx,dz)),5)]
                    dims[2]=old[2]*hypot(dx,dy,dz)
                else:
                    axis,=[i for i,a in enumerate(rot) if a]
                    i,j=(axis+1)%3,(axis+2)%3
                    if old[j]>old[i]:i,j=j,i
                    t=radians(rot[axis])
                    a,b=factors[i]*cos(t),factors[j]*sin(t)
                    rot[axis]=round(degrees(atan2(b,a)),5)
                    dims[i]=old[i]*hypot(a,b)
                    dims[j]=old[j]*factors[i]*factors[j]/hypot(a,b)
                cube['pivot']=point(cube['pivot'])
            cube['size']=[round(v,4) for v in dims]
            cube['origin']=[round(p-d/2,4) for p,d in zip(center,dims)]
