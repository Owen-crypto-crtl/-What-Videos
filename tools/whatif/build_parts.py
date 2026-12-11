# Split Owen's script into spoken parts (between Patricks) with his timing (from Whisper on his original vocals)
import json, re, difflib, sys
sys.argv=['x']; 
src=open('compose_patrick_v2.py').read()
UNITS=eval(src[src.index('UNITS = ')+8:src.index("NUM = {")])
NUM={'one':'1','two':'2','nine':'9','won':'1'}
def norm(w):
    w=w.lower().replace("’","'"); w=re.sub(r"[^a-z0-9']","",w); w=re.sub(r"'s$","",w); return NUM.get(w,w)
words=json.load(open('/home/claude/ovc/words.json'))
wt=[(norm(w['w']),w['s'],w['e'] if w['e'] is not None else w['s']+0.3) for w in words]; wt=[x for x in wt if x[0]]
toks=[]; meta=[]
for k,txt in UNITS:
    for x in re.findall(r"[\w$'’]+[!?.,]?", txt):
        n=norm(x)
        if n: toks.append(n); meta.append((k,x))
sm=difflib.SequenceMatcher(a=toks,b=[x[0] for x in wt],autojunk=False); s2w={}
for a,b,n in sm.get_matching_blocks():
    for i in range(n): s2w[a+i]=b+i
def tstart(i):
    if i in s2w: return wt[s2w[i]][1]
    p=max([j for j in s2w if j<i],default=None); return wt[s2w[p]][2] if p is not None else 0.0
def tend(i):
    if i in s2w: return wt[s2w[i]][2]
    n=min([j for j in s2w if j>i],default=None); return wt[s2w[n]][1] if n is not None else wt[-1][2]
parts=[]; cur=[]
def flush():
    if cur:
        i0,i1=cur[0],cur[-1]; text=' '.join(meta[i][1] for i in cur)
        parts.append(dict(unit=meta[i0][0], text=text, s=round(tstart(i0),3), e=round(tend(i1),3)))
for i,t in enumerate(toks):
    if t in ('patrick',) or (i>0 and meta[i][0]!=meta[i-1][0]):
        flush(); cur=[]
    if t!='patrick': cur.append(i)
flush()
def say(t):
    t=t.replace('$1','one dollar').replace(" 2 "," two ").replace(" 9 "," nine ")
    t=re.sub(r"^'s ","",t); t=t.replace("'s cave","cave")
    t=t.strip(' ,'); 
    if t and t[-1] not in '.!?': t+='.'
    return t[0].upper()+t[1:]
for i,p in enumerate(parts): p['say']=say(p['text']); p['key']=f"F{i:02d}"
json.dump(parts,open('parts_fable.json','w'),indent=0)
for p in parts: print(p['key'],p['unit'],p['s'],p['e'],round(p['e']-p['s'],2),'|',p['say'])
