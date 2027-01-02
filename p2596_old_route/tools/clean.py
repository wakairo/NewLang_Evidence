"""repeat: fold constants, feed functions that are constant, drop unused locals/params/functions reported by gcc; then clang-format"""
import sys,re,subprocess,glob,os,shutil; sys.path.insert(0,'/tmp/o'); import pe
def sh(c): return subprocess.run(c,shell=True,capture_output=True,text=True,executable='/bin/bash')
def consts():
    out=[]
    for p in glob.glob('src/*.[ch]'):
        f=pe.F(p); t=f.t
        for i in range(len(t)-5):
            if t[i+1]=='{' and t[i]==')' and t[i+2]=='return' and t[i+4]==';' and t[i+5]=='}' and (t[i+3] in('false','true','0','NULL') or re.match('NL_[A-Z]',t[i+3])):
                if '#' in ''.join(f.w[i+1:i+6]): continue
                n=t[f.rmatch(i)-1]
                if n in('if','for','while','switch') or not re.match(r'[A-Za-z_]\w*$',n): continue
                out.append((n,{'false':'F','true':'T','0':'0','NULL':'N'}.get(t[i+3],t[i+3])))
    return out
def warns():
    r=sh(". /tmp/p/env.sh; ninja -k0 -C /tmp/b/n newlangc"); o=(r.stdout+r.stderr)
    return o
def line_index(f,line):
    n=1
    for i,(w,t) in enumerate(zip(f.w,f.t)):
        n+=w.count('\n')
        if n>=line: return i
        n+=t.count('\n')
def onewarn(o):
    done=0; params=[]; W=re.findall(r'(src/\w+\.[ch]):(\d+):(\d+): (?:warning|error): (.*?) \[-W(?:error=)?([\w-]+)',o)
    by={}
    for p,l,c,msg,k in dict.fromkeys(W): by.setdefault(p,[]).append((int(l),int(c),msg,k))
    for p,ws in by.items():
        f=pe.F(p)
        for l,c,msg,k in sorted(set(ws),reverse=True):
            m=re.search(r"[‘'](\w+)[’']",msg); nm=m and m[1]
            if k in('unused-variable','unused-but-set-variable'):
                i=line_index(f,l)
                while f.t[i]!=nm: i+=1
                st=f.left(i-1,{';','{','}',':'}) if f.t[i-1] not in(';','{','}') else i-1
                if f.t[st]=='{' and f.t[st-1] in('=','('): print('?? ',p,l,msg);continue
                # declarator bounds
                e=f.right(i,{',',';'}); k0=i
                while f.t[k0-1]=='*': k0-=1
                arr=f.t[i+1]=='['
                init=' '.join(f.t[i+1:e]); calls=set(re.findall(r'(\w+) \(',init))-{'sizeof'}
                bad=[x for x in calls if re.match(r'(host|fail|expression|new_|issue|check_|walk|source_|complete|register|reissue|block|nl_sem_(?!ref)|malloc|calloc|prove)',x)]
                if k=='unused-but-set-variable':
                    en=f.block_end(i); 
                    q=e+1
                    while q<en:
                        if f.t[q]==nm and f.t[q-1] not in('.','->'):
                            a=f.prim(q); z=f.stmt(q if f.t[q-1] in('++','--') else q)
                            if f.t[q-1] in('++','--'): a=q-1
                            rhs=' '.join(f.t[q:z]); cs=re.findall(r'(\w+) \(',rhs)
                            if f.t[a-1] in(';','{','}',')',':','else') and not [x for x in cs if re.match(r'(host|fail|expression|new_|issue|check_|walk|source_|complete|register)',x)]:
                                f.drop(a,z); en=f.block_end(i); q=a-3; 
                            else: print('?? set',p,l,nm,rhs[:80]); bad=['x']; break
                        q+=1
                if bad: print('?? ',p,l,nm,init[:100]); continue
                if f.t[e]==',' and f.t[st+1:k0] and not (',' in f.t[st+1:k0]): f.cut(k0,e+1)
                elif ',' == f.t[k0-1]: f.cut(k0-1,e)
                else:
                    if f.t[e]==',' : f.cut(k0,e+1)
                    else: f.cut(st+1,e+1)
                done+=1
            elif k=='unused-parameter':
                i=line_index(f,l)
                while f.t[i]!=nm: i+=1
                a=f.left(i,{'(','{'} ) 
                # the function's open paren
                a=i;d=0
                while True:
                    a-=1
                    if f.t[a] in(')',']'): a=f.rmatch(a)
                    elif f.t[a]=='(': break
                ix=0;q=a+1
                while q<i:
                    if f.t[q]in('(','['): q=f.match(q)
                    elif f.t[q]==',': ix+=1
                    q+=1
                
                h=f.left(a-2,{';','}'}); nm2=f.t[a-1]
                if nm2.startswith('nl_semantic_') or nm2 in skip: print('keep API',nm2); continue
                params.append(((p+'@' if 'static' in f.t[h:a] and sum(len(re.findall(r'\n[^\n;]*\b%s\('%nm2,open(g).read())) for g in glob.glob('src/*.[ch]') if g!=p) else '')+nm2,ix))
        x=f.text()
        if x!=f.orig: open(p,'w').write(x)
    for fn,ix in params:
        r=sh(f"python3 /tmp/o/pe.py 'param:{fn}:{ix}=-'"); print(r.stdout[:200].strip()); done+=1
    return done
if __name__=='__main__':
    skip=set(sys.argv[1:]); seen=set()
    for _ in range(40):
        n=0
        while True:
            c=[x for x in consts() if x[0] not in skip]
            names=[x for x in c if len(re.findall(r'\b%s\b'%x[0],''.join(open(p).read() for p in glob.glob('src/*.[ch]'))))>2 and x not in seen]
            if not names: break
            seen|=set(names); r=sh('python3 /tmp/o/pe.py '+' '.join(f"'call:{a}={b}'" for a,b in names)); print(r.stdout.strip())
        sh('. /tmp/p/env.sh; clang-format -i $(git diff --name-only -- "*.c" "*.h")')
        nd=sh('python3 /tmp/o/newdead.py --go').stdout.split(' ')[0]; print('newly dead lines',nd)
        sh('. /tmp/p/env.sh; clang-format -i $(git diff --name-only -- "*.c" "*.h")')
        o=warns(); errs=re.findall(r'src/\S+ error: .*',o)
        if errs: print('\n'.join(dict.fromkeys(errs))[:3000])
        if [e for e in errs if '-Werror' not in e] : break
        d=onewarn(o)
        if not d and nd.strip() in('0',''): break
    sh('. /tmp/p/env.sh; clang-format -i $(git diff --name-only -- "*.c" "*.h")'); print(sh('git diff --shortstat').stdout)
