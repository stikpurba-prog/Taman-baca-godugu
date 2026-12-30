"""short.py - studies a Short and builds a new one.  Commands, in the project folder:
  python short.py start                      the easy way with the free DeepSeek website (START does this)
  python short.py study reference.mp4       measures a Short: cuts, colours, pictures -> style/
  python short.py setup                      checks the computer and draws one test picture
  python short.py timing                     voice -> timing.json (when every word is spoken)
  python short.py stills [--shot 3,7]        3 pictures of every shot -> work/sheet_*.jpg  (--shot: 8 pictures of these shots)
  python short.py render [--budget 200]      draws the film; stops after about that many seconds and goes on when called again
  python short.py finish                     sound + film.mp4
  python short.py make                       timing, render and finish in one go (needs no AI)
  python short.py chat                       free limit reached: writes for-chat.md with everything for a free web chat"""
import sys,os,re,json,math,time,base64,hashlib,subprocess,unicodedata,shutil,glob
from pathlib import Path
from functools import lru_cache
HERE=Path(__file__).resolve().parent
NONET=r'getaddrinfo|Max retries|Name or service|Temporary failure|ProxyError|ConnectTimeout|ConnectionError|NewConnectionError|ENOTFOUND|EAI_AGAIN|ECONNREFUSED|ETIMEDOUT|Could not find a version'
def have(mod):
    import importlib.util; return importlib.util.find_spec(mod) is not None
def stop_net(er,what):
    """an install did not work: say why in plain words"""
    if re.search(NONET,er): sys.exit(f'\n  The kit needs the internet the first time (to get {what}).\n  Check your connection, then start again.\n')
    sys.exit(f'\n  This part could not be installed: {what}\n  '+' '.join(er.strip().split('\n')[-3:])[-500:]+'\n')
def need(mod,pip):
    """gets one free part with pip; the ways after the first one are for Macs and Linux where the system Python is locked"""
    if have(mod): return
    import importlib,site; er=''
    for x in ([],['--user'],['--user','--break-system-packages'],['--break-system-packages']):
        r=subprocess.run([sys.executable,'-m','pip','install','-q','--disable-pip-version-check','--retries','2','--timeout','20',pip]+x,capture_output=True,text=True,errors='replace')
        if r.returncode==0: break
        er=er or r.stderr+r.stdout
        if re.search(NONET,er): break
    u=site.getusersitepackages(); importlib.invalidate_caches(); (sys.path.append(u) if u not in sys.path and os.path.isdir(u) else None)
    if not have(mod): stop_net(er,pip)
PARTS=[('numpy','numpy'),('PIL','pillow'),('playwright','playwright')]+([] if shutil.which('ffmpeg') else [('imageio_ffmpeg','imageio-ffmpeg')])
if __name__=='__main__' and any(not have(m) for m,_ in PARTS): print('\n  First start: getting the free parts the kit needs.\n  This takes 1 to 3 minutes and happens only once. Please wait ...',flush=True)
for m_ in PARTS: need(*m_)
import numpy as np
from PIL import Image,ImageDraw,ImageFont
F32=np.float32; FILM={}; SHOTS=[]
clamp=lambda v,a=0.,b=1.: min(b,max(a,v))
def film(p='story.json'):
    if not Path(p).exists(): sys.exit('no story.json here')
    FILM.clear(); FILM.update(json.loads(Path(p).read_text(encoding='utf-8'))); B_=FILM.get('look') in('block','stick') or bool(FILM.get('soft')); [FILM.setdefault(k,v) for k,v in (dict(size='9:16',fps=30,height=1080,tail=.9,out='film.mp4',max_pause=.16) if B_ else dict(size='16:9',fps=24,height=720,tail=1.6,out='film.mp4')).items()]; L=[]
    pc=FILM.get('picture') or {}
    for k,v in (pc.items() if isinstance(pc,dict) else [('picture',pc)]):
        if k not in('contrast','shadow','outline','colour') or isinstance(v,bool) or not isinstance(v,(int,float)) or not 0<=v<=2 or (k=='shadow' and v<.4): sys.exit(f'story.json "picture": {k} = {v} is wrong. Use contrast, shadow, outline, colour with a number from 0.5 to 2 (1 = normal)')
    for x in FILM['lines']:
        m=re.match(r'\s*([^\W\d][\w,& ]{0,24}?)\s*:\s+(.*)',x); who,t=(m.group(1).strip().lower(),m.group(2)) if m else ('nar',x); L.append((who,re.sub(r'\s{2,}',' ',re.sub(r'\[[^\]]*\]',' ',t)).strip()))
    L=L[:FILM['first']] if FILM.get('first') else L; FILM['L']=L; FILM['music']={k:v for k,v in FILM['music'].items() if int(k)<=len(L)} if isinstance(FILM.get('music'),dict) else FILM.get('music'); t=Path('timing.json'); FILM['T']=json.loads(t.read_text(encoding='utf-8')) if t.exists() else None; return L
def norm(w): return ''.join(ch for ch in w.lower() if ch.isalnum() or unicodedata.category(ch)[0]=='M')
# ---------------------------------------------------------------- voice -> times
SR=48000
def ff():
    import shutil
    if shutil.which('ffmpeg'): return 'ffmpeg'
    need('imageio_ffmpeg','imageio-ffmpeg'); import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
def decode(src,sr=SR):
    b=src if isinstance(src,bytes) else Path(src).read_bytes(); r=subprocess.run([ff(),'-v','error','-i','-' if isinstance(src,bytes) else str(src),'-f','f32le','-ac','1','-ar',str(sr),'-'],input=b if isinstance(src,bytes) else None,capture_output=True); x=np.frombuffer(r.stdout,F32).copy()
    if not len(x): sys.exit(f'cannot read the sound file {src if not isinstance(src,bytes) else ""}: {r.stderr[-300:].decode(errors="ignore")}')
    return x
def wav(p,x):
    import wave
    x=np.asarray(x); ch=1 if x.ndim==1 else x.shape[1]
    with wave.open(str(p),'wb') as w: w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32000).astype('<i2').tobytes())
def lift(y,p,s):
    """a voice p times higher and s times faster, the way the block Shorts sound"""
    r=subprocess.run([ff(),'-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'asetrate={int(SR*p)},aresample={SR},atempo={s/p:.4f}','-f','f32le','-'],input=np.asarray(y,F32).tobytes(),capture_output=True); x=np.frombuffer(r.stdout,F32).copy(); return x if len(x) else y
def pieces(a):
    """spoken pieces (seconds) between the silences"""
    hop=480; m=len(a)//hop; e=np.sqrt(np.mean(a[:m*hop].reshape(m,hop)**2,1)+1e-12); e=np.convolve(e,np.ones(3)/3,'same'); th=max(np.percentile(e,95)*.04,np.percentile(e,5)*1.8); on=e>th; segs=[]; i=0
    while i<m:
        if on[i]:
            j=i
            while j<m and on[j:j+9].any(): j+=1
            if j-i>5: segs.append([i/100,j/100])
            i=j
        else: i+=1
    return segs
def marks(t): return min(6,len(re.findall(r'[.,!?;:\u0964\u2026]+(?=\s)',t.strip())))
def timbre(a,segs):
    """the colour of the voice in every piece (20 bands, level removed) -> tells the speakers apart"""
    n=2048; f=np.fft.rfftfreq(n,1/SR); ed=np.geomspace(90,7000,21); B=[(f>=x)&(f<y) for x,y in zip(ed,ed[1:])]; B=[b if b.any() else np.abs(f-e)<=f[1] for b,e in zip(B,ed)]; w=np.hanning(n); out=[]
    for x,y in segs:
        k=np.arange(int(x*SR),max(int(x*SR)+1,int(y*SR)-n),1200); k=k[k+n<=len(a)]
        if len(k)==0: out.append(np.zeros(20)); continue
        P=np.abs(np.fft.rfft(a[k[:,None]+np.arange(n)]*w,axis=1))**2; e=P.sum(1); P=P[e>=np.median(e)*.5]; v=np.log(np.stack([P[:,b].mean(1) for b in B],1)+1e-7).mean(0); out.append(v-v.mean())
    return np.array(out)
TUNE=(.35,1.1,.8)
def match(segs,chars,who=None,a=None,marks=None):
    """which pieces belong to which line: length of the text against length of the speech, cuts at the long pauses, and the sound of each speaker"""
    n,Z=len(chars),len(segs); sp=np.r_[0,np.cumsum([b-a for a,b in segs])]; rate=sp[-1]/chars.sum() if Z else .07
    if Z<n:
        b=np.r_[0,np.cumsum(chars)]/chars.sum()*(sp[-1] if Z else 1); out=[]
        def at(q):
            for a,e in segs:
                if q<=e-a+1e-6: return a+q
                q-=e-a
            return segs[-1][1]
        return [[[at(b[i]+.001),at(b[i+1])]] for i in range(n)],False
    gap=[0]+[segs[i][0]-segs[i-1][1] for i in range(1,Z)]+[1]; ln=np.diff(sp); multi=who is not None and a is not None and len(set(who))>1; F=timbre(a,segs) if multi else None; ex=chars*rate; pen=np.zeros((n,Z+1)); last=None; HU,GE,GI=TUNE
    if marks is not None:                        # long silences inside a line where the text has no comma or full stop
        IN={}
        for m in set(marks):
            M_=np.zeros((Z+1,Z+1)); IN[m]=M_
            for i in range(Z):
                for j in range(i+2,min(Z,i+16)+1): M_[i,j]=sum(sorted((min(x,.8) for x in gap[i+1:j]),reverse=True)[m:])
    for rnd in range(9 if multi else 1):
        INF=1e9; cost=np.full((n+1,Z+1),INF); prev=np.zeros((n+1,Z+1),int); cost[0,0]=0
        for r in range(1,n+1):
            for j in range(r,Z-(n-r)+1):
                i=np.arange(max(r-1,j-16),j); q=np.abs(sp[j]-sp[i]-ex[r-1])/ex[r-1]; x=cost[r-1,i]+ex[r-1]*np.where(q<HU,q*q,HU*(2*q-HU))-GE*min(gap[j],.8)+pen[r-1,j]-pen[r-1,i]+(GI*IN[marks[r-1]][i,j] if marks is not None else 0); k=int(np.argmin(x))
                if x[k]<cost[r,j]: cost[r,j],prev[r,j]=x[k],i[k]
        cut=[Z]
        for r in range(n,0,-1): cut.append(prev[r,cut[-1]])
        cut=cut[::-1]
        if not multi or cut==last: break
        last=cut; own=np.concatenate([[r]*(cut[r+1]-cut[r]) for r in range(n)]).astype(int); S_=sorted(set(who)); ws=np.array([S_.index(who[r]) for r in own]); mu=np.average(F,axis=0,weights=ln); C_=[]; R_=[]
        for q in range(len(S_)):
            m=ws==q; w=ln[m]; C_.append((np.average(F[m],axis=0,weights=w)*w.sum()+mu*1.)/(w.sum()+1.)); ch=sum(chars[r] for r in range(n) if who[r]==S_[q]); R_.append((w.sum()+rate*20)/(ch+20))
        D=((F[:,None]-np.array(C_)[None])**2).mean(2); sc=np.average(D[np.arange(Z),ws],weights=ln)+1e-6; D=np.minimum(D/sc,6); D-=D.min(1,keepdims=True); ex=chars*np.array([R_[S_.index(w)] for w in who])
        for r in range(n): pen[r]=np.r_[0,np.cumsum(D[:,S_.index(who[r])]*ln*.5)]
    return [segs[cut[i]:cut[i+1]] for i in range(n)],True
def spread(W,wl,seg):
    """start and end of every word: a pause inside a line belongs behind a word, best behind a comma"""
    seg=[list(x) for x in seg]; n=len(W)
    while len(seg)>n: k=min(range(1,len(seg)),key=lambda i:seg[i][0]-seg[i-1][1]); seg[k-1][1]=seg[k][1]; del seg[k]
    m=len(seg); D=np.array([b-a for a,b in seg]); D=D/D.sum(); C=np.r_[0,np.cumsum(wl)]/wl.sum(); stop=[bool(re.search(r'[,.;:!?\u2014-]["\u201d\')]*$',w)) for w in W]
    best={(0,0):(0.,None)}
    for k in range(1,m+1):
        gap=seg[k][0]-seg[k-1][1] if k<m else 0
        for j in range(k,n-(m-k)+1):
            if k==m and j<n: continue
            o=[(best[k-1,i][0]+(C[j]-C[i]-D[k-1])**2*4+(0 if k==m or stop[j-1] else .01+4*min(gap,.5)**2),i) for i in range(k-1,j) if (k-1,i) in best]
            if o: best[k,j]=min(o)
    cut=[n]
    for k in range(m,0,-1): cut.append(best[k,cut[-1]][1])
    cut=cut[::-1]; r=[]
    for k,(a,b) in enumerate(seg): i,j=cut[k],cut[k+1]; c=np.r_[0,np.cumsum(wl[i:j])]/wl[i:j].sum()*(b-a)+a; r+=[(c[q],c[q+1]) for q in range(j-i)]
    return r
def timing():
    L=film(); n=len(L); chars=np.array([len(norm(t))+2. for _,t in L]); v=FILM.get('voice'); fix={int(k)-1:float(x) for k,x in (FILM.get('line_start') or {}).items()}; pause={int(k)-1:float(x) for k,x in (FILM.get('pause') or {}).items()}; mx=FILM.get('max_pause',.32)
    src=[None]*n; parts=[None]*n; ok=True; audio={}
    if v:
        G=[]
        if isinstance(v,dict):
            for who,f in v.items(): k=[w.strip().lower() for w in who.split(',')]; G.append((f,[i for i in range(n) if L[i][0] in k]))
            miss=[i+1 for i in range(n) if not any(i in g for _,g in G)]
            if miss: sys.exit(f'no voice file for line {miss} (speakers {sorted({L[i-1][0] for i in miss})})')
        else: G=[(v,list(range(n)))]
        for f,ix in G:
            if not ix: continue
            fl=f if isinstance(f,list) else [f]; bad=[x for x in fl if not Path(x).exists()]
            if bad: sys.exit(f'voice file not found: {bad}. Files here: {[p.name for p in Path(".").glob("*") if p.suffix.lower() in (".mp3",".wav",".m4a",".ogg")]}')
            a=np.concatenate([y for x in fl for y in (decode(x),np.zeros(SR//2,F32))]); key='+'.join(fl); a=a*(.16/(np.sqrt(np.mean(a[np.abs(a)>.02]**2))+1e-9)); audio[key]=a; sg=pieces(a); print(f'{key}: {len(a)/SR:.1f} s, {len(sg)} spoken pieces, {len(ix)} lines')
            an=[(k,fix[k]) for k in ix if k in fix]; lo=0; t0=0
            for k,t1 in an+[(None,1e9)]:
                hi=ix.index(k) if k is not None else len(ix); S_=[]
                for a_,b_ in sg:
                    a2,b2=max(a_,t0),min(b_,t1)
                    if b2-a2>.04: S_.append([a2,b2])
                if hi>lo:
                    P_,good=match(S_,chars[ix[lo:hi]],[L[q][0] for q in ix[lo:hi]],a,[marks(L[q][1]) for q in ix[lo:hi]]); ok&=good
                    for q,p in zip(ix[lo:hi],P_): src[q]=key; parts[q]=p
                lo,t0=hi,t1
        cur=.30; out=np.zeros(0,F32); lines=[]; clips=[]; raw=[0]*n; NP,NS=float(np.clip(FILM.get('voice_pitch') or 1,.6,1.8)),float(np.clip(FILM.get('voice_speed') or 1,.7,1.6)); who=[w for w,_ in L]; TEL=max(dict.fromkeys(who),key=who.count)   # the teller has the most lines
        if (NP,NS)!=(1,1): print(f'the teller is made {NP:g} times higher and {NS:g} times faster')
        for i in range(n):
            s,e=parts[i][0][0],parts[i][-1][1]; vp,vs=(NP,NS) if L[i][0]==TEL else (1,1); same=i>0 and src[i]==src[i-1] and s>=raw[i-1]-.01; g0=s-raw[i-1] if same else 0; cur+=0 if i==0 else (max(.10,min(g0,mx)) if same else (.16 if L[i][0]!=L[i-1][0] else .24)); cur+=pause.get(i,0)
            a=audio[src[i]]; pre=min(.05,g0/2 if same else .05); nx=[p for q,p in enumerate(parts) if src[q]==src[i] and p[0][0]>=e-.01 and q!=i]; post=min(.14,(min(p[0][0] for p in nx)-e)/2 if nx else .14); y=a[max(0,int((s-pre)*SR)):int((e+max(.02,post))*SR)].copy(); k=min(240,len(y)//4); y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k); y=lift(y,vp,vs) if (vp,vs)!=(1,1) else y; clips.append((cur-min(pre,s)/vs,y)); raw[i]=parts[i][-1][1]; parts[i]=[[(q0-s)/vs+cur,(q1-s)/vs+cur] for q0,q1 in parts[i]]; cur+=(e-s)/vs
        dur=cur; x=np.zeros(int((dur+.6)*SR),F32)
        # every line about equally loud: two voices from one file can be 15 dB apart. 85 % of the difference goes, so a shout stays a bit louder
        rl=[]
        for _,y in clips: h=np.abs(y); q=h>max(.004,.12*float(np.percentile(h,99)) if len(h) else 0); rl.append(float(np.sqrt((y[q]**2).mean())) if q.any() else .16)
        gn=[float(np.clip((.16/max(r,1e-4))**.85,.12,8)) for r in rl]; sq=lambda y: np.where(np.abs(y)>.5,np.sign(y)*(.5+.35*np.tanh((np.abs(y)-.5)/.35)),y).astype(F32); clips=[(t,sq(y*g)) for (t,y),g in zip(clips,gn)]
        if max(gn)/min(gn)>1.6: print(f'the lines were {20*math.log10(max(gn)/min(gn)):.0f} dB apart in volume, now they are even')
        for t,y in clips: o=max(0,int(t*SR)); y=y[:len(x)-o]; x[o:o+len(y)]+=y
        wav('voice.wav',x)
    else:
        print('no voice file: reading speed is used, with captions'); cur=.3
        for i in range(n): cur+=(.2 if i else 0)+pause.get(i,0); d=max(.8,chars[i]*.070); parts[i]=[[cur,cur+d]]; cur+=d
        dur=cur; x=np.zeros(int((dur+.6)*SR),F32)
        for i in range(n):
            a,b=parts[i][0]; k=np.arange(int(a*SR),int(b*SR)); x[k]=.12*np.abs(np.sin(k/SR*21))
    hop=SR//25; m=len(x)//hop; e=np.sqrt(np.mean(x[:m*hop].reshape(m,hop)**2,1)); e=np.clip(e/(np.percentile(e[e>.004],92) if (e>.004).any() else 1),0,1)**.8; out=[]
    for (who,t),seg in zip(L,parts):
        W=t.split(); wl=np.array([len(norm(w))*(2.4 if re.fullmatch(r"\W*([A-Z]{2,4}|\d+)\W*",w) and not t.isupper() else 1)+1.2+(1.5 if re.search(r"[,.;:!?]\W*$",w) else 0) for w in W]); ws=spread(W,wl,seg)
        out.append(dict(who=who,text=t,s=round(seg[0][0],3),e=round(seg[-1][1],3),words=[dict(w=w,s=round(p,3),e=round(q,3)) for w,(p,q) in zip(W,ws)]))
    Path('timing.json').write_text(json.dumps(dict(dur=round(dur,3),lines=out,level=[round(float(y),2) for y in e]),ensure_ascii=False),encoding='utf-8'); R_=[(l['e']-l['s'])/max(len(norm(l['text'])),1)*1000 for l in out]; md=float(np.median(R_))
    for i,l in enumerate(out): print(f"{i+1:>3} {l['s']:7.2f}-{l['e']:6.2f} {R_[i]:4.0f} ms/letter{' <-- check' if v and not .55*md<R_[i]<1.9*md and len(norm(l['text']))>9 else ''}  {l['who']}: {l['text']}")
    print(f'length {dur+FILM["tail"]:.1f} s'+('' if ok else '   ! fewer pauses in the voice than lines: times are only estimated, or give each speaker an own file'))
# ---------------------------------------------------------------- the browser that draws
MIME={'.js':'text/javascript','.html':'text/html','.ttf':'font/ttf','.json':'application/json'}
def sources():
    f=[p for p in (Path('scenes.js'),) if p.exists()]+sorted(Path('.').glob('scenes_*.js'),key=lambda p:[int(x) if x.isdigit() else 0 for x in p.stem.split('_')[1:]]); return f or sys.exit('no scenes.js here')
def mend(t):
    """small slips that chat models make: crowd(...) written behind the people list, curly quotes, code fences"""
    t=re.sub(r'(?m)^\s*```\w*\s*$','',t).replace('\u201c','"').replace('\u201d','"')
    return re.sub(r'\],\s*(crowd\((?:[^()]|\([^()]*\))*\))\s*(?=,\s*\w+:|\s*\})',r', \1]',t)
def code():
    t='\n'.join(mend(p.read_text(encoding='utf-8').rstrip('\n')) for p in sources()); n=FILM.get('first')
    if n:                                                     # only the first lines (the quick test): the other shots become empty lines
        o=[]; skip=False
        for l in t.split('\n'):
            m=re.match(r'shot\(\s*(\d+)',l); skip=int(m[1])>n if m else skip and (l[:1] in ' \t})]' and bool(l.strip())); o.append('' if skip else l)
        t='\n'.join(o)
    return t
def where(msg):
    """line of the joined file -> name and line of the real file"""
    def f(m):
        n=int(m.group(1))
        for p in sources():
            k=len(p.read_text(encoding='utf-8').rstrip('\n').split('\n'))
            if n<=k: return f'{p.name} line {n}: '
            n-=k
        return m.group(0)
    return re.sub(r'(?:scenes\.js )?line (\d+): ',f,msg,count=1)
class Page:
    def __init__(s,st=None,tm=None,src=''):
        from playwright.sync_api import sync_playwright
        s.pw=sync_playwright().start(); soft=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']; gpu=['--ignore-gpu-blocklist','--enable-gpu']+(['--use-angle=d3d11'] if os.name=='nt' else [])
        own=os.environ.get('TOON_GL'); args=(soft if own=='soft' or (own!='gpu' and sys.platform=='linux' and not os.path.exists('/dev/dri')) else gpu)+['--no-sandbox','--disable-dev-shm-usage','--hide-scrollbars','--mute-audio']; s.b=None; er=[]
        ch=[None]+sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'),reverse=True)+[x for x in ('/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser') if os.path.exists(x)]+(['msedge','chrome'] if os.name=='nt' or sys.platform=='darwin' else [])+['INSTALL']
        for c in ch:
            try:
                if c=='INSTALL': subprocess.run([sys.executable,'-m','playwright','install','--only-shell','chromium'],check=True,capture_output=True); c=None
                s.b=s.pw.chromium.launch(headless=True,args=args,**({} if c is None else {'channel':c} if c in('msedge','chrome') else {'executable_path':c})); break
            except Exception as e: er.append(str(e).strip().split('\n')[0][:160])
        if not s.b: sys.exit('no browser could be started:\n'+'\n'.join(er))
        s.p=s.b.new_page(viewport=dict(width=400,height=300)); mem={'/work/story.json':json.dumps(st or {}),'/work/timing.json':json.dumps(tm or {}),'/work/scenes.js':src}
        def serve(r):
            u=r.request.url.split('toon.local',1)[-1].split('?')[0]
            if u in mem: return r.fulfill(body=mem[u],content_type='application/json')
            f=HERE/(u.lstrip('/') if u.startswith('/fonts/') else 'engine/'+u.lstrip('/')); r.fulfill(body=f.read_bytes(),content_type=MIME.get(f.suffix,'text/plain')) if f.is_file() else r.fulfill(status=404,body='')
        s.log=[]; s.p.on('console',lambda m: s.log.append(m.text) if m.type=='error' else None); s.p.on('pageerror',lambda e: s.log.append(str(e))); s.p.route('**/*',serve); s.p.set_default_timeout(240000); s.p.goto('http://toon.local/film.html'); s.p.wait_for_function('window.ready===1')
    def boot(s):
        try: return s.p.evaluate('boot()')
        except Exception as e: raise RuntimeError(where(clean(e))) from None
    def pic(s,i,t,q=.92,check=False):
        try: a,c=s.p.evaluate('([i,t,q,c])=>pic(i,t,q,c)',[i,t,q,check]); return base64.b64decode(a),c
        except Exception as e: raise RuntimeError(where(clean(e))) from None
    def close(s):
        try: s.b.close(); s.pw.stop()
        except Exception: pass
def clean(e): x=re.sub(r'^(Page\.evaluate: )?(\w*Error: )*','',str(e).strip()); return x.split('\n    at ')[0].replace('\n    ','\n')
def story(): return {k:v for k,v in FILM.items() if k not in('T','L','lines','first')}
def load(keep=False):
    film()
    if not FILM['T']: sys.exit('run first: python short.py timing')
    if len(FILM['T']['lines'])!=len(FILM['L']) or any(a['text']!=b[1] for a,b in zip(FILM['T']['lines'],FILM['L'])): sys.exit('story.json was changed: run python short.py timing again')
    pg=Page(story(),FILM['T'],code())
    try: r=pg.boot()
    except RuntimeError as e: pg.close(); sys.exit(f'ERROR in {e}')
    SHOTS[:]=r['shots']; FILM['W'],FILM['H']=r['size']; f=FILM['fps']
    for s in SHOTS: s['s'],s['e']=s['f0']/f,s['f1']/f
    if keep: return pg
    pg.close()
def cores():
    try: return len(os.sched_getaffinity(0))
    except Exception: return os.cpu_count() or 2
def workers(): return int(FILM.get('workers') or (2 if cores()<=4 else min(6,cores()//3)))
PG=None
def _open(st,tm,src,cwd):
    global PG
    import atexit
    os.chdir(cwd); PG=Page(st,tm,src); PG.boot(); atexit.register(PG.close)
def pool(n):
    import multiprocessing as mp
    return mp.get_context('spawn').Pool(n,_open,(story(),FILM['T'],code(),os.getcwd()))
def _still(a):
    i,t=a
    try: im,c=PG.pic(i,t,.9,True); return i,t,im,c
    except RuntimeError as e: return i,t,None,str(e)
def problems(R):
    """things a viewer would notice; found from the camera numbers"""
    out=[]; own={l[0] for l in FILM['L']}; asp=FILM['W']/FILM['H']
    for i,t,im,c in R:
        if im is None: continue
        pl=lambda k: SHOTS[k]['place']+SHOTS[k]['time']; dur=(SHOTS[i]['f1']-SHOTS[i]['f0'])/FILM['fps']
        swing=(t<.3 and (i==0 or pl(i)!=pl(i-1))) or (t>dur-.28 and i+1<len(SHOTS) and pl(i)!=pl(i+1))   # the fast move into another place
        if swing: continue
        H=[h for h in c['heads'] if not h[6]]; vis=[h for h in H if h[4]>.2]
        if not c['thing']:
            for n,x,y,r,z,back,_ in vis:
                if (c['cam'] and n not in c['cam']) or c['sz']=='eyes': continue
                rx=r/asp
                if x<-rx or x>1+rx or y<-r or y>1+r: out.append((i,f'{n} is outside the picture at {t:.1f} s'))
                elif not back and (x-rx*.8<0 or x+rx*.8>1 or y-r*.75<0): out.append((i,f'the head of {n} is cut by the picture edge at {t:.1f} s'))
            if H and not any(-.05<h[1]<1.05 and -.1<h[2]<1.1 for h in c['heads']) : out.append((i,f'nobody can be seen at {t:.1f} s'))
        if c.get('title'):
            w,y0,y1=c['title']
            for n,x,y,r,z,back,_ in vis:
                if abs(x-.5)<w+r/asp*.8 and y-r<y1 and y+r>y0: out.append((i,f'the title covers the head of {n} at {t:.1f} s: use "full", or put the title lower with ["title", "TEXT", "#fff", 0.62]'))
        for n in c['chk']: out.append((i,f'a wall or a thing stands in front of the face of {n} at {t:.1f} s'))
        for a in range(len(vis)):
            for b in range(len(c['heads'])):
                p,q=vis[a],c['heads'][b]
                if p is q or q[4]>=p[4] or p[5] or q[4]<.2: continue
                if math.hypot((p[1]-q[1])*asp,p[2]-q[2])<(p[3]+q[3])*.62: out.append((i,f'{q[0]} covers the face of {p[0]} at {t:.1f} s'))
    # the next shot has to go on where the last one stopped
    F_={}; L_={}
    for i,t,im,c in R:
        if im is not None and c.get('pos'): F_.setdefault(i,c); L_[i]=c
    for i in sorted(F_):
        if i-1 in L_ and L_[i-1]['key']==F_[i]['key']:
            A={n:(x,z) for n,x,z in L_[i-1]['pos']}
            for n,x,z in F_[i]['pos']:
                if n in A and math.hypot(x-A[n][0],z-A[n][1])>1.15: out.append((i,f'{n} jumps: the shot before ended with {n} at x {A[n][0]:.1f}, z {A[n][1]:.1f}, this one starts at x {x:.1f}, z {z:.1f}. Start where {n} was'))
    for s in SHOTS:
        d=s['e']-s['s']
        if d>4.6: out.append((s['i'],f'{d:.1f} s long: cut it into two or three shots (new word, new camera)'))
    g={}
    for i,x in sorted(out,key=lambda q:q[0]): m=re.search(r' at ([\d.]+) s',x); k=(i,x.replace(m.group(0),' at @ s') if m else x); g.setdefault(k,[]).append(m.group(1) if m else '')
    return [(i,x.replace('@',', '.join(sorted(set(v),key=float))) if v[0] else x) for (i,x),v in g.items()]
def stills(only=None):
    load(); jobs=[]; t0=time.time()
    for s in SHOTS:
        if only and s['i']+1 not in only: continue
        d=s['e']-s['s']; jobs+=[(s['i'],d*q) for q in ((0,.14,.28,.42,.56,.7,.84,.97) if only else (.08,.5,.92))]
    order(jobs,lambda j:j[0]); Path('work').mkdir(exist_ok=True); n=min(workers(),max(1,len(jobs)//4)); p=pool(n); R=sorted(p.map(_still,jobs,chunksize=max(3,len(jobs)//(n*4)) if not only else 8),key=lambda r:(r[0],r[1])); p.close(); p.join()
    tall=FILM['H']>FILM['W']; cols=9 if tall else 6 if not only else 4; w=200 if tall else 400 if not only else 480; h=int(w*FILM['H']/FILM['W']); per=cols*(3 if tall else 7); ft=ImageFont.truetype(str(HERE/'fonts/Sign.ttf'),13)
    for f in Path('work').glob('sheet_*.jpg' if not only else 'shot_*.jpg'): f.unlink()
    import io
    for k in range(0,len(R),per):
        P_=R[k:k+per]; im=Image.new('RGB',(cols*w,math.ceil(len(P_)/cols)*(h+20)),(20,20,26)); d=ImageDraw.Draw(im)
        for j,(i,t,b,_) in enumerate(P_):
            o=(j%cols*w,j//cols*(h+20)); s=SHOTS[i]
            if b: im.paste(Image.open(io.BytesIO(b)).resize((w-3,h),Image.LANCZOS),(o[0],o[1]+20))
            d.text((o[0]+4,o[1]+2),f"{i+1}  line {s['line']}  {t:.1f}s" if t>s['e']*0+(s['e']-s['s'])*.09 or only else f"{i+1}  line {s['line']}  {FILM['L'][s['line']-1][1][:8 if tall else 34]}",fill=(120,255,150),font=ft)
        f=f"work/{'shot' if only else 'sheet'}_{k//per+1}.jpg"; im.save(f,quality=87); print('look at',f)
    d=[s['e']-s['s'] for s in SHOTS]; print(f'{len(SHOTS)} shots in {SHOTS[-1]["e"]:.0f} s, average {sum(d)/len(d):.1f} s per shot (good: 1.3 to 2.2), {time.time()-t0:.0f} s for {len(jobs)} pictures')
    P_=problems(R); [print(f'  problem: shot {i+1} (line {SHOTS[i]["line"]}): {x}') for i,x in P_[:40]]; done=set()
    for i,t,b,c in R:
        if b is None and i not in done: done.add(i); print(f'ERROR shot {i+1} (line {SHOTS[i]["line"]}) has NO picture: {c}')
    if not P_ and not done: print('no problems found by the numbers, now look at the pictures')
def order(q,shot_of): q.sort(key=lambda j:(SHOTS[shot_of(j)]['place']+SHOTS[shot_of(j)]['time'],j))          # the same place one after the other: it is built only once
CH_=48
def chunks(s): return [(s['i'],a,min(s['f1'],a+CH_)) for a in range(s['f0'],s['f1'],CH_)]
def cfile(k): return Path(f'work/s{k[0]+1:03d}_{k[1]-SHOTS[k[0]]["f0"]:04d}.mp4')
def _render(a):
    k,f0,o,f,h=a; i,x,y=k; o=Path(o); tmp=o.with_suffix('.part.mp4')
    try:
        p=subprocess.Popen([ff(),'-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',str(f),'-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','19' if h<=720 else '18','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',str(tmp)],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
        for n in range(x,y): p.stdin.write(PG.pic(i,(n-f0)/f)[0])
        p.stdin.close()
        if p.wait(): raise RuntimeError('ffmpeg stopped')
        tmp.replace(o); return k,None
    except (RuntimeError,OSError) as e: return k,str(e)
def sigs():
    """one fingerprint per shot: after a fix only the changed shots are drawn again"""
    blocks=[]; com=[]; cur=None
    for l in code().split('\n'):
        if l.startswith('shot('): cur=[l]; blocks.append(cur)
        elif cur is not None and (l[:1] in ' \t})]' and l.strip()): cur.append(l)
        else: cur=None; com+=[l] if l.strip() and not l.startswith('//') else []
    ok=len(blocks)==len(SHOTS); eng=''.join(hashlib.md5((HERE/'engine'/n).read_bytes()).hexdigest() for n in('char.js','people.js','round.js','bake.js','set.js','places.js','props.js','kit.js','film.js','brick.js','guys.js','blockset.js','block.js','mend.js')); base=eng+('\n'.join(com) if ok else code())+json.dumps({k:FILM.get(k) for k in('size','fps','height','town','sign','captions','fade','voice','picture') if k!='voice'},sort_keys=True)+str(bool(FILM.get('voice'))); Tm=FILM['T']; out=[]
    for i,s in enumerate(SHOTS): nx=SHOTS[i+1]['line'] if i+1<len(SHOTS) else len(Tm['lines']); out.append(hashlib.md5((base+('\n'.join(blocks[i]) if ok else '')+json.dumps([Tm['lines'][s['line']-1:nx],s['f0'],s['f1'],i,s['place'],s['time'],Tm['level'][int(s['s']*25):int(s['e']*25)+1],i==len(SHOTS)-1])).encode()).hexdigest())
    return out
def render(budget=0,only=None):
    t0=time.time(); load(); Path('work').mkdir(exist_ok=True); m=Path('work/sig.json'); g=sigs(); old=json.loads(m.read_text()) if m.exists() else []
    for i,x in enumerate(g):
        if i>=len(old) or old[i]!=x: [f.unlink() for f in Path('work').glob(f's{i+1:03d}_*.mp4')]
    m.write_text(json.dumps(g)); todo=[k for s in SHOTS if not only or s['i']+1 in only for k in chunks(s) if not cfile(k).exists()]; fr=sum(b-a for _,a,b in todo)
    if not todo: print('ALL READY -> python short.py finish'); return
    order(todo,lambda k:k[0]); n=min(workers(),len(todo)); print(f'{len(todo)} pieces left ({fr} pictures), {n} browsers',flush=True); p=pool(n); half=[todo[len(todo)*q//n:len(todo)*(q+1)//n] for q in range(n)]; todo=[h[j] for j in range(max(map(len,half))) for h in half if j<len(h)]; it=iter(todo); run=[]; stop=False; fd=0; job=lambda k:(k,SHOTS[k[0]]['f0'],str(cfile(k)),FILM['fps'],FILM['height'])
    while True:
        while len(run)<n+(0 if budget else 1) and not stop:
            k=next(it,None)
            if k is None: break
            run.append(p.apply_async(_render,(job(k),)))
        if not run: break
        for r in [r for r in run if r.ready()]:
            run.remove(r); k,e=r.get()
            if e: p.terminate(); sys.exit(f'ERROR shot {k[0]+1} (line {SHOTS[k[0]]["line"]}): {e}')
            fd+=k[2]-k[1]; bar(.12+.83*fd/max(fr,1))
        if budget and time.time()-t0>budget-18: stop=True
        time.sleep(.05)
    p.close(); p.join(); el=time.time()-t0; left=fr-fd
    if left: print(f'{fd} pictures in {el:.0f} s, {left} left = about {left*el/max(fd,1)/60:.1f} minutes more. RUN THE SAME COMMAND AGAIN')
    else: print(f'ALL READY in {el:.0f} s ({fd/el:.1f} pictures per second) -> python short.py finish')
# ================================================================ sound
def db(v): return 10**(v/20)
def _filt(x,fn):
    n=len(x); m=1<<(n-1).bit_length(); f=np.fft.rfftfreq(m,1/SR); h=fn(f); y=np.fft.irfft(np.fft.rfft(x,m,axis=0)*(h if x.ndim==1 else h[:,None]),m,axis=0)[:n]; return y.astype(F32)
def lp(x,fc): return _filt(x,lambda f:1/np.sqrt(1+(f/fc)**4))
def hp(x,fc): return _filt(x,lambda f:(f/fc)**2/np.sqrt(1+(f/fc)**4))
def add(B,x,t,g=1.,pan=0.):
    if x.ndim==1: x=np.stack([x,x],1)
    i=int(t*SR); s=max(0,-i); i=max(0,i); n=min(len(x)-s,len(B)-i)
    if n>0: B[i:i+n]+=(x[s:s+n]*(g*np.array([1-max(0,pan)*.7,1+min(0,pan)*.7]))).astype(F32)
def fade(x,a=.01,b=.05):
    x=x.copy(); n=max(1,min(len(x),int(a*SR))); m=max(1,min(len(x),int(b*SR))); w=(slice(None),)+(None,)*(x.ndim-1); x[:n]*=np.linspace(0,1,n)[w]; x[-m:]*=np.linspace(1,0,m)[w]; return x
def hz(m): return 440*2**((m-69)/12)
def _n(m,n): return np.random.default_rng(m).normal(0,1,n)
@lru_cache(None)
def pizz(m): n=int(.9*SR); f=hz(m); t=np.arange(n)/SR; x=sum(np.sin(2*np.pi*f*k*t+k)*np.exp(-t*(5+3.2*k))/k**1.15 for k in range(1,9)); x+=lp(_n(m,n),2500)*np.exp(-t*90)*.35; return fade(x*.35,.002,.1)
@lru_cache(None)
def piano(m,d=2.3):
    n=int((d+1.4)*SR); f=hz(m); t=np.arange(n)/SR; x=0
    for k in range(1,11):
        if f*k<9000: fk=f*k*math.sqrt(1+.0004*k*k); x=x+(np.sin(2*np.pi*fk*t)+.6*np.sin(2*np.pi*fk*1.0012*t+1))*np.exp(-t*(.7+.35*k)*(f/260)**.35)*np.exp(-.42*(k-1))
    x+=lp(_n(m,n),900)*np.exp(-t*45)*.12; return fade(lp(x,3200)*.22*np.clip((d+1.3-t)/.9,0,1),.004,.2)
@lru_cache(None)
def pad(m,d):
    n=int((d+1.2)*SR); f=hz(m); t=np.arange(n)/SR; r=np.random.default_rng(m); x=0
    for q in range(4): u=f*2**((r.uniform(-9,9))/1200); ph=2*np.pi*u*t+.12*np.sin(2*np.pi*(4.6+.3*q)*t+q)*u/220; x=x+sum(np.sin(k*ph+r.uniform(0,6))/k for k in range(1,6))
    return lp(x,1500)*.05*np.clip(t/.8,0,1)*np.clip((d+1.1-t)/1.1,0,1)
@lru_cache(None)
def bass(m,d=.4): n=int((d+.25)*SR); t=np.arange(n)/SR; f=hz(m); return fade((np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t))*np.exp(-t*3/d*.5)*.4,.006,.15)
@lru_cache(None)
def drum(): t=np.arange(int(.5*SR))/SR; return fade(np.sin(2*np.pi*(48*t+18*(1-np.exp(-t*22))/22*2.2))*np.exp(-t*8)*.8,.002,.1)
@lru_cache(None)
def tick(): t=np.arange(int(.06*SR))/SR; return hp(_n(3,len(t)),5000)*np.exp(-t*90)*.12
@lru_cache(None)
def kick(): t=np.arange(int(.3*SR))/SR; return fade(np.sin(2*np.pi*(46*t+90*(1-np.exp(-t*38))/38))*np.exp(-t*12)*.8,.001,.05)
@lru_cache(None)
def clap2(): n=int(.2*SR); t=np.arange(n)/SR; return fade(lp(hp(_n(31,n),900),5200)*(np.exp(-t*30)+.6*np.exp(-np.abs(t-.012)*300))*.4,.001,.05)
SC={'m':(0,3,7),'M':(0,4,7)}; KD,KF,KB,KA,KG,KC=50,53,46,45,55,48
#            beats per minute, chords
MUSIC=dict(tense=(114,((KD,'m'),(KD,'m'),(KB,'M'),(KA,'M'))),funny=(126,((KF,'M'),(KD,'m'),(KB,'M'),(KC,'M'))),sad=(72,((KD,'m'),(KB,'M'),(KF,'M'),(KA,'M'))),calm=(84,((KF,'M'),(KC,'M'),(KD,'m'),(KB,'M'))),
 rise=(108,((KB,'M'),(KC,'M'),(KD,'m'),(KF,'M'))),warm=(76,((KF,'M'),(KC,'M'),(KD,'m'),(KB,'M'))),happy=(132,((KC,'M'),(KG-12,'M'),(KA-12,'m'),(KF-12,'M'))),chase=(158,((KA-12,'m'),(KA-12,'m'),(KF-12,'M'),(KG-12,'M'))),mystery=(92,((KD,'m'),(KG-12,'m'),(KB,'M'),(KA,'M'))),silence=None)
def music(M,kind,t0,t1):
    if kind not in MUSIC: sys.exit(f'music "{kind}": use '+' '.join(MUSIC))
    if MUSIC[kind] is None or t1-t0<.5: return
    bpm,ch=MUSIC[kind]; b=60/bpm; t=t0; k=0
    while t<t1-.1:
        r,q=ch[k%len(ch)]; c=SC[q]; P_=lambda x,u,g,p=0.: add(M,x,t+u*b,g,p) if t+u*b<t1-.05 else None
        if kind in('tense','mystery'):
            soft=.62 if kind=='mystery' else 1
            for i,o in enumerate((0,2,1,2,0,2,1,2)): P_(pizz(r+12+c[o]+(12 if i==6 else 0)),i/2,.55*soft,.35*(-1)**i)
            [P_(bass(r-12),i,.8*soft) for i in(0,2.5)]; P_(pad(r,4*b),0,.5)
            if kind=='tense': [P_(drum(),i,.55) for i in(0,2)]; [P_(tick(),i/2,.7,.4) for i in range(8)]
        elif kind=='funny':
            P_(bass(r-12,.25),0,.9); P_(bass(r-5,.25),2,.8); [P_(pizz(r+12+x),i,.4,.3) for i in(1,3) for x in c]
            for u,n in ((0,12+c[2]),(.5,14+c[2]),(1,12+c[2]),(1.5,12+c[1]),(2.5,24),(3,12+c[1])) if k%2==0 else ((0,24),(.66,23 if q=='M' else 22),(1.5,12+c[2]),(2,12+c[1]),(3,12)): P_(pizz(r+n),u,.75,-.2)
        elif kind in('happy','chase'):
            f=kind=='chase'; [P_(kick(),i,.8) for i in range(4)]; [P_(clap2(),i,.5) for i in(1,3)]; [P_(tick(),i/2,(1.1 if i%2 else .6),.3) for i in range(8)]; [P_(bass(r-12 if not i%4==3 else r,.22),i/2,.75) for i in range(8)]
            if f: [P_(pizz(r+12+c[(0,2,1,2)[i%4]]+(12 if i in(5,7) else 0)),i/2,.5,.3*(-1)**i) for i in range(8)]; P_(pad(r,4*b),0,.5)
            else: [P_(pizz(r+12+x),i+.5,.42,.25) for i in range(4) for x in c]; [P_(pizz(r+24+n),u,.6,-.25) for u,n in(((0,c[2]),(.5,c[1]),(1.5,c[2]),(2,12),(3,c[2])) if k%2==0 else ((0,c[1]),(1,0),(1.5,c[1]),(2.5,c[2]),(3.5,c[1])))]
        elif kind in('sad','calm','warm'):
            g={'sad':1.,'calm':.75,'warm':1.1}[kind]; [P_(piano(x),i,.5*g,-.15) for i,x in enumerate((r-12,r+c[2]-12,r,r+c[1]))]; [P_(pad(r+x,4*b),0,.55*g) for x in c]
            if kind!='calm': [P_(piano(r+n),u,.8*g,.2) for u,n in((0,c[2]+12),(1.5,c[1]+12),(3,12 if k%2 else 14))]
        else:
            u=clamp((t-t0)/max(1,t1-t0)); g=.5+.8*u; [P_(pad(r+x,4*b),0,.9*g) for x in(-12,)+c+(12+c[1],)]; [P_(pizz(r+12+c[(0,1,2,1)[i%4]]+(12 if i>3 else 0)),i/2,.5*g,.3*(-1)**i) for i in range(8)]; [P_(drum(),i,.35*g) for i in range(4)]; P_(bass(r-12,1.),0,.9*g); [P_(piano(r+12+n,2),z,.8*g) for z,n in((0,c[2]),(1,12),(2,c[2]+12),(3,c[1]+12))]
        t+=4*b; k+=1
def _clap(k=0): n=int(.16*SR); t=np.arange(n)/SR; r=np.random.default_rng(50+k); f=r.uniform(900,1500); x=lp(hp(r.normal(0,1,n),f*.6),f*2.6); return fade((x*np.exp(-t*r.uniform(45,75))+.5*x*np.exp(-np.abs(t-.011)*260)).astype(F32),.0006,.05)
def _applause():
    r=np.random.default_rng(9); x=np.zeros(int(6*SR),F32); K=[_clap(i) for i in range(14)]
    for p in range(26):
        b=r.uniform(.21,.30); u=r.uniform(0,b); g=r.uniform(.25,1)
        while u<5.8: y=K[r.integers(14)]*g; i=int(u*SR); x[i:i+len(y)]+=y[:len(x)-i]; u+=b*r.uniform(.9,1.1)
    return x
def _rain():
    n=6*SR; r=np.random.default_rng(4); x=hp(lp(r.normal(0,1,n),5200),500)*.5; d=np.zeros(n,F32); i=r.integers(0,n-900,900); d[i]=r.uniform(.5,3,900); return (x+lp(hp(d,900),4200)*9).astype(F32)
def _whistle(): n=int(.75*SR); t=np.arange(n)/SR; f=np.interp(t,[0,.12,.3,.36,.5,.75],[1500,2300,2350,1700,2050,2500]); a=np.interp(t,[0,.04,.3,.34,.38,.68,.75],[0,1,.9,.15,1,.8,0]); return fade((np.sin(2*np.pi*np.cumsum(f+18*np.sin(2*np.pi*6*t))/SR)*a+hp(_n(5,n),2500)*.03*a).astype(F32),.004,.03)
def _sw(d,f,a,h=(1,),nz=0,seed=1):
    n=int(d*SR); t=np.arange(n)/SR; x=np.linspace(0,1,len(f)); ph=2*np.pi*np.cumsum(np.interp(t/d,x,f))/SR; e=np.interp(t/d,np.linspace(0,1,len(a)),a); y=sum(np.sin(ph*(k+1))*v for k,v in enumerate(h))
    return fade(((y+(_n(seed,n)*nz if nz else 0))*e).astype(F32),.003,.03)
def _boing(): n=int(.5*SR); t=np.arange(n)/SR; f=170+260*t/.5+70*np.sin(2*np.pi*17*t)*np.exp(-t*4); ph=2*np.pi*np.cumsum(f)/SR; return fade(((np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3*ph))*np.exp(-t*6)).astype(F32),.002,.05)
def _whoosh(): n=int(.55*SR); t=np.arange(n)/SR; e=np.sin(np.pi*(t/.55)**.7)**2; a=_n(21,n); return fade((lp(hp(a,300),1200)*e+lp(hp(a,1500),4500)*.6*e**2).astype(F32),.01,.05)
def _thud(): n=int(.4*SR); t=np.arange(n)/SR; return fade((np.sin(2*np.pi*(58*t+30*(1-np.exp(-t*30))/30*2.4))*np.exp(-t*11)+lp(_n(22,n),900)*np.exp(-t*38)*.7).astype(F32),.001,.05)
def _pop(): return _sw(.11,[320,900,1150],[0,1,.35,0],(1,.2))
def _slip(): return _sw(.62,[1500,1250,820,420,260],[0,1,.9,.8,0],(1,.16,.06))
def _float(): return _sw(.8,[300,520,760,1100],[0,.7,1,0],(1,.2,.08))
def _punch(): n=int(.22*SR); t=np.arange(n)/SR; return fade((lp(_n(23,n),2600)*np.exp(-t*42)+np.sin(2*np.pi*(80*t+10*(1-np.exp(-t*50))/5))*np.exp(-t*22)).astype(F32),.001,.03)
def _run():
    x=np.zeros(int(3.2*SR),F32); r=np.random.default_rng(6)
    for k in range(21): n=int(.09*SR); t=np.arange(n)/SR; y=(lp(hp(r.normal(0,1,n),180),1700 if k%2 else 1300)*np.exp(-t*55)+np.sin(2*np.pi*95*t)*np.exp(-t*50)*.8)*r.uniform(.8,1); i=int((k*.142+r.uniform(0,.006))*SR); x[i:i+n]+=y[:len(x)-i].astype(F32)
    return x
def _sneak():
    x=np.zeros(int(1.6*SR),F32)
    for k,m in enumerate((57,60,57,61)): y=pizz(m); i=int(k*.36*SR); x[i:i+len(y)]+=y[:len(x)-i]
    return x
def _gasp(): n=int(.42*SR); t=np.arange(n)/SR; e=(t/.42)**1.4*np.clip((.42-t)/.05,0,1); a=_n(24,n); return fade((lp(hp(a,900),2600)*e+lp(hp(a,2600),5200)*.5*e).astype(F32),.01,.03)
def _ding(): n=int(1.1*SR); t=np.arange(n)/SR; return fade(sum(np.sin(2*np.pi*f*t)*np.exp(-t*d)*g for f,d,g in((1318,4,1),(2637,6,.4),(3960,9,.2),(1980,5,.35))).astype(F32),.001,.1)
def _poof(): n=int(.4*SR); t=np.arange(n)/SR; return fade((lp(hp(_n(25,n),150),1500)*np.exp(-t*12)*np.clip(t/.02,0,1)).astype(F32),.002,.05)
def _boom(): n=int(1.9*SR); t=np.arange(n)/SR; a=_n(26,n); return fade((lp(a,420)*np.exp(-t*2.6)*2.2+lp(hp(a,500),3200)*np.exp(-t*9)*.8+np.sin(2*np.pi*(38*t+26*(1-np.exp(-t*9))/9*1.6))*np.exp(-t*3.4)*1.3).astype(F32),.001,.3)
def _coins():
    x=np.zeros(int(1.1*SR),F32); r=np.random.default_rng(8)
    for k in range(13): n=int(.3*SR); t=np.arange(n)/SR; f=r.uniform(2600,4300); y=(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.51*t))*np.exp(-t*18)*r.uniform(.3,1); i=int(r.uniform(0,.75)*SR); x[i:i+n]+=y[:len(x)-i].astype(F32)
    return x
def _zap(): n=int(.35*SR); t=np.arange(n)/SR; f=np.interp(t,[0,.35],[1900,240])*(1+.35*np.sign(np.sin(2*np.pi*46*t))); return fade((lp(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),4200)*np.exp(-t*7)).astype(F32),.002,.05)
def _splat(): n=int(.3*SR); t=np.arange(n)/SR; return fade((lp(_n(27,n),1100)*np.exp(-t*20)+_sw(.3,[420,130,90],[1,.5,0],(1,.4))[:n]*.6).astype(F32),.002,.05)
def _buzzer(): return _sw(.6,[155,150],[0,1,1,.9,0],(1,.8,.6,.5,.4,.3,.2))
def _waves(): n=8*SR; t=np.arange(n)/SR; a=_n(28,n); return (lp(a,700)*(.55+.45*np.sin(2*np.pi*t/4))+lp(hp(a,900),3800)*.3*np.clip(np.sin(2*np.pi*t/4-.8),0,1)**2).astype(F32)
SYN=dict(clap=_clap,applause=_applause,rain=_rain,whistle=_whistle,boing=_boing,whoosh=_whoosh,thud=_thud,pop=_pop,slip=_slip,float=_float,punch=_punch,run=_run,sneak=_sneak,gasp=_gasp,ding=_ding,poof=_poof,boom=_boom,coins=_coins,zap=_zap,splat=_splat,buzzer=_buzzer,waves=_waves)
@lru_cache(None)
def snd(name):
    if name in SYN: x=SYN[name](); return x/np.abs(x).max()
    p=HERE/'sounds.npz'; Z=np.load(p) if p.exists() else {}
    if name not in Z: sys.exit(f'sound "{name}" does not exist. Ready: '+' '.join(sorted(list(Z)+list(SYN))))
    x=decode(Z[name].tobytes()); return x/np.abs(x).max()
OUT_={'square','alley','stage','market','party','door','park','street','yard','playground'}; BLK={'city':[('traffic',.4)],'beach':[('waves',.6)],'space':[('hum',.2)],'roof':[('wind',.3),('traffic',.15)],'hallway':[('lobby',.35)],'gym':[('lobby',.35)],'shop':[('lobby',.35)],'court':[('lobby',.35)],'museum':[('lobby',.35)],'jail':[('hum',.25)],'hospital':[('hum',.25)],'lab':[('hum',.25)],'office':[('hum',.25)],'bathroom':[('hum',.18)],'kitchen':[('hum',.2)],'stage':[('crowd',.3)],'classroom':[('kids',.25)]}
def ambience(s):
    if s['place']=='none': return []
    n,t=s['place'],s['time'] or 'day'; t={'sunset':'dusk','morning':'day'}.get(t,t); A={'day':[('birds',.45)],'dusk':[('birds',.2),('crickets',.12)],'night':[('crickets',.34)]}.get(t,[('hum',.12)]) if n in OUT_ else [('hum',.25)] if n in('cell','hospital','office') else [('wind',.3)] if n in('attic','stairs') else [('lobby',.4)] if n in('museum','court','hall') else [('kids',.25)] if n=='classroom' else [('clock',.22)]
    if FILM.get('look')=='block' and n in BLK: A=BLK[n]
    if n=='market': A=[('crowd',.5),('birds',.2)]
    if s['crowd']>=7 and n!='market': A=A+[('crowd',.5)]
    if 'rain' in s['fx']: A=[a for a in A if a[0] not in('birds','crickets')]+[('rain',.75)]
    return A
def siren(d): t=np.arange(int(d*SR))/SR; f=lp(230*(np.sin(2*np.pi*.95*t-1.4)>0)*1.,30)+560; ph=2*np.pi*np.cumsum(f)/SR; return fade(lp(hp(np.sin(ph)+.45*np.sin(3*ph)+.22*np.sin(5*ph),350),2600)*.12,.05,.25)
def mix_sound():
    """voice.wav + places + sfx + siren + music -> work/mix.wav"""
    n=int(SHOTS[-1]['f1']/FILM['fps']*SR); Z=lambda: np.zeros((n,2),F32); FX,AM,AL,MU=Z(),Z(),Z(),Z(); beds={}; al=[]; done=[]
    for i,s in enumerate(SHOTS):
        ex=[tuple(x) for x in s['amb']]; D_={} if any(x[0]=='none' for x in ex) else dict(ambience(s)); D_.update({k:v for k,v in ex if k!='none'})
        for k,v in D_.items():
            L=beds.setdefault(k,[])
            if L and abs(L[-1][1]-s['s'])<.02: L[-1][1]=s['e']; L[-1][2]=max(L[-1][2],v)
            else: L.append([s['s'],s['e'],v])
        if 'police' in s['fx']:
            if al and abs(al[-1][1]-s['s'])<.05: al[-1][1]=s['e']
            else: al.append([s['s'],s['e']])
        for nm,at,vol in s['sfx']:
            if any(a==nm and abs(b-s['s']-at)<.2 for a,b in done): continue
            done.append((nm,s['s']+at)); y=snd(nm); y=y/max(1e-6,np.sqrt(np.sort(y**2)[-len(y)//4:].mean()))*.16; m_=int((max(1.2,s['e']-s['s']-at)+.6)*SR); add(FX,fade(y[:m_],.004,.25 if len(y)>m_ else .08),s['s']+at,float(vol)*.8*float(FILM.get('sfx_volume',1.3 if FILM.get('look')=='block' else 1)),(-1)**i*.12)
    for k,L in beds.items():
        x=snd(k)
        for a,b,v in L:
            m=int((b-a+.4)*SR); y=x
            while len(y)<m: q=min(SR//2,len(x)//4); w=np.linspace(0,1,q); y=np.concatenate([y[:-q],y[-q:]*(1-w)+x[:q]*w,x[q:]])
            o=int((a*7.3)%1*max(0,len(y)-m)); y=y[o:o+m]; add(AM,fade(y/max(1e-6,np.sqrt((y**2).mean()))*.1,.35,.35),a-.2 if a>.3 else 0,v*.42)
    for a,b in al: add(AL,siren(b-a),a,db(-13))
    M={int(k):v for k,v in (FILM.get('music') or {1:'calm'}).items()}; ks=sorted(M); T_=FILM['T']['lines']; end=n/SR
    for j,k in enumerate(ks): music(MU,M[k],0 if j==0 and k==1 else T_[k-1]['s']-.12,T_[ks[j+1]-1]['s']-.12 if j+1<len(ks) else end-.4)
    N_=int(1.6*SR); ir=np.random.default_rng(7).normal(0,1,(N_,2))*np.exp(-np.arange(N_)/SR*4.2)[:,None]; ir=lp(ir,4500); ir/=np.sqrt((ir**2).sum(0)); m=1<<(n+N_).bit_length(); MU=MU*.8+.30*np.fft.irfft(np.fft.rfft(MU,m,axis=0)*np.fft.rfft(ir,m,axis=0),m,axis=0)[:n].astype(F32)
    VO=np.zeros(n,F32)
    if FILM.get('voice'): x=hp(decode('voice.wav'),75)[:n]; VO[:len(x)]=x
    e=np.sqrt(np.maximum(lp(VO**2,6),0)); dk=(1/(1+(e/.05)**1.2*.9))[:,None].astype(F32); rm=lambda x: np.sqrt((x[np.abs(x).sum(1)>1e-4]**2).mean()) if np.abs(x).max()>1e-4 else 1.
    MU*=.11*db(-14 if FILM.get('voice') else -9)/rm(MU)*float(FILM.get('music_volume',1)); mix=VO[:,None]+MU*(.45+.75*dk)+AM*(.6+.4*dk)+AL*(.45+.55*dk)+FX; k=int(.9*SR); mix[-k:]*=np.linspace(1,0,k)[:,None]; mix=np.tanh(mix*1.4)/1.4; Path('work').mkdir(exist_ok=True); wav('work/mix.wav',mix/max(1,np.abs(mix).max()/.98))
    v=np.abs(VO)>.02
    if v.any(): g=lambda x: 20*np.log10(np.sqrt((x[v]**2).mean())+1e-9); print('while someone speaks (dB): voice %.0f, music %.0f, room %.0f, effects %.0f'%(g(VO),g(MU*(.45+.75*dk)),g(AM),g(AL+FX)))
def finish():
    load(); ks=[k for s in SHOTS for k in chunks(s)]; miss=sorted({k[0]+1 for k in ks if not cfile(k).exists()}); o=FILM['out']
    if miss: sys.exit(f'shots not drawn yet: {miss} -> python short.py render')
    mix_sound(); Path('work/list.txt').write_text(''.join(f"file '{cfile(k).name}'\n" for k in ks)); r=subprocess.run([ff(),'-hide_banner','-i','work/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True).stderr.decode(errors='ignore'); j=json.loads(r[r.rindex('{'):r.rindex('}')+1])
    af='loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset},aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=false,aresample=48000'.format(**j); lim=FILM.get('max_mb',28); d=SHOTS[-1]['e']; tot=sum(cfile(k).stat().st_size for k in ks)/1e6+d*.02; vc=['-c:v','copy']
    if lim and FILM['height']<=720 and tot>lim: b=lim*.93*8/d-.17; vc=['-c:v','libx264','-preset','veryfast','-b:v',f'{b:.2f}M','-maxrate',f'{b*1.5:.2f}M','-bufsize',f'{b*2:.2f}M','-pix_fmt','yuv420p']
    subprocess.run([ff(),'-v','error','-y','-f','concat','-safe','0','-i','work/list.txt','-i','work/mix.wav','-map','0:v','-map','1:a',*vc,'-af',af,'-ar',str(SR),'-c:a','aac','-b:a','160k','-movflags','+faststart',o],check=True)
    r=subprocess.run([ff(),'-hide_banner','-i',o,'-f','null','-'],capture_output=True).stderr.decode(errors='ignore'); fr=re.findall(r'frame=\s*(\d+)',r); want=SHOTS[-1]['f1']; print(f"DONE {o}: {want/FILM['fps']:.1f} s, {FILM['W']}x{FILM['H']}, {len(SHOTS)} shots, {Path(o).stat().st_size/1e6:.1f} MB, pictures {fr[-1] if fr else '?'} of {want}")
def setup():
    t=time.time(); ff(); tm=dict(dur=2.,lines=[dict(who='nar',text='test',s=.3,e=1.5,words=[dict(w='test',s=.3,e=1.5)])],level=[0.]*60); pg=Page(dict(size='16:9',height=720,captions=False),tm,'shot(1,{place:"square",people:[p("mayor",0,2,"point","happy")],cam:look("mayor","full")})'); pg.boot(); g=pg.p.evaluate('gpu()'); a=time.time(); im,_=pg.pic(0,.5); b=time.time(); [pg.pic(0,.5+k/24) for k in range(6)]; c=time.time(); Path('work').mkdir(exist_ok=True); Path('work/setup.jpg').write_bytes(im); pg.close()
    print(f"python {sys.version.split()[0]} | {cores()} cores | ffmpeg ok | drawing: {g[:70]} | first picture {b-a:.1f} s, then {(c-b)/6*1000:.0f} ms each | sounds {(HERE/'sounds.npz').exists()} | test picture work/setup.jpg | {time.time()-t:.0f} s")
def study(src,limit=90):
    """everything that can be measured in a Short, and three picture sheets to look at"""
    if not Path(src).exists(): sys.exit(f'no file {src} here')
    inf=subprocess.run([ff(),'-hide_banner','-i',src],capture_output=True).stderr.decode(errors='ignore'); m=re.search(r'Duration: (\d+):(\d+):([\d.]+)',inf); v=re.search(r'Video:.*?(\d{3,5})x(\d{3,5})',inf); fp=re.search(r'([\d.]+) fps',inf)
    if not m or not v: sys.exit('this is not a video that can be read')
    dur=int(m[1])*3600+int(m[2])*60+float(m[3]); W,H=int(v[1]),int(v[2]); use=min(dur,limit); w,h=(54,96) if H>W else (96,54); f=10
    raw=subprocess.run([ff(),'-v','error','-t',f'{use:.2f}','-i',src,'-vf',f'fps={f},scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; A=np.frombuffer(raw,np.uint8); n=len(A)//(w*h*3); A=A[:n*w*h*3].reshape(n,h,w,3).astype(F32)
    D=np.abs(A[1:]-A[:-1]).mean((1,2,3)); cut=[0]
    for i,x in enumerate(D):
        near=np.median(D[max(0,i-8):i+9]); 
        if x>max(14,near*3.2) and i+1-cut[-1]>=3: cut.append(i+1)
    E=[(a/f,b/f) for a,b in zip(cut,cut[1:]+[n])]; L=[b-a for a,b in E]; out=Path('style'); out.mkdir(exist_ok=True); Path('style/numbers.json').unlink(missing_ok=True)
    def grab(t,wd): r=subprocess.run([ff(),'-v','error','-ss',f'{max(0,t):.2f}','-i',src,'-frames:v','1','-vf',f'scale={wd}:-2','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout; import io; return Image.open(io.BytesIO(r)).convert('RGB') if r else None
    ft=ImageFont.truetype(str(HERE/'fonts/Sign.ttf'),15)
    def sheet(ts,wd,cols,name):
        P_=[(t,grab(t,wd)) for t in ts]; P_=[x for x in P_ if x[1]]; hh=P_[0][1].height; im=Image.new('RGB',(cols*wd,math.ceil(len(P_)/cols)*(hh+20)),(20,20,26)); d=ImageDraw.Draw(im)
        for j,(t,q) in enumerate(P_): o=(j%cols*wd,j//cols*(hh+20)); im.paste(q.resize((wd-4,hh)),(o[0],o[1]+20)); d.text((o[0]+4,o[1]+2),f'{t:.1f} s',fill=(200,255,90),font=ft)
        im.save(out/name,quality=86); print('look at',f'style/{name}'); return [q for _,q in P_]
    tall=H>W; pick=E if len(E)<=20 else [E[int(i*len(E)/20)] for i in range(20)]; if_long=[(a+b)/2 for a,b in pick]
    if len(if_long)<8: if_long=[use*(i+.5)/12 for i in range(12)]
    sheet([.05,.5,1,1.5,2,3],200 if tall else 400,6 if tall else 3,'first_seconds.jpg'); Q=sheet(if_long,200 if tall else 320,7 if tall else 4,'shots.jpg'); sheet([use*.06,use*.4,use*.75],440 if tall else 700,3 if tall else 2,'big.jpg')
    im=Image.new('RGB',(64*len(Q),64)); [im.paste(q.resize((64,64)),(64*i,0)) for i,q in enumerate(Q)]; z=im.quantize(10,method=Image.Quantize.MEDIANCUT); pal=z.getpalette(); col=[('#%02x%02x%02x'%tuple(pal[c*3:c*3+3]),round(100*k/(im.width*im.height))) for k,c in sorted(z.getcolors(),reverse=True)]
    au='Audio:' in inf; lv=[]
    if au: x=decode(src,8000)[:int(use*8000)]; k=len(x)//4000; lv=np.sqrt((x[:k*4000].reshape(k,4000)**2).mean(1)+1e-9)
    N=dict(file=src,seconds=round(dur,1),studied_seconds=round(use,1),size=f'{W}x{H}',fps=float(fp[1]) if fp else None,shots=len(E),average_shot=round(sum(L)/len(L),2),shortest=round(min(L),1),longest=round(max(L),1),first_shots=[round(x,1) for x in L[:6]],colours=col,brightness=round(float(A.mean())/255,2),movement_inside_shots=round(float(np.median(D)),1),sound=au,quiet_share=round(float((lv<lv.max()*.05).mean()),2) if au else None)
    Path('style/numbers.json').write_text(json.dumps(N,indent=1),encoding='utf-8'); print(json.dumps(N))
def chat():
    """one file for a free web chat: it writes the scenes that are still missing"""
    r=lambda p: Path(p).read_text(encoding='utf-8',errors='replace').replace('\ufffd','-') if Path(p).exists() else ''
    if not Path('story.json').exists(): sys.exit('no story.json yet: this is for the step after the script')
    if not Path('timing.json').exists(): timing()
    F=sorted(glob.glob('scenes*.js')); src='\n'.join(r(f) for f in F); T_=json.loads(r('timing.json'))['lines']; had={int(x) for x in re.findall(r'shot\(\s*(\d+)',src)}; todo=[i+1 for i in range(len(T_)) if i+1 not in had]
    if not todo: sys.exit('every line has a shot: run  python short.py make')
    free=bool(re.search(r'engine\W{0,6}FREE',r('STYLE.md'),re.I)) or 'picture:' in src; blk=json.loads(r('story.json')).get('look')=='block'; g='BLOCK.md' if blk else 'FREE.md' if free else 'TOON.md'; j=2
    while Path(f'scenes_{j}.js').exists(): j+=1
    name=f'scenes_{j}.js' if F else 'scenes.js'; lines='\n'.join(f"line {i+1}: {l['s']:.2f} to {l['e']:.2f} s ({l['who']}) {l['text']}" for i,l in enumerate(T_))
    o=f"""# Job
Write scenes for a vertical 9:16 Short. An engine draws the pictures; you only write the scenes with the words of the guide below. Write the shots for these lines: {', '.join(map(str,todo))}. {'About 1.4 seconds per shot, 2 to 4 shots per line' if blk else 'About 1.7 seconds per shot, 2 or 3 shots per line, a sound (sfx) at every action you see'}. Answer with ONE JavaScript code block that contains only the new code, no text around it. Do not repeat code that is finished.
Checks before you answer: every one of these lines has a shot; every important word is seen the moment it is spoken; never the same picture size twice in a row; only names, places, poses, faces and things that the guide lists or that you draw yourself.

# The voice (when every line is spoken)
{lines}

# story.json (finished)
{r('story.json')}

{'# STYLE.md'+chr(10)+r('STYLE.md') if r('STYLE.md') else ''}

# Scenes that are finished
```js
{src or '// nothing yet'}
```

# THE GUIDE
{r(HERE/g)}
"""
    if blk: o+=f"\n# A finished example (another story, copy only how it is written)\n```js\n{r(HERE/'example/block_scenes.js')}\n```\n"
    elif not free: o+=f"\n# A finished example in the same language (another story, do not copy its story)\n```js\n{r(HERE/'example/scenes.js')}\n```\n"
    Path('for-chat.md').write_text(o,encoding='utf-8'); print(f'for-chat.md is ready ({len(o)//1000} KB), lines {todo[0]} to {todo[-1]} are missing.\n1. attach for-chat.md in the free chat at chat.deepseek.com and write: Do the job in this file.\n2. copy its code block into a new file called {name} in this folder\n3. python {os.path.relpath(__file__).replace(chr(92),"/")} make')
def make():
    timing(); subprocess.run([sys.executable,__file__,'render'],check=True); subprocess.run([sys.executable,__file__,'finish'],check=True)
# ---------------------------------------------------------------- the easy way: START + the free DeepSeek website
def drawer():
    """before the first film: is there a browser to draw with (Edge or Chrome)? If not, get a small one, once"""
    ok=Path('work/browser_ok')
    if ok.exists(): return
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        for c in [None]+(['msedge','chrome'] if os.name=='nt' or sys.platform=='darwin' else []):
            try: pw.chromium.launch(headless=True,**({'channel':c} if c else {})).close(); return ok.write_text(str(c))
            except Exception: pass
    say('Getting a small free browser for the drawing. Only once, 1 to 3 minutes ...'); r=subprocess.run([sys.executable,'-m','playwright','install','--only-shell','chromium'],capture_output=True,text=True,errors='replace')
    if r.returncode: stop_net(r.stderr+r.stdout,'a small browser')
    ok.write_text('own')
def clip(text=None):
    """reads or writes the clipboard, without extra parts"""
    mac=sys.platform=='darwin'; win=os.name=='nt'
    f=os.environ.get('KIT_CLIP')                              # tests: a file instead of the clipboard
    if f: return Path(f).write_text(text,encoding='utf-8') and text if text is not None else (Path(f).read_text(encoding='utf-8') if Path(f).exists() else '')
    try:
        if text is not None:
            c=['pbcopy'] if mac else ['powershell','-NoProfile','-Command','$t=[Console]::In.ReadToEnd(); Set-Clipboard -Value $t'] if win else ['xclip','-selection','clipboard']
            subprocess.run(c,input=text.encode('utf-8' if not win else 'ascii','replace'),capture_output=True,timeout=20); return text
        c=['pbpaste'] if mac else ['powershell','-NoProfile','-Command','[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Clipboard -Raw'] if win else ['xclip','-selection','clipboard','-o']
        return subprocess.run(c,capture_output=True,timeout=20).stdout.decode('utf-8','replace').lstrip('\ufeff').replace('\r\n','\n')
    except Exception: return ''
def loose(t):
    """a JavaScript object as chat models write it -> python"""
    o=[]; i=0
    for m in re.finditer(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|`[^`]*`|//[^\n]*|/\*.*?\*/',t,re.S):
        o.append(re.sub(r'([{,]\s*)([A-Za-z_]\w*|\d+)\s*:',r'\1"\2":',t[i:m.start()])); s=m[0]; i=m.end()
        if s[0]=='"': o.append(s)
        elif s[0] in "'`": o.append(json.dumps(s[1:-1].replace("\\'","'"),ensure_ascii=False))
    o.append(re.sub(r'([{,]\s*)([A-Za-z_]\w*|\d+)\s*:',r'\1"\2":',t[i:])); return json.loads(re.sub(r',(\s*[}\]])',r'\1',''.join(o)))
STYLES={'toon':'cartoon town','stick':'stickman'}          # more styles/CARTOON and STICKMAN; START itself = blocks
def guide(look,n):
    """for-deepseek.md: what the chat has to do + the numbers of the Short + the guide of the style + a finished example"""
    g=lambda f:(HERE/f).read_text(encoding='utf-8'); num='# The Short I like, measured by the kit\n```json\n'+json.dumps(n,indent=1)+'\n```\nThe picture sheet for-deepseek.jpg shows its shots with the time above each one.\n\n'; ex=lambda a,b:'\n# A finished example (another story, copy only how it is written)\n```js\nfilm('+json.dumps(a,indent=1,ensure_ascii=False)+');\n'+g(b)+'```\n'
    if look=='block': return g('CHAT.md')+num+g('BLOCK.md').replace('## story.json','## film(...), in this guide also called story.json')+ex(json.loads(g('example/block_story.json')),'example/block_scenes.js')
    t=g('TOON.md'); k=look=='stick'; t=re.sub(r'<!--pc-->.*?<!--/pc-->','',t,flags=re.S); t=re.sub(r'<!--toon-->.*?<!--/toon-->' if k else r'<!--/?toon-->','',t,flags=re.S); t=re.sub(r'<!--stick (.*?) stick-->',r'\1' if k else '',t,flags=re.S); t=re.sub(r'<!--web\n(.*?)web-->',r'\1',t,flags=re.S)
    if k: t=g('STICK.md')+'\n'+t.replace('#240C78','#17131c').replace('{"title": "In This Town, It\'s Illegal to Open an Umbrella",\n "town": {"palette": "rose", "landmark": "fountain", "shops": ["BAKERY", "BOOKS", "SHOES", "CAFE"]},\n "sign": {"icon": "umbrella", "text": "NO|UMBRELLAS"},','{"title": "The Can Came 40 Years Before the Can Opener",\n "town": {"palette": "sand", "landmark": "clock", "shops": ["BAKERY", "BOOKS", "SHOES", "CAFE"]},').replace('["nar: It starts to rain. So you open your umbrella.", "cop: Freeze! Drop the umbrella!"]','["nar: The can was invented. The can opener came over forty years later.", "joe: So how do I open this?"]')
    e=json.loads(g('example/stick_story.json' if k else 'example/story.json')); [e.pop(x,None) for x in('out','size','height')]
    return g('CHAT_STICK.md' if k else 'CHAT_TOON.md')+num+re.sub(r'\n{3,}','\n\n',t)+ex(e,'example/stick_scenes.js' if k else 'example/scenes.js')
def split_film(t):
    """the code block of the chat -> (story, scenes)"""
    m=re.search(r'```\w*\n(.*?film\s*\(.*?)```',t,re.S); t=(m[1] if m else t).replace('\u201c','"').replace('\u201d','"'); a=re.search(r'\bfilm\s*\(\s*(?=\{)',t)
    if not a or 'shot(' not in t: return None
    q=None; d=0; i=a.end()
    while i<len(t):
        c=t[i]
        if q:
            if c=='\\': i+=1
            elif c==q: q=None
        elif c in '"\'`': q=c
        elif c in '{[(': d+=1
        elif c in '}])':
            d-=1
            if d==0: break
        i+=1
    st=loose(t[a.end():i+1]); rest=re.sub(r'^\s*\)\s*;?','',t[i+1:]); return st,(t[:a.start()]+rest).strip()+'\n'
BAR=None
def bar(x):
    """START shows one calm line instead of the numbers"""
    if BAR: n=int(x*30); print('\r  '+'\u2588'*n+'\u2591'*(30-n)+f' {x*100:3.0f} %',end='' if x<1 else '\n',file=BAR,flush=True)
def quiet(f,*a):
    global BAR
    import io,contextlib
    b=io.StringIO(); BAR=sys.stdout
    try:
        with contextlib.redirect_stdout(b): return f(*a)
    finally: BAR=None; Path('work').mkdir(exist_ok=True); open('work/log.txt','a',encoding='utf-8').write(b.getvalue())
def make():
    bar(0); timing(); bar(.02); check(); bar(.12); render(); bar(.96); finish(); bar(1)
def say(*x): print('\n'+'\n'.join('  '+l for l in x)+'\n',flush=True)
def show(p):
    if os.environ.get('KIT_QUIET'): return
    try: os.startfile(p) if os.name=='nt' else subprocess.run(['open' if sys.platform=='darwin' else 'xdg-open',str(p)],capture_output=True)
    except Exception: pass
def to_chat(msg):
    clip(msg); say('DeepSeek has to repair something. I copied the message for it.','Go to your DeepSeek chat, paste (Ctrl+V), send,','then copy the new code and double-click START again.','','The message:',*msg.split('\n')[:12])
def check():
    """one picture of every shot: all errors come in one message, small slips are repaired by the engine"""
    load(); jobs=[(s['i'],(s['e']-s['s'])*.5) for s in SHOTS]; order(jobs,lambda j:j[0]); n=min(workers(),max(1,len(jobs)//5)); p=pool(n); R=sorted(p.map(_still,jobs,chunksize=max(2,len(jobs)//(n*2))),key=lambda r:r[0]); p.close(); p.join(); E=[]
    for i,t,b,c in R:
        if b is None and c not in E: E.append(c)
    if E: sys.exit('ERROR in the scenes:\n'+'\n'.join(E[:8]))
def start():
    """one double-click = one step: study the Short / build what DeepSeek wrote / add the voice"""
    getattr(sys.stdout,'reconfigure',lambda **k:0)(errors='replace'); own=json.loads(Path('work/own.json').read_text()) if Path('work/own.json').exists() else []; Path('work').mkdir(exist_ok=True)
    sf=Path('work/style.txt'); was=sf.read_text().strip() if sf.exists() else 'block'; look=os.environ.get('KIT_STYLE','').strip().lower() or was; look=look if look in STYLES else 'block'; say('CLONE SHORT KIT',*([f'Style: {STYLES[look]}'] if look!='block' else []))
    if look!=was:                                             # another style: new file for DeepSeek, the old film moves to versions
        sf.write_text(look); Path('for-deepseek.md').unlink(missing_ok=True)
        for f in('story.json','scenes.js'):
            if Path(f).exists(): Path('versions').mkdir(exist_ok=True); shutil.move(f,f'versions/{was}_{f}')
    try: got=split_film(clip()); bad=None
    except Exception as e: got=None; bad=str(e)
    if bad: return to_chat(f'The kit says: film({{...}}) cannot be read ({bad}). Write it as plain JSON and send the whole film again in one code block.')
    h=hashlib.md5(json.dumps(got).encode()).hexdigest() if got else ''; seen=Path('work/last_code.txt'); new=got and (not seen.exists() or seen.read_text()!=h)
    if not Path('for-deepseek.md').exists():
        v=sorted([p for p in Path('.').iterdir() if p.suffix.lower() in('.mp4','.mov','.webm','.mkv') and p.name not in own],key=lambda p:-p.stat().st_mtime)
        if not v: return say('Step 1: put the Short you like into this folder,','then double-click START again.')
        say(f'Studying {v[0].name} ...'); quiet(study,str(v[0])); N=json.loads(Path('style/numbers.json').read_text()); say(f"{N['shots']} shots in {N['studied_seconds']:.0f} seconds. A new picture every {N['average_shot']} seconds."); shutil.copy('style/shots.jpg','for-deepseek.jpg')
        n=dict(length=f"{N['seconds']} s",shots_in_the_first_90_s=N['shots'],average_shot=f"{N['average_shot']} s",first_shots=N['first_shots'],main_colours=[c for c,_ in N['colours'][:6]],brightness_0_to_1=N['brightness'],has_sound=N['sound'])
        Path('for-deepseek.md').write_text(guide(look,n),encoding='utf-8')
        return say('Done. Two new files are in this folder:','  for-deepseek.md   and   for-deepseek.jpg','','Open chat.deepseek.com, drag both files into the chat, and write:','  Clone the style of this Short. Its title is: ...')
    vo=Path('voice.mp3')
    if new:
        st,src=got; st.update(look=look,size='9:16',soft=1); [st.pop(x,None) for x in('height','fps') if look!='block']; st.pop('out',None); st.pop('voice',None); st['title']=str(st.get('title') or 'My Short')
        sj=Path('story.json'); ot=json.loads(sj.read_text(encoding='utf-8')).get('title') if sj.exists() else None
        if vo.exists() and ot and ot!=st['title'] and vo.stat().st_mtime<sj.stat().st_mtime:   # a new film: the voice of the last one is put away, not used
            Path('versions').mkdir(exist_ok=True); j=1
            while Path(f'versions/voice_{j}.mp3').exists(): j+=1
            shutil.move('voice.mp3',f'versions/voice_{j}.mp3'); say('New film: the voice of the last one is now in the folder versions.')
        if vo.exists(): st.update(voice='voice.mp3',captions=True)
        Path('story.json').write_text(json.dumps(st,indent=1,ensure_ascii=False),encoding='utf-8'); Path('scenes.js').write_text(src,encoding='utf-8'); [p.unlink() for p in Path('.').glob('scenes_*.js')]; seen.write_text(h)
        Path('script.txt').write_text('\n'.join(re.sub(r'^\s*[^\W\d][\w,& ]{0,24}?\s*:\s+','',x) for x in st['lines']),encoding='utf-8'); k=len(own)+1; (Path('versions')/str(k)).mkdir(parents=True,exist_ok=True); [shutil.copy(f,Path('versions')/str(k)) for f in('story.json','scenes.js')]; say(f"Got the code: \"{st['title']}\", {len(st['lines'])} lines, {len(re.findall(r'(?m)^shot[(]',src))} shots.")
    elif not Path('story.json').exists(): return say('Next step: in your DeepSeek chat press Copy on the code block,','then double-click START again.')
    st=json.loads(Path('story.json').read_text(encoding='utf-8'))
    if vo.exists() and not st.get('voice'): st.update(voice='voice.mp3',captions=True); say('Your voice is here: voice.mp3')
    if st.get('voice'): st.setdefault('voice_pitch',1.33 if look=='block' else 1); st.setdefault('voice_speed',1.3 if look=='block' else 1); (st['voice_pitch'],st['voice_speed'])!=(1,1) and say(f"The teller's voice gets {st['voice_pitch']:g} times higher and {st['voice_speed']:g} times faster, like in the viral ones.")
    slug=re.sub(r'[^a-z0-9]+','-',st['title'].lower()).strip('-')[:40] or 'short'
    drawer()
    def build(first,name):
        k=1
        while (Path(f'{name}_{k}.mp4')).exists(): k+=1
        s2=dict(st,out=f'{name}_{k}.mp4'); s2.pop('first',None)
        if first: s2['first']=first
        if first and not st.get('picture'): s2.update(rough=1,quality='fast')
        Path('story.json').write_text(json.dumps(s2,indent=1,ensure_ascii=False),encoding='utf-8')
        try: quiet(make)
        finally: Path('story.json').write_text(json.dumps(st,indent=1,ensure_ascii=False),encoding='utf-8')
        own.append(s2['out']); Path('work/own.json').write_text(json.dumps(own)); show(s2['out']); return s2['out']
    try:
        if not st.get('voice') and new:
            n=0; w=0
            while n<len(st['lines']) and w<32: w+=len(st['lines'][n].split()); n+=1
            ro=not st.get('picture'); say(*(['Drawing the first 10 seconds as a rough cut ...','Plain light, still camera. Check the story first.'] if ro else ['Drawing the first 10 seconds with your look ...'])); f=build(n,'test'); say(f'Your {"rough cut" if ro else "test"} is ready: {f}','',*(['Next: send DeepSeek your director\'s note (light, shadows, outline, camera),','copy the new code, double-click START again.'] if ro else ['Not happy? Tell DeepSeek what to change, copy the new code, double-click START again.','Happy? Press Enter here, then I draw the whole Short.'])); 
            try: input('  Enter = whole Short, or close this window: ')
            except EOFError: return
        say('Drawing the whole Short ...'); f=build(0,slug); say(f'Finished: {f}',*(['','Before you post it: look up the list "Facts to check" from DeepSeek.'] if look=='stick' else []),*([] if st.get('voice') else ['','For a voice: read script.txt aloud, or use a voice tool.','Save it here as voice.mp3, then double-click START again.']))
    except SystemExit as e:
        if e.code and isinstance(e.code,str) and ('ERROR' in e.code or 'shot' in e.code or 'story.json' in e.code): to_chat('The kit says: '+e.code[:900]+'\nRepair this and send the whole film again in one code block.')
        else: raise
def main():
    a=sys.argv[1:] or ['help']; opt=lambda k: [int(x) for x in a[a.index(k)+1].split(',')] if k in a and a.index(k)+1<len(a) else None
    if a[0]=='setup': setup()
    elif a[0]=='start': start()
    elif a[0]=='study': study(a[1] if len(a)>1 else 'reference.mp4')
    elif a[0]=='timing': timing()
    elif a[0]=='stills': stills(opt('--shot'))
    elif a[0]=='render': render((opt('--budget') or [0])[0],opt('--shot'))
    elif a[0]=='finish': finish()
    elif a[0]=='chat': chat()
    elif a[0]=='make': make()
    else: print(__doc__)
if __name__=='__main__': main()
