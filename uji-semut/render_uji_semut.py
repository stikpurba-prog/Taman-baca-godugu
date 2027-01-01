#!/usr/bin/env python3
"""Uji 5 detik v2 detail lorong Shorts fakta semut, aset kode sendiri (bukan salinan channel referensi).
Vertikal 720x1280, 25fps, 5.00 dtk. Satu ilustrasi penampang sarang, kamera geser-zoom."""
import math, random, subprocess, sys, os, wave, struct
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W,H,FPS,DUR=720,1280,25,5.0
WW,WH=1600,2400  # dunia ilustrasi besar
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
VO_OFF=0.35
# waktu kata (detik, sudah +VO_OFF) diisi dari cek whisper
T=dict(semut=0.61,ini=0.91,tidur=1.21,cuma=1.51,satu=1.82,menit=2.12,
       disenggol=2.95,pun=3.27,nggak=3.59,bangun=3.91,selesai=4.23)

def clamp(v,a=0.0,b=1.0): return max(a,min(b,v))
def ease(v): v=clamp(v); return v*v*(3-2*v)
def lerp(a,b,v): return a+(b-a)*v
def lcol(c1,c2,v): return tuple(int(lerp(a,b,v)) for a,b in zip(c1,c2))

# ---------- dunia: penampang sarang ----------
def buat_dunia():
    rnd=random.Random(11)
    img=Image.new("RGB",(WW,WH),(58,36,22))
    d=ImageDraw.Draw(img,"RGBA")
    # ---------- langit, matahari, awan ----------
    for y in range(0,330):
        d.line([(0,y),(WW,y)],fill=lcol((110,190,235),(215,245,252),y/330))
    for r,a in [(150,28),(112,42),(78,70)]:
        d.ellipse([180-r,105-r,180+r,105+r],fill=(255,236,160,a))
    d.ellipse([128,53,232,157],fill=(255,224,120,255))
    for cx,cy,s in [(520,95,1.0),(1120,70,1.25),(1420,140,0.8)]:
        for dx,dy,r in [(-95,18,58),(-35,-12,76),(45,-6,66),(105,20,50)]:
            d.ellipse([cx+dx*s-r*s,cy+dy*s-r*0.55*s,cx+dx*s+r*s,cy+dy*s+r*0.55*s],fill=(255,255,255,215))
    # ---------- tanah dasar berlapis ----------
    for y in range(320,WH):
        v=(y-320)/(WH-320)
        d.line([(0,y),(WW,y)],fill=lcol((128,84,48),(54,33,21),v))
    # pita lapisan tanah bergelombang
    lapis=[(430,(148,100,58),46),(610,(104,66,38),60),(820,(140,92,52),52),
           (1040,(96,60,35),64),(1280,(132,86,50),48),(1520,(88,55,33),62),
           (1760,(124,80,47),50),(2000,(80,50,30),66),(2240,(116,74,44),54)]
    for y0,col,tebal in lapis:
        pts=[(x,y0+math.sin(x/210+y0)*16+rnd.uniform(-5,5)) for x in range(0,WW+80,80)]
        d.polygon(pts+[(WW,y0+tebal),(0,y0+tebal)],fill=col+(105,))
        d.line(pts,fill=(70,44,27,120),width=4)
    # butiran tanah rapat: terang/gelap berbagai ukuran
    for _ in range(15000):
        x,y=rnd.uniform(0,WW),rnd.uniform(335,WH); r=rnd.uniform(1.2,4.6)
        c=rnd.choice([(165,116,70),(92,58,34),(190,140,88),(70,44,27),(145,98,58)])
        d.ellipse([x-r,y-r*0.75,x+r,y+r*0.75],fill=c+(rnd.randint(70,170),))
    # kerikil/batu kecil berbayang + sorotan
    for _ in range(340):
        x,y=rnd.uniform(0,WW),rnd.uniform(370,WH); r=rnd.uniform(5,20)
        d.ellipse([x-r+3,y-r*0.62+4,x+r+3,y+r*0.62+4],fill=(42,26,17,120))
        base=rnd.choice([(138,120,102),(116,100,86),(152,130,106),(102,88,76)])
        d.ellipse([x-r,y-r*0.62,x+r,y+r*0.62],fill=base+(235,))
        d.ellipse([x-r*0.62,y-r*0.48,x+r*0.25,y-r*0.05],fill=lcol(base,(255,244,220),0.35)+(150,))
    # retakan tanah menjalar
    for _ in range(70):
        x,y=rnd.uniform(0,WW),rnd.uniform(400,WH); ang=rnd.uniform(0,6.28)
        pts=[(x,y)]
        for i in range(rnd.randint(4,9)):
            ang+=rnd.uniform(-0.7,0.7); x+=math.cos(ang)*rnd.uniform(16,42); y+=math.sin(ang)*rnd.uniform(10,30)
            pts.append((x,y))
        d.line(pts,fill=(48,30,19,150),width=rnd.randint(2,4),joint="curve")
    # ---------- akar menembus dari permukaan, bercabang ----------
    def akar(x,y,ang,panjang,lebar,depth=0):
        if lebar<1.2 or panjang<26: return
        seg=5; px,py=x,y
        for i in range(seg):
            ang+=rnd.uniform(-0.16,0.16)
            nx=px+math.sin(ang)*panjang/seg; ny=py+math.cos(ang)*panjang/seg
            d.line([(px,py),(nx,ny)],fill=(96,64,38,235),width=max(1,int(lebar)),joint="curve")
            d.line([(px-lebar*0.22,py),(nx-lebar*0.22,ny)],fill=(150,108,66,150),width=max(1,int(lebar*0.4)))
            # rambut akar halus
            for _ in range(2):
                hx,hy=px+rnd.uniform(-8,8),py+rnd.uniform(0,14)
                d.line([(hx,hy),(hx+rnd.uniform(-26,26),hy+rnd.uniform(14,38))],fill=(170,132,88,110),width=2)
            px,py=nx,ny
        for sgn in (-1,1):
            if rnd.random()<0.86:
                akar(px,py,ang+sgn*rnd.uniform(0.3,0.75),panjang*rnd.uniform(0.55,0.78),lebar*0.62,depth+1)
    for ax in [90,260,470,690,940,1180,1390,1540]:
        akar(ax,338,rnd.uniform(-0.22,0.22),rnd.uniform(300,520),rnd.uniform(11,16))
    # ---------- permukaan: rumput hidup, bunga, gundukan pintu ----------
    d.polygon([(0,318)]+[(x,318+math.sin(x/160)*10+rnd.uniform(-4,4)) for x in range(0,WW+80,80)]+[(WW,392),(0,392)],fill=(82,158,58,255))
    d.rectangle([0,368,WW,398],fill=(74,52,32,255))
    for _ in range(1500):
        x=rnd.uniform(0,WW); h=rnd.uniform(28,96); lean=rnd.uniform(-20,20)
        c=rnd.choice([(52,132,42),(74,168,56),(96,190,70),(42,112,38)])
        d.line([(x,338),(x+lean*0.4,338-h*0.6),(x+lean,338-h)],fill=c+(255,),width=rnd.randint(3,6),joint="curve")
    for _ in range(46):  # bunga kecil
        x,y=rnd.uniform(20,WW-20),rnd.uniform(268,330); c=rnd.choice([(255,214,90),(255,150,170),(255,255,255),(190,150,255)])
        for a in range(5):
            px,py=x+math.cos(a*1.257)*8,y+math.sin(a*1.257)*8
            d.ellipse([px-7,py-7,px+7,py+7],fill=c+(255,))
        d.ellipse([x-5,y-5,x+5,y+5],fill=(255,180,40,255))
    for _ in range(70):  # daun kering & batu permukaan
        x,y=rnd.uniform(0,WW),rnd.uniform(322,362)
        if rnd.random()<0.5:
            d.ellipse([x-16,y-6,x+16,y+6],fill=rnd.choice([(196,140,62),(170,104,48),(214,170,84)])+(220,))
        else:
            d.ellipse([x-11,y-7,x+11,y+7],fill=(140,128,112,255))
    # gundukan tanah pintu masuk di tengah
    d.pieslice([665,238,935,408],start=180,end=360,fill=(126,86,50,255))
    for _ in range(260):
        x=rnd.uniform(685,915); y=330-abs(x-800)*0.55+rnd.uniform(-16,26); r=rnd.uniform(2,6)
        d.ellipse([x-r,y-r,x+r,y+r],fill=rnd.choice([(170,122,74),(96,62,36),(200,152,96)])+(220,))

    # ---------- lorong & ruang: topeng ukiran ----------
    ruang=[(800,1180,760,215),(330,760,305,175),(1250,720,325,185),
           (360,1680,335,205),(1240,1650,355,215),(800,2050,525,225)]
    def kurva(p0,p1,p2,n=28):
        return [((1-i/n)**2*p0[0]+2*(1-i/n)*(i/n)*p1[0]+(i/n)**2*p2[0],
                 (1-i/n)**2*p0[1]+2*(1-i/n)*(i/n)*p1[1]+(i/n)**2*p2[1]) for i in range(n+1)]
    jalur=[(kurva((330,760),(500,960),(790,1090)),118),
           (kurva((1250,720),(1090,950),(905,1090)),118),
           (kurva((360,1680),(545,1430),(715,1285)),112),
           (kurva((1240,1650),(1060,1425),(900,1285)),112),
           (kurva((800,2050),(790,1620),(800,1360)),126),
           (kurva((800,330),(735,620),(800,1015)),96),
           (kurva((330,760),(620,600),(880,760)),84),      # cabang atas
           (kurva((1250,720),(1420,980),(1300,1240)),80),   # cabang kanan
           (kurva((360,1680),(180,1420),(250,1180)),76),    # cabang kiri
           (kurva((800,2050),(1120,1900),(1240,1720)),88)]
    mask=Image.new("L",(WW,WH),0); md=ImageDraw.Draw(mask)
    for cx,cy,rx,ry in ruang: md.ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=255)
    for pts,wdt in jalur:
        md.line(pts,fill=255,width=wdt,joint="curve")
        for x,y in pts[::4]: md.ellipse([x-wdt/2,y-wdt/2,x+wdt/2,y+wdt/2],fill=255)
    # tepi ukiran: gelap luar, cokelat tengah (bukan garis pucat)
    from PIL import ImageFilter as _F
    img.paste(Image.new("RGB",(WW,WH),(46,29,18)),(0,0),mask.filter(_F.MaxFilter(27)))
    img.paste(Image.new("RGB",(WW,WH),(92,58,34)),(0,0),mask.filter(_F.MaxFilter(15)))
    img.paste(Image.new("RGB",(WW,WH),(128,84,48)),(0,0),mask.filter(_F.MaxFilter(7)))
    # isi lorong: gradasi hangat, atap berbayang, lantai terang
    isi=Image.new("RGB",(WW,WH)); idr=ImageDraw.Draw(isi,"RGBA")
    for y in range(WH):
        # pola berulang per ruang: gelap di atas, terang di tengah-bawah
        ph=((y-320)%430)/430
        c=lcol((176,118,70),(246,206,146),math.sin(ph*math.pi)**0.8)
        idr.line([(0,y),(WW,y)],fill=c)
    for _ in range(12000):  # tekstur dinding dalam
        x,y=rnd.uniform(0,WW),rnd.uniform(330,WH); r=rnd.uniform(1.4,5.2)
        c=rnd.choice([(198,146,92),(160,106,62),(232,182,122),(140,92,54)])
        idr.ellipse([x-r,y-r*0.7,x+r,y+r*0.7],fill=c+(rnd.randint(60,150),))
    for _ in range(420):  # kerikil dinding/lantai lorong
        x,y=rnd.uniform(0,WW),rnd.uniform(350,WH); r=rnd.uniform(4,13)
        base=rnd.choice([(168,140,112),(146,118,92),(186,158,124)])
        idr.ellipse([x-r+2,y-r*0.6+3,x+r+2,y+r*0.6+3],fill=(96,64,38,110))
        idr.ellipse([x-r,y-r*0.6,x+r,y+r*0.6],fill=base+(220,))
        idr.ellipse([x-r*0.55,y-r*0.42,x+r*0.2,y-r*0.05],fill=lcol(base,(255,240,210),0.4)+(140,))
    for _ in range(46):  # retakan halus dinding lorong
        x,y=rnd.uniform(0,WW),rnd.uniform(420,WH); ang=rnd.uniform(0,6.28); pts=[(x,y)]
        for i in range(rnd.randint(3,7)):
            ang+=rnd.uniform(-0.8,0.8); x+=math.cos(ang)*rnd.uniform(14,36); y+=math.sin(ang)*rnd.uniform(8,24)
            pts.append((x,y))
        idr.line(pts,fill=(120,78,46,130),width=3,joint="curve")
    img.paste(isi,(0,0),mask)
    d=ImageDraw.Draw(img,"RGBA")
    # bayangan dalam di tepi atas lorong + sorotan lantai bawah tiap ruang
    tepi=Image.new("L",(WW,WH),0)
    tepi.paste(mask,(0,0))
    from PIL import ImageChops
    cincin=ImageChops.subtract(mask,mask.filter(_F.MinFilter(17)))
    bayang=Image.new("RGBA",(WW,WH),(70,42,24,150))
    img.paste(bayang,(0,0),ImageChops.multiply(cincin,Image.new("L",(WW,WH),170)))
    d=ImageDraw.Draw(img,"RGBA")
    for cx,cy,rx,ry in ruang:
        d.ellipse([cx-rx*0.86,cy+ry*0.38,cx+rx*0.86,cy+ry*0.98],fill=(255,228,175,72))
        d.arc([cx-rx*0.92,cy-ry*0.94,cx+rx*0.92,cy+ry*0.55],start=195,end=345,fill=(96,60,34,120),width=13)
    # pijakan tangga di lorong pintu masuk
    for i in range(9):
        tt=i/8; x=800-math.sin(tt*2.4)*42; y=430+tt*520
        d.line([(x-42,y),(x+42,y+8)],fill=(140,92,54,170),width=9)
        d.line([(x-42,y-5),(x+42,y+3)],fill=(255,226,170,130),width=4)

    # ---------- lantai jalan utama: jalur aus, jejak, butiran ----------
    d.rounded_rectangle([48,1292,1552,1412],radius=52,fill=(240,196,132,255))
    d.rounded_rectangle([48,1292,1552,1346],radius=26,fill=(248,214,156,255))
    d.line([(70,1300),(1530,1300)],fill=(255,238,196,255),width=7)
    d.line([(70,1402),(1530,1402)],fill=(150,100,58,160),width=8)
    for _ in range(2400):
        x,y=rnd.uniform(60,1540),rnd.uniform(1302,1404); r=rnd.uniform(1.4,4.6)
        c=rnd.choice([(214,164,104),(184,132,80),(252,226,176),(164,112,66)])
        d.ellipse([x-r,y-r*0.65,x+r,y+r*0.65],fill=c+(rnd.randint(80,180),))
    for i in range(34):  # jejak kaki semut berpasangan sepanjang jalan
        x=95+i*43+rnd.uniform(-7,7)
        for sgn in (-1,1):
            y=1336+sgn*17+math.sin(i*1.7)*5
            d.ellipse([x-8,y-4,x+8,y+4],fill=(158,106,60,165))
            d.line([(x-14,y+sgn*7),(x+14,y+sgn*7)],fill=(158,106,60,90),width=3)
    for _ in range(90):  # kerikil & remah di jalan
        x,y=rnd.uniform(70,1530),rnd.uniform(1310,1396); r=rnd.uniform(4,11)
        base=rnd.choice([(176,150,120),(150,122,94),(198,170,132)])
        d.ellipse([x-r+2,y-r*0.55+3,x+r+2,y+r*0.55+3],fill=(120,80,46,110))
        d.ellipse([x-r,y-r*0.55,x+r,y+r*0.55],fill=base+(235,))
        d.ellipse([x-r*0.5,y-r*0.4,x+r*0.2,y],fill=lcol(base,(255,244,218),0.4)+(150,))
    # lantai ruang lain: jalur aus + jejak
    for cx,cy,rx,ry in ruang[1:]:
        fy=cy+ry*0.62
        d.rounded_rectangle([cx-rx*0.82,fy,cx+rx*0.82,fy+44],radius=20,fill=(242,202,140,190))
        for i in range(12):
            x=cx-rx*0.72+i*rx*0.13
            d.ellipse([x-7,fy+14,x+7,fy+21],fill=(158,106,60,150))
            d.ellipse([x+12,fy+28,x+26,fy+35],fill=(158,106,60,130))

    # ---------- isi ruang terbaca ----------
    # ruang telur kiri bawah: tumpukan telur + larva, tidak berbaris rapi
    for i in range(26):
        x=min(575,max(145,360+rnd.gauss(0,125))); y=min(1845,max(1615,1745+rnd.gauss(0,44))); r=rnd.uniform(20,34)
        d.ellipse([x-r+3,y-r*0.8+5,x+r+3,y+r*0.8+5],fill=(150,112,70,120))
        d.ellipse([x-r,y-r*0.82,x+r,y+r*0.82],fill=(253,246,224,255),outline=(214,194,154,255),width=3)
        d.ellipse([x-r*0.55,y-r*0.6,x+r*0.1,y-r*0.08],fill=(255,255,246,220))
    for i in range(8):  # larva melengkung
        x=250+i*34+rnd.uniform(-8,8); y=1852+rnd.uniform(-10,10)
        d.arc([x-24,y-16,x+24,y+20],start=200,end=520,fill=(250,236,204,255),width=13)
    # ruang makanan kanan atas: biji, daun, remah
    for i in range(30):
        x=min(1455,max(1045,1250+rnd.gauss(0,135))); y=min(845,max(665,782+rnd.gauss(0,40))); r=rnd.uniform(13,26)
        c=rnd.choice([(122,192,82),(96,168,66),(214,178,92),(188,146,70)])
        d.ellipse([x-r,y-r*0.68,x+r,y+r*0.68],fill=c+(255,),outline=lcol(c,(40,60,30),0.35)+(255,),width=3)
        d.line([(x-r*0.7,y),(x+r*0.7,y)],fill=lcol(c,(255,255,230),0.35)+(180,),width=3)
    # ruang ratu kanan bawah: alas daun
    for i in range(16):
        x=min(1490,max(990,1240+rnd.gauss(0,155))); y=min(1860,max(1755,1812+rnd.gauss(0,28))); r=rnd.uniform(34,62)
        d.polygon([(x-r,y),(x-r*0.3,y-r*0.42),(x+r*0.5,y-r*0.3),(x+r,y+4),(x+r*0.2,y+r*0.34),(x-r*0.5,y+r*0.3)],
                  fill=rnd.choice([(104,176,78),(84,154,62),(128,196,92)])+(235,))
    # ruang bawah: gudang biji + jamur kecil
    for i in range(24):
        x=min(1160,max(440,800+rnd.gauss(0,210))); y=min(2215,max(2055,2135+rnd.gauss(0,38))); r=rnd.uniform(12,24)
        c=rnd.choice([(220,186,100),(198,158,78),(236,206,128)])
        d.ellipse([x-r,y-r*0.66,x+r,y+r*0.66],fill=c+(255,),outline=(160,122,62,255),width=3)
    for i in range(12):
        x=520+i*46+rnd.uniform(-10,10); y=1992+rnd.uniform(-8,14)
        d.line([(x,y),(x,y-26)],fill=(240,228,200,255),width=8)
        d.pieslice([x-20,y-46,x+20,y-8],start=180,end=360,fill=(222,196,160,255))
    # ujung akar menggantung di atap beberapa ruang
    for cx,cy,rx,ry in ruang[1:]:
        for i in range(5):
            x=cx+rnd.uniform(-rx*0.7,rx*0.7); y=cy-ry+rnd.uniform(6,36); ln=rnd.uniform(36,96)
            d.line([(x,y),(x+rnd.uniform(-16,16),y+ln)],fill=(110,76,44,210),width=5,joint="curve")
            d.line([(x,y+ln*0.55),(x+rnd.uniform(-30,30),y+ln*0.55+26)],fill=(150,108,66,170),width=3)
    img=img.filter(ImageFilter.GaussianBlur(0.7))
    return img


DUNIA=buat_dunia()
FLOOR=1302  # y lantai dunia

# ---------- semut sprite kode sendiri ----------
def gambar_semut(d,cx,cy,skala,arah=1,langkah=0.0,tidur=0.0,bawa=False,ratu=False):
    """cy = garis kaki menapak. Badan duluan, kaki/antena menyusul (fase tertinggal)."""
    s=skala
    oranye=(232,116,40); gelap=(150,64,24); abu=(128,128,132); abu_g=(92,92,98)
    badan=lcol(oranye,abu,tidur); gel=lcol(gelap,abu_g,tidur)
    goyang=math.sin(langkah*2)*4*s*(1-tidur)
    tunduk=10*s*tidur
    # bayangan menapak
    d.ellipse([cx-95*s,cy-8*s,cx+95*s,cy+14*s],fill=(90,55,30,110))
    # kaki 6, fase tertinggal dari badan
    pangkal=[(-30,-58),(0,-62),(30,-58)]
    for i,(px,py) in enumerate(pangkal):
        for sisi in (0,1):
            fase=langkah+ (i*2.1) + sisi*math.pi - 0.55  # kaki terlambat
            ayun=math.sin(fase)*26*s*(1-tidur)
            angkat=max(0,math.cos(fase))*14*s*(1-tidur)
            kx=cx+arah*(px+(i-1)*34)*s; ky=cy+py*s+goyang*0.3
            lututx=kx+arah*22*s; lututy=ky-34*s
            kakix=kx+arah*(14*s)+ayun; kakiy=cy-angkat
            col=gel if sisi==0 else lcol(gel,(60,40,30),0.35)
            d.line([(kx,ky),(lututx,lututy),(kakix,kakiy)],fill=col,width=max(3,int(9*s)),joint="curve")
            d.ellipse([kakix-6*s,kakiy-4*s,kakix+8*s,kakiy+4*s],fill=col)
    by=cy-78*s+goyang+tunduk  # pusat badan
    # perut besar belakang (menyatu, tanpa garis potong)
    ax=cx-arah*78*s
    d.ellipse([ax-72*s,by-52*s,ax+72*s,by+52*s],fill=badan)
    d.ellipse([ax-72*s,by-52*s,ax+20*s,by+30*s],fill=lcol(badan,(255,190,120),0.35*(1-tidur)))
    for i in range(3):  # garis ruas perut lembut
        x=ax-arah*(38-i*30)*s
        d.arc([x-16*s,by-46*s,x+16*s,by+46*s],start=300,end=60,fill=gel,width=max(2,int(5*s)))
    # dada tengah menyatu ke perut & kepala
    d.ellipse([cx-38*s,by-40*s,cx+38*s,by+40*s],fill=badan)
    # kepala
    hx=cx+arah*66*s; hy=by-14*s+tunduk*0.7
    d.ellipse([hx-42*s,hy-40*s,hx+42*s,hy+40*s],fill=badan)
    d.ellipse([hx-42*s,hy-40*s,hx+6*s,hy+8*s],fill=lcol(badan,(255,190,120),0.30*(1-tidur)))
    # antena: tegak -> melipat saat tidur, terlambat dari badan
    lipat=ease(clamp(tidur*1.15-0.1))
    for sgn in (-1,1):
        bx=hx+arah*18*s; byy=hy-34*s
        tegak=(bx+arah*(30+sgn*10)*s, byy-58*s)
        rebah=(bx+arah*(58+sgn*16)*s, byy+6*s)
        mx,my=lerp(tegak[0],rebah[0],lipat),lerp(tegak[1],rebah[1],lipat)
        ujung=(mx+arah*26*s,my+(14 if lipat>0.5 else -16)*s)
        d.line([(bx,byy),(mx,my),(ujung[0],ujung[1])],fill=gel,width=max(3,int(7*s)),joint="curve")
        d.ellipse([ujung[0]-7*s,ujung[1]-7*s,ujung[0]+7*s,ujung[1]+7*s],fill=gel)
    # mata: terbuka -> garis tidur
    ex=hx+arah*16*s; ey=hy-8*s
    if tidur<0.6:
        d.ellipse([ex-9*s,ey-11*s,ex+9*s,ey+11*s],fill=(40,22,14))
        d.ellipse([ex-2*s,ey-7*s,ex+5*s,ey],fill=(255,255,255))
    else:
        d.arc([ex-11*s,ey-8*s,ex+11*s,ey+10*s],start=15,end=165,fill=(40,22,14),width=max(2,int(5*s)))
    # mulut kecil + pipi
    d.arc([hx+arah*22*s-10*s,hy+8*s,hx+arah*22*s+12*s,hy+24*s],start=20,end=140,fill=gel,width=max(2,int(4*s)))
    if ratu:
        d.polygon([(hx-20*s,hy-38*s),(hx-8*s,hy-66*s),(hx+4*s,hy-40*s),(hx+16*s,hy-66*s),(hx+26*s,hy-36*s)],fill=(250,200,60))
    if bawa:
        # daun makanan di atas kepala, tangkai ke mulut (tergenggam)
        lx,ly=hx+arah*30*s,hy-105*s
        d.line([(hx+arah*34*s,hy+14*s),(lx,ly+34*s)],fill=(70,140,55),width=max(3,int(7*s)))
        d.polygon([(lx-62*s,ly+26*s),(lx-30*s,ly-30*s),(lx+28*s,ly-38*s),(lx+64*s,ly-6*s),(lx+30*s,ly+30*s),(lx-28*s,ly+34*s)],fill=(96,190,74),outline=(64,150,50))
        d.line([(lx-54*s,ly+22*s),(lx+56*s,ly-8*s)],fill=(64,150,50),width=max(2,int(4*s)))
    return hx,hy

def font(sz): return ImageFont.truetype(FONT,sz)

def teks_tengah(d,y,txt,sz,fill=(255,255,255),outline=(30,18,10),ow=6):
    f=font(sz); bb=d.textbbox((0,0),txt,font=f); w=bb[2]-bb[0]
    d.text(((W-w)/2-bb[0],y),txt,font=f,fill=fill,stroke_width=ow,stroke_fill=outline)

def frame(t):
    # --- kejadian pas kata ---
    t_tidur=T['tidur']; t_label=T['satu']; t_senggol=T['disenggol']
    # semut utama jalan kiri->tengah, berhenti pas kata "tidur"
    jalan=ease(clamp(t/t_tidur))
    mx=lerp(430,800,jalan)
    langkah=t*9 if t<t_tidur else t_tidur*9
    tidur=ease(clamp((t-t_tidur)/0.55))
    bawa=t<t_tidur+0.15
    # semut penyenggol masuk dari kiri, menyenggol pas kata "disenggol", lanjut jalan
    if t<t_senggol-0.75: sx=lerp(60,425,ease(clamp((t-(t_senggol-1.6))/0.85)))
    elif t<t_senggol: sx=lerp(425,515,ease(clamp((t-(t_senggol-0.75))/0.75)))
    else: sx=lerp(515,1320,ease(clamp((t-t_senggol)/1.15)))
    s_langkah=t*10
    # goyangan kecil saat disenggol, tapi tetap tidur (tanpa reaksi bangun)
    senggol=math.exp(-((t-t_senggol)/0.16)**2)*10 if t>=t_senggol else 0

    # --- kamera geser-zoom tanpa potong ---
    cam_x=lerp(620,800,ease(clamp(t/2.2)))       # geser mengikuti ke lorong tengah
    cam_y=lerp(1050,1180,ease(clamp(t/2.6)))
    lebar=lerp(1020,730,ease(clamp(t/3.2)))      # zoom masuk perlahan
    tinggi=lebar*H/W
    x0=clamp(cam_x-lebar/2,0,WW-lebar); y0=clamp(cam_y-tinggi/2,0,WH-tinggi)
    img=DUNIA.crop((int(x0),int(y0),int(x0+lebar),int(y0+tinggi))).resize((W,H),Image.LANCZOS)
    d=ImageDraw.Draw(img,"RGBA")
    k=W/lebar
    def P(x,y): return ((x-x0)*k,(y-y0)*k)
    # semut latar digandakan di ruang lain
    for i,(bx,by,sk,ar,ph) in enumerate([(330,905,0.42,1,0),(1250,875,0.42,-1,2),(1240,1825,0.5,1,4),(800,2210,0.55,-1,1)]):
        xx=bx+math.sin(t*0.9+ph)*130*ar
        px,py=P(xx,by); gambar_semut(d,px,py,sk*k,arah=ar,langkah=t*8+ph)
    # ratu besar di ruang kanan bawah (sebagian terlihat)
    px,py=P(1180,1825); gambar_semut(d,px,py,0.8*k,arah=-1,langkah=t*3,ratu=True)
    # jejak titik jalur semut utama
    for i in range(9):
        xx=430+i*42
        if xx<mx-60:
            px,py=P(xx,FLOOR+26); r=5*k
            d.ellipse([px-r,py-r,px+r,py+r],fill=(160,105,60,170))
    # daun diletakkan di samping saat tidur
    if not bawa:
        px,py=P(mx+150,FLOOR-6)
        d.ellipse([px-52*k,py-26*k,px+52*k,py+20*k],fill=(96,190,74),outline=(64,150,50),width=3)
    # penyenggol di belakang, lalu utama di depan
    px,py=P(sx,FLOOR); gambar_semut(d,px,py,1.02*k,arah=1,langkah=s_langkah)
    px,py=P(mx+senggol,FLOOR); hx,hy=gambar_semut(d,px,py,1.18*k,arah=1,langkah=langkah,tidur=tidur,bawa=bawa)
    # gelembung tidur Z membesar bergantian
    if tidur>0.5:
        for i in range(3):
            ph=((t*0.55)+i/3)%1.0
            zx=hx+40*k+ph*55*k; zy=hy-70*k-ph*95*k; sz=int((26+ph*30)*k)
            d.text((zx,zy),"Z",font=font(max(14,sz)),fill=(255,255,255,int(230*(1-ph))),
                   stroke_width=4,stroke_fill=(70,90,140,int(230*(1-ph))))
    # label angka muncul pas kata "satu"
    if t>=t_label:
        pop=ease(clamp((t-t_label)/0.22)); skala=0.6+0.4*pop
        lw,lh=250*skala,104*skala; lx,ly=W/2-lw/2,150
        d.rounded_rectangle([lx,ly,lx+lw,ly+lh],radius=int(20*skala),fill=(255,248,225),outline=(150,100,55),width=5)
        teks_tengah(d,ly+lh/2-34*skala,"1 MENIT",int(58*skala),fill=(120,64,24),outline=(255,248,225),ow=2)
    # subtitle frasa terbakar pas ucapan
    frasa=[(T['semut'],T['tidur'],"Semut ini"),(T['tidur'],T['satu'],"tidur cuma"),
           (T['satu'],T['disenggol'],"satu menit"),(T['disenggol'],T['nggak'],"Disenggol pun"),
           (T['nggak'],T['selesai']+0.25,"nggak bangun")]
    for a,b,txt in frasa:
        if a<=t<b: teks_tengah(d,H-190,txt,54)
    return img

def buat_musik(path):
    sr=44100; n=int(sr*DUR); data=bytearray()
    nada=[(0.0,523.25),(0.6,659.25),(1.2,783.99),(1.8,659.25),(2.4,587.33),(3.0,523.25),(3.6,440.0),(4.2,523.25)]
    for i in range(n):
        tt=i/sr; v=0.0
        for st,f in nada:
            if tt>=st:
                dt=tt-st; v+=0.16*math.exp(-dt*3.2)*math.sin(2*math.pi*f*dt)
                v+=0.05*math.exp(-dt*3.2)*math.sin(2*math.pi*f*2*dt)
        v*=min(1,tt/0.2)*min(1,(DUR-tt)/0.4)
        data+=struct.pack("<h",int(max(-1,min(1,v))*32767))
    with wave.open(path,"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(bytes(data))

def main():
    mode=sys.argv[1] if len(sys.argv)>1 else "render"
    here=os.path.dirname(os.path.abspath(__file__))
    if mode=="sheet":
        ts=[0.4,1.0,1.7,2.4,3.1,4.3]
        sheet=Image.new("RGB",(W//2*3,H//2*2),(20,20,20))
        for i,t in enumerate(ts):
            f=frame(t).resize((W//2,H//2))
            sheet.paste(f,((i%3)*(W//2),(i//3)*(H//2)))
            dd=ImageDraw.Draw(sheet); dd.text(((i%3)*(W//2)+12,(i//3)*(H//2)+10),f"{t:.1f}s",font=font(30),fill=(255,255,0),stroke_width=3,stroke_fill=(0,0,0))
        sheet.save(os.path.join(here,"sheet-uji-semut-v2-cek.jpg"),quality=88)
        print("sheet ok"); return
    buat_musik(os.path.join(here,"musik-semut.wav"))
    vo=os.path.join(here,"vo-semut.wav")
    out=os.path.join(here,"uji-semut-5detik-v2.mp4")
    cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
         "-r",str(FPS),"-i","-",
         "-i",vo,"-i",os.path.join(here,"musik-semut.wav"),
         "-filter_complex",
         f"[1:a]adelay={int(VO_OFF*1000)}|{int(VO_OFF*1000)},apad,atrim=0:{DUR},volume=1.0[vo];"
         f"[2:a]atrim=0:{DUR},volume=0.55[mu];[vo][mu]amix=inputs=2:duration=first:normalize=0,"
         f"loudnorm=I=-16:TP=-1.5:LRA=11[a]",
         "-map","0:v","-map","[a]","-t",str(DUR),
         "-c:v","libx264","-pix_fmt","yuv420p","-crf","19","-preset","medium",
         "-c:a","aac","-b:a","160k","-ar","44100","-ac","2",out]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(int(FPS*DUR)):
        p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()
    print("render",out,p.returncode)

if __name__=="__main__":
    main()
