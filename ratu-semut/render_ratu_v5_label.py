#!/usr/bin/env python3
"""Ratu kerajaan semut v5: style ke-1 terkunci (v4) + label kapsul/HUD info style baru, TANPA subtitle. Urutan letak Bos: tiap kalimat VO jadi aksi, objek disebut jadi fokus kamera zoom mengikuti, bukan pemandangan umum. Cara tutorial kemarin: Cara video tutorial kemarin (Ricks Clips/MILO):
kata+suara dulu, potongan pas kata, satu kejadian per shot, sudut baru tiap
+-2 dtk, tiap shot jelas melihat siapa & kenapa (lihat SHOTS), kamera diam
lalu tersentak pada kejadian besar & bergegas ke wajah, badan duluan
kaki/antena terlambat, uji bisu terbaca. Naskah Bos persis, VO lama dipakai.
Perbaikan Bos: letak sesuai urutan kejadian; sebelum digali tidak ada terowongan/ruangan lain; semuanya menggali sendiri bertahap; makanan dan telur hanya di ruang ratu sebelum dipindahkan semut sendiri.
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
(1,0.0,"kota semut utuh (masa depan)","hook: kerajaan ribuan"),(1,2.56,"ratu di ruang ratu","siapa pembangunnya"),
(1,4.64,"pekerja lalu-lalang semua ruang","ribuan semut hidup"),(1,5.84,"wajah ratu","awalnya sendirian"),
(2,0.0,"ratu muda di gundukan sarang lama","sebelum terbang"),(2,3.09,"ratu lepas landas","kata terbang"),
(2,5.3,"kawanan bersayap di langit","meninggalkan sarang"),(2,7.29,"jantan mendekati ratu","kata kawin"),
(2,9.49,"ratu sendirian bercahaya","menyimpan sperma"),(2,12.0,"ratu terbang jauh","bertahun-tahun"),
(3,0.0,"ratu mendarat di tanah polos","kata mendarat, belum ada terowongan"),
(3,2.16,"sayap terlepas jatuh","kata melepaskan sayapnya"),
(3,4.34,"kepala+kaki ratu mengeruk tanah polos","kata menggali, ratu menggali sendiri"),
(3,6.2,"lorong terbentuk mengikuti ratu","lubang makin dalam"),
(3,8.2,"ratu mengeruk ruang pertamanya","memulai kerajaan, hanya satu ruang"),
(4,0.57,"ratu menyumbat pintu dari dalam","kata menutup pintu"),
(4,3.0,"ratu turun ke satu-satunya ruang","tidak keluar lagi, belum ada ruang lain"),
(4,4.77,"ratu lelah + meter energi turun","berminggu-minggu"),
(4,8.33,"wajah ratu mata terpejam","cadangan energi tubuhnya, tanpa telur/makanan"),
(5,0.0,"satu ruang ratu saja","di dalam sarang"),
(5,2.76,"ratu bertelur di ruangnya","kata bertelur, telur hanya di ruang ratu"),
(5,4.34,"telur jadi larva di ruang ratu","kata larva"),(5,6.96,"kepompong di ruang ratu","kata kepompong"),
(5,9.7,"pekerja pertama lahir di ruang ratu","kata lahirlah"),
(5,12.0,"pekerja menghampiri ratu","membantu sang ratu"),
(6,0.0,"pekerja menggali naik membuka pintu","para pekerja mulai"),
(6,1.94,"pekerja mengambil makanan di permukaan","mencari makanan"),
(6,3.2,"makanan diletakkan di ruang ratu","makanan hanya di ruang ratu dulu"),
(6,3.48,"pekerja merawat telur di ruang ratu","merawat telur"),
(6,4.86,"pekerja menggali terowongan baru","menggali terowongan, belum ada sebelum digali"),
(6,5.6,"pekerja mengeruk ruang rawat baru","ruangan digali sendiri"),
(6,6.3,"penjaga di pintu, pembawa tanah lewat","menjaga sarang"),
(6,7.92,"ratu bertelur, pekerja memindahkan telur","ratunya terus menghasilkan telur"),
(6,9.6,"telur diletakkan di ruang rawat","dipindahkan semut sendiri sesudah ruang digali"),
(7,0.0,"ruang ratu + ruang rawat saja","waktu berlalu"),
(7,2.3,"pekerja menggali ruang makanan","kota tumbuh karena digali"),
(7,3.9,"makanan dipindah pekerja ke ruang makanan","makanan pindah sesudah ruang ada"),
(7,4.6,"tim pekerja menggali ruangan lain satu per satu","jadi kota bawah tanah"),
(7,6.8,"kota utuh penuh semut","dihuni ribuan"),
(7,8.0,"ratu di tengah kota","kerajaan besar"),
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

def _base_tanah(gundukan=True):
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
    if gundukan: d.pieslice([640,252,960,430],start=180,end=360,fill=(126,86,50))
    for _ in range(420 if gundukan else 0):
        x=rnd.uniform(665,935); y=348-abs(x-800)*0.55+rnd.uniform(-16,28); r=rnd.uniform(2,7)
        d.ellipse([x-r,y-r,x+r,y+r],fill=rnd.choice([(170,122,74),(96,62,36),(200,152,96)]))
    for lapis,(ybase,hmin,hmax,cols,jml) in enumerate([(366,40,110,[(44,116,36),(58,140,44)],1000),
                                                       (376,54,140,[(66,164,50),(88,188,62),(110,206,76)],1000)]):
        for _ in range(jml):
            x=rnd.uniform(-10,WW+10)
            if gundukan and 655<x<945 and lapis==1: continue
            h=rnd.uniform(hmin,hmax); lean=rnd.uniform(-30,30); w=rnd.uniform(4,8); c=rnd.choice(cols)
            d.polygon([(x-w,ybase),(x+w,ybase),(x+lean*0.55,ybase-h*0.62),(x+lean,ybase-h)],fill=c)
            d.line([(x,ybase-6),(x+lean,ybase-h)],fill=lcol(c,(230,255,190),0.4)+(200,),width=2)
    for _ in range(40):
        x=rnd.uniform(24,WW-24); y=rnd.uniform(262,340)
        if gundukan and 660<x<940: continue
        c=rnd.choice([(255,205,80),(255,142,168),(255,255,255),(196,158,255)])
        d.line([(x,366),(x+rnd.uniform(-8,8),y+10)],fill=(58,140,48),width=4)
        for a in range(6):
            px,py=x+math.cos(a*1.047)*11,y+math.sin(a*1.047)*10
            d.ellipse([px-9,py-8,px+9,py+8],fill=c)
        d.ellipse([x-7,y-7,x+7,y+7],fill=(255,176,36))
    return img
BASE=_base_tanah()
BASE_POLOS=_base_tanah(False)  # tanah polos: belum ada gundukan/terowongan
_cache={}

def _isi_ruang(d,nama,cx,cy,rx,ry,rnd,jumlah=1.0):
    # jumlah = bagian isi yang SUDAH dipindahkan semut ke ruangan ini
    fy=cy+ry*0.62
    if jumlah>0.05:
        d.rounded_rectangle([cx-rx*0.82,fy,cx+rx*0.82,fy+42],radius=20,fill=(242,202,140,int(120*jumlah)))
    for i in range(int(12*jumlah)):
        x=cx-rx*0.72+i*rx*0.13
        d.ellipse([x-7,fy+13,x+7,fy+20],fill=(158,106,60,150))
    if nama in ("telur","rawat"):
        for i in range(int(30*jumlah)):
            x=cx+rnd.gauss(0,rx*0.42); y=fy-14-abs(rnd.gauss(0,30)); r=rnd.uniform(17,30)
            d.ellipse([x-r+3,y+r*0.4,x+r+3,y+r*0.9],fill=(140,104,64,120))
            R._grad_ellipse(d,[x-r,y-r*0.85,x+r,y+r*0.85],(252,244,220),(255,255,248),(216,196,156))
        for i in range(int(7*jumlah)):
            x=cx-rx*0.5+i*rx*0.16; y=fy-8
            for j in range(5):
                r=13-j*1.6
                d.ellipse([x+j*11-r,y-r*0.8,x+j*11+r,y+r*0.8],fill=(250,238,208),outline=(220,200,164),width=2)
    elif nama=="larva":
        for i in range(int(16*jumlah)):
            x=cx+rnd.gauss(0,rx*0.45); y=fy-16-abs(rnd.gauss(0,34)); s=rnd.uniform(0.8,1.2)
            for j in range(5):
                r=(15-j*1.8)*s
                d.ellipse([x+j*13*s-r,y-r*0.8,x+j*13*s+r,y+r*0.8],fill=(250,238,208),outline=(220,200,164),width=2)
        for i in range(int(8*jumlah)):
            x=cx-rx*0.55+i*rx*0.15; y=fy-70
            d.ellipse([x-52,y-24,x+52,y+24],fill=(196,150,96),outline=(150,108,62),width=3)
            for j in range(-2,3):
                d.arc([x+j*18-15,y-22,x+j*18+15,y+22],start=250,end=110,fill=(150,108,62),width=3)
    elif nama in ("makanan","gudang"):
        for i in range(int(34*jumlah)):
            x=cx+rnd.gauss(0,rx*0.45); y=fy-14-abs(rnd.gauss(0,36)); r=rnd.uniform(13,26)
            c=rnd.choice([(226,192,104),(204,164,82),(240,212,134),(186,146,72)])
            R._grad_ellipse(d,[x-r,y-r*0.68,x+r,y+r*0.68],c,lcol(c,(255,250,225),0.55),lcol(c,(120,84,40),0.4))
            d.arc([x-r*0.7,y-r*0.55,x+r*0.7,y+r*0.55],start=200,end=340,fill=lcol(c,(120,84,40),0.45),width=3)
        for i in range(int(6*jumlah)):
            R._daun_detail(d,cx+rnd.gauss(0,rx*0.4),fy-34+rnd.gauss(0,18),rnd.uniform(0.45,0.65),
                           arah=rnd.choice([-1,1]),sudut=rnd.uniform(-0.45,0.1))
    elif nama=="jamur":
        for i in range(int(12*jumlah)):
            x=cx-rx*0.65+i*rx*0.12; y=fy+6; s=rnd.uniform(0.9,1.5)
            d.polygon([(x-7*s,y),(x+7*s,y),(x+4*s,y-32*s),(x-4*s,y-32*s)],fill=(238,224,196))
            d.pieslice([x-26*s,y-60*s,x+26*s,y-14*s],start=180,end=360,fill=(206,164,120))
            d.pieslice([x-21*s,y-56*s,x+17*s,y-20*s],start=180,end=330,fill=(232,198,156))
            for _ in range(6):
                px,py=x+rnd.uniform(-17,17)*s,y-rnd.uniform(38,54)*s
                d.ellipse([px-3,py-2,px+3,py+2],fill=(255,244,220,220))
    elif nama=="jaga":
        for i in range(int(16*jumlah)):
            x=cx+rnd.gauss(0,rx*0.42); y=fy-12-abs(rnd.gauss(0,24)); r=rnd.uniform(12,23)
            c=rnd.choice([(226,192,104),(204,164,82),(122,192,82)])
            R._grad_ellipse(d,[x-r,y-r*0.68,x+r,y+r*0.68],c,lcol(c,(255,250,225),0.5),lcol(c,(120,84,40),0.4))
        for i in range(int(4*jumlah)):
            R._daun_detail(d,cx+rnd.gauss(0,rx*0.4),fy-26,rnd.uniform(0.4,0.55),arah=rnd.choice([-1,1]),sudut=-0.3)
    elif nama=="ratu":
        for i in range(int(9*jumlah)):
            R._daun_detail(d,cx+210+rnd.gauss(0,90),fy-8+rnd.gauss(0,14),rnd.uniform(0.6,0.9),
                           arah=rnd.choice([-1,1]),sudut=rnd.uniform(-0.28,0.05))
        for i in range(int(14*jumlah)):
            x=cx+250+rnd.gauss(0,70); y=fy-12-abs(rnd.gauss(0,22)); r=rnd.uniform(16,27)
            R._grad_ellipse(d,[x-r,y-r*0.85,x+r,y+r*0.85],(252,244,220),(255,255,248),(216,196,156))

def kota_urutan(ruang=None,lorong=None,isi=None,pintu_tutup=0.0,shaft=0.0,shaft_y=602,gundukan=1.0):
    """Keadaan sarang sesuai urutan kejadian (perintah Bos v4).

    ruang: nama->kemajuan galian 0..1 (ruangan TIDAK ada sebelum digali).
    lorong: (dari,ke)->kemajuan panjang galian 0..1 dari arah penggali.
    isi: nama->jumlah isi yang SUDAH dipindahkan semut ke ruangan itu.
    shaft: kemajuan lorong pintu permukaan->shaft_y. gundukan: tanah galian.
    """
    ruang=ruang or {}; lorong=lorong or {}; isi=isi or {}
    key=(tuple(sorted((k,round(v*24)) for k,v in ruang.items())),
         tuple(sorted((k,round(v*24)) for k,v in lorong.items())),
         tuple(sorted((k,round(v*24)) for k,v in isi.items())),
         round(pintu_tutup*20),round(shaft*24),shaft_y,round(gundukan*20))
    if key in _cache: return _cache[key]
    img=(BASE if gundukan>0.98 else BASE_POLOS).copy()
    d=ImageDraw.Draw(img,"RGBA"); rnd=random.Random(5)
    if gundukan<=0.98 and gundukan>0.02:  # gundukan tumbuh dari tanah galian ratu
        gw=170*ease(gundukan); gh=96*ease(gundukan)
        d.pieslice([800-gw,352-gh,800+gw,352+gh*0.55],start=180,end=360,fill=(126,86,50))
        rr=random.Random(41)
        for _ in range(int(420*gundukan)):
            x=rr.uniform(800-gw,800+gw); y=352-abs(x-800)*0.55*ease(gundukan)+rr.uniform(-14,24); r=rr.uniform(2,7)
            d.ellipse([x-r,y-r,x+r,y+r],fill=rr.choice([(170,122,74),(96,62,36),(200,152,96)]))
    # terowongan: hanya sepanjang yang sudah digali penggali
    for (a,b),prog in lorong.items():
        if prog<=0.02: continue
        A,B=RDICT[a],RDICT[b]
        mx,my=(A[1]+B[1])/2+(60 if A[1]<B[1] else -60),(A[2]+B[2])/2
        pts=[(((1-i/28)**2)*A[1]+2*(1-i/28)*(i/28)*mx+(i/28)**2*B[1],
              ((1-i/28)**2)*A[2]+2*(1-i/28)*(i/28)*my+(i/28)**2*B[2]) for i in range(29)]
        pts=pts[:max(2,int(len(pts)*clamp(prog)))]
        wdt=96
        d.line(pts,fill=(46,29,18),width=wdt+34,joint="curve")
        d.line(pts,fill=(104,66,40),width=wdt+16,joint="curve")
        d.line(pts,fill=(206,152,98),width=wdt,joint="curve")
        d.line([(x,y+wdt*0.28) for x,y in pts],fill=(242,202,140,170),width=28,joint="curve")
        fx,fy=pts[-1]  # muka galian membulat
        d.ellipse([fx-wdt*0.55,fy-wdt*0.55,fx+wdt*0.55,fy+wdt*0.55],fill=(206,152,98))
        for x,y in pts[::3]:
            for _ in range(4):
                px,py=x+rnd.gauss(0,wdt*0.3),y+rnd.gauss(0,wdt*0.3); r=rnd.uniform(1.5,4.5)
                d.ellipse([px-r,py-r*0.7,px+r,py+r*0.7],fill=rnd.choice([(232,182,122),(160,106,62)])+(140,))
    # lorong pintu dari permukaan: hanya sepanjang galian
    if shaft>0.02:
        pts=[(800+math.sin(i/28*2.4)*46,352+i/28*(shaft_y-352)) for i in range(29)]
        pts=pts[:max(2,int(len(pts)*clamp(shaft)))]
        wdt=92
        d.line(pts,fill=(46,29,18),width=wdt+30,joint="curve")
        d.line(pts,fill=(104,66,40),width=wdt+14,joint="curve")
        d.line(pts,fill=(206,152,98),width=wdt,joint="curve")
        fx,fy=pts[-1]
        d.ellipse([fx-wdt*0.55,fy-wdt*0.55,fx+wdt*0.55,fy+wdt*0.55],fill=(206,152,98))
        for x,y in pts[::2]:
            for _ in range(5):
                px,py=x+rnd.gauss(0,wdt*0.3),y+rnd.gauss(0,wdt*0.22); r=rnd.uniform(1.5,4.5)
                d.ellipse([px-r,py-r*0.7,px+r,py+r*0.7],fill=rnd.choice([(232,182,122),(160,106,62)])+(150,))
        if shaft>0.92 and shaft_y<700 and pintu_tutup<0.1:  # pijakan sesudah dipakai lalu-lalang
            for i in range(7):
                tt=i/6; x=800+math.sin(tt*2.4)*46; y=420+tt*165
                d.line([(x-38,y),(x+38,y+7)],fill=(140,92,54,180),width=8)
    # ruangan: hanya yang sudah digali, isi hanya yang sudah dipindahkan
    for r in RUANG:
        nama,cx,cy,rx,ry,lahir,isi_nama=r; s=ruang.get(nama,0.0)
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
        for i in range(6):
            x=cx+rr.uniform(-rx2*0.75,rx2*0.75); y=cy-ry2+rr.uniform(4,26); ln=rr.uniform(34,92)
            d.line([(x,y),(x+rr.uniform(-14,14),y+ln)],fill=(104,70,40,210),width=4,joint="curve")
        if s<0.98:  # tepi kasar muka galian ruangan yang sedang dikeruk
            for j in range(26):
                a=j/26*6.283; ex=cx+math.cos(a)*rx2; ey=cy+math.sin(a)*ry2
                rad=rr.uniform(13,30)
                d.ellipse([ex-rad,ey-rad*0.72,ex+rad,ey+rad*0.72],fill=rr.choice([(104,66,40),(126,86,50),(88,56,34)]))
        amt=isi.get(nama,0.0)
        if amt>0.03 and s>0.5: _isi_ruang(d,isi_nama,cx,cy,rx2,ry2,rr,jumlah=amt)
    # sumbat pintu: tanah yang didorong ratu menutup lorong
    if pintu_tutup>0:
        bawah=lerp(400,560,pintu_tutup)
        d.rectangle([738,338,862,bawah],fill=(116,78,46))
        for j in range(40):
            rr=random.Random(j*13)
            x=800+rr.uniform(-58,58); y=rr.uniform(348,bawah); r=rr.uniform(20,46)
            d.ellipse([x-r,y-r*0.72,x+r,y+r*0.72],fill=rr.choice([(126,86,50),(104,68,40),(150,104,62)]))
            d.ellipse([x-r*0.5,y-r*0.45,x+r*0.2,y],fill=(200,152,96,150))
    _cache[key]=img
    return img

def kota_utuh():
    """Kota masa depan untuk hook/ending sesudah semua digali dan diisi."""
    return kota_urutan(ruang={r[0]:1.0 for r in RUANG},
                       lorong={(a,b):1.0 for a,b,_l in TUNNEL},
                       isi={r[0]:1.0 for r in RUANG},shaft=1.0,shaft_y=602,gundukan=1.0)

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
    pass  # label lama dimatikan; info kapsul digambar overlay_info()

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


# ---------------- aksi sesuai urutan: menggali sendiri, memindahkan sendiri ----------------
def ramp(t,a,b): return ease(clamp((t-a)/(b-a)))
def tanah_terbang(d,P,k,x,y,gt,arah=-1,jml=24,kuat=1.0):
    """Tanah beterbangan ke belakang dari muka galian (x,y dunia)."""
    for j in range(jml):
        rr=random.Random(j*31+int(gt*8)); fase=rr.random()
        tx=x-arah*fase*200*kuat+rr.uniform(-16,16)
        ty=y-fase*105*kuat+fase*fase*165*kuat
        sx,sy=P(tx,ty); r=rr.uniform(3.5,11)*k
        d.ellipse([sx-r,sy-r,sx+r,sy+r],fill=rr.choice([(170,122,74),(120,80,46),(205,158,102)]))
def _kepala(x,y,arah,sudut,skala):
    dx,dy=arah*108*skala,-80*skala; a=math.radians(sudut)
    return x+dx*math.cos(a)-dy*math.sin(a),y+dx*math.sin(a)+dy*math.cos(a)
def penggali(img,P,k,x,y,gt,arah=1,sudut=0,skala=0.62,ratu=False):
    """Semut mengeruk muka galian: kaki depan bergantian, gumpalan di rahang, tanah beterbangan."""
    semut_putar(img,*P(x,y),skala*k,sudut,arah=arah,langkah=gt*13,ratu=ratu)
    d=ImageDraw.Draw(img,"RGBA"); hx,hy=_kepala(x,y,arah,sudut,skala)
    sx,sy=P(hx,hy)
    for sgn in (-1,1):
        fase=gt*13+sgn*math.pi
        fx=sx+arah*math.sin(fase)*30*k; fy=sy+30*k+max(0,math.cos(fase))*15*k
        d.line([(sx-arah*26*k,sy-4*k),(sx+arah*4*k,sy+26*k),(fx,fy)],fill=(84,40,20),
               width=max(3,int(7*k)),joint="curve")
    d.ellipse([sx+arah*8*k-17*k,sy+2*k,sx+arah*8*k+17*k,sy+34*k],fill=(126,86,50),outline=(96,62,36),width=3)
    tanah_terbang(d,P,k,hx,hy+26,gt,arah=arah,jml=22)
def titik_rute(pts,f):
    seg=[0.0]
    for i in range(1,len(pts)): seg.append(seg[-1]+math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]))
    s=clamp(f)*seg[-1]; i=1
    while i<len(seg)-1 and seg[i]<s: i+=1
    g=(s-seg[i-1])/max(1e-6,seg[i]-seg[i-1])
    x=lerp(pts[i-1][0],pts[i][0],g); y=lerp(pts[i-1][1],pts[i][1],g)
    vx,vy=pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]
    sudut=math.degrees(math.atan2(vy,vx)); arah=1 if vx>=0 else -1
    if arah<0: sudut=sudut-180 if sudut>0 else sudut+180
    return x,y,sudut,arah
def jalan_rute(img,P,k,pts,f,gt,skala=0.6,bawa=False,biji=False,telur_bawa=False,larva_bawa=False):
    """Semut berjalan menyusuri rute; muatan di rahang depan kepala."""
    x,y,sudut,arah=titik_rute(pts,f)
    semut_putar(img,*P(x,y),skala*k,sudut,arah=arah,langkah=gt*11,bawa=bawa,biji=biji)
    if telur_bawa or larva_bawa:
        d=ImageDraw.Draw(img,"RGBA"); hx,hy=_kepala(x,y,arah,sudut,skala)
        sx,sy=P(hx+arah*16*skala,hy+16*skala)
        if telur_bawa: telur(d,sx,sy,27*k)
        else: larva(d,sx,sy,1.25*k,gt)
    return x,y
def tumpukan_telur(d,P,k,x,y,jumlah,larva_jml=0,gt=0.0):
    rnd=random.Random(17)
    for j in range(int(16*jumlah)):
        ex,ey=P(x+rnd.gauss(0,62),y-abs(rnd.gauss(0,24))); telur(d,ex,ey,rnd.uniform(21,32)*k)
    for j in range(larva_jml):
        lx,ly=P(x-70+j*52,y-12); larva(d,lx,ly,1.3*k,gt+j)
def tumpukan_makanan(d,P,k,x,y,jumlah):
    rnd=random.Random(23)
    for j in range(int(18*jumlah)):
        sx,sy=P(x+rnd.gauss(0,58),y-abs(rnd.gauss(0,26))); r=rnd.uniform(13,25)*k
        c=rnd.choice([(226,192,104),(204,164,82),(240,212,134)])
        R._grad_ellipse(d,[sx-r,sy-r*0.68,sx+r,sy+r*0.68],c,lcol(c,(255,250,225),0.55),lcol(c,(120,84,40),0.4))
    for j in range(int(4*jumlah)):
        lx,ly=P(x+rnd.gauss(0,50),y-26); R._daun_detail(d,lx,ly,0.5*k,arah=rnd.choice([-1,1]),sudut=-0.3)

# ---------------- adegan per bagian ----------------
def adegan(i,t):
    bagian=i  # loop di dalam adegan menimpa i; subtitle wajib pakai bagian ini
    dur=DUR[i]; p=clamp(t/dur); gt=MULAI[i]+t
    if i==0:  # hook kota utuh -> wajah ratu (bergegas)
        dunia=kota_utuh()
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
            label(img,"SIMPANAN SPERMA",0.9,0.0,sz=46)
        label(img,"BERTAHUN-TAHUN",p,0.86)
    elif i==2:  # mendarat di tanah polos, ratu menggali sendiri (belum ada terowongan)
        gali=ramp(t,4.34,9.5)
        shaft_prog=clamp(((t-4.34)/5.16)/0.62)
        ruang_ratu=0.70*ramp(gali,0.55,1.0)
        dunia=kota_urutan(ruang={"ratu":ruang_ratu} if ruang_ratu>0.02 else {},
                          shaft=shaft_prog,shaft_y=1180,gundukan=gali)
        img,k,P=kamera_ikut(dunia,t,[(0,800,500,900),(1.5,800,390,700),
            (2.16,800,400,760),(3.4,880,420,760),(4.34,820,520,700),
            (6.2,800,850,760),(8.2,760,1180,820),(10.01,760,1285,860)])
        d=ImageDraw.Draw(img,"RGBA")
        if t<2.16:  # mendarat di tanah polos: belum ada lubang/gundukan sarang
            u=ease(clamp(t/1.5))
            px,py=P(lerp(430,800,u),lerp(120,352,u))
            semut_terbang(img,px,py,1.05*k,gt,ratu=True,arah=1,pitch=lerp(-14,20,u))
            if t>1.2:
                for j in range(16):
                    rr=random.Random(j*3+int(gt*6)); a=rr.uniform(-3.0,-0.1); jarak=rr.uniform(30,120)*k
                    bx,by=P(800,352); tx=bx+math.cos(a)*jarak; ty=by+math.sin(a)*jarak*0.5
                    d.ellipse([tx-5,ty-5,tx+5,ty+5],fill=(190,150,100,170))
        else:
            sp=ease(clamp((t-2.16)/1.9))  # sayap terlepas satu-satu jatuh ke tanah polos
            for sgn,delay in [(-1,0.0),(1,0.35)]:
                u=ease(clamp(sp*1.35-delay))
                sx,sy=P(800+sgn*(60+u*230),300+u*58)
                lap=Image.new("RGBA",(520,380),(0,0,0,0)); ld=ImageDraw.Draw(lap,"RGBA")
                _sayap_terbang(ld,260,210,0.72*k,-0.25,sgn,205,int(165*(1-u*0.55)))
                lap=lap.rotate(sgn*u*130,center=(260,210),resample=Image.BICUBIC)
                img.paste(lap,(int(sx-260),int(sy-210)),lap)
            d=ImageDraw.Draw(img,"RGBA")
            if gali<=0.02:  # ratu di permukaan, menunduk memeriksa tanah sebelum menggali
                px,py=P(800,352)
                semut_putar(img,px,py,0.94*k,lerp(0,16,ramp(t,3.4,4.34)),arah=1,langkah=gt*2,ratu=True)
            elif gali<0.62:  # ratu mengeruk lorong turun; lorong hanya sepanjang galiannya
                qy=lerp(352,1060,ease(shaft_prog))
                penggali(img,P,k,800+math.sin(gali*7)*26,qy,gt,arah=1,
                         sudut=lerp(10,66,shaft_prog),skala=0.94,ratu=True)
                tanah_terbang(d,P,k,800,352,gt,arah=-1,jml=18)  # tanah dibuang jadi gundukan
                mx,my=P(800,356); mr=(30+gali*46)*k
                d.ellipse([mx-mr,my-mr*0.34,mx+mr,my+mr*0.34],fill=(36,22,13))
            else:  # ratu mengeruk ruang pertamanya sendiri, belum ada ruang lain
                u=ramp(gali,0.62,1.0)
                qx=lerp(800,660,u); qy=lerp(1060,1387,ease(u))
                if u<0.82:
                    penggali(img,P,k,qx,qy,gt,arah=-1,sudut=lerp(42,0,u),skala=0.94,ratu=True)
                else:
                    px,py=P(700,1387)
                    semut_putar(img,px,py,0.98*k,0,arah=1,langkah=gt*2,ratu=True)
        label(img,"MULAI DARI LUBANG KECIL",p,0.84,sz=42)
    elif i==3:  # tutup pintu, sendirian di satu-satunya ruang, tanpa telur/makanan
        tutup=ramp(t,0.57,2.8)
        dunia=kota_urutan(ruang={"ratu":0.70},shaft=1.0,shaft_y=1180,
                          pintu_tutup=tutup,gundukan=1.0)
        img,k,P=kamera_ikut(dunia,t,[(0,800,620,720),(2.8,800,780,820),
            (4.77,780,1300,760),(8.33,800,1280,580),(10.01,810,1260,540)])
        d=ImageDraw.Draw(img,"RGBA")
        siklus=(t/3.4)%1.0  # siang-malam di permukaan
        if siklus>0.62:
            gelap=Image.new("RGBA",(W,300),(16,22,58,int(120*math.sin((siklus-0.62)/0.38*math.pi))))
            img.paste(gelap,(0,0),gelap)
        if t<2.8:  # ratu mendorong tanah menyumbat pintu dari dalam
            dorong=ramp(t,0,2.8)
            penggali(img,P,k,800,lerp(800,650,dorong),gt,arah=1,sudut=-58,skala=0.98,ratu=True)
        else:  # turun ke ruangnya, beristirahat sendirian; belum ada telur/makanan/ruang lain
            masuk=ramp(t,2.8,4.6); lelah=lerp(0.35,0.68,ease(p))
            qx,qy=lerp(800,760,masuk),lerp(650,1387,masuk)+math.sin(gt*1.7)*5*masuk
            px,py=P(qx,qy)
            semut_putar(img,px,py,lerp(0.98,1.28,masuk)*k,lerp(-40,0,masuk),arah=1,
                        langkah=gt*3,tidur=lelah*masuk,ratu=True)
        if t>4.77:  # cadangan energi dari tubuhnya sendiri
            for j in range(16):
                rr=random.Random(j*23)
                ex,ey=P(700+rr.uniform(-95,95)+math.sin(gt*2+j)*10,1300+rr.uniform(-42,42))
                r=(4+5*abs(math.sin(gt*3+j)))*k
                d.ellipse([ex-r,ey-r,ex+r,ey+r],fill=(255,214,110,200))
                d.ellipse([ex-r*0.45,ey-r*0.45,ex+r*0.45,ey+r*0.45],fill=(255,250,215))
        if p>0.55:
            gelap=Image.new("RGBA",(W,H),(8,6,16,int(86*(p-0.55)/0.45)))
            img.paste(gelap,(0,0),gelap)
            cahaya=Image.new("L",(W,H),0); cd=ImageDraw.Draw(cahaya)
            px,py=P(780,1300); cd.ellipse([px-330*k,py-330*k,px+330*k,py+330*k],fill=120)
            cahaya=cahaya.filter(ImageFilter.GaussianBlur(90))
            img.paste(Image.new("RGB",(W,H),(255,214,150)),(0,0),cahaya.point(lambda v:int(v*0.32)))
        label(img,"BERMINGGU-MINGGU SENDIRIAN",p,0.50,sz=40)
    elif i==4:  # telur->larva->kepompong->pekerja pertama, semua di ruang ratu saja
        dunia=kota_urutan(ruang={"ratu":0.70},shaft=1.0,shaft_y=1180,
                          pintu_tutup=1.0,gundukan=1.0)
        img,k,P=kamera_ikut(dunia,t,[(0,800,1280,880),(2.76,650,1360,660),
            (4.34,560,1370,620),(6.96,620,1340,650),(9.7,640,1360,700),
            (12.0,720,1330,780),(13.57,740,1320,760)])
        d=ImageDraw.Draw(img,"RGBA")
        px,py=P(760,1387); semut_putar(img,px,py,1.28*k,0,arah=1,langkah=gt*1.7,ratu=True)
        if 1.4<t<4.6:  # telur keluar dari bawah perut ratu, diletakkan di ruangnya
            fase=((t-1.4)%1.05)/1.05
            ex,ey=P(lerp(610,520,ease(fase)),lerp(1360,1380,fase)-math.sin(fase*3.14)*22)
            telur(d,ex,ey,(13+20*ease(fase))*k)
        # tumpukan telur hanya di ruang ratu (belum ada ruangan lain untuk dipindah)
        tumpukan_telur(d,P,k,520,1387,ramp(t,2.76,4.6),
                       larva_jml=5 if t>4.34 else 0,gt=gt)
        if t>6.96:  # kepompong di ruang ratu juga
            for j in range(4):
                cx,cy=P(600+j*72,1346); kepompong(d,cx,cy,0.9*k,gt+j*2)
        if t>9.7:  # pekerja pertama keluar kepompong di ruang ratu, jalan ke ratu
            wp=ramp(t,9.7,12.3)
            for sgn in (-1,1):
                cx,cy=P(660+sgn*wp*80,1372-wp*14)
                d.pieslice([cx-58*k,cy-28*k,cx+58*k,cy+28*k],start=90 if sgn<0 else 270,
                           end=270 if sgn<0 else 90,fill=(196,150,96),outline=(150,108,62),width=3)
            jalan_rute(img,P,k,[(660,1387),(760,1387)],wp,gt,skala=lerp(0.34,0.6,ramp(wp,0,0.7)))
            if wp>0.8:
                hx,hy=P(760,1170+math.sin(gt*4)*7)
                d.ellipse([hx-17*k,hy-15*k,hx,hy+4*k],fill=(232,92,104))
                d.ellipse([hx,hy-15*k,hx+17*k,hy+4*k],fill=(232,92,104))
                d.polygon([(hx-15*k,hy),(hx+15*k,hy),(hx,hy+24*k)],fill=(232,92,104))
        if t>11.8:  # saudara-saudaranya menyusul menetas di ruang ratu
            for j in range(3):
                wx=620+j*90+math.sin(gt*1.3+j*2.1)*46
                px,py=P(wx,1387)
                semut_putar(img,px,py,0.5*k,0,arah=1 if math.cos(gt*1.3+j*2.1)>=0 else -1,langkah=gt*9+j)
        lab="TELUR" if t<4.34 else "LARVA" if t<6.96 else "KEPOMPONG" if t<9.7 else "PEKERJA PERTAMA"
        label(img,lab,p,0.04,sz=50)
    elif i==5:  # pekerja: buka pintu, makanan ke ruang ratu, rawat telur, gali ruang baru, pindah telur
        buka=ramp(t,0,1.94)
        tun_rawat=ramp(t,4.86,5.55)
        ruang_rawat=0.75*ramp(t,5.45,6.3)
        isi_rawat=0.85*ramp(t,8.6,10.9)
        dunia=kota_urutan(ruang={"ratu":0.70,"rawat":ruang_rawat},
                          lorong={("ratu","rawat"):tun_rawat},
                          isi={"rawat":isi_rawat},
                          shaft=1.0,shaft_y=1180,pintu_tutup=1.0-buka,gundukan=1.0)
        img,k,P=kamera_ikut(dunia,t,[(0,800,760,780),(1.94,800,470,760),
            (2.7,760,420,820),(3.48,850,1050,900),(4.2,640,1330,720),
            (4.86,620,1400,800),(5.6,470,1530,860),(6.3,470,1530,860),(6.95,800,520,720),
            (7.7,720,1340,780),(9.6,520,1520,920),(11.01,620,1450,1080)])
        d=ImageDraw.Draw(img,"RGBA")
        # ratu tetap di ruangnya; telur hanya di ruang ratu sampai dipindahkan nanti
        px,py=P(760,1387); semut_putar(img,px,py,1.28*k,0,arah=1,langkah=gt*1.8,ratu=True)
        tumpukan_telur(d,P,k,520,1387,1.0,larva_jml=3,gt=gt)
        # makanan: belum ada sebelum dibawa masuk dan diletakkan di ruang ratu
        makanan_ratu=0.55*ramp(t,3.35,3.6)+0.45*ramp(t,3.9,4.15)
        if makanan_ratu>0.03: tumpukan_makanan(d,P,k,1020,1387,makanan_ratu)
        # pekerja latar hanya di ruang yang sudah ada (ruang ratu / permukaan)
        for j in range(2):
            wx=640+j*190+math.sin(gt*0.9+j*2.4)*70
            px,py=P(wx,1387)
            semut_putar(img,px,py,0.54*k,0,arah=1 if math.cos(gt*0.9+j*2.4)>=0 else -1,langkah=gt*9+j*3)
        if t<2.1:  # pekerja menggali naik membuka sumbat pintu sendiri
            penggali(img,P,k,745,lerp(820,470,buka),gt,arah=1,sudut=-62,skala=0.6)
            penggali(img,P,k,858,lerp(910,570,buka),gt+1.3,arah=-1,sudut=-62,skala=0.56)
        if t>1.94:  # pencari makanan di permukaan
            for j in range(2):
                wx=420+j*560+math.sin(gt*0.8+j*3.0)*130
                px,py=P(wx,352)
                semut_putar(img,px,py,0.56*k,0,arah=1 if math.cos(gt*0.8+j*3.0)>=0 else -1,langkah=gt*10+j)
            # pembawa biji: ambil di permukaan -> turun lorong -> letakkan di ruang ratu
            jalan_rute(img,P,k,[(1040,352),(820,352),(800,760),(800,1240),(900,1387),(1020,1387)],
                       ramp(t,1.94,3.48),gt,skala=0.62,biji=2.25<t<3.42)
            jalan_rute(img,P,k,[(560,352),(800,352),(800,900),(860,1387),(990,1387)],
                       ramp(t,2.4,4.05),gt+2.0,skala=0.58,bawa=2.7<t<4.0)
        if 3.48<t<4.86:  # merawat telur di ruang ratu (belum dipindah ke mana-mana)
            jalan_rute(img,P,k,[(640,1387),(520,1387)],ramp(t,3.48,4.5),gt,skala=0.58,telur_bawa=True)
            for j,(wx,ar) in enumerate([(450,1),(610,-1)]):
                px,py=P(wx+math.sin(gt*2.4+j)*16,1387)
                semut_putar(img,px,py,0.56*k,0,arah=ar,langkah=gt*6+j)
        if 4.86<t<6.45:  # menggali terowongan lalu ruang rawat: belum ada sebelum digali ini
            if tun_rawat<1.0:
                pts=_kurva_pts((800,1280),(515,1430),(350,1580))
                fx,fy,sd,ar=titik_rute(pts,tun_rawat)
                penggali(img,P,k,fx,fy+52,gt,arah=-1,sudut=sd,skala=0.62)
                bx,by,_,_=titik_rute(pts,max(0.0,tun_rawat-0.22))
                penggali(img,P,k,bx,by+52,gt+1.1,arah=-1,sudut=sd,skala=0.58)
            else:
                penggali(img,P,k,520,1660,gt,arah=-1,sudut=8,skala=0.62)
                penggali(img,P,k,210,1660,gt+1.2,arah=1,sudut=-6,skala=0.58)
                penggali(img,P,k,370,1490,gt+2.2,arah=-1,sudut=34,skala=0.56)
            jalan_rute(img,P,k,[(500,1560),(700,1400),(800,1100),(800,520)],
                       ramp(t,5.2,6.45),gt,skala=0.54)  # pembawa tanah galian keluar
            label(img,"DIGALI SENDIRI",0.9,0.0,sz=46)
        if 6.3<t<7.9:  # penjaga pintu; tanah galian tetap dibawa keluar melewatinya
            px,py=P(800,352); semut_putar(img,px,py,0.6*k,-16,arah=1,langkah=gt*3)
            jalan_rute(img,P,k,[(800,900),(800,352),(610,352)],ramp(t,6.3,7.7),gt,skala=0.54)
            jalan_rute(img,P,k,[(1010,352),(820,352),(800,760)],ramp(t,6.6,7.9),gt+1.0,skala=0.56,bawa=True)
        if t>7.7:  # ratu terus bertelur; pekerja memindahkan telur ke ruang rawat yang sudah digali
            fase=(t%0.95)/0.95
            ex,ey=P(lerp(610,520,ease(fase)),lerp(1360,1380,fase)-math.sin(fase*3.14)*22)
            telur(d,ex,ey,(13+20*ease(fase))*k)
            rute_pindah=[(520,1387),(470,1500),(380,1675)]
            jalan_rute(img,P,k,rute_pindah,ramp(t,7.9,9.5),gt,skala=0.6,
                       telur_bawa=ramp(t,7.9,9.5)<0.97)
            jalan_rute(img,P,k,rute_pindah,ramp(t,9.2,10.8),gt+1.6,skala=0.58,
                       telur_bawa=ramp(t,9.2,10.8)<0.97)
            if t>9.5:
                px,py=P(450,1675); semut_putar(img,px,py,0.56*k,0,arah=-1,langkah=gt*6)
            if 8.6<t<10.95: label(img,"TELUR DIPINDAH PEKERJA",0.9,0.0,sz=40)
    else:  # ending: ruangan lain digali satu per satu, isi dipindahkan pekerja, jadi kota
        def skala_ruang(nama):
            if nama=="ratu": return lerp(0.70,1.0,ramp(t,4.4,6.4))
            if nama=="rawat": return lerp(0.75,1.0,ramp(t,4.4,6.4))
            if nama=="makanan": return max(0.80*ramp(t,3.05,3.9),ramp(t,4.4,6.4))
            if nama=="gudang": return ramp(t,5.0,5.7)
            if nama=="jamur": return ramp(t,5.6,6.3)
            if nama=="pintu": return ramp(t,5.3,6.1)
            if nama=="jaga": return ramp(t,5.8,6.6)
            if nama=="telur": return ramp(t,5.9,6.6)
            if nama=="larva": return ramp(t,6.0,6.7)
            return 0.0
        ruang={r[0]:skala_ruang(r[0]) for r in RUANG}
        lorong={("ratu","rawat"):1.0,("pintu","ratu"):1.0,
                ("ratu","makanan"):ramp(t,2.3,3.1),
                ("rawat","gudang"):ramp(t,4.4,5.0),
                ("makanan","jamur"):ramp(t,5.0,5.6),
                ("gudang","jamur"):ramp(t,5.7,6.3),
                ("pintu","jaga"):ramp(t,5.5,6.0),
                ("jaga","telur"):ramp(t,6.0,6.5),
                ("pintu","telur"):ramp(t,5.6,6.1),
                ("telur","ratu"):ramp(t,5.2,5.9),
                ("larva","ratu"):ramp(t,5.3,6.0),
                ("pintu","larva"):ramp(t,6.0,6.5),
                ("larva","makanan"):ramp(t,6.2,6.7),
                ("ratu","gudang"):ramp(t,6.0,6.6)}
        isi={"rawat":lerp(0.85,1.0,ramp(t,0,2.3)),
             "makanan":ramp(t,3.95,4.9),"gudang":ramp(t,5.65,6.4),
             "jamur":ramp(t,6.25,7.0),"telur":ramp(t,6.55,7.25),
             "larva":ramp(t,6.55,7.25),"jaga":ramp(t,6.45,7.1),
             "pintu":ramp(t,6.45,7.1),"ratu":0.85*ramp(t,4.9,6.9)}
        dunia=kota_urutan(ruang=ruang,lorong=lorong,isi=isi,shaft=1.0,shaft_y=602,gundukan=1.0)
        img,k,P=kamera_ikut(dunia,t,[(0,720,1330,700),(2.3,900,1400,820),
            (3.6,1120,1500,820),(4.6,800,1250,1450),(6.8,800,1180,1520),
            (8.0,800,1220,980),(10.8,850,1240,620),(12.53,858,1226,535)])
        d=ImageDraw.Draw(img,"RGBA")
        if 4.6<t<8.2:  # dinding transparan memperlihatkan jaringan yang sudah digali
            lap=Image.new("RGBA",(W,H),(255,238,205,int(52*math.sin(clamp((t-4.6)/3.6)*3.14))))
            img.paste(lap,(0,0),lap); d=ImageDraw.Draw(img,"RGBA")
            for r in RUANG:
                if ruang[r[0]]<=0.02: continue
                cx,cy=P(r[1],r[2])
                d.ellipse([cx-r[3]*ruang[r[0]]*k,cy-r[4]*ruang[r[0]]*k,
                           cx+r[3]*ruang[r[0]]*k,cy+r[4]*ruang[r[0]]*k],fill=(255,236,190,30))
        lantai_ratu=1280+245*ruang["ratu"]*0.62
        # telur + makanan di ruang ratu sampai dipindahkan pekerja
        sisa_telur=1.0-ramp(t,6.8,7.4)
        if sisa_telur>0.03:
            tumpukan_telur(d,P,k,520,lantai_ratu,sisa_telur,larva_jml=2 if t<6.8 else 0,gt=gt)
        sisa_makanan=1.0-ramp(t,3.95,4.9)
        if sisa_makanan>0.03: tumpukan_makanan(d,P,k,1020,lantai_ratu,sisa_makanan)
        if t<2.3:  # ratu bertelur, telur terus dipindah ke ruang rawat
            fase=(t%0.95)/0.95
            ex,ey=P(lerp(610,520,ease(fase)),lerp(lantai_ratu-27,lantai_ratu-7,fase)-math.sin(fase*3.14)*22)
            telur(d,ex,ey,(13+20*ease(fase))*k)
            jalan_rute(img,P,k,[(520,lantai_ratu),(470,1500),(380,1675)],
                       ramp(t,0.2,1.8),gt,skala=0.6,telur_bawa=ramp(t,0.2,1.8)<0.97)
            jalan_rute(img,P,k,[(520,lantai_ratu),(470,1500),(380,1675)],
                       ramp(t,1.3,2.9),gt+1.6,skala=0.58,telur_bawa=ramp(t,1.3,2.9)<0.97)
        if 2.3<t<4.0:  # pekerja menggali terowongan + ruang makanan sendiri
            if lorong[("ratu","makanan")]<1.0:
                pts=_kurva_pts((800,1280),(1085,1420),(1250,1560))
                fx,fy,sd,ar=titik_rute(pts,lorong[("ratu","makanan")])
                penggali(img,P,k,fx,fy+52,gt,arah=1,sudut=sd,skala=0.62)
            else:
                penggali(img,P,k,1470,1650,gt,arah=1,sudut=6,skala=0.62)
                penggali(img,P,k,1040,1650,gt+1.2,arah=-1,sudut=-6,skala=0.58)
            label(img,"RUANG MAKANAN DIGALI",0.9,0.0,sz=42)
        if 3.9<t<5.1:  # makanan dipindahkan pekerja dari ruang ratu ke ruang makanan
            jalan_rute(img,P,k,[(1020,lantai_ratu),(940,1520),(1140,1662)],
                       ramp(t,3.95,4.7),gt,skala=0.62,biji=ramp(t,3.95,4.7)<0.97)
            jalan_rute(img,P,k,[(1020,lantai_ratu),(940,1520),(1200,1662)],
                       ramp(t,4.3,5.05),gt+1.4,skala=0.58,bawa=ramp(t,4.3,5.05)<0.97)
            label(img,"MAKANAN DIPINDAH PEKERJA",0.9,0.0,sz=40)
        if 4.4<t<6.9:  # montage: tiap ruangan/terowongan digali tim pekerja, bukan muncul sendiri
            for (a,b),prog in lorong.items():
                if 0.02<prog<0.98:
                    A,B=RDICT[a],RDICT[b]
                    mx,my=(A[1]+B[1])/2+(60 if A[1]<B[1] else -60),(A[2]+B[2])/2
                    pts=_kurva_pts((A[1],A[2]),(mx,my),(B[1],B[2]))
                    fx,fy,sd,ar=titik_rute(pts,prog)
                    penggali(img,P,k,fx,fy+46,gt,arah=ar,sudut=sd,skala=0.54)
            for r in RUANG:
                s=ruang[r[0]]
                if 0.05<s<0.98:
                    lantai=r[2]+r[4]*s*0.62
                    penggali(img,P,k,r[1]-r[3]*s*0.72,lantai,gt+r[1]%7,arah=-1,sudut=4,skala=0.54)
                    penggali(img,P,k,r[1]+r[3]*s*0.72,lantai,gt+r[2]%5,arah=1,sudut=-4,skala=0.52)
            # isi dipindahkan pekerja sesudah ruangannya digali
            jalan_rute(img,P,k,rute_ruang("rawat","gudang"),ramp(t,5.65,6.4),gt,skala=0.56,
                       biji=ramp(t,5.65,6.4)<0.97)
            jalan_rute(img,P,k,rute_ruang("makanan","jamur"),ramp(t,6.0,6.7),gt+1.0,skala=0.56,
                       bawa=ramp(t,6.0,6.7)<0.97)
            jalan_rute(img,P,k,rute_ruang("makanan","ratu"),ramp(t,5.2,6.2),gt+2.0,skala=0.56,
                       bawa=ramp(t,5.2,6.2)<0.97)
        if 6.4<t<7.35:  # telur/larva/makanan penjaga dipindah ke ruangan barunya
            jalan_rute(img,P,k,[(520,lantai_ratu),(470,1150),(380,1048)],
                       ramp(t,6.5,7.2),gt,skala=0.56,telur_bawa=ramp(t,6.5,7.2)<0.97)
            jalan_rute(img,P,k,[(600,lantai_ratu),(900,1150),(1180,1048)],
                       ramp(t,6.5,7.2),gt+1.3,skala=0.56,larva_bawa=ramp(t,6.5,7.2)<0.97)
            jalan_rute(img,P,k,rute_ruang("pintu","jaga"),ramp(t,6.45,7.1),gt+2.1,skala=0.54,
                       biji=ramp(t,6.45,7.1)<0.97)
        if t>=6.8:  # kota utuh hasil galian mereka: pekerja leluasa semua ruang
            pekerja_kota(img,P,k,gt,1.0)
        qx=lerp(760,800,ramp(t,6.8,8.0))
        px,py=P(qx,lantai_ratu); semut_putar(img,px,py,1.28*k,0,arah=1,langkah=gt*2.1,ratu=True)
        if 5.2<t<8.0: label(img,"KOTA BAWAH TANAH",0.9,0.0)
        else: label(img,"DIMULAI DARI SEEKOR RATU",p,0.68,sz=42)
    overlay_info(img,bagian,t)
    return img

# ---- label info kapsul + HUD (diambil dari style baru, bentuk sama screenshot Bos) ----
def hud_bar(d,x,y,w,label_,value,frac,warna=(74,222,128)):
    h=54
    d.rounded_rectangle([x+3,y+4,x+w+3,y+h+4],radius=12,fill=(0,0,0,140))
    d.rounded_rectangle([x,y,x+w,y+h],radius=12,fill=(10,16,34,232),outline=(120,170,230,160),width=2)
    f1=R.font(21); f2=R.font(24)
    d.text((x+16,y+7),label_,font=f1,fill=(226,238,255))
    bb=d.textbbox((0,0),value,font=f2)
    d.text((x+w-16-(bb[2]-bb[0]),y+5),value,font=f2,fill=(255,214,120))
    bx,by,bw,bh=x+16,y+36,w-32,10
    d.rounded_rectangle([bx,by,bx+bw,by+bh],radius=5,fill=(38,52,84))
    if frac>0.01:
        d.rounded_rectangle([bx,by,bx+max(12,bw*clamp(frac)),by+bh],radius=5,fill=warna)

def kapsul_label(d,cx,y,txt,sz=30,garis=(255,196,92)):
    f=R.font(sz); bb=d.textbbox((0,0),txt,font=f); tw=bb[2]-bb[0]
    pw,ph=tw+40,sz+26; x0,y0=cx-pw/2,y-ph/2
    d.rounded_rectangle([x0+3,y0+4,x0+pw+3,y0+ph+4],radius=int(ph/2),fill=(0,0,0,140))
    d.rounded_rectangle([x0,y0,x0+pw,y0+ph],radius=int(ph/2),fill=(16,14,20,235),outline=garis,width=3)
    d.text((cx-tw/2-bb[0],y-(bb[3]-bb[1])/2-bb[1]),txt,font=f,fill=(255,240,210))
    return (x0,y0,x0+pw,y0+ph)

def label_garis(d,cx,y,txt,tx,ty,sz=29):
    d.line([(cx,y+24),(tx,ty)],fill=(255,196,92,230),width=3)
    d.ellipse([tx-6,ty-6,tx+6,ty+6],fill=(255,214,120),outline=(120,80,20),width=2)
    kapsul_label(d,cx,y,txt,sz)

def _angka(n):
    return f"{int(round(n)):,}".replace(",",".")

def overlay_info(img,i,t):
    """Hanya label kapsul info + HUD atas. TIDAK ada subtitle/teks narasi."""
    d=ImageDraw.Draw(img,"RGBA")
    # HUD ukuran koloni
    if i==0:
        u=ramp(t,4.18,5.84); val="1" if u<=0 else ("1.500+" if u>=1 else _angka(1+1499*u*u)); frac=0.02+0.96*u
        hud_bar(d,44,56,400,"UKURAN KOLONI",val,frac)
        if t>=6.6: label_garis(d,500,210,"SENDIRIAN",430,700)
    elif i==1:
        hud_bar(d,44,56,400,"UKURAN KOLONI","1",0.02)
        if 2.56<=t<5.3: label_garis(d,470,220,"RATU MUDA",300,900)
        elif 7.29<=t<9.49: label_garis(d,470,220,"KAWIN DI UDARA",430,520)
        elif 9.49<=t<12.0: label_garis(d,250,250,"SIMPANAN SPERMA",405,655,28)
        elif t>=12.0: label_garis(d,460,220,"BERTAHUN-TAHUN",380,540)
    elif i==2:
        hud_bar(d,44,56,400,"UKURAN KOLONI","1",0.02)
        if 2.16<=t<4.34: label_garis(d,470,220,"SAYAP DILEPAS",330,430)
        elif 4.34<=t<8.2: label_garis(d,500,240,"MENGGALI SENDIRI",400,520,28)
        elif t>=8.2: label_garis(d,460,240,"RUANG PERTAMA",360,700)
    elif i==3:
        if t<4.77:
            hud_bar(d,44,56,400,"UKURAN KOLONI","1",0.02)
            if t>=0.57: label_garis(d,500,220,"PINTU DITUTUP",380,520)
        else:
            energi=lerp(1.0,0.28,ramp(t,4.77,9.4))
            hud_bar(d,44,56,430,"CADANGAN ENERGI",f"{int(round(energi*100))}%",energi,
                    warna=lcol((232,92,72),(120,200,92),energi))
            label_garis(d,470,220,"BERMINGGU-MINGGU",380,640,28)
    elif i==4:
        hud_bar(d,44,56,400,"UKURAN KOLONI","2" if t>=9.7 else "1",0.05 if t>=9.7 else 0.02)
        if 2.0<=t<4.34: label_garis(d,215,500,"TELUR",255,760)
        elif 4.34<=t<6.96: label_garis(d,520,300,"LARVA",330,760)
        elif 6.96<=t<9.7: label_garis(d,520,300,"KEPOMPONG",420,720)
        elif t>=9.7: label_garis(d,500,430,"PEKERJA PERTAMA",470,720,28)
    elif i==5:
        u=clamp(t/DUR[5]); n=2+310*u*u
        hud_bar(d,44,56,430,"UKURAN KOLONI",_angka(n),0.05+0.55*u)
        if 1.94<=t<3.48: label_garis(d,500,240,"MAKANAN",430,560)
        elif 3.48<=t<4.86: label_garis(d,470,300,"MERAWAT TELUR",330,760,28)
        elif 4.86<=t<6.3: label_garis(d,470,280,"MENGGALI TEROWONGAN",380,720,26)
        elif 6.3<=t<7.92: label_garis(d,500,240,"PENJAGA",380,560)
        elif t>=7.92: label_garis(d,470,300,"RATU BERTELUR",400,720,28)
    else:
        u=ramp(t,3.64,7.04); n=312+1188*u*u
        val="1.500+" if u>=1 else _angka(n)
        hud_bar(d,44,56,430,"UKURAN KOLONI",val,0.60+0.38*u)
        if 3.64<=t<8.0: label_garis(d,470,240,"KOTA BAWAH TANAH",380,700,28)
        elif t>=10.8: label_garis(d,500,220,"DIMULAI SENDIRIAN",330,1020,28)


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
        titik=[2.5,6.5,10.5,14.5,18,24,27,30,34,39,44,48,52,57,59.5,61.5,64.5,68.5,71.5,74,78]
        cols=5; rows=(len(titik)+cols-1)//cols
        sheet=Image.new("RGB",(W//2*cols,H//2*rows),(20,20,20))
        for idx,vt in enumerate(titik):
            f=frame_global(vt+VO_OFF).resize((W//2,H//2))
            sheet.paste(f,((idx%cols)*(W//2),(idx//cols)*(H//2)))
            dd=ImageDraw.Draw(sheet)
            dd.text(((idx%cols)*(W//2)+12,(idx//cols)*(H//2)+10),f"{vt}s",font=R.font(30),
                    fill=(255,255,0),stroke_width=3,stroke_fill=(0,0,0))
        sheet.save(os.path.join(_here,"sheet-ratu-v5-cek.jpg"),quality=88)
        print("sheet ok"); return
    if mode=="bagian":
        i=int(sys.argv[2])-1
        mulai=MULAI[i]+VO_OFF-(0.30 if i>0 else 0)
        akhir=MULAI[i]+DUR[i]+VO_OFF+(0.45 if i==6 else 0)
        if i==0: mulai=0.0
        out=os.path.join(_here,f"ratu-v5-bagian-{i+1}.mp4")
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
