import json, soundfile as sf, numpy as np, re, librosa
from kokoro_onnx import Kokoro
from lines import LINES
k=Kokoro("/home/claude/tts/kokoro.onnx","/home/claude/tts/voices.bin")
def speed_for(p):
    if re.search(r"(seconds|metres)\.$",p): return 1.08      # depth call-outs: steady
    if len(p.split())<=3: return 1.0             # short punchy reveals: slower
    return 1.18                                   # setup sentences: brisker
SLANG=("Fr.","Lowkey terrifying.","You're cooked.","No cap, he was fine.","Or stay inside, twin?","But nah, you won't explode.")
def tone_for(p):
    if p in SLANG: return (1.5,1.05)            # playful, a bit higher
    if p.endswith("?"): return (1.0,1.0)        # curious
    if re.search(r"(seconds|metres)\.$",p): return (-0.5,1.0)
    if len(p.split())<=3: return (-1.5,0.9)     # short reveal: lower, quieter
    return (0.0,1.0)
def pause_after(p,j,n):
    if j==n-1: return 0
    if re.search(r"(seconds|metres)\.$",p): return 0.8
    if len(p.split())<=3: return 0.58
    return 0.35
durs=[]; segs=[]
for i,(t,kw,shot,cnt,lab) in enumerate(LINES):
    parts=[p.strip() for p in t.split("|")]; out=[]; ls=[]; pos=0
    for j,p in enumerate(parts):
        a,sr=k.create(p,voice="am_michael",speed=speed_for(p),lang="en-us")
        idx=np.where(np.abs(a)>0.01)[0]; a=a[max(0,idx[0]-300):idx[-1]+900]
        pt,vl=tone_for(p); sf.write("_x.wav",a,sr); import subprocess as _sp
        _sp.run(["ffmpeg","-v","error","-y","-i","_x.wav","-af",f"rubberband=pitch={2**(pt/12)}:formant=preserved,volume={vl}","-ar",str(sr),"_y.wav"],check=True)
        a,_=sf.read("_y.wav",dtype="float32")
        ls.append((p,pos/sr,len(a)/sr)); out.append(a); pos+=len(a)
        pz=pause_after(p,j,len(parts))
        if pz: out.append(np.zeros(int(pz*sr),np.float32)); pos+=int(pz*sr)
    a=np.concatenate(out); sf.write(f"raw{i}.wav",a,sr)
    import subprocess; subprocess.run(["ffmpeg","-v","error","-y","-i",f"raw{i}.wav","-af","highpass=f=70,equalizer=f=3000:t=q:w=1.5:g=2,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120","-ar",str(sr),f"l{i}.wav"],check=True); durs.append(len(a)/sr); segs.append(ls)
json.dump({"durs":durs,"sr":sr,"segs":segs},open("durs.json","w")); print(sum(durs))
