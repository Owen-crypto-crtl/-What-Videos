# Best-of-N voice generation with automatic quality check (runs on Colab GPU)
import json, os, sys, subprocess, requests, traceback, re, time
T='whatstories4u-cb-91x7'
def note(m): requests.post('https://ntfy.sh/'+T, data=m.encode())
try:
    import torch, torchaudio, numpy as np, librosa
    from chatterbox.tts import ChatterboxTTS
    from transformers import pipeline
    G='https://raw.githubusercontent.com/Owen-crypto-crtl/-What-Videos/main/assets/voices/'
    REF={'owen':'ref_owen_clean','owenraw':'ref_owen','heart':'ref_heart','puck':'ref_puck','liam':'ref_mike_am_liam','adam':'ref_mike_am_adam','heart':'ref_heart','puck':'ref_puck','adam':'ref_mike_am_adam','liam':'ref_mike_am_liam'}
    os.makedirs('/content/vj2',exist_ok=True)
    for k,f in REF.items(): open(f'/content/vj2/ref_{k}.wav','wb').write(requests.get(G+f+'.wav').content)
    jobs=json.load(open('/content/voice_jobs2.json'))
    m=ChatterboxTTS.from_pretrained(device='cuda')
    asr=pipeline('automatic-speech-recognition',model='openai/whisper-small.en',device=0)
    def norm(s): return re.sub(r'[^a-z ]','',s.lower().replace('-',' ')).split()
    def wer(a,b):
        a,b=norm(a),norm(b); d=list(range(len(b)+1))
        for i,x in enumerate(a,1):
            p=d[:]; d[0]=i
            for j,y in enumerate(b,1): d[j]=min(p[j]+1,d[j-1]+1,p[j-1]+(x!=y))
        return d[-1]/max(1,len(a))
    report={}
    note(f'voice job start {len(jobs)}')
    for n,(v,key,text,ex,cfg) in enumerate(jobs):
        best=None
        for seed in (3,17,42):
            torch.manual_seed(seed)
            w=m.generate(text,audio_prompt_path=f'/content/vj2/ref_{v}.wav',exaggeration=ex,cfg_weight=cfg,temperature=0.8)
            y=w.squeeze().cpu().numpy(); sr=m.sr
            yt,_=librosa.effects.trim(y,top_db=35)
            hyp=asr({'raw':librosa.resample(yt,orig_sr=sr,target_sr=16000),'sampling_rate':16000})['text']
            e=wer(text,hyp)
            f0,vf,_=librosa.pyin(yt,fmin=60,fmax=400,sr=sr,frame_length=1024)
            f0=f0[~np.isnan(f0)]
            var=float(np.std(12*np.log2(f0/np.median(f0)))) if len(f0)>10 else 0.0
            dur=len(yt)/sr; wps=len(norm(text))/max(dur,0.1)
            score=-3*e+0.25*min(var,4.0)-0.5*abs(wps-3.2)
            cand=dict(seed=seed,wer=round(e,2),pitchvar=round(var,2),wps=round(wps,2),score=round(score,3),hyp=hyp)
            if best is None or score>best['score']:
                best=cand; torchaudio.save('/content/vj2/_best.wav',torch.tensor(yt).unsqueeze(0),sr)
        subprocess.run(f'ffmpeg -v error -y -i /content/vj2/_best.wav -b:a 128k /content/vj2/{key}.mp3',shell=True)
        report[key]=dict(voice=v,text=text,**best)
        if n%10==0: note(f'voice {n}/{len(jobs)}')
    json.dump(report,open('/content/vj2/report.json','w'),indent=1)
    subprocess.run('cd /content/vj2 && rm -f ../vj2.zip && zip -q ../vj2.zip *.mp3 report.json',shell=True)
    r=requests.post('https://tmpfiles.org/api/v1/upload',files={'file':open('/content/vj2.zip','rb')})
    note('V2URL '+r.json()['data']['url'])
except Exception:
    note('V2ERR '+traceback.format_exc()[-1400:])
