#!/usr/bin/env python3
"""Ratu kerajaan semut v3 storyboard Bos: tiap kalimat VO jadi aksi, objek disebut jadi fokus kamera zoom mengikuti, bukan pemandangan umum. Cara tutorial kemarin: Cara video tutorial kemarin (Ricks Clips/MILO):
kata+suara dulu, potongan pas kata, satu kejadian per shot, sudut baru tiap
+-2 dtk, tiap shot jelas melihat siapa & kenapa (lihat SHOTS), kamera diam
lalu tersentak pada kejadian besar & bergegas ke wajah, badan duluan
kaki/antena terlambat, uji bisu terbaca. Naskah Bos persis, VO lama dipakai.
Perbaikan Bos: terbang mengepak benar, menggali benar, sarang banyak ruangan.
"""
import math, os, random, subprocess, sys
_here=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,_here); sys.path.insert(0,os.path.join(_here,"..","uji"))
import render_uji_semut as R
from PIL import Image, ImageDraw, ImageFilter

W,H,FPS=R.W,R.H,R.FPS
clamp,ease,lerp,lcol=R.clamp,R.ease,R.lerp,R.lcol
DUR=[7.891,13.931,10.011,10.011,13.571,11.011,12.531]
MULAI=[]; _a=0.0
for d in DUR: MULAI.append(_a); _a+=d
TOTAL=_a; VO_OFF=0.30
# subtitle frasa pas waktu kata VO (global, dari kata-vo-ratu.json)
FRASA=[
[(0.0,1.14,'Bayangkan,'),(1.34,2.56,'seekor semut betina'),(2.56,4.18,'bisa membangun kerajaan'),(4.18,5.7,'berisi ribuan semut,'),(5.84,8.04,'padahal awalnya dia sendirian.')],
[(8.44,10.14,'Semuanya dimulai ketika'),(10.14,11.6,'ratu muda terbang'),(11.6,12.96,'meninggalkan sarang lamanya.'),(13.74,15.18,'Di udara, dia'),(15.18,16.18,'kawin dengan semut'),(16.18,17.8,'jantan dan menyimpan'),(17.8,19.2,'spermanya untuk'),(19.2,20.36,'menghasilkan telur'),(20.36,21.98,'selama bertahun-tahun.')],
[(22.16,23.48,'Setelah mendarat,'),(23.66,25.6,'dia melepaskan sayapnya,'),(25.8,26.98,'lalu menggali lubang'),(26.98,27.88,'kecil di dalam'),(27.88,30.06,'tanah. Di sanalah dia'),(30.06,31.68,'akan memulai kerajaannya.')],
[(32.14,33.82,'Dia menutup pintu sarangnya'),(33.82,35.34,'dan tidak keluar lagi.'),(36.26,37.7,'Selama berminggu-minggu,'),(37.88,39.0,'dia bertahan hidup'),(39.0,40.76,'menggunakan cadangan energi'),(40.76,41.9,'dari tubuhnya sendiri.')],
[(42.24,43.52,'Di dalam sarang,'),(43.66,46.02,'dia mulai bertelur.'),(46.18,48.7,'Telur berubah menjadi larva,'),(48.8,50.3,'lalu kepompong,'),(50.58,52.9,'hingga akhirnya lahirlah pekerja'),(52.9,54.3,'pertama yang siap'),(54.3,55.32,'membantu sang ratu.')],
[(55.32,57.26,'Para pekerja mulai'),(57.26,58.5,'mencari makanan,'),(58.8,59.86,'merawat telur,'),(60.18,61.46,'menggali terowongan,'),(61.62,63.02,'dan menjaga sarang.'),(63.24,65.16,'Sementara ratunya terus'),(65.16,66.46,'menghasilkan telur.')],
[(66.78,68.3,'Waktu berlalu dan'),(68.3,70.1,'ruangan kecil itu berubah'),(70.1,71.7,'menjadi kota bawah tanah'),(71.7,73.5,'yang dihuni ribuan semut.'),(74.26,76.42,'Semua kerajaan besar itu ternyata'),(76.42,77.66,'dimulai dari seekor'),(77.66,78.84,'ratu yang sendirian.')],
]
# SHOTS: (bagian, mulai lokal, melihat siapa, kenapa) -- satu kejadian per shot
SHOTS=[
(1,0.0,"kota semut utuh","hook: kerajaan ribuan"),(1,2.56,"ratu di ruang ratu","siapa pembangunnya"),
(1,4.64,"pekerja lalu-lalang semua ruang","ribuan semut hidup"),(1,5.84,"wajah ratu","awalnya sendirian"),
(2,0.0,"ratu muda di gundukan","sebelum terbang"),(2,3.09,"ratu lepas landas","kata terbang"),
(2,5.3,"kawanan bersayap di langit","meninggalkan sarang"),(2,7.29,"jantan mendekati ratu","kata kawin"),
(2,9.49,"ratu sendirian bercahaya","menyimpan sperma"),(2,12.0,"ratu terbang jauh","bertahun-tahun"),
(3,0.0,"ratu mendarat","kata mendarat"),(3,2.16,"sayap terlepas jatuh","kata melepaskan sayapnya"),
(3,4.34,"kepala+kaki ratu mengeruk","kata menggali"),(3,6.2,"lorong terbentuk ke bawah","lubang makin dalam"),
(3,8.2,"ratu masuk ruang pertama","memulai kerajaan"),
(4,0.57,"pintu lorong disumbat","kata menutup pintu"),(4,3.0,"ratu sendirian, ruang tetangga terbentuk","tidak keluar lagi"),
(4,4.77,"ratu lelah + meter energi turun","berminggu-minggu"),(4,8.33,"wajah ratu mata terpejam","cadangan energi tubuhnya"),
(5,0.0,"ruang ratu+ruang telur","di dalam sarang"),(5,2.76,"ratu bertelur","kata bertelur"),
(5,4.34,"telur jadi larva","kata larva"),(5,6.96,"kepompong","kata kepompong"),
(5,9.7,"pekerja pertama lahir","kata lahirlah"),(5,12.0,"pekerja menghampiri ratu","membantu sang ratu"),
(6,0.0,"pekerja di semua ruang","para pekerja mulai"),(6,1.85,"rute bawa makanan","mencari makanan"),
(6,3.38,"ruang telur dirawat","merawat telur"),(6,4.77,"pekerja menggali lorong baru","menggali terowongan"),
(6,6.2,"penjaga di pintu masuk","menjaga sarang"),(6,8.5,"ratu terus bertelur","ratunya terus menghasilkan telur"),
(7,0.0,"ruang kecil ratu","waktu berlalu"),(7,2.3,"kamera mundur kota tumbuh","jadi kota bawah tanah"),
(7,5.0,"semua ruang penuh semut","dihuni ribuan"),(7,8.0,"ratu di tengah kota","kerajaan besar"),
(7,10.8,"wajah ratu","dimulai dari seekor ratu sendirian"),
]

# ---------------- kota bawah tanah banyak ruangan, tumbuh bertahap ----------------
WW,WH=1600,2400
# nama,cx,cy,rx,ry,lahir(growth),isi
RUANG=[
 ("pintu",800,600,300,165,0.10,"jaga"),
 ("jaga",335,585,265,155,0.62,"jaga"),
 ("telur",360,930,305,190,0.30,"telur"),
 ("larva",1240,930,305,190,0.42,"larva"),
 ("ratu",800,1280,450,245,0.0,"ratu"),
 ("rawat",350,1580,325,205,0.52,"rawat"),
 ("makanan",1250,1560,335,205,0.58,"makanan"),
 ("gudang",430,2010,345,195,0.72,"gudang"),
 ("jamur",1170,2010,345,195,0.82,"jamur"),
]
TUNNEL=[("pintu","ratu",0.05),("pintu","jaga",0.62),("pintu","telur",0.30),
 ("pintu","larva",0.42),("telur","ratu",0.30),("larva","ratu",0.42),
 ("ratu","rawat",0.52),("ratu","makanan",0.58),("rawat","gudang",0.72),
 ("makanan","jamur",0.82),("gudang","jamur",0.82),("ratu","gudang",0.75),
 ("jaga","telur",0.65),("larva","makanan",0.60)]
RDICT={r[0]:r for r in RUANG}

def _base_tanah():
    img=Image.new("RGB",(WW,WH),(58,36,22)); d=ImageDraw.Draw(img,"RGBA"); rnd=random.Random(77)
    for y in range(360):
        d.line([(0,y),(WW,y)],fill=lcol((96,178,232),(224,246,252),y/360))
    for r,a in [(170,26),(128,42),(88,70)]:
        d.ellipse([190-r,120-r,190+r,120+r],fill=(255,236,160,a))
    d.ellipse([128,58,252,182],fill=(255,224,120)); d.ellipse([150,74,228,140],fill=(255,248,205))
    for cx,cy,s in [(620,110,1.1),(1180,80,1.3),(1450,190,0.85),(380,230,0.7)]:
        for dx,dy,r in [(-95,26,58),(-35,-4,76),(45,2,66),(105,28,50)]:
            d.ellipse([cx+dx*s-r*s,cy+dy*s-r*0.5*s,cx+dx*s+r*s,cy+dy*s+r*0.62*s],fill=(196,222,238,190))
        for dx,dy,r in [(-95,14,58),(-35,-16,76),(45,-10,66),(105,16,50)]:
            d.ellipse([cx+dx*s-r*s,cy+dy*s-r*0.55*s,cx+dx*s+r*s,cy+dy*s+r*0.55*s],fill=(255,255,255,235))
    for y in range(360,WH):
        d.line([(0,y),(WW,y)],fill=lcol((132,88,50),(50,31,20),(y-360)/(WH-360)))
    for y0,col in [(560,(150,102,60)),(820,(104,66,38)),(1120,(144,94,54)),(1460,(98,62,36)),(1780,(138,90,52)),(2100,(92,58,34))]:
        pts=[(x,y0+math.sin(x/210+y0)*16+rnd.uniform(-5,5)) for x in range(0,WW+80,80)]
        d.polygon(pts+[(WW,y0+64),(0,y0+64)],fill=col+(105,))
    for _ in range(22000):
        x,y=rnd.uniform(0,WW),rnd.uniform(365,WH); r=rnd.uniform(0.9,4.4)
        d.ellipse([x-r,y-r*0.7,x+r,y+r*0.7],fill=rnd.choice([(196,146,96),(66,42,26),(224,176,122),(88,56,34)])+(rnd.randint(40,150),))
    for _ in range(150):  # batu berlumut
        x,y=rnd.uniform(30,WW-30),rnd.uniform(450,WH-30); r=rnd.uniform(13,42)
        base=rnd.choice([(142,124,104),(120,104,88),(158,136,110)])
        d.ellipse([x-r+4,y-r*0.6+6,x+r+4,y+r*0.6+6],fill=(36,22,14,130))
        d.ellipse([x-r,y-r*0.62,x+r,y+r*0.62],fill=lcol(base,(60,44,32),0.35))
        d.ellipse([x-r*0.92,y-r*0.58,x+r*0.86,y+r*0.44],fill=base)
        d.ellipse([x-r*0.62,y-r*0.5,x+r*0.28,y-r*0.02],fill=lcol(base,(255,244,220),0.42)+(170,))
        for _ in range(6):
            mx,my=x+rnd.uniform(-r*0.7,r*0.7),y+rnd.uniform(-r*0.4,r*0.2)
            d.ellipse([mx-6,my-3,mx+6,my+3],fill=(96,140,72,150))
    def akar(x,y,ang,panjang,lebar):
        if lebar<1.1 or panjang<26: return
        px,py=x,y
        for i in range(5):
            ang+=rnd.uniform(-0.15,0.15)
            nx=px+math.sin(ang)*panjang/5; ny=py+math.cos(ang)*panjang/5
            d.line([(px,py),(nx,ny)],fill=(96,64,38),width=max(1,int(lebar)),joint="curve")
            for sgn in (-1,1):
                d.line([(nx,ny),(nx+sgn*rnd.uniform(10,30),ny+rnd.uniform(12,30))],fill=(150,108,66,150),width=2)
            px,py=nx,ny
        for sgn in (-1,1):
            if rnd.random()<0.85: akar(px,py,ang+sgn*rnd.uniform(0.3,0.7),panjang*0.65,lebar*0.62)
    for ax in [90,300,520,1080,1300,1510]: akar(ax,372,rnd.uniform(-0.2,0.2),rnd.uniform(320,560),rnd.uniform(9,15))
    # permukaan rumput + gundukan pintu
    d.polygon([(0,338)]+[(x,338+math.sin(x/160)*10) for x in range(0,WW+80,80)]+[(WW,420),(0,420)],fill=(82,158,58))
    d.pieslice([640,252,960,430],start=180,end=360,fill=(126,86,50))
    for _ in range(420):
        x=rnd.uniform(665,935); y=348-abs(x-800)*0.55+rnd.uniform(-16,28); r=rnd.uniform(2,7)
        d.ellipse([x-r,y-r,x+r,y+r],fill=rnd.choice([(170,122,74),(96,62,36),(200,152,96)]))
    for lapis,(ybase,hmin,hmax,cols,jml) in enumerate([(366,40,110,[(44,116,36),(58,140,44)],1000),
                                                       (376,54,140,[(66,164,50),(88,188,62),(110,206,76)],1000)]):
        for _ in range(jml):
            x=rnd.uniform(-10,WW+10)
            if 655<x<945 and lapis==1: continue
            h=rnd.uniform(hmin,hmax); lean=rnd.uniform(-30,30); w=rnd.uniform(4,8); c=rnd.choice(cols)
            d.polygon([(x-w,ybase),(x+w,ybase),(x+lean*0.55,ybase-h*0.62),(x+lean,ybase-h)],fill=c)
            d.line([(x,ybase-6),(x+lean,ybase-h)],fill=lcol(c,(230,255,190),0.4)+(200,),width=2)
    for _ in range(40):
        x=rnd.uniform(24,WW-24); y=rnd.uniform(262,340)
        if 660<x<940: continue
        c=rnd.choice([(255,205,80),(255,142,168),(255,255,255),(196,158,255)])
        d.line([(x,366),(x+rnd.uniform(-8,8),y+10)],fill=(58,140,48),width=4)
        for a in range(6):
            px,py=x+math.cos(a*1.047)*11,y+math.sin(a*1.047)*10
            d.ellipse([px-9,py-8,px+9,py+8],fill=c)
        d.ellipse([x-7,y-7,x+7,y+7],fill=(255,176,36))
    return img
BASE=_base_tanah()
_cache={}

def _isi_ruang(d,nama,cx,cy,rx,ry,rnd):
    fy=cy+ry*0.62
    d.rounded_rectangle([cx-rx*0.82,fy,cx+rx*0.82,fy+42],radius=20,fill=(242,202,140,120))
    for i in range(12):
        x=cx-rx*0.72+i*rx*0.13
        d.ellipse([x-7,fy+13,x+7,fy+20],fill=(158,106,60,150))
    if nama in ("telur","rawat"):
        for i in range(30):
            x=cx+rnd.gauss(0,rx*0.42); y=fy-14-abs(rnd.gauss(0,30)); r=rnd.uniform(17,30)
            d.ellipse([x-r+3,y+r*0.4,x+r+3,y+r*0.9],fill=(140,104,64,120))
            R._grad_ellipse(d,[x-r,y-r*0.85,x+r,y+r*0.85],(252,244,220),(255,255,248),(216,196,156))
        for i in range(7):
            x=cx-rx*0.5+i*rx*0.16; y=fy-8
            for j in range(5):
                r=13-j*1.6
                d.ellipse([x+j*11-r,y-r*0.8,x+j*11+r,y+r*0.8],fill=(250,238,208),outline=(220,200,164),width=2)
    elif nama=="larva":
        for i in range(16):
            x=cx+rnd.gauss(0,rx*0.45); y=fy-16-abs(rnd.gauss(0,34)); s=rnd.uniform(0.8,1.2)
            for j in range(5):
                r=(15-j*1.8)*s
                d.ellipse([x+j*13*s-r,y-r*0.8,x+j*13*s+r,y+r*0.8],fill=(250,238,208),outline=(220,200,164),width=2)
        for i in range(8):
            x=cx-rx*0.55+i*rx*0.15; y=fy-70
            d.ellipse([x-52,y-24,x+52,y+24],fill=(196,150,96),outline=(150,108,62),width=3)
            for j in range(-2,3):
                d.arc([x+j*18-15,y-22,x+j*18+15,y+22],start=250,end=110,fill=(150,108,62),width=3)
    elif nama in ("makanan","gudang"):
        for i in range(34):
            x=cx+rnd.gauss(0,rx*0.45); y=fy-14-abs(rnd.gauss(0,36)); r=rnd.uniform(13,26)
            c=rnd.choice([(226,192,104),(204,164,82),(240,212,134),(186,146,72)])
            R._grad_ellipse(d,[x-r,y-r*0.68,x+r,y+r*0.68],c,lcol(c,(255,250,225),0.55),lcol(c,(120,84,40),0.4))
            d.arc([x-r*0.7,y-r*0.55,x+r*0.7,y+r*0.55],start=200,end=340,fill=lcol(c,(120,84,40),0.45),width=3)
        for i in range(6):
            R._daun_detail(d,cx+rnd.gauss(0,rx*0.4),fy-34+rnd.gauss(0,18),rnd.uniform(0.45,0.65),
                           arah=rnd.choice([-1,1]),sudut=rnd.uniform(-0.45,0.1))
    elif nama=="jamur":
        for i in range(12):
            x=cx-rx*0.65+i*rx*0.12; y=fy+6; s=rnd.uniform(0.9,1.5)
            d.polygon([(x-7*s,y),(x+7*s,y),(x+4*s,y-32*s),(x-4*s,y-32*s)],fill=(238,224,196))
            d.pieslice([x-26*s,y-60*s,x+26*s,y-14*s],start=180,end=360,fill=(206,164,120))
            d.pieslice([x-21*s,y-56*s,x+17*s,y-20*s],start=180,end=330,fill=(232,198,156))
            for _ in range(6):
                px,py=x+rnd.uniform(-17,17)*s,y-rnd.uniform(38,54)*s
                d.ellipse([px-3,py-2,px+3,py+2],fill=(255,244,220,220))
    elif nama=="jaga":
        for i in range(16):
            x=cx+rnd.gauss(0,rx*0.42); y=fy-12-abs(rnd.gauss(0,24)); r=rnd.uniform(12,23)
            c=rnd.choice([(226,192,104),(204,164,82),(122,192,82)])
            R._grad_ellipse(d,[x-r,y-r*0.68,x+r,y+r*0.68],c,lcol(c,(255,250,225),0.5),lcol(c,(120,84,40),0.4))
        for i in range(4):
            R._daun_detail(d,cx+rnd.gauss(0,rx*0.4),fy-26,rnd.uniform(0.4,0.55),arah=rnd.choice([-1,1]),sudut=-0.3)
    elif nama=="ratu":
        for i in range(9):
            R._daun_detail(d,cx+210+rnd.gauss(0,90),fy-8+rnd.gauss(0,14),rnd.uniform(0.6,0.9),
                           arah=rnd.choice([-1,1]),sudut=rnd.uniform(-0.28,0.05))
        for i in range(14):
            x=cx+250+rnd.gauss(0,70); y=fy-12-abs(rnd.gauss(0,22)); r=rnd.uniform(16,27)
            R._grad_ellipse(d,[x-r,y-r*0.85,x+r,y+r*0.85],(252,244,220),(255,255,248),(216,196,156))

def kota(growth,pintu_tutup=0.0,gali_masuk=None):
    """Penampang kota: ruangan lahir bertahap sesuai growth 0..1."""
    key=(round(growth*20),round(pintu_tutup*10),None if gali_masuk is None else round(gali_masuk*20))
    if key in _cache: return _cache[key]
    img=BASE.copy(); d=ImageDraw.Draw(img,"RGBA"); rnd=random.Random(5)
    def skala_ruang(r):
        if gali_masuk is not None and r[0]=="ratu": return 0.22+0.78*ease(gali_masuk)
        if gali_masuk is not None and r[0]=="pintu": return 0.3+0.7*ease(clamp(gali_masuk*1.4))
        return ease(clamp((growth-r[5])/0.16)) if r[5]>0 else 1.0
    # lorong dulu (di bawah ruang)
    for a,b,lahir in TUNNEL:
        s=ease(clamp((growth-lahir)/0.16)) if lahir>0 else 1.0
        if s<=0.02: continue
        A,B=RDICT[a],RDICT[b]
        mx,my=(A[1]+B[1])/2+ (60 if A[1]<B[1] else -60),(A[2]+B[2])/2
        pts=[(((1-i/28)**2)*A[1]+2*(1-i/28)*(i/28)*mx+(i/28)**2*B[1],
              ((1-i/28)**2)*A[2]+2*(1-i/28)*(i/28)*my+(i/28)**2*B[2]) for i in range(29)]
        if gali_masuk is not None and set((a,b))=={"pintu","ratu"}:
            pts=pts[:max(2,int(len(pts)*clamp(gali_masuk*1.15)))]
        wdt=int(104*s)
        d.line(pts,fill=(46,29,18),width=wdt+34,joint="curve")
        d.line(pts,fill=(104,66,40),width=wdt+16,joint="curve")
        d.line(pts,fill=(206,152,98),width=wdt,joint="curve")
        d.line([(x,y+wdt*0.28) for x,y in pts],fill=(242,202,140,170),width=max(4,int(wdt*0.3)),joint="curve")
        for x,y in pts[::3]:
            for _ in range(4):
                px,py=x+rnd.gauss(0,wdt*0.3),y+rnd.gauss(0,wdt*0.3); r=rnd.uniform(1.5,4.5)
                d.ellipse([px-r,py-r*0.7,px+r,py+r*0.7],fill=rnd.choice([(232,182,122),(160,106,62)])+(140,))
    # lorong pintu masuk dari permukaan ke ruang pintu
    s=ease(clamp(growth/0.12)) if growth>0 else 0
    if s>0.02:
        pts=[(800+math.sin(i/28*2.4)*46,352+i/28*250) for i in range(29)]
        if gali_masuk is not None: pts=pts[:max(2,int(len(pts)*clamp(gali_masuk*1.6)))]
        wdt=int(92*s)
        d.line(pts,fill=(46,29,18),width=wdt+30,joint="curve")
        d.line(pts,fill=(104,66,40),width=wdt+14,joint="curve")
        d.line(pts,fill=(206,152,98),width=wdt,joint="curve")
        for i in range(7):
            tt=i/6; x=800+math.sin(tt*2.4)*46; y=420+tt*165
            d.line([(x-38,y),(x+38,y+7)],fill=(140,92,54,180),width=8)
    # ruangan
    for r in RUANG:
        nama,cx,cy,rx,ry,lahir,isi=r; s=skala_ruang(r)
        if s<=0.02: continue
        rx2,ry2=rx*s,ry*s
        d.ellipse([cx-rx2-16,cy-ry2-16,cx+rx2+16,cy+ry2+16],fill=(46,29,18))
        d.ellipse([cx-rx2-8,cy-ry2-8,cx+rx2+8,cy+ry2+8],fill=(104,66,40))
        for i in range(10,0,-1):
            f=i/10
            d.ellipse([cx-rx2*f,cy-ry2*f,cx+rx2*f,cy+ry2*f],
                      fill=lcol((222,168,108),(150,98,58),f))
        d.pieslice([cx-rx2,cy-ry2,cx+rx2,cy+ry2*0.55],start=180,end=360,fill=(58,34,20,80))
        d.arc([cx-rx2*0.97,cy-ry2*0.97,cx+rx2*0.97,cy+ry2*0.6],start=185,end=355,fill=(40,24,14,150),width=9)
        d.ellipse([cx-rx2*0.86,cy+ry2*0.36,cx+rx2*0.86,cy+ry2*0.98],fill=(255,228,175,66))
        rr=random.Random(hash(nama)%9999)
        for _ in range(260):
            x=cx+rr.gauss(0,rx2*0.55); y=cy+rr.gauss(0,ry2*0.55); rad=rr.uniform(1.2,4.2)
            if ((x-cx)/rx2)**2+((y-cy)/ry2)**2<0.92:
                d.ellipse([x-rad,y-rad*0.7,x+rad,y+rad*0.7],fill=rr.choice([(232,182,122),(160,106,62)])+(130,))
        for i in range(6):  # akar menggantung atap ruang
            x=cx+rr.uniform(-rx2*0.75,rx2*0.75); y=cy-ry2+rr.uniform(4,26); ln=rr.uniform(34,92)
            d.line([(x,y),(x+rr.uniform(-14,14),y+ln)],fill=(104,70,40,210),width=4,joint="curve")
        if s>0.55 and not (gali_masuk is not None and gali_masuk<0.85): _isi_ruang(d,isi,cx,cy,rx2,ry2,rr)
    # sumbat pintu
    if pintu_tutup>0:
        for j in range(34):
            rr=random.Random(j*13)
            x=800+rr.uniform(-58,58); y=lerp(392,520,pintu_tutup)+rr.uniform(-20,20)
            r=rr.uniform(20,46)
            d.ellipse([x-r,y-r*0.72,x+r,y+r*0.72],fill=rr.choice([(126,86,50),(104,68,40),(150,104,62)]))
            d.ellipse([x-r*0.5,y-r*0.45,x+r*0.2,y],fill=(200,152,96,150))
    _cache[key]=img
    return img

# ---------------- semut berputar / rute ----------------
def semut_putar(img,x,y,skala,sudut_deg,arah=1,langkah=0.0,tidur=0.0,ratu=False,bawa=False,biji=False):
    lap=Image.new("RGBA",(760,600),(0,0,0,0)); d=ImageDraw.Draw(lap,"RGBA")
    R.gambar_semut(d,380,430,skala,arah=arah,langkah=langkah,tidur=tidur,ratu=ratu,bawa=bawa,biji=biji)
    if abs(sudut_deg)>0.4:
        lap=lap.rotate(-sudut_deg,center=(380,430),resample=Image.BICUBIC)
    img.paste(lap,(int(x-380),int(y-430)),lap)

def _kurva_pts(p0,p1,p2,n=36):
    return [(((1-i/n)**2)*p0[0]+2*(1-i/n)*(i/n)*p1[0]+(i/n)**2*p2[0],
             ((1-i/n)**2)*p0[1]+2*(1-i/n)*(i/n)*p1[1]+(i/n)**2*p2[1]) for i in range(n+1)]
def rute_ruang(a,b):
    A,B=RDICT[a],RDICT[b]
    fa=(A[1],A[2]+A[4]*0.62); fb=(B[1],B[2]+B[4]*0.62)
    mid=((A[1]+B[1])/2,(A[2]+B[2])/2+40)
    return _kurva_pts(fa,mid,fb)
RUTE_KOTA={}
for a,b,_l in TUNNEL: RUTE_KOTA[(a,b)]=rute_ruang(a,b)
RUTE_KOTA[("permukaan","pintu")]=[(800+math.sin(i/36*2.4)*46,352+i/36*330) for i in range(37)]
RUTE_KOTA[("ratu","ratu")]=[(520,1432),(1080,1432)]
# (rute,awal,kecepatan,skala,bawa,biji,lahir)
PEKERJA=[
 (("permukaan","pintu"),60,210,0.44,True,False,0.55),(("permukaan","pintu"),430,170,0.42,False,False,0.6),
 (("pintu","ratu"),120,190,0.46,True,False,0.5),(("pintu","ratu"),560,155,0.42,False,True,0.55),
 (("telur","ratu"),90,180,0.44,False,False,0.45),(("larva","ratu"),300,165,0.44,False,False,0.5),
 (("ratu","rawat"),200,175,0.44,False,False,0.55),(("ratu","makanan"),80,200,0.46,True,False,0.6),
 (("ratu","makanan"),620,160,0.42,False,True,0.62),(("rawat","gudang"),150,180,0.44,False,True,0.72),
 (("makanan","jamur"),240,170,0.44,True,False,0.82),(("gudang","jamur"),420,185,0.44,False,True,0.85),
 (("jaga","telur"),180,160,0.42,False,False,0.65),(("larva","makanan"),350,190,0.42,True,False,0.62),
 (("pintu","telur"),260,175,0.42,False,False,0.5),(("pintu","larva"),480,185,0.42,True,False,0.52),
 (("ratu","gudang"),300,170,0.44,False,True,0.75),(("ratu","ratu"),100,130,0.5,False,False,0.5),
 (("ratu","ratu"),420,-120,0.48,True,False,0.55),
]
def pekerja_kota(img,P,k,t,growth,kuat=1.0):
    for rute,awal,cepat,skala,bawa,biji,lahir in PEKERJA:
        if growth<lahir: continue
        pts=RUTE_KOTA[rute]
        seg=[0.0]
        for i in range(1,len(pts)): seg.append(seg[-1]+math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]))
        L=seg[-1]; jarak=awal+cepat*t*kuat; m=jarak%(2*L)
        s=m if m<=L else 2*L-m; arah_jalan=1 if m<=L else -1
        if cepat<0: arah_jalan=-arah_jalan
        i=1
        while i<len(seg)-1 and seg[i]<s: i+=1
        f=(s-seg[i-1])/max(1e-6,seg[i]-seg[i-1])
        x=lerp(pts[i-1][0],pts[i][0],f); y=lerp(pts[i-1][1],pts[i][1],f)
        vx=(pts[i][0]-pts[i-1][0])*arah_jalan; vy=(pts[i][1]-pts[i-1][1])*arah_jalan
        sudut=math.degrees(math.atan2(vy,vx))
        arah=1 if vx>=0 else -1
        if arah<0: sudut=sudut-180 if sudut>0 else sudut+180
        # badan duluan: goyang badan, kaki/antena fase tertinggal di gambar_semut
        px,py=P(x,y+math.sin(abs(jarak)*0.05)*4)
        semut_putar(img,px,py,skala*k,sudut,arah=arah,langkah=abs(jarak)*0.055,bawa=bawa,biji=biji)

def kamera(img_dunia,cx,cy,lebar):
    tinggi=lebar*H/W
    x0=clamp(cx-lebar/2,0,WW-lebar); y0=clamp(cy-tinggi/2,0,WH-tinggi)
    img=img_dunia.crop((int(x0),int(y0),int(x0+lebar),int(y0+tinggi))).resize((W,H),Image.LANCZOS)
    k=W/lebar
    return img,k,(lambda x,y:((x-x0)*k,(y-y0)*k))

def kamera_shot(dunia,t,keys):
    """keys: (t,cx,cy,lebar) tiap shot; potong keras ke sudut baru, lalu
    dorong pelan 6% selama shot (kamera diam beralasan, bukan meluncur terus)."""
    cur=keys[0]; nxt=None
    for i,ky in enumerate(keys):
        if t>=ky[0]: cur=ky; nxt=keys[i+1] if i+1<len(keys) else None
    akhir=nxt[0] if nxt else cur[0]+2.4
    p=clamp((t-cur[0])/max(0.4,akhir-cur[0]))
    lebar=cur[3]*(1-0.06*ease(p))
    return kamera(dunia,cur[1],cur[2],lebar)

def kamera_ikut(dunia,t,keys):
    """Kamera mengikuti objek: interpolasi mulus antar kunci storyboard,
    zoom in ke objek yang disebut VO, bukan diam di pemandangan umum."""
    if t<=keys[0][0]: cur=keys[0]; return kamera(dunia,cur[1],cur[2],cur[3])
    for i in range(len(keys)-1):
        a,b=keys[i],keys[i+1]
        if a[0]<=t<b[0]:
            f=ease(clamp((t-a[0])/max(0.2,b[0]-a[0])))
            return kamera(dunia,lerp(a[1],b[1],f),lerp(a[2],b[2],f),lerp(a[3],b[3],f))
    cur=keys[-1]; return kamera(dunia,cur[1],cur[2],cur[3])

def label(img,txt,p,mulai=0.45,y=132,sz=50):
    if p<mulai: return
    d=ImageDraw.Draw(img,"RGBA"); pop=ease(clamp((p-mulai)/0.045)); sk=0.6+0.4*pop
    while sz>26 and d.textbbox((0,0),txt,font=R.font(int(sz*sk)))[2]>W-130: sz-=3
    f=R.font(int(sz*sk)); bb=d.textbbox((0,0),txt,font=f); tw=bb[2]-bb[0]
    lw,lh=tw+56*sk,100*sk; lx=W/2-lw/2
    d.rounded_rectangle([lx+6,y+8,lx+lw+6,y+lh+8],radius=int(20*sk),fill=(40,24,14,120))
    d.rounded_rectangle([lx,y,lx+lw,y+lh],radius=int(20*sk),fill=(255,248,225),outline=(150,100,55),width=5)
    d.ellipse([W/2-9,y+6,W/2+9,y+24],fill=(214,84,72),outline=(150,44,38),width=3)
    R.teks_tengah(d,y+lh/2-30*sk,txt,int(sz*sk),fill=(120,64,24),outline=(255,248,225),ow=2)

def telur(d,x,y,r):
    d.ellipse([x-r+3,y+r*0.35,x+r+3,y+r*0.9],fill=(140,104,64,120))
    R._grad_ellipse(d,[x-r,y-r*0.85,x+r,y+r*0.85],(252,244,220),(255,255,248),(216,196,156))
def larva(d,x,y,s,t):
    goyang=math.sin(t*5+x)*4*s
    for i in range(5):
        cx=x+(i-2)*17*s; cy=y-abs(i-2)*5*s+goyang*(1 if i%2 else -1)*0.4
        d.ellipse([cx-15*s,cy-14*s,cx+15*s,cy+14*s],fill=(248,224,178),outline=(186,144,92),width=max(2,int(2.4*s)))
def kepompong(d,x,y,s,t):
    goyang=math.sin(t*3.2)*2*s
    d.ellipse([x-58*s,y-26*s+goyang,x+58*s,y+26*s+goyang],fill=(196,150,96),outline=(150,108,62),width=3)
    for i in range(-2,3):
        d.arc([x+(i*20-16)*s,y-24*s+goyang,x+(i*20+16)*s,y+24*s+goyang],start=250,end=110,fill=(150,108,62),width=max(2,int(3*s)))

# ---------------- terbang benar: sayap mengepak, badan miring arah gerak ----------------
def _sayap_terbang(d,rx,ry,s,flap,arah,panjang,alpha):
    """Sayap tetes memanjang berurat; flap -1..1 mengayun ujung besar + bayangan gerak."""
    for ghost,al in [(flap-0.55,alpha//3),(flap,alpha)]:
        # sumbu sayap ke belakang-atas, berputar oleh kepakan
        ang=math.radians(-128+ghost*46) if arah>0 else math.radians(-52-ghost*46)
        ux,uy=math.cos(ang),math.sin(ang)          # sepanjang sayap
        vx,vy=-uy,ux                               # lebar sayap
        L=panjang*s; Wd=panjang*0.30*s
        pts=[]
        for i in range(17):
            f=i/16
            lebar=Wd*math.sin(math.pi*min(1,f*1.12))**0.8
            pts.append((rx+ux*L*f+vx*lebar,ry+uy*L*f+vy*lebar))
        for i in range(16,-1,-1):
            f=i/16
            lebar=Wd*0.55*math.sin(math.pi*min(1,f*1.12))**0.8
            pts.append((rx+ux*L*f-vx*lebar,ry+uy*L*f-vy*lebar))
        d.polygon(pts,fill=(232,246,252,al),outline=(150,195,222,min(255,al+70)))
        tip=(rx+ux*L,ry+uy*L)
        for f in (0.3,0.5,0.7,0.88):  # urat melengkung
            ex=rx+ux*L*f+vx*Wd*0.5*math.sin(math.pi*f)
            ey=ry+uy*L*f+vy*Wd*0.5*math.sin(math.pi*f)
            mx=rx+ux*L*f*0.55+vx*Wd*0.34; my=ry+uy*L*f*0.55+vy*Wd*0.34
            d.line([(rx,ry),(mx,my),(ex,ey)],fill=(140,185,215,min(255,al+40)),
                   width=max(1,int(2.2*s)),joint="curve")
        d.line([(rx,ry),tip],fill=(120,170,205,min(255,al+80)),width=max(2,int(3.2*s)))

def semut_terbang(img,cx,cy,s,t,ratu=False,arah=1,pitch=0.0,kecepatan=1.0):
    lap=Image.new("RGBA",(980,760),(0,0,0,0)); d=ImageDraw.Draw(lap,"RGBA")
    ox,oy=490,430
    flap=math.sin(t*36*kecepatan)          # kepakan cepat bergetar
    flap2=math.sin(t*36*kecepatan-0.9)
    # sayap jauh (lebih gelap) lalu badan, lalu sayap dekat
    _sayap_terbang(d,ox+arah*6*s,oy-58*s,s*0.92,flap2,arah,168,120)
    # kaki terlipat menggantung, berayun terlambat dari badan
    gel=(84,40,20)
    for i,px in enumerate([-30,0,30]):
        ayun=math.sin(t*7-i*1.4)*13*s
        kx=ox+arah*px*s; ky=oy+34*s
        lutut=(kx+arah*22*s+ayun*0.4,ky+38*s); kaki=(lutut[0]-arah*26*s+ayun,lutut[1]+34*s)
        d.line([(kx,ky),lutut,kaki],fill=gel,width=max(3,int(7*s)),joint="curve")
        d.ellipse([lutut[0]-5*s,lutut[1]-5*s,lutut[0]+5*s,lutut[1]+5*s],fill=gel)
    # perut besar beruas (ratu lebih besar)
    ax=ox-arah*(104 if ratu else 88)*s; prx=(94 if ratu else 74)*s; pry=(62 if ratu else 49)*s
    pts=[]
    for i in range(25):
        a=i/24*2*math.pi
        belakang=max(0,-math.cos(a)) if arah>0 else max(0,math.cos(a))
        pts.append((ax+math.cos(a)*prx,oy-2*s+math.sin(a)*pry*(1-0.36*belakang)))
    d.polygon(pts,fill=(66,30,18))
    d.polygon([(ax+(x-ax)*0.94,oy-4*s+(y-oy)*0.9) for x,y in pts],fill=(122,58,30))
    d.ellipse([ax-prx*0.72,oy-pry*0.94,ax+prx*0.42,oy-pry*0.1],fill=(196,112,58))
    d.ellipse([ax-prx*0.5,oy-pry*0.86,ax+prx*0.1,oy-pry*0.44],fill=(232,168,116))
    for i in range(4):
        x=ax+arah*(48-i*29)*s
        d.arc([x-21*s,oy-pry*0.98,x+21*s,oy+pry*0.9],start=292,end=68,fill=(66,30,18),width=max(2,int(7*s)))
    for dx,r in [(-38,12),(-18,10)]:
        px=ox+arah*dx*s
        R._grad_ellipse(d,[px-r*s,oy-17*s,px+r*s,oy+9*s],(196,96,44),(242,158,88),(128,56,26))
    # dada + kepala
    R._grad_ellipse(d,[ox-46*s,oy-38*s,ox+48*s,oy+34*s],(196,96,44),(242,158,88),(128,56,26))
    hx,hy=ox+arah*78*s,oy-20*s
    d.line([(ox+arah*36*s,oy-10*s),(hx-arah*28*s,hy+7*s)],fill=(196,96,44),width=max(5,int(21*s)))
    R._grad_ellipse(d,[hx-46*s,hy-44*s,hx+46*s,hy+44*s],(196,96,44),(242,158,88),(128,56,26))
    d.ellipse([hx+arah*2*s-21*s,hy+6*s,hx+arah*2*s+23*s,hy+35*s],fill=(246,190,140))
    for sgn in (-1,1):  # rahang
        mx,my=hx+arah*42*s,hy+(16+sgn*7)*s
        d.line([(mx,my),(mx+arah*20*s,my-4*s),(mx+arah*32*s,my+(10 if sgn>0 else -2)*s)],
               fill=gel,width=max(2,int(6*s)),joint="curve")
    # antena tertiup ke belakang, ujung terlambat
    for sgn in (-1,1):
        bx,byy=hx+arah*(14+sgn*7)*s,hy-38*s
        siku=(bx-arah*8*s,byy-58*s+math.sin(t*9+sgn)*5*s)
        d.line([(bx,byy),siku],fill=gel,width=max(2,int(6*s)),joint="curve")
        px,py=siku
        for i in range(6):
            nx=px-arah*(13-i)*s; ny=py+(-8+i*4+math.sin(t*11-i)*2.4)*s
            d.line([(px,py),(nx,ny)],fill=gel,width=max(2,int((5-i*0.4)*s)),joint="curve")
            px,py=nx,ny
    ex,ey=hx+arah*16*s,hy-10*s
    R._grad_ellipse(d,[ex-13*s,ey-16*s,ex+13*s,ey+16*s],(52,30,18),(120,76,44),(26,14,8))
    d.ellipse([ex+1*s,ey-12*s,ex+9*s,ey-4*s],fill=(255,255,255))
    if ratu:
        d.polygon([(hx-25*s,hy-38*s),(hx-15*s,hy-74*s),(hx-2*s,hy-44*s),(hx+11*s,hy-76*s),(hx+23*s,hy-40*s)],
                  fill=(246,192,58),outline=(190,138,32))
        for dx in (-15,0,13):
            d.ellipse([hx+(dx-4)*s,hy-48*s,hx+(dx+4)*s,hy-40*s],fill=(226,84,84))
    _sayap_terbang(d,ox+arah*14*s,oy-66*s,s,flap,arah,196,185)
    # badan miring mengikuti arah gerak + goyang kepakan
    miring=pitch+math.sin(t*36*kecepatan)*2.2
    lap=lap.rotate(-miring,center=(ox,oy),resample=Image.BICUBIC)
    img.paste(lap,(int(cx-ox),int(cy-oy)),lap)

def latar_langit(t):
    img=Image.new("RGB",(W,H),(140,205,240)); d=ImageDraw.Draw(img,"RGBA"); rnd=random.Random(21)
    for y in range(H):
        d.line([(0,y),(W,y)],fill=lcol((92,174,232),(226,247,252),y/H))
    for r,a in [(160,28),(118,44),(82,72)]:
        d.ellipse([118-r,128-r,118+r,128+r],fill=(255,236,160,a))
    d.ellipse([64,74,172,182],fill=(255,224,120)); d.ellipse([84,90,156,150],fill=(255,248,205))
    for j,(cx,cy,s) in enumerate([(330,150,1.0),(610,300,0.8),(150,440,0.7),(570,92,0.65),(100,770,0.55),(650,650,0.6),(420,980,0.5)]):
        cx=((cx-t*(16+j*5))%980)-130
        for dx,dy,r in [(-80,14,48),(-28,-12,64),(40,-6,56),(90,16,42)]:
            d.ellipse([cx+dx*s-r*s,cy+dy*s-r*0.52*s,cx+dx*s+r*s,cy+dy*s+r*0.52*s],fill=(255,255,255,215))
        d.ellipse([cx-70*s,cy+8*s,cx+85*s,cy+34*s],fill=(205,230,245,120))
    # garis angin + serbuk sari beterbangan
    for j in range(16):
        y=180+j*62+math.sin(t*2+j)*10; x=((j*173-t*260)%900)-90
        d.line([(x,y),(x+74,y-8)],fill=(255,255,255,110),width=4)
    for j in range(40):
        x=(j*97-t*46)%W; y=(j*61+math.sin(t*3+j)*18)%1050
        d.ellipse([x-3,y-3,x+3,y+3],fill=(255,240,170,170))
    d.rectangle([0,1130,W,H],fill=(82,158,58))
    for _ in range(650):
        x=rnd.uniform(0,W); h=rnd.uniform(36,130); lean=rnd.uniform(-18,18)
        c=rnd.choice([(52,132,42),(74,168,56),(96,190,70),(42,112,38)])
        d.line([(x,1170),(x+lean*0.4,1170-h*0.6),(x+lean,1170-h)],fill=c,width=rnd.randint(3,6),joint="curve")
    return img

# ---------------- adegan per bagian ----------------
def adegan(i,t):
    dur=DUR[i]; p=clamp(t/dur); gt=MULAI[i]+t
    if i==0:  # hook kota utuh -> wajah ratu (bergegas)
        dunia=kota(1.0)
        # storyboard: ratu sendirian -> kamera mendekat tubuh -> berputar
        # memperlihatkan ribuan di belakang -> kembali wajah ratu
        keys=[(0,800,1330,860),(1.8,800,1310,640),(3.2,980,1220,980),
              (4.64,620,1160,1320),(5.84,760,1240,920),(7.89,858,1226,535)]
        img,k,P=kamera_ikut(dunia,t,keys)
        pekerja_kota(img,P,k,gt,1.0)
        px,py=P(800,1432); semut_putar(img,px,py,1.28*k,0,arah=1,langkah=gt*2.2,ratu=True)
        label(img,"RIBUAN SEMUT",p,0.55)
    elif i==1:  # terbang: lepas landas, kawanan berputar, kawin, simpan
        img=latar_langit(gt)
        # gundukan sarang lama di bawah kiri awal
        d=ImageDraw.Draw(img,"RGBA")
        if t<5.3:
            turun=int(ease(clamp((t-3.09)/2.2))*340) if t>3.09 else 0
            d.pieslice([-160,1010+turun,360,1260+turun],start=180,end=360,fill=(126,86,50))
            for j in range(90):
                rr=random.Random(j); x=rr.uniform(0,300); y=1135-abs(x-100)*0.4+rr.uniform(-12,20)
                d.ellipse([x-4,y-4,x+4,y+4],fill=rr.choice([(170,122,74),(96,62,36)]))
        # kawanan bersayap berputar-putar (bukan meluncur lurus)
        for j in range(11):
            fase=gt*(0.55+j*0.05)+j*1.93
            fx=360+math.cos(fase)*(250+j*14)+math.sin(gt*0.7+j)*40
            fy=430+math.sin(fase*1.35)*(190+(j%4)*46)
            vx=-math.sin(fase); vy=math.cos(fase*1.35)*0.8
            arah=1 if vx>=0 else -1
            pitch=math.degrees(math.atan2(vy,abs(vx)+0.25))*(1 if arah>0 else -1)*0.55
            semut_terbang(img,fx,fy,0.34+(j%3)*0.06,gt+j*0.7,arah=arah,pitch=pitch)
        # ratu: pemanasan sayap di gundukan, lepas landas pas kata terbang (3.09)
        if t<3.09:
            qx,qy=265,1062; pitch=-6
            semut_terbang(img,qx,qy,1.02,gt,ratu=True,arah=1,pitch=pitch,kecepatan=0.45+t*0.18)
        else:
            u=clamp((t-3.09)/10.8)
            # kamera mengikuti dari belakang lalu mendekat ke tubuh ratu
            qx=lerp(265,365,ease(clamp(u*1.6)))+math.sin(gt*1.15)*42
            qy=lerp(1062,545,ease(clamp((t-3.09)/3.4)))+math.sin(gt*2.05)*38
            pitch=math.cos(gt*2.05)*17-8
            if t>9.49:  # sesudah kawin: bercahaya, terbang menjauh
                glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow,"RGBA")
                for r,a in [(190,26),(140,40),(96,58)]:
                    gd.ellipse([qx-r,qy-r,qx+r,qy+r],fill=(255,224,140,a))
                img.paste(glow,(0,0),glow)
            zoom_ratu=lerp(1.02,1.42,ease(clamp((t-5.3)/2.0))) if t<9.49 else 1.18
            semut_terbang(img,qx,qy,zoom_ratu,gt,ratu=True,arah=1,pitch=pitch)
            # jantan mendekat berputar, bertemu pas kata kawin (7.29), lalu pergi
            if 5.0<t<10.6:
                if t<7.29:
                    u2=ease(clamp((t-5.0)/2.29))
                    mx=lerp(760,qx+225,u2)+math.sin(gt*4.2)*30
                    my=lerp(300,qy+66,u2)+math.cos(gt*3.6)*26
                    marah=-1; mpitch=12
                elif t<8.6:
                    mx,my=qx+225+math.sin(gt*5)*10,qy+66+math.cos(gt*4.4)*9
                    marah=-1; mpitch=6
                else:
                    u3=ease(clamp((t-8.6)/2.0))
                    mx=lerp(qx+225,820,u3); my=lerp(qy+66,980,u3)
                    marah=1; mpitch=24
                semut_terbang(img,mx,my,0.82,gt+2.1,arah=marah,pitch=mpitch)
                if 7.29<t<8.6:  # hati kecil saat bertemu
                    hx,hy=qx+118,qy-128+math.sin(gt*5)*7
                    d=ImageDraw.Draw(img,"RGBA")
                    d.ellipse([hx-17,hy-15,hx,hy+4],fill=(232,92,104))
                    d.ellipse([hx,hy-15,hx+17,hy+4],fill=(232,92,104))
                    d.polygon([(hx-15,hy),(hx+15,hy),(hx,hy+24)],fill=(232,92,104))
        if 9.49<=t<12.47:
            # visual ilustratif dalam tubuh ratu: kantong penyimpanan sperma
            img=Image.new("RGB",(W,H),(74,34,30)); d=ImageDraw.Draw(img,"RGBA")
            for y in range(H): d.line([(0,y),(W,y)],fill=lcol((112,52,42),(52,24,28),y/H))
            # penampang perut besar
            d.ellipse([-190,300,910,1010],fill=(150,78,46),outline=(92,44,26),width=10)
            d.ellipse([-120,360,840,950],fill=(206,128,76))
            for i in range(4):
                x=90+i*165
                d.arc([x-95,330,x+95,980],start=285,end=75,fill=(122,58,32),width=16)
            # kantong spermateka bercahaya, titik sperma masuk berdenyut
            denyut=1+math.sin(gt*5)*0.045
            cx,cy,rx,ry=405,655,185*denyut,150*denyut
            for r,a in [(250,26),(205,42)]:
                d.ellipse([cx-r,cy-r*0.82,cx+r,cy+r*0.82],fill=(255,214,140,a))
            d.ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=(255,226,168),outline=(214,150,72),width=8)
            d.ellipse([cx-rx*0.72,cy-ry*0.72,cx+rx*0.72,cy+ry*0.72],fill=(255,244,205))
            rr=random.Random(31)
            for j in range(90):
                a=rr.uniform(0,6.283); rad=math.sqrt(rr.random())
                x=cx+math.cos(a)*rx*0.62*rad+math.sin(gt*3+j)*7
                y=cy+math.sin(a)*ry*0.62*rad+math.cos(gt*2.6+j)*6
                d.ellipse([x-7,y-4,x+7,y+4],fill=(196,116,52))
                d.line([(x-7,y),(x-24,y+math.sin(gt*6+j)*6)],fill=(196,116,52),width=3)
            # saluran masuk dari kiri, aliran titik menuju kantong
            d.line([(0,760),(150,720),(cx-rx+18,cy+30)],fill=(255,226,168),width=34,joint="curve")
            for j in range(12):
                f=((gt*0.35+j/12)%1.0)
                x=lerp(0,cx-rx+30,f); y=lerp(760,cy+30,f)-math.sin(f*3.14)*34
                d.ellipse([x-9,y-9,x+9,y+9],fill=(255,250,220))
            # telur masa depan di kanan
            for j in range(7):
                ex,ey=610+(j%3)*52,520+(j//3)*86
                telur(d,ex,ey,30)
            R.teks_tengah(d,190,"DI DALAM TUBUH RATU",44)
            label(img,"SIMPANAN SPERMA",0.9,0.0,sz=46)
        label(img,"BERTAHUN-TAHUN",p,0.86)
    elif i==2:  # mendarat, lepas sayap, menggali masuk tanah
        gali=ease(clamp((t-4.34)/4.6))
        dunia=kota(0.10+0.14*gali,gali_masuk=gali)
        # kamera mengikuti sayap terlepas, turun ke kaki+rahang, mengikuti lubang
        img,k,P=kamera_ikut(dunia,t,[(0,800,520,920),(1.5,800,390,700),
            (2.16,790,400,760),(3.3,900,420,760),(4.34,830,520,700),
            (6.2,800,850,760),(8.2,800,1150,820),(10.01,800,1285,880)])
        d=ImageDraw.Draw(img,"RGBA")
        if t<2.16:  # mendarat: sayap mengerem, badan menanjak, kaki menyentuh gundukan
            u=ease(clamp(t/1.5))
            qx=lerp(430,800,u); qy=lerp(120,318,u)
            px,py=P(qx,qy)
            semut_terbang(img,px,py,1.05*k,gt,ratu=True,arah=1,pitch=lerp(-14,20,u))
            if t>1.2:  # debu pendaratan
                for j in range(16):
                    rr=random.Random(j*3+int(gt*6)); a=rr.uniform(-3.0,-0.1); jarak=rr.uniform(30,120)*k
                    bx,by=P(800,352); tx=bx+math.cos(a)*jarak; ty=by+math.sin(a)*jarak*0.5
                    d.ellipse([tx-5,ty-5,tx+5,ty+5],fill=(190,150,100,170))
        else:
            # sayap terlepas satu-satu, jatuh berputar ke tanah
            sp=ease(clamp((t-2.16)/1.9))
            for sgn,delay in [(-1,0.0),(1,0.35)]:
                u=ease(clamp(sp*1.35-delay))
                sx,sy=P(800+sgn*(60+u*230),300+u*58)
                lap=Image.new("RGBA",(520,380),(0,0,0,0)); ld=ImageDraw.Draw(lap,"RGBA")
                _sayap_terbang(ld,260,210,0.72*k,-0.25,sgn,205,int(165*(1-u*0.55)))
                lap=lap.rotate(sgn*u*130,center=(260,210),resample=Image.BICUBIC)
                img.paste(lap,(int(sx-260),int(sy-210)),lap)
            d=ImageDraw.Draw(img,"RGBA")
            # gundukan hasil galian tumbuh di belakang ratu
            if gali>0:
                gx,gy=P(612,352); gr=(40+gali*105)*k
                d.pieslice([gx-gr,gy-gr*0.85,gx+gr,gy+gr*0.4],start=180,end=360,fill=(140,96,56))
                for j in range(60):
                    rr=random.Random(j*7); x=gx+rr.gauss(0,gr*0.55); y=gy-abs(rr.gauss(0,gr*0.3))
                    r=rr.uniform(2,6)*k; d.ellipse([x-r,y-r,x+r,y+r],fill=rr.choice([(190,140,88),(110,72,40)]))
            # ratu mengeruk: kepala menunduk ke tanah, badan masuk lorong bertahap
            # jalur masuk: permukaan (800,352) turun ke ruang ratu (800,1280)
            if gali<0.18:
                qx,qy=800,352+gali*260; pitch=lerp(6,52,gali/0.18)
            else:
                u=ease(clamp((gali-0.18)/0.82))
                qx=800+math.sin(u*2.4)*46; qy=lerp(399,1210,u); pitch=lerp(52,10,u)
            keruk=math.sin(gt*13)*7*gali if gali>0 else 0
            px,py=P(qx,qy+keruk*0.4)
            semut_putar(img,px,py,0.94*k,pitch,arah=1,langkah=gt*13 if gali>0 else gt*2,ratu=True)
            if gali>0:
                # kaki depan mengeruk bergantian + gumpalan di rahang + tanah beterbangan ke gundukan
                hx,hy=P(qx+118,qy+66)
                for sgn in (-1,1):
                    fase=gt*13+sgn*math.pi
                    fx=hx+math.sin(fase)*34*k; fy=hy+34*k+max(0,math.cos(fase))*16*k
                    d.line([(hx-30*k,hy-6*k),(hx+6*k,hy+30*k),(fx,fy)],fill=(84,40,20),width=max(3,int(8*k)),joint="curve")
                d.ellipse([hx+16*k,hy+6*k,hx+58*k,hy+42*k],fill=(126,86,50),outline=(96,62,36),width=3)
                for j in range(42):
                    rr=random.Random(j*31+int(gt*9))
                    fase=rr.random()
                    tx=lerp(hx,612*k*0+ (P(612,352)[0]),fase)
                    ty=lerp(hy,P(612,300)[1],fase)-math.sin(fase*math.pi)*150*k
                    r=rr.uniform(4,13)*k
                    d.ellipse([tx-r,ty-r,tx+r,ty+r],fill=rr.choice([(170,122,74),(120,80,46),(205,158,102)]))
                # lubang mulut lorong gelap di permukaan
                mx,my=P(800,356); mr=(34+gali*40)*k
                d.ellipse([mx-mr,my-mr*0.34,mx+mr,my+mr*0.34],fill=(36,22,13))
        label(img,"MULAI DARI LUBANG KECIL",p,0.84,sz=42)
    elif i==3:  # tutup pintu, sendirian, ruang tetangga terbentuk, energi turun
        tutup=ease(clamp((t-0.57)/2.2))
        growth=lerp(0.24,0.56,ease(p))
        dunia=kota(growth,pintu_tutup=tutup)
        # kamera mengikuti tanah menutup, masuk ruang, mendekat tubuh ratu
        keys=[(0,800,500,700),(1.6,800,540,720),(3.0,800,940,900),
              (4.77,780,1300,800),(8.33,825,1285,560),(10.01,840,1260,520)]
        img,k,P=kamera_ikut(dunia,t,keys)
        d=ImageDraw.Draw(img,"RGBA")
        # siklus siang-malam di permukaan: matahari bergerak, langit menggelap-berulang
        siklus=(t/3.4)%1.0
        if siklus>0.62:
            gelap=Image.new("RGBA",(W,300),(16,22,58,int(120*math.sin((siklus-0.62)/0.38*math.pi))))
            img.paste(gelap,(0,0),gelap)
        # ratu kelelahan: mata terpejam (tidur>=0.6), antena rebah, napas pelan
        lelah=lerp(0.35,0.68,ease(p))
        napas=math.sin(gt*1.7)*5
        if t<2.8:
            # ratu mendorong tanah menutup pintu, badan condong mendorong
            dorong=ease(clamp(t/2.8)); qx,qy=lerp(690,800,dorong),lerp(690,760,dorong)
            px,py=P(qx,qy); semut_putar(img,px,py,0.92*k,34,arah=1,langkah=gt*9,ratu=True)
            for j in range(18):
                rr=random.Random(j*19+int(gt*7)); bx,by=P(800,470)
                tx=bx+rr.uniform(-70,70)*k; ty=by+rr.uniform(-26,60)*k; r=rr.uniform(4,12)*k
                d.ellipse([tx-r,ty-r,tx+r,ty+r],fill=(150,104,62))
        else:
            masuk=ease(clamp((t-2.8)/1.8))
            qx,qy=lerp(800,760,masuk),lerp(760,1432,masuk)+napas
            px,py=P(qx,qy); semut_putar(img,px,py,lerp(0.92,1.42,masuk)*k,lerp(30,0,masuk),arah=1,langkah=gt*3,tidur=lelah*masuk,ratu=True)
        if t>4.77:
            # animasi ilustratif cadangan energi mengalir dari tubuh ratu
            for j in range(16):
                rr=random.Random(j*23)
                ex,ey=P(620+rr.uniform(-95,95)+math.sin(gt*2+j)*10,1352+rr.uniform(-42,42))
                r=(4+5*abs(math.sin(gt*3+j)))*k
                d.ellipse([ex-r,ey-r,ex+r,ey+r],fill=(255,214,110,200))
                d.ellipse([ex-r*0.45,ey-r*0.45,ex+r*0.45,ey+r*0.45],fill=(255,250,215))
        if p>0.66:
            for j,(dx,dy) in enumerate([(170,0),(225,8),(120,10)]):
                ex,ey=P(760+dx,1408+dy); telur(d,ex,ey,32*k)
        # meter cadangan energi turun pas kata cadangan energi
        if t>4.77:
            energi=lerp(1.0,0.28,ease(clamp((t-4.77)/4.6)))
            bx,by,bw,bh=86,1010,548,44
            d.rounded_rectangle([bx-6,by-6,bx+bw+6,by+bh+6],radius=16,fill=(40,24,14,190))
            d.rounded_rectangle([bx,by,bx+bw*energi,by+bh],radius=12,
                                fill=lcol((232,92,72),(120,200,92),energi))
            R.teks_tengah(d,by-58,"CADANGAN ENERGI",38)
        # gelap menyempit ke ratu di akhir
        if p>0.55:
            gelap=Image.new("RGBA",(W,H),(8,6,16,int(86*(p-0.55)/0.45)))
            img.paste(gelap,(0,0),gelap)
            cahaya=Image.new("L",(W,H),0); cd=ImageDraw.Draw(cahaya)
            px,py=P(800,1330); cd.ellipse([px-330*k,py-330*k,px+330*k,py+330*k],fill=120)
            cahaya=cahaya.filter(ImageFilter.GaussianBlur(90))
            img.paste(Image.new("RGB",(W,H),(255,214,150)),(0,0),cahaya.point(lambda v:int(v*0.32)))
        label(img,"BERMINGGU-MINGGU SENDIRIAN",p,0.50,sz=40)
    elif i==4:  # telur -> larva -> kepompong -> pekerja pertama
        growth=lerp(0.56,0.70,ease(p))
        dunia=kota(growth,pintu_tutup=1.0)
        # kamera ke bawah tubuh ratu, zoom telur, fokus larva/kepompong/lahir
        keys=[(0,800,1280,900),(2.76,905,1385,640),(4.34,1060,1405,620),
              (6.96,1185,1335,650),(9.7,1150,1385,700),(12.0,880,1320,800),(13.57,850,1300,760)]
        img,k,P=kamera_ikut(dunia,t,keys)
        d=ImageDraw.Draw(img,"RGBA")
        px,py=P(720,1432); semut_putar(img,px,py,1.4*k,0,arah=1,langkah=gt*1.7,ratu=True)
        if 1.4<t<4.6:
            # telur keluar dari bawah perut ratu, membesar lalu diletakkan
            fase=((t-1.4)%1.05)/1.05
            ex,ey=P(lerp(560,900,ease(fase)),lerp(1405,1415,fase)-math.sin(fase*3.14)*26)
            telur(d,ex,ey,(13+23*ease(fase))*k)
        # telur bertambah pas kata bertelur, di ruang ratu & ruang telur
        n=int(3+13*ease(clamp((t-2.76)/2.2))) if t>2.76 else 3
        rnd=random.Random(9)
        for j in range(n):
            ex,ey=P(985+rnd.gauss(0,85),1406-abs(rnd.gauss(0,28))); telur(d,ex,ey,rnd.uniform(24,36)*k)
        if t>4.34:
            for j in range(6):
                lx,ly=P(1010+j*72,1392-(j%2)*44); larva(d,lx,ly,1.55*k,gt+j)
            for j in range(5):
                lx,ly=P(360+(j-2)*90,1042-(j%2)*30); larva(d,lx,ly,0.95*k,gt+j*2)
        if t>6.96:
            for j in range(4):
                cx,cy=P(1140+j*78,1318); kepompong(d,cx,cy,0.95*k,gt+j*2)
            for j in range(4):
                cx,cy=P(1240+(j-1.5)*105,1018); kepompong(d,cx,cy,0.9*k,gt+j)
        if t>9.7:  # pekerja pertama keluar kepompong, jalan ke ratu
            wp=ease(clamp((t-9.7)/2.6)); wx=lerp(1230,940,wp)
            # kepompong terbuka dua belah, pekerja pertama keluar membesar
            for sgn in (-1,1):
                cx,cy=P(1230+sgn*wp*86,1408-wp*18)
                d.pieslice([cx-62*k,cy-30*k,cx+62*k,cy+30*k],start=90 if sgn<0 else 270,
                           end=270 if sgn<0 else 90,fill=(196,150,96),outline=(150,108,62),width=3)
            px,py=P(wx,1432); semut_putar(img,px,py,lerp(0.34,0.66,ease(clamp(wp*1.6)))*k,0,arah=-1,langkah=gt*10)
            if wp>0.8:
                hx,hy=P(845,1212+math.sin(gt*4)*7)
                d.ellipse([hx-17*k,hy-15*k,hx,hy+4*k],fill=(232,92,104))
                d.ellipse([hx,hy-15*k,hx+17*k,hy+4*k],fill=(232,92,104))
                d.polygon([(hx-15*k,hy),(hx+15*k,hy),(hx,hy+24*k)],fill=(232,92,104))
        lab="TELUR" if t<4.34 else "LARVA" if t<6.96 else "KEPOMPONG" if t<9.7 else "PEKERJA PERTAMA"
        label(img,lab,p,0.04,sz=50)
    elif i==5:  # pekerja aktif semua ruang, ratu bertelur
        growth=lerp(0.70,0.94,ease(p))
        dunia=kota(growth)
        # kamera mengikuti pekerja makanan, perawat telur, penggali, penjaga, ratu
        keys=[(0,900,1240,950),(1.85,1040,1220,700),(3.38,390,1010,690),
              (4.77,1245,1510,740),(6.2,800,670,690),(8.5,810,1330,740),(11.01,825,1310,700)]
        img,k,P=kamera_ikut(dunia,t,keys)
        pekerja_kota(img,P,k,gt,growth)
        d=ImageDraw.Draw(img,"RGBA")
        # pekerja fokus sesuai kata: bawa makanan / rawat telur / gali / jaga
        if t<3.38:
            fx=lerp(1320,860,ease(clamp(t/3.38))); px,py=P(fx,1432)
            semut_putar(img,px,py,0.72*k,0,arah=-1,langkah=gt*11,bawa=True)
        elif t<4.77:
            px,py=P(430+math.sin(gt*2.2)*36,1042); semut_putar(img,px,py,0.66*k,0,arah=1,langkah=gt*6)
            for j in range(5):
                ex,ey=P(520+j*34,1032); telur(d,ex,ey,25*k)
        elif t<6.2:
            px,py=P(1330,1765); semut_putar(img,px,py,0.7*k,38,arah=1,langkah=gt*13)
        # penjaga pintu masuk tegak waspada
        px,py=P(800,690); semut_putar(img,px,py,0.58*k,-18,arah=1,langkah=gt*3)
        px,py=P(700,1432); semut_putar(img,px,py,1.42*k,0,arah=1,langkah=gt*1.9,ratu=True)
        # telur baru muncul berkala di belakang ratu pas bagian akhir
        rnd=random.Random(4)
        for j in range(int(8+16*p)):
            ex,ey=P(985+rnd.gauss(0,80),1408-abs(rnd.gauss(0,30))); telur(d,ex,ey,rnd.uniform(22,34)*k)
        if t>8.5:
            fase=(t-8.5)%0.9
            ex,ey=P(545,1396); telur(d,ex,ey,(14+20*ease(fase/0.9))*k)
        # tanah beterbangan pekerja menggali lorong baru kanan
        if 4.77<t<7.6:
            bx,by=P(1430,1560)
            for j in range(20):
                rr=random.Random(j*17+int(gt*8)); a=rr.uniform(-2.9,-0.2); jarak=rr.uniform(26,150)*k
                tx=bx+math.cos(a)*jarak; ty=by+math.sin(a)*jarak*0.72; r=rr.uniform(3,9)*k
                d.ellipse([tx-r,ty-r,tx+r,ty+r],fill=(170,122,74))
        label(img,"KOLONI TUMBUH",p,0.60)
    else:  # ending: ruang kecil -> kota utuh -> wajah ratu
        growth=lerp(0.92,1.0,ease(clamp(p/0.6)))
        dunia=kota(growth)
        # ratu+telur dekat -> menjauh dinding transparan -> naik skala -> wajah ratu
        keys=[(0,800,1335,650),(2.3,800,1280,980),(5.0,800,1250,1420),
              (7.0,800,1080,1520),(8.0,800,1220,980),(10.8,850,1240,620),(12.53,858,1226,535)]
        img,k,P=kamera_ikut(dunia,t,keys)
        if 2.0<t<8.2:
            # dinding tanah transparan: lapisan terang + jaringan lorong bercahaya
            lap=Image.new("RGBA",(W,H),(255,238,205,int(58*math.sin(clamp((t-2.0)/6.2)*3.14))))
            img.paste(lap,(0,0),lap); d=ImageDraw.Draw(img,"RGBA")
            for r in RUANG:
                cx,cy=P(r[1],r[2])
                d.ellipse([cx-r[3]*k,cy-r[4]*k,cx+r[3]*k,cy+r[4]*k],fill=(255,236,190,34))
        pekerja_kota(img,P,k,gt,1.0)
        if t<2.6:
            fase=(t%0.95)/0.95; d=ImageDraw.Draw(img,"RGBA")
            ex,ey=P(lerp(655,985,ease(fase)),lerp(1405,1415,fase)-math.sin(fase*3.14)*24)
            telur(d,ex,ey,(13+22*ease(fase))*k)
        px,py=P(800,1432); semut_putar(img,px,py,1.28*k,0,arah=1,langkah=gt*2.1,ratu=True)
        if t<8.0: label(img,"KOTA BAWAH TANAH",p,0.30)
        else: label(img,"DIMULAI DARI SEEKOR RATU",p,0.68,sz=42)
    # subtitle frasa pas kata
    d=ImageDraw.Draw(img,"RGBA"); vt=MULAI[i]+t
    for a,b,txt in FRASA[i]:
        if a<=vt<b:
            sz=54
            while sz>30 and d.textbbox((0,0),txt,font=R.font(sz))[2]>W-56: sz-=4
            R.teks_tengah(d,H-188,txt,sz)
    return img

def frame_global(t):
    vt=max(0.0,t-VO_OFF)
    if vt>=TOTAL: vt=TOTAL-0.001
    i=0
    while i<6 and vt>=MULAI[i+1]: i+=1
    lokal=vt-MULAI[i]
    img=adegan(i,lokal)
    if i<6 and lokal>DUR[i]-0.30:  # silang singkat antar bagian saja
        f=ease((lokal-(DUR[i]-0.30))/0.30)
        img=Image.blend(img,adegan(i+1,0.0),f*0.85)
    return img

def main():
    mode=sys.argv[1] if len(sys.argv)>1 else "sheet"
    if mode=="sheet":
        titik=[2.5,6.5,10.5,14.5,18,24,27,30,34,39,44,48,52,56,60,64,69,74,78]
        cols=5; rows=(len(titik)+cols-1)//cols
        sheet=Image.new("RGB",(W//2*cols,H//2*rows),(20,20,20))
        for idx,vt in enumerate(titik):
            f=frame_global(vt+VO_OFF).resize((W//2,H//2))
            sheet.paste(f,((idx%cols)*(W//2),(idx//cols)*(H//2)))
            dd=ImageDraw.Draw(sheet)
            dd.text(((idx%cols)*(W//2)+12,(idx//cols)*(H//2)+10),f"{vt}s",font=R.font(30),
                    fill=(255,255,0),stroke_width=3,stroke_fill=(0,0,0))
        sheet.save(os.path.join(_here,"sheet-ratu-v3-cek.jpg"),quality=88)
        print("sheet ok"); return
    if mode=="bagian":
        i=int(sys.argv[2])-1
        mulai=MULAI[i]+VO_OFF-(0.30 if i>0 else 0)
        akhir=MULAI[i]+DUR[i]+VO_OFF+(0.45 if i==6 else 0)
        if i==0: mulai=0.0
        out=os.path.join(_here,f"ratu-v3-bagian-{i+1}.mp4")
        n=int(round((akhir-mulai)*FPS))
        cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
             "-r",str(FPS),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p",
             "-crf","19","-preset","medium",out]
        pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for fr in range(n):
            pr.stdin.write(frame_global(mulai+fr/FPS).tobytes())
        pr.stdin.close(); pr.wait()
        print("bagian",i+1,out,n,"frame",pr.returncode); return
    print("mode: sheet | bagian N")

if __name__=="__main__":
    main()
