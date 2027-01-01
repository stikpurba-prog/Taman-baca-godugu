#!/usr/bin/env python3
"""Uji 5 detik Shorts fakta semut, aset kode sendiri (bukan salinan channel referensi).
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
    img=Image.new("RGB",(WW,WH),(58,36,22))
    d=ImageDraw.Draw(img,"RGBA")
    # langit + rumput
    for y in range(0,300):
        d.line([(0,y),(WW,y)],fill=lcol((135,206,235),(205,240,250),y/300))
    d.rectangle([0,250,WW,340],fill=(86,160,60))
    rnd=random.Random(7)
    for _ in range(500):
        x=rnd.uniform(0,WW); h=rnd.uniform(25,80)
        d.line([(x,300),(x+rnd.uniform(-12,12),300-h)],fill=(60,140,45),width=5)
    # tanah berlapis gradasi
    for y in range(340,WH):
        v=(y-340)/(WH-340)
        c=lcol((122,79,45),(62,38,24),v)
        d.line([(0,y),(WW,y)],fill=c)
    for _ in range(2600):  # bintik tekstur tanah
        x,y=rnd.uniform(0,WW),rnd.uniform(350,WH)
        r=rnd.uniform(2,7); c=rnd.choice([(140,95,55),(95,60,35),(160,115,70),(75,48,30)])
        d.ellipse([x-r,y-r,x+r,y+r],fill=c+(110,))
    for _ in range(90):  # kerikil
        x,y=rnd.uniform(0,WW),rnd.uniform(400,WH); r=rnd.uniform(8,22)
        d.ellipse([x-r,y-r*0.7,x+r,y+r*0.7],fill=(120,105,90,160))
    # lorong & ruang (cahaya hangat dari dalam)
    ruang=[  # cx,cy,rx,ry
        (800,1180,760,210),   # lorong utama tempat kejadian
        (330,760,300,170),(1250,720,320,180),
        (360,1680,330,200),(1240,1650,350,210),
        (800,2050,520,220),
    ]
    for cx,cy,rx,ry in ruang:
        d.ellipse([cx-rx-16,cy-ry-16,cx+rx+16,cy+ry+16],fill=(84,52,30,255))
        for i in range(24,0,-1):
            v=i/24
            d.ellipse([cx-rx*v,cy-ry*v,cx+rx*v,cy+ry*v],
                      fill=lcol((250,205,140),(205,145,85),v)+(255,))
    # lorong penghubung melengkung
    jalur=[[(330,760),(520,950),(800,1080)],[(1250,720),(1080,950),(900,1080)],
           [(360,1680),(560,1420),(720,1280)],[(1240,1650),(1050,1420),(900,1280)],
           [(800,2050),(800,1600),(800,1360)],[(800,300),(760,600),(800,1000)]]
    for pts in jalur:
        for wdt,col in [(128,(84,52,30)),(104,(205,145,85)),(76,(240,190,125))]:
            d.line(pts,fill=col,width=wdt,joint="curve")
            for x,y in pts: d.ellipse([x-wdt/2,y-wdt/2,x+wdt/2,y+wdt/2],fill=col)
    # lantai lorong utama rata tempat kaki menapak
    d.rounded_rectangle([60,1300,1540,1400],radius=45,fill=(238,190,125))
    d.line([(60,1302),(1540,1302)],fill=(255,228,175),width=6)
    # telur di ruang kiri bawah, makanan di ruang kanan atas
    for i in range(14):
        x=220+(i%5)*70+rnd.uniform(-8,8); y=1700+(i//5)*55
        d.ellipse([x-26,y-34,x+26,y+34],fill=(252,244,220),outline=(210,190,150),width=3)
    for i in range(10):
        x=1120+(i%5)*65; y=740+(i//5)*55
        d.ellipse([x-24,y-18,x+24,y+18],fill=(120,190,80),outline=(80,150,55),width=3)
    img=img.filter(ImageFilter.GaussianBlur(2.2))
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
        sheet.save(os.path.join(here,"sheet-uji-semut-cek.jpg"),quality=88)
        print("sheet ok"); return
    buat_musik(os.path.join(here,"musik-semut.wav"))
    vo=os.path.join(here,"vo-semut.wav")
    out=os.path.join(here,"uji-semut-5detik-v1.mp4")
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
