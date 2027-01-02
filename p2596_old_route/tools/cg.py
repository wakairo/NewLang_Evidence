"""Top-level items of C files in clang-format layout, and what each refers to."""
import re,sys,glob,os
ID=re.compile(r'[A-Za-z_]\w*')
TK=re.compile(r"""/\*.*?\*/|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])+'""",re.S)
def strip(t):
    return TK.sub(lambda m: re.sub(r'[^\n]',' ',m[0]) if m[0][0]=='/' else m[0][0]+' '*(len(m[0])-2)+m[0][0],t)
def items(text):
    """[(start,end,kind,names)], the comment before an item belongs to it"""
    L=text.split('\n'); S=strip(text).split('\n'); out=[]; i=0; com=None; n=len(L)
    off=[0]
    for l in L: off.append(off[-1]+len(l)+1)
    while i<n:
        raw,s=L[i],S[i]
        if not s.strip():
            if raw.strip():
                if com is None: com=i
            elif com is not None: com=None   # a blank line ends the tie
            i+=1; continue
        st=com if com is not None else i; com=None
        if s.startswith('#'):
            j=i
            while L[j].endswith('\\'): j+=1
            m=re.match(r'#\s*define\s+(\w+)',s)
            out.append((st,j+1,'macro' if m else 'pp',[m[1]] if m else [])); i=j+1; continue
        j=i; d=0; p=0; body=False; buf=''
        while True:
            for c in S[j]:
                if c=='{': d+=1
                elif c=='}': d-=1
                elif c=='(' : p+=1
                elif c==')' : p-=1
            buf+=S[j]+'\n'
            t=S[j].rstrip()
            if d==0 and p==0 and (t.endswith(';') or t=='}'): break
            j+=1
            if j>=n: break
        t=buf.strip()
        if t.endswith('}') and not t.startswith(('typedef','enum','struct')) or (t.endswith('}') and re.search(r'\)\s*\{',t)):
            head=t[:t.index('{')]; m=re.search(r'(\w+)\s*\(',re.sub(r'__attribute__\s*\(\(.*?\)\)','',head)); out.append((st,j+1,'func',[m[1]]))
        else:
            head=re.sub(r'\{.*\}','{}',t,flags=re.S)
            m=re.search(r'(\w+)\s*\(',head)
            if t.startswith('typedef'):
                nm=ID.findall(re.sub(r'\[.*?\]','',head))[-1:]
                tag=re.match(r'typedef\s+(?:struct|enum|union)\s+(\w+)',t)
                if '(*' in head: nm=re.findall(r'\(\*(\w+)\)',head)[:1]
                out.append((st,j+1,'type',nm+([tag[1]] if tag else [])))
            elif t.startswith('enum') : 
                out.append((st,j+1,'enum',[x for x in re.findall(r'(?:^|[{,])\s*([A-Z]\w*)',t[t.index('{'):])] if '{' in t else ID.findall(t)[1:2]))
            elif re.match(r'(struct|union)\s+\w+\s*(\{|;)',t): out.append((st,j+1,'type',[re.match(r'\w+\s+(\w+)',t)[1]]))
            elif m and '=' not in head[:m.start()]: out.append((st,j+1,'proto',[m[1]]))
            else:
                v=re.split(r'[=;]',head)[0]; v=re.sub(r'\[.*?\]','',v); out.append((st,j+1,'var',ID.findall(v)[-1:]))
        i=j+1
    return L,S,out
def load(files): return {f:items(open(f).read()) for f in files}
REF=re.compile(r'(?<![.\w])(?<!->)[A-Za-z_]\w*')
def refs(D,x,cands):
    """the candidates (name -> items) that item x refers to, without members and locals"""
    f,k=x; L,S,it=D[f]; a,b,kind,names=it[k]
    return {w for w in REF.findall('\n'.join(S[a:b]))}
def ok(D,x,y):
    return not(D[x[0]][2][x[1]][2] in('type','proto') and D[y[0]][2][y[1]][2] in('func','proto','var') )
def units(files):
    inc={f:[os.path.basename(x) for x in re.findall(r'^#include "([^"]+)"',open(f).read(),re.M)] for f in files}
    base={os.path.basename(f):f for f in files}
    def clo(f):
        s=set(); w=[f]
        while w:
            x=w.pop()
            if x in s: continue
            s.add(x); w+=[base[i] for i in inc[x] if i in base]
        return s
    return [clo(f) for f in files if f.endswith('.c')]
def reach(D,roots):
    U=units(D); vis={f:set().union(*[u for u in U if f in u]) if any(f in u for u in U) else {f} for f in D}
    defs={}; ext={}
    for f,(L,S,it) in D.items():
        for k,(a,b,kind,names) in enumerate(it):
            for n in names:
                defs.setdefault(n,[]).append((f,k))
                t='\n'.join(S[a:b]).lstrip()
                if kind in('func','var','proto') and not t.startswith('static') and not f.endswith('_x'): ext.setdefault(n,[]).append((f,k))
    seen=set(); work=[x for r in roots for x in (defs.get(r,[]) if isinstance(r,str) else [r])]
    while work:
        x=work.pop()
        if x in seen: continue
        seen.add(x); f,k=x; L,S,it=D[f]; a,b,kind,names=it[k]
        for w in refs(D,x,defs):
            local=[y for y in defs.get(w,[]) if y[0] in vis[f] and ok(D,x,y)]
            work+=[y for y in local if y not in seen]
            if any('static' not in '\n'.join(D[g][1][D[g][2][q][0]:D[g][2][q][1]]).lstrip()[:7] for g,q in local): work+=ext.get(w,[])
    return seen,defs
def delete(D,f,ks):
    L,S,it=D[f]; kill=set()
    for k in ks:
        a,b=it[k][:2]; kill.update(range(a,b))
        if b<len(L) and not L[b].strip(): kill.add(b)
    open(f,'w').write('\n'.join(l for i,l in enumerate(L) if i not in kill))
