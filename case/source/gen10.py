# Açık sandviç v1.0: iki plaka (3 mm) + alt iskelet + üst iskelet. gen04'ün test edilmiş modül yerleri aynen kullanılır.
# z=0 alt plakanın ÜST yüzü. Alt plaka -3..0, üst plaka 30..33. Aralık 30 = iskelet 2,5 + direk 25 + iskelet 2,5.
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
STAND=[(2.5,5.5),(75.5,5.5),(2.5,70.5),(75.5,70.5),(2.5,131),(75.5,131),(2.5,164.5),(75.5,164.5)]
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
frame=rs(-1.5,1.0,79.5,169.0,6.5)-rs(4.0,6.5,74.0,163.5,3)
ties=sq(-1,68,79,73)+sq(-1,128.5,79,133.5)+sq(33,2,37,80)
tabs=CrossSection()
for s in STAND: tabs+=ci2(*s,8.4)
fl=(foot+pads+bars+frame+ties)^rs(-1.5,0,79.5,170,6.5)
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
for s in STAND: alt_isk-=cyl(*s,3.4,-1,20)
alt_isk+=box(35.9,WALL-.01,37.7,8,0,14)   # jak duvarına destek kaburgası
# alt plakaya sabitleme yok: vidalar arasında sıkışır
# ---- PİL KAPAĞI ----
pil_kapak=box(x0-CL-1.6,y0-1.6-CL,x0+w+CL+1.6,y0+h+CL+1.6,13.0,14.0)
for (a,b,c,d) in [(x0+.4,y0+8,x0+1.6,y0+20),(x0+w-1.6,y0+8,x0+w-.4,y0+20),(x0+.4,y0+34,x0+1.6,y0+46),(x0+w-1.6,y0+34,x0+w-.4,y0+46)]:
    pil_kapak+=box(a,b,c,d,12.45,13.0)
for xx in (30,42.75,55.5):
    for yy in (84,101.5,119): pil_kapak-=cyl(xx,yy,7,12,15)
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
ust_pla=ust_plaka-box(P['oled'][0]-15.5,P['oled'][1]-9.2,P['oled'][0]+15.5,P['oled'][1]+9.2,ZU-1,T+1)   # opak deneme plakası için ekran penceresi
# ---- ÜST İSKELET ----
Z0=ZU-TAB
u=frame-CrossSection()
u=u^rs(-1.5,1.0,79.5,169,6.5)
u+=sq(-1,2.0,79,7.6)                                   # üst kiriş
u+=rs(-1.5,57.4,79.5,125.6,2)                          # tuş bandı
u+=sq(47.2,37.8,79,42.4)+sq(47.2,27.2,52.8,42.4)+sq(69.2,27.2,79,42)  # fonksiyon kartı kolu
u+=sq(-1,37.2,15.2,41.8)                               # OLED sol alt kol
for y in (138.2,157.8): u+=sq(-1,y-3,29.4,y+3)+sq(49.7,y-3,79,y+3)
u+=sq(23.4,138,29.4,158)+sq(49.7,138,55.7,158)
for s in STAND: u+=ci2(*s,8.4)
u=u.offset(.8,JR).offset(-.8,JR)
ust_isk=ex(u,Z0,ZU)
# OLED kulakları + pimler (kart üstü ZU-1,7)
ox,oy,_,_=P['oled']; my0=oy-OLED_ACT; mx0=ox-35.65/2
for (a,b,c,d) in [(10.5,6,16.6,13.2),(40.4,6,46.5,13.2),(10.5,37,15.2,41.9),(41.8,37,47.4,41.9)]:
    ust_isk+=box(a,b,c,d,ZU-1.6,ZU)
oledz=box(mx0-.4,my0-.4,mx0+36.05,my0+34.1,ZU-12,ZU-1.6)
ust_isk-=oledz
ust_isk-=box(mx0,my0+5.2,mx0+35.65,my0+25.8,ZU-2,ZU+.01)+box(mx0+4.7,my0+25.4,mx0+30.95,my0+30.3,ZU-2,ZU+.01)
OLED_HOLES=[(ox+dx,my0+33.7/2+dy) for dx in (-15,15) for dy in (-14.15,14.15)]
for (x,y) in OLED_HOLES: ust_isk+=cyl(x,y,3.2,ZU-1.7-1.6-1.4,ZU)
# tuş yuvaları: üstte KH delik, altta flanş cebi
for (x,y) in P['keys']:
    ust_isk-=box(x-KF/2-.2,y-KF/2-.2,x+KF/2+.2,y+KF/2+.2,Z0-1,ZU+.01)
# strum: içten bakır cebi, dışta 12 bölüm çizgisi
ust_isk-=box(sx,sy,sx+sw,sy+sh,Z0-1,ZU+.01)
tus_ada=ex(KB,ZU,T); strum_ada=ex(SB,ZU,T)-box(sx,sy,sx+sw,sy+sh,ZU-1,T-1.2)
for (x,y) in P['keys']:
    tus_ada-=box(x-KH/2,y-KH/2,x+KH/2,y+KH/2,ZU-1,T+1)+box(x-KF/2-.2,y-KF/2-.2,x+KF/2+.2,y+KF/2+.2,ZU-1,T-2.4)
for i in range(1,12):
    xx=sx+sw*i/12; strum_ada-=box(xx-.3,sy+1,xx+.3,sy+sh-1,T-.4,T+1)
# kart direkleri (M3x10 kendi dişini açar, 2,6 delik)
KPOST=[(7.5,83.3),(70.5,83.3),(7.5,115.5),(70.5,115.5)]
PPOST=[(18,60.6),(60,60.6)]
FPOST=[(50,30.4),(72,30.4),(60.88,5.2)]
for (x,y) in KPOST+PPOST+FPOST:
    d=5.4 if y==5.2 else 6.0
    ust_isk+=cyl(x,y,d,ZBOARD,ZU); ust_isk-=cyl(x,y,2.6,ZBOARD-.1,ZU-.8)
for (x,y) in JOY_HOLES:
    ust_isk+=cyl(x,y,6.2,JOY_PCB_TOP,ZU); ust_isk-=cyl(x,y,2.6,JOY_PCB_TOP-.1,JOY_PCB_TOP+9)
# boşluklar: joystick kubbesi, düğme kapakları, pot ve enkoder gövdeleri
ust_isk-=cyl(39,148,29,JOY_PCB_TOP,T+1)
ust_isk-=box(38.4-9.8,148-13,39.4+9.8+.2,148+13,JOY_PCB_TOP,ZU-1.2)
for n,x,y in P['btn']: ust_isk-=cyl(x,y,14.0,ZBOARD+.01,ZU+.01)
for n,x,y in P['knobs']: ust_isk-=cyl(x,y,13.4,Z0-1,ZU+.01)
for s in STAND: ust_isk-=cyl(*s,3.4,0,40)
direk=(Manifold.cylinder(25,3.5,3.5)-Manifold.cylinder(25.1,1.3,1.3).translate((0,0,-.05)))
top=ust_plaka+ust_isk+tus_ada+strum_ada; bot2=alt_plaka+alt_isk
bot=bot2
P['board_k']=(3,80,72,42.4); P['board_p']=(3,43,72,21); P['bboard']=(46.8,2.4,27.6,34.6)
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
        tm=trimesh.Trimesh(v,f,process=False);tm.export(f'/tmp/cad/out10/{name}.stl')
        t2=trimesh.load(f'/tmp/cad/out10/{name}.stl')
        if t2.is_watertight and abs(t2.volume-m.volume())<30: break
    else: print('UYARI su geçirmez değil',name)
    print(name,'hacim cm3',round(m.volume()/1000,1),'parça',len(m.decompose()),[round(x,1) for x in m.bounding_box()])
if __name__=='__main__':
    for n,m in dict(alt_plaka=alt_plaka,ust_plaka_pla=ust_pla.rotate((180,0,0)).translate((0,170,T)),alt_iskelet=alt_isk,ust_iskelet=ust_isk.rotate((180,0,0)).translate((0,170,ZU)),tus_adasi=tus_ada.rotate((180,0,0)).translate((0,170,T)),strum_adasi=strum_ada.rotate((180,0,0)).translate((0,170,T)),direk_25mm=direk,pil_kapagi=pil_kapak.rotate((180,0,0)).translate((0,170,14)),tus_kapagi=keycap10(),fonksiyon_kapagi=fncap10(),pot_dugmesi=potknob(),enkoder_dugmesi=encknob()).items(): save(m,n)

    import ezdxf
    from shapely.geometry import Polygon,LinearRing
    for nm,cs in (('alt_plaka',alt2d),('ust_plaka',ust2d)):
        d=ezdxf.new();d.units=4;ms=d.modelspace();polys=cs.to_polygons();rings=[LinearRing(q) for q in polys]
        for q in polys:
            q=np.array(q);c=(q.min(0)+q.max(0))/2;rr=np.hypot(*(q-c).T)
            if rr.max()-rr.min()<.02: ms.add_circle(c,rr.mean())
            else: ms.add_lwpolyline(q.tolist(),close=True)
        d.saveas(f'/tmp/cad/out10/{nm}_lazer.dxf')
        ds=sorted((round(rings[i].distance(rings[j]),2),[round(v,1) for v in rings[i].centroid.coords[0]],[round(v,1) for v in rings[j].centroid.coords[0]]) for i in range(len(rings)) for j in range(i))
        print(nm,'en dar akrilik köprüler',ds[:5])
