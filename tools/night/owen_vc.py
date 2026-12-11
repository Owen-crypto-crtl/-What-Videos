# Colab: split Owen's read (voice vs layered music), word timings, convert his voice to the Fable voice (keeps his timing)
import os, sys, json, subprocess, requests, traceback
T='whatstories4u-cb-91x7'
def note(m):
    try: requests.post('https://ntfy.sh/'+T, data=m.encode(), timeout=10)
    except Exception: pass
G='https://raw.githubusercontent.com/Owen-crypto-crtl/-What-Videos/main/'
O='/content/ovc'; os.makedirs(O, exist_ok=True)
try:
    open(f'{O}/read.flac','wb').write(requests.get(G+'assets/owen/patrick_read.flac').content)
    open(f'{O}/fable.wav','wb').write(requests.get(G+'assets/voices/ref_fable.wav').content)
    subprocess.run(f'ffmpeg -v error -y -i {O}/read.flac -ar 44100 -ac 2 {O}/read.wav', shell=True)
    note('OVC start')
    subprocess.run(f'python -m demucs --two-stems=vocals -n htdemucs -o {O}/sep {O}/read.wav', shell=True, check=True)
    V=f'{O}/sep/htdemucs/read/vocals.wav'; M=f'{O}/sep/htdemucs/read/no_vocals.wav'
    note('OVC separated')
    import torch, numpy as np, librosa, soundfile as sf
    from transformers import pipeline
    asr=pipeline('automatic-speech-recognition', model='openai/whisper-small.en', device=-1, return_timestamps='word', chunk_length_s=30)
    y16,_=librosa.load(V, sr=16000)
    res=asr({'raw':y16,'sampling_rate':16000})
    words=[dict(w=c['text'].strip(), s=c['timestamp'][0], e=c['timestamp'][1]) for c in res['chunks']]
    json.dump(words, open(f'{O}/words.json','w'), indent=0)
    note(f'OVC words {len(words)}')
    from chatterbox.vc import ChatterboxVC
    vc=ChatterboxVC.from_pretrained('cpu')
    yv,sr=librosa.load(V, sr=None, mono=True)
    # convert in ~20 s chunks split at quiet points
    hop=int(sr*20); out=[]; i=0
    rms=librosa.feature.rms(y=yv, frame_length=2048, hop_length=512)[0]
    while i < len(yv):
        j=min(len(yv), i+hop)
        if j < len(yv):
            a=(j-int(sr*3))//512; b=j//512; k=a+int(np.argmin(rms[a:b])); j=k*512
        sf.write(f'{O}/_c.wav', yv[i:j], sr)
        w=vc.generate(audio=f'{O}/_c.wav', target_voice_path=f'{O}/fable.wav')
        out.append(w.squeeze().cpu().numpy()); i=j
        note(f'OVC vc {round(i/len(yv)*100)}%')
    sf.write(f'{O}/voice_fable.wav', np.concatenate(out), vc.sr)
    subprocess.run(f'cd {O} && ffmpeg -v error -y -i {V} -c:a flac vocals.flac && ffmpeg -v error -y -i {M} -c:a flac music.flac && ffmpeg -v error -y -i voice_fable.wav -c:a flac voice_fable.flac && rm -f ../ovc.zip && zip -q ../ovc.zip vocals.flac music.flac voice_fable.flac words.json', shell=True)
    r=requests.post('https://tmpfiles.org/api/v1/upload', files={'file':open('/content/ovc.zip','rb')})
    note('OVCURL '+r.json()['data']['url'])
except Exception:
    note('OVCERR '+traceback.format_exc()[-1200:])
