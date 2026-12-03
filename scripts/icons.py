import os,glob
from PIL import Image,ImageDraw
src=Image.open('www/icon-maskable-512.png').convert('RGBA')
res='android/app/src/main/res'
fg={'mdpi':108,'hdpi':162,'xhdpi':216,'xxhdpi':324,'xxxhdpi':432}
lg={'mdpi':48,'hdpi':72,'xhdpi':96,'xxhdpi':144,'xxxhdpi':192}
for d in fg:
    p=f'{res}/mipmap-{d}'
    os.makedirs(p,exist_ok=True)
    src.resize((fg[d],fg[d]),Image.LANCZOS).save(f'{p}/ic_launcher_foreground.png')
    n=lg[d]
    big=src.resize((n,n),Image.LANCZOS)
    sq=Image.new('RGBA',(n,n),(0,0,0,0));m=Image.new('L',(n*4,n*4),0)
    ImageDraw.Draw(m).rounded_rectangle([0,0,n*4-1,n*4-1],radius=n*4//5,fill=255);m=m.resize((n,n),Image.LANCZOS)
    sq.paste(big,(0,0),m);sq.save(f'{p}/ic_launcher.png')
    rm=Image.new('L',(n*4,n*4),0);ImageDraw.Draw(rm).ellipse([0,0,n*4-1,n*4-1],fill=255);rm=rm.resize((n,n),Image.LANCZOS)
    rd=Image.new('RGBA',(n,n),(0,0,0,0));rd.paste(big,(0,0),rm);rd.save(f'{p}/ic_launcher_round.png')
os.makedirs(f'{res}/values',exist_ok=True)
open(f'{res}/values/ic_launcher_background.xml','w').write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#FFE9E4</color>\n</resources>\n')
for f in glob.glob(f'{res}/mipmap-anydpi-v26/*.xml'):
    open(f,'w').write('<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n    <background android:drawable="@color/ic_launcher_background"/>\n    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n</adaptive-icon>\n')
print('icons ok')
