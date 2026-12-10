# Animate Mike shots with LTX-Video image-to-video on a free T4. Posts each clip URL to ntfy.
import sys, time, os, json, requests, torch, traceback
sys.path.insert(0, '/content/ltxlib')
T = 'whatstories4u-cb-91x7'
def note(m): requests.post('https://ntfy.sh/' + T, data=m.encode())
STY = ', Pixar style 3D animated movie scene, warm cinematic lighting, smooth natural motion, stable faces, high quality'
P = {
 'c12': 'A young man in a grey hoodie sits in the driver seat of an orange supercar at night, he lifts his wrist and looks at his shiny gold watch, then smirks, city lights reflect on the windows, camera slowly pushes in',
 'c01': 'A young couple sits on a grey couch in a cozy apartment at night, the woman scrolls her phone and glances at the man, the man watches TV and shifts slightly, candles flicker, camera slowly pushes in',
 'c03': 'A young man in a grey hoodie sits on a couch at night, he gives a small calm nod and a slight half smile, his eyes blink, camera slowly zooms in',
 'c04': 'A young man in a grey hoodie walks forward into a fancy restaurant at night with his hands in his pockets, warm hanging lights, people dining in the background, camera tracks backward',
 'c05': 'A woman in a red dress and a blond man laugh together at a candlelit restaurant table, they clink wine glasses, candle flames flicker, camera slowly orbits',
 'c06': 'A woman in a red dress at a candlelit restaurant table freezes in shock, her eyes widen and her mouth drops open, her curly hair moves slightly, camera pushes in on her face',
 'c07': 'A smug blond man in an open silk shirt leans back at a restaurant table and waves his hand in the air to call the waiter, he grins confidently, candles flicker',
 'c08': 'A young man in a grey hoodie sits down at a restaurant table across from a couple, he smirks calmly while the couple looks awkward and uncomfortable, camera slowly pushes in',
 'c09': 'An older waiter in a black vest holds out a card machine flashing red, a blond man looks embarrassed and puts his hand on his head in disbelief, restaurant at night',
 'c10': 'A young man in a grey hoodie calmly hands a black credit card to a waiter and smirks, close-up, candles flicker in the restaurant',
 'c11': 'Outside a restaurant at night, a woman in a red dress and a blond man stare in shock with their mouths open as the doors of an orange supercar slowly rise up, the car lights glow, camera slowly pulls back',
 'c08b': '',
}
NEG = 'worst quality, inconsistent motion, blurry, jittery, distorted, deformed face, warped face, extra limbs, extra fingers, morphing, text, watermark'
ORDER = ['c12', 'c01', 'c03', 'c04', 'c05', 'c06', 'c07', 'c08', 'c09', 'c10', 'c11']
NF = int(os.environ.get('NF', '73')); ST = int(os.environ.get('ST', '30'))
try:
    from diffusers import LTXImageToVideoPipeline
    from diffusers.utils import export_to_video, load_image
    from transformers import T5EncoderModel, T5TokenizerFast as T5Tokenizer
    import numpy as np
    REPO = 'Lightricks/LTX-Video'; t0 = time.time()
    te = T5EncoderModel.from_pretrained(REPO, subfolder='text_encoder', torch_dtype=torch.float16, device_map='cuda')
    tok = T5Tokenizer.from_pretrained(REPO, subfolder='tokenizer')
    pipe = LTXImageToVideoPipeline.from_pretrained(REPO, text_encoder=te, tokenizer=tok, transformer=None, vae=None, torch_dtype=torch.float16)
    EMB = {}
    with torch.no_grad():
        for k in ORDER:
            EMB[k] = [x.to('cpu') for x in pipe.encode_prompt(P[k] + STY, NEG, do_classifier_free_guidance=True, max_sequence_length=128, device='cuda')]
    del pipe, te; torch.cuda.empty_cache(); note(f'LTX encoded all {time.time()-t0:.0f}s')
    DT = torch.float16
    pipe = LTXImageToVideoPipeline.from_pretrained(REPO, text_encoder=None, tokenizer=None, torch_dtype=DT).to('cuda')
    pipe.vae.enable_tiling()
    os.makedirs('/content/clips', exist_ok=True)
    for n, k in enumerate(ORDER):
        out_path = f'/content/clips/{k}.mp4'
        if os.path.exists(out_path): continue
        open(f'/content/{k}.jpg', 'wb').write(requests.get(f'https://raw.githubusercontent.com/Owen-crypto-crtl/-What-Videos/main/assets/mike4/{k}.jpg').content)
        img = load_image(f'/content/{k}.jpg').resize((512, 768))
        pe, pm, ne, nm = EMB[k]
        for attempt in range(2):
            t1 = time.time()
            fr = pipe(image=img, prompt_embeds=pe.to('cuda', DT), prompt_attention_mask=pm.to('cuda'), negative_prompt_embeds=ne.to('cuda', DT),
                      negative_prompt_attention_mask=nm.to('cuda'), width=512, height=768, num_frames=NF, num_inference_steps=ST,
                      guidance_scale=3.0, decode_timestep=0.05, decode_noise_scale=0.025,
                      generator=torch.Generator('cuda').manual_seed(7 + attempt)).frames[0]
            a = np.array(fr[len(fr) // 2]).astype(float)
            if a.std() > 8: break
            note(f'LTX {k} looked blank (std {a.std():.1f}), switching to bf16')
            DT = torch.bfloat16; pipe.to(dtype=DT)
        export_to_video(fr, out_path, fps=24)
        r = requests.post('https://tmpfiles.org/api/v1/upload', files={'file': open(out_path, 'rb')})
        note(f'CLIP {k} {time.time()-t1:.0f}s std {a.std():.0f} ' + r.json()['data']['url'])
    note('LTX ALL DONE')
except Exception:
    note('LTXERR ' + traceback.format_exc()[-1400:])
