"""Orthographic inspection views from the exported Bedrock cubes and their UVs."""
import numpy as np
from PIL import Image
from math import sin,cos,radians

def unit(v):
    return v/np.linalg.norm(v)

def unpack(geo):
    for bone in geo['minecraft:geometry'][0]['bones']:
        for c in bone['cubes']:
            xyz=np.array(c['origin'])/16
            size=np.array(c['size'])/16
            a,b,g=map(radians,c.get('rotation',[0]*3))
            transform=np.array([[cos(g),sin(g),0],[-sin(g),cos(g),0],[0,0,1]]) @ \
                      np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]]) @ \
                      np.array([[1,0,0],[0,cos(a),sin(a)],[0,-sin(a),cos(a)]])
            p=xyz+size/2
            for num,key in enumerate(['east','west','down','up','north','south']):
                if key not in c['uv']:continue
                axis=num//2
                n=np.eye(3)[axis]*(1 if num%2 else -1)
                u=np.cross(n,[0,1,0]) if axis!=1 else np.array([1,0,0])
                v=np.cross(n,u)
                uv=c['uv'][key]
                yield (p+transform@(size*n/2),transform@n,transform@(u*size),
                       transform@(v*size),np.array(uv['uv']),np.array(uv['uv_size']))

def camera(direction):
    n=unit(np.array(direction))
    u=unit(np.cross(n,[0,1,0]))
    return np.stack((u,np.cross(n,u),n))

def raster(faces,tex,w,h,cam,scale,center,shadow=None,submerged=False,waterline=.36):
    depth=np.full((h,w),-1e4,dtype=np.float32)
    pixels=np.zeros((h,w,4),dtype=np.uint8)
    offset=np.array([w/2,h/2,0])-cam@center*scale
    for p,n,u,v,uv,wh in faces:
        if cam[2]@n < .0001: continue
        x,y,z=cam@p*scale+offset
        ax,ay,az=cam@u*scale
        bx,by,bz=cam@v*scale
        ww,hh=(abs(ax)+abs(bx))*.5,(abs(ay)+abs(by))*.5
        left,right=max(0,int(x-ww)),min(w,int(x+ww+1))
        top,bottom=max(0,int(y-hh)),min(h,int(y+hh+1))
        if left>=right or top>=bottom:continue
        yy,xx=np.ogrid[top:bottom,left:right]
        xx,yy=xx-x+.5,yy-y+.5
        det=ax*by-ay*bx
        r=(xx*by-bx*yy)/det
        t=(ax*yy-ay*xx)/det
        d=z+az*r+bz*t
        region=depth[top:bottom,left:right]
        mask=(np.abs(r)<.500001)&(np.abs(t)<.500001)&(d>region)
        if shadow is not None and not submerged:mask &= (p[1]+r*u[1]+t*v[1]>waterline)
        iy,ix=np.where(mask)
        rr,tt=r[iy,ix],t[iy,ix]
        color=tex[(uv[1]+(tt+.5)*wh[1]).astype(int),(uv[0]+(rr+.5)*wh[0]).astype(int)]
        ok=color[:,3]>127
        iy,ix=iy[ok],ix[ok]
        region[iy,ix]=d[iy,ix]
        if shadow is None: continue
        light,sm,s,origin=shadow
        points=p+rr[ok,None]*u+tt[ok,None]*v
        proj=(points-origin)@light.T*s+np.array([sm.shape[1]*.5,sm.shape[0]*.5,0])
        px,py=proj[:,:2].astype(int).T
        lit=sum((sm[py+j,px+i]<proj[:,2]+2.2).astype(float) for i,j in ((0,0),(-1,0),(1,0),(0,1),(0,-1)))/5
        rgb=color[ok,:3].astype(float)
        amb=np.array([.64,.69,.74])+.12*n[1]
        col=rgb*(amb+max(light[2]@n,0)*lit[:,None]*np.array([.61,.57,.5]))
        pixels[iy+top,ix+left,:3]=col.clip(0,255)
        pixels[iy+top,ix+left,3]=255
    return pixels,depth

def render(geo,texture,w,h,view,margin=.88,sea=True,submerged=False,waterline=.36,focus=None):
    faces=list(unpack(geo))
    tex=np.asarray(texture.convert('RGBA'))
    light=camera((-.55,1,-.76))
    cam=camera(view)
    origin=np.array([0,5,5])
    s=min(65,1420/max(np.linalg.norm(p-origin)+np.linalg.norm(u)/2+np.linalg.norm(v)/2 for p,n,u,v,_,_ in faces))
    sm=raster(faces,tex,3000,3000,light,s,origin)[1]
    coords=np.array([cam@(p+(i*u+j*v)*.5) for p,n,u,v,_,_ in faces for i,j in ((-1,1),(1,1),(-1,-1),(1,-1))])
    scale=min(w/np.ptp(coords[:,0]),h/np.ptp(coords[:,1]))*margin
    center=cam.T@((coords.min(axis=0)+coords.max(axis=0))/2)
    if focus is not None:
        center=np.array(focus[:3])
        scale=w/focus[3]
    pixels,_=raster(faces,tex,w,h,cam,scale,center,(light,sm,s,origin),submerged,waterline)
    if submerged:
        pixels[:,:,:3]=np.clip(pixels[:,:,:3]*np.array([.92,1.03,1.13])+np.array([5,13,19]),0,255).astype('uint8')
    layer=Image.fromarray(pixels)
    if sea:
        rng=np.random.default_rng(201)
        color=np.linspace([25,81,111],[8,41,66],h)[:,None,:]
        noise=np.zeros((h,w))
        for cw,ch,amp in [(14,18,8),(55,175,7),(122,430,6),(255,800,4)]:
            src=Image.fromarray(rng.normal(size=(ch,cw)).astype('float32'))
            noise+=np.asarray(src.resize((w,h),Image.Resampling.BICUBIC))*amp
        water=Image.fromarray((color+noise[:,:,None]*np.array([.5,1,1])).clip(0,255).astype('uint8'))
        # Project the silhouette of the hull onto the water.
        from PIL import ImageDraw,ImageFilter
        mask=Image.new('L',(w,h))
        pen=ImageDraw.Draw(mask)
        def project(point):
            a,b,_=cam@(point-center)*scale
            return (w/2+a,h/2+b)
        for p,n,u,v,_,_ in faces:
            if n[1]<.5 or p[1]>.16:continue
            pen.polygon([project(np.array([q[0]+.3,.36,q[2]+.45])) for q in
                [p+.5*(i*u+j*v) for i,j in ((1,1),(1,-1),(-1,-1),(-1,1))]],fill=190)
        if not submerged:water.paste((4,21,33),(0,0,w,h),mask.filter(ImageFilter.GaussianBlur(float(scale*.54))))
        water.paste(layer,mask=layer)
        return water
    return layer

if __name__=='__main__':
    import model
    render(model.geometry(),model.atlas,2304,1296,(-.87,.43,-1.14)).resize((1152,648),Image.Resampling.LANCZOS).save('check.png')
