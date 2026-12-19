"""Show the launch and both cradles from the exported pack."""
from PIL import Image, ImageDraw
from project import read_addon, release_path
from inspection import load
from joint_gallery import render,font,out
rp=read_addon(release_path(True))['RP']
canvas=Image.new('RGB',(1728,1324),'#102739')
d=ImageDraw.Draw(canvas)
d.text((44,29),'搭載艇    /    あたご ・ いずも',font=font(42),fill='white')
d.text((1683,41),'SHIRANAMI    /    JOINT    2.7',font=font(26),fill='#84dfdb',anchor='rt')
g,t=load(rp,'tender')
canvas.paste(render(g,t,1648,607,(1,.52,-.55),.9),(40,110))
for x,k,name,f in [(40,'shiranami','01   あたご   /   中央艇架',(2.91,4.09,11.19,7.42)),
                    (876,'asahi','02   いずも   /   舷側格納部',(10.84,2.81,10.58,7.42))]:
    g,t=load(rp,k)
    canvas.paste(render(g,t,812,464,(1,.24,-.266),focus=f),(x,745))
    d.text((x+6,1245),name,font=font(28),fill='#eaf5ff')
canvas.save(out/'tender.jpg',quality=96)
