from project import read_addon, release_path
from inspection import load,Image,ImageDraw,render,font
from project import IMAGES
from copy import deepcopy
r=read_addon(release_path(True))['RP']
g,tex=load(r,'shiranami')
geom=g['minecraft:geometry'][0]
geom['bones']=[p for p in geom['bones'] if p['name'] in ('cic','cic_light')]
def cut(view,limit,w,h):
    cutaway=deepcopy(g)
    for part in cutaway['minecraft:geometry'][0]['bones']:
        part['cubes']=[c for c in part['cubes'] if (c['origin'][0]+c['size'][0]/2)/16<limit or c['size'][0]>48]
    return render(cutaway,tex,w,h,view,margin=.946,sea=False,waterline=-3)
im=Image.new('RGB',(1792,954),'#091b2c')
d=ImageDraw.Draw(im)
d.text((55,37),'SHIRANAMI    /    177      +      CIC',font=font(37),fill='#e6ffff')
d.text((1734,50),'あたご    艦内見学室   /   断面',font=font(23),anchor='rt',fill='#85ddda')
for pic,x,y in [(cut((.93,.88,1),.4,1020,780),15,123),(cut((0,.38,1),3,739,787),1023,123)]:
    im.paste(pic,(x,y),pic)
im.save(IMAGES/'cic.jpg',quality=95)

def inside():
    from render import unpack
    import numpy as np
    w,h=1776,1120
    eye=np.array([0.,2.987,23.193])
    F=698.
    art=np.asarray(tex)
    image=np.zeros((h,w,3),'uint8')
    depth=np.full((h,w),200.)
    for p,n,u,v,offset,span in unpack(full):
        p=p-eye
        if p@n>=0:continue
        corners=np.array([p+x*u+y*v for x in (-.5,.5) for y in (-.5,.5)])
        if np.min(corners[:,2])>=-.01:continue
        proj=(corners[:,:2]*np.array([-F,-F]))/np.maximum(-corners[:,2:],.001)+[w/2,h/2]
        x0,y0=np.maximum(0,np.floor(proj.min(axis=0)).astype(int))
        x1,y1=np.minimum([w,h],np.ceil(proj.max(axis=0)).astype(int))
        if x1<=x0 or y1<=y0:continue
        yy,xx=np.ogrid[y0:y1,x0:x1]
        x,y=(w/2-xx-.5)/F,(h/2-yy-.5)/F
        dz=x*n[0]+y*n[1]-n[2]
        z=(p@n)/np.where(abs(dz)<1.e-8,1.e-8,dz)
        def coord(axis):return ((x*axis[0]+y*axis[1]-axis[2])*z-p@axis)/(axis@axis)+.5
        a,b=coord(u),coord(v)
        old=depth[y0:y1,x0:x1]
        ok=(a>=0)&(a<1)&(b>=0)&(b<1)&(z>.01)&(z<old)
        old[ok]=z[ok]
        rgb=art[(offset[1]+span[1]*b[ok]).astype(int),(offset[0]+span[0]*a[ok]).astype(int),:3]
        bright=rgb[:,1]>160
        image[y0:y1,x0:x1][ok]=(rgb*np.where(bright,1.14,.84+.16*n[1]+.12*abs(n[2]))[:,None]).clip(0,255)
    return Image.fromarray(image)
full,_=load(read_addon(release_path(True))['RP'],'shiranami')
full['minecraft:geometry'][0]['bones']=[u for u in full['minecraft:geometry'][0]['bones'] if u['name'].startswith('cic')]
shot=inside()
shot.save(IMAGES/'cic-view.jpg',quality=96)
