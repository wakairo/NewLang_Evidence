"""editing.py R18 R19 R20 OUT: unfinished versions, as an AI has them on the way (#2615, cycle 21), cut by machine from the 120 published right originals.
R18, R19, R20: the originals of the independent R (Evidence 8465a196, 829ee63b, 52fa884), unpacked. Written: OUT/<kind>/<name>.nl and OUT/LIST.tsv
(kind, name, first and last line where the version is unfinished, sha256). The order in which a writer goes on:
  types   the types and the functions of C only, if there are any            nothing is wrong yet
  heads   every function has its head and an empty body
  cut     the text ends in the middle of a function (at 1/3 and at 2/3)       braces are open
  closed  the same, the braces are closed; what follows is not written
  callers the callers are written, the first half of the functions is not
  onecheck  one early exit `if (...) { return|break ...; } else { };` is forgotten, at most 3 versions of one original
  oneside   the first side of a condition with && or || is forgotten, at most 3
  some      the first half of the functions, all complete: what calls them is not written
  nochecks  the function with the most early exits has none of them
Whether onecheck, oneside and nochecks are wrong programs is not known here: some exits are not needed for safety. They are used for time, memory and the place of
the diagnosis, and for comparing two compilers."""
import sys,re,pathlib,hashlib
def tokens(t):
    for m in re.finditer(r'//[^\n]*|"(?:\\.|[^"\\])*"|[{}]|\bfn\b|\n|[^\s{}]',t): yield m
def items(t):
    # top-level parts: (kind, start, end, start of the body)
    O=[]; depth=0; st=0; body=None; par=0
    for m in tokens(t):
        w=m[0]
        if w[0]=='/' and len(w)>1 or w[0]=='"' or w=='\n': continue
        if w in'(<' and not depth: par+=w=='('
        elif w==')' and not depth: par-=1
        if w=='{':
            if not depth: body=m.start()
            depth+=1
        elif w=='}':
            depth-=1
            if not depth: O.append((st,m.end(),body)); st=m.end()
        elif w==';' and not depth and not par: O.append((st,m.end(),None)); st=m.end()
    return [('fn' if b is not None and re.search(r'(?m)^\s*(export\s*\(\s*c\s*\)\s*)?(unchecked\s+)?fn\b',re.sub(r'//[^\n]*','',t[s:b])) else 'type',s,e,b) for s,e,b in O]
def close(t):
    d=0
    for m in tokens(t): d+={'{':1,'}':-1}.get(m[0],0)
    return t+'\n'+'}\n'*d
EXIT=re.compile(r'(?m)^([ \t]*)if \([^\n{}]*\) \{\s*(?:[^\n{};]*;\s*)??(?:return|break)\b[^\n{}]*(?:\{[^\n{}]*\}[^\n{}]*)?;?\s*\} else \{(?:\s*unit)?\s*\};[ \t]*\n')
SIDE=re.compile(r'(?<=[(&|]) ?[^()&|{}\n]*(?:\([^()&|{}\n]*(?:\([^()&|{}\n]*\)[^()&|{}\n]*)*\)[^()&|{}\n]*)*(?:&&|\|\|) ?')
ln=lambda t,p:t.count('\n',0,p)+1
def versions(t):
    I=items(t); F=[i for i in I if i[0]=='fn']; T=''.join(t[s:e] for k,s,e,b in I if k!='fn')+'\n'
    if T.strip(): yield 'types','',T,1,ln(T,len(T))
    x=T; L=[]
    for k,s,e,b in F: L.append(ln(x,len(x))+t[s:b].count('\n')); x+=t[s:b]+'{ }'
    yield 'heads','',x+'\n',L[0] if L else 1,L[-1] if L else 1
    n=t.count('\n')
    for q in(1,2):
        want=len(t)*q//3; f=next((f for f in F if f[3]<want<f[2]),None) or min(F,key=lambda f:abs(f[3]-want)); s,e,b=f[1:]
        if not b<want<e: want=(b+e)//2
        p=t.rfind('\n',b,want)
        if p<=b: p=t.find('\n',b,e)
        if p<=0: continue
        x=t[:p+1]; a=ln(t,b); yield 'cut',f'-{q}',x,a,ln(x,len(x))
        # closed at the end of a statement: go back to a line that ends one
        while p>b and not re.search(r'[;{}]\s*$',t[b:p+1]): p=t.rfind('\n',b,p)
        if p>b: x=close(t[:p+1]); yield 'closed',f'-{q}',x,a,ln(x,len(x))
    h=F[:len(F)//2]
    if h:
        x=''.join(t[s:e] for k,s,e,b in I if (k,s,e,b) not in h)+'\n'; yield 'callers','',x,1,ln(x,len(x))
    h=F[(len(F)+1)//2:]
    if h: x=''.join(t[s:e] for k,s,e,b in I if (k,s,e,b) not in h)+'\n'; yield 'some','',x,1,ln(x,len(x))
    A=[(m,f) for f in F for m in SIDE.finditer(t,f[3],f[2]) if m[0].count('(')==m[0].count(')')]
    for m,f in ([A[len(A)*j//3] for j in range(3)] if len(A)>3 else A):
        yield 'oneside',f'-{ln(t,m.start())}-{m.start()-t.rfind(chr(10),0,m.start())}',t[:m.start()]+t[m.end():],ln(t,f[3]),ln(t,f[2])
    G=[(m,f) for f in F for m in EXIT.finditer(t,f[3],f[2])]
    for m,f in ([G[len(G)*j//3] for j in range(3)] if len(G)>3 else G):
        x=t[:m.start()]+t[m.end():]; yield 'onecheck',f'-{ln(t,m.start())}',x,ln(t,f[3]),ln(t,f[2])-1
    if G:
        f=max(F,key=lambda f:sum(g is f for _,g in G)); x=t[:f[3]]+EXIT.sub('',t[f[3]:f[2]]); yield 'nochecks',f'-{ln(t,f[3])}',x+t[f[2]:],ln(t,f[3]),ln(x,len(x))
def originals(r18,r19,r20):
    for g,d in(('r18',pathlib.Path(r18)/'good'),('r19',pathlib.Path(r19)/'pos'),('r20',pathlib.Path(r20)/'good')):
        for p in sorted(d.iterdir()):
            if p.suffix in('.nl','.pank'): yield f'{g}-{p.stem.split("_")[0]}',p.read_text()
def main():
    out=pathlib.Path(sys.argv[4]); R=[]
    for n,t in originals(*sys.argv[1:4]):
        for k,s,x,a,b in versions(t):
            (out/k).mkdir(parents=True,exist_ok=True); (out/k/f'{n}{s}.nl').write_text(x); R.append((k,n+s,a,b,hashlib.sha256(x.encode()).hexdigest()))
    (out/'LIST.tsv').write_text(''.join('\t'.join(map(str,r))+'\n' for r in R)); import collections; print(len(R),dict(collections.Counter(r[0] for r in R)))
if __name__=='__main__': main()
