#!/usr/bin/env python3
"""Uji style baru ratu koloni v2: lebih sama referensi Space A2Z.
Ratu pahlawan besar close-up depan memenuhi frame, tanpa mahkota, sayap terlipat,
blueprint X-ray + HUD bar pas kata ribuan, label kapsul garis penunjuk.
Naskah/VO sama v1. Aset kode sendiri. 720x1280, 25fps, 6.4 dtk."""
import math, random, subprocess, sys, os, wave, struct
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H,FPS,DUR=720,1280,25,6.4
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
VO_OFF=0.2
T=dict(bayangkan=0.20,seekor=1.00,bisa=1.98,kerajaan=2.62,ribuan=3.42,padahal=4.34,dia=5.30,sendirian=5.56,selesai=6.10)
def clamp(v,a=0.0,b=1.0): return max(a,min(b,v))
def ease(v): v=clamp(v); return v*v*(3-2*v)
def lerp(a,b,v): return a+(b-a)*v
def lcol(c1,c2,v): return tuple(int(lerp(a,b,v)) for a,b in zip(c1,c2))
def font(sz): return ImageFont.truetype(FONT,int(sz))

# ---------- latar panggung gelap bokeh + tanah serat ----------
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
    perut=lcol((58,34,24),(96,96,102),tidur)
    perut_hi=lcol((128,78,48),(142,142,148),tidur)
    perut_lo=lcol((20,13,10),(58,58,64),tidur)
    gel=lcol((84,40,20),(66,66,72),tidur)
    goyang=math.sin(langkah*2)*3.4*s*(1-tidur)
    tunduk=9*s*tidur
    by=cy-72*s+goyang+tunduk  # pusat dada
    # bayangan lembut menapak (berlapis)
    for rx,al in [(108,42),(88,58),(64,72)]:
        d.ellipse([cx-rx*s,cy-7*s,cx+rx*s,cy+13*s],fill=(46,28,16,al))
    # ---- kaki jauh (belakang badan, lebih gelap) ----
    def kaki(sisi):
        pangkal=[(-26,-46),(0,-50),(20,-46)]
        for i,(px,py) in enumerate(pangkal):
            fase=langkah+i*2.1+sisi*math.pi-0.55
            ayun=math.sin(fase)*24*s*(1-tidur)
            angkat=max(0,math.cos(fase))*13*s*(1-tidur)
            kx=cx+arah*px*s; ky=by+py*s+26*s
            # femur naik ke lutut tinggi, tibia turun panjang, tarsus kecil di tanah
            lututx=kx+arah*(6+(i-1)*16)*s; lututy=ky-40*s
            kakix=kx+arah*((i-1)*26+6)*s+ayun; kakiy=cy-angkat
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
    if ratu:
        # sayap transparan terlipat di punggung ratu muda (bukan mahkota)
        for off,al in [(0,78),(14,52)]:
            wpts=[]
            for i in range(28):
                a=i/28*2*math.pi
                ex=math.cos(a)*(132+off)*s; ey=math.sin(a)*(36+off*0.4)*s
                ca,sa=math.cos(-0.30),math.sin(-0.30)
                wpts.append((cx-arah*104*s+ex*ca-ey*sa,by-52*s+ex*sa+ey*ca))
            d.polygon(wpts,fill=(228,240,248,al),outline=(242,250,252,140))
            d.line([(cx+4*s,by-34*s),(cx-arah*(196+off)*s,by-(88+off)*s)],fill=(242,250,252,100),width=max(2,int(3*s)))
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
        d.arc([x-20*s,by-pry*0.96,x+20*s,by+pry*0.9],start=292,end=68,fill=perut_lo,width=max(2,int(4*s)))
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
        _grad_ellipse(d,[ex-10*s,ey-13*s,ex+10*s,ey+13*s],(52,30,18),(120,76,44),(26,14,8),tidur)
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



def buat_latar():
    rnd=random.Random(31)
    img=Image.new("RGB",(W,H),(24,18,12)); d=ImageDraw.Draw(img,"RGBA")
    for y in range(H):
        v=y/H
        top=lcol((52,44,26),(30,26,16),v); bot=(18,12,8)
        d.line([(0,y),(W,y)],fill=lcol(top,bot,v*v))
    # semburat hijau gelap kiri-atas seperti referensi
    glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow,"RGBA")
    gd.ellipse([-260,-200,420,620],fill=(64,96,44,90))
    gd.ellipse([330,-160,860,520],fill=(120,92,44,70))
    img.paste(Image.alpha_composite(img.convert("RGBA"),glow.filter(ImageFilter.GaussianBlur(90))).convert("RGB"),(0,0))
    # bokeh buram
    bok=Image.new("RGBA",(W,H),(0,0,0,0)); bd=ImageDraw.Draw(bok,"RGBA")
    for _ in range(60):
        x,y=rnd.uniform(-30,W+30),rnd.uniform(-20,H*0.78); r=rnd.uniform(14,78)
        c=rnd.choice([(255,226,160),(214,232,170),(255,196,110),(240,248,210)])
        bd.ellipse([x-r,y-r,x+r,y+r],fill=c+(rnd.randint(16,52),))
    img.paste(Image.alpha_composite(img.convert("RGBA"),bok.filter(ImageFilter.GaussianBlur(13))).convert("RGB"),(0,0))
    d=ImageDraw.Draw(img,"RGBA")
    # cahaya hangat satu sisi (kanan)
    for i in range(12,0,-1):
        f=i/12
        d.ellipse([W-560*f,120-260*f,W+240*f,980],fill=(255,200,120,int(8*(1-f)+2)))
    # tanah bertekstur serat: strip bawah
    gy=800
    for y in range(gy,H):
        d.line([(0,y),(W,y)],fill=lcol((86,60,36),(40,26,16),(y-gy)/(H-gy)))
    d.line([(0,gy),(W,gy)],fill=(255,220,170,110),width=2)
    for _ in range(900):  # serat jerami miring
        x,y=rnd.uniform(-40,W),rnd.uniform(gy+4,H); ln=rnd.uniform(26,120); ang=rnd.uniform(-0.16,0.16)
        c=rnd.choice([(168,124,74),(120,84,48),(196,154,96),(92,62,36)])
        d.line([(x,y),(x+ln,y+ln*ang)],fill=c+(rnd.randint(70,170),),width=rnd.randint(1,3))
    for _ in range(1800):
        x,y=rnd.uniform(0,W),rnd.uniform(gy+2,H); r=rnd.uniform(0.8,3.0)
        c=rnd.choice([(170,130,86),(110,76,46),(210,170,116),(70,46,28)])
        d.ellipse([x-r,y-r*0.6,x+r,y+r*0.6],fill=c+(rnd.randint(60,160),))
    # vignette
    vig=Image.new("L",(W,H),0); vd=ImageDraw.Draw(vig)
    vd.ellipse([-W*0.40,-H*0.14,W*1.40,H*1.06],fill=255)
    vig=vig.filter(ImageFilter.GaussianBlur(110))
    img=Image.composite(img,Image.blend(img,Image.new("RGB",(W,H),(0,0,0)),0.58),vig)
    return img
LATAR=buat_latar()

def buat_blueprint():
    img=Image.new("RGB",(W,H),(8,22,44)); d=ImageDraw.Draw(img,"RGBA")
    for y in range(H):
        d.line([(0,y),(W,y)],fill=lcol((13,34,66),(5,14,32),y/H))
    for x in range(0,W,60): d.line([(x,0),(x,H)],fill=(90,150,220,42),width=1)
    for y in range(0,H,60): d.line([(0,y),(W,y)],fill=(90,150,220,42),width=1)
    for x in range(0,W,300): d.line([(x,0),(x,H)],fill=(120,180,240,70),width=2)
    for y in range(0,H,300): d.line([(0,y),(W,y)],fill=(120,180,240,70),width=2)
    vig=Image.new("L",(W,H),0); vd=ImageDraw.Draw(vig)
    vd.ellipse([-W*0.35,-H*0.1,W*1.35,H*1.05],fill=255)
    vig=vig.filter(ImageFilter.GaussianBlur(100))
    return Image.composite(img,Image.blend(img,Image.new("RGB",(W,H),(0,0,0)),0.5),vig)
BLUE=buat_blueprint()

# ---------- gradasi radial dalam mask ----------
def grad_shape(size,mask,hi,base,lo,hx=0.36,hy=0.28):
    w,h=size
    small=Image.new("RGB",(64,64)); sd=ImageDraw.Draw(small)
    for y in range(64):
        for x in range(64):
            dx=(x/63-hx); dy=(y/63-hy); dist=min(1.0,math.sqrt(dx*dx+dy*dy)*1.55)
            c=lcol(hi,base,clamp(dist*1.6)) if dist<0.62 else lcol(base,lo,clamp((dist-0.62)/0.38))
            sd.point((x,y),fill=c)
    g=small.resize(size,Image.BICUBIC)
    out=Image.new("RGBA",size,(0,0,0,0)); out.paste(g,(0,0),mask)
    return out

def head_mask(w,h):
    m=Image.new("L",(w,h),0); d=ImageDraw.Draw(m); pts=[]
    for i in range(72):
        a=i/72*2*math.pi
        # kepala lebar di atas, meruncing ke rahang bawah
        rx=w/2*(1-0.34*max(0,math.sin(a))**1.4)
        ry=h/2
        x=w/2+math.cos(a)*rx; y=h/2+math.sin(a)*ry
        if math.sin(a)>0: y-= (math.sin(a)**2)*h*0.04
        pts.append((x,y))
    d.polygon(pts,fill=255)
    return m.filter(ImageFilter.GaussianBlur(2))

SS=2
def gambar_ratu_depan(t,skala=1.0,cx=360,head_cy=430,dim=0.0):
    """Ratu close-up depan besar. Digambar 2x lalu diperkecil agar halus."""
    lay=Image.new("RGBA",(W*SS,H*SS),(0,0,0,0)); d=ImageDraw.Draw(lay,"RGBA")
    s=skala*SS; cx*=SS; hy=head_cy*SS
    sway=math.sin(t*1.7)*7*s; bob=math.sin(t*3.4)*4*s
    cx+=sway; hy+=bob
    kulit_hi=(250,170,96); kulit=(196,96,44); kulit_lo=(104,44,20)
    gel=(74,34,16)
    # bayangan lembut di tanah
    for rx,al in [(250,40),(205,58),(160,74)]:
        d.ellipse([cx-rx*s,1018*SS-14*s,cx+rx*s,1018*SS+26*s],fill=(20,12,6,al))
    # sayap transparan terlipat di punggung (ratu muda), miring ke bawah-samping
    for sgn in (-1,1):
        flap=math.sin(t*2.3+sgn)*4*s
        pts=[(cx+sgn*46*s,hy+238*s),(cx+sgn*238*s,hy+330*s+flap),(cx+sgn*252*s,hy+452*s+flap),
             (cx+sgn*120*s,hy+470*s),(cx+sgn*52*s,hy+392*s)]
        d.polygon(pts,fill=(226,238,246,64),outline=(240,248,252,130))
        for f in (0.3,0.55,0.8):
            d.line([(cx+sgn*52*s,hy+300*s),(cx+sgn*(90+150*f)*s,hy+(350+105*f)*s+flap)],
                   fill=(240,248,252,90),width=max(2,int(3*s)))
    # perut besar gelap di belakang-bawah dada
    aw,ah=int(368*s),int(396*s)
    mask=Image.new("L",(aw,ah),0); md=ImageDraw.Draw(mask); md.ellipse([2,2,aw-2,ah-2],fill=255)
    abd=grad_shape((aw,ah),mask.filter(ImageFilter.GaussianBlur(2)),(150,84,44),(92,44,24),(34,18,12),0.38,0.22)
    lay.alpha_composite(abd,(int(cx-aw/2),int(hy+408*s)))
    d=ImageDraw.Draw(lay,"RGBA")
    for i in range(4):  # ruas perut
        yy=hy+(492+i*70)*s; ww=(168-i*18)*s
        d.arc([cx-ww,yy-46*s,cx+ww,yy+66*s],start=18,end=162,fill=(30,16,10,170),width=max(2,int(8*s)))
        d.arc([cx-ww*0.92,yy-52*s,cx+ww*0.92,yy+58*s],start=30,end=150,fill=(255,214,160,70),width=max(2,int(4*s)))
    # kaki enam beruas dari dada, menapak tanah serat
    for sgn in (-1,1):
        for i in range(3):
            hip=(cx+sgn*74*s,hy+(268+i*52)*s)
            knee=(cx+sgn*(196+i*26)*s,hy+(330+i*66)*s+math.sin(t*5+i*2.1+sgn)*7*s)
            foot=(cx+sgn*(238+i*30)*s,1016*SS)
            d.line([hip,knee],fill=gel,width=max(3,int(17*s)),joint="curve")
            d.line([knee,foot],fill=lcol(gel,(40,20,10),0.3),width=max(3,int(12*s)),joint="curve")
            d.ellipse([knee[0]-13*s,knee[1]-13*s,knee[0]+13*s,knee[1]+13*s],fill=gel)
            d.line([foot,(foot[0]+sgn*30*s,foot[1]+4*s)],fill=gel,width=max(2,int(8*s)))
            for tt in (0.35,0.6,0.85):
                hx2=lerp(knee[0],foot[0],tt); hy2=lerp(knee[1],foot[1],tt)
                d.line([(hx2,hy2),(hx2+sgn*13*s,hy2-11*s)],fill=gel,width=max(1,int(3*s)))
    # dada
    tw,th=int(158*s),int(260*s)
    mask=Image.new("L",(tw,th),0); md=ImageDraw.Draw(mask); md.ellipse([2,2,tw-2,th-2],fill=255)
    tho=grad_shape((tw,th),mask.filter(ImageFilter.GaussianBlur(2)),kulit_hi,kulit,kulit_lo,0.36,0.24)
    lay.alpha_composite(tho,(int(cx-tw/2),int(hy+238*s)))
    d=ImageDraw.Draw(lay,"RGBA")
    # antena beruas melengkung dari atas kepala (di belakang kepala sebagian)
    for sgn in (-1,1):
        bx,by=cx+sgn*92*s,hy-208*s
        sway_a=math.sin(t*2.1+sgn*1.6)*10*s
        pts=[]
        for i in range(15):
            f=i/14
            x=bx+sgn*(150*f+40*f*f)*s+sway_a*f
            y=by-(150*math.sin(f*1.25))*s+70*f*f*s
            pts.append((x,y))
        d.line(pts,fill=gel,width=max(3,int(17*s)),joint="curve")
        for i,(x,y) in enumerate(pts):
            r=(14-i*0.55)*s
            d.ellipse([x-r,y-r,x+r,y+r],fill=lcol(gel,kulit_hi,0.22))
            d.line([(x,y),(x+sgn*11*s,y-13*s)],fill=gel,width=max(1,int(3*s)))
    # kepala besar
    hw,hh=int(472*s),int(504*s)
    head=grad_shape((hw,hh),head_mask(hw,hh),(232,132,76),(172,76,38),(92,38,18),0.37,0.24)
    lay.alpha_composite(head,(int(cx-hw/2),int(hy-hh/2)))
    d=ImageDraw.Draw(lay,"RGBA")
    # garis tengah + pipi + bintik halus kepala
    d.line([(cx,hy-196*s),(cx+4*s,hy-40*s)],fill=(120,56,26,120),width=max(2,int(5*s)))
    rnd=random.Random(9)
    for _ in range(38):
        a=rnd.uniform(0,2*math.pi); rr=rnd.uniform(0.25,0.95)
        x=cx+math.cos(a)*176*s*rr; y=hy+math.sin(a)*196*s*rr
        d.ellipse([x-3*s,y-3*s,x+3*s,y+3*s],fill=(120,58,28,42))
    for _ in range(46):  # rambut halus tepi kepala
        a=rnd.uniform(math.pi*0.95,math.pi*2.05)
        x=cx+math.cos(a)*188*s; y=hy+math.sin(a)*206*s
        d.line([(x,y),(x+math.cos(a)*17*s,y+math.sin(a)*17*s-6*s)],fill=(90,42,20,170),width=max(1,int(3*s)))
    # mata besar gelap berbinar di sisi kepala
    for sgn in (-1,1):
        ex,ey=cx+sgn*196*s,hy-78*s; ew,eh=38*s,54*s
        d.ellipse([ex-ew,ey-eh,ex+ew,ey+eh],fill=(30,18,12))
        d.ellipse([ex-ew*0.72,ey-eh*0.78,ex+ew*0.55,ey+eh*0.35],fill=(86,50,30))
        for dx,dy in [(-22,-30),(4,-40),(24,-18),(-28,4),(16,16),(-6,34)]:
            d.ellipse([ex+(dx-6)*s,ey+(dy-6)*s,ex+(dx+6)*s,ey+(dy+6)*s],fill=(150,102,62,120))
        d.ellipse([ex-16*s,ey-46*s,ex+8*s,ey-22*s],fill=(255,255,255))
        d.ellipse([ex+12*s,ey+18*s,ex+26*s,ey+32*s],fill=(255,240,220,190))
    # rahang dua capit melengkung di bawah kepala
    for sgn in (-1,1):
        open_a=math.sin(t*1.9)*5*s
        pts=[(cx+sgn*150*s,hy+150*s),(cx+sgn*196*s,hy+286*s),
             (cx+sgn*104*s+sgn*open_a,hy+398*s),(cx+sgn*20*s+sgn*open_a,hy+436*s)]
        d.line(pts,fill=(74,32,14),width=max(3,int(46*s)),joint="curve")
        d.line(pts,fill=(166,86,40),width=max(2,int(15*s)),joint="curve")
        for i in range(4):  # gigi rahang
            f=0.35+i*0.18
            x=lerp(pts[1][0],pts[3][0],f); y=lerp(pts[1][1],pts[3][1],f)
            d.polygon([(x,y),(x-sgn*20*s,y+8*s),(x-sgn*4*s,y+20*s)],fill=(88,40,18))
    out=lay.resize((W,H),Image.LANCZOS)
    if dim>0:
        dark=Image.new("RGBA",(W,H),(0,0,0,int(150*dim)))
        out=Image.alpha_composite(out,dark)
    return out

# ---------- HUD bar gaya referensi ----------
def hud_bar(d,x,y,w,label,value,frac,warna=(74,222,128)):
    h=54
    d.rounded_rectangle([x+3,y+4,x+w+3,y+h+4],radius=12,fill=(0,0,0,140))
    d.rounded_rectangle([x,y,x+w,y+h],radius=12,fill=(10,16,34,232),outline=(120,170,230,160),width=2)
    f1=font(21); f2=font(24)
    d.text((x+16,y+7),label,font=f1,fill=(226,238,255))
    bb=d.textbbox((0,0),value,font=f2)
    d.text((x+w-16-(bb[2]-bb[0]),y+5),value,font=f2,fill=(255,214,120))
    bx,by,bw,bh=x+16,y+36,w-32,10
    d.rounded_rectangle([bx,by,bx+bw,by+bh],radius=5,fill=(38,52,84))
    if frac>0.01:
        d.rounded_rectangle([bx,by,bx+max(12,bw*clamp(frac)),by+bh],radius=5,fill=warna)

def kapsul_label(d,cx,y,txt,sz=30,garis=(255,196,92)):
    f=font(sz); bb=d.textbbox((0,0),txt,font=f); tw=bb[2]-bb[0]
    pw,ph=tw+40,sz+26; x0,y0=cx-pw/2,y-ph/2
    d.rounded_rectangle([x0+3,y0+4,x0+pw+3,y0+ph+4],radius=int(ph/2),fill=(0,0,0,140))
    d.rounded_rectangle([x0,y0,x0+pw,y0+ph],radius=int(ph/2),fill=(16,14,20,235),outline=garis,width=3)
    d.text((cx-tw/2-bb[0],y-(bb[3]-bb[1])/2-bb[1]),txt,font=f,fill=(255,240,210))
    return (x0,y0,x0+pw,y0+ph)

def subtitle(d,t):
    frasa=[(T['bayangkan'],T['seekor'],"Bayangkan,"),
           (T['seekor'],T['bisa'],"seekor semut betina"),
           (T['bisa'],T['kerajaan'],"bisa membangun"),
           (T['kerajaan'],T['ribuan'],"kerajaan berisi"),
           (T['ribuan'],T['padahal'],"ribuan semut,"),
           (T['padahal'],T['dia'],"padahal awalnya"),
           (T['dia'],T['selesai']+0.3,"dia sendirian!")]
    for a,b,txt in frasa:
        if a<=t<b:
            f=font(35); bb=d.textbbox((0,0),txt,font=f); w=bb[2]-bb[0]
            d.text(((W-w)/2-bb[0],H-118),txt,font=f,fill=(255,255,255),
                   stroke_width=5,stroke_fill=(10,8,6))

def adegan_blueprint(t):
    img=BLUE.copy(); d=ImageDraw.Draw(img,"RGBA")
    muncul=ease(clamp((t-T['kerajaan'])/0.45))
    # sarang ruang oval keemasan padat tidak beraturan (kanan-tengah)
    ruang=[(492,420,142,58),(340,552,112,52),(576,566,120,54),(422,692,136,58),
           (262,764,100,48),(562,772,112,52),(436,892,144,60),(292,966,108,50),(566,976,116,52)]
    lap=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lap,"RGBA")
    a=int(240*muncul)
    jalur=[(492,448),(422,664),(436,866),(436,922)]
    ld.line(jalur,fill=(255,176,84,int(a*0.5)),width=30,joint="curve")
    ld.line([(340,560),(576,574)],fill=(255,176,84,int(a*0.42)),width=22)
    ld.line([(262,772),(562,780)],fill=(255,176,84,int(a*0.42)),width=22)
    ld.line([(292,972),(566,982)],fill=(255,176,84,int(a*0.42)),width=22)
    for cx,cy,rx,ry in ruang:
        rx*=0.6+0.4*muncul; ry*=0.6+0.4*muncul
        for i in range(7,0,-1):
            f=i/7
            ld.ellipse([cx-rx*f,cy-ry*f,cx+rx*f,cy+ry*f],fill=(255,186,92,int(a*0.16*(1-f)+a*0.05)))
        ld.ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=(122,80,36,int(a*0.92)),outline=(255,214,140,a),width=4)
        ld.ellipse([cx-rx*0.78,cy+ry*0.18,cx+rx*0.78,cy+ry*0.9],fill=(255,196,104,int(a*0.55)))
    rnd=random.Random(5)
    for i in range(64):  # titik semut kecil bergerak
        cx,cy,rx,ry=ruang[i%len(ruang)]
        ph=t*(0.5+rnd.random()*0.6)+i*1.37
        x=cx+math.cos(ph)*rx*0.66; y=cy+ry*0.38+math.sin(ph*2.3)*5
        ld.ellipse([x-11,y-5,x+11,y+5],fill=(58,30,16,a))
        ld.ellipse([x+8,y-7,x+19,y+3],fill=(86,44,22,a))
        ld.line([(x-4,y+4),(x-10,y+12)],fill=(58,30,16,a),width=3)
        ld.line([(x+5,y+4),(x+10,y+12)],fill=(58,30,16,a),width=3)
    img.paste(Image.alpha_composite(img.convert("RGBA"),lap.filter(ImageFilter.GaussianBlur(0.8))).convert("RGB"),(0,0))
    d=ImageDraw.Draw(img,"RGBA")
    # semut garis putih X-ray di kiri, perut menyala (bahasa blueprint referensi)
    ox,oy=30,206; sc=1.0
    garis=(205,232,255,235)
    d.ellipse([ox,oy+38,ox+150,oy+138],outline=garis,width=5)               # perut
    d.ellipse([ox+26,oy+58,ox+122,oy+120],fill=(255,205,84,int(200*muncul))) # organ menyala
    d.ellipse([ox+150,oy+62,ox+238,oy+126],outline=garis,width=5)           # dada
    d.ellipse([ox+238,oy+44,ox+330,oy+136],outline=garis,width=5)           # kepala
    d.ellipse([ox+282,oy+66,ox+306,oy+94],fill=garis)                       # mata
    d.line([(ox+300,oy+128),(ox+344,oy+150),(ox+330,oy+176)],fill=garis,width=5,joint="curve")  # rahang
    d.line([(ox+292,oy+48),(ox+330,oy-6),(ox+392,oy+16)],fill=garis,width=5,joint="curve")      # antena
    for i,(hx,hyy) in enumerate([(176,120),(202,126),(226,120)]):
        knee=(ox+hx-26+i*30,oy+196); foot=(ox+hx-58+i*64,oy+300)
        d.line([(ox+hx,oy+hyy),knee,foot],fill=garis,width=5,joint="curve")
    d.line([(ox+120,oy+92),(ox+300,oy+92)],fill=(255,214,130,180),width=4)  # jalur dalam badan
    # label kapsul + garis penunjuk ke perut menyala
    box=kapsul_label(d,168,196,"1 RATU",28)
    d.line([(190,224),(ox+74,oy+62)],fill=(255,196,92),width=3)
    d.ellipse([ox+68,oy+56,ox+80,oy+68],fill=(255,214,130))
    # HUD ukuran koloni naik pas kata ribuan
    if t<T['ribuan']: angka=1; frac=0.02
    else:
        p=ease(clamp((t-T['ribuan'])/0.75)); angka=int(1+p*1499); frac=0.02+0.96*p
    val=f"{angka:,}".replace(",",".")+("+" if angka>=1000 else "")
    hud_bar(d,44,64,430,"UKURAN KOLONI",val,frac)
    # grafik naik kecil kanan atas
    gx,gy,gw,gh=500,64,176,96
    d.rounded_rectangle([gx,gy,gx+gw,gy+gh],radius=12,fill=(10,16,34,220),outline=(120,170,230,150),width=2)
    pts=[]
    for i in range(25):
        f=i/24; upto=clamp((t-T['ribuan'])/0.75)
        if upto>0.02: pts.append((gx+16+f*(gw-32),gy+gh-18-((f*upto)**1.6)*(gh-38)))
    if len(pts)>1: d.line(pts,fill=(255,120,110),width=5,joint="curve")
    d.text((gx+16,gy+8),"KOLONI",font=font(19),fill=(226,238,255))
    return img

def frame(t):
    if T['kerajaan']<=t<T['padahal']:
        img=adegan_blueprint(t); d=ImageDraw.Draw(img,"RGBA"); subtitle(d,t); return img
    img=LATAR.copy()
    if t<T['kerajaan']:
        p=ease(clamp(t/T['kerajaan']))
        skala=lerp(2.42,2.62,p); cx=lerp(348,362,p)
        lay=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay,"RGBA")
        gambar_semut(ld,cx,806,skala,arah=1,langkah=t*3.2,ratu=True)
        img.paste(Image.alpha_composite(img.convert("RGBA"),lay).convert("RGB"),(0,0))
        d=ImageDraw.Draw(img,"RGBA")
        hud_bar(d,44,56,400,"UKURAN KOLONI","1",0.02)
    else:
        p=ease(clamp((t-T['padahal'])/0.3))
        skala=lerp(2.62,2.98,p); cx=lerp(362,398,p); tanah=lerp(806,862,p)
        lay=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay,"RGBA")
        gambar_semut(ld,cx,tanah,skala,arah=1,langkah=t*1.6,ratu=True)
        img.paste(Image.alpha_composite(img.convert("RGBA"),lay).convert("RGB"),(0,0))
        # latar meredup, ratu tetap terang: vignette gelap tambahan di tepi
        dark=Image.new("RGBA",(W,H),(0,0,0,0)); dd=ImageDraw.Draw(dark,"RGBA")
        for i in range(10):
            f=i/10
            dd.ellipse([-W*0.5+f*W*0.32,-H*0.2+f*H*0.14,W*1.5-f*W*0.32,H*1.12-f*H*0.1],
                       outline=(0,0,0,int(16*p)),width=46)
        img.paste(Image.alpha_composite(img.convert("RGBA"),dark.filter(ImageFilter.GaussianBlur(24))).convert("RGB"),(0,0))
        d=ImageDraw.Draw(img,"RGBA")
        hud_bar(d,44,56,400,"UKURAN KOLONI","1.500+",0.98)
        if t>=T['sendirian']:
            q=ease(clamp((t-T['sendirian'])/0.18))
            box=kapsul_label(d,548,196,"SENDIRIAN",30)
            # garis penunjuk dari label ke kepala ratu
            d.line([(470,214),(575,520)],fill=(255,196,92),width=3)
            d.ellipse([569,514,581,526],fill=(255,214,130))
    subtitle(d,t)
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
        sheet.save(os.path.join(here,"sheet-style-baru-ratu-v2-cek.jpg"),quality=90)
        frame(5.9).crop((300,240,720,820)).save(os.path.join(here,"zoom-wajah-ratu-v2.jpg"),quality=92)
        print("sheet ok"); return
    buat_musik(os.path.join(here,"musik-ratu-baru-v2.wav"))
    vo=os.path.join(here,"vo-ratu-baru.wav")
    out=os.path.join(here,"uji-style-baru-ratu-koloni-5detik-v2.mp4")
    cmd=[os.environ.get("FFMPEG","ffmpeg"),"-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
         "-r",str(FPS),"-i","-",
         "-i",vo,"-i",os.path.join(here,"musik-ratu-baru-v2.wav"),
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
