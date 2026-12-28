import json,glob,re
R=[]
def fns(src,tag):
    L=src.split('\n'); i=0
    while i<len(L):
        if re.match(r'\s*(export\(c\)\s*)?fn ',L[i]):
            d=0;j=i;seen=False
            while j<len(L):
                d+=L[j].count('{')-L[j].count('}'); seen|='{' in L[j]
                if seen and d<=0: break
                j+=1
            R.append((j-i+1,tag,L[i][:70])); i=j
        i+=1
for f in glob.glob('/home/user/w/p2567/pub/*.jsonl'):
    for n,l in enumerate(open(f)):
        d=json.loads(l)
        if 'source' in d: fns(d['source'],(f.split('/')[-1],n))
for f in glob.glob('/tmp/p20/s/**/*.nl',recursive=True)+glob.glob('/home/user/w/p2567/scale/*.nl')+glob.glob('/tmp/p18/pl/archive/**/*.nl',recursive=True): fns(open(f,errors='replace').read(),f)
R.sort(key=lambda r:-r[0]); print(len(R))
seen=set()
for r in R:
    if r[2] in seen: continue
    seen.add(r[2]); print(r)
    if len(seen)>14: break
