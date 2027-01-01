#!/usr/bin/env python3
"""Uji 5 detik v4 semut lain bergerak leluasa Shorts fakta semut, aset kode sendiri (bukan salinan channel referensi).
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
        c=lcol((104,66,40),(214,158,102),math.sin(ph*math.pi)**0.85)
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
    d.rounded_rectangle([48,1292,1552,1412],radius=52,fill=(222,172,112,255))
    d.rounded_rectangle([48,1292,1552,1346],radius=26,fill=(236,192,134,255))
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
    # ---------- v3: detail SEMUANYA (gradasi, cahaya, tekstur halus) ----------
    # cahaya hangat membulat di tiap ruang + langit-langit gelap (di dalam topeng lorong)
    cahaya=Image.new("RGBA",(WW,WH),(0,0,0,0)); cd=ImageDraw.Draw(cahaya,"RGBA")
    for cx,cy,rx,ry in ruang:
        for i in range(12,0,-1):
            f=i/12
            cd.ellipse([cx-rx*f,cy-ry*f*0.92,cx+rx*f,cy+ry*f],
                       fill=(255,214,150,int(13*(1-f)+4)))
        # pita gelap langit-langit ruang
        cd.pieslice([cx-rx,cy-ry,cx+rx,cy+ry*0.55],start=180,end=360,fill=(58,34,20,86))
        cd.arc([cx-rx*0.97,cy-ry*0.97,cx+rx*0.97,cy+ry*0.6],start=185,end=355,fill=(40,24,14,150),width=10)
    img.paste(Image.alpha_composite(img.convert("RGBA"),Image.composite(cahaya,Image.new("RGBA",(WW,WH),(0,0,0,0)),mask)).convert("RGB"),(0,0))
    d=ImageDraw.Draw(img,"RGBA")
    # berkas cahaya hangat dari pintu masuk turun ke lorong tengah
    berkas=Image.new("RGBA",(WW,WH),(0,0,0,0)); bd=ImageDraw.Draw(berkas,"RGBA")
    bd.polygon([(742,352),(858,352),(1010,1180),(610,1180)],fill=(255,226,160,52))
    bd.polygon([(772,352),(828,352),(920,1180),(700,1180)],fill=(255,240,190,58))
    berkas=berkas.filter(ImageFilter.GaussianBlur(26))
    img.paste(Image.alpha_composite(img.convert("RGBA"),Image.composite(berkas,Image.new("RGBA",(WW,WH),(0,0,0,0)),mask)).convert("RGB"),(0,0))
    d=ImageDraw.Draw(img,"RGBA")
    # tekstur tanah super halus: bintik terang/gelap rapat di seluruh penampang
    for _ in range(26000):
        x,y=rnd.uniform(0,WW),rnd.uniform(330,WH); r=rnd.uniform(0.9,3.0)
        c=rnd.choice([(196,146,96),(66,42,26),(224,176,122),(88,56,34)])
        d.ellipse([x-r,y-r*0.7,x+r,y+r*0.7],fill=c+(rnd.randint(36,105),))
    # batu besar bergradasi + lumut di tanah
    for _ in range(90):
        x,y=rnd.uniform(30,WW-30),rnd.uniform(430,WH-30); r=rnd.uniform(16,44)
        if mask.getpixel((int(x),int(y)))>0: continue
        base=rnd.choice([(142,124,104),(120,104,88),(158,136,110)])
        d.ellipse([x-r+4,y-r*0.6+6,x+r+4,y+r*0.6+6],fill=(36,22,14,130))
        d.ellipse([x-r,y-r*0.62,x+r,y+r*0.62],fill=lcol(base,(60,44,32),0.35)+(255,))
        d.ellipse([x-r*0.92,y-r*0.58,x+r*0.86,y+r*0.44],fill=base+(255,))
        d.ellipse([x-r*0.62,y-r*0.5,x+r*0.28,y-r*0.02],fill=lcol(base,(255,244,220),0.42)+(170,))
        for _ in range(7):
            mx,my=x+rnd.uniform(-r*0.7,r*0.7),y+rnd.uniform(-r*0.4,r*0.2)
            d.ellipse([mx-6,my-3,mx+6,my+3],fill=(96,140,72,150))
    # akar tambahan berambut lebat menembus dinding ruang
    for cx,cy,rx,ry in ruang[1:]:
        for i in range(9):
            x=cx+rnd.uniform(-rx*0.85,rx*0.85); y=cy-ry+rnd.uniform(2,30); ln=rnd.uniform(50,150)
            pts=[(x,y)]
            for j in range(4):
                x+=rnd.uniform(-14,14); y+=ln/4; pts.append((x,y))
            d.line(pts,fill=(104,70,40,225),width=rnd.randint(3,6),joint="curve")
            for px,py in pts[1:]:
                for sgn in (-1,1):
                    d.line([(px,py),(px+sgn*rnd.uniform(12,30),py+rnd.uniform(10,26))],fill=(168,128,84,140),width=2)
    # ---------- permukaan v3: langit, rumput berhelai, bunga, daun ----------
    # sinar matahari + awan berbayang
    for i in range(12):
        a=i/12*2*math.pi
        d.line([(180+math.cos(a)*66,105+math.sin(a)*66),(180+math.cos(a)*96,105+math.sin(a)*96)],
               fill=(255,226,130,190),width=7)
    d.ellipse([140,65,220,145],fill=(255,236,170,255))
    d.ellipse([156,76,206,118],fill=(255,250,214,255))
    for cx,cy,s in [(520,95,1.0),(1120,70,1.25),(1420,140,0.8)]:
        for dx,dy,r in [(-95,26,58),(-35,-4,76),(45,2,66),(105,28,50)]:
            d.ellipse([cx+dx*s-r*s,cy+dy*s-r*0.5*s,cx+dx*s+r*s,cy+dy*s+r*0.62*s],fill=(196,222,238,190))
        for dx,dy,r in [(-95,14,58),(-35,-16,76),(45,-10,66),(105,16,50)]:
            d.ellipse([cx+dx*s-r*s,cy+dy*s-r*0.55*s,cx+dx*s+r*s,cy+dy*s+r*0.55*s],fill=(255,255,255,235))
    # helai rumput meruncing berlapis warna (depan lebih gelap/terang)
    for lapis,(ybase,hmin,hmax,cols,jml) in enumerate([
            (344,40,110,[(44,116,36),(58,140,44)],900),
            (352,54,138,[(66,164,50),(88,188,62),(110,206,76)],900)]):
        for _ in range(jml):
            x=rnd.uniform(-10,WW+10); h=rnd.uniform(hmin,hmax); lean=rnd.uniform(-30,30); w=rnd.uniform(4,8)
            c=rnd.choice(cols)
            d.polygon([(x-w,ybase),(x+w,ybase),(x+lean*0.55,ybase-h*0.62),(x+lean,ybase-h)],
                      fill=c+(255,))
            d.line([(x,ybase-6),(x+lean,ybase-h)],fill=lcol(c,(230,255,190),0.4)+(200,),width=2)
    # bunga berdetail: tangkai, daun kecil, kelopak bergradasi, putik
    for _ in range(38):
        x=rnd.uniform(24,WW-24); y=rnd.uniform(238,318); c=rnd.choice([(255,205,80),(255,142,168),(255,255,255),(196,158,255),(255,160,90)])
        d.line([(x,344),(x+rnd.uniform(-8,8),y+10)],fill=(58,140,48,255),width=4)
        d.polygon([(x,330),(x-22,318),(x-4,308)],fill=(74,168,56,255))
        d.polygon([(x,336),(x+22,326),(x+4,314)],fill=(88,188,66,255))
        for a in range(6):
            px,py=x+math.cos(a*1.047)*11,y+math.sin(a*1.047)*10
            d.ellipse([px-9,py-8,px+9,py+8],fill=lcol(c,(160,90,90),0.25)+(255,))
            d.ellipse([px-6,py-6,px+5,py+4],fill=c+(255,))
        d.ellipse([x-7,y-7,x+7,y+7],fill=(255,176,36,255))
        for _ in range(7):
            px,py=x+rnd.uniform(-4,4),y+rnd.uniform(-4,4)
            d.ellipse([px-1.6,py-1.6,px+1.6,py+1.6],fill=(196,120,20,255))
    # daun permukaan berurat + batu berlumut
    for _ in range(26):
        x,y=rnd.uniform(30,WW-30),rnd.uniform(316,356); s=rnd.uniform(0.34,0.6)
        _daun_detail(d,x,y,s,arah=rnd.choice([-1,1]),sudut=rnd.uniform(-0.5,0.2))
    # ---------- isi ruang v3: telur, biji, jamur, alas ratu berdetail ----------
    # telur: bayangan + kilau + bintik, larva beruas
    for i in range(18):
        x=min(560,max(165,360+rnd.gauss(0,105))); y=min(1832,max(1635,1738+rnd.gauss(0,38))); r=rnd.uniform(17,29)
        d.ellipse([x-r+3,y+r*0.45,x+r+3,y+r*0.95],fill=(140,104,64,130))
        _grad_ellipse(d,[x-r,y-r*0.85,x+r,y+r*0.85],(252,244,220),(255,255,248),(216,196,156))
        for _ in range(5):
            px,py=x+rnd.uniform(-r*0.6,r*0.6),y+rnd.uniform(-r*0.5,r*0.5)
            d.ellipse([px-2,py-1.4,px+2,py+1.4],fill=(226,208,170,170))
    for i in range(7):
        x=258+i*36+rnd.uniform(-7,7); y=1856+rnd.uniform(-8,8)
        for j in range(5):
            r=13-j*1.6
            d.ellipse([x+j*11-r,y-r*0.8,x+j*11+r,y+r*0.8],fill=(250,238,208,255),outline=(220,200,164,255),width=2)
    # biji makanan bergaris + daun makanan berurat di ruang kanan atas & gudang
    for (ccx,ccy,sx,sy) in [(1250,782,150,44),(800,2135,230,42)]:
        for i in range(20):
            x=ccx+rnd.gauss(0,sx*0.62); y=ccy+rnd.gauss(0,sy*0.6); r=rnd.uniform(13,25)
            c=rnd.choice([(226,192,104),(204,164,82),(240,212,134),(186,146,72)])
            d.ellipse([x-r+2,y+r*0.3,x+r+2,y+r*0.78],fill=(130,96,54,120))
            _grad_ellipse(d,[x-r,y-r*0.68,x+r,y+r*0.68],c,lcol(c,(255,250,225),0.55),lcol(c,(120,84,40),0.4))
            d.arc([x-r*0.7,y-r*0.55,x+r*0.7,y+r*0.55],start=200,end=340,fill=lcol(c,(120,84,40),0.45)+(220,),width=3)
            d.line([(x-r*0.55,y+2),(x+r*0.55,y-2)],fill=lcol(c,(255,252,230),0.5)+(200,),width=3)
        for i in range(5):
            _daun_detail(d,ccx+rnd.gauss(0,sx*0.55),ccy-16+rnd.gauss(0,20),rnd.uniform(0.42,0.62),
                         arah=rnd.choice([-1,1]),sudut=rnd.uniform(-0.45,0.1))
    # jamur berdetail: batang bergradasi, payung berbintik, insang
    for i in range(11):
        x=528+i*46+rnd.uniform(-9,9); y=2004+rnd.uniform(-6,12); s=rnd.uniform(0.8,1.25)
        d.polygon([(x-7*s,y),(x+7*s,y),(x+4*s,y-30*s),(x-4*s,y-30*s)],fill=(238,224,196,255))
        d.line([(x-2*s,y-4),(x-2*s,y-28*s)],fill=(255,250,236,255),width=3)
        d.pieslice([x-24*s,y-56*s,x+24*s,y-14*s],start=180,end=360,fill=(206,164,120,255))
        d.pieslice([x-20*s,y-52*s,x+16*s,y-20*s],start=180,end=330,fill=(232,198,156,255))
        for a in range(-3,4):
            d.line([(x,y-30*s),(x+a*6*s,y-24*s)],fill=(168,128,88,200),width=2)
        for _ in range(6):
            px,py=x+rnd.uniform(-16,16)*s,y-rnd.uniform(36,50)*s
            d.ellipse([px-3,py-2,px+3,py+2],fill=(255,244,220,220))
    # alas daun ratu berurat bertumpuk
    for i in range(9):
        _daun_detail(d,1240+rnd.gauss(0,150),1816+rnd.gauss(0,20),rnd.uniform(0.7,1.05),
                     arah=rnd.choice([-1,1]),sudut=rnd.uniform(-0.28,0.05))
    # remah & butiran berkilau di jalan utama
    for _ in range(500):
        x,y=rnd.uniform(66,1534),rnd.uniform(1306,1400); r=rnd.uniform(1.2,3.4)
        d.ellipse([x-r,y-r*0.6,x+r,y+r*0.6],fill=rnd.choice([(255,240,200),(196,148,92),(164,114,68)])+(rnd.randint(90,200),))
    # vignette lembut tepi dunia (kedalaman lukisan)
    vig=Image.new("L",(WW,WH),0); vd=ImageDraw.Draw(vig)
    vd.ellipse([-WW*0.32,-WH*0.18,WW*1.32,WH*1.12],fill=255)
    vig=vig.filter(ImageFilter.GaussianBlur(190))
    gelap=Image.new("RGB",(WW,WH),(30,18,10))
    img=Image.composite(img,Image.blend(img,gelap,0.55),vig)
    img=img.filter(ImageFilter.GaussianBlur(0.55))
    return img

# (return lama di bawah tidak terjangkau)
    img=img
    return img


FLOOR=1302  # y lantai dunia

# ---------- semut sprite kode sendiri v3: beruas bergradasi ----------
def _grad_ellipse(d,box,base,hi,lo,tidur=0.0):
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0
    d.ellipse(box,fill=lo)
    d.ellipse([x0+w*0.04,y0+h*0.05,x1-w*0.03,y1-h*0.10],fill=base)
    d.ellipse([x0+w*0.13,y0+h*0.10,x0+w*0.72,y0+h*0.58],fill=hi)
    d.ellipse([x0+w*0.24,y0+h*0.14,x0+w*0.58,y0+h*0.38],fill=lcol(hi,(255,235,205),0.45*(1-tidur)))

def _daun_detail(d,cx,cy,s,arah=1,sudut=-0.35,tidur=0.0):
    """Daun berurat: bentuk runcing, gradasi lapis, urat tengah + urat samping, gerigi."""
    ca,sa=math.cos(sudut),math.sin(sudut)
    def T(x,y): return (cx+arah*(x*ca-y*sa)*s, cy+(x*sa+y*ca)*s)
    # bayangan daun
    pts=[T(-78+6,10),T(-34,-34+6),T(28,-44+6),T(82,-8+6),T(34,34+6),T(-38,38+6)]
    d.polygon(pts,fill=(52,74,34,120))
    # badan daun berlapis gradasi (gelap tepi -> terang tengah)
    for shrink,col in [(0,(38,102,40)),(7,(54,132,48)),(15,(76,162,58)),(24,(102,188,72))]:
        pts=[T(-78+shrink,6),T(-36,-36+shrink*0.7),T(26,-46+shrink*0.8),T(84-shrink,-8),
             T(36,34-shrink*0.7),T(-36,38-shrink*0.7)]
        d.polygon(pts,fill=col)
    # gerigi tepi atas
    for i in range(9):
        x=-58+i*16; y=-30+abs(i-4)*3.2
        d.line([T(x,y),T(x+7,y-9)],fill=(46,118,44),width=max(2,int(3*s)))
    # urat tengah melengkung + urat samping
    tengah=[T(-72,8),T(-30,-2),T(18,-6),T(78,-8)]
    d.line(tengah,fill=(188,226,150),width=max(2,int(5*s)),joint="curve")
    for i,x in enumerate(range(-52,64,16)):
        y=-2-i*0.7
        d.line([T(x,y),T(x+13,y-24+abs(i-3)*2)],fill=(168,212,132),width=max(1,int(3*s)))
        d.line([T(x,y),T(x+13,y+22-abs(i-3)*2)],fill=(148,196,114),width=max(1,int(3*s)))
    # kilau + bintik daun
    d.line([T(-40,-20),T(8,-30),T(46,-24)],fill=(214,242,184),width=max(2,int(4*s)),joint="curve")
    rnd=random.Random(7)
    for _ in range(26):
        x,y=rnd.uniform(-58,62),rnd.uniform(-26,26)
        px,py=T(x,y); r=rnd.uniform(1.2,3.2)*s
        d.ellipse([px-r,py-r,px+r,py+r],fill=(58,138,50,130))
    return T(-78,8)

def gambar_semut(d,cx,cy,skala,arah=1,langkah=0.0,tidur=0.0,bawa=False,ratu=False,biji=False):
    """cy = garis kaki menapak. Badan duluan, kaki/antena menyusul (fase tertinggal).
    v3: perut beruas gelap bergradasi, petiole, dada memanjang, kepala berahang,
    mata majemuk berbinar, antena bersendi berbulu, kaki 3 ruas berbulu."""
    s=skala
    # palet: oranye-cokelat hangat, perut jauh lebih gelap seperti referensi
    kulit=lcol((196,96,44),(122,122,128),tidur)
    kulit_hi=lcol((242,158,88),(168,168,174),tidur)
    kulit_lo=lcol((128,56,26),(84,84,90),tidur)
    perut=lcol((122,58,30),(96,96,102),tidur)
    perut_hi=lcol((196,112,58),(142,142,148),tidur)
    perut_lo=lcol((66,30,18),(58,58,64),tidur)
    gel=lcol((84,40,20),(66,66,72),tidur)
    goyang=math.sin(langkah*2)*3.4*s*(1-tidur)
    tunduk=9*s*tidur
    by=cy-72*s+goyang+tunduk  # pusat dada
    # bayangan lembut menapak (berlapis)
    for rx,al in [(108,42),(88,58),(64,72)]:
        d.ellipse([cx-rx*s,cy-7*s,cx+rx*s,cy+13*s],fill=(46,28,16,al))
    # ---- kaki jauh (belakang badan, lebih gelap) ----
    def kaki(sisi):
        pangkal=[(-26,-46),(2,-50),(30,-46)]
        for i,(px,py) in enumerate(pangkal):
            fase=langkah+i*2.1+sisi*math.pi-0.55
            ayun=math.sin(fase)*24*s*(1-tidur)
            angkat=max(0,math.cos(fase))*13*s*(1-tidur)
            kx=cx+arah*px*s; ky=by+py*s+26*s
            # femur naik ke lutut tinggi, tibia turun panjang, tarsus kecil di tanah
            lututx=kx+arah*(6+(i-1)*16)*s; lututy=ky-40*s
            kakix=kx+arah*((i-1)*30+10)*s+ayun; kakiy=cy-angkat
            col=gel if sisi else lcol(gel,(40,24,16),0.4)
            wdt=max(2,int((7 if sisi else 6)*s))
            d.line([(kx,ky),(lututx,lututy)],fill=col,width=wdt+1,joint="curve")
            d.line([(lututx,lututy),(kakix,kakiy)],fill=col,width=wdt,joint="curve")
            d.ellipse([lututx-5*s,lututy-5*s,lututx+5*s,lututy+5*s],fill=col)  # sendi lutut
            d.line([(kakix,kakiy),(kakix+arah*13*s,kakiy+1*s)],fill=col,width=max(2,int(4*s)))  # tarsus
            # bulu kaki halus
            for tt in (0.3,0.55,0.8):
                hx=lerp(lututx,kakix,tt); hy=lerp(lututy,kakiy,tt)
                d.line([(hx,hy),(hx-arah*7*s,hy-6*s)],fill=col,width=max(1,int(2*s)))
    kaki(0)
    # ---- perut (gaster) tetes beruas, menyatu lewat petiole ----
    ax=cx-arah*(92 if ratu else 80)*s
    prx=(86 if ratu else 70)*s; pry=(58 if ratu else 47)*s
    # bentuk tetes: poligon melengkung runcing di belakang
    pts=[]
    for i in range(25):
        a=i/24*2*math.pi
        taper=1-0.34*max(0,-math.cos(a)*arah*arah) if arah>0 else 1-0.34*max(0,math.cos(a))
        # belakang = sisi berlawanan arah hadap
        belakang=max(0,-math.cos(a)) if arah>0 else max(0,math.cos(a))
        taper=1-0.36*belakang
        pts.append((ax+math.cos(a)*prx, by-4*s+math.sin(a)*pry*taper))
    d.polygon(pts,fill=perut_lo)
    pts2=[(ax+(x-ax)*0.94,by-6*s+(y-by)*0.9) for x,y in pts]
    d.polygon(pts2,fill=perut)
    # kilau atas perut
    d.ellipse([ax-prx*0.72,by-pry*0.92,ax+prx*0.42,by-pry*0.08],fill=perut_hi)
    d.ellipse([ax-prx*0.5,by-pry*0.84,ax+prx*0.1,by-pry*0.42],fill=lcol(perut_hi,(255,226,190),0.32*(1-tidur)))
    # ruas perut: pita melengkung gelap + garis terang tipis
    for i in range(4):
        fx=arah*(44-i*27)*s
        x=ax+fx
        d.arc([x-20*s,by-pry*0.96,x+20*s,by+pry*0.9],start=292,end=68,fill=perut_lo,width=max(2,int(7*s)))
        d.arc([x-14*s,by-pry*0.9,x+26*s,by+pry*0.82],start=300,end=58,fill=lcol(perut_hi,(255,230,200),0.35*(1-tidur)),width=max(1,int(3*s)))
    # bulu halus perut
    rnd=random.Random(3)
    for _ in range(22):
        a=rnd.uniform(2.6,5.6); x=ax+math.cos(a)*prx*0.96; y=by-4*s+math.sin(a)*pry*0.96
        d.line([(x,y),(x-arah*8*s,y-5*s)],fill=perut_lo,width=max(1,int(2*s)))
    # petiole dua ruas kecil penghubung (menyatu, bukan potongan)
    for dx,r in [(-34,11),(-16,9)]:
        px=cx+arah*dx*s
        _grad_ellipse(d,[px-r*s,by-16*s,px+r*s,by+8*s],kulit,kulit_hi,kulit_lo,tidur)
    # ---- dada (thorax) memanjang bergradasi ----
    _grad_ellipse(d,[cx-42*s,by-33*s,cx+44*s,by+29*s],kulit,kulit_hi,kulit_lo,tidur)
    d.arc([cx-24*s,by-34*s,cx+10*s,by+28*s],start=290,end=70,fill=kulit_lo,width=max(2,int(4*s)))
    d.arc([cx+2*s,by-32*s,cx+36*s,by+26*s],start=290,end=70,fill=kulit_lo,width=max(2,int(4*s)))
    # leher pendek menyatu ke kepala
    hx=cx+arah*70*s; hy=by-16*s+tunduk*0.7
    d.line([(cx+arah*34*s,by-8*s),(hx-arah*26*s,hy+6*s)],fill=kulit,width=max(4,int(20*s)))
    # ---- kepala bergradasi + rahang ----
    _grad_ellipse(d,[hx-44*s,hy-42*s,hx+44*s,hy+42*s],kulit,kulit_hi,kulit_lo,tidur)
    # pipi terang + garis tengah kepala
    d.ellipse([hx+arah*2*s-20*s,hy+6*s,hx+arah*2*s+22*s,hy+34*s],fill=lcol(kulit_hi,(255,220,180),0.35*(1-tidur)))
    d.arc([hx-30*s,hy-40*s,hx+30*s,hy+18*s],start=200,end=340,fill=kulit_lo,width=max(1,int(3*s)))
    # rahang (mandibula) dua capit melengkung di depan mulut
    for sgn in (-1,1):
        mx=hx+arah*40*s; my=hy+(16+sgn*7)*s
        ujung=(mx+arah*30*s,my+(10 if sgn>0 else -2)*s)
        d.line([(mx,my),(mx+arah*18*s,my-4*s),ujung],fill=gel,width=max(2,int(6*s)),joint="curve")
        d.polygon([ujung,(ujung[0]-arah*10*s,ujung[1]-5*s),(ujung[0]-arah*4*s,ujung[1]+6*s)],fill=gel)
    # ---- antena bersendi: scape panjang + flagel beruas, melipat saat tidur ----
    lipat=ease(clamp(tidur*1.15-0.1))
    for sgn in (-1,1):
        bx=hx+arah*(14+sgn*7)*s; byy=hy-36*s
        siku_tegak=(bx+arah*(34+sgn*12)*s,byy-52*s)
        siku_rebah=(bx+arah*(52+sgn*14)*s,byy-6*s)
        sx,sy=lerp(siku_tegak[0],siku_rebah[0],lipat),lerp(siku_tegak[1],siku_rebah[1],lipat)
        d.line([(bx,byy),(sx,sy)],fill=gel,width=max(2,int(6*s)),joint="curve")
        d.ellipse([sx-5*s,sy-5*s,sx+5*s,sy+5*s],fill=gel)
        # flagel beruas melengkung dari siku
        # antena hidup: bergoyang mengikuti langkah (tertinggal dari badan), rebah saat tidur
        arah_f=lerp(-0.5,0.55,lipat)+math.sin(langkah*1.35+sgn*1.7)*0.14*(1-tidur)
        px,py=sx,sy
        for i in range(6):
            ang=arah_f+i*0.16*(1-lipat*0.4)
            nx=px+arah*math.cos(ang)*11.5*s; ny=py+math.sin(ang)*11.5*s-3*s*(1-lipat)
            d.line([(px,py),(nx,ny)],fill=gel,width=max(2,int((5-i*0.4)*s)),joint="curve")
            d.ellipse([nx-3.4*s,ny-3.4*s,nx+3.4*s,ny+3.4*s],fill=lcol(gel,kulit_hi,0.25))
            # bulu antena
            d.line([(nx,ny),(nx-arah*5*s,ny-7*s)],fill=gel,width=max(1,int(1.6*s)))
            px,py=nx,ny
    # ---- mata majemuk besar berbinar / garis tidur ----
    ex=hx+arah*15*s; ey=hy-9*s
    if tidur<0.6:
        _grad_ellipse(d,[ex-12*s,ey-15*s,ex+12*s,ey+15*s],(52,30,18),(120,76,44),(26,14,8),tidur)
        # faset mata: titik-titik halus
        for dx,dy in [(-6,-8),(0,-10),(6,-6),(-7,0),(7,2),(-3,7),(4,8)]:
            d.ellipse([ex+(dx-2)*s,ey+(dy-2)*s,ex+(dx+2)*s,ey+(dy+2)*s],fill=(150,102,62,160))
        d.ellipse([ex+1*s,ey-11*s,ex+8*s,ey-4*s],fill=(255,255,255))
        d.ellipse([ex-7*s,ey+3*s,ex-3*s,ey+7*s],fill=(255,240,220,200))
    else:
        d.arc([ex-13*s,ey-9*s,ex+13*s,ey+11*s],start=15,end=165,fill=(40,22,14),width=max(2,int(5*s)))
        for dx in (-8,0,8):  # bulu mata tidur
            d.line([(ex+dx*s,ey+8*s),(ex+dx*s,ey+14*s)],fill=(40,22,14),width=max(1,int(2.4*s)))
    # mulut kecil
    d.arc([hx+arah*24*s-11*s,hy+10*s,hx+arah*24*s+13*s,hy+27*s],start=20,end=140,fill=gel,width=max(2,int(4*s)))
    if ratu:
        # mahkota ratu berdetail: pita + permata
        d.polygon([(hx-24*s,hy-36*s),(hx-14*s,hy-70*s),(hx-2*s,hy-42*s),(hx+10*s,hy-72*s),(hx+22*s,hy-38*s)],fill=(246,192,58),outline=(190,138,32))
        for dx in (-14,0,12):
            d.ellipse([hx+(dx-4)*s,hy-46*s,hx+(dx+4)*s,hy-38*s],fill=(226,84,84))
    # ---- kaki dekat (depan badan) ----
    kaki(1)
    if bawa:
        # daun berurat di atas kepala, tangkai tergenggam rahang
        lx,ly=hx+arah*66*s,hy-118*s
        rahang=(hx+arah*66*s,hy+22*s)
        # tangkai dari rahang naik di depan wajah (tidak menyilang mata)
        d.line([rahang,(hx+arah*84*s,hy-38*s),(lx-arah*58*s,ly+30*s)],fill=(76,120,48),width=max(3,int(7*s)),joint="curve")
        d.line([rahang,(hx+arah*84*s,hy-38*s)],fill=(132,188,90),width=max(2,int(3*s)),joint="curve")
        _daun_detail(d,lx,ly,s,arah=arah,sudut=-0.32)
    if biji:
        # biji besar di atas kepala, tergenggam rahang
        bx,byy=hx+arah*58*s,hy-86*s
        d.line([(hx+arah*62*s,hy+20*s),(hx+arah*80*s,hy-30*s),(bx,byy+34*s)],
               fill=(150,110,58),width=max(3,int(6*s)),joint="curve")
        _grad_ellipse(d,[bx-46*s,byy-34*s,bx+46*s,byy+34*s],(226,192,104),(248,228,168),(168,128,66))
        d.arc([bx-34*s,byy-26*s,bx+34*s,byy+26*s],start=200,end=340,fill=(160,122,62),width=max(2,int(4*s)))
        d.line([(bx-30*s,byy+4*s),(bx+30*s,byy-4*s)],fill=(255,246,214),width=max(2,int(4*s)))
    return hx,hy


DUNIA=buat_dunia()

def font(sz): return ImageFont.truetype(FONT,sz)

def teks_tengah(d,y,txt,sz,fill=(255,255,255),outline=(30,18,10),ow=6):
    f=font(sz); bb=d.textbbox((0,0),txt,font=f); w=bb[2]-bb[0]
    d.text(((W-w)/2-bb[0],y),txt,font=f,fill=fill,stroke_width=ow,stroke_fill=outline)

# ---------- v4: semut lain bergerak leluasa menyusuri lorong ----------
def _kurva(p0,p1,p2,n=40):
    return [((1-i/n)**2*p0[0]+2*(1-i/n)*(i/n)*p1[0]+(i/n)**2*p2[0],
             (1-i/n)**2*p0[1]+2*(1-i/n)*(i/n)*p1[1]+(i/n)**2*p2[1]) for i in range(n+1)]

def _rute(*bagian):
    pts=[]
    for b in bagian:
        pts+=b[1:] if pts else b
    seg=[0.0]
    for i in range(1,len(pts)):
        seg.append(seg[-1]+math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]))
    return pts,seg

# rute mengikuti lorong & cabang yang sama dengan ukiran dunia (tidak menembus tanah)
RUTE={
 "pintu":   _rute(_kurva((800,372),(735,620),(800,1015)),[(800,1090)]),
 "kiriatas":_rute([(215,868),(330,868)],_kurva((330,760),(500,960),(790,1090)),[(800,1210)]),
 "kananatas":_rute([(1395,838),(1250,838)],_kurva((1250,720),(1090,950),(905,1090)),[(850,1210)]),
 "telur":   _rute([(215,1808),(360,1808)],_kurva((360,1680),(545,1430),(715,1285)),[(730,1245)]),
 "ratu":    _rute([(1425,1788),(1240,1788)],_kurva((1240,1650),(1060,1425),(900,1285)),[(878,1245)]),
 "gudang":  _rute([(560,2195),(800,2195)],_kurva((800,2050),(790,1620),(800,1465))),
 "atas":    _rute([(230,868),(330,868)],_kurva((330,760),(620,600),(880,760)),
                  _kurva((880,760),(1080,700),(1250,720)),[(1370,838)]),
 "kanan":   _rute([(1370,838),(1250,838)],_kurva((1250,720),(1420,980),(1300,1240))),
 "kiri":    _rute([(230,1808),(360,1808)],_kurva((360,1680),(180,1420),(250,1180))),
 "bawah":   _rute([(560,2195),(800,2195)],_kurva((800,2050),(1120,1900),(1240,1720)),[(1330,1788)]),
 "jalan":   _rute([(55,1302),(1545,1302)]),
 "ruangratu":_rute([(1035,1828),(1445,1828)]),
 "ruangtelur":_rute([(150,1812),(575,1812)]),
}
# (rute, geser_awal, kecepatan dunia/dtk, skala, bawa_daun, bawa_biji, dinding, putar_balik)
# kecepatan & arah beragam; sebagian berpapasan di rute sama, sebagian masuk-keluar ruang
SEMUT_LAIN=[
 ("pintu",    120, 205, 0.46, True,  False,  1, True),
 ("pintu",    640, 165, 0.42, False, False, -1, True),
 ("kiriatas",  60, 190, 0.46, False, True,   1, True),
 ("kiriatas", 520, 150, 0.40, True,  False, -1, True),
 ("kananatas", 90, 175, 0.44, True,  False,  1, True),
 ("kananatas",560, 215, 0.40, False, False, -1, True),
 ("telur",    140, 180, 0.44, False, False,  1, True),   # bawa telur di bawah
 ("telur",    610, 145, 0.40, True,  False, -1, True),
 ("ratu",     200, 160, 0.46, False, True,   1, True),
 ("gudang",   260, 195, 0.48, False, True,   1, True),
 ("gudang",   780, 155, 0.42, False, False, -1, True),
 ("atas",     300, 230, 0.35, True,  False,  1, True),
 ("atas",    1050, 185, 0.34, False, False, -1, True),
 ("kanan",    180, 200, 0.34, False, True,   1, True),
 ("kiri",     420, 170, 0.34, True,  False, -1, True),
 ("bawah",    350, 190, 0.44, False, True,   1, True),
 ("jalan",    150, 250, 0.58, True,  False,  1, False),  # lalu-lalang jalan utama
 ("jalan",    900, 215, 0.54, False, True,   1, False),
 ("jalan",   1250,-235, 0.56, False, False,  1, False),  # arah berlawanan: berpapasan
 ("jalan",    480,-190, 0.50, True,  False,  1, False),
 ("ruangtelur",120,120, 0.42, False, False,  1, True),
]

def _posisi_rute(rute,s):
    pts,seg=rute; L=seg[-1]
    s=max(0.0,min(L,s))
    i=1
    while i<len(seg)-1 and seg[i]<s: i+=1
    f=(s-seg[i-1])/max(1e-6,seg[i]-seg[i-1])
    x=lerp(pts[i-1][0],pts[i][0],f); y=lerp(pts[i-1][1],pts[i][1],f)
    dx,dy=pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]
    n=max(1e-6,math.hypot(dx,dy))
    return x,y,dx/n,dy/n

def gambar_semut_rute(img,P,k,t,spes):
    nama,awal,kecepatan,skala,bawa,biji,dinding,balik=spes
    pts,seg=RUTE[nama]; L=seg[-1]
    jarak=awal+kecepatan*t
    if balik:  # pergi-pulang: berbelok balik di ujung ruang/lorong
        m=jarak%(2*L); s=m if m<=L else 2*L-m; arah_jalan=1 if m<=L else -1
        if kecepatan<0: arah_jalan=-arah_jalan
    else:      # lalu-lalang terus, keluar satu sisi masuk sisi lain
        s=jarak%L; arah_jalan=1 if kecepatan>=0 else -1
    x,y,dx,dy=_posisi_rute(RUTE[nama],s)
    vx,vy=dx*arah_jalan,dy*arah_jalan          # arah kepala menuju
    # kaki menapak sisi lantai/dinding: tegak lurus arah jalan, condong ke bawah;
    # di lorong tegak, tetap di dinding pilihannya walau berbalik arah
    px,py=-vy,vx                                # tegak lurus searah jarum jam
    if py>0.25: fx,fy=px,py
    elif py<-0.25: fx,fy=-px,-py
    else:
        fx,fy=(px,py) if px*dinding>=0 else (-px,-py)
    # jalur (lane) bergeser ke sisi kaki supaya badan di dalam lorong, tidak menembus tanah
    lane=0 if nama=="jalan" else (15 if nama in ("kanan","kiri","atas") else 28)
    x+=fx*lane; y+=fy*lane
    sudut=math.atan2(vy,vx)
    # kaki di sisi searah jarum jam dari kepala -> sprite biasa; sebaliknya sprite cermin
    searah_jam=(fx*vy-fy*vx)<0 or abs(fx*vy-fy*vx)<1e-6
    # (cek: jalan ke kanan, kaki ke bawah -> fx,fy=0,1 ; fx*vy-fy*vx=-1)
    arah=1 if searah_jam else -1
    putar=math.degrees(sudut) if arah==1 else math.degrees(sudut)-180
    # gambar di lapisan tembus pandang lalu putar mengelilingi titik kaki
    lap=Image.new("RGBA",(620,520),(0,0,0,0)); ld=ImageDraw.Draw(lap,"RGBA")
    langkah=abs(jarak)*0.055+awal*0.01
    gambar_semut(ld,310,360,skala*k,arah=arah,langkah=langkah,bawa=bawa,biji=biji,
                 ratu=(nama=="ruangratu"))
    if abs(putar)>0.5:
        lap=lap.rotate(-putar,center=(310,360),resample=Image.BICUBIC)
    sx,sy=P(x,y)
    img.paste(lap,(int(sx-310),int(sy-360)),lap)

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
    # v4: semut-semut lain bergerak leluasa menyusuri lorong, cabang, dan ruang:
    # naik-turun, berbelok, berpapasan, bawa daun/biji, masuk-keluar ruang
    for spes in SEMUT_LAIN:
        gambar_semut_rute(img,P,k,t,spes)
    d=ImageDraw.Draw(img,"RGBA")
    # ratu besar berjalan pelan bolak-balik di ruangnya, dirawat semut lain
    gambar_semut_rute(img,P,k,t,("ruangratu",205,62,0.8,False,False,1,True))
    d=ImageDraw.Draw(img,"RGBA")
    # jejak titik jalur semut utama
    for i in range(9):
        xx=430+i*42
        if xx<mx-60:
            px,py=P(xx,FLOOR+26); r=5*k
            d.ellipse([px-r,py-r,px+r,py+r],fill=(160,105,60,170))
    # daun diletakkan di samping saat tidur
    if not bawa:
        px,py=P(mx+158,FLOOR-14)
        _daun_detail(d,px,py,1.05*k,arah=1,sudut=-0.10)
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
        d.rounded_rectangle([lx+6,ly+8,lx+lw+6,ly+lh+8],radius=int(20*skala),fill=(40,24,14,120))
        d.rounded_rectangle([lx,ly,lx+lw,ly+lh],radius=int(20*skala),fill=(255,248,225),outline=(150,100,55),width=5)
        d.rounded_rectangle([lx+7,ly+7,lx+lw-7,ly+lh-7],radius=int(15*skala),outline=(226,196,150),width=3)
        d.ellipse([W/2-9,ly+6,W/2+9,ly+24],fill=(214,84,72),outline=(150,44,38),width=3)
        d.ellipse([W/2-4,ly+9,W/2+3,ly+16],fill=(255,190,180))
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
        sheet.save(os.path.join(here,"sheet-uji-semut-v4-cek.jpg"),quality=88)
        print("sheet ok"); return
    buat_musik(os.path.join(here,"musik-semut.wav"))
    vo=os.path.join(here,"vo-semut.wav")
    out=os.path.join(here,"uji-semut-5detik-v4.mp4")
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
