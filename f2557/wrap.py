# 輪へつながる普通の関数の形を変えて、上限の受け渡しを見る（ef262e3a）。引数なし、unit、Option、くり返しや腕の中、公開、輪に入らない腕、使わない輪、mainだけ
#   python3 wrap.py newlangc
import subprocess,sys,os,tempfile
C='fn r(n: usize) -> usize { let k = if (n == usize(0)) { usize(0) } else { r(n - usize(1)) }; if (k < usize(1000000000)) { k + usize(1) } else { k } }\n'
M='fn main() -> unit { %s unit }\n'
OK={'引数なし':C+'fn h() -> usize { r(usize(5)) }\n'+M%'let a = h(); assert(a == usize(6));',
'unit で引数なし':C+'fn h() -> unit { let a = r(usize(5)); assert(a == usize(6)); unit }\n'+M%'h();',
'main から直接':C+M%'let a = r(usize(5)); assert(a == usize(6));',
'Option を返す':C+'fn h(n: usize) -> Option<usize> { let a = r(n); Option<usize>::Some(a) }\n'+M%'match h(usize(5)) { None => { assert(false); }, Some(k) => { assert(k == usize(6)); }, };',
'くり返しと腕と借りるブロックの中':C+'fn h(n: usize, w: ref<write,usize>) -> unit { loop (i = usize(0)) { if (i < n) { if (i == usize(2)) { let a = r(i); store(w, a); } else { unit }; continue(i + usize(1)); } else { break unit; } }; unit }\n'+M%'let x = usize(0); loan_write(x) { |w| h(usize(4), w) }; assert(x == usize(3));',
'来ない腕の中だけ':C+'fn h(n: usize) -> usize { if (n < usize(0)) { r(n) } else { n } }\n'+M%'let a = h(usize(5)); assert(a == usize(5));',
'来ない腕の中だけ、mainの中':C+M%'let z = usize(1); if (z == usize(0)) { let a = r(z); unit } else { unit };',
'使わない輪':C+'fn h() -> usize { r(usize(5)) }\n'+M%'',
'5段の普通の関数':C+''.join(f'fn h{i}(n: usize) -> usize {{ {"r" if i==4 else f"h{i+1}"}(n) }}\n' for i in range(5))+M%'let a = h0(usize(5)); assert(a == usize(6));',
'輪、普通、輪、普通':C+'fn h(n: usize) -> usize { r(n) }\nfn g(n: usize) -> usize { if (n == usize(0)) { h(usize(5)) } else { g(n - usize(1)) } }\nfn e() -> usize { g(usize(9)) }\n'+M%'let a = e(); assert(a == usize(6));',
'前に宣言した関数が後ろの輪へ':'fn h() -> usize { r(usize(5)) }\n'+C+M%'let a = h(); assert(a == usize(6));',
'span と持ち主を渡す':C+'fn h(s: span<write,usize>, n: usize) -> unit { if (usize(1) < len(s)) { let a = r(n); store(element(s, usize(1)), a); } else { unit }; unit }\n'+M%'match try_heap_array<usize>(usize(3)) { None => { unit }, Some(q) => { let g = Array<usize,2>{usize(0), usize(0)}; loan_write(g) { |w| h(array_span(w), usize(5)) }; let v = loan_read(g) { |w| read(element(array_span(w), usize(1))) }; assert(v == usize(6)); release_heap(q) }, };',
'輪につながらない関数も混ざる':C+'fn p(n: usize) -> usize { n }\nfn h(n: usize) -> usize { let a = p(n); let b = r(a); p(b) }\n'+M%'let a = h(usize(5)); assert(a == usize(6));'}
LIB={'公開した普通の関数':C+'export(c) fn e(n: usize) -> usize { r(n) }\n','公開した引数なし':C+'export(c) fn e() -> usize { r(usize(5)) }\n','公開した輪':C.replace('fn r(','export(c) fn r(')+'export(c) fn e(n: usize) -> usize { r(n) }\n','2つの公開と間の関数':C+'fn h(n: usize) -> usize { r(n) }\nexport(c) fn e2(n: usize) -> usize { h(n) }\nexport(c) fn e(n: usize) -> usize { h(n) }\n'}
k=sys.argv[1]; bad=n=0; F=['-std=c17','-Wall','-Wextra','-Werror','-Wno-unused-function','-Wno-infinite-recursion']
with tempfile.TemporaryDirectory() as d:
    for nm,t in [*OK.items(),*LIB.items()]:
        lib=nm in LIB; open(d+'/a.nl','w').write(t); q=subprocess.run([k,*(['--emit-c-library',d+'/lib'] if lib else []),d+'/a.nl'],capture_output=True,text=True)
        if q.returncode: bad+=1; print('!!!',nm,'断る',q.stderr[:200]); continue
        if lib: open(d+'/m.c','w').write(f'#include "{d}/lib.h"\nint main(void) {{ return e({"5" if "引数なし" not in nm else ""}) != 6; }}\n'); fs=[d+'/m.c',d+'/lib.c']
        else: open(d+'/m.c','w').write(q.stdout); fs=[d+'/m.c']
        for c in('gcc-14','clang'):
            for o in(['-O0'],['-O2'],['-O1','-fsanitize=undefined','-fno-sanitize-recover=all'] if c=='gcc-14' else ['-O3']):
                n+=1; q=subprocess.run([c,*F,*o,*fs,'-o',d+'/x'],capture_output=True,text=True)
                if q.returncode: bad+=1; print('!!!',nm,c,o[0],q.stderr[:300]); continue
                r=subprocess.run([d+'/x'],capture_output=True,text=True)
                if r.returncode: bad+=1; print('!!!',nm,c,o[0],'終了',r.returncode,r.stderr[:100])
print(len(OK)+len(LIB),'形',n,'通り 失敗',bad)
