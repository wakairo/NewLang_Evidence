"""Unused typedefs, macros, and then headers without any content. --go writes."""
import re,sys,glob,os
go='--go' in sys.argv
def files(): return glob.glob('src/*.[ch]')+glob.glob('include/newlang/*.h')
def load(): return {f:open(f).read() for f in files()}
def strip(t):
    t=re.sub(r'/\*.*?\*/',lambda m:' '*len(m[0]),t,flags=re.S)
    return re.sub(r'//.*','',t)
ch=True
while ch:
    ch=False; T=load(); S={f:strip(t) for f,t in T.items()}
    allw={}
    for f,s in S.items():
        for w in re.findall(r'\b\w+\b',s): allw[w]=allw.get(w,0)+1
    for f in sorted(T):
        s=S[f]; t=T[f]; cuts=[]
        # typedef struct/enum
        for m in re.finditer(r'^(typedef )?(struct|enum|union)\b[^;{}()]*\{',s,re.M):
            i=m.end();d=1
            while d: 
                d+= {'{':1,'}':-1}.get(s[i],0); i+=1
            e=s.index(';',i); name=s[i:e].strip()
            body=s[m.start():e]
            if m[1]:
                tag=re.match(r'typedef (?:struct|enum|union)\s*(\w*)',m[0])[1]
                names=[name,tag] if tag else [name]
            else:
                tag=re.match(r'(?:struct|enum|union)\s*(\w*)',m[0])[1]; names=[tag] if tag else []
                if name: continue
            if m[2]=='enum': names+=re.findall(r'\b([A-Z]\w+)\s*(?:=[^,]*)?(?:,|\})',s[m.end():i])
            if not names: continue
            if all(allw.get(n,0)<=len(re.findall(r'\b%s\b'%n,body+' '+name if False else s[m.start():e+1])) for n in names if n):
                a=m.start()
                # leading comment
                c=re.search(r'(?:^[ \t]*/\*(?:(?!\*/).)*\*/\s*\n)$',t[:a],re.S|re.M)
                if c and t[:a].endswith('*/\n'): a=t.rindex('/*',0,a)
                cuts.append((a,e+1,names[0]))
        for m in re.finditer(r'^#define (\w+)(?:\\\n|.)*\n',s,re.M):
            n=m[1]
            if allw.get(n,0)<=len(re.findall(r'\b%s\b'%n,m[0])) and not n.endswith('_H') and n!='NEWLANG_SOURCE_IDENTITY':
                cuts.append((m.start(),m.end(),n))
        if cuts:
            print(f,[c[2] for c in cuts])
            if go:
                for a,e,_ in sorted(cuts,reverse=True): t=t[:a]+t[e:]
                open(f,'w').write(t); ch=True
    if not go: break
T=load()
for f in sorted(T):
    if not f.endswith('.h'): continue
    s=strip(T[f]); body=re.sub(r'^#(ifndef|define \w+_H$|endif|include).*$','',s,flags=re.M)
    if not body.strip(' \n'):
        b=f.replace('include/','').replace('src/','')
        inc=re.findall(r'^#include .*$',T[f],re.M)
        print('EMPTY',f,inc)
        if go:
            os.remove(f)
            for g,t in load().items():
                n=t.replace('#include "%s"\n'%b,'\n'.join(inc)+('\n' if inc else ''))
                # drop duplicate includes
                seen=set();o=[]
                for l in n.split('\n'):
                    if l.startswith('#include'):
                        if l in seen: continue
                        seen.add(l)
                    o.append(l)
                n='\n'.join(o)
                if n!=t: open(g,'w').write(n)
