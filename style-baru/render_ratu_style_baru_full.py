#!/usr/bin/env python3
"""Full style baru ratu membangun koloni v1. 7 bagian, render per bagian (arg N),
video bisu; VO+musik digabung lokal. Naskah/VO sama ratu v4. Aset kode v2."""
import math, random, subprocess, sys, os, json
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_style_baru_ratu_v2 as B
W,H,FPS=B.W,B.H,B.FPS
clamp,ease,lerp,lcol,font=B.clamp,B.ease,B.lerp,B.lcol,B.font
DUR=[7.891,13.931,10.011,10.011,13.571,11.011,12.531]
START=[0,7.891,21.822,31.833,41.844,55.415,66.426]
# waktu kata global (kata-vo-ratu.json diringkas: kata,mulai)
KATA=[("Bayangkan,",0.0),("seekor",1.34),("semut",1.74),("betina",2.04),("bisa",2.56),("membangun",2.94),("kerajaan",3.42),("berisi",4.18),("ribuan",4.64),("semut,",5.02),("padahal",5.84),("awalnya",6.48),("dia",6.94),("sendirian.",7.14),
("Semuanya",8.44),("dimulai",9.12),("ketika",9.74),("ratu",10.14),("muda",10.46),("terbang",10.98),("meninggalkan",11.6),("sarang",12.22),("lamanya.",12.54),("Di",13.74),("udara,",13.94),("dia",14.98),("kawin",15.18),("dengan",15.58),("semut",15.86),("jantan",16.18),("dan",16.96),("menyimpan",17.38),("spermanya",17.8),("untuk",18.6),("menghasilkan",19.2),("telur",19.82),("selama",20.36),("bertahun-tahun.",20.8),
("Setelah",22.16),("mendarat,",22.6),("dia",23.66),("melepaskan",23.98),("sayapnya,",24.62),("lalu",25.8),("menggali",26.16),("lubang",26.62),("kecil",26.98),("di",27.46),("dalam",27.64),("tanah.",27.88),("Di",28.78),("sanalah",29.1),("dia",29.66),("akan",30.06),("memulai",30.48),("kerajaannya.",30.96),
("Dia",32.14),("menutup",32.4),("pintu",32.8),("sarangnya",33.1),("dan",33.82),("tidak",34.28),("keluar",34.58),("lagi.",34.88),("Selama",36.26),("berminggu-minggu,",36.6),("dia",37.88),("bertahan",38.1),("hidup",38.58),("menggunakan",39.0),("cadangan",39.66),("energi",40.16),("dari",40.76),("tubuhnya",41.08),("sendiri.",41.52),
("Di",42.24),("dalam",42.44),("sarang,",42.76),("dia",43.66),("mulai",44.14),("bertelur.",44.6),("Telur",46.18),("berubah",46.74),("menjadi",47.36),("larva,",47.74),("lalu",48.8),("kepompong,",49.22),("hingga",50.58),("akhirnya",51.0),("lahirlah",51.9),("pekerja",52.48),("pertama",52.9),("yang",53.42),("siap",53.96),("membantu",54.3),("sang",54.54),("ratu.",54.9),
("Para",55.32),("pekerja",55.94),("mulai",56.78),("mencari",57.26),("makanan,",57.66),("merawat",58.8),("telur,",59.12),("menggali",60.18),("terowongan,",60.6),("dan",61.62),("menjaga",61.8),("sarang.",62.22),("Sementara",63.24),("ratunya",63.92),("terus",64.54),("menghasilkan",65.16),("telur.",65.82),
("Waktu",66.78),("berlalu",67.14),("dan",67.84),("ruangan",68.3),("kecil",68.68),("itu",69.04),("berubah",69.58),("menjadi",70.1),("kota",70.4),("bawah",70.8),("tanah",71.18),("yang",71.7),("dihuni",71.98),("ribuan",72.42),("semut.",72.8),("Semua",74.26),("kerajaan",74.48),("besar",74.94),("itu",75.16),("ternyata",75.82),("dimulai",76.42),("dari",76.96),("seekor",77.26),("ratu",77.66),("yang",78.0),("sendirian.",78.28)]
def wt(word,part):
    """waktu lokal kata pertama cocok di bagian itu"""
    for w,t in KATA:
        if w.lower().strip('.,')==word and START[part-1]-0.1<=t<START[part-1]+DUR[part-1]+0.1:
            return t-START[part-1]
    return 0.0

# latar tanah strip bawah (gy=985) dari latar v2 digeser: pakai v2 lalu tutup tanah lama
def buat_latar2():
    img=B.LATAR.copy(); d=ImageDraw.Draw(img,"RGBA"); rnd=random.Random(4)
    # samarkan tanah lama (800-985) jadi bokeh gelap
    for y in range(790,990):
        d.line([(0,y),(W,y)],fill=lcol((44,36,22),(30,24,15),(y-790)/200))
    bok=Image.new("RGBA",(W,H),(0,0,0,0)); bd=ImageDraw.Draw(bok,"RGBA")
    for _ in range(26):
        x,y=rnd.uniform(0,W),rnd.uniform(760,985); r=rnd.uniform(16,64)
        bd.ellipse([x-r,y-r,x+r,y+r],fill=rnd.choice([(255,226,160),(214,232,170)])+(rnd.randint(14,40),))
    img.paste(Image.alpha_composite(img.convert("RGBA"),bok.filter(ImageFilter.GaussianBlur(12))).convert("RGB"),(0,0))
    d=ImageDraw.Draw(img,"RGBA"); gy=985
    for y in range(gy,H): d.line([(0,y),(W,y)],fill=lcol((92,64,38),(42,28,17),(y-gy)/(H-gy)))
    d.line([(0,gy),(W,gy)],fill=(255,220,170,120),width=2)
    for _ in range(700):
        x,y=rnd.uniform(-40,W),rnd.uniform(gy+3,H); ln=rnd.uniform(26,110)
        d.line([(x,y),(x+ln,y+ln*rnd.uniform(-0.14,0.14))],fill=rnd.choice([(168,124,74),(120,84,48),(196,154,96)])+(rnd.randint(70,170),),width=rnd.randint(1,3))
    return img
LATAR=buat_latar2(); B.LATAR=LATAR

def subtitle(d,gt):
    # frasa 2-3 kata dari KATA
    fr=[]; cur=[]; st=None
    for w,t in KATA:
        if st is None: st=t
        cur.append(w)
        if len(cur)>=3 or w.endswith(('.',',')):
            fr.append((st,t+0.55," ".join(cur))); cur=[]; st=None
    if cur: fr.append((st,99," ".join(cur)))
    for a,b,txt in fr:
        if a<=gt<b:
            f=font(34); bb=d.textbbox((0,0),txt,font=f); w=bb[2]-bb[0]
            d.text(((W-w)/2-bb[0],H-92),txt,font=f,fill=(255,255,255),stroke_width=5,stroke_fill=(10,8,6))
            return

def ant_layer(cx,cy,skala,t,**kw):
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay,"RGBA")
    arah=kw.pop('arah',1)
    B.gambar_semut(ld,cx,cy,skala,arah=arah,langkah=kw.pop('langkah',t*3.0),**kw)
    return lay
def paste(img,lay):
    return Image.alpha_composite(img.convert("RGBA"),lay).convert("RGB")
def sayap_terbang(d,cx,cy,s,t,arah=1):
    flap=math.sin(t*38)*26
    for off,al in [(0,95),(26,60)]:
        pts=[(cx,cy-70*s),(cx-arah*(150+off)*s,cy-(190+off)*s-flap),(cx-arah*(235+off)*s,cy-(120+off)*s-flap*0.6),(cx-arah*60*s,cy-46*s)]
        d.polygon(pts,fill=(232,244,250,al),outline=(248,252,255,150))
        for f in (0.35,0.65):
            d.line([(cx,cy-64*s),(cx-arah*(90+130*f)*s,cy-(120+60*f)*s-flap*0.8)],fill=(248,252,255,110),width=2)
def label_garis(d,cx,y,txt,tx,ty,sz=29):
    B.kapsul_label(d,cx,y,txt,sz)
    d.line([(cx,y+30),(tx,ty)],fill=(255,196,92),width=3)
    d.ellipse([tx-6,ty-6,tx+6,ty+6],fill=(255,214,130))
def tanah_blok(d,y0=430):
    rnd=random.Random(8)
    for y in range(y0,H): d.line([(0,y),(W,y)],fill=lcol((96,66,40),(46,30,18),(y-y0)/(H-y0)))
    d.line([(0,y0),(W,y0)],fill=(255,220,170,130),width=3)
    for _ in range(500):
        x,y=rnd.uniform(0,W),rnd.uniform(y0+4,H); r=rnd.uniform(1,4)
        d.ellipse([x-r,y-r,x+r,y+r],fill=rnd.choice([(170,130,86),(110,76,46),(210,170,116),(70,46,28)])+(120,))
    for _ in range(46):  # akar
        x=rnd.uniform(0,W); d.line([(x,y0),(x+rnd.uniform(-40,40),y0+rnd.uniform(60,190))],fill=(70,48,28,150),width=3)
def ruang(d,cx,cy,rx,ry,glow=1.0):
    for i in range(7,0,-1):
        f=i/7; d.ellipse([cx-rx*f,cy-ry*f,cx+rx*f,cy+ry*f],fill=(255,186,92,int(38*(1-f)*glow+10)))
    d.ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=(128,84,40),outline=(255,214,140),width=4)
    d.ellipse([cx-rx*0.8,cy+ry*0.15,cx+rx*0.8,cy+ry*0.92],fill=(255,198,108,110))
def telur(d,x,y,s=1.0):
    d.ellipse([x-17*s,y-24*s,x+17*s,y+24*s],fill=(252,246,228),outline=(214,196,160),width=2)
    d.ellipse([x-9*s,y-18*s,x+3*s,y-4*s],fill=(255,255,255,200))
def partikel_tanah(d,x,y,t,n=16,seed=1):
    rnd=random.Random(seed)
    for i in range(n):
        ph=((t*1.4+rnd.random())%1.0); ang=rnd.uniform(-2.4,-0.7); v=rnd.uniform(90,210)
        px=x+math.cos(ang)*v*ph; py=y+math.sin(ang)*v*ph+260*ph*ph
        r=rnd.uniform(3,8)*(1-ph*0.5)
        d.ellipse([px-r,py-r,px+r,py+r],fill=rnd.choice([(150,108,64),(110,76,44),(190,148,96)]))

# ---------- bagian 1 hook ----------
def b1(t):
    B.T.update(kerajaan=wt('kerajaan',1),ribuan=wt('ribuan',1),padahal=wt('padahal',1),sendirian=wt('sendirian',1))
    if B.T['kerajaan']<=t<B.T['padahal']:
        img=B.adegan_blueprint(t); d=ImageDraw.Draw(img,"RGBA"); subtitle(d,t); return img
    img=LATAR.copy()
    if t<B.T['kerajaan']:
        p=ease(clamp(t/B.T['kerajaan'])); skala=lerp(2.35,2.55,p); cx=lerp(340,356,p)
        img=paste(img,ant_layer(cx,992,skala,t,ratu=True))
        d=ImageDraw.Draw(img,"RGBA"); B.hud_bar(d,44,56,400,"UKURAN KOLONI","1",0.02)
    else:
        p=ease(clamp((t-B.T['padahal'])/0.4)); skala=lerp(2.55,2.9,p); cx=lerp(356,392,p)
        img=paste(img,ant_layer(cx,lerp(992,1030,p),skala,t,langkah=t*1.5,ratu=True))
        d=ImageDraw.Draw(img,"RGBA"); B.hud_bar(d,44,56,400,"UKURAN KOLONI","1.500+",0.98)
        if t>=B.T['sendirian']: label_garis(d,540,200,"SENDIRIAN",560,560)
    subtitle(d,t); return img

# ---------- bagian 2 terbang kawin ----------
def b2(t):
    kawin=wt('kawin',2); simpan=wt('menyimpan',2); tahun=wt('bertahun-tahun',2)
    if t>=simpan:  # blueprint sperma
        img=B.BLUE.copy(); d=ImageDraw.Draw(img,"RGBA")
        p=ease(clamp((t-simpan)/0.5)); garis=(205,232,255,235); ox,oy=70,470
        d.ellipse([ox,oy,ox+300,oy+210],outline=garis,width=6)
        d.ellipse([ox+300,oy+45,ox+470,oy+165],outline=garis,width=6)
        d.ellipse([ox+470,oy+20,ox+640,oy+190],outline=garis,width=6)
        d.ellipse([ox+540,oy+60,ox+580,oy+105],fill=garis)
        d.line([(ox+600,oy+30),(ox+650,oy-60),(ox+700,oy-30)],fill=garis,width=5,joint="curve")
        for i,hx in enumerate([330,385,440]):
            d.line([(ox+hx,oy+150),(ox+hx-40+i*40,oy+270),(ox+hx-80+i*80,oy+400)],fill=garis,width=5,joint="curve")
        # kantong sperma menyala di perut
        r=34+16*p+math.sin(t*4)*4
        for i in range(6,0,-1):
            rr=r*i/6; d.ellipse([ox+150-rr,oy+105-rr,ox+150+rr,oy+105+rr],fill=(255,205,84,int(60+120*p*(1-i/7))))
        d.ellipse([ox+150-r*0.55,oy+105-r*0.55,ox+150+r*0.55,oy+105+r*0.55],fill=(255,224,130))
        label_garis(d,250,300,"SIMPANAN SPERMA",ox+150,oy+80,28)
        frac=clamp((t-tahun+2.5)/2.5) if t>tahun-2.5 else 0.05
        B.hud_bar(d,44,64,470,"UNTUK TELUR","BERTAHUN-TAHUN" if t>=tahun else "...",frac,(255,196,92))
        subtitle(d,START[1]+t); return img
    img=LATAR.copy(); d=ImageDraw.Draw(img,"RGBA")
    # sarang lama keemasan menjauh kiri bawah
    p=ease(clamp(t/max(kawin,1)))
    sx,sy=lerp(180,60,p),lerp(880,1010,p); ss=lerp(1.0,0.45,p)
    ruang(d,sx,sy,150*ss,86*ss); ruang(d,sx+120*ss,sy+70*ss,100*ss,58*ss)
    if t>=wt('sarang',2): label_garis(d,190,690,"SARANG LAMA",sx,sy-60*ss,26)
    # ratu terbang besar tengah, kamera mengikuti (latar geser: bokeh titik bergerak)
    rnd=random.Random(2)
    for i in range(40):
        x=(rnd.uniform(0,W)-t*130)%W; y=rnd.uniform(80,900)
        d.ellipse([x-3,y-3,x+3,y+3],fill=(255,236,190,110))
    cx=350+math.sin(t*1.3)*26; cy=640+math.sin(t*2.6)*34
    img=paste(img,ant_layer(cx,cy,2.15,t,langkah=t*2.0,ratu=True))
    d=ImageDraw.Draw(img,"RGBA"); sayap_terbang(d,cx-30,cy-120,1.15,t)
    if t>=kawin-1.6:  # jantan mendekat dari kanan atas, bertemu pas kawin
        q=ease(clamp((t-(kawin-1.6))/1.6))
        jx=lerp(760,cx+300,q); jy=lerp(300,cy-90,q)
        img=paste(img,ant_layer(jx,jy,1.35,t,arah=-1,langkah=t*2.4))
        d=ImageDraw.Draw(img,"RGBA"); sayap_terbang(d,jx+20,jy-70,0.8,t,arah=-1)
        if t>=kawin:
            for i in range(10):
                a=i/10*2*math.pi+t*2; x=cx+170+math.cos(a)*70; y=cy-190+math.sin(a)*44
                d.ellipse([x-5,y-5,x+5,y+5],fill=(255,214,130,220))
            label_garis(d,500,250,"KAWIN DI UDARA",cx+170,cy-200,27)
    B.hud_bar(d,44,56,400,"UKURAN KOLONI","1",0.02)
    subtitle(d,START[1]+t); return img

# ---------- bagian 3 mendarat menggali ----------
def b3(t):
    lepas=wt('melepaskan',3); gali=wt('menggali',3); keraja=wt('kerajaannya',3)
    img=LATAR.copy(); d=ImageDraw.Draw(img,"RGBA"); tanah_blok(d,560)
    p_gali=ease(clamp((t-gali)/max(keraja-gali,0.1))) if t>gali else 0.0
    # gundukan tumbuh + koridor + ruang pertama terbentuk bertahap
    if p_gali>0:
        mw=60+170*p_gali; mh=16+64*p_gali
        d.polygon([(430-mw,560),(430,560-mh),(430+mw,560)],fill=(120,84,48))
        d.polygon([(430-mw*0.6,560),(430,560-mh*0.8),(430+mw*0.6,560)],fill=(150,108,64))
        # koridor gelap menurun
        ked=560+330*p_gali
        d.line([(430,560),(400,700),(360,ked)],fill=(52,34,20),width=int(54*p_gali)+8,joint="curve")
        d.line([(430,560),(400,700),(360,ked)],fill=(30,19,11),width=int(34*p_gali)+4,joint="curve")
        if p_gali>0.55:
            q=ease(clamp((p_gali-0.55)/0.45)); ruang(d,360,950,230*q,120*q)
    # ratu: mendarat lalu kepala menunduk menggali di mulut lubang
    if t<lepas:
        q=ease(clamp(t/lepas)); cx=lerp(240,360,q); cy=lerp(620,600,q)  # kaki di permukaan tanah 560+40
        img=paste(img,ant_layer(cx,600,2.2,t,langkah=t*2,ratu=True))
        d=ImageDraw.Draw(img,"RGBA"); sayap_terbang(d,cx-30,480,1.1,t)
    else:
        # sayap lepas jatuh satu-satu
        img=paste(img,ant_layer(360,600,2.2,t,langkah=t*(4 if t>gali else 1.5),ratu=(t<lepas+1.2)))
        d=ImageDraw.Draw(img,"RGBA")
        for i in range(2):
            st=lepas+0.3+i*0.9; q=clamp((t-st)/1.1)
            if 0<q<1 or t>=st:
                x=300+i*130+math.sin(t*3+i)*22*q; y=lerp(430,548,ease(q))
                d.polygon([(x,y),(x+120,y-26),(x+150,y+8),(x+30,y+22)],fill=(232,244,250,int(120*(1-q*0.4))),outline=(248,252,255,140))
        if t>gali: partikel_tanah(d,540,540,t,18,3)
    if t>=gali: label_garis(d,520,300,"MENGGALI SENDIRI",520,520,27)
    if p_gali>0.8: label_garis(d,360,760,"RUANG PERTAMA",360,900,28)
    subtitle(d,START[2]+t); return img

# ---------- bagian 4 menutup pintu ----------
def b4(t):
    tutup=wt('menutup',4); minggu=wt('berminggu-minggu',4); energi=wt('cadangan',4)
    img=LATAR.copy(); d=ImageDraw.Draw(img,"RGBA"); tanah_blok(d,300)
    ruang(d,360,760,300,215)
    # koridor ke permukaan, tertutup tanah dari dalam pas menutup
    d.line([(360,300),(360,560)],fill=(30,19,11),width=58)
    q=ease(clamp((t-tutup)/1.6)) if t>tutup else 0.0
    if q>0:
        isi=560-260*q
        d.line([(360,isi),(360,560)],fill=(120,84,48),width=58)
        partikel_tanah(d,360,560,t,10,4) if q<1 else None
    lelah=ease(clamp((t-minggu)/4)) if t>minggu else 0.0
    img=paste(img,ant_layer(360,930,1.85,t,langkah=t*0.7,tidur=lelah*0.55))
    d=ImageDraw.Draw(img,"RGBA")
    if t>=tutup: label_garis(d,540,430,"PINTU DITUTUP",380,540,27)
    if t>=minggu: B.kapsul_label(d,360,190,"BERMINGGU-MINGGU",29)
    if t>=energi-1.5:
        frac=lerp(0.92,0.28,ease(clamp((t-(energi-1.5))/5)))
        B.hud_bar(d,44,64,470,"CADANGAN ENERGI",f"{int(frac*100)}%",frac,(255,170,84))
    subtitle(d,START[3]+t); return img

# ---------- bagian 5 bertelur ----------
def b5(t):
    telur_t=wt('bertelur',5); larva_t=wt('larva',5); kep_t=wt('kepompong',5); lahir=wt('lahirlah',5)
    img=LATAR.copy(); d=ImageDraw.Draw(img,"RGBA"); tanah_blok(d,300); ruang(d,360,760,310,220)
    img=paste(img,ant_layer(300,930,1.95,t,langkah=t*1.2))
    d=ImageDraw.Draw(img,"RGBA")
    # telur keluar satu-satu di bawah perut ratu (kiri), hanya ruang ratu
    n=0
    if t>telur_t:
        n=min(7,int((t-telur_t)/0.55)+1)
        for i in range(n):
            x=205+(i%4)*48; y=895+(i//4)*38
            telur(d,x,y,1.0)
        label_garis(d,190,640,"TELUR",170,920,28)
    # tahap berubah di kanan ruang, zoom fokus
    cx,cy=540,800
    if larva_t<=t<kep_t:
        q=ease(clamp((t-larva_t)/0.8))
        for i in range(6):
            x=cx-70+i*27; y=cy+math.sin(t*6+i)*7
            d.ellipse([x-20,y-24,x+20,y+24],fill=(250,242,222),outline=(216,198,164),width=2)
        d.ellipse([cx+78,cy-16,cx+104,cy+12],fill=(240,226,198))
        label_garis(d,540,600,"LARVA",cx,cy-40,28)
    elif kep_t<=t<lahir:
        goyang=math.sin(t*9)*3 if t>lahir-1.2 else 0
        d.ellipse([cx-62+goyang,cy-96,cx+62+goyang,cy+96],fill=(238,224,192),outline=(198,176,140),width=3)
        for i in range(5):
            yy=cy-66+i*34; d.arc([cx-58+goyang,yy-24,cx+58+goyang,yy+24],start=10,end=170,fill=(198,176,140),width=3)
        label_garis(d,540,600,"KEPOMPONG",cx,cy-110,28)
    elif t>=lahir:
        q=ease(clamp((t-lahir)/1.0))
        # cangkang kepompong terbuka dua belah
        d.polygon([(cx-90,cy+90),(cx-30,cy-80),(cx-6,cy+90)],fill=(238,224,192),outline=(198,176,140))
        d.polygon([(cx+90,cy+90),(cx+30,cy-80),(cx+6,cy+90)],fill=(230,214,180),outline=(198,176,140))
        img=paste(img,ant_layer(cx,cy+96,lerp(0.7,1.25,q),t,langkah=t*3.4))
        d=ImageDraw.Draw(img,"RGBA")
        label_garis(d,520,560,"PEKERJA PERTAMA",cx+60,cy-30,27)
        B.hud_bar(d,44,64,400,"UKURAN KOLONI","2",0.05)
    subtitle(d,START[4]+t); return img

# ---------- bagian 6 pekerja bekerja ----------
def b6(t):
    makan=wt('makanan',6); rawat=wt('merawat',6); gali=wt('menggali',6); jaga=wt('menjaga',6); sementara=wt('sementara',6)
    img=LATAR.copy(); d=ImageDraw.Draw(img,"RGBA"); tanah_blok(d,300)
    ruang(d,300,780,265,195)  # ruang ratu
    # koridor pintu ke permukaan
    d.line([(300,300),(300,600)],fill=(30,19,11),width=52)
    if t<sementara:
        if t<rawat:  # pekerja bawa makanan turun, letakkan di ruang ratu
            q=ease(clamp(t/max(rawat,0.1)))
            x=lerp(300,455,q); y=lerp(500,925,q)
            img=paste(img,ant_layer(210,940,1.7,t,langkah=t*1.2))  # ratu
            img=paste(img,ant_layer(x,y,1.35,t,arah=1,langkah=t*4,biji=True))
            d=ImageDraw.Draw(img,"RGBA"); label_garis(d,540,420,"MAKANAN",x+60,y-170,28)
            if q>0.85: telur(d,500,962,1.1)
        elif t<gali:  # merawat telur di ruang ratu
            img=paste(img,ant_layer(210,940,1.7,t,langkah=t*1.2))
            img=paste(img,ant_layer(470,940,1.6,t,arah=-1,langkah=t*2.2))
            d=ImageDraw.Draw(img,"RGBA")
            for i in range(6): telur(d,340+(i%3)*46,900+(i//3)*38,0.95)
            label_garis(d,470,600,"MERAWAT TELUR",400,920,27)
        elif t<jaga:  # menggali terowongan + ruang baru, lalu telur dipindah
            q=ease(clamp((t-gali)/max(jaga-gali,0.1)))
            d.line([(520,780),(620,780)],fill=(30,19,11),width=int(10+40*q))
            if q>0.35: ruang(d,590,960,150*ease(clamp((q-0.35)/0.4)),96*ease(clamp((q-0.35)/0.4)))
            img=paste(img,ant_layer(210,940,1.6,t,langkah=t*1.2))
            px=lerp(470,590,q)
            img=paste(img,ant_layer(px,940 if q<0.6 else 1010,1.5,t,langkah=t*4.5))
            d=ImageDraw.Draw(img,"RGBA"); partikel_tanah(d,600,900,t,14,6)
            if q>0.75: telur(d,560,1010,0.9); telur(d,610,1022,0.9)
            label_garis(d,500,520,"MENGGALI TEROWONGAN",590,860,26)
        else:  # penjaga di pintu
            img=paste(img,ant_layer(210,940,1.6,t,langkah=t*1.2))
            img=paste(img,ant_layer(330,560,1.7,t,arah=1,langkah=t*1.8))
            d=ImageDraw.Draw(img,"RGBA"); label_garis(d,540,400,"PENJAGA",400,430,28)
    else:  # ratu terus bertelur, pekerja sekitar
        img=paste(img,ant_layer(330,940,2.0,t,langkah=t*1.6))
        img=paste(img,ant_layer(590,960,1.35,t,arah=-1,langkah=t*3))
        d=ImageDraw.Draw(img,"RGBA")
        n=min(8,int((t-sementara)/0.5)+2)
        for i in range(n): telur(d,215+(i%4)*48,900+(i//4)*38,0.95)
        label_garis(d,360,560,"RATU BERTELUR",250,820,28)
    angka=int(lerp(2,320,ease(clamp(t/DUR[5]))))
    B.hud_bar(d,44,64,430,"UKURAN KOLONI",str(angka),0.05+0.55*clamp(t/DUR[5]))
    subtitle(d,START[5]+t); return img

# ---------- bagian 7 ending ----------
def b7(t):
    kota=wt('kota',7); ribuan=wt('ribuan',7); semua=wt('semua',7); sendiri=wt('sendirian',7)
    if t<semua:  # blueprint kota bawah tanah
        B.T.update(kerajaan=0.0,ribuan=ribuan,padahal=99,sendirian=99)
        img=B.adegan_blueprint(t+0.5); d=ImageDraw.Draw(img,"RGBA")
        if t>=kota: B.kapsul_label(d,450,300,"KOTA BAWAH TANAH",29)
        subtitle(d,START[6]+t); return img
    img=LATAR.copy(); d=ImageDraw.Draw(img,"RGBA"); tanah_blok(d,340)
    ruang(d,180,620,170,105); ruang(d,540,620,170,105); ruang(d,360,1010,280,120)
    rnd=random.Random(11)
    for i in range(26):  # semut kecil bergerak di ruang
        cx,cy,rx,ry=[(180,620,170,105),(540,620,170,105),(360,1010,280,120)][i%3]
        ph=t*(0.6+rnd.random()*0.5)+i*1.9
        x=cx+math.cos(ph)*rx*0.7; y=cy+ry*0.45+math.sin(ph*2)*5
        d.ellipse([x-13,y-6,x+13,y+6],fill=(58,30,16)); d.ellipse([x+9,y-8,x+23,y+4],fill=(86,44,22))
    q=ease(clamp((t-semua)/1.2))
    img=paste(img,ant_layer(360,880,lerp(2.0,2.3,q),t,langkah=t*1.8))
    d=ImageDraw.Draw(img,"RGBA")
    B.hud_bar(d,44,56,430,"UKURAN KOLONI","1.500+",0.98)
    if t>=sendiri-0.6: label_garis(d,520,240,"DIMULAI SENDIRIAN",520,560,28)
    subtitle(d,START[6]+t); return img

FUNGSI=[b1,b2,b3,b4,b5,b6,b7]
def frame(part,t): return FUNGSI[part-1](t)

def main():
    mode=sys.argv[1]; here=os.path.dirname(os.path.abspath(__file__))
    if mode=="sheet":
        sheet=Image.new("RGB",(W//2*3,H//2*7),(20,20,20)); idx=0
        for part in range(1,8):
            for f in (0.18,0.55,0.88):
                t=DUR[part-1]*f
                im=frame(part,t).resize((W//2,H//2))
                sheet.paste(im,((idx%3)*(W//2),(idx//3)*(H//2)))
                dd=ImageDraw.Draw(sheet); dd.text(((idx%3)*(W//2)+10,(idx//3)*(H//2)+8),f"B{part} {t:.1f}s",font=font(28),fill=(255,255,0),stroke_width=3,stroke_fill=(0,0,0))
                idx+=1
        sheet=sheet.crop((0,0,W//2*3,H//2*7))
        sheet.save(os.path.join(here,"sheet-full-style-baru-cek.jpg"),quality=88)
        print("sheet ok"); return
    part=int(sys.argv[2]); dur=DUR[part-1]+(0.30 if part==1 else 0.30)+(0.45 if part==7 else 0.0)
    # bagian>1 dirender mulai -0.30 (tumpang tindih) agar gabung mulus
    out=os.path.join(here,f"full-bagian-{part}.mp4")
    cmd=[os.environ.get("FFMPEG","ffmpeg"),"-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
         "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-t",str(dur),
         "-c:v","libx264","-pix_fmt","yuv420p","-crf","19","-preset","medium",out]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(int(FPS*dur)):
        tt=i/FPS-(0.0 if part==1 else 0.30)
        p.stdin.write(frame(part,max(0.0,min(tt,DUR[part-1]-0.01))).tobytes())
    p.stdin.close(); p.wait(); print("render",out,p.returncode)

if __name__=="__main__":
    main()
