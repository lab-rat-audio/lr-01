# LR-01 sığma kontrolü: kartlar, gövdeler, pinler, lehim uçları, kablo demetleri, vidalar, kapaklar.
import sys,json
from manifold3d import Manifold
SRC=sys.argv[1] if len(sys.argv)>1 else '/tmp/cad/gen01.py'; VER=sys.argv[2] if len(sys.argv)>2 else 'v01'
G={};exec(open(SRC).read().split("if __name__")[0],G)
top,bot,W,L,T,ZU,ZB,ZBOARD,P=[G[k] for k in ('top','bot','W','L','T','ZU','ZB','ZBOARD','P')]
M={m[6]:m[1:6] for m in G['MODS']}
def B(x0,y0,x1,y1,z0,z1):return Manifold.cube((x1-x0,y1-y0,z1-z0)).translate((x0,L-y1,z0))
def Cy(x,y,d,z0,z1):return Manifold.cylinder(z1-z0,d/2,d/2).translate((x,L-y,z0))
C=[]
def add(n,g,bb,ok=(),kind='box',m=None):
    C.append(dict(n=n,g=g,m=m if m is not None else B(*bb),ok=set(ok),kind=kind,b=bb))
# ---------- ALT KASA ----------
x0,y0,w,h,z=M['esp'];pz=z+1.6
add('ESP32 kartı','esp',(x0,y0,x0+w,y0+h,z,pz))
add('ESP32 modülü (metal kalkan)','esp',(x0+5,y0+h-18,x0+w-5,y0+h,pz,pz+3.1))
add('ESP32 anteni (karttan taşan)','esp',(x0+5,y0+h,x0+w-5,y0+h+G['ESP_ANT'],pz,pz+1.0))
add('ESP32 USB-C ×2','esp',(x0+2.5,y0,x0+w-2.5,y0+7,pz,pz+3.2))
add('ESP32 küçük parçalar (düğmeler, regülatör)','esp',(x0+1,y0+7,x0+w-1,y0+h-18,pz,pz+2.0))
for xr in (x0+1.27,x0+w-1.27):
    add('ESP32 kısaltılmış pinler + lehimli kablolar','esp',(xr-1.6,y0+6,xr+1.6,y0+h-2,z-2.5,z))
add('Kablo demeti: ESP32 sol pin sırası','wire',(x0-3.4,y0+7.5,x0,y0+h-2.5,2.2,15.3),ok={'esp','mt','oled','board','joy','mpu','bb','dac'})
add('Kablo demeti: ESP32 sağ pin sırası','wire',(x0+w,y0+7.5,x0+w+3.4,y0+h-2.5,2.2,15.3),ok={'esp','mt','oled','board','joy','mpu','bb','dac'})
x0,y0,w,h,z=M['dac'];pz=z+1.6
add('DAC kartı','dac',(x0,y0,x0+w,y0+h,z,pz))
jc=x0+G['DAC_JC']
add('DAC jak gövdesi','dac',(jc-3.2,y0,jc+3.2,y0+12,pz,pz+5.0))
add('DAC jak burnu','dac',None,m=Manifold.cylinder(G['DAC_JX'],G['JACK_D']/2,G['JACK_D']/2).rotate((-90,0,0)).translate((jc,L-y0,pz+G['DAC_JZ'])),kind='cyl')
add('DAC jak lehimleri','dac',(x0+.5,y0,x0+10,y0+12,z-1.5,z))
add('DAC çipleri','dac',(x0+10,y0+1,x0+w-3.5,y0+h-1,pz,pz+2))
add('DAC pin sırası + kablolar','dac',(x0+w-3.5,y0+1,x0+w,y0+h-1,z-1.5,pz+3.4))
add('Kablolar: DAC → ESP32 (DAC üstünden)','wire',(M['esp'][0]+M['esp'][2],y0+h-4,x0+w,y0+h+1,pz+2.2,pz+5.6),ok={'dac','esp','mpu'})
x0,y0,w,h,z=M['bat']
add('LiPo pil (10,1 × 40 × 51, devre dahil)','bat',(x0+.15,y0+.15,x0+w-.15,y0+h-.15,z,z+10.4))
add('Pil kabloları','bat',(x0+20,y0+h,x0+30,y0+h+5.5,z+1,z+6))
x0,y0,w,h,z=M['mt'];add('MT3608 (trimpot dahil)','mt',(x0,y0,x0+w,y0+h,z,z+6.1))
add('Kablolar: MT3608 → ESP32 5V','wire',(x0+5,y0-8,x0+12,y0,z,z+4),ok={'mt','esp'})
x0,y0,w,h,z=M['mpu'];add('MPU-6050 (kablolar dahil)','mpu',(x0,y0,x0+w,y0+h,z,z+1.6+3))
add('Kablolar: MPU-6050 → ESP32','wire',(M['esp'][0]+M['esp'][2],y0+2,x0,y0+h-2,z+1.7,z+5),ok={'mpu','esp'})
x0,y0,w,h,z=M['tp'];pz=z+1.6
add('TP4056 kartı','tp',(x0,y0,x0+w,y0+h,z,pz))
add('TP4056 USB-C (yuvarlak uçlu)','tp',None,m=Manifold.extrude(G['rrect'](8.94,3.26,1.6),8.5).rotate((-90,0,0)).translate((x0+G['TP_USB_X'],L-(y0+h+1.5),pz+1.63)),kind='cyl')
add('TP4056 bileşenleri','tp',(x0+1,y0+1,x0+w-1,y0+h-7,pz,pz+1.6))
SWY,SWZ=G['SWY'],G['SWZ']
bx1=G['FX']
add('Güç anahtarı gövdesi','sw',(bx1-G['SW_C'],SWY-G['SW_A']/2,bx1,SWY+G['SW_A']/2,SWZ-G['SW_B']/2,SWZ+G['SW_B']/2))
add('Anahtar kaması','sw',(G['kx']+.05,SWY-G['SW_A']/2,bx1-G['SW_C']-.05,SWY+G['SW_A']/2,G['sz0']+.05,SWZ-G['PIN_CLR']-.05))
add('Anahtar bacakları + lehim','sw',(G['kx']-5,SWY-5.2,bx1-G['SW_C'],SWY+5.2,SWZ-1.1,SWZ+1.1))
for t in (-G['SW_TR']/2,G['SW_TR']/2):
    add('Anahtar tırnağı','sw',(bx1,SWY+t-1.5,bx1+G['SW_LH'],SWY+t+1.5,SWZ-1.5,SWZ+1.5))
    xc=W-G['REC']+0.2
    add('Anahtar kapağı (dışta)','sw',(xc,SWY+t-G['CAP_L']/2,xc+G['CAP_T'],SWY+t+G['CAP_L']/2,SWZ-G['CAP_H']/2,SWZ+G['CAP_H']/2))
bx=M['bat']
add('Kablolar: pil → TP4056','wire',(bx[0]+22.5,bx[1]+bx[3]+1.6,M['tp'][0]+3.5,bx[1]+bx[3]+5.5,3,6.5),ok={'bat','tp'})
add('Kablolar: TP4056 → anahtar (sağ kanal)','wire',(64.8,SWY+7,67.6,M['tp'][1]-1.7,2.2,5.5),ok={'tp','sw','bat'})
add('Kablolar: anahtar → MT3608 (pilin üstünden)','wire',(M['mt'][0]+8,SWY-2,64.5,SWY+2,14.05,15.9),ok={'sw','mt'})
x0,y0,w,h,z=M['joy'];pz=z+1.6;cx,cy=x0+16.5,y0+h/2
add('KY-023 kartı','joy',(x0,y0,x0+w,y0+h,z,pz))
add('KY-023 alt lehimleri','joy',(cx-10,cy-12.5,cx+10,cy+12.5,z-1.6,z))
for (hx,hy) in G['JOYP']: add('Joystick vidası M3 (başı üstte)','joy',None,m=Cy(hx,hy,5.6,pz,pz+2),kind='cyl')
add('KY-023 mekanizma (19,7 mm)','joy',(cx-9.9,cy-9.9,cx+9.9,cy+9.9,pz,pz+12))
add('KY-023 potlar (yanlarda)','joy',(cx-9.9,cy-12.5,cx+9.9,cy+12.5,pz,pz+10))
add('KY-023 kubbe gövdesi','joy',(cx-9.9,cy-9.9,cx+9.9,cy+9.9,pz+12,pz+16.5))
add('KY-023 çubuk (en üst)','joy',None,m=Cy(cx,cy,9,pz+16.5,z+29.9),kind='cyl')
add('KY-023 açılı pinler + kablolar','joy',(x0-9,cy-6.5,x0,cy+6.5,pz,pz+3))
add('Kablolar: joystick → ESP32 (MT3608 üstünden)','wire',(11,70,20.4,cy+6.5,11.0,14.8),ok={'joy','esp'})
# ---------- ÜST KASA ----------
bx_,by_,bw_,bh_=P['board']
for nm,k in (('Tuş kartı','board_k'),('Pot kartı','board_p')):
    a,b,c,d=P[k]
    add(nm,'board',(a,b,a+c,b+d,ZBOARD-1.6,ZBOARD))
    add(nm+' alt lehim + kablo','board',(a+1,b+1,a+c-1,b+d-1,ZBOARD-1.6-3.5,ZBOARD-1.6),ok={'wire'})
for (x,y) in G['KPOST']+G['PPOST']+G['FPOST']: add('Kart vidası başı','scr',None,m=Cy(x,y,5.6,ZBOARD,ZBOARD+2),kind='cyl',ok={'board','bb'})
for (x,y) in G['STAND']:
    add('Direk 25 mm','std',None,m=Cy(x,y,7.0,2.5,27.5),kind='cyl')
    add('Direk vidası alt','std',None,m=Cy(x,y,3.0,-3,2.5)+Cy(x,y,5.7,-6,-3),kind='cyl')
    add('Direk pulu','std',None,m=Cy(x,y,7.4,27.5,30),kind='cyl')
    add('Direk vidası üst','std',None,m=Cy(x,y,3.0,27.5,33)+Cy(x,y,5.7,33,36),kind='cyl')
add('Pil kapağı','lid',None,m=G['pil_kapak'],kind='cyl')
for (n,x,y) in P['knobs']:
    if n=='KEY':
        add('EC11 enkoder gövdesi','board',(x-6,y-6,x+6,y+6,ZBOARD,ZBOARD+6.5))
        add('EC11 enkoder burcu (M7)','board',None,m=Cy(x,y,7.0,ZBOARD+6.5,ZBOARD+6.5+6.9),kind='cyl')
        add('Enkoder somunu','board',None,m=Cy(x,y,11,T,T+2),kind='cyl')
        add('Enkoder düğmesi','cap',None,m=G['encknob']().translate((x,L-y,T+.5))+Cy(x,y,.1,T+15,T+15.1),kind='cyl')
        shaft=ZBOARD+26.85; sock_top=T+.5+15.9
        if shaft>sock_top-.3: C.append(dict(n='KEY mili düğmeden taşıyor',g='flag',kind='flag'))
    else:
        add(f'{n} potu (12,6 mm)','board',None,m=Cy(x,y,12.6,ZBOARD,ZBOARD+6.35),kind='cyl')
        if ZBOARD+6.35+16.3>T+.5-4+15.8: C.append(dict(n='pot mili uzun',g='flag',kind='flag'))
        add(f'{n} düğmesi (boyunlu)','cap',None,m=G['potknob']().translate((x,L-y,T+.5-4)),kind='cyl')
for (x,y) in P['keys']:
    add('Akor tuşu anahtarı 12×12','board',(x-6,y-6,x+6,y+6,ZBOARD,ZBOARD+4.3))
    for dz in (0,-.5): add('Akor tuşu kapağı','cap',None,m=G['keycap10']().translate((x,L-y,G['FLZ']+dz)),kind='cyl')
qx,qy,qw,qh=P['bboard']
NT=B(71.2,0,80,9.2,0,40)
add('Fonksiyon tuşu kartı','bb',None,m=B(qx,qy,qx+qw,qy+qh,ZBOARD-1.6,ZBOARD)-NT,kind='cyl')
add('Fonksiyon kartı alt lehimleri + kablolar','bb',None,m=B(qx+1,qy+1,qx+qw-1,qy+qh-1,ZBOARD-1.6-3.5,ZBOARD-1.6)-NT,kind='cyl',ok={'wire'})
add('Kablolar: fonksiyon kartı → ESP32','wire',(M['esp'][0]+M['esp'][2],18,M['esp'][0]+M['esp'][2]+3.4,30,10.5,ZBOARD-3.6),ok={'bb','esp'})
for (n,x,y) in P['btn']:
    add(f'{n} anahtarı 12×12','bb',(x-6,y-6,x+6,y+6,ZBOARD,ZBOARD+4.3))
    add(f'{n} kapağı','cap',None,m=G['fncap10']().translate((x,L-y,G['FLZ'])),kind='cyl')
ox,oy,ow,oh=P['oled'];mx0=ox-35.65/2;my0=oy-G['OLED_ACT']
add('OLED kartı','oled',(mx0,my0,mx0+35.65,my0+33.7,ZU-3.3,ZU-1.7),ok={'oledpin'})
add('OLED camı','oled',(mx0+.4,my0+5.5,mx0+35.65-.4,my0+25.5,ZU-1.7,ZU))
add('OLED camı alt dili','oled',(mx0+5,my0+25.5,mx0+35.65-5,my0+30,ZU-1.7,ZU))
add('OLED pinleri + kablolar','oled',(ox-6,my0+.5,ox+6,my0+3.5,ZU-3.2-8,ZU-3.2))
add('Kablolar: OLED → ESP32','wire',(ox-6,my0+.5,ox+6,my0+4,11.2,ZU-3.2-8),ok={'oled','esp'})
for (x,y) in G['OLEDV']:
    add('Ekran vidası başı','top',None,m=Cy(x,y,5.6,T,T+2),kind='cyl')
    add('Ekran vidası ucu + somun','top',None,m=Cy(x,y,6.3,ZU-3.3-2.4,ZU-3.3)+Cy(x,y,3.0,T-10,T),kind='cyl')
# ---------- KONTROLLER ----------
issues=[];clear=[]
KEEP=G['cyl'](0,0,.1,0,.1)
for (x,y) in G['KPOST']+G['PPOST']+G['FPOST']: KEEP+=Cy(x,y,6.6,10,ZBOARD-1.6)
for (x,y,d) in G['REST']: KEEP+=Cy(x,y,d+.4,10,ZBOARD-1.6)
KEEP+=B(20,77.5,23,86.5,10,ZBOARD-1.6)
for c in C:      # lehim/kablo bölgesinde ayakların yeri boş bırakılır
    if 'alt lehim' in c['n'] and ('kart' in c['n']) and c['g'] in ('board','bb'): c['m']=c['m']-KEEP
for c in C:
    if c['n']=='OLED kartı':
        for (hx,hy) in G['OLED_HOLES']: c['m']=c['m']-Cy(hx,hy,3.7,0,40)
for c in C:
    if c['kind']=='flag': issues.append((c['n'],'','')); continue
    for sname,S in (('üst plaka',G['ust_plaka']),('tuş adası',G['tus_ada']),('strum adası',G['strum_ada']),('alt plaka',G['alt_plaka']),('alt iskelet',G['alt_isk'])):
        v=(c['m']^S).volume()
        if v>0.3: issues.append((c['n'],f'{v:.1f} mm³',sname))
for i in range(len(C)):
    for j in range(i+1,len(C)):
        a,b=C[i],C[j]
        if 'flag' in (a['kind'],b['kind']) or a['g']==b['g']: continue
        if a['g']=='wire' and b['g']=='wire': continue
        if b['g'] in a['ok'] or a['g'] in b['ok']: continue
        v=(a['m']^b['m']).volume()
        if v>0.3: issues.append((a['n'],f'{v:.1f} mm³',b['n']))
print('iskelet/plaka kesişimi',round((G['ust_plaka']^G['tus_ada']).volume(),2),round((G['alt_plaka']^G['alt_isk']).volume(),2),round((G['pil_kapak']^G['alt_isk']).volume(),2))
print('parça sayısı',len(C),'sorun',len(issues))
for i in issues: print('  ',' | '.join(i))
# üstte görünen vida başları
out=[dict(n=c['n'],g=c['g'],b=c['b']) for c in C if c['kind']=='box']
cyl=[]
json.dump(dict(boxes=out),open(f'/tmp/cad/out12/fit_{VER}.json','w'),ensure_ascii=False)
if '-v' in sys.argv:
    for c in C:
        if c['kind']=='flag':continue
        for sname,S in (('üst',G['ust_plaka']+G['tus_ada']+G['strum_ada']),('alt',G['alt_plaka']+G['alt_isk'])):
            m=c['m']^S
            if m.volume()>0.3:
                b=m.bounding_box(); print(c['n'],sname,'x %.1f-%.1f y %.1f-%.1f z %.1f-%.1f'%(b[0],b[3],L-b[4],L-b[1],b[2],b[5]))
if '-g' in sys.argv:
    res=[]
    for c in C:
        if c['kind']=='flag' or c['g'] in ('wire','cap'):continue
        for sname,S in (('üst kasa',top),('alt kasa',bot)):
            g=c['m'].min_gap(S,3.0); 
            if g<3.0: res.append((round(g,2),c['n'],sname))
    for i in range(len(C)):
        for j in range(i+1,len(C)):
            a,b=C[i],C[j]
            if 'flag' in (a['kind'],b['kind']) or a['g']==b['g'] or 'wire' in (a['g'],b['g']): continue
            g=a['m'].min_gap(b['m'],3.0)
            if g<3.0: res.append((round(g,2),a['n'],b['n']))
    res.sort()
    for r in res[:60]: print(r)
