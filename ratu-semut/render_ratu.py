#!/usr/bin/env python3
"""Shorts ratu membangun kerajaan semut, naskah Bos persis 7 bagian.
Gaya terkunci uji semut v4: detail, semut lain leluasa, kejadian pas kata."""
import math, os, random, subprocess, sys, wave, struct, json
_here=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,_here); sys.path.insert(0,os.path.join(_here,"..","uji"))
import render_uji_semut as R
from PIL import Image, ImageDraw, ImageFilter

W,H,FPS=R.W,R.H,R.FPS
clamp,ease,lerp,lcol=R.clamp,R.ease,R.lerp,R.lcol
DUR_BAGIAN=[7.891,13.931,10.011,10.011,13.571,11.011,12.531]
MULAI=[]; _a=0.0
for d in DUR_BAGIAN: MULAI.append(_a); _a+=d
TOTAL=_a
VO_OFF=0.30
# frasa subtitle per bagian: (fraksi_mulai, fraksi_selesai, teks)
FRASA=[
[(0,.16,"Bayangkan"),(.16,.38,"seekor semut betina"),(.38,.58,"bisa membangun kerajaan"),(.58,.78,"berisi ribuan semut"),(.78,1,"padahal awalnya sendirian")],
[(0,.18,"Semuanya dimulai ketika"),(.18,.36,"ratu muda terbang"),(.36,.50,"meninggalkan sarang lamanya"),(.50,.64,"Di udara, dia kawin"),(.64,.78,"dengan semut jantan"),(.78,.90,"menyimpan spermanya"),(.90,1,"untuk bertahun-tahun")],
[(0,.20,"Setelah mendarat"),(.20,.42,"dia melepaskan sayapnya"),(.42,.66,"lalu menggali lubang kecil"),(.66,.82,"di dalam tanah"),(.82,1,"memulai kerajaannya")],
[(0,.24,"Dia menutup pintu sarangnya"),(.24,.42,"dan tidak keluar lagi"),(.42,.62,"Selama berminggu-minggu"),(.62,.82,"bertahan hidup menggunakan"),(.82,1,"cadangan energi tubuhnya")],
[(0,.20,"Di dalam sarang"),(.20,.36,"dia mulai bertelur"),(.36,.52,"Telur berubah jadi larva"),(.52,.66,"lalu kepompong"),(.66,.86,"lahirlah pekerja pertama"),(.86,1,"siap membantu sang ratu")],
[(0,.22,"Para pekerja mulai"),(.22,.40,"mencari makanan"),(.40,.56,"merawat telur"),(.56,.72,"menggali terowongan"),(.72,.84,"dan menjaga sarang"),(.84,1,"ratunya terus bertelur")],
[(0,.18,"Waktu berlalu"),(.18,.40,"ruangan kecil itu berubah"),(.40,.60,"jadi kota bawah tanah"),(.60,.76,"dihuni ribuan semut"),(.76,.90,"kerajaan besar itu dimulai"),(.90,1,"dari seekor ratu sendirian")],
]

def kamera(cx,cy,lebar):
    tinggi=lebar*H/W
    x0=clamp(cx-lebar/2,0,R.WW-lebar); y0=clamp(cy-tinggi/2,0,R.WH-tinggi)
    img=R.DUNIA.crop((int(x0),int(y0),int(x0+lebar),int(y0+tinggi))).resize((W,H),Image.LANCZOS)
    k=W/lebar
    def P(x,y): return ((x-x0)*k,(y-y0)*k)
    return img,k,P

def label(img,txt,p,mulai=0.45,y=140,sz=54):
    if p<mulai: return
    d=ImageDraw.Draw(img,"RGBA"); pop=ease(clamp((p-mulai)/0.05)); sk=0.6+0.4*pop
    f=R.font(int(sz*sk)); bb=d.textbbox((0,0),txt,font=f); tw=bb[2]-bb[0]
    lw,lh=tw+56*sk,104*sk; lx=W/2-lw/2
    d.rounded_rectangle([lx+6,y+8,lx+lw+6,y+lh+8],radius=int(20*sk),fill=(40,24,14,120))
    d.rounded_rectangle([lx,y,lx+lw,y+lh],radius=int(20*sk),fill=(255,248,225),outline=(150,100,55),width=5)
    d.ellipse([W/2-9,y+6,W/2+9,y+24],fill=(214,84,72),outline=(150,44,38),width=3)
    R.teks_tengah(d,y+lh/2-32*sk,txt,int(sz*sk),fill=(120,64,24),outline=(255,248,225),ow=2)

def sayap(d,cx,cy,s,flap,arah=1,alpha=170):
    for sgn,panjang,angkat in [(-1,150,58),(1,118,34)]:
        ujung=(cx-arah*panjang*s,cy-(angkat+flap*46)*s)
        tengah=(cx-arah*panjang*0.55*s,cy-(angkat+34+flap*30)*s)
        bawah=(cx-arah*panjang*0.62*s,cy+(16-flap*10)*s)
        d.polygon([(cx,cy),tengah,ujung,bawah],fill=(225,242,252,alpha),outline=(170,205,225,220))
        d.line([(cx,cy),ujung],fill=(170,205,225,200),width=max(2,int(3*s)))
        d.line([(cx,cy),tengah],fill=(190,220,238,160),width=max(1,int(2*s)))

def semut_terbang(img,cx,cy,s,t,ratu=False,arah=1,langkah=0.0):
    lap=Image.new("RGBA",(760,560),(0,0,0,0)); d=ImageDraw.Draw(lap,"RGBA")
    flap=math.sin(t*26)*0.9
    sayap(d,380,300,s,flap,arah)
    R.gambar_semut(d,380,372,s,arah=arah,langkah=langkah,ratu=ratu)
    miring=math.sin(t*2.2)*4
    lap=lap.rotate(miring,center=(380,330),resample=Image.BICUBIC)
    img.paste(lap,(int(cx-380),int(cy-330)),lap)

def telur(d,x,y,r,wig=0.0):
    d.ellipse([x-r+3,y-r*0.8+5,x+r+3,y+r*0.8+5],fill=(150,112,70,120))
    d.ellipse([x-r,y-r*0.82,x+r,y+r*0.82],fill=(253,246,224),outline=(214,194,154),width=3)
    d.ellipse([x-r*0.55,y-r*0.6,x+r*0.1,y-r*0.08],fill=(255,255,246))

def larva(d,x,y,s,t):
    goyang=math.sin(t*5+x)*4*s
    for i in range(5):
        cx=x+(i-2)*17*s; cy=y-abs(i-2)*5*s+goyang*(1 if i%2 else -1)*0.4
        d.ellipse([cx-15*s,cy-14*s,cx+15*s,cy+14*s],fill=(250,238,208),outline=(220,198,160),width=2)
    d.ellipse([x+34*s,y-16*s,x+50*s,y],fill=(240,214,178))

def kepompong(d,x,y,s,t):
    goyang=math.sin(t*3.2)*2*s
    d.ellipse([x-58*s,y-26*s+goyang,x+58*s,y+26*s+goyang],fill=(196,150,96),outline=(150,108,62),width=3)
    for i in range(-2,3):
        d.arc([x+(i*20-16)*s,y-24*s+goyang,x+(i*20+16)*s,y+24*s+goyang],start=250,end=110,fill=(150,108,62),width=max(2,int(3*s)))
    d.ellipse([x-40*s,y-20*s+goyang,x+6*s,y-4*s+goyang],fill=(232,196,142))

def latar_langit():
    img=Image.new("RGB",(W,H),(140,205,240)); d=ImageDraw.Draw(img,"RGBA")
    for y in range(H):
        d.line([(0,y),(W,y)],fill=lcol((96,178,232),(224,246,252),y/H))
    for r,a in [(150,30),(112,46),(78,74)]:
        d.ellipse([120-r,130-r,120+r,130+r],fill=(255,236,160,a))
    d.ellipse([68,78,172,182],fill=(255,224,120))
    rnd=random.Random(21)
    for cx,cy,s in [(330,150,1.0),(600,300,0.8),(150,430,0.7),(560,90,0.65),(90,760,0.55),(640,640,0.6)]:
        for dx,dy,r in [(-80,14,48),(-28,-12,64),(40,-6,56),(90,16,42)]:
            d.ellipse([cx+dx*s-r*s,cy+dy*s-r*0.52*s,cx+dx*s+r*s,cy+dy*s+r*0.52*s],fill=(255,255,255,215))
        d.ellipse([cx-70*s,cy+8*s,cx+85*s,cy+34*s],fill=(205,230,245,120))
    # rumput jauh di bawah
    d.rectangle([0,1120,W,H],fill=(82,158,58))
    for _ in range(700):
        x=rnd.uniform(0,W); h=rnd.uniform(36,130); lean=rnd.uniform(-18,18)
        c=rnd.choice([(52,132,42),(74,168,56),(96,190,70),(42,112,38)])
        d.line([(x,1160),(x+lean*0.4,1160-h*0.6),(x+lean,1160-h)],fill=c,width=rnd.randint(3,6),joint="curve")
    for _ in range(30):
        x,y=rnd.uniform(10,W-10),rnd.uniform(1080,1145)
        c=rnd.choice([(255,214,90),(255,150,170),(255,255,255)])
        for a in range(5):
            px,py=x+math.cos(a*1.257)*7,y+math.sin(a*1.257)*7
            d.ellipse([px-6,py-6,px+6,py+6],fill=c)
        d.ellipse([x-4,y-4,x+4,y+4],fill=(255,180,40))
    return img

def latar_permukaan():
    img=latar_langit(); d=ImageDraw.Draw(img,"RGBA"); rnd=random.Random(31)
    # tanah penampang bawah
    for y in range(640,H):
        d.line([(0,y),(W,y)],fill=lcol((128,84,48),(54,33,21),(y-640)/(H-640)))
    for y0,col in [(760,(148,100,58)),(920,(104,66,38)),(1080,(140,92,52))]:
        pts=[(x,y0+math.sin(x/90+y0)*12) for x in range(0,W+40,40)]
        d.polygon(pts+[(W,y0+54),(0,y0+54)],fill=col+(110,))
    for _ in range(2600):
        x,y=rnd.uniform(0,W),rnd.uniform(650,H); r=rnd.uniform(1.4,4.6)
        c=rnd.choice([(165,116,70),(92,58,34),(190,140,88),(70,44,27)])
        d.ellipse([x-r,y-r*0.75,x+r,y+r*0.75],fill=c+(rnd.randint(70,170),))
    for _ in range(70):
        x,y=rnd.uniform(0,W),rnd.uniform(680,H); r=rnd.uniform(5,18)
        base=rnd.choice([(138,120,102),(116,100,86),(152,130,106)])
        d.ellipse([x-r+3,y-r*0.62+4,x+r+3,y+r*0.62+4],fill=(42,26,17,120))
        d.ellipse([x-r,y-r*0.62,x+r,y+r*0.62],fill=base)
        d.ellipse([x-r*0.6,y-r*0.45,x+r*0.25,y-r*0.05],fill=lcol(base,(255,244,220),0.35)+(150,))
    def akar(x,y,ang,panjang,lebar):
        if lebar<1.2 or panjang<24: return
        px,py=x,y
        for i in range(5):
            ang+=rnd.uniform(-0.16,0.16)
            nx=px+math.sin(ang)*panjang/5; ny=py+math.cos(ang)*panjang/5
            d.line([(px,py),(nx,ny)],fill=(96,64,38),width=max(1,int(lebar)),joint="curve")
            px,py=nx,ny
        for sgn in (-1,1):
            if rnd.random()<0.85: akar(px,py,ang+sgn*rnd.uniform(0.3,0.7),panjang*0.65,lebar*0.62)
    for ax in [60,190,330,560,680]: akar(ax,650,rnd.uniform(-0.2,0.2),rnd.uniform(220,380),rnd.uniform(9,14))
    # permukaan rumput + gundukan tengah
    d.polygon([(0,600)]+[(x,600+math.sin(x/80)*8) for x in range(0,W+40,40)]+[(W,668),(0,668)],fill=(82,158,58))
    d.pieslice([215,470,545,700],start=180,end=360,fill=(126,86,50))
    for _ in range(300):
        x=rnd.uniform(240,520); y=600-abs(x-380)*0.5+rnd.uniform(-14,24); r=rnd.uniform(2,6)
        d.ellipse([x-r,y-r,x+r,y+r],fill=rnd.choice([(170,122,74),(96,62,36),(200,152,96)]))
    for _ in range(900):
        x=rnd.uniform(0,W); h=rnd.uniform(30,105); lean=rnd.uniform(-18,18)
        if 230<x<530: continue
        c=rnd.choice([(52,132,42),(74,168,56),(96,190,70)])
        d.line([(x,622),(x+lean*0.4,622-h*0.6),(x+lean,622-h)],fill=c,width=rnd.randint(3,6),joint="curve")
    return img

LANGIT=latar_langit(); PERMUKAAN=latar_permukaan()

def adegan(i,t):
    """t detik lokal dalam bagian i (0-based)."""
    dur=DUR_BAGIAN[i]; p=clamp(t/dur); gt=MULAI[i]+t
    if i==0:  # hook: ratu di tengah ribuan, zoom in
        lebar=lerp(1480,860,ease(p)); img,k,P=kamera(800,lerp(1120,1200,p),lebar)
        for spes in R.SEMUT_LAIN: R.gambar_semut_rute(img,P,k,gt,spes)
        d=ImageDraw.Draw(img,"RGBA")
        px,py=P(800,R.FLOOR); R.gambar_semut(d,px,py,1.55*k,arah=1,langkah=gt*2.2,ratu=True)
        label(img,"RIBUAN SEMUT",p,0.52)
    elif i==1:  # terbang kawin di langit penuh
        img=LANGIT.copy(); d=ImageDraw.Draw(img,"RGBA")
        for j in range(9):
            fx=(j*170+gt*(52+j*8))%900-90; fy=210+(j%4)*150+math.sin(gt*2+j*1.7)*38
            semut_terbang(img,fx,fy,0.40+(j%3)*0.07,gt+j,arah=1,langkah=gt*7+j)
        qx=lerp(190,350,ease(clamp(p*1.15))); qy=560+math.sin(gt*1.8)*44
        semut_terbang(img,qx,qy,1.12,gt,ratu=True,arah=1,langkah=gt*8)
        if p>0.42:
            mx=lerp(760,qx+235,ease(clamp((p-0.42)/0.3))); my=qy+70+math.sin(gt*2.4)*24
            semut_terbang(img,mx,my,0.66,gt+2,arah=-1,langkah=gt*8)
        label(img,"BERTAHUN-TAHUN",p,0.84)
    elif i==2:  # mendarat di permukaan, lepas sayap, menggali gundukan
        img=PERMUKAAN.copy(); d=ImageDraw.Draw(img,"RGBA")
        turun=ease(clamp(p/0.26)); qx=lerp(150,345,turun); qy=lerp(300,612,turun)
        if p<0.30:
            semut_terbang(img,qx,qy,1.05,gt,ratu=True,arah=1,langkah=gt*7)
        else:
            sp=ease(clamp((p-0.30)/0.22))
            for sgn in (-1,1):
                sx,sy=345+sgn*(80+sp*130),560+sp*58
                lap=Image.new("RGBA",(360,240),(0,0,0,0)); ld=ImageDraw.Draw(lap,"RGBA")
                sayap(ld,180,120,0.95,0.2,arah=sgn,alpha=int(180*(1-sp*0.55)))
                lap=lap.rotate(sgn*sp*55,center=(180,120),resample=Image.BICUBIC)
                img.paste(lap,(int(sx-180),int(sy-120)),lap)
            d=ImageDraw.Draw(img,"RGBA")
            gali=clamp((p-0.42)/0.5)
            hx,hy=478,622; hr=14+gali*62
            d.ellipse([hx-hr,hy-hr*0.42,hx+hr,hy+hr*0.42],fill=(42,26,16))
            d.ellipse([hx-hr*0.72,hy-hr*0.3,hx+hr*0.72,hy+hr*0.3],fill=(24,14,9))
            bob=math.sin(gt*9)*7*gali
            R.gambar_semut(d,345,622+bob,1.08,arah=1,langkah=gt*11 if gali>0 else 0,ratu=True)
            if gali>0:
                rnd=random.Random(int(gt*8))
                for j in range(18):
                    a=rnd.uniform(-2.6,-0.5); jarak=rnd.uniform(30,165)*gali
                    tx=hx+math.cos(a)*jarak; ty=hy+math.sin(a)*jarak*0.75
                    r=rnd.uniform(3,9)
                    d.ellipse([tx-r,ty-r,tx+r,ty+r],fill=rnd.choice([(150,102,58),(110,72,40),(190,140,88)]))
        label(img,"MULAI DARI LUBANG KECIL",p,0.80,sz=42)
    elif i==3:  # menutup pintu, sendirian gelap kelelahan
        lebar=lerp(980,820,ease(p)); img,k,P=kamera(800,1180,lebar)
        d=ImageDraw.Draw(img,"RGBA")
        tutup=ease(clamp(p/0.30))
        # sumbat tanah menutup lorong pintu masuk di atas ruang
        for j in range(26):
            rnd=random.Random(j*7)
            x=800+rnd.uniform(-52,52); y=lerp(880,1015,tutup)+rnd.uniform(-16,16)
            if y<1030:
                px,py=P(x,y); r=rnd.uniform(20,44)*k
                d.ellipse([px-r,py-r*0.72,px+r,py+r*0.72],fill=rnd.choice([(126,86,50),(104,68,40),(150,104,62)]))
        # ratu sendirian, napas pelan, antena rebah sebagian (tidur=kelelahan)
        lelah=lerp(0.15,0.55,ease(p))
        px,py=P(800,R.FLOOR); R.gambar_semut(d,px,py,1.35*k,arah=1,langkah=gt*0.7,tidur=lelah,ratu=True)
        # telur pertama kecil di sampingnya di akhir
        if p>0.72:
            for j,(dx,dy) in enumerate([(-150,0),(-105,6),(-190,8)]):
                ex,ey=P(800+dx,R.FLOOR-16+dy); telur(d,ex,ey,30*k)
        # gelap bertambah, cahaya menyempit ke ratu
        gelap=Image.new("RGBA",(W,H),(8,6,16,int(70+95*p)))
        img.paste(gelap,(0,0),gelap)
        cahaya=Image.new("L",(W,H),0); cd=ImageDraw.Draw(cahaya)
        px,py=P(800,R.FLOOR-90); cd.ellipse([px-300*k,py-300*k,px+300*k,py+300*k],fill=120)
        cahaya=cahaya.filter(ImageFilter.GaussianBlur(90))
        img.paste(Image.new("RGB",(W,H),(255,214,150)),(0,0),cahaya.point(lambda v:int(v*0.35)))
        label(img,"BERMINGGU-MINGGU SENDIRIAN",p,0.55,sz=40)
    elif i==4:  # telur -> larva -> kepompong -> pekerja pertama
        lebar=lerp(980,880,ease(p)); img,k,P=kamera(800,1180,lebar)
        d=ImageDraw.Draw(img,"RGBA")
        px,py=P(650,R.FLOOR); R.gambar_semut(d,px,py,1.3*k,arah=1,langkah=gt*1.6,ratu=True)
        # tumpukan telur tumbuh
        n=int(3+9*ease(clamp(p/0.4)))
        rnd=random.Random(9)
        for j in range(n):
            ex,ey=P(905+rnd.gauss(0,85),R.FLOOR-18-abs(rnd.gauss(0,26)))
            telur(d,ex,ey,rnd.uniform(24,36)*k)
        if p>0.34:  # larva
            for j in range(4):
                lx,ly=P(1010+j*74,R.FLOOR-24-(j%2)*34); larva(d,lx,ly,0.95*k,gt+j)
        if p>0.56:  # kepompong
            for j in range(3):
                cx,cy=P(1085+j*105,R.FLOOR-118); kepompong(d,cx,cy,0.95*k,gt+j*2)
        if p>0.74:  # pekerja pertama lahir, jalan ke ratu
            wp=ease(clamp((p-0.74)/0.24)); wx=lerp(1150,880,wp)
            px,py=P(wx,R.FLOOR); R.gambar_semut(d,px,py,0.62*k,arah=-1,langkah=gt*10)
            if wp>0.85:  # hati kecil tanda membantu
                hx,hy=P(815,R.FLOOR-215+math.sin(gt*4)*7)
                d.ellipse([hx-17*k,hy-15*k,hx,hy+4*k],fill=(232,92,104))
                d.ellipse([hx,hy-15*k,hx+17*k,hy+4*k],fill=(232,92,104))
                d.polygon([(hx-15*k,hy),(hx+15*k,hy),(hx,hy+24*k)],fill=(232,92,104))
        lab="TELUR" if p<0.34 else "LARVA" if p<0.56 else "KEPOMPONG" if p<0.74 else "PEKERJA PERTAMA"
        label(img,lab,p,0.06,sz=50)
    elif i==5:  # pekerja aktif, ratu terus bertelur
        lebar=lerp(1420,1080,ease(p)); img,k,P=kamera(800,1160,lebar)
        for spes in R.SEMUT_LAIN: R.gambar_semut_rute(img,P,k,gt,spes)
        d=ImageDraw.Draw(img,"RGBA")
        # penjaga di pintu masuk atas
        px,py=P(800,455); R.gambar_semut(d,px,py,0.55*k,arah=1,langkah=gt*3)
        # tanah beterbangan di cabang kanan: menggali terowongan
        if 0.5<p<0.86:
            rnd=random.Random(int(gt*7))
            for j in range(14):
                a=rnd.uniform(-2.8,-0.3); jarak=rnd.uniform(24,130)*k
                bx,by=P(1300,1240); tx=bx+math.cos(a)*jarak; ty=by+math.sin(a)*jarak*0.7
                r=rnd.uniform(3,8)*k; d.ellipse([tx-r,ty-r,tx+r,ty+r],fill=(150,102,58))
        px,py=P(800,R.FLOOR); R.gambar_semut(d,px,py,1.35*k,arah=1,langkah=gt*1.8,ratu=True)
        rnd=random.Random(4)
        for j in range(int(6+14*p)):
            ex,ey=P(985+rnd.gauss(0,80),R.FLOOR-16-abs(rnd.gauss(0,30)))
            telur(d,ex,ey,rnd.uniform(22,34)*k)
        label(img,"KOLONI TUMBUH",p,0.62)
    else:  # ending zoom out kota bawah tanah
        lebar=lerp(840,1350,ease(clamp(p/0.72))); img,k,P=kamera(800,lerp(1180,1200,p),lebar)
        for spes in R.SEMUT_LAIN: R.gambar_semut_rute(img,P,k,gt,spes)
        R.gambar_semut_rute(img,P,k,gt,("ruangratu",205,62,0.8,False,False,1,True))
        d=ImageDraw.Draw(img,"RGBA")
        px,py=P(800,R.FLOOR); R.gambar_semut(d,px,py,1.4*k,arah=1,langkah=gt*2,ratu=True)
        if p<0.72: label(img,"KOTA BAWAH TANAH",p,0.30)
        else: label(img,"DIMULAI DARI SEEKOR RATU",p,0.74,sz=42)
    # subtitle frasa
    d=ImageDraw.Draw(img,"RGBA")
    for a,b,txt in FRASA[i]:
        if a<=p<b:
            sz=54
            while sz>30 and d.textbbox((0,0),txt,font=R.font(sz))[2]>W-56: sz-=4
            R.teks_tengah(d,H-190,txt,sz)
    return img

def frame_global(t):
    """t dari 0; VO mulai VO_OFF. Transisi silang 0,35 dtk antar bagian."""
    vt=max(0.0,t-VO_OFF)
    if vt>=TOTAL: vt=TOTAL-0.001
    i=0
    while i<6 and vt>=MULAI[i+1]: i+=1
    lokal=vt-MULAI[i]
    img=adegan(i,lokal)
    if i<6 and lokal>DUR_BAGIAN[i]-0.35:
        f=ease((lokal-(DUR_BAGIAN[i]-0.35))/0.35)
        nxt=adegan(i+1,0.0)
        img=Image.blend(img,nxt,f*0.85)
    return img

def buat_musik(path,dur):
    sr=44100; n=int(sr*dur); data=bytearray()
    pola=[523.25,587.33,659.25,783.99,659.25,587.33,523.25,440.0]
    for i in range(n):
        tt=i/sr; v=0.0
        for j,f in enumerate(pola*40):
            st=j*0.62
            if 0<=tt-st<1.4:
                dt=tt-st; v+=0.13*math.exp(-dt*3.0)*math.sin(2*math.pi*f*dt)
                v+=0.04*math.exp(-dt*3.0)*math.sin(2*math.pi*f*2*dt)
        v*=min(1,tt/0.3)*min(1,(dur-tt)/0.8)
        data+=struct.pack("<h",int(max(-1,min(1,v))*32767))
    with wave.open(path,"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(bytes(data))

def main():
    mode=sys.argv[1] if len(sys.argv)>1 else "sheet"
    here=os.path.dirname(os.path.abspath(__file__))
    if mode=="sheet":
        titik=[2.5,11,16,26,36,47,52,60,71,77]  # detik VO
        sheet=Image.new("RGB",(W//2*5,H//2*2),(20,20,20))
        for idx,vt in enumerate(titik):
            f=frame_global(vt+VO_OFF).resize((W//2,H//2))
            sheet.paste(f,((idx%5)*(W//2),(idx//5)*(H//2)))
            dd=ImageDraw.Draw(sheet); dd.text(((idx%5)*(W//2)+12,(idx//5)*(H//2)+10),f"{vt}s",font=R.font(30),fill=(255,255,0),stroke_width=3,stroke_fill=(0,0,0))
        sheet.save(os.path.join(here,"sheet-ratu-cek.jpg"),quality=88)
        print("sheet ok"); return
    if mode=="bagian":
        i=int(sys.argv[2])-1
        mulai=MULAI[i]+VO_OFF-(0.35 if i>0 else 0)
        akhir=MULAI[i]+DUR_BAGIAN[i]+VO_OFF+(0.45 if i==6 else 0)
        if i==0: mulai=0.0
        out=os.path.join(here,f"ratu-bagian-{i+1}.mp4")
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
