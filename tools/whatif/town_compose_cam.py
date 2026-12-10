import json, math, random, subprocess, sys, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps
from lines import LINES
OUT=sys.argv[1] if len(sys.argv)>1 else "out.mp4"
SHOTDIR="/home/claude/space/"
W,H,FPS=1080,1920,30; GAP=0.12; TAIL=0.6
D=json.load(open("durs.json")); durs=D["durs"]; SR=D["sr"]; SEGS=D["segs"]
starts=[];t=0.1
for d in durs: starts.append(t); t+=d+GAP
TOTAL=t+TAIL; NF=int(TOTAL*FPS)
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FX="/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
fCap=ImageFont.truetype(FB,100); fBig=ImageFont.truetype(FB,150); fMid=ImageFont.truetype(FX,46); fSm=ImageFont.truetype(FX,34); fBan=ImageFont.truetype(FB,64)
FONTS={}; Y=(255,214,10); PINK=(255,46,99); K=(17,17,17); WH=(255,255,255)
logo=Image.open("/home/claude/brand2/What_corner_logo_for_videos.png").resize((96,96),Image.LANCZOS)
cache={}
def still(name):
    if name not in cache:
        im=Image.open(SHOTDIR+"town_"+name+".png").convert("RGB").resize((W,H))
        if name=="s7": im=ImageOps.colorize(ImageOps.grayscale(im),(40,25,10),(255,230,180)).convert("RGB")
        cache[name]=im
    return cache[name]
import glob as _g
CAMN={}
def frame(name,local,sdur=99):
    if name not in CAMN: CAMN[name]=len(_g.glob(f"{SHOTDIR}cam/{name}_*.jpg"))
    rate=min(1.0,(CAMN[name]/15.0)/max(0.1,sdur))
    idx=min(CAMN[name],int(local*15*rate)+1); k=(name,idx)
    if k not in cache:
        if len(cache)>40: cache.clear()
        cache[k]=Image.open(f"{SHOTDIR}cam/{name}_{idx:04d}.jpg").convert("RGB").resize((W,H),Image.BICUBIC)
    return cache[k]
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def text_c(d,xy,txt,font,fill=WH,sw=8,anchor="mm"): d.text(xy,txt,font=font,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=K)
def line_at(tt):
    for i in range(len(LINES)-1,-1,-1):
        if tt>=starts[i]-0.05: return i
    return 0
def key_time(i):
    key=LINES[i][1]
    for (p,o,dd) in SEGS[i]:
        w=p.split()
        if key in w:
            j=w.index(key); tot=sum(len(x)+1 for x in w); pre=sum(len(x)+1 for x in w[:j]); return starts[i]+o+dd*pre/tot
    return starts[i]
KT=[key_time(i) for i in range(len(LINES))]
segs_nah=SEGS[7][1][1]; segs_damn=SEGS[5][2][1]
random.seed(2); dust=[(random.random()*W,random.random()*H,random.uniform(1,3.5)) for _ in range(90)]
def counter_val(tt):
    i=line_at(tt); v=LINES[i][3]
    if v is None: return None
    nxt=LINES[i+1][3] if i+1<len(LINES) else None
    if nxt is not None and 0<nxt-v<=20:
        s0=starts[i]; e0=starts[i+1]; return v+(nxt-v)*ease((tt-s0)/(e0-s0))
    return v
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","video.mp4"],stdin=subprocess.PIPE)
for f in range(NF):
    tt=f/FPS; i=line_at(tt); shot=LINES[i][2]
    s0=starts[i]; e0=starts[i+1] if i+1<len(LINES) else TOTAL
    p=(tt-s0)/max(0.1,e0-s0)
    base=frame(shot,max(0,tt-s0),e0-s0)
    # Ken Burns: alternate push-in / pull-out and pan
    z=1.03
    if shot in ("s3","s4"): z+=0.03*math.sin(tt*3)
    
    dx=0; dy=0
    # punch on key word
    for kt in KT:
        if 0<=tt-kt<0.3: z*=1+0.05*(1-(tt-kt)/0.3)
    nw,nh=int(W*z),int(H*z); big=base.resize((nw,nh),Image.BILINEAR)
    l=int((nw-W)/2+dx); tp=int((nh-H)/2+dy); l=max(0,min(nw-W,l)); tp=max(0,min(nh-H,tp))
    im=big.crop((l,tp,l+W,tp+H))
    if shot=="s6": im=ImageEnhance.Brightness(im).enhance(1-0.55*ease(p))
    # shake when door opens
    sk=next((st for st in (starts[1],starts[7]+segs_nah,starts[5]+segs_damn) if 0<=tt-st<0.8),None)
    if sk is not None:
        a=16*(1-(tt-sk)/0.8); im=im.transform(im.size,Image.AFFINE,(1,0,int(a*math.sin(tt*60)),0,1,int(a*math.cos(tt*47))))
    # quick flash cut on shot change
    if 0<=tt-s0<0.08 and i>0: im=Image.blend(im,Image.new("RGB",(W,H),WH),0.35)
    d=ImageDraw.Draw(im,"RGBA")
    for sx,sy,r in dust:
        y=(sy+tt*20*r)%H; d.ellipse([sx-r,y-r,sx+r,y+r],fill=(255,255,255,90))
    # HUD
    im.paste(logo,(W//2-48,150),logo)
    cv=counter_val(tt)
    if cv is not None and LINES[i][4] is None:
        text_c(d,(W//2,330),f"0:{int(cv):02d}" if cv<60 else f"{int(cv)//60}:{int(cv)%60:02d}",fBig,sw=11)
        oxy=max(0,100-cv*6.5)
        text_c(d,(W//2,440),f"OXYGEN {int(oxy)}%",fMid,fill=Y if oxy>20 else PINK,sw=7)
        panic=min(1,0.25+cv/15*0.75)
        pw=500; px0=W/2-pw/2+50; py=505
        text_c(d,(px0-18,py),"PANIC",fSm,anchor="rm",sw=6)
        d.rounded_rectangle([px0,py-19,px0+pw,py+19],radius=19,fill=(0,0,0,150),outline=K,width=4)
        col=(60,220,90) if panic<0.4 else (255,214,10) if panic<0.75 else (255,46,60)
        d.rounded_rectangle([px0+4,py-15,px0+4+(pw-8)*panic,py+15],radius=15,fill=col)
        if panic>=1 and int(tt*6)%2==0: text_c(d,(px0+pw/2,py),"MAX",fSm,sw=6)
    if LINES[i][4]:
        a=ease((tt-s0)/0.3)
        d.rounded_rectangle([W/2-330,290,W/2+330,400],radius=26,fill=Y+(int(240*a),),outline=K,width=6)
        d.text((W/2,345),LINES[i][4],font=fBan,fill=K,anchor="mm")
    if shot=="t11": d.text((330,1180),"?!",font=fSm,fill=Y+(170,),anchor="mm")
    # spot the hidden banner
    if tt<3.0:
        a=ease(tt/0.3)*(1-ease((tt-2.6)/0.4))
        d.rounded_rectangle([W/2-320,430,W/2+320,515],radius=26,fill=PINK+(int(235*a),),outline=K+(int(255*a),),width=5)
        d.text((W/2,473),"SPOT THE HIDDEN ?!",font=fMid,fill=WH+(int(255*a),),anchor="mm",stroke_width=5,stroke_fill=K+(int(255*a),))
    # captions (safe zone, centre-lower)
    if starts[i]<=tt<=starts[i]+durs[i]+0.1:
        seg=None
        for (pp,o,dd) in SEGS[i]:
            if starts[i]+o<=tt: seg=(pp,o,dd)
        if seg:
            pp,o,dd=seg; st=tt-(starts[i]+o); words=pp.split(); chunks=[words[j:j+1] for j in range(0,len(words),1)]
            wts=[sum(len(w) for w in c)+3 for c in chunks]; tot=sum(wts); x=min(st,dd)/dd*tot; acc=0; ci=len(chunks)-1; cs=0
            for j,w in enumerate(wts):
                if x<acc+w: ci=j; cs=acc; break
                acc+=w
            ch=chunks[ci]; age=(x-cs)/tot*dd if st<=dd else 1; sc=1+0.16*max(0,1-age/0.12)
            layer=Image.new("RGBA",(W,240),(0,0,0,0)); ld=ImageDraw.Draw(layer); fc=fCap
            tw=sum(ld.textlength(w+" ",font=fc) for w in ch)
            if tw>900: sz=int(100*900/tw); fc=FONTS.setdefault(sz,ImageFont.truetype(FB,sz))
            ws=[ld.textlength(w+" ",font=fc) for w in ch]; tw=sum(ws)-ld.textlength(" ",font=fc); cx=W/2-tw/2
            for w,wd in zip(ch,ws):
                ld.text((cx,120),w,font=fc,fill=Y if w==LINES[i][1] else WH,anchor="lm",stroke_width=10,stroke_fill=K); cx+=wd
            nw2,nh2=int(W*sc),int(240*sc); layer=layer.resize((nw2,nh2),Image.BILINEAR); im.paste(layer,(int(W/2-nw2/2),int(1250-nh2/2)),layer)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait()
# ---------- audio ----------
N=int(TOTAL*SR); ta=np.arange(N)/SR; voice=np.zeros(N,np.float32)
for i in range(len(LINES)):
    a,_=sf.read(f"l{i}.wav",dtype="float32"); s=int(starts[i]*SR); voice[s:s+len(a)]+=a[:N-s]
bed=np.zeros(N,np.float32)
dark_t=TOTAL+1; 
for b in np.arange(0.1,TOTAL,60/96):
    if False: continue   # silence after blackout
    s=int(b*SR); n=int(0.25*SR); x=np.arange(n)/SR; bed[s:s+n]+=(0.42*np.sin(2*np.pi*(52+55*np.exp(-x*30))*x)*np.exp(-x*12))[:max(0,N-s)]
pad=0.05*np.sin(2*np.pi*55*ta)+0.035*np.sin(2*np.pi*82.4*ta)+0.025*np.sin(2*np.pi*110*ta+0.3*np.sin(0.2*ta))
padmask=np.ones_like(ta,dtype=bool); bed+=pad*padmask
# heartbeat speeding up from line 3 to blackout
hb=starts[3]; rate=1.1
while hb<starts[5]:
    for off in (0,0.18):
        s=int((hb+off)*SR); n=int(0.15*SR); x=np.arange(n)/SR; bed[s:s+n]+=(0.6*np.sin(2*np.pi*48*x)*np.exp(-x*25))[:max(0,N-s)]
    hb+=1/rate; rate=min(2.6,rate+0.12)
rng=np.random.default_rng(1)
for i in range(1,len(LINES)):
    s=int(starts[i]*SR); n=int(0.55*SR); nz=np.convolve(rng.standard_normal(n),np.ones(30)/30,mode="same"); env=np.sin(np.linspace(0,np.pi,n))**2
    bed[s:s+n]+=(0.45*nz*env)[:max(0,N-s)]
# air rush at door open
s=int(starts[1]*SR); n=int(2.0*SR); nz=rng.standard_normal(n); nz=np.convolve(nz,np.ones(6)/6,mode="same"); env=np.exp(-np.arange(n)/SR*1.5)
bed[s:s+n]+=(0.6*nz*env)[:max(0,N-s)]
s=int(starts[1]*SR); n=int(1.2*SR); x=np.arange(n)/SR; bed[s:s+n]+=(0.8*np.sin(2*np.pi*(38+40*np.exp(-x*8))*x)*np.exp(-x*3.5))[:max(0,N-s)]
# 2-note sting on last line
def note(f,dur,amp):
    x=np.arange(int(dur*SR))/SR; tone=sum(a*np.sin(2*np.pi*f*h*x) for h,a in ((1,1),(2,0.45),(3,0.2))); return amp*tone*np.clip(x/0.004,0,1)*np.exp(-x*5)
pass  # no end sting: clean loop
venv=np.convolve(np.abs(voice),np.ones(2400)/2400,mode="same"); duck=1-0.75*np.clip(venv*15,0,1)
bed=np.tanh(bed*1.2)/1.2; mix=voice*1.0+bed*0.22*duck; mix=mix/np.max(np.abs(mix))*0.95; sf.write("audio_raw.wav",mix,SR)
subprocess.run(["ffmpeg","-v","error","-y","-i","audio_raw.wav","-af","acompressor=threshold=-18dB:ratio=3:attack=5:release=80,loudnorm=I=-14:TP=-1.5:LRA=9","-ar","44100","audio.wav"],check=True)
subprocess.run(["ffmpeg","-v","error","-y","-i","video.mp4","-i","audio.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest",OUT],check=True)
print("done",TOTAL)
