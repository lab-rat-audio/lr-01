# LR-01 kasası v0.2 (13 Ara: Ege'nin kumpas ölçümleriyle): parametrik üretici (manifold3d). Ölçüler mm.
# Koordinat: üstten bakış x: 0..W (sol->sağ), y: 0..L (üst uç -> alt uç). 3D'de Y = L - y, Z yukarı.
import numpy as np, trimesh, json, sys
from manifold3d import Manifold, CrossSection
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
Manifold.set_circular_segments if False else None
import manifold3d; manifold3d.set_circular_segments(64)

W,L,T=78.0,170.0,32.0      # dış ölçü
ZB=18.0                      # alt kasa yüksekliği (ek yeri)
WALL=2.0; PANEL=2.4; FLOOR=2.0; R=8.0
ZT=T; ZU=T-PANEL             # panel üstü / altı
BOARD_D=11.0                 # panel üstünden kontrol kartı üst yüzüne derinlik
ZBOARD=T-BOARD_D             # 21
DEB=0.6                      # oyma derinliği
P=dict()
P['oled']=(28.5,24,31,18.4)      # v0.1: pencere ekranın gerçek görünür alanına hizalandı (pinler üstte)      # pencere merkezi x,y, genişlik, yükseklik
P['btn']=[('SEQ',54.5,11),('HOLD',68.5,11),('CHAR',61.5,27)]
P['knobs']=[('KEY',11,50),('TONE',25,50),('LIFE',39,50),('ROOM',53,50),('VOL',67,50)]
P['strip']=(6,67,66,13)
PITCH=17.78; KEY=15.0
P['keys']=[(39+dx,96) for dx in (-1.5*PITCH,-.5*PITCH,.5*PITCH,1.5*PITCH)]+[(39+dx,96+PITCH) for dx in (-PITCH,0,PITCH)]
P['joy']=(39,148,26)
P['screws']=[(6.5,6.5),(W-6.5,39.5),(6.5,133),(W-6.5,133)]  # v0.1: HOLD ve TP4056'dan kaçmak için yanlara alındı
P['board']=(3,44,72,83)      # kontrol kartı: x,y,w,h (delikli plaket)
P['board_posts']=[(6.5,60),(71.5,60),(6.5,123.5),(71.5,123.5)]  # v0.1: enkoder ve VOL potundan uzak
P['bboard']=(47,4,27,31)     # fonksiyon tuşu kartı
P['bboard_posts']=[(52,33),(72,32.5)]

def Y(y): return L-y
def rrect(w,h,r): return CrossSection.square((w-2*r,h-2*r),center=True).offset(r,manifold3d.JoinType.Round)
def box(x0,y0,x1,y1,z0,z1):  # üstten bakış koordinatları
    return Manifold.cube((x1-x0,y1-y0,z1-z0)).translate((x0,Y(y1),z0))
def cyl(x,y,d,z0,z1): return Manifold.cylinder(z1-z0,d/2,d/2).translate((x,Y(y),z0))
def shell_outer(z0,z1,off=0):
    return Manifold.extrude(rrect(W-2*off,L-2*off,max(R-off,.5)),z1-z0).translate((W/2,L/2,z0))
def text_cs(s,size,halign='center'):
    tp=TextPath((0,0),s,size=size,prop=FontProperties(family='DejaVu Sans',weight='bold'))
    polys=[p for p in tp.to_polygons() if len(p)>2]
    cs=CrossSection([np.array(p,dtype=float) for p in polys],manifold3d.FillRule.EvenOdd)
    b=cs.bounds(); cx=(b[0]+b[2])/2; cy=(b[1]+b[3])/2
    return cs.translate((-cx,-cy))
def text3d(s,x,y,z0,h,size=5.0):
    return Manifold.extrude(text_cs(s,size),h).translate((x,Y(y),z0))

# ---------------- ÜST KASA ----------------
top=shell_outer(ZB,T)-shell_outer(ZB-1,ZU,WALL)
# vida kuleleri (ısıl gömme somun M3: 4.0 mm delik, 6 mm derin)
for (x,y) in P['screws']:
    top+=cyl(x,y,7.5,ZB,ZU)
    top-=cyl(x,y,4.0,ZB-.1,ZB+6)
# OLED penceresi ve modül rayları
ox,oy,ow,oh=P['oled']; top-=box(ox-ow/2,oy-oh/2,ox+ow/2,oy+oh/2,ZU-1,T+1)
OLED_ACT=(6.35+25.3)/2  # modülün üst kenarından görünür alan merkezine (ölçülecek)
mx0,my0=ox-35.65/2-.3,oy-OLED_ACT  # modül 35.65x33.7, pin başlığı üst kenarda
for (a,b,c,d) in [(mx0-1.2,my0,mx0,my0+33.9),(mx0+36.25,my0,mx0+37.45,my0+33.9)]:
    top+=box(a,max(b,11.5),c,d,ZU-4,ZU)
# v0.2: OLED'in 4 deliğine oturan pimler (kart üstü ZU-1.7; delikler 30 x 28.3)
OLED_HOLES=[(ox+dx,my0+33.7/2+dy) for dx in (-15,15) for dy in (-14.15,14.15)]
for (x,y) in OLED_HOLES:
    top+=cyl(x,y,3.0,ZU-1.7-1.6-1.2,ZU)   # sadece pim: cam panele dayanıyor
# v0.2: joystick üst kasaya asılı (4 ayak, M3 vida alttan; delikler 26.25 x 19.55)
JOY_PCB_TOP=9.0+1.6
JOY_HOLES=[(39-16.5+(34.1-26.25)/2+dx,148+dy) for dx in (0,26.25) for dy in (-19.55/2,19.55/2)]
for (x,y) in JOY_HOLES:
    top+=cyl(x,y,5.0,JOY_PCB_TOP,ZU); top-=cyl(x,y,2.5,JOY_PCB_TOP-.1,JOY_PCB_TOP+7)
# fonksiyon tuşları
for (n,x,y) in P['btn']:
    top-=cyl(x,y,10.4,ZU-1,T+1)
# düğmeler (enkoder M7 somunla panele, potlar kart üstünde)
for (n,x,y) in P['knobs']:
    top-=cyl(x,y,7.6 if n=='KEY' else 8.4,ZU-1,T+1)
# strum şeridi: içten cep (1.2 mm kalır), üstte 12 bölüm çizgisi
sx,sy,sw,sh=P['strip']
top-=box(sx,sy,sx+sw,sy+sh,ZU-1,ZU+1.2)
top-=box(sx-.5,sy-.5,sx+sw+.5,sy+sh+.5,T-.3,T+1)
for i in range(1,12):
    xx=sx+sw*i/12; top-=box(xx-.3,sy+1.5,xx+.3,sy+sh-1.5,T-.7,T+1)
# akor tuşları
for (x,y) in P['keys']:
    top-=box(x-KEY/2-.3,y-KEY/2-.3,x+KEY/2+.3,y+KEY/2+.3,ZU-1,T+1)
# joystick
jx,jy,jd=P['joy']; top-=cyl(jx,jy,jd,ZU-1,T+1)
top-=Manifold.extrude(CrossSection.circle(jd/2+2.2)-CrossSection.circle(jd/2+1.5),DEB+1).translate((jx,Y(jy),T-DEB))
# kontrol kartı ayakları (M2.5 vida için 2.2 delik)
for (x,y) in P['board_posts']+P['bboard_posts']:
    top+=cyl(x,y,5.5,ZBOARD,ZU); top-=cyl(x,y,2.2,ZBOARD-.1,ZBOARD+6)
# alt uçta usb/jack yarıkları ek yerine taşıyorsa
# ---------------- ALT KASA ----------------
bot=shell_outer(0,ZB)-shell_outer(FLOOR,ZB+1,WALL)
for (x,y) in P['screws']:
    bot+=cyl(x,y,7.5,0,ZB)
    bot-=cyl(x,y,3.4,-1,ZB+1); bot-=cyl(x,y,6.2,-1,3.2)   # M3 havşa
# modül ayakları: (isim, x0,y0,w,h, pcb alt z, delikler)
ESP_ANT=7.2   # anten kart kenarından taşıyor
JACK_REC=0.0   # v0.2e: gövde iç duvara dayanır, yuvarlak burun duvarın içinden geçer
JACK_D=5.0     # jak burnunun dış çapı (Ege ölçtü)
DAC_JX=2.0; DAC_JC=4.8; DAC_JZ=2.4   # jak taşması, jaklı kenardan jak merkezi, kart üstünden jak merkezi
USB_REC=0.5   # v0.3b: şarj kartının ucu duvara içten 0,5 mm girer, USB-C dış yüzeyle aynı hizada
MODS=[
 ('ESP32-S3 DevKitC-1',5.5,11,28.3,57.2,6.0,'esp'),   # v0.3: sola ve aşağı (jak üst duvara)
 ('PCM5102A DAC',38,WALL+.2,31.7,16.7,5.0,'dac'),     # v0.3: yatay, jak solda, burun üst duvara   # v0.2: 180° dönük, jak sağ duvara bakıyor
 ('LiPo 104050',22.6,75.8,40.3,51.3,FLOOR,'bat'),   # v0.4: Sertec 104050 ölçüldü 10.1x40x51 (+0.3 pay), kablo kısa kenardan (alt uç)
 ('MT3608',2.3,76,18.35,37,3.0,'mt'),            # v0.2c: boy 37 (yeniden ölçüldü)
 ('MPU-6050',39,22.5,16,20.5,3.0,'mpu'),                                # v0.2: sağ üst köşeye taşındı
 ('TP4056',69.5-22.6,L-WALL+USB_REC-28.2,22.6,28.2,FLOOR+.2,'tp'),   # v0.2c: köpük değil ince çift taraflı bantla tabana; USB yüksekliği sabit               # v0.2: 28.2x22.55, joystick'in altına kayıyor
 ('KY-023 joystick',39-16.5,148-26.8/2,34.1,26.8,9.0,'joy'),
]
CL=0.15  # v0.2f: ilk baskıda 0 boşluk cuk oturdu, 0,5 bol kaldı (Ege)
def stops(x0,y0,w,h,z):
    x0-=CL; y0-=CL; w+=2*CL; h+=2*CL  # köşe tutucular (kart köpük bantla tabana yapışır, bunlar kaymasını önler)
    m=Manifold()
    for (cx,cy,sx,sy) in [(x0,y0,-1,-1),(x0+w,y0,1,-1),(x0,y0+h,-1,1),(x0+w,y0+h,1,1)]:
        ax=sorted([cx,cx+sx*1.6]); ay=sorted([cy,cy-sy*4]); bx=sorted([cx,cx-sx*4]); by=sorted([cy,cy+sy*1.6])
        m+=box(ax[0],ay[0],ax[1],ay[1],FLOOR,z+1.6); m+=box(bx[0],by[0],bx[1],by[1],FLOOR,z+1.6)
    return m
for (n,x0,y0,w,h,z,k) in MODS:
    if k=='bat':  # pil yuvası, alt uçta kablo çıkışı için boşluk
        for (a,b,c,d) in [(x0-CL-1.6,y0,x0-CL,y0+h),(x0+w+CL,y0,x0+w+CL+1.6,y0+h),(x0,y0-1.6,x0+w-2,y0),(x0,y0+h,x0+18,y0+h+1.6),(x0+36,y0+h,x0+w,y0+h+1.6)]:
            bot+=box(a,b,c,d,FLOOR,FLOOR+5)
        continue
    if k=='esp':  # sadece iki kısa uçta destek: pin altları ve kablolar serbest
        bot+=box(x0+3.5,y0,x0+w-3.5,y0+5,FLOOR,z); bot+=box(x0+3.5,y0+h-1.5,x0+w-3.5,y0+h,FLOOR,z)   # v0.2d: pin sıralarından uzak
        bot+=box(x0-CL-1.6,y0,x0-CL,y0+4,FLOOR,z+1.6); bot+=box(x0+w+CL,y0,x0+w+CL+1.6,y0+4,FLOOR,z+1.6)
        bot+=box(x0-CL-1.6,y0+h-1.5,x0-CL,y0+h,FLOOR,z+1.6); bot+=box(x0+w+CL,y0+h-1.5,x0+w+CL+1.6,y0+h,FLOOR,z+1.6)
        continue
    if k=='dac':  # v0.2: jak üst uçta; iki destek kaburgası jak lehimleri ile pinler arasında
        bot+=box(x0+12,y0+1,x0+15,y0+h-1,FLOOR,z); bot+=box(x0+22,y0+1,x0+25,y0+h-1,FLOOR,z)
        continue  # köpük bant + jak duvardaki deliğe oturur
    if k=='joy': continue   # v0.2: üst kasaya vidalı
    bot+=stops(x0,y0,w,h,z)
# kesikler: üst uç (y=0): ESP32'nin iki USB-C'si (hangisinin "USB" olduğu kartına göre değişir) ve kulaklık jakı
ex0=MODS[0][1]; ew=MODS[0][3]; ez=MODS[0][5]+1.6
# v0.1b: ESP32 USB-C yarığı kapatıldı (Ege, 7 Ara). Yazılım Wi-Fi ile güncellenir; acil durumda kasa açılır.
# v0.2: kulaklık jakı sağ duvarda
# v0.3: kulaklık jakı ÜST duvarda
dx0,dz=MODS[1][1],MODS[1][5]
jz=dz+1.6+DAC_JZ; jx=dx0+DAC_JC; jy=0
bot-=Manifold.cylinder(WALL+2,JACK_D/2+.25,JACK_D/2+.25).rotate((-90,0,0)).translate((jx,Y(-1)-(WALL+2),jz))
bot-=Manifold.cylinder(.3+.01,JACK_D/2+.55,JACK_D/2+.25).rotate((-90,0,0)).translate((jx,Y(0)-.3,jz))
# alt uç (y=L): şarj USB-C
TP_USB_X=8.9   # v0.2d: USB-C merkezi, siyah şeritsiz (sol) kenardan (Ege: kenar 4.4 + 4.47); kart ortasında DEĞİL
tx0,tw,tz=MODS[5][1],MODS[5][3],MODS[5][5]+1.6
# v0.3b: jak gibi: USB-C'nin kendi şeklinde (köşeleri yuvarlak) dar delik, ağzı dış yüzeyle aynı hizada
bot-=Manifold.extrude(rrect(8.94+.5,3.26+.5,1.8),WALL+2).rotate((-90,0,0)).translate((tx0+TP_USB_X,Y(L+1),tz+1.6))
bot-=box(tx0-.2,L-WALL-.1,tx0+tw+.2,L-WALL+USB_REC,FLOOR,tz+.6)                    # içte kart ucu cebi (0,5 mm)
# sağ yan: güç anahtarı (v0.4c: kapak DIŞARIDAN tırnağa takılır; duvarda sığ cep, içinden tırnak yarığı)
SW_A,SW_B,SW_C=10.65,5.9,5.2      # gövde: y boyu, z eni, x yüksekliği (tırnak yönü)
SW_LW,SW_LT,SW_LH,SW_TR=3.0,3.0,5.4,3.35   # tırnak: y eni, z kalınlığı, gövdeden yüksekliği, kayma
CAP_L,CAP_H,CAP_T=11.0,5.0,1.8    # dış kapak (y, z, kalınlık)
REC=1.0                           # duvardaki cep derinliği (kalan duvar 1 mm)
SOCK=1.4                          # kapaktaki tırnak yuvası derinliği
SHIM=2.8                          # anahtarın arkasına konan kama (montaj boşluğu)
SWY,SWZ=58.0,8.0
xi=W-WALL
REC_L=CAP_L+SW_TR+2*CL; REC_H=CAP_H+2*CL
SLOT_L=SW_LW+SW_TR+2*CL; SLOT_H=SW_LT+2*CL
bot-=Manifold.extrude(rrect(REC_H,REC_L,1.0),REC+1).rotate((0,90,0)).translate((xi+WALL-REC,Y(SWY),SWZ))
bot-=Manifold.extrude(rrect(SLOT_H,SLOT_L,0.3),WALL+2).rotate((0,90,0)).translate((xi-1,Y(SWY),SWZ))
FX=xi+(WALL-REC)+0.2+SOCK-SW_LH   # gövde ön yüzü: tırnak ucu kapak yuvasının dibine gelir
bx1=FX; bx0=FX-SW_C; kx=bx0-SHIM   # kx: kamanın arka yüzü
sz0=SWZ-SW_B/2
bot+=box(kx-CL-1.6,SWY-SW_A/2-CL-1.6,bx1,SWY-SW_A/2-CL,FLOOR,SWZ+SW_B/2)      # yan yanaklar
bot+=box(kx-CL-1.6,SWY+SW_A/2+CL,bx1,SWY+SW_A/2+CL+1.6,FLOOR,SWZ+SW_B/2)
bot+=box(kx,SWY-SW_A/2,bx1,SWY+SW_A/2,FLOOR,sz0-CL)                           # alt taban (kama dahil)
PIN_CLR=1.3   # bacaklar gövde kalınlığının ortasından çıkıyor (aralık 4,7 mm, neredeyse tüm boy): arka dayama bacakların ALTINDA alçak bir çubuk
bot+=box(kx-CL-1.6,SWY-SW_A/2,kx-CL,SWY+SW_A/2,FLOOR,SWZ-PIN_CLR)               # arka dayama
bot+=box(FX+CL,SWY-SW_A/2,FX+CL+1.2,SWY-SW_A/2+2.0,FLOOR,SWZ+SW_B/2)          # ön dayamalar (gövde ileri kaçmasın)
bot+=box(FX+CL,SWY+SW_A/2-2.0,FX+CL+1.2,SWY+SW_A/2,FLOOR,SWZ+SW_B/2)
def swcap():
    # tablada sırt (yuva tarafı), yüz üstte. x=kayma yönü, y=yükseklik
    c=Manifold.extrude(rrect(CAP_L,CAP_H,0.9),CAP_T)
    for i in (-2.2,0,2.2): c+=Manifold.cube((0.7,CAP_H-1.0,0.5)).translate((i-.35,-(CAP_H-1.0)/2,CAP_T-.01))
    c-=Manifold.cube((SW_LW+.1,SW_LT+.1,SOCK+.01)).translate((-(SW_LW+.1)/2,-(SW_LT+.1)/2,-.01))
    return c
def swshim():
    # kama: yukarıdan indirilir
    # v0.4c: bacakların altında kalan düz çubuk (gövde ile arka dayama arasına, tabanın üstüne)
    return Manifold.cube((SHIM-CL,SW_A,(SWZ-PIN_CLR)-sz0))
# hoparlör yok; havalandırma yok
# ---------------- KAPAKLAR ----------------
TACT_H=7.4   # v0.4: Ege ölçtü
def keycap(num):
    stem_top=ZBOARD+TACT_H; top_z=T+1.8
    h=top_z-stem_top
    cap=Manifold.extrude(rrect(KEY,KEY,2.0),h)
    cap+=Manifold.extrude(rrect(KEY+2.0,KEY+2.0,2.4),1.0)        # tutma flanşı
    cap-=Manifold.cylinder(.5,3.6,3.6).translate((0,0,-.01))      # merkezleme
    return cap  # v0.1: numara yok, anlamı ekranda
def btncap():
    stem_top=ZBOARD+TACT_H; h=T+1.6-stem_top
    c=Manifold.cylinder(h,5.0,5.0)+Manifold.cylinder(1.0,6.6,6.6)
    return c-Manifold.cylinder(.5,3.6,3.6).translate((0,0,-.01))
def knobcap(d=11.0,above=10.0,stem=7.6,stem_down=4.0,sock=13.0,knurl=False,recess=None):
    # v0.1: düğme panel deliğinden aşağı inen bir boyunla mile daha derin oturur (12,5 mm milli RV09'da bile)
    h=above+stem_down
    c=Manifold.cylinder(above,d/2,d/2*0.94).translate((0,0,stem_down))
    if stem: c+=Manifold.cylinder(stem_down+.01,stem/2,stem/2)
    if recess: c-=Manifold.cylinder(recess[1]+.01,recess[0]/2,recess[0]/2).translate((0,0,-.01))
    if knurl:
        for i in range(24):
            a=2*np.pi*i/24
            c-=Manifold.cube((.8,.8,above+2),center=True).rotate((0,0,np.degrees(a))).translate((d/2*np.cos(a),d/2*np.sin(a),stem_down+above/2))
    c-=Manifold.cylinder(sock+.01,3.05,3.05).translate((0,0,-.01))
    return c

# iç parçalar dış yüzeyden taşmasın (TP tutucu çıkıntısı düzeltmesi)
bot=bot^shell_outer(0,ZB)
def save(m,name):
    me=m.to_mesh(); v=np.asarray(me.vert_properties)[:,:3]; f=np.asarray(me.tri_verts)
    tm=trimesh.Trimesh(v,f,process=False); tm.export(f'/tmp/cad/out04/{name}.stl')
    return dict(name=name,tris=int(len(f)),vol=round(m.volume()/1000,1),bbox=[round(x,1) for x in tm.bounds.flatten()])
import os; os.makedirs('/tmp/cad/out04',exist_ok=True)
info=[save(top,'ust_kasa'),save(bot,'alt_kasa')]
info.append(save(keycap(1),'tus_kapagi'))   # v0.1: 7 kapak aynı, yazısız
info.append(save(btncap(),'fonksiyon_tus_kapagi'))
info.append(save(swcap(),'anahtar_kapagi'))
info.append(save(swshim(),'anahtar_kamasi'))
info.append(save(knobcap(),'pot_dugmesi'))   # boyun 4 mm panelin içine iner
info.append(save(knobcap(d=13,above=12,stem=None,stem_down=0,sock=10.5,knurl=False,recess=(9.0,2.8)),'enkoder_dugmesi'))  # altta somun/burç yuvası
# simülasyon için yerleşim verisi
lay=dict(ver='v0.4',screws=P['screws'],W=W,L=L,T=T,ZB=ZB,ZU=ZU,ZBOARD=ZBOARD,keys=P['keys'],btn=P['btn'],knobs=P['knobs'],joy=P['joy'],oled=P['oled'],strip=P['strip'],
 mods=[dict(n=n,x0=x0,y0=y0,w=w,h=h,z=z,k=k) for (n,x0,y0,w,h,z,k) in MODS],board=P['board'],bboard=P['bboard'])
json.dump(dict(info=info,layout=lay),open('/tmp/cad/out04/layout.json','w'),indent=1)
for i in info: print(i)
