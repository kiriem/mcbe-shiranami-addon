"""Compare release archives at identical camera positions and block scales."""
from PIL import Image,ImageDraw
from inspection import load
from project import read_addon,release_path
import argparse
from joint_gallery import render,font,out


ink='#f6fafc'
accent='#87dfd6'
bg='#0b2031'
def view(pack,k,w,h,cam,focus):
    return render(*load(pack,k),w,h,cam,focus=focus)

def compare_plh():
    canvas=Image.new('RGB',(2000,2090),bg)
    d=ImageDraw.Draw(canvas)
    d.text((54,36),'巡視船　あさづき',font=font(49),fill=ink)
    d.text((1946,49),'PLH 35     /     SHIRANAMI    2.7',font=font(31),fill=accent,anchor='rt')
    for i,pack in enumerate([old,new]):
        y=126+i*637
        canvas.paste(view(pack,'asazuki',1904,609,(1,.295,-.43),(0,6.86,8.7,56.6)),(48,y))
        d.text((86,y+28),['改修前    2.6','改修後    2.7'][i],font=font(31),fill=ink)
    for i,(label,cam,focus) in enumerate([
        ('船首・係船甲板',(-.72,.46,-1),(0,3.922,-10.611,11.81)),
        ('船橋・マスト',(1,.262,-.783),(0,9.07,2.29,13.28)),
        ('格納庫・飛行甲板',(-.85,.76,.95),(0,4.709,25.39,16.34))]):
        x=48+642*i
        canvas.paste(view(new,'asazuki',620,541,cam,focus),(x,1401))
        d.text((x+10,1979),'0'+str(i+1),font=font(27),fill=accent)
        d.text((x+85,1976),label,font=font(32),fill=ink)
    canvas.save(out/'asazuki-comparison.jpg',quality=96,subsampling=0)

def compare_ships():
    canvas=Image.new('RGB',(2220,2154),bg)
    d=ImageDraw.Draw(canvas)
    d.text((44,28),'SHIRANAMI    /    艦艇の外観比較',font=font(42),fill=ink)
    for i,txt in enumerate(['改修前   2.6','改修後   2.7']):
        d.text((48+i*1080,117),txt,font=font(31),fill=accent)
    for j,(k,label,cam,focus) in enumerate([
        ('shirase','砕氷艦　しらせ',(-1,.21,-.354),(0,7.296,8.01,51.91)),
        ('osumi','輸送艦　おおすみ',(1,.367,.442),(0,6.583,8.97,66.9)),
        ('mogami','護衛艦　もがみ',(1,.264,-.482),(0,7.456,5.24,47.37)),
        ('lcac','エアクッション艇　LCAC',(-1,.389,-.731),(0,2.238,.461,20.86))]):
        y=187+486*j
        for i,pack in enumerate([old,new]):
            canvas.paste(view(pack,k,1056,401,cam,focus),(42+i*1080,y))
        d.text((50,y+414),label,font=font(29),fill=ink)
    canvas.save(out/'ships-comparison.jpg',quality=96,subsampling=0)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('previous', help='Path to the v2.6.1 mcaddon for comparison')
    old=read_addon(parser.parse_args().previous)['RP']
    new=read_addon(release_path(True))['RP']
    compare_plh()
    compare_ships()
