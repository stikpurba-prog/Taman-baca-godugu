import math, os, random, re
import random; random.seed(4)
K='#1b1216'
def S(d,f,w=8,x=''): return f'<path d="{d}" fill="{f}" stroke="{K}" stroke-width="{w*0.65:.1f}" stroke-linejoin="round" stroke-linecap="round" {x}/>'
def L(d,c,w,o=1):
    if c==K: w*=0.75
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" opacity="{o}"/>'
def R(x,y,w,h,f,r=0,x2=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" {x2}/>'
def E(cx,cy,rx,ry,f,w=0,x=''): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{f}" stroke="{K}" stroke-width="{w*0.65:.1f}" {x}/>'
def G(i,stops,v=False): return f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">'+''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in stops)+'</linearGradient>'
defs='<defs>'+G('kulit',[(0,'#f3bd86'),(.55,'#dc9a66'),(1,'#b97650')])+G('rbt',[(0,'#5a3322'),(1,'#2a1610')])+G('hit',[(0,'#3a2a38'),(1,'#140c14')])+G('biru',[(0,'#1791bb'),(.3,'#5ee3f5'),(.65,'#22b4d6'),(1,'#0c5f84')])+G('hijau',[(0,'#2f8a66'),(.3,'#93dfb9'),(.65,'#4fb287'),(1,'#1d5a43')])+G('putih',[(0,'#ffe8d8'),(.6,'#fcdac4'),(1,'#efbca3')])+G('htm',[(0,'#2a2422'),(.3,'#4d4543'),(.6,'#2f2927'),(1,'#1b1716')])+G('ungu',[(0,'#8651bd'),(.3,'#cd9cf2'),(.65,'#9d66d0'),(1,'#53297f')])+G('cel',[(0,'#2b3f69'),(.35,'#5b7ab5'),(1,'#1b2946')])+G('dinding',[(0,'#4a2c20'),(1,'#2c1a14')])+G('langit',[(0,'#69b7f2'),(1,'#dff3ff')],True)+G('lantai',[(0,'#c9c3b8'),(1,'#8f887e')],True)+'<radialGradient id="lampu"><stop offset="0" stop-color="#ffe7a8" stop-opacity=".9"/><stop offset="1" stop-color="#ffc560" stop-opacity="0"/></radialGradient><filter id="garis" x="-15%" y="-10%" width="130%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="2" result="d"/><feFlood flood-color="#140b10"/><feComposite in2="d" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter><filter id="blur"><feGaussianBlur stdDeviation="2.6"/></filter></defs>'
def daun(cx,cy,r,n,s):
    o=''
    for i in range(n):
        x=cx+random.gauss(0,r/2);y=cy+random.gauss(0,r/2.6);c=random.choice(['#2f7a2c','#439a36','#5cb240','#276428'])
        o+=f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{s}" ry="{s*.34:.0f}" fill="{c}" transform="rotate({random.randint(-70,70)} {x:.0f} {y:.0f})"/>'
    return o
def latar():
    o=R(0,0,1600,720,'url(#langit)')+R(1150,430,450,120,'#6fae47')
    for x in (1350,1400,1445,1530): o+=R(x,60,11,420,'#7f9a3c')+''.join(R(x-2,y,15,5,'#566d28') for y in range(100,460,70))
    o+=daun(1420,120,170,240,34)+daun(1560,330,100,120,28)
    o+=R(0,0,1260,540,'url(#dinding)')+''.join(R(x,0,4,540,'#1d100c') for x in range(0,1260,62))
    def jendela(x,y,w,h):
        t=R(x-16,y-16,w+32,h+32,'#23140f',4)+R(x,y,w,h,'#8a7148')
        for i in range(0,w,20):
            for j in range(0,h,20):
                if (i+j)//20%2: t+=R(x+i,y+j,20,20,'#6d5736')
        return t+R(x+w//2-6,y,12,h,'#2a1912')+R(x,y+h//2-5,w,10,'#2a1912')
    o+=jendela(150,150,260,390)+jendela(850,170,220,190)
    for x in (770,1110): o+=R(x,150,64,230,'#2d6a66')+''.join(R(x+6,y,52,7,'#1d4946') for y in range(166,365,20))
    o+=R(560,170,190,150,'#f4efdf',6)+R(560,170,190,36,'#1d5c3d',6)+'<text x="655" y="196" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="19" fill="#fff">TAMAN BACA</text>'+''.join(R(578,228+i*19,60,6,'#555')+R(660,228+i*19,66,6,'#888') for i in range(5))
    o+=L('M480 0 V95','#111',4)+'<circle cx="480" cy="150" r="130" fill="url(#lampu)"/>'+E(480,108,17,20,'#fff4cf',3)
    o+=R(0,0,1600,48,'#3b2317')+R(0,46,1600,8,'#1f110c')
    for x in (20,1225): o+=R(x,0,52,590,'#5a3521')+R(x+38,0,14,590,'#3d2216')
    o+=R(0,535,1600,70,'url(#lantai)')+R(0,600,1600,16,'#726b62')+R(0,616,1600,104,'#a98d68')
    return o
def pot(x,y,c): return '<g filter="url(#garis)">'+E(x+32,y+78,46,9,'#000',0,'opacity=".25"')+S(f'M{x} {y} H{x+64} L{x+58} {y+76} H{x+6}Z',c,4)+R(x+4,y+24,56,10,'#f2eee6')+daun(x+32,y-24,46,70,17)+'</g>'

# ===== RARA: wajah hati, rambut panjang bergelombang belah tengah =====
T = '#2a1a16'                      # warna garis tepi
def P(d, f, w=1.3, x=''): return f'<path d="{d}" fill="{f}" stroke="{T}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {x}/>'
def N(d, f, o=1): return f'<path d="{d}" fill="{f}" opacity="{o}"/>'
def cermin(isi): return isi + f'<g transform="translate(1600 0) scale(-1 1)">{isi}</g>'
KULIT, BAJU, JEANS, RAMBUT = 'url(#kulitR)', 'url(#hijau)', 'url(#cel)', 'url(#rambutR)'
defs_r = ('<defs>' + G('kulitR', [(0,'#ffedcc'),(.6,'#fbe0b7'),(1,'#eec795')])
          + G('rambutR', [(0,'#262024'),(.4,'#3b3338'),(1,'#151013')])
          + '<clipPath id="mata"><path d="M810 114 Q822 101 838 109 Q828 122 810 114Z"/></clipPath></defs>')

def rambut_belakang():
    return P('M800 30 C752 28 724 62 724 108 C724 140 706 158 718 188 C730 214 700 232 712 260 '
             'C722 282 702 300 722 322 Q748 338 770 318 Q800 334 830 318 Q852 338 878 322 '
             'C898 300 878 282 888 260 C900 232 870 214 882 188 C894 158 876 140 876 108 C876 62 848 28 800 30Z', RAMBUT)

def badan():
    o = ''
    # sepatu
    o += cermin(P('M807 643 H825 C828 655 848 656 847 667 Q847 673 839 673 H806Z', '#f7f4ec')
                + L('M808 667 H845', '#cfc8ba', 2))
    # celana jeans
    o += P('M762 345 H838 C848 372 852 400 846 440 C840 478 830 502 831 525 C836 562 832 592 825 648 H807 '
           'C806 600 807 556 804 525 L800 400 L796 525 C793 556 794 600 793 648 H775 C768 592 764 562 769 525 '
           'C770 502 760 478 754 440 C748 400 752 372 762 345Z', JEANS)
    o += L('M800 358 V400', '#1c2b4c', 1.3) + cermin(L('M837 365 Q832 382 814 384', '#1c2b4c', 1.3)
         + L('M814 520 q9 5 14 1', '#1c2b4c', 1.2, .6))
    # leher
    o += P('M787 150 H813 L816 196 L819 212 Q800 224 781 212 L784 196Z', KULIT) + N('M787 160 Q800 186 813 160 L813 176 Q800 188 787 176Z', '#d5a672', .55)
    # lengan dan tangan
    o += cermin(P('M850 236 L872 250 C877 282 876 300 880 320 C886 345 888 372 889 394 L878 396 '
                  'C873 368 866 345 862 325 C855 300 852 275 848 255Z', KULIT)
                + P('M878 394 L889 393 C896 404 897 418 893 427 Q890 432 887 425 Q885 434 880 430 '
                    'C874 422 873 408 878 394Z', KULIT)
                + L('M881 405 Q878 414 881 420', '#c99a6b', 1.1))
    # atasan: badan + lengan baju dalam SATU bentuk agar menyatu dengan bahu
    o += P('M783 188 C776 198 758 198 746 203 C732 209 727 225 724 262 Q736 270 749 267 L754 238 '
           'C756 265 766 290 766 312 C766 330 758 340 756 357 Q800 366 844 357 C842 340 834 330 834 312 '
           'C834 290 844 265 846 238 L851 267 Q864 270 876 262 C873 225 868 209 854 203 C842 198 824 198 817 188 '
           'Q812 210 800 211 Q788 210 783 188Z', BAJU)
    o += L('M783 190 Q788 213 800 214 Q812 213 817 190', '#1d5a43', 2)
    o += cermin(L('M846 238 Q844 226 848 218', '#1d5a43', 1.2, .7) + L('M852 262 Q863 265 874 258', '#c5efd9', 1.2, .7))
    o += L('M770 309 q14 6 24 3 M830 320 q-12 6 -22 4', '#1d5a43', 1.3, .6)
    return o

def wajah():
    h = P('M800 42 C836 42 857 64 856 100 C856 118 853 132 844 143 C832 156 813 171 804 175 Q800 177 796 175 '
          'C787 171 768 156 756 143 C747 132 744 118 744 100 C743 64 764 42 800 42Z', KULIT)
    mata = ('<path d="M810 114 Q822 101 838 109 Q828 122 810 114Z" fill="#fffdf6"/>'
            '<g clip-path="url(#mata)">' + E(823,112,7.6,8.4,'#7a4a24') + E(823,111,4,4.6,'#25130a')
            + N('M817 116 Q823 122 829 116 Q823 119 817 116Z', '#d89c54') + '</g>')
    lentik = (L('M809 114 Q822 99 839 108', '#1d0f0b', 2.8) + L('M836 107 q4 -1 6 -4 M832 104.8 q3 -1.5 4 -4.5 M828 103.4 q1.5 -2 1.8 -4', '#1d0f0b', 1.3)
              + L('M815 118 Q826 122 835 114', '#8a5a3c', 1, .8) + L('M813 103 Q824 96 836 100', '#c29468', 1, .8)
              + N('M808 93 Q822 86 842 93 Q824 91 809 96.5Z', '#2c1b14'))
    # pantulan cahaya ditaruh di sisi yang sama pada kedua mata
    h += cermin(f'<g transform="translate(823 113) scale(1.1) translate(-823 -113)">{mata}{lentik}</g>') + E(820,108.5,2.3,2.3,'#fff') + E(774,108.5,2.3,2.3,'#fff') + E(826,115,1.1,1.1,'#fff') + E(780,115,1.1,1.1,'#fff')
    h += L('M802 126 Q804 134 805 136 Q802 140 797 138', '#c4915f', 1.4) + E(801,133,1.6,3,'#fff',0,'opacity=".6"')
    # bibir cokelat muda
    h += N('M787 153 Q794 148 800 151 Q806 148 813 153 Q800 156 787 153Z', '#aa7250')
    h += N('M788 154 Q800 157 812 154 Q807 164 800 164 Q793 164 788 154Z', '#c48f6b')
    h += L('M785 152 Q793 155.5 800 154.5 Q807 155.5 815 152', '#7d4f36', 1.3) + L('M795 159.5 h6', '#f3d5b8', 1.8, .9)
    return h

def rambut_depan():
    kiri = P('M800 33 C762 28 731 56 731 104 C731 134 719 151 731 174 C743 194 732 212 745 232 '
             'C755 249 742 265 760 290 C762 276 778 268 773 250 C766 232 781 220 771 201 C760 182 767 166 751 138 '
             'C744 114 747 92 758 80 C774 70 791 60 800 43Z', RAMBUT)
    kilau = (L('M789 41 C763 45 743 66 740 94', '#8b8088', 3.5, .6) + L('M738 130 C737 148 730 158 741 176 C752 194 743 212 754 230', '#776c74', 3, .55)
             + L('M793 47 C770 62 748 80 745 112 C742 140 750 165 759 182 C769 201 755 216 763 234 Q771 250 761 271', '#0c090a', 1.2, .8))
    return cermin(kiri + kilau) + L('M800 33 V44', '#0c090a', 1.2)

rara = (E(800,672,100,11,'#000',0,'opacity=".3"')
        + '<g filter="url(#tipis)">' + rambut_belakang() + badan() + wajah() + rambut_depan() + '</g>')
filt = ('<defs><filter id="tipis" x="-5%" y="-5%" width="110%" height="110%"><feMorphology in="SourceAlpha" operator="dilate" radius="0.7" result="d"/>'
        f'<feFlood flood-color="{T}"/><feComposite in2="d" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')

# ===================== 10 KARAKTER =====================
from playwright.sync_api import sync_playwright
T='#2a1a16'
def P(d,f,w=1.4,x=''): return f'<path d="{d}" fill="{f}" stroke="{T}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {x}/>'
def N(d,f,o=1): return f'<path d="{d}" fill="{f}" opacity="{o}"/>'
def M2(isi): return isi+f'<g transform="scale(-1 1)">{isi}</g>'
def sym(start,segs):
    """setengah kanan (dari tengah atas ke tengah bawah) -> bentuk utuh simetris"""
    pts=[start]; d=f'M{start[0]} {start[1]}'
    for c,p in segs: d+=c+' '.join(f'{x:.1f} {y:.1f}' for x,y in p); pts.append(p[-1])
    for i in range(len(segs)-1,-1,-1):
        c,p=segs[i]; back=list(reversed(p[:-1]))+[pts[i]]
        d+=c+' '.join(f'{-x:.1f} {y:.1f}' for x,y in back)
    return d+'Z'
def warna(i,a,b,c): return G(i,[(0,a),(.4,b),(1,c)])
W={'hijau':('#3f9c74','#8fd9b4','#3a8c69'),'sage':('#98aa7e','#cdd9b2','#879a6e'),'birumuda':('#8fbfe0','#cfe7f7','#7fabd0'),
'mustard':('#c89a1e','#ecc44a','#b08417'),'putihb':('#e8e6dc','#ffffff','#d5d2c6'),'ungu':('#8a70b8','#c0a9e6','#735aa0'),
'toska':('#1f7f86','#56b4b8','#19656c'),'denim':('#47709c','#7ba3cc','#365a80'),'krem':('#d5c49c','#f2e6c6','#bfac83'),
'olive':('#6b7336','#9aa355','#565d2a'),'biru':('#3f74c4','#76a7ea','#325c9e'),'jeans':('#2e4670','#5b7ab5','#22324f'),
'abu':('#70747c','#a3a8b0','#5b5f67'),'hitam':('#242428','#45454d','#18181b'),'navy':('#1f2a4d','#3b4a7c','#171f3a'),
'khaki':('#9a8a5c','#c2b283','#83744a'),'cokelat':('#4c3b2a','#73593f','#3b2e20'),
'r_hitam':('#262024','#40373d','#151013'),'r_cokelat':('#553a22','#80592f','#3d2a18'),'r_tua':('#35251b','#574030','#221710'),
'r_madu':('#8a6530','#b98f4c','#6b4c22'),'kulit':('#ffedcc','#fbe0b7','#eec795')}
def u(n): return f'url(#w_{n})'
defs_c='<defs>'+''.join(warna('w_'+k,*v) for k,v in W.items())+('<filter id="tipis" x="-10%" y="-5%" width="120%" height="110%"><feMorphology in="SourceAlpha" operator="dilate" radius="0.6" result="d"/>'
 f'<feFlood flood-color="{T}"/><feComposite in2="d" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
KU=u('kulit')

# ---------- wajah ----------
def muka(c):
    f,p,j,d,yb=c['wajah']
    seg=[('C',[(f*.65,-68),(f,-48),(f,-26)]),('C',[(f,-12),(p,-6),(p,10)]),('C',[(p,24),(j+3,32),(j,42)]),
         ('C',[(j-5,52),(d+9,yb-4),(d,yb-1)]),('Q',[(d*.5,yb+2),(0,yb+2)])]
    h=P(sym((0,-68),seg),KU)+'<g data-bagian="fitur">'
    jenis,sk,jarak=c['mata']
    bentuk={'almond':'M-14 1 Q-2 -11 15 -4 Q4 10 -14 1Z','bulat':'M-13 1 Q-8 -11 2 -10 Q13 -8 14 0 Q4 11 -13 1Z',
            'sayu':'M-14 -2 Q-2 -10 14 1 Q2 10 -14 -2Z','sipit':'M-15 2 Q-1 -7 16 -5 Q4 6 -15 2Z','lebar':'M-15 0 Q0 -12 15 -2 Q2 11 -15 0Z'}[jenis]
    cid='m'+c['id']
    mata=(f'<clipPath id="{cid}"><path d="{bentuk}"/></clipPath><path d="{bentuk}" fill="#fffdf6"/><g clip-path="url(#{cid})">'
          +E(0,-1,7.6,8.6,c.get('iris','#7a4a24'))+E(0,-2,4,4.6,'#22110a')+N('M-6 3 Q0 9 6 3 Q0 6 -6 3Z','#dc9f56')+'</g>')
    atas=bentuk.split(' Q')[0].replace('M','').split()
    garis=bentuk[:bentuk.index('Q',bentuk.index('Q')+1)] if bentuk.count('Q')==2 else ' '.join(bentuk.split(' Q')[:-1])
    xe,ye=[float(v) for v in garis.split()[-2:]]
    mata+=L(garis,'#1d0f0b',2.6)+L(f'M{xe-2} {ye} q4 -1 6 -4 M{xe-6} {ye-2} q3 -2 4 -5 M{xe-10} {ye-3.5} q1.5 -2 2 -4','#1d0f0b',1.3)
    for m in (-1,1):
        h+=(f'<g class="mata" data-cy="5"><g transform="translate({m*jarak} 5) scale({m*sk} {sk})">{mata}</g>'
            +E(m*jarak-3,0,2.2,2.2,'#fff')+E(m*jarak+3,7,1,1,'#fff')+'</g>')
    alis={'lengkung':'M9 -15 Q23 -25 42 -14 Q24 -20 10 -11Z','lurus':'M9 -16 L40 -18 Q44 -16 41 -15 L10 -11Z',
          'lembut':'M10 -13 Q25 -21 41 -13 Q25 -17 11 -10Z','tebal':'M9 -17 Q24 -24 42 -15 Q43 -12 39 -12 Q23 -17 10 -11Z',
          'naik':'M10 -15 Q26 -25 41 -19 Q26 -19 11 -11Z'}[c['alis']]
    h+=M2(f'<g data-bagian="alis" data-px="25" data-py="-16">{N(alis,"#33201a")}</g>')
    h+={'kecil':L('M-3 28 Q0 31 4 28','#bd8a5c',1.6),'mancung':L('M2 14 Q4 24 6 28 Q2 32 -4 29','#bd8a5c',1.5),
        'bulat':L('M-6 27 Q-6 32 -1 30 Q0 33 4 30 Q8 32 7 26','#bd8a5c',1.4),'lebar':L('M-8 28 Q-5 33 0 30 Q5 33 8 28','#bd8a5c',1.6),
        'tegas':L('M3 10 L4 25 Q7 31 -3 30','#bd8a5c',1.5)}[c['hidung']]+E(0,23,1.6,3,'#fff',0,'opacity=".6"')
    lb,tb=c['bibir']
    h+='<g data-mulut="netral">'
    h+=N(f'M{-lb} 46 Q-6 {46-tb*.7} 0 {46-tb*.3} Q6 {46-tb*.7} {lb} 46 Q0 49 {-lb} 46Z','#a87050')
    h+=N(f'M{-lb+1} 47 Q0 50 {lb-1} 47 Q{lb*.5} {47+tb*1.3} 0 {47+tb*1.3} Q{-lb*.5} {47+tb*1.3} {-lb+1} 47Z','#c4906c')
    h+=L(f'M{-lb-2} 45 Q-6 48.5 0 47.5 Q6 48.5 {lb+2} 45','#7d4f36',1.3)
    def varian(n,isi): return f'<g data-mulut="{n}" opacity="0">{isi}</g>'
    h+='</g>'
    h+=varian('senyum',P(f'M{-lb-4} 44 Q0 50 {lb+4} 44 Q{lb*.6} 60 0 60 Q{-lb*.6} 60 {-lb-4} 44Z','#fffdf6',2.4).replace(f'stroke="{T}"','stroke="#a8604a"'))
    h+=varian('sedih',L(f'M{-lb} 53 Q0 42 {lb} 53','#8a4f3c',3.2))
    h+=varian('marah',L(f'M{-lb-1} 52 Q0 44 {lb+1} 52','#6e3426',4)+L('M-5 56 h10','#a87050',2))
    h+=varian('kaget',E(0,52,6.5,9,'#4a1c1c'))
    h+=varian('buka',E(0,49,lb*.7,7,'#4a1c1c')+N(f'M{-lb*.45} 53 Q0 49 {lb*.45} 53 Q0 57 {-lb*.45} 53Z','#c96a6a'))
    return h+'</g>'

# ---------- rambut: (belakang, depan) ----------
def kilau(): return M2(L('M-12 -72 Q-46 -64 -55 -32','#fff',4,.22))
def rambut(c):
    g=c['rambut']; H=u(c['wr'])
    if g=='gelombang':   # panjang bergelombang, belah tengah
        bk=P(sym((0,-80),[('C',[(48,-82),(76,-46),(76,0)]),('C',[(76,32),(94,50),(82,80)]),('C',[(70,106),(100,124),(88,152)]),('C',[(78,174),(98,194),(78,214)]),('Q',[(52,230),(30,210)]),('L',[(0,205)])]),H)
        dp=M2(P('M0 -75 C-38 -80 -69 -52 -69 -4 C-69 30 -85 45 -69 66 C-57 86 -68 104 -55 124 C-45 141 -58 157 -40 182 C-38 168 -22 160 -27 142 C-34 124 -19 112 -29 93 C-40 74 -33 58 -49 30 C-56 6 -53 -16 -42 -28 C-26 -38 -9 -48 0 -65Z',H))
    elif g=='flip':      # sebahu, ujung melengkung keluar, poni tipis
        bk=P(sym((0,-82),[('C',[(52,-84),(78,-44),(74,4)]),('C',[(72,38),(80,56),(72,72)]),('Q',[(76,86),(94,88)]),('Q',[(64,112),(30,94)]),('L',[(0,96)])]),H)
        dp=M2(P('M0 -77 C-46 -80 -72 -46 -68 4 C-65 36 -76 56 -68 74 Q-70 86 -86 90 Q-60 108 -47 84 C-42 62 -56 36 -52 6 C-50 -22 -36 -40 -16 -50Z',H))
        dp+=''.join(P(f'M{x-13} -66 Q{x-3} -76 {x+8} -68 Q{x+9} -42 {x+1} -22 Q{x-2} -40 {x-13} -66Z',H,1) for x in (-34,-16,3,22,40))+P('M-60 -40 Q-48 -80 0 -78 Q48 -80 60 -40 Q32 -64 0 -62 Q-32 -64 -60 -40Z',H,1)
    elif g=='lurus':     # hitam lurus panjang, poni samping
        bk=P(sym((0,-80),[('C',[(50,-80),(74,-44),(74,4)]),('L',[(84,196)]),('Q',[(58,208),(36,200)]),('L',[(0,200)])]),H)
        dp=(P('M14 -76 C-34 -84 -70 -54 -70 0 L-74 162 Q-60 172 -48 160 L-52 20 C-52 0 -52 -12 -48 -18 C-22 -24 4 -44 14 -76Z',H)
            +P('M14 -76 C52 -80 70 -46 70 0 L74 162 Q60 172 48 160 L52 14 C54 -14 46 -30 34 -40 Q20 -52 14 -76Z',H)
            +P('M18 -75 C-6 -58 -28 -44 -55 -10 C-28 -22 6 -30 36 -50Z',H,1))
    elif g=='lob':       # lob bergelombang, curtain bangs
        bk=P(sym((0,-82),[('C',[(54,-84),(80,-44),(76,2)]),('C',[(74,26),(92,40),(80,60)]),('C',[(72,76),(92,90),(74,108)]),('Q',[(48,118),(28,100)]),('L',[(0,100)])]),H)
        dp=M2(P('M0 -77 C-42 -82 -74 -48 -70 0 C-68 28 -84 42 -70 62 C-60 78 -76 94 -58 106 C-44 100 -40 90 -47 78 C-38 62 -54 46 -51 26 L-49 6 C-44 -6 -30 -10 -20 -26 C-10 -40 -4 -52 0 -66Z',H))
    elif g=='ekor':      # ekor kuda tinggi menyamping
        bk=(P('M30 -70 C82 -104 118 -54 100 -10 C86 26 122 56 92 96 C92 66 70 54 72 24 C74 -10 62 -36 36 -48Z',H)
            +P(sym((0,-76),[('C',[(46,-76),(68,-44),(66,0)]),('Q',[(62,26),(40,30)]),('L',[(0,30)])]),H))
        dp=(P('M-12 -74 C-48 -76 -68 -44 -63 6 L-54 24 C-56 -4 -52 -22 -38 -36 C-10 -32 30 -42 52 -24 L62 8 C74 -36 56 -76 -12 -74Z',H)
            +E(42,-66,9,9,u('toska'),2))
    elif g=='keriting':  # keriting mengembang
        import math
        bulat=[(math.cos(a)*r, -6+math.sin(a)*r*1.02) for r,n in ((78,20),) for a in [2*math.pi*i/n for i in range(n)]]
        bulat+= [(x,y) for x in (-72,72) for y in (30,52)]+[(-52,66),(52,66)]
        bk=''.join(E(x,y,19,19,H,2) for x,y in bulat)+E(0,-4,80,76,H)
        dp=''.join(E(x,y,r,r,H,2) for x,y,r in ((-50,-44,17),(-30,-60,18),(-6,-66,19),(20,-63,18),(43,-50,18),(58,-28,14),(-60,-22,14),(-63,4,12),(63,-2,12),(-64,28,13),(64,26,13)))
    elif g=='cepol':     # sanggul di puncak kepala
        bk=E(0,-83,30,23,H,2)+L('M-18 -92 Q0 -108 18 -88 Q4 -74 -10 -84','#000',2,.45)
        dp=(P(sym((0,-77),[('C',[(46,-78),(70,-44),(63,8)]),('C',[(56,-22),(46,-42),(30,-48)]),('Q',[(14,-58),(0,-56)])]),H)
            +M2(L('M-56 -22 Q-66 8 -56 34 Q-52 46 -60 54','#33201a',3)))
    elif g=='bob':       # bob rata, poni penuh
        bk=P(sym((0,-82),[('C',[(56,-84),(80,-44),(78,6)]),('L',[(80,62)]),('Q',[(64,74),(36,66)]),('L',[(0,66)])]),H)
        dp=P(sym((0,-80),[('C',[(50,-80),(76,-46),(73,8)]),('L',[(73,64)]),('Q',[(58,72),(48,62)]),('L',[(48,-14)]),('Q',[(46,-26),(30,-23)]),('Q',[(14,-20),(0,-24)])]),H)+L('M-22 -54 L-24 -27 M2 -56 L2 -28 M26 -54 L28 -27','#000',1.2,.4)
    elif g=='pixie':     # pendek menyamping
        bk=P(sym((0,-80),[('C',[(48,-80),(72,-48),(68,0)]),('Q',[(66,28),(50,40)]),('L',[(0,30)])]),H)
        dp=(P('M-20 -76 C-56 -74 -72 -40 -64 6 L-54 30 Q-58 2 -50 -18 Q-42 -28 -34 -38 C-4 -20 30 -14 58 -4 Q52 -16 46 -20 Q58 -18 62 -8 L58 28 Q76 -2 68 -40 C56 -76 20 -84 -20 -76Z',H)
            +L('M-30 -62 Q4 -38 40 -26 M-12 -70 Q26 -56 52 -30','#000',1.3,.45))
    elif g=='kepang':    # dua kepang, belah tengah
        bk=P(sym((0,-78),[('C',[(48,-78),(72,-44),(68,4)]),('Q',[(66,40),(40,44)]),('L',[(0,44)])]),H)
        ikal=''.join(E(61+(i%2)*4,30+i*19,13-i*.6,14,H,2) for i in range(6))+E(63,145,8,7,u('mustard'),2)+P('M57 150 Q52 168 58 176 Q64 166 70 174 Q74 162 69 150Z',H)
        dp=M2(P('M0 -74 C-40 -80 -70 -46 -66 6 L-62 34 Q-52 40 -50 28 L-52 4 C-48 -30 -24 -38 0 -62Z',H)+ikal)
    return bk, dp+kilau()

# ---------- badan ----------
def sendi(nama,px,py,isi):
    return f'<g data-bagian="{nama}" data-px="{px:.0f}" data-py="{py:.0f}">{isi}</g>'
_siku=[0]
def bersiku(nama,ex,ey,r,warna_isi,isi):
    """pecah lengan di siku: lengan atas + lengan bawah (sendi), dengan bulatan penutup sambungan"""
    _siku[0]+=1; i=f'sk{_siku[0]}'
    bulat=f'<circle cx="{ex:.1f}" cy="{ey}" r="{r:.1f}"'
    def klip(n,y,h): return f'<clipPath id="{n}"><rect x="-400" y="{y}" width="800" height="{h}"/>{bulat}/></clipPath>'
    return (klip(i+'a',-700,700+ey)+klip(i+'b',ey,400)
            +f'{bulat} fill="{warna_isi}" stroke="{T}" stroke-width="1.4"/>'
            +f'<g clip-path="url(#{i}a)">{isi}</g>'
            +sendi(nama,ex,ey,f'<g clip-path="url(#{i}b)">{isi}</g>'))

def dua_lengan(S_,isi,siku=None):
    """siku=(x,y,radius,warna) bila lengan ini bisa ditekuk"""
    kn=kr=isi
    if siku: kn=bersiku('siku_kanan',*siku,isi); kr=bersiku('siku_kiri',*siku,isi)
    return (sendi('lengan_kanan',S_-14,-440,kn)
            +'<g transform="scale(-1 1)">'+sendi('lengan_kiri',S_-14,-440,kr)+'</g>')

def lerp(y,titik):
    for (y0,v0),(y1,v1) in zip(titik,titik[1:]):
        if y<=y1: t=max(0,(y-y0)/(y1-y0)); return v0+(v1-v0)*t
    return titik[-1][1]
def badan(c):
    S_,Wa,Hi,K_=c['badan']               # setengah lebar: bahu, pinggang, pinggul; tebal kaki
    ds=S_-60; dw=max(ds, Hi-50, Wa-34)
    geser=lambda y: lerp(y,[(-445,ds),(-290,dw+2),(0,dw+2)])
    def A(pts): return ' '.join(f'{x+geser(y):.1f} {y}' for x,y in pts)
    g=max(0,K_-1)*7                      # tambahan tebal lengan
    atas,tipe=c['atasan'],c['bawah']; a=u(atas[1]); b=u(tipe[1]); o=''
    kaki=lambda x:x*(.5+.5*K_)
    awal=len(o)
    # sepatu
    o+=M2(P(f'M7 -29 L{14+9*K_:.0f} -29 C{kaki(30)} -17 {kaki(48)} -16 {kaki(47)} -5 Q{kaki(47)} 1 {kaki(38)} 1 L6 1Z','#f8f6f0')+L(f'M8 -4 L{kaki(45):.0f} -4','#cfc8ba',2))
    paha=Hi; lutut=8+24*K_+max(0,K_-1.3)*40; betis=7+21*K_+max(0,K_-1.3)*20; dalam=max(3,9-6*(K_-1)*3)
    if tipe[0] in ('celana','lebar'):
        if tipe[0]=='celana': luar=[(paha+2,-272),(lutut+6,-192),(lutut,-150),(betis+7,-100),(betis,-27)]
        else: luar=[(paha+4,-262),(paha-2,-190),(paha,-140),(paha+2,-80),(paha+4,-24)]
        (x1,y1),(x2,y2),(x3,y3),(x4,y4),(x5,y5)=luar
        o+=P(sym((0,-327),[('L',[(Wa+4,-327)]),('C',[(Hi+1,-305),(Hi+3,-290),(x1,y1)]),('C',[(x1-2,-235),(x2,-215),(x2,y2)]),
              ('C',[(x2,-175),(x3,-168),(x3,y3)]),('C',[(x4,-130),(x4,y4),(x5,y5)]),('L',[(dalam,y5)]),('C',[(dalam-1,-90),(dalam,-130),(dalam,-155)]),('L',[(1,-276)]),('L',[(0,-276)])]),b)
        o+=L('M0 -318 L0 -278','#000',1.3,.4)+M2(L(f'M{Wa} -308 Q{Wa-5} -291 14 -289','#000',1.3,.4))
    else:
        o+=M2(P(f'M4 -240 L{paha-6} -240 C{paha-10} -185 {lutut-4} -170 {lutut-3} -150 C{betis+3} -115 {betis-2} -70 {betis-4} -27 L11 -27 C10 -70 3 -115 7 -150 Q3 -190 4 -240Z',KU))
    if c.get('rig_duduk'): o=o[:awal]+kaki_berdiri(o[awal:])
    # leher dan dada atas
    o+=P('M-13 -522 L13 -522 L15 -478 L19 -462 Q0 -450 -19 -462 L-15 -478Z',KU)+N('M-13 -510 Q0 -484 13 -510 L13 -496 Q0 -484 -13 -496Z','#d5a672',.55)
    # lengan
    o+=dua_lengan(S_,P(f'M{A([(42,-442)])} L{A([(66+g,-424)])} C{A([(73+g,-395),(74+g,-370),(76+g,-350)])} C{A([(80+g,-320),(82+g,-298),(83+g,-278)])} L{A([(72,-276)])} C{A([(68,-302),(61,-325),(57,-345)])} C{A([(50,-372),(46,-398),(42,-418)])}Z',KU)
          +P(f'M{A([(72,-278)])} L{A([(83+g,-279)])} C{A([(90+g,-268),(91+g,-254),(87+g,-244)])} Q{A([(84+g,-240),(81+g,-246)])} Q{A([(79+g,-237),(74+g,-242)])} C{A([(68,-250),(67,-265),(72,-278)])}Z',KU),(66+g/2+geser(-358),-358,10+g/2,KU))
    hem={'sedang':-314,'panjang':-262,'masuk':-326}[atas[2]]
    hw=(Wa+8 if atas[2]=='masuk' else Hi+5 if atas[2]=='panjang' else Hi+2)
    pinggang=[('C',[(S_-18,-398),(Wa,-384),(Wa,-362)]),('C',[(Wa,-342),(hw-2,-334),(hw,hem)]),('Q',[(hw*.5,hem+9),(0,hem+9)])]
    if atas[0]=='tanktop':
        o+=P(sym((0,-468),[('C',[(14,-468),(20,-470),(24,-472)]),('C',[(46,-466),(S_-8,-458),(S_-9,-436)]),('C',[(S_-10,-420),(S_-14,-410),(S_-18,-405)])]+pinggang),KU)
        o+=P(sym((0,-432),[('Q',[(20,-448),(S_-17,-434)]),('C',[(S_-13,-420),(S_-17,-405),(S_-18,-398)])]+pinggang),a)
        o+=M2(L(f'M{S_-24} -438 L24 -470','#8a9c70',4))
    elif atas[0] in ('pendek','panjang'):
        kerah=18 if atas[0]=='pendek' else 16
        o+=P(sym((0,-452),[('Q',[(kerah-2,-453),(kerah,-475)]),('C',[(26,-467),(40,-466),(S_-14,-463)]),
                 ('C',[(S_-6,-456),(S_-12,-430),(S_-18,-404)]),('C',[(S_-20,-396),(Wa,-384),(Wa,-362)])]+pinggang[1:]),a)
        o+=L(f'M{-kerah} -475 Q{-kerah+3} -451 0 -451 Q{kerah-3} -451 {kerah} -475','#000',2,.35)
        if atas[0]=='pendek':
            d=f'M{S_-18} -463 C{S_-6} -463 {S_+2} -450 {S_+6+g:.0f} -408 Q{S_-6+g:.0f} -400 {S_-18} -403 L{S_-20} -426 Q{S_-30} -455 {S_-18} -463Z'
        else:
            d=(f'M{S_-18} -463 C{S_-2} -464 {S_+6+g:.0f} -448 {S_+10+g:.0f} -412 C{80+g+geser(-370):.0f} -370 {86+g+geser(-320):.0f} -320 {86+g+geser(-276):.0f} -274 '
               f'L{69+geser(-274):.0f} -272 C{62+geser(-320):.0f} -320 {S_-12} -390 {S_-20} -426 Q{S_-30} -455 {S_-18} -463Z')
        o+=dua_lengan(S_,P(d,a),(66+g/2+geser(-358),-358,13+g/2,a) if atas[0]=='panjang' else None)
    # rok / gaun menutup bagian atas kaki
    if tipe[0] in ('rok','rokpanjang'):
        awal_rok=len(o); bw=Hi+26
        yr=-172 if tipe[0]=='rok' else -48
        o+=P(sym((0,-332),[('L',[(Wa+4,-332)]),('C',[(Hi+4,-305),(bw-6,-240),(bw,yr)]),('Q',[(bw*.5,yr+12),(0,yr+9)])]),b)
        o+=M2(L(f'M{Wa*.5} -322 Q{bw*.4} -260 {bw*.55} {yr+4}','#000',1.6,.25))+L(f'M{-Wa-4} -326 Q0 -320 {Wa+4} -326','#000',3,.3)
        if c.get('rig_duduk'): o=o[:awal_rok]+kaki_berdiri(o[awal_rok:])
    # hiasan
    for h in c.get('aksen',[]):
        if h=='kemeja': o+=M2(P('M0 -450 L18 -477 L28 -462 L9 -440Z','#eaf6ff'))+''.join(E(0,y,3,3,'#fff',2) for y in (-420,-395,-370,-345))+L('M0 -445 L0 -318','#000',1.3,.3)
        if h=='blus': o+=M2(P('M1 -450 Q22 -440 30 -466 L17 -476Z','#fff'))+E(0,-448,4,4,u('navy'),2)
        if h=='kalung': o+=L('M-17 -473 Q0 -430 17 -473 M-20 -471 Q0 -408 20 -471','#d9bc62',1.6)+E(0,-452,4,3,'#9cc4e4',2)+E(0,-439.5,3,3,'#f4e3a8',2)
        if h=='rajut': o+=''.join(L(f'M{-Wa+4} {y} q{(Wa-4)/2} 6 {Wa-4} 0 t{Wa-4} 0','#fff',1.6,.45) for y in (-405,-385,-365))+L(f'M{-hw} {hem-7} Q0 {hem+3} {hw} {hem-7}','#000',2,.3)
        if h=='tunik': o+=L('M0 -450 L0 -405','#f4e3a8',2.5)+L(f'M{-hw+3} {hem-6} Q0 {hem+4} {hw-3} {hem-6}','#f4e3a8',4)+L(f'M{-Wa} -362 Q0 -354 {Wa} -362','#f4e3a8',3)
        if h=='jaket': o+=P(sym((0,-450),[('L',[(13,-468)]),('L',[(15,-316)]),('L',[(0,-316)])]),u('putihb'))+M2(P('M15 -474 L34 -458 L27 -438 L14 -420Z',u('denim'))+P(f'M24 -412 h{S_-42} v20 h{-(S_-42)}Z','none')+E(20,-370,3,3,'#e8d9a0',2))
        if h=='overall':
            o+=P(sym((0,-408),[('L',[(28,-408)]),('L',[(31,-356)]),('L',[(Wa+1,-356)]),('L',[(Wa+4,-322)]),('L',[(0,-322)])]),b)
            o+=M2(P(f'M20 -408 L30 -408 L{S_-20} -464 L{S_-30} -466Z',b)+E(23,-401,4,4,'#e8d9a0',2))+P('M-15 -390 L15 -390 L13 -368 Q0 -362 -13 -368Z','none')
        if h=='sabuk': o+=P(sym((0,-366),[('L',[(Wa,-366)]),('L',[(Wa,-354)]),('L',[(0,-354)])]),u('cokelat'))+P('M-7 -367 h14 v14 h-14Z','#e8d9a0')
    return o


W.update({'r_abu':('#77767a','#a9a8ab','#5e5d61'),'r_putih':('#b7b5b2','#e4e2de','#9c9a98'),'batik':('#5a4326','#8c6c3e','#453219')})
defs_c='<defs>'+''.join(warna('w_'+k,*v) for k,v in W.items())+defs_c[defs_c.index('<filter'):]

def halus(pts):
    d=f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'; n=len(pts)
    for i in range(n):
        p0,p1,p2,p3=[pts[(i+k-1)%n] for k in range(4)]
        d+=f'C{p1[0]+(p2[0]-p0[0])/6:.1f} {p1[1]+(p2[1]-p0[1])/6:.1f} {p2[0]-(p3[0]-p1[0])/6:.1f} {p2[1]-(p3[1]-p1[1])/6:.1f} {p2[0]:.1f} {p2[1]:.1f}'
    return d+'Z'

# panjang, ombak(amplitudo, periode), ujung, belah samping, lebar, tinggi puncak, lapisan
def rambut(c):
    s=c['gaya']; H=u(c['wr'])
    f,p,j,dg,yb=c['wajah']
    kid=c['grup'] in ('kecil','sd')
    L_=s['p']*(.78 if kid else 1); a,per=s.get('o',(0,60)); end=s.get('u','bulat'); side=s.get('samping',False)
    w=max(p,j)+15+s.get('l',0); top=-80-s.get('t',0); asim=s.get('asim',0)
    def tepi(m,L2):
        pts=[(m*w*.66,top+14),(m*w*.96,-38)]
        n=max(3,int((L2-0)/(per/4))) if a else 4
        for i in range(n+1):
            t=i/n; y=L2*t
            x=w+ (a*math.sin(2*math.pi*y/per) if a else 0)
            if end=='V': x-=max(0,t-.5)*w*.9
            if end=='masuk': x-=max(0,t-.6)**2*70
            if end=='luar': x+=max(0,t-.7)*65
            if end=='lebar': x+=t*t*22
            if end=='bulat': x-=max(0,t-.8)*60
            pts.append((m*x,y))
        return pts
    kanan=tepi(1,L_); kiri=tepi(-1,L_+asim)
    xr=abs(kanan[-1][0]); xl=abs(kiri[-1][0])
    if end=='V': bawah=[(xr*.55,L_+14),(0,L_+30),(-xl*.55,L_+asim+14)]
    elif end=='rata': bawah=[(xr*.6,L_+4),(0,L_+4),(-xl*.6,L_+asim+4)]
    else: bawah=[(xr*.65,L_+14),(xr*.3,L_+4),(0,L_+12),(-xl*.3,L_+asim+4),(-xl*.65,L_+asim+14)]
    bk=P(halus([(0,top)]+kanan+bawah+kiri[::-1]),H)

    # helai depan membingkai wajah
    def helai(m,L2):
        e=min(L2*.86,L2-8); x0=p+13+s.get('l',0)*.5; luar=[]; dalam=[]
        for i in range(9):
            t=i/8; y=-4+(e+4)*t
            tarik=min(1,max(0,(y-45)/90))
            tengah=(x0-7)*(1-tarik)+50*tarik + (a*.7*math.sin(2*math.pi*y/per) if a else 0)
            lebar=(10+s.get('l',0)*.3)*(1-.75*max(0,t-.6)/.4)
            if end=='luar' and t>.8: tengah+=(t-.8)*50
            if end=='masuk' and t>.8: tengah-=(t-.8)*40
            luar.append((m*(tengah+lebar),y)); dalam.append((m*(tengah-lebar),y))
        part=-22 if side else 0
        atas=[(part,top+7),(m*p*.72+part*.2,top+18),(m*(p+10),-40)]
        dahi=[(m*(p-7),-24),(m*p*.62,-48),(part+m*5,-63)]
        return P(halus(atas+luar+dalam[::-1]+dahi),H,1.2)+L(f'M{m*(p*.5)} {top+16} C{m*(p+6)} -50 {m*(p+4)} -10 {m*(luar[3][0]*m-7):.0f} {luar[3][1]:.0f}','#fff',2.5,.22)
    dp=helai(1,L_)+helai(-1,L_+asim)
    if s.get('lapis'):
        e=min(66,L_-10)
        dp+=M2(P(f'M{p-2} -40 C{p+16} -12 {p-12} 18 {p-2} 40 Q{p+4} 56 {p+17} {e} Q{p-10} {e-4} {p-12} {e-30} C{p-18} 12 {p+2} -8 {p-6} -28Z',H,1))
    # poni
    k=f/56; poni=s.get('poni','')
    def sk(isi): return f'<g transform="scale({k:.2f} 1)">{isi}</g>'
    if poni=='curtain':
        dp+=sk(M2(P('M0 -73 C-2 -52 -16 -38 -30 -28 C-42 -19 -48 -4 -58 18 C-64 -8 -62 -46 -42 -64 C-28 -76 -8 -78 0 -73Z',H,1.2)))
    elif poni=='samping':
        dp+=sk(P('M-26 -76 C12 -88 60 -68 62 -28 Q66 -8 60 6 Q52 -18 40 -23 Q48 -18 44 -12 C22 -36 -10 -25 -54 -14 C-52 -34 -44 -62 -26 -76Z',H,1.2)+L('M-22 -68 C-4 -46 -24 -32 -44 -22 M-8 -68 C14 -48 34 -40 48 -30','#000',1.2,.35))
    elif poni in ('tipis','tipispanjang'):
        yy=-22 if poni=='tipis' else -13
        dp+=sk(P('M-56 -36 Q-46 -80 0 -78 Q46 -80 56 -36 Q30 -60 0 -58 Q-30 -60 -56 -36Z',H,1)
               +P(f'M-52 -46 Q0 -78 52 -46 Q48 -36 40 {yy-8} Q20 {yy-16} 0 {yy-14} Q-20 {yy-16} -40 {yy-8} Q-48 -36 -52 -46Z',H,.8,'opacity=".45"')
               +''.join(P(f'M{x-6} -60 Q{x} -66 {x+6} -60 Q{x+6} -38 {x+1} {yy+(0 if abs(x)<30 else 5)} Q{x-1} {yy+2+(0 if abs(x)<30 else 5)} {x-2} {yy-1+(0 if abs(x)<30 else 5)} Q{x-1} -40 {x-6} -60Z',H,.7) for x in (-40,-29,-18,-7,4,15,26,37)))
    elif poni=='penuh':
        dp+=sk(P('M-58 -12 C-66 -66 -34 -80 0 -80 C34 -80 66 -66 58 -12 Q46 -26 28 -23 Q0 -19 -28 -23 Q-46 -26 -58 -12Z',H,1.2)+L('M-28 -58 L-30 -27 M-6 -62 L-7 -25 M16 -60 L17 -25 M36 -54 L40 -27','#000',1.1,.35))
    dp+=L(f'M-44 {top+24} Q-24 {top+7} 0 {top+9}','#fff',4,.24)+L(f'M14 {top+10} Q36 {top+14} 48 {top+30}','#fff',4,.2)
    if s.get('keriting'):
        dp+=''.join(L(f'M{m*(w-4)} {y} q{m*14} 6 {m*4} 16 q{-m*12} 4 {-m*8} -6','#fff',2.2,.28) for m in (1,-1) for y in range(6,int(L_)-6,30))
    return bk,dp

def GY(p,poni='',**k): return dict(p=p,poni=poni,**k)
def buat(grup,bentuk,gaya,wr,baju,bawah,aksen=(),mata='bulat',alis='lembut',hidung='kecil',bibir=(12,8),b=None):
    return dict(grup=grup,bentuk=bentuk,gaya=gaya,wr=wr,atasan=baju,bawah=bawah,aksen=list(aksen),mata0=mata,alis=alis,hidung=hidung,bibir=bibir,bdn=b)
BENTUK={'oval':(52,56,40,14,70),'bulat':(56,64,55,22,62),'persegi':(58,59,55,28,64),'hati':(58,58,35,4,68),'berlian':(43,62,36,8,69),
        'lonjong':(47,50,43,18,76),'panjang':(52,53,50,26,74),'segitiga':(44,54,59,26,65),'segitiga_terbalik':(65,58,32,8,67)}
P_=lambda c,h='sedang':('pendek',c,h); J=lambda c,h='sedang':('panjang',c,h)
Rk=lambda c:('rok',c); Cl=lambda c:('celana',c); RP=lambda c:('rokpanjang',c)
KAR=[
 # --- anak kecil (4)
 buat('kecil','bulat',GY(92,'samping',o=(7,54),samping=True),'r_hitam',P_('mustard'),Cl('jeans'),b=(56,40,46,1.15)),
 buat('kecil','hati',GY(98,'tipis',u='masuk'),'r_cokelat',P_('toska','panjang'),Rk('toska'),mata='lebar',b=(54,36,44,1.05)),
 buat('kecil','oval',GY(150,'curtain',o=(7,70),lapis=True),'r_tua',P_('krem'),Cl('biru'),['overall'],mata='bulat',b=(54,38,44,1.1)),
 buat('kecil','persegi',GY(120,'tipis',o=(8,48),lapis=True),'r_hitam',P_('ungu','panjang'),Rk('ungu'),hidung='bulat',b=(58,42,48,1.2)),
 # --- SD (5)
 buat('sd','lonjong',GY(88,'penuh',u='rata'),'r_hitam',P_('putihb','masuk'),Rk('navy'),['dasi','ransel'],mata='almond',b=(52,30,40,.9)),
 buat('sd','berlian',GY(100,'samping',u='luar',samping=True),'r_cokelat',P_('khaki','masuk'),Rk('cokelat'),['dasi','sabuk'],mata='lebar',b=(55,33,44,1.0)),
 buat('sd','segitiga',GY(165,'curtain',o=(13,44),l=8,keriting=True),'r_tua',P_('putihb','masuk'),Rk('toska'),['dasi'],mata='bulat',b=(55,37,48,1.12)),
 buat('sd','segitiga_terbalik',GY(160,'tipis',o=(8,64),u='lebar'),'r_hitam',P_('putihb','masuk'),Rk('navy'),['dasi','ransel'],mata='sayu',b=(56,34,44,1.0)),
 buat('sd','panjang',GY(120,'tipis',o=(9,66),l=6),'r_cokelat',P_('khaki','masuk'),Cl('cokelat'),['dasi','sabuk'],mata='almond',alis='lurus',b=(58,36,45,1.05)),
 # --- muda (6)
 buat('muda','oval',GY(198,'',u='rata'),'r_hitam',J('birumuda','masuk'),Cl('abu'),['kemeja'],mata='almond',alis='lurus',hidung='mancung',b=(58,30,44,.95)),
 buat('muda','bulat',GY(178,'samping',o=(6,90),u='V',samping=True,lapis=True,t=5),'r_tua',P_('hijau'),Cl('jeans'),mata='bulat',b=(65,42,58,1.2)),
 buat('muda','hati',GY(105,'curtain',u='masuk'),'r_hitam',P_('mustard','masuk'),Cl('hitam'),['sabuk'],mata='almond',alis='lengkung',hidung='mancung',b=(58,31,46,1.0)),
 buat('muda','berlian',GY(72,'tipis',u='masuk',lapis=True,l=4),'r_madu',('tanktop','sage','sedang'),Cl('krem'),['kalung'],mata='lebar',alis='lembut',b=(60,32,48,1.0)),
 buat('muda','persegi',GY(108,'curtain',o=(9,56),asim=0,lapis=True),'r_cokelat',J('denim'),Cl('khaki'),['jaket'],mata='sipit',alis='tebal',hidung='tegas',bibir=(14,8),b=(68,40,50,1.1)),
 buat('muda','lonjong',GY(68,'penuh',u='rata',l=8),'r_hitam',P_('putihb','masuk'),Rk('navy'),['blus'],mata='sayu',hidung='tegas',b=(56,29,43,.92)),
 # --- tua (3)
 buat('tua','panjang',GY(98,'samping',o=(7,50),samping=True),'r_abu',J('ungu','panjang'),RP('batik'),['rajut'],mata='sayu',alis='lembut',hidung='tegas',b=(62,42,54,1.15)),
 buat('tua','segitiga',GY(110,'curtain',o=(8,52),u='lebar',t=4),'r_putih',J('toska','panjang'),RP('cokelat'),['tunik','kacamata'],mata='sayu',hidung='bulat',b=(62,48,68,1.3)),
 buat('tua','bulat',GY(70,'samping',u='masuk',samping=True,l=4),'r_abu',J('krem','panjang'),RP('navy'),['blus'],mata='sipit',hidung='lebar',b=(66,52,64,1.3)),
]
UKURAN={'kecil':(.66,.57,.86),'sd':(.76,.74,.9),'muda':(.95,.97,1.0),'tua':(.95,.92,.98)}
for i,c in enumerate(KAR):
    c['id']=f'{i+1:02d}'; g=c['grup']; w=BENTUK[c['bentuk']]
    if g in ('kecil','sd'):
        t=.25 if g=='kecil' else .12
        w=tuple(a*(1-t)+b_*t for a,b_ in zip(w,(56,62,50,18,60)))
    c['wajah']=tuple(round(v) for v in w)
    c['mata']=(c['mata0'],{'kecil':1.14,'sd':1.08,'muda':1.02,'tua':.88}[g],24 if c['wajah'][1]<60 else 26)
    c['badan']=c['bdn']
    if g in ('kecil','sd'): c['bibir']=(10,7)

def orang(c,x,y=672):
    bk,dp=rambut(c); kx,ky,hk=UKURAN[c['grup']]
    hy=-496*ky-68*hk
    kepala=lambda isi:f'<g transform="translate(0 {hy:.0f}) scale({hk})">{isi}</g>'
    m=muka(c)
    if c['grup']=='tua':
        m=m.replace('#33201a','#77716d')+L('M-22 -42 Q0 -47 22 -42','#c49a70',1.3,.8)+M2(L('M41 1 l8 -3 M41 7 l8 2 M14 32 Q23 40 22 50','#c49a70',1.3)+L('M13 17 Q24 21 36 15','#c49a70',1.1,.7))
    bd=badan(c)
    if 'dasi' in c['aksen']:
        wd=u(c['bawah'][1]); bd+=M2(P('M1 -450 Q22 -440 28 -466 L17 -476Z','#fff'))+P('M-6 -450 L6 -450 L4 -440 L10 -394 L0 -380 L-10 -394 L-4 -440Z',wd)
    if 'ransel' in c['aksen']:
        bd+=M2(P('M32 -464 L45 -460 C48 -420 46 -385 52 -355 L40 -352 C34 -390 35 -428 32 -464Z',u('toska')))
    if 'kacamata' in c['aksen']:
        dp+=M2(f'<rect x="7" y="-7" width="35" height="25" rx="11" fill="#cfe7f7" fill-opacity=".12" stroke="#4a3a2a" stroke-width="2.6"/>'+L('M42 2 L56 -1','#4a3a2a',2.2))+L('M-7 3 Q0 -2 7 3','#4a3a2a',2.2)
    return (f'<g transform="translate({x} {y})">'+E(0,0,100*kx,11,'#000',0,'opacity=".3"')
            +f'<g filter="url(#tipis)">{kepala(bk)}<g transform="scale({kx} {ky})">{bd}</g>{kepala(m+dp)}</g></g>')

def bungkus(isi,w=1600,h=720): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'+defs+defs_c+defs_r+filt+isi+'</svg>'

# ================== EMPAT SUDUT PANDANG ==================
def gelap(o=.18): return f'fill="#000" opacity="{o}"'

def kerangka(c, kepala_bel, tubuh, kepala_dep):
    kx,ky,hk=UKURAN[c['grup']]; hy=-496*ky-68*hk
    K_=lambda isi:f'<g transform="translate(0 {hy:.0f}) scale({hk})">{isi}</g>'
    return (E(0,0,88*kx,11,'#000',0,'opacity=".3"')
            +f'<g filter="url(#tipis)">{K_(kepala_bel)}<g transform="scale({kx} {ky})">{tubuh}</g>{K_(kepala_dep)}</g>')

def muka_tua(c,m):
    if c['grup']!='tua': return m
    return m.replace('#33201a','#77716d')+L('M-22 -42 Q0 -47 22 -42','#c49a70',1.3,.8)+M2(L('M41 1 l8 -3 M41 7 l8 2 M14 32 Q23 40 22 50','#c49a70',1.3))

def seragam(c,bd):
    if 'dasi' in c['aksen']:
        bd+=M2(P('M1 -450 Q22 -440 28 -466 L17 -476Z','#fff'))+P('M-6 -450 L6 -450 L4 -440 L10 -394 L0 -380 L-10 -394 L-4 -440Z',u(c['bawah'][1]))
    if 'ransel' in c['aksen']:
        bd+=M2(P('M32 -464 L45 -460 C48 -420 46 -385 52 -355 L40 -352 C34 -390 35 -428 32 -464Z',u('toska')))
    return bd

def kacamata():
    return M2('<rect x="7" y="-7" width="35" height="25" rx="11" fill="#cfe7f7" fill-opacity=".12" stroke="#4a3a2a" stroke-width="2.6"/>'+L('M42 2 L56 -1','#4a3a2a',2.2))+L('M-7 3 Q0 -2 7 3','#4a3a2a',2.2)

def sepatu_depan(c):
    K=c['badan'][3]; k=lambda x:x*(.5+.5*K)
    return M2(P(f'M7 -29 L{14+9*K:.0f} -29 C{k(30)} -17 {k(48)} -16 {k(47)} -5 Q{k(47)} 1 {k(38)} 1 L6 1Z','#f8f6f0')+L(f'M8 -4 L{k(45):.0f} -4','#cfc8ba',2))

# ---------- BELAKANG ----------
def belakang(c):
    bk,_=rambut(c); H=u(c['wr'])
    buang={'kemeja','blus','kalung','jaket','tunik','dasi','ransel','overall','kacamata'}
    c2=dict(c, aksen=[a for a in c['aksen'] if a not in buang])
    if 'jaket' in c['aksen']: c2['atasan']=('panjang','denim','sedang')
    bd=badan(c2)
    K=c['badan'][3]
    bd=bd.replace(sepatu_depan(c),M2(P(f'M7 -29 L{14+9*K:.0f} -29 Q{27+9*K:.0f} -12 {24+10*K:.0f} 1 L7 1 Q3 -12 7 -29Z','#f8f6f0')+L(f'M9 -6 L{22+9*K:.0f} -6','#cfc8ba',2)))
    bd=bd.replace('M-7 -367 h14 v14 h-14Z','')
    if c['bawah'][0] in ('celana','lebar') and 'overall' not in c['aksen']:
        bd+=M2(P('M9 -306 h20 l-2 20 l-8 5 l-8 -5Z','none',1))
    if 'overall' in c['aksen']:
        b=u(c['bawah'][1]); W_=c['badan'][1]
        bd+=P(f'M{-W_-1} -362 H{W_+1} L{W_+4} -322 H{-W_-4}Z',b)+P('M-34 -464 L-24 -468 L30 -362 L17 -362Z',b)+P('M34 -464 L24 -468 L-30 -362 L-17 -362Z',b)
    if 'ransel' in c['aksen']:
        t=u('toska')
        bd+=M2(P('M26 -466 L40 -462 L44 -410 L30 -410Z',t))+P('M-42 -430 Q-44 -454 0 -456 Q44 -454 42 -430 L46 -340 Q46 -322 28 -322 H-28 Q-46 -322 -46 -340Z',t)+P('M-30 -378 H30 V-338 Q0 -328 -30 -338Z',t)
    garis=L('M0 -76 Q4 -50 0 -28','#000',1.4,.5)+M2(L(f'M14 -68 C52 -40 40 0 {c["wajah"][1]} 34','#fff',3.5,.2)+L('M8 -40 Q30 10 22 46','#000',1.3,.35))
    if c['gaya'].get('keriting'): garis+=''.join(L(f'M{x} {y} q12 6 4 16 q-12 4 -8 -6','#fff',2,.25) for x in (-34,-4,26) for y in range(20,int(c['gaya']['p']*.8),30))
    anting=M2(E(62,34,3,3,'#f4e3a8',2)) if c.get('anting') else ''
    return kerangka(c,'',bd,bk+garis+anting)

# ---------- POJOK (serong 3/4, menghadap kanan) ----------
def pojok(c):
    bk,dp=rambut(c)
    f,p,j,d,yb=c['wajah']
    garis_muka=P(f'M-4 -68 C{f*.55+6} -68 {f*.86+4} -48 {f*.86+4} -24 C{f*.86+4} -12 {p*.8} -4 {p*.86+2} 10 C{p*.9} 28 {j*.8+10} 36 {j*.78+12} 44 '
                 f'C{j*.7+10} 54 {d*.7+22} {yb-3} {d*.5+14} {yb} Q10 {yb+4} {-d*.7+3} {yb-1} C{-d-14} {yb-4} {-j+4} 52 {-j} 42 C{-j-4} 32 {-p} 24 {-p} 10 '
                 f'C{-p} -6 {-f} -12 {-f} -26 C{-f} -48 {-f*.65} -68 -4 -68Z',KU)
    m=muka(c); m=m[m.index('/>')+2:]           # buang garis muka depan, sisakan fitur
    fitur=muka_tua(c,m)
    hidung=L('M6 12 Q12 22 14 27 Q10 32 4 30','#bd8a5c',1.6)
    kaca=kacamata() if 'kacamata' in c['aksen'] else ''
    anting=E(-p+2,34,3.5,3.5,'#f4e3a8',2) if c.get('anting') else ''
    kepala=(garis_muka+f'<g transform="translate(9 0) scale(.86 1)">{fitur}{hidung}</g>'
            +f'<g transform="translate(7 0) scale(.96 1)">{dp}</g><g transform="translate(9 0) scale(.86 1)">{kaca}</g>'+anting)
    bd=seragam(c,badan(c)); K=c['badan'][3]
    sep=''.join(P(f'M{x} -29 L{x+12+9*K:.0f} -29 C{x+22+9*K:.0f} -16 {x+42+9*K:.0f} -17 {x+42+9*K:.0f} -5 Q{x+42+9*K:.0f} 1 {x+32+9*K:.0f} 1 L{x-1} 1Z','#f8f6f0')
                +L(f'M{x+2} -4 L{x+40+9*K:.0f} -4','#cfc8ba',2) for x in (-23-5*K,8))
    bd=bd.replace(sepatu_depan(c),sep)
    bayang=f'<path d="M{c["badan"][1]-8} -430 Q{c["badan"][1]+6} -370 {c["badan"][1]-4} -320 L{c["badan"][1]-22} -320 Q{c["badan"][1]-10} -370 {c["badan"][1]-8} -430Z" {gelap(.16)}/>'
    return kerangka(c,f'<g transform="translate(-9 0) scale(1.02 1)">{bk}</g>',f'<g transform="scale(.9 1)">{bd}{bayang}</g>',kepala)

# ---------- SAMPING (menghadap kanan) ----------
def rambut_samping(c):
    s=c['gaya']; H=u(c['wr']); kid=c['grup'] in ('kecil','sd')
    L_=s['p']*(.78 if kid else 1); a,per=s.get('o',(0,60)); end=s.get('u','bulat'); l=s.get('l',0); top=-80-s.get('t',0)
    bel=[]
    n=max(4,int(L_/(per/4))) if a else 5
    for i in range(n+1):
        t=i/n; y=L_*t
        x=-(64+l)-(a*math.sin(2*math.pi*y/per) if a else 0)
        if end=='masuk': x+=max(0,t-.6)**2*70
        if end=='luar': x-=max(0,t-.7)*55
        if end=='lebar': x-=t*t*20
        if end in ('bulat','V'): x+=max(0,t-.7)*45
        bel.append((x,y))
    dasar=[(-40,L_+(22 if end=='V' else 12)),(-12,L_+2)]
    depan=[(-4,L_*.72),(-12,min(56,L_*.6)),(-6,24),(8,-4),(22,-34),(44,-42)]
    badanr=P(halus([(34,-66),(4,top),(-38,top+8),(-64-l,-44)]+bel+dasar+depan),H)
    badanr+=L(f'M10 {top+14} C-40 {top+20} -60 -34 {-50-l} 10 C{-44-l} 34 {-52-l} {L_*.6} {-42-l} {L_*.9}','#fff',3,.22)+L(f'M20 -60 C-18 -40 -20 0 -28 30 Q-34 {L_*.6} -22 {L_*.85}','#000',1.3,.35)
    poni=s.get('poni',''); q=''
    if poni=='penuh': q=P('M4 -68 C36 -74 56 -50 52 -18 Q40 -24 26 -18 C24 -36 16 -52 4 -68Z',H,1.2)
    elif poni in ('tipis','tipispanjang'):
        y1=-18 if poni=='tipis' else -10
        q=''.join(P(f'M{x} -62 Q{x+14} -56 {x+16} {y1+dy} Q{x+9} -36 {x} -62Z',H,.8) for x,dy in ((12,-4),(22,0),(32,0)))
    elif poni=='curtain': q=P('M14 -70 C44 -66 50 -46 46 -30 C40 -14 30 -4 22 16 C24 -8 30 -30 14 -70Z',H,1.2)
    elif poni=='samping': q=P('M0 -74 C38 -76 58 -50 54 -18 Q48 -32 40 -34 Q34 -20 16 -6 C24 -30 18 -52 0 -74Z',H,1.2)
    return badanr+q

def muka_samping(c):
    f,p,j,d,yb=c['wajah']; hid={'mancung':62,'tegas':61,'lebar':58,'bulat':58,'kecil':55}[c['hidung']]
    if c['grup'] in ('kecil','sd'): hid-=3
    dagu=30+d*.25
    o=P(f'M-10 -66 C24 -68 46 -50 47 -22 Q48 -10 44 -3 C46 7 {hid-5} 16 {hid} 24 Q{hid-1} 31 47 31 Q46 37 50 41 Q46 45 49 47 Q50 53 44 54 '
        f'Q{dagu+14:.0f} {yb} {dagu:.0f} {yb} C16 {yb} 0 54 -14 46 C-46 30 -62 4 -60 -28 C-56 -56 -34 -66 -10 -66Z',KU)
    awal=len(o)
    o+='<path d="M24 3 Q30 -7 40 -2 Q34 9 24 3Z" fill="#fffdf6"/>'+E(34.5,0.5,3.2,5,c.get('iris','#7a4a24'))+E(35,0,1.8,2.8,'#22110a')+E(33.8,-1.5,1,1,'#fff')
    o+=L('M22 2 Q30 -8 41 -3','#1d0f0b',2.4)+L('M39 -4 q4 -1 6 -4 M35 -6 q3 -2 4 -5','#1d0f0b',1.2)
    o=o[:awal]+f'<g class="mata" data-cy="0">{o[awal:]}</g>'
    o+='<g data-bagian="alis" data-px="34" data-py="-15" data-arah="-1">'+L('M24 -12 Q34 -19 45 -13','#77716d' if c['grup']=='tua' else '#33201a',3.4)+'</g>'
    o+='<g data-mulut="netral">'
    o+=N('M40 44 Q46 41 50 42 Q48 46 40 46Z','#a87050')+N('M40 46 Q46 47 48 47 Q47 52 42 51Z','#c4906c')+L('M37 45.5 Q44 47 49 46','#7d4f36',1.2)
    o+='</g>'
    def varian(n,isi): return f'<g data-mulut="{n}" opacity="0">{isi}</g>'
    o+=varian('senyum',P('M37 42 Q43 47 50 44 Q48 53 43 51 Q39 49 37 42Z','#fffdf6',1.6))
    o+=varian('sedih',L('M37 51 Q42 43 49 46','#8a4f3c',2.4))+varian('marah',L('M37 49 Q42 44 49 45','#6e3426',3))
    o+=varian('kaget',E(45,47,4.5,6,'#4a1c1c'))+varian('buka',E(45,47,4.5,6,'#4a1c1c'))
    o+=L(f'M{hid-8} 27 q3 3 6 2','#bd8a5c',1.3)
    if c['grup']=='tua': o+=L('M44 32 Q37 40 37 49 M22 1 l-8 -2 M22 6 l-8 3','#c49a70',1.3)
    return o

def badan_samping(c):
    S_,Wa,Hi,K=c['badan']; a=u(c['atasan'][1]); b=u(c['bawah'][1]); tipe=c['bawah'][0]
    jn=c['atasan'][0]; D=Wa*.5+12; Hd=Hi*.5+9; T=11*K+4; o=''
    sepatu=lambda x:P(f'M{x-13} -28 L{x+9} -28 C{x+17} -15 {x+36} -17 {x+36} -5 Q{x+36} 1 {x+27} 1 L{x-12} 1 Q{x-18} -12 {x-13} -28Z','#f8f6f0')+L(f'M{x-12} -4 L{x+34} -4','#cfc8ba',2)
    jauh=sepatu(8)
    if tipe in ('celana','lebar'):
        ak=T*.8 if tipe=='celana' else T+9
        rk=T*.9; warna_k=b
        kaki=lambda dx: P(f'M{-D*.8+dx} -330 C{-Hd-6+dx} -310 {-Hd-4+dx} -270 {-T-6+dx} -200 C{-T-1+dx} -160 {-T-4+dx} -130 {-ak+dx} -26 L{ak+dx} -26 C{T*.8+dx} -100 {T+dx} -150 {T+2+dx} -190 C{T+8+dx} -240 {Hd*.7+dx} -280 {D*.8+dx} -330Z',b)
        jauh=sepatu(8)+kaki(9)+f'<g opacity=".2">{kaki(9).replace(b,"#000")}</g>'; dekat=sepatu(-4)+kaki(-3)
        xj,xd=9,-3
    else:
        kaki=lambda x: P(f'M{x-T} -250 C{x-T+2} -180 {x-T+1} -150 {x-T-1} -130 C{x-T-3} -100 {x-7} -60 {x-7} -27 L{x+6} -27 C{x+7} -80 {x+T-2} -140 {x+T-2} -170 L{x+T} -250Z',KU)
        jauh+=kaki(8); dekat=sepatu(-4)+kaki(-4)
        rk=T-1.5; warna_k=KU; xj,xd=6.5,-5.5
    o+=sendi('kaki_jauh',0,-310,bersiku('lutut_jauh',xj,-155,rk,warna_k,jauh)+c.get('paha_jauh',''))+sendi('kaki_dekat',0,-310,bersiku('lutut_dekat',xd,-155,rk,warna_k,dekat)+c.get('paha_dekat',''))
    # leher, lalu badan atas
    o+=P('M-12 -524 L13 -524 L12 -478 L18 -462 L-20 -462 L-14 -480Z',KU)
    hem={'sedang':-312,'panjang':-262,'masuk':-326}[c['atasan'][2]]
    bdn=f'M-13 -474 C{-D-4} -466 {-D-5} -430 {-D} -405 C{-D+4} -380 {-D*.75} -372 {-D*.75} -360 C{-D*.8} -340 {-Hd+1} -325 {-Hd+1} {hem} L{D*.85} {hem} C{D*.75} -340 {D*.7} -355 {D*.8} -370 C{c.get('dada',D+4)} -395 {c.get('dada',D+4)} -415 {D*.8} -438 C{D*.6} -460 26 -470 13 -475 Q0 -462 -13 -474Z'
    if jn=='tanktop':
        o+=P(bdn,KU)+P(f'M{-D} -425 Q0 -436 {D*.95} -428 C{D+4} -405 {D+2} -390 {D*.8} -370 C{D*.7} -355 {D*.75} -340 {D*.85} {hem} L{-Hd+1} {hem} C{-Hd+1} -325 {-D*.8} -340 {-D*.75} -360 C{-D*.75} -372 {-D+4} -380 {-D} -425Z',a)
    else: o+=P(bdn,a)
    if tipe in ('rok','rokpanjang'):
        yr=-172 if tipe=='rok' else -48; bw=Hd+20
        rok=P(f'M{-D*.8} -332 L{D*.85} -332 C{Hd} -300 {bw-6} -230 {bw} {yr} Q0 {yr+10} {-bw} {yr} C{-bw+4} -240 {-Hd-4} -300 {-D*.8} -332Z',b)
        if c.get('rig_duduk'): rok=kaki_berdiri(rok)+rok_duduk_samping(D,T,b,tipe=='rokpanjang')
        o+=rok
    if 'sabuk' in c['aksen']: o+=P(f'M{-D*.78} -366 L{D*.8} -366 L{D*.82} -354 L{-D*.78} -354Z',u('cokelat'))
    if 'ransel' in c['aksen']:
        o+=P(f'M{-D+4} -450 C{-D-36} -450 {-D-40} -370 {-D-30} -330 Q{-D-14} -320 {-D+6} -334Z',u('toska'))+P('M-10 -462 Q10 -440 4 -400 L-12 -380 L-6 -400 Q0 -438 -18 -458Z',u('toska'))
    # lengan (menyatu dengan bahu)
    g=max(0,K-1)*7
    kulit_=P(f'M-13 -442 C-15 -400 -13 -350 -9 -300 L-6 -276 L8 -276 C10 -300 {12+g} -360 {13+g} -440Z',KU)
    kulit_+=P('M-7 -278 L9 -278 C16 -266 18 -254 14 -245 Q11 -240 8 -247 Q5 -238 0 -244 C-7 -252 -10 -265 -7 -278Z',KU)
    baju_=''
    if jn!='tanktop':
        if jn=='pendek': baju_+=P(f'M-4 -464 C{-19-g} -458 {-20-g} -425 {-17-g} -402 L{17+g} -402 C{19+g} -430 {17+g} -458 -4 -464Z',a)
        else: baju_+=P(f'M-4 -464 C{-20-g} -458 {-19-g} -400 -15 -340 L-9 -274 L11 -274 C13 -320 {18+g} -380 {17+g} -430 C{15+g} -455 8 -464 -4 -464Z',a)
    pj=jn=='panjang'
    return o+sendi('lengan',0,-444,bersiku('siku',0,-358,11+g/2,KU,kulit_)
                   +(bersiku('siku',0,-358,15+g/2,a,baju_) if pj else baju_)
                   +(sendi('siku',0,-358,c['barang']) if c.get('barang') else ''))

def samping(c):
    anting=E(-9,44,3.5,3.5,'#f4e3a8',2) if c.get('anting') else ''
    kaca=(f'<rect x="21" y="-8" width="27" height="23" rx="10" fill="none" stroke="#4a3a2a" stroke-width="2.6"/>'+L('M21 0 L-8 2','#4a3a2a',2.4)) if 'kacamata' in c['aksen'] else ''
    return kerangka(c,'',badan_samping(c),muka_samping(c)+rambut_samping(c)+kaca+anting)


# ================== EKSPOR ASET ANIMASI ==================
def kerangka(c, kepala_bel, tubuh, kepala_dep):
    kx,ky,hk=UKURAN[c['grup']]; hy=-496*ky-68*hk
    K_=lambda nama,isi:f'<g id="{nama}"><g class="kepala">{sendi("kepala",0,-490*ky,f'<g transform="translate(0 {hy:.0f}) scale({hk})">{isi}</g>')}</g></g>'
    return (f'<g id="bayangan">{E(0,0,88*kx,11,"#000",0,"opacity=\'.3\'")}</g>'
            +f'<g filter="url(#tipis)">{K_("rambut_belakang",kepala_bel)}<g id="badan"><g transform="scale({kx} {ky})">{tubuh}</g></g>{K_("kepala",kepala_dep)}</g>')

def depan(c):
    bk,dp=rambut(c); m=muka_tua(c,muka(c))
    if 'kacamata' in c['aksen']: dp+=f'<g data-bagian="fitur">{kacamata()}</g>'
    return kerangka(c,bk,seragam(c,badan(c)),f'<g id="wajah">{m}</g><g id="rambut_depan">{dp}</g>')

# =================================================================
#  KARAKTER TAMBAHAN 19-29: laki-laki dan ibu-ibu
#  Semua gambar baru ada di bagian ini, supaya 01-18 tidak berubah.
# =================================================================
UKURAN['ibu']=(.97,.95,.97)
UKURAN['bapak']=(.99,.98,.97)

def pria(grup,bentuk,gaya,wr,baju,bawah,aksen=(),mata='almond',alis='tebal',hidung='tegas',b=(68,46,46,1.2),**k):
    c=buat(grup,bentuk,GY(20),wr,baju,bawah,aksen,mata=mata,alis=alis,hidung=hidung,bibir=(13,6),b=b)
    c.update(baru=True,pria=True,potong=gaya,**k); return c
def ibu(bentuk,gaya,wr,baju,bawah,aksen=(),mata='almond',alis='lembut',hidung='kecil',b=(64,46,58,1.2),**k):
    c=buat('ibu',bentuk,gaya,wr,baju,bawah,aksen,mata=mata,alis=alis,hidung=hidung,bibir=(12,8),b=b)
    c.update(baru=True,**k); return c

# nama 'p_...' = motif kain, lainnya = warna polos
PD=lambda c:('pendek',c,'sedang'); PM=lambda c:('pendek',c,'masuk'); LG=lambda c:('panjang',c,'sedang')
CL=('celana','hitam'); SR=lambda c:('rokpanjang',c)
BARU=[
 # --- anak laki-laki kecil
 pria('kecil','bulat','crop','r_hitam',PD('p_garis'),('pendekc','jeans'),mata='bulat',alis='lurus',hidung='kecil',b=(52,40,40,1.05)),
 pria('kecil','oval','samping','r_tua',LG('toska'),('pendekc','cokelat'),['koko'],mata='bulat',alis='lurus',hidung='kecil',b=(52,38,40,1.05)),
 # --- anak laki-laki SD
 pria('sd','persegi','cepak','r_hitam',PM('putihb'),('pendekc','p_merah'),['dasi','sabuk'],mata='bulat',b=(56,38,40,1.05)),
 pria('sd','lonjong','ikal','r_tua',PM('khaki'),('celana','cokelat'),['dasi','sabuk'],alis='lurus',b=(56,38,40,1.1)),
 # --- pemuda
 pria('muda','persegi','quiff','r_hitam',PD('p_batik'),CL,['kancing'],b=(74,48,48,1.3)),
 pria('muda','oval','tengah','r_cokelat',LG('putihb'),CL,['koko'],alis='lurus',hidung='mancung',b=(70,46,46,1.25)),
 pria('muda','berlian','pompa','r_tua',PD('hijau'),('rokpanjang','p_sarung'),['kancing'],b=(72,47,47,1.25)),
 # --- kakek
 pria('tua','panjang','kakek','r_putih',LG('krem'),SR('p_sarung2'),['koko'],mata='sayu',alis='lembut',hidung='bulat',b=(68,50,50,1.15),peci=True,kumis=True),
 # --- ibu-ibu
 ibu('bulat',GY(92,'samping',o=(5,60),u='masuk',samping=True),'r_hitam',PD('p_daster'),SR('p_daster'),['daster']),
 ibu('oval',GY(60,''),'r_hitam',LG('sage'),SR('navy'),['kerudung'],jilbab='ungu'),
 ibu('hati',GY(60,''),'r_tua',LG('p_kebaya'),SR('p_batik2'),['kebaya'],sanggul=True),
 # --- 30-32 pemuda tambahan
 pria('muda','lonjong','crop','r_cokelat',PD('mustard'),('celana','jeans'),mata='bulat',alis='lurus',b=(68,45,45,1.2)),
 pria('muda','persegi','samping','r_hitam',LG('p_flanel'),('celana','hitam'),['kancing'],b=(72,48,48,1.25)),
 pria('muda','oval','cepak','r_hitam',LG('navy'),('celana','abu'),['jaketp'],alis='lurus',b=(73,48,48,1.25),topi='toska'),
 # --- 33-35 bapak-bapak
 pria('bapak','persegi','samping','r_hitam',PD('birumuda'),SR('p_sarung3'),['kancing'],b=(75,56,54,1.25),kumis=True,warna_kumis='#2a1a16'),
 pria('bapak','bulat','botak','r_hitam',PD('p_garis'),('pendekc','khaki'),mata='bulat',alis='lurus',hidung='lebar',b=(76,62,58,1.35)),
 pria('bapak','oval','cepak','r_hitam',LG('p_batik3'),('celana','hitam'),['kancing'],b=(74,56,53,1.3),peci=True,kumis=True,warna_kumis='#4a3a38'),
]
for i,c in enumerate(BARU):
    c['id']=f'{len(KAR)+1:02d}'; g=c['grup']; w=BENTUK[c['bentuk']]
    if g in ('kecil','sd'):
        t=.25 if g=='kecil' else .12
        w=tuple(a*(1-t)+b_*t for a,b_ in zip(w,(56,62,50,18,60)))
    if c.get('pria'):    # rahang lebih lebar dan tegas
        t=1 if g in ('muda','tua','bapak') else .4
        w=(w[0],w[1],w[2]+9*t,w[3]+9*t,w[4])
    c['wajah']=tuple(round(v) for v in w)
    c['mata']=(c['mata0'],{'kecil':1.1,'sd':1.03,'muda':.93,'tua':.86,'ibu':.98,'bapak':.9}[g],24 if c['wajah'][1]<60 else 26)
    c['badan']=c['bdn']
    if c.get('pria'): c['dada']=c['bdn'][1]*.5+12      # dada rata di tampak samping
    KAR.append(c)

# ---------- motif kain ----------
def _pola(i,w,h,isi,putar=0):
    return f'<pattern id="{i}" width="{w}" height="{h}" patternUnits="userSpaceOnUse" patternTransform="rotate({putar})">{isi}</pattern>'
def _kotak(i,a,b_,g): return _pola(i,22,22,R(0,0,22,22,a)+R(0,0,11,22,b_,0,'opacity=".55"')+R(0,0,22,11,b_,0,'opacity=".55"')+R(16,0,2,22,g)+R(0,16,22,2,g))
def _batik(i,a,b_,g): return _pola(i,24,24,R(0,0,24,24,a)+''.join(E(x,y,7,3.5,b_,0,f'transform="rotate(45 {x} {y})"')+E(x,y,2,2,g) for x,y in ((6,6),(18,18)))+E(18,6,2.4,2.4,b_)+E(6,18,2.4,2.4,b_),0)
def _bunga(i,a,b_,g): return _pola(i,26,26,R(0,0,26,26,a)+''.join(E(x+dx,y+dy,2.8,2.8,b_) for x,y in ((7,7),(20,20)) for dx,dy in ((-3,0),(3,0),(0,-3),(0,3)))+E(7,7,2,2,g)+E(20,20,2,2,g))
MOTIF=('<defs>'+_kotak('p_sarung','#2f6b4f','#163b2b','#d9c58a')+_kotak('p_sarung2','#6d2f38','#3d1620','#d9c58a')
       +_batik('p_batik','#5a3418','#d8b072','#2a170a')+_batik('p_batik2','#3a2414','#b98a4c','#e8d3a4')
       +_bunga('p_daster','#c4536b','#ffe2c8','#f2b640')+_bunga('p_kebaya','#2f7f7a','#bfe3d6','#f4e3a8')
       +_pola('p_garis',20,14,R(0,0,20,14,'#d8553f')+R(0,0,20,5,'#f6e7c8'))+G('p_merah',[(0,'#9c2326'),(.4,'#d43a3c'),(1,'#85191d')])+'</defs>')
# motif karakter 30-35: hanya disisipkan bila dipakai, agar SVG lama tidak berubah
MOTIF_BARU={'p_batik3':_batik('p_batik3','#1f3358','#c9a45c','#f1ddb0'),'p_flanel':_kotak('p_flanel','#b23a34','#2b1c24','#e9d7b0'),
            'p_sarung3':_kotak('p_sarung3','#2c4a7c','#14233f','#c9d3e6')}
def motif(isi):
    for n in ('sarung3','sarung2','flanel','batik3','sarung','batik2','batik','daster','kebaya','garis','merah'):
        isi=isi.replace(f'url(#w_p_{n})',f'url(#p_{n})')
    tambah=''.join(v for k,v in MOTIF_BARU.items() if f'url(#{k})' in isi)
    return '<defs>'+tambah+'</defs>'+isi if tambah else isi

# ---------- badan ----------
LEHER='M-13 -522 L13 -522 L15 -478 L19 -462 Q0 -450 -19 -462 L-15 -478Z'
def celana_pendek(c):
    Wa,Hi,K=c['badan'][1:]; b=u(c['bawah'][1]); luar=8+24*K+9
    return (P(sym((0,-327),[('L',[(Wa+3,-327)]),('C',[(Hi+2,-305),(Hi+3,-285),(Hi+2,-268)]),('L',[(luar,-188)]),('L',[(5,-188)]),('L',[(2,-262)]),('L',[(0,-264)])]),b)
            +L('M0 -318 L0 -266','#000',1.3,.4))

def tubuh_baru(c,belakang_=False):
    c2=c
    if c['bawah'][0]=='pendekc': c2=dict(c,bawah=('pendek',c['bawah'][1]))
    if belakang_: c2=dict(c2,aksen=[a for a in c2['aksen'] if a in ('sabuk',)])
    bd=badan(c2)
    leher=P(LEHER,KU)
    pre=celana_pendek(c) if c['bawah'][0]=='pendekc' else ''
    if pre and c.get('rig_duduk'): pre=kaki_berdiri(pre)
    if c.get('pria'):
        bd=bd.replace(leher,pre+P('M-17 -522 L17 -522 L19 -478 L23 -462 Q0 -450 -23 -462 L-19 -478Z',KU),1)
    return bd

def hiasan_baju(c):
    o=''; a=c['aksen']
    if 'koko' in a:
        o+=(P('M-19 -470 Q0 -460 19 -470 L18 -458 Q0 -448 -18 -458Z',u(c['atasan'][1]))+P('M-7 -455 H7 L6 -372 L0 -366 L-6 -372Z','#f4e3a8')
            +''.join(E(0,y,2.6,2.6,'#8a6530') for y in (-440,-418,-396,-378)))
    if 'kancing' in a:
        o+=M2(P('M0 -450 L19 -477 L30 -460 L10 -440Z',u(c['atasan'][1])))+L('M0 -445 L0 -318','#000',1.4,.35)+''.join(E(0,y,3,3,'#f4efdf',2) for y in (-428,-402,-376,-350))
    if 'daster' in a: o+=L('M-18 -468 Q0 -440 18 -468','#ffe2c8',4)+''.join(E(0,y,3,3,'#f4efdf',2) for y in (-436,-418,-400))
    if 'kebaya' in a:
        o+=(P('M-20 -470 L0 -408 L20 -470 Q0 -455 -20 -470Z',KU)+P('M-13 -438 L13 -438 L0 -408Z','#f4e3a8')
            +M2(L('M20 -470 L3 -402 L6 -325','#f4e3a8',3))+''.join(E(0,y,5,5,'#e8c255',2) for y in (-398,-376,-354)))
    if 'jaketp' in a:
        j=u(c['atasan'][1])
        o+=(P('M-15 -470 Q0 -462 15 -470 L9 -316 L-9 -316Z',u('putihb'))
            +M2(P('M15 -476 L35 -460 L26 -436 L12 -424Z',j)+L('M13 -424 L9 -318','#d9d9de',2)+L('M25 -374 L40 -354','#000',1.6,.45)))
    return o

def dasi_baru(c,bd):
    if 'dasi' not in c['aksen']: return bd
    merah='url(#p_merah)' if c['atasan'][1]=='putihb' else u('cokelat')
    return bd+M2(P('M1 -450 Q22 -440 28 -466 L17 -476Z','#fff' if c['atasan'][1]=='putihb' else u('khaki')))+P('M-6 -450 L6 -450 L4 -440 L10 -394 L0 -380 L-10 -394 L-4 -440Z',merah)

# ---------- kepala ----------
def telinga(x,y=8): return E(x,y,10,15,KU,2)+L(f'M{x-3 if x>0 else x+3} {y-6} q{5 if x>0 else -5} 5 0 12','#bd8a5c',1.4)

def wajah_baru(c):
    m=muka(c)
    if c.get('pria'):
        m=re.sub(r'<path d="M[^"]*q4 -1 6 -4[^"]*"[^>]*/>','',m)     # tanpa bulu mata lentik
        m=m.replace('#a87050','#a86a52').replace('#c4906c','#c08466')
    if c['grup']=='tua': m=muka_tua(c,m)
    if c['grup']=='ibu': m+=M2(L('M15 34 Q21 41 20 47','#c49a70',1.1,.6))
    if c.get('kumis'): m+=M2(P('M0 37 Q9 33 17 40 Q20 45 24 43 Q19 50 11 45 Q5 42 0 43Z',c.get('warna_kumis','#e4e2de'),1))
    if c['grup']=='bapak': m+=M2(L('M15 33 Q22 40 21 47','#c49a70',1.2,.7))
    return m

# (tinggi puncak, garis rambut depan) untuk kepala lebar 56
RAMBUT_PRIA={
 'crop':  ('M-59 2 C-68 -40 -54 -86 0 -87 C54 -86 68 -40 59 2 L52 -4 L50 -36 L40 -30 L34 -40 L24 -31 L16 -41 L6 -32 L-2 -42 L-12 -32 L-20 -41 L-30 -31 L-38 -40 L-50 -33 L-52 -4Z',-87),
 'samping':('M-59 4 C-68 -40 -56 -86 -20 -86 C10 -100 62 -82 62 -40 L59 4 L52 0 C52 -22 48 -34 40 -38 C14 -34 -10 -40 -24 -58 C-30 -44 -40 -40 -48 -30 C-52 -20 -52 -8 -52 0Z',-92),
 'cepak': ('M-57 0 C-64 -42 -46 -80 0 -80 C46 -80 64 -42 57 0 L52 -2 C52 -24 48 -38 40 -46 Q0 -52 -40 -46 C-48 -38 -52 -24 -52 -2Z',-80),
 'ikal':  ('M-59 4 C-72 -6 -74 -30 -62 -40 C-74 -58 -58 -76 -42 -72 C-42 -92 -18 -96 -6 -84 C4 -100 32 -94 36 -80 C54 -88 70 -68 60 -52 C74 -42 70 -12 59 4 L52 -4 C54 -18 50 -30 44 -34 C38 -20 26 -30 24 -40 C18 -26 4 -30 4 -42 C-4 -28 -18 -30 -18 -40 C-26 -26 -40 -30 -40 -40 C-48 -32 -54 -20 -52 -4Z',-96),
 'quiff': ('M-59 4 C-68 -34 -62 -70 -40 -84 C-24 -112 30 -122 52 -92 C68 -78 68 -30 59 4 L52 0 C52 -24 48 -40 38 -46 C24 -62 -8 -40 -36 -46 C-48 -36 -52 -22 -52 0Z',-110),
 'tengah':('M-60 8 C-70 -40 -52 -90 0 -86 C52 -90 70 -40 60 8 L51 6 C54 -12 50 -24 44 -30 C38 -14 42 -4 30 0 C34 -28 20 -50 0 -62 C-20 -50 -34 -28 -30 0 C-42 -4 -38 -14 -44 -30 C-50 -24 -54 -12 -51 6Z',-90),
 'pompa': ('M-59 4 C-66 -30 -68 -60 -52 -78 C-48 -116 48 -116 52 -78 C68 -60 66 -30 59 4 L52 0 C52 -26 46 -46 34 -52 Q0 -64 -34 -52 C-46 -46 -52 -26 -52 0Z',-106),
 'botak': ('M-58 10 C-65 -12 -61 -34 -47 -47 C-44 -34 -50 -18 -51 4Z M58 10 C65 -12 61 -34 47 -47 C44 -34 50 -18 51 4Z M-20 -61 Q-2 -74 22 -62 Q0 -67 -20 -61Z',-68),
 'kakek': ('M-59 8 C-66 -30 -52 -76 0 -78 C52 -76 66 -30 59 8 L52 4 C52 -16 50 -34 40 -44 Q20 -58 0 -54 Q-20 -58 -40 -44 C-50 -34 -52 -16 -52 4Z',-78),
}
PECI='M-48 -48 C-50 -70 -48 -88 -42 -96 Q0 -110 42 -96 C48 -88 50 -70 48 -48 Q0 -62 -48 -48Z'
def lebar_k(c): return c['wajah'][0]/55

def rambut_pria(c):
    H=u(c['wr']); d,_=RAMBUT_PRIA[c['potong']]; k=lebar_k(c)
    sk=lambda isi:f'<g transform="scale({k:.2f} 1)">{isi}</g>'
    dp=P(d,H,1.4)
    garis={'crop':'M-30 -74 L-24 -42 M-6 -80 L-2 -46 M18 -78 L24 -42 M40 -66 L42 -40','samping':'M-24 -84 Q-30 -70 -24 -58 M-16 -76 C6 -56 30 -52 52 -48',
           'cepak':'M-30 -66 l3 8 M-10 -72 l2 9 M12 -72 l1 9 M32 -66 l-1 8','ikal':'M-44 -60 q10 -8 16 4 M-6 -72 q14 -8 18 6 M32 -66 q12 -2 10 12',
           'quiff':'M-34 -54 C-30 -92 16 -108 46 -88 M-14 -56 C-6 -84 24 -92 50 -70','tengah':'M0 -84 L0 -62 M-8 -74 C-34 -66 -46 -46 -48 -26 M8 -74 C34 -66 46 -46 48 -26',
           'pompa':'M-30 -62 C-34 -96 20 -110 40 -86 M-6 -68 C-6 -92 24 -96 46 -68','kakek':'M-36 -56 Q-24 -70 -6 -66 M36 -56 Q24 -70 6 -66','botak':'M-55 -24 l2 14 M55 -24 l-2 14'}[c['potong']]
    dp+=L(garis,'#000',1.4,.4)+L('M-42 -66 Q-22 -80 4 -80','#fff',4,.22)
    if c.get('peci'): dp+=P(PECI,u('hitam'),1.6)+L('M-44 -60 Q0 -74 44 -60','#000',1.4,.6)+L('M-30 -92 Q0 -100 26 -94','#fff',3,.25)
    bk=P('M-56 14 C-72 -40 -50 -82 0 -82 C50 -82 72 -40 56 14 Q0 24 -56 14Z',H)
    if c['potong']=='botak':
        bk=P('M-58 16 C-68 -8 -64 -36 -47 -48 Q0 -20 47 -48 C64 -36 68 -8 58 16 Q0 26 -58 16Z',H)
        dp=P(d,H,1.2)+L(garis,'#000',1.4,.4)+L('M-30 -52 Q-12 -63 8 -61','#fff',5,.35)
    if c.get('topi'): dp+=topi(c,'depan')
    return sk(bk), sk(dp)

def topi(c,sudut):
    w=u(c['topi'])
    if sudut=='samping':
        return (P('M-62 -34 C-70 -104 40 -112 48 -46 Q-6 -56 -62 -34Z',w,1.6)+P('M30 -52 Q62 -54 80 -38 Q56 -34 34 -40Z',w,1.6)
                +E(-10,-93,6,4,w,2)+L('M-12 -90 Q-20 -66 -18 -48','#000',1.4,.35))
    mahkota=P('M-59 -36 C-64 -108 64 -108 59 -36 Q0 -54 -59 -36Z',w,1.6)+E(0,-90,6,4,w,2)
    if sudut=='belakang':
        return mahkota+P('M-17 -44 Q-15 -64 0 -64 Q15 -64 17 -44 Q0 -48 -17 -44Z',u(c['wr']),1.4)+L('M-18 -46 Q0 -50 18 -46','#f4efdf',4)
    return (mahkota+P('M-60 -38 Q0 -58 60 -38 Q42 -28 0 -33 Q-42 -28 -60 -38Z',w,1.6)
            +L('M-34 -76 Q-12 -90 12 -87','#fff',4,.3)+E(0,-65,11,9,'#f4efdf',2))

# kerudung: bingkai wajah + juntai dada
def rambut_jilbab(c):
    H=u(c['jilbab']); f,p,j,d,yb=c['wajah']
    bk=P('M0 -88 C54 -88 84 -48 80 6 C76 50 92 90 84 124 Q0 142 -84 124 C-92 90 -76 50 -80 6 C-84 -48 -54 -88 0 -88Z',H)
    luar=f'M0 -88 C52 -88 80 -48 76 6 C74 40 58 62 62 84 C70 108 56 128 0 {yb+74} C-56 128 -70 108 -62 84 C-58 62 -74 40 -76 6 C-80 -48 -52 -88 0 -88Z'
    buka=f'M0 -57 C{f*.6:.0f} -57 {f-3} -38 {f-3} -8 C{f-3} 26 {d+20} {yb} 0 {yb+3} C{-d-20} {yb} {-f+3} 26 {-f+3} -8 C{-f+3} -38 {-f*.6:.0f} -57 0 -57Z'
    dp=(f'<path d="{luar} {buka}" fill="{H}" fill-rule="evenodd" stroke="{T}" stroke-width="1.4"/>'
        +L(f'M{-f+1} -14 C{-f+4} -44 -24 -55 0 -55 C24 -55 {f-4} -44 {f-1} -14','#fff',3,.35)+L(f'M-40 {yb+4} Q0 {yb+30} 40 {yb+4} M-50 62 Q-52 96 -28 116','#000',1.6,.28)
        +E(0,yb+12,5,5,'#e8c255',2)+L('M-52 -60 Q-20 -84 20 -80','#fff',4,.22))
    return bk,dp

def rambut_sanggul(c):
    H=u(c['wr'])
    bk=P('M0 -82 C58 -84 74 -40 68 6 C92 16 92 62 56 66 Q0 80 -56 66 C-92 62 -92 16 -68 6 C-74 -40 -58 -84 0 -82Z',H)
    dp=M2(P('M0 -76 C-42 -80 -68 -50 -63 4 L-54 20 C-56 -2 -52 -20 -42 -30 C-22 -36 -6 -50 0 -64Z',H))+L('M-10 -70 C-36 -60 -50 -42 -54 -16 M10 -70 C36 -60 50 -42 54 -16','#000',1.2,.35)+L('M-40 -62 Q-22 -76 -2 -76','#fff',4,.22)
    return bk,dp

def rambut_baru(c):
    if c.get('jilbab'): return rambut_jilbab(c)
    if c.get('sanggul'): return rambut_sanggul(c)
    if c.get('pria'): return rambut_pria(c)
    return rambut(c)

def anting(c,x): return E(x,30,3.5,3.5,'#f4e3a8',2) if c.get('sanggul') else ''

# ---------- empat sudut ----------
def depan_baru(c):
    bk,dp=rambut_baru(c); f,p,j,d,yb=c['wajah']
    m=wajah_baru(c)
    if c.get('pria'): m=telinga(-p-3)+telinga(p+3)+m
    if c.get('sanggul'): m+=anting(c,-p-1)+anting(c,p+1)
    bd=dasi_baru(c,tubuh_baru(c))+hiasan_baju(c)
    return motif(MOTIF+kerangka(c,bk,bd,f'<g id="wajah">{m}</g><g id="rambut_depan">{dp}</g>'))

def pojok_baru(c):
    bk,dp=rambut_baru(c); f,p,j,d,yb=c['wajah']
    garis_muka=P(f'M-4 -68 C{f*.55+6} -68 {f*.86+4} -48 {f*.86+4} -24 C{f*.86+4} -12 {p*.8} -4 {p*.86+2} 10 C{p*.9} 28 {j*.8+10} 36 {j*.78+12} 44 '
                 f'C{j*.7+10} 54 {d*.7+22} {yb-3} {d*.5+14} {yb} Q10 {yb+4} {-d*.7+3} {yb-1} C{-d-14} {yb-4} {-j+4} 52 {-j} 42 C{-j-4} 32 {-p} 24 {-p} 10 '
                 f'C{-p} -6 {-f} -12 {-f} -26 C{-f} -48 {-f*.65} -68 -4 -68Z',KU)
    m=wajah_baru(c); m=m[m.index('/>')+2:]
    hidung=L('M6 12 Q12 22 14 27 Q10 32 4 30','#bd8a5c',1.6)
    kuping=telinga(-p+1,10)+anting(c,-p+2) if (c.get('pria') or c.get('sanggul')) else ''
    geser=0 if c.get('jilbab') else 7
    kepala=(garis_muka+f'<g transform="translate(9 0) scale(.86 1)">{m}<g data-bagian="fitur">{hidung}</g></g>'
            +f'<g transform="translate({geser} 0) scale(.96 1)">{dp}</g>'+kuping)
    bd=dasi_baru(c,tubuh_baru(c))+hiasan_baju(c); K=c['badan'][3]
    sep=''.join(P(f'M{x} -29 L{x+12+9*K:.0f} -29 C{x+22+9*K:.0f} -16 {x+42+9*K:.0f} -17 {x+42+9*K:.0f} -5 Q{x+42+9*K:.0f} 1 {x+32+9*K:.0f} 1 L{x-1} 1Z','#f8f6f0')
                +L(f'M{x+2} -4 L{x+40+9*K:.0f} -4','#cfc8ba',2) for x in (-23-5*K,8))
    bd=bd.replace(sepatu_depan(c),sep)
    return motif(MOTIF+kerangka(c,f'<g transform="translate({-geser-2} 0) scale(1.02 1)">{bk}</g>',f'<g transform="scale(.9 1)">{bd}</g>',kepala))

def belakang_baru(c):
    bk,_=rambut_baru(c); H=u(c.get('jilbab') or c['wr']); f,p,j,d,yb=c['wajah']
    bd=tubuh_baru(c,True); K=c['badan'][3]
    bd=bd.replace(sepatu_depan(c),M2(P(f'M7 -29 L{14+9*K:.0f} -29 Q{27+9*K:.0f} -12 {24+10*K:.0f} 1 L7 1 Q3 -12 7 -29Z','#f8f6f0')+L(f'M9 -6 L{22+9*K:.0f} -6','#cfc8ba',2)))
    bd=bd.replace('M-7 -367 h14 v14 h-14Z','')
    if c['bawah'][0]=='celana': bd+=M2(P('M9 -306 h20 l-2 20 l-8 5 l-8 -5Z','none',1))
    if c.get('jilbab'):
        isi=bk+L('M0 -70 Q6 0 0 120 M-40 20 Q-52 80 -40 118 M40 20 Q52 80 40 118','#000',1.6,.3)
    elif c.get('sanggul'):
        isi=(telinga(-p-1)+telinga(p+1)+anting(c,-p-1)+anting(c,p+1)
             +P('M0 -78 C52 -80 68 -40 62 6 C58 36 32 50 0 52 C-32 50 -58 36 -62 6 C-68 -40 -52 -80 0 -78Z',H)
             +E(0,42,40,27,H,2)+L('M-26 42 Q0 18 26 42 Q0 62 -14 42 Q0 32 14 44','#000',1.6,.45)+L('M-52 22 L-22 40','#e8c255',4)+E(-54,21,5,5,'#e8c255',2))
    elif c.get('pria'):
        k=lebar_k(c); _,top=RAMBUT_PRIA[c['potong']]; top=max(top,-90)
        kulit=P(f'M0 -68 C{f} -68 {f} -30 {p} 8 C{p-4} 44 {j*.6:.0f} 56 0 58 C{-j*.6:.0f} 56 {-p+4} 44 {-p} 8 C{-f} -30 {-f} -68 0 -68Z',KU)
        isi=(kulit+telinga(-p-1)+telinga(p+1)
             +f'<g transform="scale({k:.2f} 1)">'+P(f'M-52 22 C-70 -40 -52 {top} 0 {top} C52 {top} 70 -40 52 22 Q34 40 18 34 Q0 44 -18 34 Q-34 40 -52 22Z',H)
             +L(f'M0 {top+12} Q10 {top+26} -2 {top+34} M-30 -30 Q-34 0 -26 24 M30 -30 Q34 0 26 24','#000',1.3,.35)+L(f'M-40 {top+24} Q-20 {top+8} 8 {top+10}','#fff',4,.2)
             +(P('M-50 -46 C-52 -90 -40 -100 0 -104 C40 -100 52 -90 50 -46 Q0 -36 -50 -46Z',u('hitam'),1.6) if c.get('peci') else '')+'</g>')
        if c['potong']=='botak':
            isi=(kulit+telinga(-p-1)+telinga(p+1)
                 +f'<g transform="scale({k:.2f} 1)">'+P('M-55 -28 Q-26 -6 0 -10 Q26 -6 55 -28 C66 -2 58 26 34 40 Q18 36 0 46 Q-18 36 -34 40 C-58 26 -66 -2 -55 -28Z',H)
                 +L('M-24 -54 Q-6 -64 14 -58','#fff',5,.3)+'</g>')
        if c.get('topi'): isi+=f'<g transform="scale({k:.2f} 1)">{topi(c,"belakang")}</g>'
    else:
        isi=bk+L('M0 -76 Q4 -50 0 -28','#000',1.4,.5)+M2(L(f'M14 -68 C52 -40 40 0 {p} 34','#fff',3.5,.2))
    return motif(MOTIF+kerangka(c,'',bd,isi))

def rambut_samping_baru(c):
    if c.get('jilbab'):
        H=u(c['jilbab']); f,p,j,d,yb=c['wajah']
        return (P(f'M38 -50 C22 -86 -40 -96 -66 -56 C-86 -24 -66 20 -70 56 C-74 90 -62 110 -48 120 Q0 134 34 108 C38 92 24 78 30 {yb} C22 {yb+4} 6 60 2 40 C-6 10 -2 -22 14 -40 C22 -50 32 -52 38 -50Z',H)
                +L('M36 -48 C20 -50 6 -36 4 -18','#fff',3,.35)+L('M-40 -66 Q-66 -40 -58 -6 M-30 70 Q-20 100 12 110','#000',1.5,.28)+E(22,yb+12,4.5,4.5,'#e8c255',2))
    H=u(c['wr'])
    if c.get('sanggul'):
        return (E(-64,32,25,28,H,2)+L('M-76 20 Q-56 16 -52 36 Q-58 50 -72 42','#000',1.5,.45)
                +P('M38 -52 C32 -78 0 -86 -30 -78 C-68 -66 -74 -20 -62 20 Q-50 46 -30 40 C-34 22 -18 10 -4 2 C4 -22 18 -44 38 -52Z',H)
                +L('M20 -68 C-20 -64 -46 -40 -52 0 M30 -62 C0 -46 -20 -20 -24 8','#000',1.2,.3)+L('M-84 14 L-52 34','#e8c255',4)+anting(c,-9))
    if not c.get('pria'): return rambut_samping(c)
    g=c['potong']; _,top=RAMBUT_PRIA[g]; top=max(top,-104)
    if g=='botak':
        return (P('M-44 -50 C-30 -38 -10 -28 10 -18 L10 -2 L2 6 C-4 -12 -26 -14 -32 4 C-36 18 -34 30 -38 36 Q-52 34 -60 12 C-68 -14 -62 -38 -44 -50Z',H)
                +L('M-30 -56 Q-8 -66 16 -60','#fff',5,.3)+L('M-12 -66 Q6 -76 28 -62','#2a1610',2,.8)+telinga(-18,12))
    depan_={'crop':'C40 -70 52 -48 50 -34 L42 -42 L36 -32 L30 -44','samping':'C36 -80 54 -62 50 -40 C42 -48 32 -46 24 -40','cepak':'C32 -70 40 -60 40 -48 L28 -46',
            'ikal':'C46 -86 60 -60 48 -40 C40 -52 40 -34 30 -40','quiff':'C40 -108 66 -92 56 -62 C50 -48 36 -54 26 -46','tengah':'C44 -76 52 -46 42 -16 C38 -36 30 -46 24 -46',
            'pompa':'C38 -102 62 -84 50 -52 C44 -46 34 -50 26 -46','kakek':'C30 -70 40 -58 38 -48 L26 -46'}[g]
    o=(P(f'M-2 {top+4 if g in ("quiff","pompa") else max(top,-84)} {depan_} C14 -36 10 -18 10 -4 L2 6 C-4 -12 -26 -14 -32 4 C-36 18 -34 30 -38 36 Q-52 34 -60 12 C-76 -26 -66 -62 -44 -74 C-32 -84 -18 {max(top,-86)} -2 {top+4 if g in ("quiff","pompa") else max(top,-84)}Z',H)
       +L('M-46 -60 Q-26 -80 8 -76','#fff',3.5,.22)+L('M-52 -30 Q-56 -6 -46 18 M-18 -64 Q14 -62 34 -46','#000',1.3,.35)+telinga(-18,12))
    if c.get('peci'): o+=P('M-52 -50 C-58 -76 -50 -94 -40 -98 Q0 -108 36 -96 C44 -86 46 -68 44 -50 Q-4 -62 -52 -50Z',u('hitam'),1.6)
    if c.get('topi'): o+=topi(c,'samping')
    return o

def muka_samping_baru(c):
    m=muka_samping(c)
    if c.get('pria'):
        m=re.sub(r'<path d="M[^"]*q4 -1 6 -4[^"]*"[^>]*/>','',m).replace('#a87050','#a86a52').replace('#c4906c','#c08466')
    if c.get('kumis'): m+=P('M36 37 Q46 33 54 38 Q52 45 46 42 Q40 44 34 48 Q33 40 36 37Z',c.get('warna_kumis','#e4e2de'),1)
    return m

def samping_baru(c):
    c=dict(c)
    if c['bawah'][0]=='pendekc':
        Wa,Hi=c['badan'][1:3]; Hd=Hi*.5+9; T=11*c['badan'][3]+4; b=u(c['bawah'][1])
        for n,dx in (('paha_jauh',9),('paha_dekat',-3)):
            c[n]=P(f'M{-Wa*.5-10+dx:.0f} -330 C{-Hd-6+dx} -305 {-Hd-2+dx} -250 {-T-4+dx} -186 L{T+7+dx} -186 C{Hd*.8+dx} -250 {Hd*.8+dx} -295 {Wa*.5+10+dx:.0f} -330Z',b)
        c['bawah']=('pendek',c['bawah'][1])
    bd=badan_samping(c)
    if c.get('pria'): bd=bd.replace('M-12 -524 L13 -524 L12 -478 L18 -462 L-20 -462 L-14 -480Z','M-16 -524 L16 -524 L15 -478 L21 -462 L-23 -462 L-18 -480Z')
    return motif(MOTIF+kerangka(c,'',bd,muka_samping_baru(c)+rambut_samping_baru(c)))

def _pilih(lama,baru): return lambda c: baru(c) if c.get('baru') else lama(c)
depan,samping,belakang,pojok=(_pilih(depan,depan_baru),_pilih(samping,samping_baru),
                              _pilih(belakang,belakang_baru),_pilih(pojok,pojok_baru))

# =================================================================
#  GERAKAN TAMBAHAN: duduk, bawa_buku, pegang_hp, menunjuk, tepuk_tangan
#  Dipakai animasi.py lewat rig(); gambar tanpa gerakan ini tidak berubah.
# =================================================================
def kaki_berdiri(isi): return f'<g data-kaki="berdiri">{isi}</g>'
def kaki_duduk(isi): return f'<g data-kaki="duduk" opacity="0">{isi}</g>'

def rok_duduk_samping(D,T,b,panjang):
    atas=-310-T-12; bawah=-310+T+8
    if panjang:   # pangkuan lalu jatuh menutup tulang kering
        d=(f'M{-D*.8} -332 C40 {atas-4} 110 {atas} 156 {atas+4} Q184 {atas+8} 182 -300 L180 -186 Q156 -178 132 -186 '
           f'L130 {bawah} C90 {bawah+6} 20 {bawah+6} {-D*.8} {bawah-4} Q{-D-6} -310 {-D*.8} -332Z')
    else:
        d=f'M{-D*.8} -332 C40 {atas-4} 110 {atas} 150 {atas+4} L152 {bawah} C90 {bawah+6} 20 {bawah+6} {-D*.8} {bawah-4} Q{-D-6} -310 {-D*.8} -332Z'
    return kaki_duduk(P(d,b)+L(f'M0 -322 Q70 {atas+14} 140 {atas+18}','#000',1.5,.25))

def kaki_duduk_depan(c):
    Wa,Hi,K=c['badan'][1:]; tipe=c['bawah'][0]; b=u(c['bawah'][1]); w=12+13*K
    def sepatu(): return M2(P(f'M7 -164 L{14+9*K:.0f} -164 C{30*(.5+.5*K):.0f} -152 {48*(.5+.5*K):.0f} -151 {47*(.5+.5*K):.0f} -140 Q{47*(.5+.5*K):.0f} -134 {38*(.5+.5*K):.0f} -134 L6 -134Z','#f8f6f0'))
    def tulang(f,lebar): return M2(P(f'M6 -270 L{6+lebar:.0f} -270 C{9+lebar:.0f} -230 {3+lebar*.8:.0f} -200 {4+lebar*.7:.0f} -160 L9 -160 Q4 -215 6 -270Z',f))
    def paha(f): return M2(P(f'M1 -332 L{Wa+4} -332 C{Hi+14} -310 {Hi+16} -275 {Hi+8} -262 Q{Hi*.55+6} -244 8 -262 L1 -292Z',f))
    if tipe in ('celana','lebar'): isi=tulang(b,w+(8 if tipe=='lebar' else 0))+sepatu()+paha(b)
    elif tipe in ('pendek','pendekc'): isi=tulang(KU,w*.85)+sepatu()+paha(b)
    else:
        yr=-176 if tipe=='rokpanjang' else -238; bw=Hi+14
        isi=tulang(KU,w*.8)+sepatu()+P(sym((0,-332),[('L',[(Wa+4,-332)]),('C',[(Hi+18,-312),(Hi+20,-270),(bw,yr)]),('Q',[(bw*.5,yr+10),(0,yr+6)])]),b)\
            +M2(L(f'M6 -286 Q{Hi*.6} -258 {Hi+8} -276','#000',1.6,.3))
    return kaki_duduk(isi)

# ---------- tangan dan benda ----------
def _isi(nama,c):
    n=c[nama][1]
    return f'url(#{n})' if n.startswith('p_') else u(n)

def _ruas(p,q,r1,r2,f):
    (x1,y1),(x2,y2)=p,q; d=math.hypot(x2-x1,y2-y1) or 1; nx,ny=-(y2-y1)/d,(x2-x1)/d
    return P(f'M{x1+nx*r1:.1f} {y1+ny*r1:.1f} L{x2+nx*r2:.1f} {y2+ny*r2:.1f} A{r2} {r2} 0 0 0 {x2-nx*r2:.1f} {y2-ny*r2:.1f} '
             f'L{x1-nx*r1:.1f} {y1-ny*r1:.1f} A{r1} {r1} 0 0 0 {x1+nx*r1:.1f} {y1+ny*r1:.1f}Z',f)

def lengan_atas(c,sh,el):
    jn=c['atasan'][0]; g=max(0,c['badan'][3]-1)*4
    if jn=='panjang': return _ruas(sh,el,14+g,11+g,_isi('atasan',c))
    o=_ruas(sh,el,11+g,9+g,KU)
    if jn=='pendek' or jn not in ('tanktop',):
        o+=_ruas(sh,((sh[0]+el[0])/2,(sh[1]+el[1])/2),14+g,12+g,_isi('atasan',c))
    return o

def lengan_bawah(c,el,wr):
    g=max(0,c['badan'][3]-1)*3
    if c['atasan'][0]=='panjang':
        m=(el[0]+(wr[0]-el[0])*.9,el[1]+(wr[1]-el[1])*.9)
        return _ruas(m,wr,6.5+g,6.5+g,KU)+_ruas(el,m,11+g,9+g,_isi('atasan',c))
    return _ruas(el,wr,9.5+g,6.5+g,KU)

def telapak(x,y,putar=0,kepal=True):
    d='M-9 -9 Q0 -14 9 -9 Q14 2 8 11 Q0 15 -8 11 Q-14 2 -9 -9Z' if kepal else 'M-8 12 L-9 -6 Q-8 -22 0 -24 Q9 -22 9 -8 L13 -2 Q14 4 8 5 L7 12Z'
    garis='M-5 3 h10 M-5 -3 h10' if kepal else 'M-3 -19 V-4 M3 -19 V-4'
    return f'<g transform="translate({x} {y}) rotate({putar})">'+P(d,KU)+L(garis,'#bd8a5c',1.2)+'</g>'

def jempol(x,y,putar):
    return (f'<g transform="translate({x} {y}) rotate({putar})"><g data-jempol="1">'
            +P('M-4 6 Q-6 -8 -1 -18 Q4 -22 6 -16 Q7 -4 5 6Z',KU)+'</g></g>')

def buku(x,y,w,h):
    return (R(x-w/2+4,y-h/2+3,w,h,'#f4efdf',3,f'stroke="{T}" stroke-width="1.4"')+R(x-w/2,y-h/2,w,h,'#b23a34',3,f'stroke="{T}" stroke-width="1.6"')
            +R(x-w/2,y-h/2,7,h,'#7f2621')+R(x-w/2+13,y-h/2+10,w-20,13,'#f4e3a8',2)+L(f'M{x-w/2+15} {y+8} h{w-24} M{x-w/2+15} {y+16} h{w-30}','#f4e3a8',2,.7))

def pose_depan(c):
    'kembalikan (lapisan_badan, lapisan_depan) untuk gerakan tangan tampak depan'
    S_=c['badan'][0]; belakang_=''; depan_=''
    sh=(S_-14,-440); m=lambda p:(-p[0],p[1])
    def bungkus_(nama,isi): return f'<g data-prop="{nama}" opacity="0">{isi}</g>'
    def cer(isi): return f'<g transform="scale(-1 1)">{isi}</g>'
    # bawa_buku
    el=(S_+8,-362); wr=(34,-362)
    a=lengan_atas(c,sh,el); belakang_+=bungkus_('bawa_buku',a+cer(a))
    t=lengan_bawah(c,el,wr); jari=telapak(31,-362,-15)
    depan_+=bungkus_('bawa_buku',buku(0,-376,64,80)+t+cer(t)+jari+cer(jari))
    # pegang_hp
    el=(S_+8,-360); wr=(20,-364)
    a=lengan_atas(c,sh,el); belakang_+=bungkus_('pegang_hp',a)
    hp=(R(-15,-412,30,54,'#22252e',6,f'stroke="{T}" stroke-width="1.6"')+R(-11,-407,9,9,'#4a5060',2)+E(-6.5,-402.5,2,2,'#9cc4e4'))
    depan_+=bungkus_('pegang_hp',lengan_bawah(c,el,wr)+telapak(11,-364,-20)+hp+jempol(13,-370,-55))
    # menunjuk ke samping (kanan / kiri layar)
    el=(S_-14,-354); wr=(S_-14,-262)
    lurus=(lengan_atas(c,sh,el)+lengan_bawah(c,el,wr)
           +P(f'M{S_-18} -256 L{S_-17} -222 Q{S_-14} -217 {S_-11} -222 L{S_-10} -256Z',KU)+telapak(S_-14,-254))
    satu=f'<g data-tunjuk="{sh[0]} {sh[1]}">{lurus}</g>'
    belakang_+=bungkus_('menunjuk_kanan',satu)+bungkus_('menunjuk_kiri',cer(satu))
    # tepuk_tangan
    el=(S_+8,-364); wr=(13,-390)
    a=lengan_atas(c,sh,el); belakang_+=bungkus_('tepuk_tangan',a+cer(a))
    t=f'<g data-tepuk="{el[0]} {el[1]}">'+lengan_bawah(c,el,wr)+telapak(10,-400,-8,False)+'</g>'
    kilat=f'<g data-kilat="1" opacity="0">'+L('M-14 -438 l-8 -10 M0 -442 v-13 M14 -438 l8 -10','#f4e3a8',4)+'</g>'
    depan_+=bungkus_('tepuk_tangan',t+cer(t)+kilat)
    return belakang_,depan_

# sudut lengan tampak samping: (bahu, siku) derajat, + = ke depan
LENGAN_SAMPING={'bawa_buku':(-18,128),'pegang_hp':(-15,115),'menunjuk':(82,4)}
def barang_samping(c):
    a,b_=LENGAN_SAMPING['bawa_buku']
    o=(f'<g data-prop="bawa_buku" opacity="0"><g transform="rotate({a+b_} 3 -262)">'
       +buku(-6,-276,38,74)+telapak(1,-260,-12)+'</g></g>')
    a,b_=LENGAN_SAMPING['pegang_hp']
    o+=(f'<g data-prop="pegang_hp" opacity="0"><g transform="rotate({a+b_} 3 -262)">'
        +f'<g transform="rotate(-18 6 -276)">'+R(2,-304,11,50,'#22252e',4,f'stroke="{T}" stroke-width="1.6"')+L('M3 -300 v42','#9cc4e4',2)+'</g>'
        +telapak(4,-260)+jempol(-1,-262,18)+'</g></g>')
    o+=(f'<g data-prop="menunjuk" opacity="0">'+P('M-2 -254 L-1 -220 Q2 -215 6 -220 L7 -254Z',KU)+telapak(1,-258)+'</g>')
    return o

def _motif_warna(isi):
    'benda/lengan tambahan memakai motif yang sama dengan bajunya'
    for n in ('sarung3','sarung2','flanel','batik3','sarung','batik2','batik','daster','kebaya','garis','merah'):
        isi=isi.replace(f'url(#w_p_{n})',f'url(#p_{n})')
    return isi

def rig(c,sudut,duduk=False,tangan=False):
    'SVG satu karakter, dengan bagian tambahan bila adegan memakai gerakan baru'
    if not (duduk or tangan): return SUDUT[sudut](c)
    c2=dict(c)
    if duduk: c2['rig_duduk']=True
    if tangan and sudut=='samping': c2['barang']=barang_samping(c)
    svg=SUDUT[sudut](c2)
    if sudut=='depan':
        kx,ky,_=UKURAN[c['grup']]
        sk=lambda isi:f'<g transform="scale({kx} {ky})">{_motif_warna(isi)}</g>'
        if duduk:
            awal=f'<g id="badan"><g transform="scale({kx} {ky})">'; assert awal in svg
            svg=svg.replace(awal,awal+_motif_warna(kaki_duduk_depan(c)),1)
        if tangan:
            bel,dep=pose_depan(c)
            batas='</g></g><g id="kepala">'; assert batas in svg
            svg=svg.replace(batas,'</g>'+sk(bel)+batas[4:],1)
            assert svg.endswith('</g>')
            svg=svg[:-4]+sk(dep)+'</g>'
    return svg

CSS='''<style>
.kepala{animation:napas 3s ease-in-out infinite}
#badan{animation:dada 3s ease-in-out infinite;transform-origin:0 0}
.mata{transform-box:fill-box;transform-origin:center;animation:kedip 4s infinite}
@keyframes napas{50%{transform:translateY(-3px)}}
@keyframes dada{50%{transform:scaleY(1.007)}}
@keyframes kedip{0%,93%,100%{transform:scaleY(1)}96%{transform:scaleY(.08)}}
</style>'''

def berkas(isi,style=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 720" width="600" height="720">{style}{defs}{defs_c}{filt}<g transform="translate(300 672)">{isi}</g></svg>'

SUDUT={'depan':depan,'samping':samping,'belakang':belakang,'pojok':pojok}
if __name__=='__main__':
    os.makedirs('animasi',exist_ok=True)
    latar_svg=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 720" width="1600" height="720">{defs}<g filter="url(#blur)">{latar()}</g></svg>')
    open('latar.svg','w').write(latar_svg)
    daftar=[('latar.svg','png/latar.png',1600,720)]
    for c in KAR:
        nama=f"{c['id']}_{c['grup']}"
        os.makedirs(f'aset/{nama}',exist_ok=True); os.makedirs(f'png/{nama}',exist_ok=True)
        for s,fn in SUDUT.items():
            open(f'aset/{nama}/{s}.svg','w').write(berkas(fn(c)))
            daftar.append((f'aset/{nama}/{s}.svg',f'png/{nama}/{s}.png',600,720))
        open(f'animasi/{nama}.svg','w').write(berkas(depan(c),CSS))
    with sync_playwright() as pw:
        br=pw.chromium.launch(); g=br.new_page(device_scale_factor=2)
        for asal,hasil,w,h in daftar:
            g.set_viewport_size({'width':w,'height':h})
            g.set_content('<body style="margin:0">'+open(asal).read()+'</body>')
            g.screenshot(path=hasil,omit_background=True)
        br.close()
    print('Selesai:',len(daftar),'PNG')
