"""entry.py ALWAYS NEVER SEED COUNT [--big] [--plain] [--stale] [--jobs N] [--keep DIR]: one compiler built with the size boundary at 0 (ALWAYS) and at infinity (NEVER), #2596.
The programs are those of ../cycle20-summary/refs.py (functions that write through refs, and callers that test something, call, and use what they tested; in one
of four, some uses stand on something the callee does change). With --stale, most programs have such a use. Without --plain the last caller is written out inside `go`, so that the entry itself, which
holds real values, does the testing, the calls and the use. The truth is from the interpreter of refs.py, not from a compiler.
Compared: exit, every byte of the diagnostics. What is accepted is built with ASan and UBSan from both compilers' C and run on ten inputs against the truth.
Both compilers must carry count-the-way.patch (TOLD used / TOLD back on stderr when NL_STAT is set); no such line: the new way was not tried."""
import sys,os,re,random,subprocess,pathlib,tempfile,collections,time
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent/'cycle20-summary')); import refs
from concurrent.futures import ProcessPoolExecutor
def inline(t):
    m=list(re.finditer(r'(?ms)^fn (f\d+)\(d: ref<write,Desk>, a: usize\) -> usize \{\n(.*?)\n\}\n',t))[-1]
    body=m[2]; t=t[:m.start()]+t[m.end():]
    return re.sub(r'\{ \|w\| let v0 = '+m[1]+r'\(w, a\);.*? v\d \};',lambda _:'{ |d|\n'+body+'\n };',t)
def make(seed,big,plain,stale=False):
    g=refs.G(random.Random(seed),big)
    if stale: g.wrong=.2 if big else .6
    t,may=g.program(); tag=g.tag; return (t if plain else inline(t)),dict(tag)
def run(c,*a,stat=False):
    t=time.time(); q=subprocess.run([c,*a],capture_output=True,text=True,env=dict(os.environ,**({'NL_STAT':'1'} if stat else {})),timeout=600)
    w=''.join(re.findall(r'TOLD (\w+)',q.stderr)); return q.returncode,re.sub(r'(?m)^TOLD .*\n','',q.stderr)+q.stdout,w,time.time()-t
def native(c,p,d,rows):
    q=run(c,'--emit-c-library',str(d/'x'),str(p),stat=True)
    if q[0]: return 'no C '+q[1][:200],q[2],q[3]
    (d/'m.c').write_text('#include "x.h"\n#include <stdio.h>\nint main(void){'+''.join(f'printf("%zu\\n",(size_t)go({x}ULL));' for x,_ in rows)+'return 0;}')
    r=subprocess.run(['cc','-std=gnu17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I',str(d),str(d/'m.c'),str(d/'x.c'),'-o',str(d/'m')],capture_output=True,text=True)
    if r.returncode: return 'cc '+r.stderr[:200],q[2],q[3]
    r=subprocess.run([str(d/'m')],capture_output=True,text=True); return ('right' if not r.returncode and r.stdout.split()==[str(v) for _,v in rows] else f'WRONG {r.returncode} {r.stderr[:200]}'),q[2],q[3]
def one(j):
    A,N,seed,big,plain,stale=j; t,tag=make(seed,big,plain,stale); (o,why),_=refs.oracle(t)
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); p=d/'x.nl'; p.write_text(t); a=run(A,'--check',str(p),stat=True); b=run(N,'--check',str(p)); na=nb=('','',0)
        if o=='fine' and a[0]==0: rows=[x for x in why if x[1] is not None]; na=native(A,p,d,rows); nb=native(N,p,d,rows)
    return seed,o,why if o!='fine' else None,a,b,na,nb,tag,t
def main():
    v=sys.argv[1:]; opt={}
    for k in('--jobs','--keep'):
        if k in v: i=v.index(k); opt[k]=v[i+1]; del v[i:i+2]
    big='--big' in v; stale='--stale' in v; plain='--plain' in v; v=[x for x in v if x[:2]!='--']; C=collections.Counter(); keep=opt.get('--keep')
    if keep: os.makedirs(keep,exist_ok=True)
    with ProcessPoolExecutor(int(opt.get('--jobs',4))) as ex:
        for s,o,why,a,b,na,nb,tag,t in ex.map(one,[(v[0],v[1],int(v[2])*1000000+i,big,plain,stale) for i in range(int(v[3]))],chunksize=4):
            bad=[]; C['programs']+=1; C[o]+=1; C['with a stale use']+=bool(tag.get('stale')); C['accepted']+=a[0]==0; C['way '+(a[2] or 'not tried')]+=1; C['lines']+=t.count('\n')
            if a[0]!=b[0] or a[1]!=b[1]: bad.append('ANSWERS DIFFER')
            if o=='undefined' and a[0]==0: bad.append(f'FALSE ACCEPTANCE {why}')
            if o=='fine' and a[0]: C['fine but refused'+(' stale' if tag.get('stale') else ' NOT stale')]+=1
            if na[0]: C['C right, always']+=na[0]=='right'; C['C right, never']+=nb[0]=='right'; C['C by the new way']+='used' in na[1]; bad+=[f'{w}: {n[0]}' for w,n in(('always',na),('never',nb)) if n[0]!='right']
            if a[0] not in(0,3): bad.append(f'exit {a[0]}')
            C['BAD']+=bool(bad); C['s always']+=a[3]+na[2]; C['s never']+=b[3]+nb[2]
            if bad:
                print(s,bad,a[0],b[0],flush=True)
                if keep: open(f'{keep}/{s}.nl','w').write(t)
    print({k:round(x,1) for k,x in C.items()})
if __name__=='__main__': main()
