# Colab: transcribe a voice track with word timestamps (to find garbled bits)
import requests, json, traceback, librosa
T='https://ntfy.sh/whatstories4u-cb-91x7'
try:
    open('/content/vc.flac','wb').write(requests.get('https://raw.githubusercontent.com/Owen-crypto-crtl/-What-Videos/main/assets/owen/voice_clean.flac').content)
    from transformers import pipeline
    asr=pipeline('automatic-speech-recognition', model='openai/whisper-small.en', device=-1, return_timestamps='word', chunk_length_s=30)
    y,_=librosa.load('/content/vc.flac', sr=16000)
    res=asr({'raw':y,'sampling_rate':16000})
    w=[[c['text'].strip(), round(c['timestamp'][0],2)] for c in res['chunks']]
    s=json.dumps(w)
    r=requests.post('https://tmpfiles.org/api/v1/upload', files={'file':('asr.json', s.encode())})
    requests.post(T, data=('ASRURL '+r.json()['data']['url']).encode())
except Exception:
    requests.post(T, data=('ASRERR '+traceback.format_exc()[-800:]).encode())
