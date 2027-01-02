"""unroll.py NEW: the wrong programs and the facts of heaploop.py with the loop written out by hand (five turns, then the end). No HeapArray is carried by a loop then, so main 755ffe8b can judge them:
each wrong one must be refused, for its own reason and not for a slip of the writer, and each fact must be accepted and run."""
import sys,re,os,subprocess,tempfile,collections
import heaploop as H
def cut(s,i,o='(',c=')'):
    d=0
    for j in range(i,len(s)):
        d+=(s[j]==o)-(s[j]==c)
        if d==0: return j
def split(t):
    out=['']; d=0
    for ch in t:
        d+=ch in'([{'; d-=ch in')]}'
        if ch==',' and d==0: out.append('')
        else: out[-1]+=ch
    return [x.strip() for x in out]
def flat(s,turns=5):
    a=s.index('let z = loop ('); j=a+len('let z = loop '); k=cut(s,j); ps=[re.split(r' = ',p,maxsplit=1) for p in split(s[j+1:k])]; b0=s.index('{',k); b1=cut(s,b0,'{','}'); body=s[b0+1:b1]; tail=s[b1+2:s.rindex('}')].strip()
    names=[p for p,_ in ps][1:]; LOC=names+['g','v','v2','room','x','w','r','s','old','u','b','q','y','t','c','d','e','p']
    def ren(t,n): return re.sub(r'(?<![\w@.])('+'|'.join(LOC)+r')(?![\w(]|:)',lambda m:f'{m[1]}_{n}',re.sub(r'\bi\b',f'usize({n})',t))
    c=[0]
    def done(x): c[0]+=1; n=900+c[0]; return f'let z{n} = {x}; return '+'{ '+re.sub(r'\bz\b',f'z{n}',re.sub(r'\b(v|y|q|s)\b',lambda m:f'{m[1]}{n}',tail))+' };'
    def go(n,at):
        t=ren(body,at); out=''; p=0
        for m in re.finditer(r'\b(continue\(|break )',t):
            if m.start()<p: continue
            out+=t[p:m.start()]
            if m[1]=='break ': e=t.index(';',m.start()); out+=done(t[m.end():e]); p=e+1
            else:
                e=cut(t,m.end()-1); X=split(t[m.end():e])[1:]; p=e+2
                if n==0: out+=''.join(f'let {q}_e{c[0]} = {x}; ' for q,x in zip(names,X)); k2=f'e{c[0]}'; out+=stop(k2)
                else: c[0]+=1; k2=f'{at+1}{"k"*c[0] if 0 else ""}'; out+=''.join(f'let {q}_{at+1} = {x}; ' for q,x in zip(names,X))+go(n-1,at+1)
        return out+t[p:]
    def stop(k2): pre,br=re.search(r'if \(i >= n\) \{ (.*?)break (.*?);',body).groups(); R=lambda t:re.sub(r'(?<![\w@.])('+'|'.join(LOC)+r')(?![\w(]|:)',lambda m:f'{m[1]}_{k2}',t); return R(pre)+done(R(br))
    return s[:a]+''.join(f'let {q}_0 = {x}; ' for q,(_,x) in zip(names,ps[1:]))+go(turns-1,0)+'\n}\n'
if __name__=='__main__':
    N=os.path.abspath(sys.argv[1])
    for (kind,*n),s in H.every():
        if kind=='right' or 'let z = loop (' not in s: continue   # work(..) is a loop in a function: read by eye
        f=flat(s)
        with tempfile.TemporaryDirectory() as D:
            open(D+'/a.nl','w').write(f); p=subprocess.run([N,'--check','a.nl'],cwd=D,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]: ?(.*)',p.stderr); l=re.search(r'a\.nl:(\d+):(\d+)',p.stderr)
            near=f.split('\n')[int(l[1])-1][max(0,int(l[2])-20):int(l[2])+40] if l else ''
            print(kind,n[-1],'|',p.returncode,m[1] if m else '',m[2][:70] if m else '','|',near)
            if '--keep' in sys.argv: os.makedirs(sys.argv[-1],exist_ok=True); open(sys.argv[-1]+'/'+n[-1]+'.nl','w').write(f)
