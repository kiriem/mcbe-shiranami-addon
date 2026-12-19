"""Perspective check from the shipped lookout and an overhead view of the same berth."""
from math import sin,cos,radians,tan
import numpy as np
from PIL import Image,ImageDraw
from inspection import load
from project import read_addon,release_path,IMAGES
from joint_gallery import font
from render import unpack

def perspective(geo,texture,eye,pitch,w,h):
    # Camera and model are both in geometry coordinates (bow at negative Z).
    theta=radians(pitch)
    camera=np.array([[-1.,0,0],[0,-cos(theta),sin(theta)],[0,-sin(theta),-cos(theta)]])
    focal=h/(2*tan(radians(30)))
    yy,xx=np.ogrid[:h,:w]
    rx,ry=(xx+.5-w/2)/focal,(yy+.5-h/2)/focal
    down=ry*cos(theta)+sin(theta)
    depth=np.broadcast_to((eye[1]-.36)/np.maximum(down,1e-5),(h,w)).copy()
    x,z=eye[0]-rx*depth,eye[2]+(ry*sin(theta)-cos(theta))*depth
    sky=np.clip(-down*2,0,1)[...,None]
    cloud=np.sin(np.floor(rx*12)+np.floor(ry*18)*.71)>.65
    blue=[190,224,244]-sky*[115,71,30]+cloud[...,None]*12
    swell=7*np.sin(np.floor(z*9)*1.73+np.floor(x*2)*.8)+5*np.sin(np.floor(z*6)*.7)
    water=[16,103,139]+swell[...,None]+np.exp(-np.maximum(down,0)*8)[...,None]*[88,61,48]
    image=np.where((down<.006)[...,None],blue,water).clip(0,255).astype('uint8')
    # A block pier with a checkerboard edge two blocks off the starboard beam.
    deck=(eye[1]-2.36)/np.maximum(down,1e-5)
    u,v=rx*deck-eye[0]-5,eye[2]+(ry*sin(theta)-cos(theta))*deck
    pier=(u>=0)&(u<8)&(v>=-27)&(v<42)
    side=(eye[0]+5)/np.maximum(rx,1e-5)
    f=eye[2]+(ry*sin(theta)-cos(theta))*side
    wall=(side<depth)&(f>=-27)&(f<42)&(eye[1]-down*side<=2.36)
    image[wall]=[64,77,89]
    depth[wall]=np.broadcast_to(side,depth.shape)[wall]
    stripe=np.where((np.floor(v)%2==0)[...,None],[252,181,40],[38,50,62])
    stone=([158,173,183]+(4*np.cos(2*np.floor(u)+np.floor(v)*3)
           -16*((u%1<.04)|(v%1<.04)))[...,None])
    image[pier]=np.where((u<.48)[...,None],stripe,stone)[pier]
    depth[pier]=np.broadcast_to(deck,depth.shape)[pier]
    tex=np.asarray(texture)
    for p,n,a,b,uv,wh in unpack(geo):
        if n@(p-eye)>=0:continue
        shade=.76+.16*n[1]+.11*n[0]-.1*n[2]
        p,n,a,b=camera@(p-eye),camera@n,camera@a,camera@b
        corners=np.array([p+(i*a+j*b)/2 for i in [-1,1] for j in [-1,1]])
        if np.max(corners[:,2])<.02:continue
        projected=corners[:,:2]*focal/np.maximum(.001,corners[:,2:])+[w/2,h/2]
        x0,y0=np.maximum(0,np.floor(projected.min(0)).astype(int))
        x1,y1=np.minimum((w,h),np.ceil(projected.max(0)).astype(int))
        if x1<=x0 or y1<=y0:continue
        dx,dy=rx[:,x0:x1],ry[y0:y1]
        den=n[0]*dx+n[1]*dy+n[2]
        d=(p@n)/np.where(abs(den)<1e-9,1e-9,den)
        def local(axis):
            return (d*(dx*axis[0]+dy*axis[1]+axis[2])-p@axis)/(axis@axis)+.5
        s,t=local(a),local(b)
        old=depth[y0:y1,x0:x1]
        ok=(s>=0)&(s<1)&(t>=0)&(t<1)&(d>.02)&(d<old)
        row,col=np.where(ok)
        color=tex[(uv[1]+wh[1]*t[ok]).astype(int),(uv[0]+wh[0]*s[ok]).astype(int)]
        show=color[:,3]>127
        i,j=row[show],col[show]
        old[i,j]=d[i,j]
        image[y0+i,x0+j]=(color[show,:3]*shade).clip(0,255).astype('uint8')
    return Image.fromarray(image)

if __name__=='__main__':
    data=read_addon(release_path(True))
    g,tex=load(data['RP'],'asazuki')
    seat=data['BP']['entities/asazuki.json']['minecraft:entity']['components']['minecraft:rideable']['seats'][0]['position']
    canvas=Image.new('RGB',(1740,920),'#0a2134')
    d=ImageDraw.Draw(canvas)
    d.text((38,29),'あさづき   /   着岸時の視点',font=font(39),fill='#f5fafc')
    d.text((1699,42),'SHIRANAMI    /    PLH 35',anchor='rt',font=font(26),fill='#8fe3de')
    center=(27.11-13.38)*1.3/2
    height=6.36+(27.11+13.38)*1.3*1.04
    for left,w,eye,pitch,caption in [
        (38,1116,np.array(seat)+[0,1.19,0],12,'01    艦橋から前方を見る'),
        (1174,528,np.array([0,height,center]),89.9,'02    真上から岸壁との間隔を見る')]:
        shot=perspective(g,tex,eye,pitch,w*2,1440)
        canvas.paste(shot.resize((w,720),Image.Resampling.LANCZOS),(left,110))
        d.text((left,851),caption,font=font(26),fill='#f2fcff')
    canvas.save(IMAGES/'berthing.jpg',quality=94,subsampling=0)
