# CHECKを通った物が全部Cになり、GCC 14 と Clang で組み立てられるか。追跡中の全 .nl/.pank に当てる。変形：使わない不透明な型の ref を持つ入口を足す。
#   python3 emitall.py i n newlangc コンパイラの元の場所 [--opaque]
import sys,subprocess,tempfile,collections,os
from concurrent.futures import ThreadPoolExecutor
i,n,K,src=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]; OP='--opaque' in sys.argv
F=[f for f in subprocess.run(['git','-C',src,'ls-files'],capture_output=True,text=True).stdout.split('\n') if f.endswith(('.nl','.pank'))][i::n]
ADD='\nextern(c) type ZzOpaque;\nexport(c) fn zz_receive(nonnull l: ref<read,ZzOpaque>) -> u8 { u8(1) }\n'
def one(p):
    try: t=open(src+'/'+p).read()
    except UnicodeDecodeError: return p,'binary'
    if 'fn main(' not in t and 'export(c)' not in t and 'extern(c' not in t: t+='\nfn main() -> unit { unit }\n'   # 入口の無い物
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t+(ADD if OP else '')); open(d+'/prod.h','w').write('#pragma once\ntypedef struct ZzOpaque ZzOpaque;\n')
        run=lambda *a: subprocess.run(a,capture_output=True,text=True,timeout=120)
        q=run(K,'--check',d+'/i.nl')
        if q.returncode: return p,'refused'
        ex='export(c)' in t or 'extern(c' in t or OP
        if 'extern(c' in t and not OP: ex=True
        q=run(K,*(['--emit-c-library',d+'/u',d+'/i.nl']+(['--c-header','prod.h'] if 'extern(c' in t+(ADD if OP else '') else []) if ex else ['--emit-c17-to',d+'/o.c',d+'/i.nl']))
        if q.returncode: return p,'EMIT '+q.stderr[q.stderr.find('['):][:60]
        if 'extern(c' in t: return p,'emitted (needs its header)'
        for cc in('gcc-14','clang'):
            for f in('o.c','u.c','u_extern.c'):
                if os.path.exists(f'{d}/{f}'):
                    q=run(cc,'-std=c17','-I'+d,'-fsyntax-only',f'{d}/{f}')
                    if q.returncode: return p,'CC '+cc+' '+(q.stderr.split('error: ')+[''])[1][:70]
        return p,'ok'
with ThreadPoolExecutor(2) as e: R=list(e.map(one,F))
print(len(R),dict(collections.Counter(r for _,r in R)))
for p,r in R:
    if r.startswith(('EMIT','CC')): print('!!!',p,r)
