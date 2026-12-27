"""jsmn.py FOLDER GCCS [COMPILER...], from jsmn.sh: the C of spans.nl (no assert) changed one kind of thing at a time.
Time to the original jsmn; median of four layouts (least and most). Instructions of count.c by callgrind."""
import re, statistics, subprocess, sys, pathlib
LAYOUTS=['','-falign-functions=64','-falign-functions=32 -falign-loops=32','-falign-functions=64 -falign-loops=64']
K=pathlib.Path(sys.argv[1]).resolve(); G=pathlib.Path(sys.argv[2]).resolve()/'usr/bin'; J=pathlib.Path(__file__).resolve().parents[1]/'jsmn'; S=J.parent/'speed'
GCC={'gcc-14':'gcc-14','gcc-15':G/'x86_64-linux-gnu-gcc-15','gcc-16':G/'x86_64-linux-gnu-gcc-16','clang':'clang'}
def sh(*a):
    r=subprocess.run([str(x) for x in a],capture_output=True,text=True); assert r.returncode==0,(a,r.stderr[:900]); return r.stdout+r.stderr
base=(K/'base/pank.c').read_text()
kw=lambda t:re.sub(r'(?m)^static ((?:int32_t|uint32_t|uint8_t|_Bool|void|size_t|nl_type_\d+) nl_fn)',r'static inline \1',t)
def cast(t,ops): return re.sub(r'\(_Bool\)\(\(uintmax_t\)(\w+) ('+ops+r') \(uintmax_t\)(\w+)\)',r'(_Bool)(\1 \2 \3)',t)
def arith(t): return re.sub(r'= \((uint8_t|uint32_t|size_t)\)\(\(uintmax_t\)(\w+) ([+-]) \(uintmax_t\)(\w+)\)',r'= (\1)(\2 \3 \4)',t)
def wrap(t): return re.sub(r'= \(\(uintmax_t\)(\w+) ([+-]) \(uintmax_t\)(\w+)\) & UINTMAX_C\(4294967295\)',r'= (uint32_t)\1 \2 (uint32_t)\3',t)
BITS=r'const uintmax_t (nl_bits_\d+) = \(\(uintmax_t\)(\w+) ([+-]) \(uintmax_t\)(\w+)\) & UINTMAX_C\(4294967295\);\n( *const int32_t \w+ = )\(int32_t\)\([^;]*;'
def signed(t,w):
    t,n=re.subn(BITS,lambda m:m[5].strip()+(f' {m[2]} {m[3]} {m[4]};' if w=='32' else f' (int32_t)((uint32_t){m[2]} {m[3]} (uint32_t){m[4]});' if w=='u32' else f' (int32_t)((intmax_t){m[2]} {m[3]} (intmax_t){m[4]});'),t); assert n==5,n; return t
V={'as is':base,'comparisons and unsigned + - without the cast':wrap(arith(cast(base,'[<>=!]=?'))),'inline keyword':kw(base),'signed + - as int32_t':signed(base,'32'),'signed + - in intmax_t':signed(base,'64')}
V['signed + - in uint32_t']=signed(base,'u32'); V['signed + - in uint32_t, inline keyword']=kw(signed(base,'u32'))
V['signed + - as int32_t, inline keyword']=kw(signed(base,'32')); V['signed + - in intmax_t, inline keyword']=kw(signed(base,'64'))
f=lambda t:t.replace('static inline ','static inline __attribute__((always_inline)) ')
V['signed + - as int32_t, every call inlined']=f(V['signed + - as int32_t, inline keyword'])
P={}
for i,(n,t) in enumerate(V.items()):
    d=K/f'j{i}'; d.mkdir(exist_ok=True); (d/'pank.c').write_text(t)
    for f in ('direct.c','pank.h'): (d/f).write_text((K/'base'/f).read_text())
    P['Pank: '+n]=[f'-I{d}',d/'direct.c']
P={'original':[S/'original.c'],'hand C, same steps':[S/'shape.c'],**P}
for c in sys.argv[3:] or GCC:
    print('\n'+c)
    for n,a in P.items():
        q=[]
        for o in LAYOUTS:
            sh(GCC[c],'-std=gnu17','-O3','-fno-strict-aliasing','-w',*o.split(),f'-I{J}',J/'compare.c',*a,'-o',K/'t'); r=[]
            for _ in range(5): x=sh(K/'t'); assert x.startswith('agree'),x; r.append(float(re.search(r'time to C ([0-9.]+)',x)[1]))
            q.append(statistics.median(r))
        sh(GCC[c],'-std=gnu17','-O3','-fno-strict-aliasing','-w',f'-I{J}',S/'count.c',*a,'-o',K/'c'); m=re.search(r'refs:\s+([\d,]+)',sh('valgrind','--tool=cachegrind','--cache-sim=no','--cachegrind-out-file=/dev/null',K/'c'))
        print(f"{n} | {statistics.median(q):.2f} ({min(q):.2f}-{max(q):.2f}) | {int(m[1].replace(',',''))/1e6:.1f}M",flush=True)
