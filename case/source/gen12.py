# Açık sandviç v1.2: iki plaka (3 mm) + alt iskelet. Kartlar ve joystick alt iskeletin ayaklarında durur; üst plakada yalnız 6 direk ve 2 ekran vidası var. gen04'ün test edilmiş modül yerleri aynen kullanılır.
# z=0 alt plakanın ÜST yüzü. Alt plaka -3..0, üst plaka 30..33. Aralık 30 = iskelet 2,5 + direk 25 + pul 2,5.
import os
HERE=''   # bu klasörün içinden çalıştır
src=open(HERE+'gen04.py').read().split('def save(')[0]
def rep(a,b):
    global src
    assert a in src,a; src=src.replace(a,b)
rep("P['screws']=[(6.5,6.5),(W-6.5,39.5),(6.5,133),(W-6.5,133)]","P['screws']=[]")
rep("W,L,T=78.0,170.0,32.0","W,L,T=78.0,170.0,33.0")
rep("PANEL=2.4","PANEL=3.0")
rep("('SEQ',54.5,11),('HOLD',68.5,11),('CHAR',61.5,27)","('SEQ',53.26,15.2),('HOLD',68.5,15.2),('CHAR',60.88,30.44)")
rep("P['strip']=(6,67,66,13)","P['strip']=(9.5,67,59,13)")
rep("148-26.8/2,34.1,26.8,9.0,'joy'","148-26.8/2,34.1,26.8,10.0,'joy'")
rep("JOY_PCB_TOP=9.0+1.6","JOY_PCB_TOP=10.0+1.6")
exec(src)
PX0,PX1=-3.0,81.0            # plakalar iskeletten yanlarda 3 mm geniş: tuş çevresinde yeterli akrilik kalsın
ZBOARD=22.0; TAB=2.5
STAND=[(2.5,5.5),(75.5,5.5),(2.5,70.5),(75.5,70.5),(2.5,164.5),(75.5,164.5)]
# kart ayakları: vidalı (üstten M3 x 10) ve yalnız dayama olanlar
KPOST=[(5,118.5),(73,118.5),(73,83)]; PPOST=[(42,63.5),(55.5,63.5)]; FPOST=[(61,39.5),(72,30.4)]
REST=[(59.2,22.0,4.0),(72.2,21.6,4.4)]
JR=manifold3d.JoinType.Round
def sq(x0,y0,x1,y1): return CrossSection.square((x1-x0,y1-y0)).translate((x0,Y(y1)))
def ci2(x,y,d): return CrossSection.circle(d/2).translate((x,Y(y)))
def rs(x0,y0,x1,y1,r): return rrect(x1-x0,y1-y0,r).translate(((x0+x1)/2,Y((y0+y1)/2)))
def ex(c,z0,z1): return Manifold.extrude(c,z1-z0).translate((0,0,z0))
PLATE=rs(PX0,0,PX1,L,R)
HOLES=CrossSection()
for s in STAND: HOLES+=ci2(*s,3.4)
# ---- ALT PLAKA ----
alt2d=PLATE-HOLES
alt_plaka=ex(alt2d,-3,0)
# ---- ALT İSKELET: v0.4 alt kasadan ----
keepw=box(35,-1,51,WALL+.01,0,14)+box(45.5,L-WALL-.7,71.6,L+1,0,10)+box(W-WALL-.01,46.5,W+1,66.7,0,14)
inner=ex(rs(WALL+.01,WALL+.01,W-WALL-.01,L-WALL-.01,R-WALL),0,20)
raw=(bot^(inner+keepw))
# köşelerde duvar parçası kalmasın
up=raw^box(-5,-5,W+5,L+5,2,20)
foot=up.slice(2.6).offset(2.6,JR)
pads=sq(2.3,76,20.65,113)+sq(39,22.5,55,43)+sq(46.9,139.8,69.5,170)
bars=sq(22,82,63,87)+sq(22,99,63,104)+sq(22,116,63,121)
frame=rs(-1.5,1.0,79.5,169.0,6.5)-rs(2.6,5.1,75.4,164.9,3)
ties=sq(-1,68,79,73)+sq(-1,128.5,79,133.5)+sq(33,2,37,80)
tabs=CrossSection()
jpad=sq(22.6,130,30.2,161.5)+sq(48.9,130,56.4,140)
for s in STAND: tabs+=ci2(*s,8.4)
bpad=sq(-1,114.5,10,122.5)+sq(68,79,79,87)+sq(68,114.5,79,122.5)+sq(38,59.5,63,67.5)+sq(38,64,42,75)+sq(57.5,19.5,79,24)+sq(68,24,79,34)+sq(57,36,79,43)
fl=(foot+pads+bars+frame+ties+jpad+bpad)^rs(-1.5,0,79.5,170,6.5)
fl=(fl.offset(-1.2,JR).offset(1.2,JR)+tabs).offset(1.0,JR).offset(-1.0,JR)^rs(-2.0,0,80,170,7)
floor=ex(fl,0,2)
alt_isk=floor+up
# jak/USB kesikleri taban ekiyle dolmasın, vida bölgeleri
for s in STAND: alt_isk-=cyl(*s,7.6,TAB,20)
for s in STAND: alt_isk+=cyl(*s,8.4,0,TAB)
# pil kafesi: duvarlar 13 mm'ye çıkar (anten altındaki kısım alçak kalır)
x0,y0,w,h,z=MODS[2][1:6]
for a in [(x0-CL-1.6,y0+2,x0-CL,y0+h+1.6),(x0+w+CL,y0-1.6,x0+w+CL+1.6,y0+h+1.6),(30.5,y0-1.6-CL,x0+w+CL,y0-CL),(x0-CL,y0+h+CL,x0+18,y0+h+CL+1.6),(x0+36,y0+h+CL,x0+w+CL,y0+h+CL+1.6)]:
    alt_isk+=box(*a,FLOOR,13.0)
for s in STAND: alt_isk-=cyl(*s,3.45,-1,20)
alt_isk+=box(35.9,WALL-.01,37.7,8,0,14)   # jak duvarına destek kaburgası
# joystick ayakları: üç köşe (dördüncüsü şarj kartının üstüne geliyor)
JOYP=[JOY_HOLES[0],JOY_HOLES[1],JOY_HOLES[2]]
jz0=MODS[6][5]
for (x,y) in JOYP: alt_isk+=cyl(x,y,6.2,0,jz0-2)+cyl(x,y,5.2,0,jz0)   # üst 2 mm ince: lehimlere değmesin
alt_isk-=box(46.9-CL,140.3-CL,69.7,150,FLOOR,5.7)      # şarj kartı yukarıdan girsin
for (x,y) in JOYP: alt_isk-=cyl(x,y,2.6,1.2,jz0+1)
for (x,y) in KPOST+PPOST+FPOST: alt_isk+=cyl(x,y,6.2,0,ZBOARD-1.6)+Manifold.cylinder(3,4.6,3.1).translate((x,Y(y),2))
for (x,y,d) in REST: alt_isk+=cyl(x,y,d,0,ZBOARD-1.65)
alt_isk+=box(x0-CL-1.6,78,x0-CL,86,12.9,ZBOARD-1.65)       # tuş kartının sol üst dayaması: pil kafesinin duvarı
for (x,y) in KPOST+PPOST+FPOST: alt_isk-=cyl(x,y,2.6,ZBOARD-1.6-11,ZBOARD)
# alt plakaya sabitleme yok: vidalar arasında sıkışır
# ---- PİL KAPAĞI ----
pil_kapak=box(x0-CL-1.6,y0-1.6-CL,x0+w+CL+1.6,y0+h+CL+1.6,13.0,14.0)
for (a,b,c,d) in [(x0+.4,y0+8,x0+1.6,y0+20),(x0+w-1.6,y0+8,x0+w-.4,y0+20),(x0+.4,y0+34,x0+1.6,y0+46),(x0+w-1.6,y0+34,x0+w-.4,y0+46)]:
    pil_kapak+=box(a,b,c,d,12.45,13.0)
for xx in (30,42.75,55.5):
    for yy in (84,101.5,119): pil_kapak-=cyl(xx,yy,7,12,15)
pil_kapak-=box(x0-CL-1.8,77.7,x0-CL+.2,86.3,12,15)
# ---- ÜST PLAKA ----
sx,sy,sw,sh=P['strip']; KH,KF=15.4,16.4
k4=P['keys'][:4]; k3=P['keys'][4:]
def rowr(ks,m,r=2.5): return rs(ks[0][0]-KF/2-.2-m,ks[0][1]-KF/2-.2-m,ks[-1][0]+KF/2+.2+m,ks[0][1]+KF/2+.2+m,r)
def fil(c,r): return c.offset(r,JR).offset(-2*r,JR).offset(r,JR)
KB=fil(rowr(k4,1.6)+rowr(k3,1.6),1.8)          # tuş adası (iskelet), plakadaki açıklık 0,25 büyük
SB=rs(sx-1.6,sy-1.2,sx+sw+1.6,sy+sh+1.2,2.5)    # strum adası
ust2d=PLATE-HOLES-KB.offset(.25,JR)-SB.offset(.25,JR)-ci2(P['joy'][0],P['joy'][1],P['joy'][2])
for n,x,y in P['btn']: ust2d-=ci2(x,y,10.6)
for n,x,y in P['knobs']: ust2d-=ci2(x,y,7.4 if n=='KEY' else 8.6)
ust_plaka=ex(ust2d,ZU,T)

# ---- EKRAN VE DİREK PULLARI ----
ox,oy,_,_=P['oled']; my0=oy-OLED_ACT; mx0=ox-35.65/2
OLED_HOLES=[(ox+dx,my0+33.7/2+dy) for dx in (-15,15) for dy in (-14.15,14.15)]
OLEDV=[OLED_HOLES[0],OLED_HOLES[2]]              # ekranı üstteki iki deliğinden asıyoruz
for (x,y) in OLEDV: ust2d-=ci2(x,y,3.4)
ust_plaka=ex(ust2d,ZU,T)
def ring(d,z0,z1,x,y): return cyl(x,y,d,z0,z1)-cyl(x,y,3.4,z0-1,z1+1)
PUL=Manifold()
for (x,y) in OLEDV: PUL+=ring(6.0,ZU-1.7,ZU,x,y)
for (x,y) in STAND: PUL+=ring(7.4,ZU-2.5,ZU,x,y)
# PLA deneme plakası: pullar plakayla tek parça
ust_pla=ex(ust2d,ZU,T)
for (x,y) in OLEDV: ust_pla=ust_pla+cyl(x,y,6.0,ZU-1.7,T)-cyl(x,y,3.5,ZU-2,T+1)
for (x,y) in STAND: ust_pla=ust_pla+cyl(x,y,7.4,ZU-2.5,ZU+1)-cyl(x,y,3.5,ZU-3,T+1)
ust_pla=ust_pla-box(ox-15.5,oy-9.2,ox+15.5,oy+9.2,ZU-1,T+1)
# tuş adası: alttan girer, plakanın altında 1,5 mm kenarı var, ayakları tuş kartına basar (yapıştırma yok)
KFL=KB.offset(1.5,JR)
tus_ada=ex(KB,ZU,T)+ex(KFL,ZU-1.6,ZU)
LEG=CrossSection()
for (x,y) in [(12.33,85.7),(65.67,85.7),(39,85.7),(21.22,124.1),(56.78,124.1)]: LEG+=sq(x-4,y-2.6,x+4,y+2.6)
LEG=(LEG^KFL.offset(-.03,JR))
for (x,y) in P['keys']: LEG-=sq(x-KF/2-.2,y-KF/2-.2,x+KF/2+.2,y+KF/2+.2)
tus_ada+=ex(LEG,ZBOARD+.1,ZU)
for (x,y) in P['keys']:
    tus_ada-=box(x-KH/2,y-KH/2,x+KH/2,y+KH/2,ZU-3,T+1)+box(x-KF/2-.2,y-KF/2-.2,x+KF/2+.2,y+KF/2+.2,ZU-3,T-2.4)
# strum adası: üstten girer, 1 mm kalın kenarı plakaya basar (ince çift taraflı bant)
strum_ada=ex(SB,ZU,T)+ex(SB.offset(1.4,JR),T,T+1)-box(sx,sy,sx+sw,sy+sh,ZU-1,T-.2)
for i in range(1,12):
    xx=sx+sw*i/12; strum_ada-=box(xx-.3,sy+1,xx+.3,sy+sh-1,T+.6,T+2)
direk=(Manifold.cylinder(25,3.5,3.5)-Manifold.cylinder(25.1,1.3,1.3).translate((0,0,-.05)))
top=ust_plaka+PUL+tus_ada+strum_ada; bot2=alt_plaka+alt_isk
bot=bot2
P['board_k']=(0,74.6,78,47.8); P['board_p']=(3,43,72,24); P['bboard']=(46.8,2.4,27.6,40)
# ---- KAPAKLAR ----
FLZ=ZBOARD+5.8
def keycap10():
    zt=T+1.8; st=ZBOARD+TACT_H
    c=Manifold.extrude(rrect(KH-.5,KH-.5,2.0),zt-FLZ)+Manifold.extrude(rrect(KF,KF,2.2),1.0)
    return c-Manifold.cylinder(st-FLZ,3.7,3.7).translate((0,0,-.001))
def fncap10():
    zt=T+1.6; st=ZBOARD+TACT_H
    c=Manifold.cylinder(zt-FLZ,5.0,5.0)+Manifold.cylinder(1.0,6.5,6.5)
    return c-Manifold.cylinder(st-FLZ,3.7,3.7).translate((0,0,-.001))
def dcut(m,r,flat,z1):   # D mil: düz kısım 4,55
    hole=Manifold.cylinder(z1,r,r)-Manifold.cube((10,10,z1+1)).translate((flat-r,-5,-.5))
    return m-hole.translate((0,0,-.01))
def potknob():
    c=Manifold.cylinder(12.6,5.5,5.2).translate((0,0,4.0))+Manifold.cylinder(4.01,3.8,3.8)
    return c-Manifold.cylinder(15.8,3.1,3.1).translate((0,0,-.01))
def encknob():
    c=Manifold.cylinder(16.8,6.5,6.2)
    return c-Manifold.cylinder(15.9,3.05,3.05).translate((0,0,-.01))-Manifold.cylinder(2.9,5.6,5.6).translate((0,0,-.01))
def save(m,name):
    m=m.simplify(0.005)
    import itertools
    for tol,nd in itertools.product((.005,.01,.02,.03,.05),(None,2,3,4)):
        me=m.simplify(tol).to_mesh();v=np.asarray(me.vert_properties)[:,:3].astype(float);f=np.asarray(me.tri_verts)
        if nd: v=np.round(v,nd)
        tm=trimesh.Trimesh(v,f,process=False);tm.export(f'/tmp/cad/out12/{name}.stl')
        t2=trimesh.load(f'/tmp/cad/out12/{name}.stl')
        if t2.is_watertight and abs(t2.volume-m.volume())<30: break
    else: print('UYARI su geçirmez değil',name)
    print(name,'hacim cm3',round(m.volume()/1000,1),'parça',len(m.decompose()),[round(x,1) for x in m.bounding_box()])
if __name__=='__main__':
    for n,m in dict(alt_plaka=alt_plaka,ust_plaka_pla=ust_pla.rotate((180,0,0)).translate((0,170,T)),alt_iskelet=alt_isk,tus_adasi=tus_ada.rotate((180,0,0)).translate((0,170,T)),strum_adasi=strum_ada.rotate((180,0,0)).translate((0,170,T+1)),direk_25mm=direk,pul_2_5mm=ring(7.4,0,2.5,20,20),ekran_pulu_1_7mm=ring(6.0,0,1.7,20,20),pil_kapagi=pil_kapak.rotate((180,0,0)).translate((0,170,14)),tus_kapagi=keycap10(),fonksiyon_kapagi=fncap10(),pot_dugmesi=potknob(),enkoder_dugmesi=encknob()).items(): save(m,n)

    import ezdxf
    from shapely.geometry import Polygon,LinearRing
    for nm,cs in (('alt_plaka',alt2d),('ust_plaka',ust2d)):
        d=ezdxf.new();d.units=4;ms=d.modelspace();polys=cs.to_polygons();rings=[LinearRing(q) for q in polys]
        for q in polys:
            q=np.array(q);c=(q.min(0)+q.max(0))/2;rr=np.hypot(*(q-c).T)
            if rr.max()-rr.min()<.02: ms.add_circle(c,rr.mean())
            else: ms.add_lwpolyline(q.tolist(),close=True)
        d.saveas(f'/tmp/cad/out12/{nm}_lazer.dxf')
        ds=sorted((round(rings[i].distance(rings[j]),2),[round(v,1) for v in rings[i].centroid.coords[0]],[round(v,1) for v in rings[j].centroid.coords[0]]) for i in range(len(rings)) for j in range(i))
        print(nm,'en dar akrilik köprüler',ds[:5])
