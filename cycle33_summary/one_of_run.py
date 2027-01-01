"""要約の one_of を、生成したCを動かした答えと比べる。orun.py NEWLANGC 本数 [種]。ofuzz.py の関数を使う。"""
import sys,json,subprocess,os,tempfile,collections,random
from concurrent.futures import ThreadPoolExecutor
import importlib.util
N,K,S=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 1
sp=importlib.util.spec_from_file_location('ofuzz',os.path.join(os.path.dirname(os.path.abspath(__file__)),'ofuzz.py')); oz=importlib.util.module_from_spec(sp); sp.loader.exec_module(oz)
PART={('a','.'):'x[0]',('b','.'):'x[1]',('p','i'):'x[2]',('p','j'):'x[3]'}
def one(s):
    t=oz.gen(s); t=t[:t.index('fn go(')]; n=t.count('fn f')
    # 要約だけでは足りない所を足し、本体で決まる定義も作る
    R=random.Random(s*7)
    if R.random()<.5:
        t=t.replace('struct P','fn quarter(n: usize) -> usize { n / usize(4) }\nstruct P',1)
        t=''.join((l.replace('-> P { ','-> P { let zz = { quarter(usize(31)) - usize(2) }; ',1) if l.startswith('fn f') and R.random()<.7 else l)+'\n' for l in t.splitlines())
    ex=''.join(f'export(c) fn w{k}{g}(a: usize, b: usize, i: usize, j: usize, c: bool, d: bool) -> usize {{ let r = f{k}(a, b, P {{ i: i, j: j }}, c, d); r@{g} }}\n' for k in range(n) for g in 'ij')
    with tempfile.TemporaryDirectory() as D:
        open(D+'/x.nl','w').write(t+ex+'fn main() -> unit { unit }\n')
        a=subprocess.run([N,'--audit-summaries',D+'/x.nl'],capture_output=True,text=True)
        if a.returncode: return s,'断る '+a.stderr[a.stderr.find('['):][:60],0
        claims=[(d['function'],r['place'],[PART[o['parameter'],o['place']] for o in r['one_of']]) for d in map(json.loads,a.stdout.splitlines()) if 'function' in d and d['function'][0]=='f' for r in d['relations'] if 'one_of' in r]
        if not claims: return s,'無し',0
        l=subprocess.run([N,'--emit-c-library',D+'/y',D+'/x.nl'],capture_output=True,text=True)
        if l.returncode: return s,'Cなし '+l.stderr[l.stderr.find('['):][:60],0
        c='#include "y.h"\n#include <stdio.h>\nint main(void){size_t x[4];unsigned z=%d;for(int k=0;k<400;k++){for(int i=0;i<4;i++){z=z*1103515245u+12345;x[i]=((z>>16)%%9)*(k%%3?1:97)+(size_t)i*(k&4?10:0);}for(int q=0;q<4;q++){size_t r;\n'%(s*2+1)
        for f,g,o in claims:
            c+=f'r=w{f[1:]}{g}(x[0],x[1],x[2],x[3],q&1,q>>1);if(!({"||".join("r=="+v for v in o)})){{printf("{f}.{g}\\n");return 9;}}\n'
        open(D+'/d.c','w').write(c+'}}return 0;}')
        g=subprocess.run(['gcc-14','-O0','-w',D+'/y.c',D+'/d.c','-o',D+'/d'],capture_output=True,text=True)
        if g.returncode: return s,'gcc '+g.stderr[:200],0
        r=subprocess.run([D+'/d'],capture_output=True,text=True)
        return s,('ok' if r.returncode==0 else '!!! '+r.stdout+str(r.returncode)),len(claims)
C=collections.Counter(); T=0
with ThreadPoolExecutor(4) as P:
    for s,w,n in P.map(one,range(S,S+K)):
        C[w.split('\n')[0] if w[:3]!='!!!' else '誤り']+=1; T+=n
        if w[:3]=='!!!' and C['誤り']<4: print(s,w)
print(C.most_common(8),'確かめた印',T)
