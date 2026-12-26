import re,subprocess,os,collections,sys
from concurrent.futures import ThreadPoolExecutor as E
T='/home/user/NewLang_Compiler/';C='/home/user/w/x_u16/newlangc'
PRE='''#include <stdio.h>
#include <stdint.h>
void watch_number(unsigned long);void watch_link(int,uintptr_t);
'''
def new(c):
    link=re.search(r'typedef struct \{ uint8_t tag; union \{ uintptr_t some; \}; \} (\w+);',c)
    link=link and link[1]; kind={}
    out=[]
    for l in c.split('\n'):
        for t,n in re.findall(r'\b(\w+) (nl_local_\d+)(?= = |,|\))',l): kind[n]=t
        m=re.match(r'\s*\(void\)(nl_local_\d+);$',l)
        out.append(l)
        if m:
            k=kind.get(m[1])
            if k in('uint8_t','size_t','bool','uint16_t','uint32_t','_Bool'): out.append(f'watch_number({m[1]});')
            elif k==link: out.append(f'watch_link({m[1]}.tag==2,{m[1]}.some);')
    return PRE+'\n'.join(out)
def old(c):
    out=[]
    for l in c.split('\n'):
        out.append(l)
        m=re.match(r'(const )?(uint8_t|size_t|bool|_Bool|uint16_t|nl_node_option|nl_copy_record) (nl_b_\d+_\d+) = ',l)
        if m:
            if m[2]=='nl_node_option': out.append(f'watch_link({m[3]}.tag!=0,(uintptr_t){m[3]}.ptr);')
            elif m[2]!='nl_copy_record': out.append(f'watch_number({m[3]});')
    return PRE+'\n'.join(out)
W='''
void watch_number(unsigned long v){printf("=%lu ",v);}
void watch_link(int some,uintptr_t p){ if(!some){printf("- ");return;} for(int j=0;j<16;j++) if(live[j].at&&(uintptr_t)live[j].at==p){printf("@%zu ",live[j].name);return;} printf("@local ");}
'''
def build(src,n,sup,f):
    p=subprocess.run([C,src],capture_output=True,text=True,env={'NLSUP':sup})
    if p.returncode:return None
    open(n+'.c','w').write(f(p.stdout))
    subprocess.run(['gcc-14','-std=c17','-w','-O0','-fno-builtin','-fsanitize=undefined',n+'.c','watch2.o','-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o',n],check=True)
    r=[]
    for k in range(8):
        q=subprocess.run([n],capture_output=True,text=True,env={'FAIL':str(k)});r.append((q.returncode,q.stdout,q.stderr[:200]))
        if k and 'N%d:'%k not in q.stdout: r.pop();break
    os.remove(n);return r
def canon(s,none,some):
    # node = {tag, link, u8}: the content at the end of the block
    def f(m):
        b=m[2]; tag=b[:2]
        q=re.match(r'(.{8})(.{8})(@\d+ |.{16})(..)',b)
        v=int(q[4],16); return f"F{m[1]}[{q[3].strip() if tag==some and q[3][0]=='@' else 'LOCAL' if tag==some else '-'} {v}]"
    return re.sub(r'F(\d+)\[(.*?)\] ?',lambda m:f(m)+' ',s)
if __name__=='__main__':
    w=open('watch.c').read()+W;open('watch2.c','w').write(w);subprocess.run(['gcc-14','-w','-c','-fno-builtin','watch2.c','-o','watch2.o'],check=True)
    R=[l.rstrip('\n').split('\t') for l in open('study.tsv')]
    def one(x):
        i,r=x;f=r[0]
        if r[7]!='0':return None
        try:
            a=build(T+f,f'nat/{i}a','0',old) if r[1]=='0' else None
            b=build('rw/'+f.replace('/','__'),f'nat/{i}b','30',new)
        except Exception as e: return f,'ERR',str(e)[:300]
        return f,a and [(c,canon(o,'00','01').strip(),e) for c,o,e in a],[(c,canon(o,'01','02').strip(),e) for c,o,e in b]
    with E(2) as e: X=[x for x in e.map(one,enumerate(R)) if x]
    import json;json.dump(X,open('see.json','w'),indent=1)
    K=collections.Counter()
    def sub(a,b):
        it=iter(b); return all(x in it for x in a)
    for f,a,b in X:
        if a=='ERR':print(f,b);continue
        if a is None:K['new']+=1;continue
        ok=len(a)==len(b) and all(p[0]==q[0] and p[2]==q[2] and sub([z for z in p[1].replace('=0 ','').split()],q[1].split()) for p,q in zip(a,b))
        ev=lambda s:re.findall(r'[ANF]\d+(?:\[.*?\]|:\d+)',s)
        ok2=len(a)==len(b) and all(ev(p[1])==ev(q[1]) for p,q in zip(a,b))
        K[ok,ok2]+=1
        if not(ok and ok2):print(f,ok,ok2,'\n ',a[0][1],'\n ',b[0][1])
    print(K)
