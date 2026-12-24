"""Rewrite every whole-value pattern and compare with the short form.

meta.py BASE NEW FILES...   explicit: { a } -> { a: a };  renamed: { a } -> { a: zz_a }, uses follow.
"""
import re, subprocess, sys, tempfile, os, collections
from concurrent.futures import ThreadPoolExecutor
TOK=re.compile(rb'//[^\n]*|/\*.*?\*/|[A-Za-z_][A-Za-z_0-9]*|::|\s+|.',re.S)
ID=re.compile(rb'[A-Za-z_]')
def toks(b): return TOK.findall(b)
def solid(t,i,d):
    i+=d
    while 0<=i<len(t) and (t[i].isspace() or t[i][:2] in(b'//',b'/*')): i+=d
    return i
def patterns(t):
    for i,x in enumerate(t):
        if x!=b'let': continue
        j=solid(t,i,1); 
        if j>=len(t) or not ID.match(t[j]): continue
        j=solid(t,j,1)
        if j<len(t) and t[j]==b'<':
            while j<len(t) and t[j]!=b'>': j+=1
            j=solid(t,j,1)
        if j>=len(t) or t[j]!=b'{': continue
        labels=[]; k=solid(t,j,1); ok=True
        while k<len(t) and t[k]!=b'}':
            if not ID.match(t[k]): ok=False;break
            labels.append(k); k=solid(t,k,1)
            if k<len(t) and t[k]==b',': k=solid(t,k,1)
        if ok and labels and k<len(t): yield labels,k
def rewrite(b,mode):
    t=toks(b); out=list(t); ps=list(patterns(t)); 
    if not ps: return None
    lab={i for l,_ in ps for i in l}
    if mode=='same':
        for i in lab: out[i]=t[i]+b': '+t[i]
        return b''.join(out)
    hit=set()
    for l,end in ps:
        names={t[i] for i in l}; depth=0
        # the initializer still sees outer names
        k=end+1
        d2=0
        while k<len(t) and not(t[k]==b';' and d2==0):
            d2+=(t[k] in b'{([')-(t[k] in b'})]') if len(t[k])==1 else 0; k+=1
        while k<len(t):
            if t[k]==b'{': depth+=1
            elif t[k]==b'}':
                depth-=1
                if depth<0: break
            elif t[k] in names and k not in lab:
                p=solid(t,k,-1); n=solid(t,k,1)
                if t[p] not in(b'@',b'::') and not(n<len(t) and t[n] in(b':',b'::')): hit.add(k)
            k+=1
    for i in lab: out[i]=t[i]+b': zz_'+t[i]
    for i in hit: out[i]=b'zz_'+t[i]
    return b''.join(out)
def res(exe,b):
    r=subprocess.run([exe,'/dev/stdin'],input=b,capture_output=True,timeout=300)
    m=re.search(rb'\[([A-Z0-9-]+)\]',r.stderr)
    c=re.sub(rb'zz_',b'',r.stdout)
    return r.returncode,m and m[1].decode(),c
def one(p):
    b=open(p,'rb').read(); s=rewrite(b,'same')
    if s is None: return None
    a=res(base,b); return p,a,res(new,s),res(new,rewrite(b,'ren'))
if __name__=='__main__':
    base,new,*fs=sys.argv[1:]
    if fs==['-']: fs=sys.stdin.read().split()
    c=collections.Counter()
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(one,fs):
            if r is None: c['none']+=1; continue
            p,a,s,n=r; c['base',a[0]]+=1
            for k,x in(('same',s),('ren',n)):
                v='equal' if x==a else 'C-only' if x[:2]==a[:2] else 'DIFF'; c[k,v]+=1
                if v!='equal': print(k,v,p,a[:2],x[:2])
    print(dict(c))
