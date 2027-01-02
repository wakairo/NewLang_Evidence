"""delete struct fields of src/ and include/ that nothing names (a field also named in tests/ stays when its header is public)"""
import sys,re,glob,collections as C; sys.path.insert(0,'/tmp/o'); import pe
files=sorted(glob.glob('src/*.[ch]')+glob.glob('include/newlang/*.h')); F={p:pe.F(p) for p in files}
used=C.Counter(t for f in F.values() for t in f.t if re.match(r'[a-zA-Z_]\w*$',t))
macro=' '.join(w for f in F.values() for w in f.w if '#' in w)
tests=set(re.findall(r'(?:->|\.)(\w+)',' '.join(open(p,errors='replace').read() for p in glob.glob('tests/**/*.[ch]',recursive=True)+glob.glob('tests/**/*.py',recursive=True))))
n=0; go='--go' in sys.argv
for p,f in F.items():
    t=f.t; i=0
    while i<len(t)-2:
        if t[i] in('struct','union') and '{' in t[i+1:i+3]:
            b=t.index('{',i); k=b+1
            while t[k]!='}':
                z=f.right(k,{';'})
                seg=t[k:z]
                if '{' in seg or '(' in seg and '*' not in seg: k=z+1; continue
                if '(' in seg:
                    j=seg.index('('); nm=seg[j+2] if seg[j+1]=='*' else None
                    if nm and used[nm]==1 and nm not in macro: print(p,nm); n+=1; f.cut(k,z+1); continue
                    k=z+1; continue
                ds=[]; a=k; 
                for q in range(k,z+1):
                    if t[q] in(',',';') and q>k or t[q]=='[' and t[q-1] not in(']',): ds.append(q-1)
                ds=[q for q in ds if re.match(r'[a-zA-Z_]\w*$',t[q])]
                names=[t[q] for q in ds if not('[' in t[k:q] and t[k:q].count('[')>t[k:q].count(']'))]
                dead=[x for x in names if used[x]==1 and not re.search(r'\b%s\b'%x,macro) and not(p.startswith('include') and x in tests)]
                if not dead: k=z+1; continue
                print(p,*dead); n+=len(dead)
                if len(dead)==len(names): f.cut(k,z+1); continue
                for x in dead:
                    q=t.index(x,k); e=q+1
                    while t[e]=='[': e=f.match(e)+1
                    s=q
                    while t[s-1]=='*': s-=1
                    if t[s-1]==',': f.cut(s-1,e)
                    else: f.cut(s,e+1)
                k=f.right(k,{';'})+1
            i=k
        i+=1
    if go and f.text()!=f.orig: open(p,'w').write(f.text())
print(n)
