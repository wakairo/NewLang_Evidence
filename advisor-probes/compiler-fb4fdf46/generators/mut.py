import sys,random,re,subprocess,os,time,collections; sys.path.insert(0,'/tmp/w/t')
from funcs import F
from concurrent.futures import ThreadPoolExecutor
N,seed,secs,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
rnd=random.Random(seed); os.makedirs(out,exist_ok=True)
def mutate(s):
    h=s.index('{'); head,b=s[:h],s[h:]
    for _ in range(rnd.choice((1,1,2,3))):
        toks=[m for m in re.finditer(r'<=|>=|==|!=|(?<= )[<>+\-](?= )|usize\(\d+\)|\b(?:i|j|k|n|o|p|q|at|lo|hi|mid|left|room|rest|tail|a|b|c|m|h)\b(?!\()|len\(\w\)|return [^;{}]*; } else { unit };',b)]
        m=rnd.choice(toks);t=m.group(0)
        if t in('<','<=','>','>=','==','!='): r=rnd.choice([x for x in('<','<=','>','>=','==','!=') if x!=t])
        elif t in'+-': r='-' if t=='+' else '+'
        elif t.startswith('usize('): r=f'usize({max(0,int(t[6:-1])+rnd.choice((-1,1)))})'
        elif t.startswith('return'): r='unit } else { unit };'
        elif t.startswith('len('): r=rnd.choice([x.group(0) for x in toks if not x.group(0).startswith('return') and re.match(r'[a-z]',x.group(0))])
        else: r=rnd.choice([x.group(0) for x in toks if re.fullmatch(r'[a-z]+|len\(\w\)',x.group(0))] or [t])
        b=b[:m.start()]+r+b[m.end():]
    return head+b
def ps(s): return [p.strip().replace(';',',') for p in re.match(r'fn \w+\((.*?)\) ->',s.replace('<read,u8>','<read;u8>').replace('<write,u8>','<write;u8>').replace('<write,usize>','<write;usize>')).group(1).split(',')]
def driver(k,s):
    dec='';pre='';args=[];post=''
    for i,p in enumerate(ps(s)):
        if 'cstr' in p: pre+=f'size_t l{i}=r()%5; char*b{i}=malloc(l{i}+1); for(size_t z=0;z<l{i};z++) b{i}[z]=V(); b{i}[l{i}]=0;'; args.append(f'b{i}'); post+=f'free(b{i});'
        elif 'span<' in p: pre+=f'size_t l{i}=r()%6; uint8_t*b{i}=malloc(l{i}+1); uint8_t*c{i}=b{i}; free(b{i}); b{i}=c{i}=l{i}?malloc(l{i}):malloc(1); if(!l{i}) c{i}=b{i}+1; for(size_t z=0;z<l{i};z++) b{i}[z]=V();'; args+= [f'c{i}',f'l{i}']; post+=f'free(b{i});'
        elif 'ref<' in p: pre+=f'size_t*b{i}=malloc(8); *b{i}=Q();'; args.append(f'b{i}'); post+=f'free(b{i});'
        elif p.endswith('u8'): args.append('V()')
        else: args.append('Q()')
    return f'static void t{k}(void){{ for(int it=0;it<2500;it++){{ {pre} cur={k}; f{k}({",".join(args)}); {post} }} }}\n'
def lib(k,s): return 'export(c) '+s.replace('fn f(',f'fn f{k}(',1)+'\n'
def check(a):
    k,s=a; f=f'{out}/c{k}'; open(f+'.nl','w').write(lib(k,s))
    try: r=subprocess.run([N,'--emit-c-library',f,f+'.nl'],capture_output=True,text=True,timeout=20); ok=r.returncode==0
    except subprocess.TimeoutExpired: ok=None
    for e in('.nl','.c','.h'):
        if os.path.exists(f+e): os.remove(f+e)
    return k,s,ok
PRE='''#include "%s.h"
#include <stdlib.h>
#include <stdio.h>
#include <unistd.h>
#include <signal.h>
static unsigned long long x=88172645463325252ull; static int cur; static size_t r(void){x^=x<<13;x^=x>>7;x^=x<<17;return x>>5;}
static uint8_t V(void){static const uint8_t v[]={32,92,1,2,3,0,32,255};return v[r()%%8];} static size_t Q(void){size_t q=r()%%10; return q<7?q:q==7?SIZE_MAX:q==8?SIZE_MAX-1:r();}
static void al(int s){(void)s;_exit(99);}
'''
def run(a):
    b,L=a; f=f'{out}/b{b}'; h=os.path.basename(f)
    open(f+'.nl','w').write(''.join(lib(k,s) for k,s in L))
    r=subprocess.run([N,'--emit-c-library',f,f+'.nl'],capture_output=True,text=True)
    if r.returncode: return [('LIBREFUSED',b,r.stderr[:200])]
    open(f+'_m.c','w').write(PRE%h+''.join(driver(k,s) for k,s in L)+'int main(int c,char**v){int w=atoi(v[1]);signal(SIGALRM,al);alarm(3);switch(w){'+''.join(f'case {k}:t{k}();break;' for k,_ in L)+'}return 0;}')
    r=subprocess.run(['gcc-14','-std=gnu17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover',f+'.c',f+'_m.c','-o',f],capture_output=True,text=True)
    if r.returncode: return [('GCC',b,r.stderr[:300])]
    res=[]
    for k,s in L:
        q=subprocess.run([f,str(k)],capture_output=True,text=True,env={'ASAN_OPTIONS':'detect_leaks=0'})
        res.append(('ok' if q.returncode==0 else 'hang' if q.returncode==99 else 'BAD',k,s if q.returncode not in(0,99) else '',q.stderr[:600] if q.returncode not in(0,99) else ''))
    os.remove(f); return res
t0=time.time(); seen=set(); k=0; tot=0; C=collections.Counter(); names=list(F)
with ThreadPoolExecutor(2) as e:
    b=0
    while time.time()-t0<secs:
        M=[]
        while len(M)<1200:
            s=mutate(F[rnd.choice(names)])
            if s in seen or s in F.values(): continue
            seen.add(s); k+=1; M.append((k,s))
        tot+=len(M); A=[]
        for kk,s,ok in e.map(check,M):
            C['chk_ok' if ok else 'timeout' if ok is None else 'refused']+=1
            if ok:A.append((kk,s))
        G=[(b+i,A[i:i+40]) for i in range(0,len(A),40)]; b+=len(A)+1
        for R in e.map(run,G):
            for x in R:
                C[x[0]]+=1
                if x[0] not in('ok','hang'): print(x)
print('mutants',tot,dict(C),f'{time.time()-t0:.0f}s')
