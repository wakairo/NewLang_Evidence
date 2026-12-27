# 範囲の大きさの上限（PTRDIFF_MAX バイト）が、範囲のできる入口で実行時に守られるか。ちょうど上限と、1つ上
#   python3 size.py newlangc
import subprocess,sys,tempfile
k=sys.argv[1]; T={'u8':1,'u16':2,'u32':4,'u64':8,'usize':8,'bool':1,'byte':1}; C={'u8':'uint8_t','u16':'uint16_t','u32':'uint32_t','u64':'uint64_t','usize':'size_t','bool':'bool','byte':'uint8_t'}
src='struct P { a: u32, b: u8 }\nstruct Q { a: u32, c: P }\n'
for t in T:
    src+=f'export(c) fn r_{t}(nonnull s: span<read,{t}>) -> usize {{ len(s) }}\nexport(c) fn w_{t}(nonnull s: span<write,{t}>) -> usize {{ len(s) }}\nexport(c) fn o_{t}(s: Option<span<read,{t}>>) -> usize {{ match s {{ None => {{ usize(7) }}, Some(x) => {{ len(x) }}, }} }}\n'
H=[*T,'P','Q','Array<u32,5>']; SZ={**T,'P':8,'Q':12,'Array<u32,5>':20}
for i,t in enumerate(H): src+=f'export(c) fn h_{i}(n: usize) -> usize {{ match try_heap_array<{t}>(n) {{ None => {{ usize(77) }}, Some(h) => {{ let k = loan_read(h) {{ |x| len(array_span(x)) }}; release_heap(h); k }}, }} }}\n'
src+='export(c) fn cs(nonnull cstr s: span<read,u8>) -> usize { len(s) }\n'
main='#include "lib.h"\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\nint main(int c, char **v) { size_t n = strtoull(v[2], 0, 10); void *p = (void *)4096; size_t r = 0;\n'
J=[]
for t in T:
    m=(2**63-1)//T[t]
    for f in 'rwo':
        main+=f'if (!strcmp(v[1], "{f}_{t}")) r = {f}_{t}(p, n);\n'; J+=[(f'{f}_{t}',m,str(m)),(f'{f}_{t}',m+1,'止まる'),(f'{f}_{t}',2**64-1,'止まる'),(f'{f}_{t}',(2**64)//T[t]%2**64,'止まる' if T[t]>1 else '0')]
for i,t in enumerate(H):
    m=(2**63-1)//SZ[t]; main+=f'if (!strcmp(v[1], "h_{i}")) r = h_{i}(n);\n'; J+=[(f'h_{i}',x,'77') for x in(m,m+1,2**64-1,(2**64)//SZ[t]%2**64 or 2**63)]+[(f'h_{i}',0,'0'),(f'h_{i}',9,'9')]
main+='if (!strcmp(v[1], "cs")) r = cs("abc");\nprintf("%zu", r); return 0; }\n'; J.append(('cs',0,'3')); bad=0
with tempfile.TemporaryDirectory() as d:
    open(d+'/a.nl','w').write(src); open(d+'/m.c','w').write(main)
    for x in([],['--contracts=assume']):
        q=subprocess.run([k,*x,'--emit-c-library',d+'/lib',d+'/a.nl'],capture_output=True,text=True)
        if q.returncode: raise SystemExit('断る '+q.stderr[:400])
        for o in('-O0','-O3'):
            q=subprocess.run(['gcc-14','-w','-std=c17',o,d+'/m.c',d+'/lib.c','-o',d+'/x'],capture_output=True,text=True); assert not q.returncode,q.stderr[:500]
            for f,n,want in J:
                q=subprocess.run([d+'/x',f,str(n)],capture_output=True,text=True); got='止まる' if q.returncode==-6 else q.stdout if not q.returncode else f'終了{q.returncode}'
                if got!=want: bad+=1; print('!!!',x,o,f,n,'期待',want,'実際',got,q.stderr[:120])
print(len(J)*4,'回 食い違い',bad)
