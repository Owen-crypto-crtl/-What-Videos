# Best-of-N narrator lines scored toward the "neck gets longer" reference profile (Colab GPU)
import json, os, sys, subprocess, requests, traceback, re
T='whatstories4u-cb-91x7'
def note(m):
    try: requests.post('https://ntfy.sh/'+T, data=m.encode(), timeout=10)
    except Exception: pass
TGT=dict(med=206,p10=141,p90=296,wps=3.3)
try:
    import torch, numpy as np, librosa, soundfile as sf
    from chatterbox.tts import ChatterboxTTS
    from transformers import pipeline
    G='https://raw.githubusercontent.com/Owen-crypto-crtl/-What-Videos/main/'
    out='/content/vj3'; os.makedirs(out,exist_ok=True)
    REF={'owen':'assets/voices/ref_owen_clean.wav','fable':'assets/voices/ref_fable.wav','eric':'assets/voices/ref_mike_am_eric.wav'}
    TGTS={'owen':(206,141,296),'eric':(165,110,245)}
    for k,f in REF.items(): open(f'{out}/ref_{k}.wav','wb').write(requests.get(G+f).content)
    jobs=requests.get(G+sys.argv[1]).json()
    DEV='cuda' if torch.cuda.is_available() else 'cpu'
    torch.set_num_threads(os.cpu_count() or 2)
    m=ChatterboxTTS.from_pretrained(device=DEV)
    asr=pipeline('automatic-speech-recognition',model='openai/whisper-base.en' if DEV=='cpu' else 'openai/whisper-small.en',device=0 if DEV=='cuda' else -1)
    SEEDS=((3,0.0),(17,0.1),(42,0.15),(7,0.25)) if DEV=='cuda' else ((3,0.05),(17,0.2))
    if len(sys.argv)>2: SEEDS=((5,0.0),(11,0.1),(23,0.15),(31,0.25))[:int(sys.argv[2])]
    def norm(s): return re.sub(r'[^a-z ]','',s.lower().replace('-',' ')).split()
    def wer(a,b):
        a,b=norm(a),norm(b); d=list(range(len(b)+1))
        for i,x in enumerate(a,1):
            p=d[:]; d[0]=i
            for j,y in enumerate(b,1): d[j]=min(p[j]+1,d[j-1]+1,p[j-1]+(x!=y))
        return d[-1]/max(1,len(a))
    report={}; note(f'V3 start {len(jobs)} on {DEV}')
    for n,job in enumerate(jobs):
        v,key,text,ex,cfg=job[:5]; tgt=job[5] if len(job)>5 else None
        best=None
        for seed,dx in SEEDS:
            torch.manual_seed(seed)
            w=m.generate(text,audio_prompt_path=f'{out}/ref_{v}.wav',exaggeration=min(1.2,ex+dx),cfg_weight=cfg,temperature=0.8)
            y=w.squeeze().cpu().numpy(); sr=m.sr
            yt,_=librosa.effects.trim(y,top_db=35)
            hyp=asr({'raw':librosa.resample(yt,orig_sr=sr,target_sr=16000),'sampling_rate':16000})['text']
            e=wer(text,hyp)
            f0,vf,_=librosa.pyin(yt,fmin=60,fmax=420,sr=sr,frame_length=1024); f0=f0[~np.isnan(f0)]
            if len(f0)>10:
                md,a,b=np.median(f0),np.percentile(f0,10),np.percentile(f0,90)
                tm=TGTS.get(v,(206,141,296)); pd=min(3,abs(md-tm[0])/40+abs(a-tm[1])/45+abs(b-tm[2])/55)
            else: md=a=b=0; pd=3
            dur=len(yt)/sr; wps=len(norm(text))/max(dur,0.1)
            score=-3*e-(0.6*pd if v in TGTS else 0)-(0.4*abs(wps-TGT['wps']) if tgt is None else 1.2*abs(dur/tgt-1))
            cand=dict(seed=seed,ex=round(ex+dx,2),wer=round(e,2),med=int(md),p10=int(a),p90=int(b),wps=round(wps,2),score=round(score,3),hyp=hyp)
            if best is None or score>best['score']:
                best=cand; sf.write(f'{out}/_best.wav',yt,sr)
        subprocess.run(f'ffmpeg -v error -y -i {out}/_best.wav -c:a pcm_s16le {out}/{key}.wav',shell=True)
        report[key]=dict(voice=v,text=text,**best)
        if n%8==0: note(f'V3 {n}/{len(jobs)}')
    json.dump(report,open(f'{out}/report.json','w'),indent=1)
    zl=' '.join(k+'.wav' for k in report)
    subprocess.run(f'cd {out} && rm -f ../vj3.zip && zip -q ../vj3.zip {zl} report.json',shell=True)
    r=requests.post('https://tmpfiles.org/api/v1/upload',files={'file':open('/content/vj3.zip','rb')})
    note('V3URL '+r.json()['data']['url'])
except Exception:
    note('V3ERR '+traceback.format_exc()[-1400:])
