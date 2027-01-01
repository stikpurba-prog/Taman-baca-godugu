#!/usr/bin/env python3
"""Uji 5 detik style baru semut-gula: infografis hidup, naskah pembuka sama dengan
referensi diterjemahkan Indonesia. Aset kode sendiri. Vertikal 720x1280, 25fps."""
import math, random, subprocess, sys, os, wave, struct
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS,DUR=720,1280,25,6.4
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
VO_OFF=0.2
# waktu kata (detik, sudah +VO_OFF) diisi dari cek whisper
T=dict(bayangkan=0.20,seekor=1.00,bisa=1.98,kerajaan=2.62,ribuan=3.42,padahal=4.34,dia=5.30,sendirian=5.56,selesai=6.10)
def clamp(v,a=0.0,b=1.0): return max(a,min(b,v))
def ease(v): v=clamp(v); return v*v*(3-2*v)
def lerp(a,b,v): return a+(b-a)*v
def lcol(c1,c2,v): return tuple(int(lerp(a,b,v)) for a,b in zip(c1,c2))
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


# ---------- panggung gelap sinematik ----------
def buat_latar():
    rnd=random.Random(21)
    img=Image.new("RGB",(W,H),(16,10,8))
    d=ImageDraw.Draw(img,"RGBA")
    for y in range(H):
        v=y/H
        d.line([(0,y),(W,y)],fill=lcol((38,24,16),(10,6,5),v))
    # bokeh hangat buram
    bok=Image.new("RGBA",(W,H),(0,0,0,0)); bd=ImageDraw.Draw(bok,"RGBA")
    for _ in range(46):
        x,y=rnd.uniform(-40,W+40),rnd.uniform(0,H*0.82); r=rnd.uniform(18,86)
        c=rnd.choice([(255,176,84),(255,214,140),(214,120,52),(255,240,200)])
        bd.ellipse([x-r,y-r,x+r,y+r],fill=c+(rnd.randint(14,44),))
    img.paste(Image.alpha_composite(img.convert("RGBA"),bok.filter(ImageFilter.GaussianBlur(16))).convert("RGB"),(0,0))
    d=ImageDraw.Draw(img,"RGBA")
    # sorotan panggung tengah
    for i in range(14,0,-1):
        f=i/14
        d.ellipse([W/2-360*f,300-260*f,W/2+360*f,980+160*f],fill=(255,196,110,int(10*(1-f)+3)))
    # tanah gelap bawah + butiran + kerikil berbayang
    for y in range(1010,H):
        d.line([(0,y),(W,y)],fill=lcol((74,48,28),(34,21,13),(y-1010)/(H-1010)))
    d.line([(0,1010),(W,1010)],fill=(255,214,150,150),width=3)
    for _ in range(2600):
        x,y=rnd.uniform(0,W),rnd.uniform(1014,H); r=rnd.uniform(1,3.6)
        c=rnd.choice([(150,104,60),(96,62,36),(196,146,92),(60,38,22)])
        d.ellipse([x-r,y-r*0.65,x+r,y+r*0.65],fill=c+(rnd.randint(70,170),))
    for _ in range(46):
        x,y=rnd.uniform(10,W-10),rnd.uniform(1030,H-16); r=rnd.uniform(5,17)
        d.ellipse([x-r+2,y-r*0.55+3,x+r+2,y+r*0.55+3],fill=(18,10,6,130))
        base=rnd.choice([(128,108,90),(104,88,72),(148,126,102)])
        d.ellipse([x-r,y-r*0.58,x+r,y+r*0.58],fill=base+(235,))
        d.ellipse([x-r*0.55,y-r*0.44,x+r*0.22,y-r*0.04],fill=lcol(base,(255,240,210),0.4)+(150,))
    # vignette
    vig=Image.new("L",(W,H),0); vd=ImageDraw.Draw(vig)
    vd.ellipse([-W*0.42,-H*0.16,W*1.42,H*1.08],fill=255)
    vig=vig.filter(ImageFilter.GaussianBlur(120))
    img=Image.composite(img,Image.blend(img,Image.new("RGB",(W,H),(0,0,0)),0.62),vig)
    return img
LATAR=buat_latar()

def font(sz): return ImageFont.truetype(FONT,sz)
def teks_tengah(d,y,txt,sz,fill=(255,255,255),outline=(24,12,6),ow=6):
    f=font(sz); bb=d.textbbox((0,0),txt,font=f); w=bb[2]-bb[0]
    d.text(((W-w)/2-bb[0],y),txt,font=f,fill=fill,stroke_width=ow,stroke_fill=outline)

def kapsul(d,cx,y,txt,sz,skala=1.0,isi=(20,14,10,215),garis=(255,190,92)):
    f=font(int(sz*skala)); bb=d.textbbox((0,0),txt,font=f); tw=bb[2]-bb[0]
    pw,ph=tw+44*skala,sz*skala+30*skala
    x0,y0=cx-pw/2,y-ph/2
    d.rounded_rectangle([x0+4,y0+6,x0+pw+4,y0+ph+6],radius=int(ph/2),fill=(0,0,0,130))
    d.rounded_rectangle([x0,y0,x0+pw,y0+ph],radius=int(ph/2),fill=isi,outline=garis,width=max(2,int(3*skala)))
    d.text((cx-tw/2-bb[0],y-(bb[3]-bb[1])/2-bb[1]),txt,font=f,fill=(255,238,205))
    return pw,ph

def kerajaan(d,t,muncul):
    """Sarang ruang oval keemasan menyala (blueprint x-ray) di belakang ratu."""
    if muncul<=0: return
    a=int(235*muncul)
    ruang=[(360,430,215,105),(150,610,120,72),(575,605,125,76),(205,800,135,80),
           (525,805,140,84),(360,690,150,88)]
    lap=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lap,"RGBA")
    # lorong penghubung menyala
    for (x1,y1),(x2,y2) in [((360,500),(205,720)),((360,500),(525,720)),((205,720),(360,690)),
                            ((525,720),(360,690)),((360,430),(360,620)),((150,610),(575,605))]:
        ld.line([(x1,y1),(x2,y2)],fill=(255,176,84,int(a*0.55)),width=26,joint="curve")
        ld.line([(x1,y1),(x2,y2)],fill=(255,226,160,int(a*0.8)),width=8,joint="curve")
    for cx,cy,rx,ry in ruang:
        rx*=0.55+0.45*muncul; ry*=0.55+0.45*muncul
        for i in range(8,0,-1):
            f=i/8
            ld.ellipse([cx-rx*f,cy-ry*f,cx+rx*f,cy+ry*f],fill=(255,190,96,int(a*0.10*(1-f)+a*0.03)))
        ld.ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=(255,178,92,int(a*0.20)),outline=(255,205,120,a),width=5)
        ld.ellipse([cx-rx*0.8,cy+ry*0.25,cx+rx*0.8,cy+ry*0.92],fill=(255,214,140,int(a*0.22)))
        ld.ellipse([cx-rx*0.86,cy-ry*0.82,cx+rx*0.86,cy+ry*0.82],outline=(255,226,170,int(a*0.55)),width=2)
    # titik semut kecil bergerak di ruang (kerajaan masa depan)
    rnd=random.Random(5)
    for i in range(42):
        cx,cy,rx,ry=ruang[i%len(ruang)]
        ph=t*(0.25+rnd.random()*0.3)+i*1.7
        x=cx+math.cos(ph)*(rx*0.62)*math.sin(i*2.3+ph*0.7)
        y=cy+ry*0.42+math.sin(ph*2.1)*5
        ld.ellipse([x-10,y-5,x+10,y+5],fill=(70,36,18,a))
        ld.ellipse([x+7,y-7,x+18,y+3],fill=(96,50,24,a))
    lap=lap.filter(ImageFilter.GaussianBlur(1.2))
    return lap

def frame(t):
    img=LATAR.copy(); d=ImageDraw.Draw(img,"RGBA")
    t_ribuan=T['ribuan']; t_padahal=T['padahal']; t_sendiri=T['sendirian']
    muncul=ease(clamp((t-t_ribuan)/0.55))
    redup=1-0.45*ease(clamp((t-t_padahal)/0.3))  # kerajaan meredup saat kembali ke ratu
    lap=kerajaan(d,t,muncul*redup)
    if lap is not None:
        img.paste(Image.alpha_composite(img.convert("RGBA"),lap).convert("RGB"),(0,0))
        d=ImageDraw.Draw(img,"RGBA")
    # --- ratu: sendirian besar, lalu close-up wajah di "padahal" ---
    if t<t_padahal:
        geser=ease(clamp(t/max(0.1,t_padahal)))
        cx=lerp(330,355,geser); skala=lerp(1.88,2.02,geser); tanah=1012
        langkah=t*5.2
    else:
        p=ease(clamp((t-t_padahal)/0.28))
        cx=lerp(355,368,p); skala=lerp(2.02,2.24,p); tanah=lerp(1012,1105,p)
        langkah=t*2.2
    # cahaya rim keemasan di belakang ratu
    for i in range(10,0,-1):
        f=i/10
        d.ellipse([cx-300*f*skala/1.7,470-300*f,cx+300*f*skala/1.7,1010],
                  fill=(255,196,110,int(9*(1-f)+2)))
    gambar_semut(d,cx,tanah,skala,arah=1,langkah=langkah,ratu=True)
    # --- HUD penghitung koloni: naik pas kata "ribuan" ---
    if t<t_ribuan: angka=1
    else:
        p=ease(clamp((t-t_ribuan)/0.8)); angka=int(1+p*1499)
    txt=f"KOLONI {angka:,}".replace(",",".")+("+" if angka>=1000 else "")
    pop=1+0.10*math.exp(-((t-t_ribuan)/0.14)**2) if t>=t_ribuan else 1.0
    kapsul(d,W/2,118,txt,44,skala=pop)
    # label 1 RATU • SENDIRIAN pas kata "sendirian"
    if t>=t_sendiri:
        p=ease(clamp((t-t_sendiri)/0.2))
        kapsul(d,W/2,238,"1 RATU • SENDIRIAN",40,skala=0.7+0.3*p,
               isi=(46,26,12,225),garis=(255,214,130))
    # subtitle frasa pas ucapan
    frasa=[(T['bayangkan'],T['seekor'],"Bayangkan,"),
           (T['seekor'],T['bisa'],"seekor semut betina"),
           (T['bisa'],T['kerajaan'],"bisa membangun"),
           (T['kerajaan'],T['ribuan'],"kerajaan berisi"),
           (T['ribuan'],T['padahal'],"ribuan semut,"),
           (T['padahal'],T['dia'],"padahal awalnya"),
           (T['dia'],T['selesai']+0.3,"dia sendirian!")]
    for a,b,txt in frasa:
        if a<=t<b: teks_tengah(d,H-175,txt,56)
    return img

def buat_musik(path):
    sr=44100; n=int(sr*DUR); data=bytearray()
    nada=[(0.0,392.0),(0.7,523.25),(1.4,659.25),(2.1,783.99),(2.8,659.25),(3.5,587.33),(4.2,523.25)]
    for i in range(n):
        tt=i/sr; v=0.0
        for st,f in nada:
            if tt>=st:
                dt=tt-st; v+=0.14*math.exp(-dt*2.6)*math.sin(2*math.pi*f*dt)
                v+=0.04*math.exp(-dt*2.6)*math.sin(2*math.pi*f*2*dt)
        v*=min(1,tt/0.2)*min(1,(DUR-tt)/0.4)
        data+=struct.pack("<h",int(max(-1,min(1,v))*32767))
    with wave.open(path,"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(bytes(data))

def main():
    mode=sys.argv[1] if len(sys.argv)>1 else "render"
    here=os.path.dirname(os.path.abspath(__file__))
    if mode=="sheet":
        ts=[0.4,1.4,2.4,3.7,4.8,5.9]
        sheet=Image.new("RGB",(W//2*3,H//2*2),(20,20,20))
        for i,t in enumerate(ts):
            f=frame(t).resize((W//2,H//2))
            sheet.paste(f,((i%3)*(W//2),(i//3)*(H//2)))
            dd=ImageDraw.Draw(sheet); dd.text(((i%3)*(W//2)+12,(i//3)*(H//2)+10),f"{t:.1f}s",font=font(30),fill=(255,255,0),stroke_width=3,stroke_fill=(0,0,0))
        sheet.save(os.path.join(here,"sheet-style-baru-ratu-cek.jpg"),quality=88)
        print("sheet ok"); return
    buat_musik(os.path.join(here,"musik-ratu-baru.wav"))
    vo=os.path.join(here,"vo-ratu-baru.wav")
    out=os.path.join(here,"uji-style-baru-ratu-koloni-5detik-v1.mp4")
    cmd=[os.environ.get("FFMPEG","ffmpeg"),"-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
         "-r",str(FPS),"-i","-",
         "-i",vo,"-i",os.path.join(here,"musik-ratu-baru.wav"),
         "-filter_complex",
         f"[1:a]adelay={int(VO_OFF*1000)}|{int(VO_OFF*1000)},apad,atrim=0:{DUR},volume=1.0[vo];"
         f"[2:a]atrim=0:{DUR},volume=0.5[mu];[vo][mu]amix=inputs=2:duration=first:normalize=0,"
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
