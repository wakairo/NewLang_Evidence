# 文案（#2546）で「照合で見つからない」とされた2つを、Cコンパイラに見つけさせられるか。
# 位置で並べた初期化に -Wmissing-braces、配列にした宣言に「終わりの配列」の警告を、どちらも error にする。
import subprocess,tempfile
H='''#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
struct plain { uint32_t a; int32_t b; }; enum k { K0, K1 }; struct en { enum k a; int32_t b; }; struct ch { char a; uint8_t b; }; struct one { uint64_t a; };
struct un { size_t a; union { uint64_t b; void *p; }; }; struct un1 { union { uint64_t a; void *p; }; }; struct un2 { union { uint64_t a; void *p; }; uint64_t b; }; struct unlast { union { void *p; uint64_t a; }; };
struct as { uint32_t a; struct { uint32_t b; }; }; struct flex { uint32_t a; char d[]; }; struct flex0 { uint32_t a; char d[0]; }; struct flexpad { uint32_t a; uint8_t b; char d[]; };
struct cst { uint32_t a; const uint32_t b; }; struct atom { uint32_t a; _Atomic uint32_t b; };
#ifndef __clang__
struct __attribute__((scalar_storage_order("big-endian"))) be { uint32_t a; uint32_t b; };
#endif
'''
T=[('plain','a:uint32_t b:int32_t',1),('en','a:unsigned b:int32_t',1),('ch','a:char b:uint8_t',1),('one','a:uint64_t',1),('un','a:size_t b:uint64_t',0),('un1','a:uint64_t',0),('un2','a:uint64_t b:uint64_t',0),('unlast','a:uint64_t',0),('as','a:uint32_t b:uint32_t',0),
('flex','a:uint32_t',0),('flex0','a:uint32_t',0),('flexpad','a:uint32_t b:uint8_t',0),('cst','a:uint32_t b:uint32_t',0),('atom','a:uint32_t b:uint32_t',0),('be','a:uint32_t b:uint32_t',0)]
F=['-std=gnu17','-c','x.c','-o','/dev/null','-Werror=missing-braces','-Werror=missing-field-initializers','-Werror=pedantic']
for t,fs,want in T:
    fs=[f.split(':') for f in fs.split()]
    A=''.join(f'_Static_assert(_Generic(&((T*)0)->{n}, {c}*:1, default:0),"type {n}");\n' for n,c in fs)
    B='T all(void);\nT all(void) { return (T){'+','.join('1' for _ in fs)+'}; }\n'; C='extern T many[2];\n'
    r=[]
    for cc in('gcc-14','clang'):
        if t=='be' and cc=='clang': r.append('—'); continue
        w=[]
        for tag,body in(('型',A),('初期化',B),('配列',C)):
            with tempfile.TemporaryDirectory() as d:
                open(d+'/h.h','w').write(H); open(d+'/x.c','w').write('#include "h.h"\n'+f'typedef struct {t} T;\n'+body)
                p=subprocess.run([cc,'-isystem','.',*F],cwd=d,capture_output=True,text=True); e=[l for l in p.stderr.splitlines() if 'error:' in l and l.startswith('x.c')]
                if e: w.append(tag+'：'+e[0].split('error: ')[1][:70])
        r.append(w or '通る')
    ok=all((x=='通る')==bool(want) for x in r if x!='—'); print('   ' if ok else '!!!',t,'通るべき' if want else '止まるべき',r)
