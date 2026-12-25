# 呼出しごとの検査が、どの呼び方でも走るか。f は ref/入れ子の要素の範囲と、write の範囲が同じ配列を指すと壊れる。ok=別の配列、bad=同じ配列。
import os,sys,re; from lib import *
NC=os.environ.get('COMPILER',F)
XS="let xs = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)}; let g = loan_read(xs) { |x| read(element(array_span(x), %s)) };"
CH="fn chance() -> bool { match try_allocate_one<u8>() { None => { false }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(allocation, raw); true }, } }\n"
Z='usize(0)'; A='Array<usize,4>'
A4=lambda n:f"let {n} = {A}{{usize(1), usize(2), usize(3), usize(0)}};\n"
# ref の値を確かめ、範囲へ書き、読み直した値を添字にする
# 読み直した値は、書いた値が分かっている時だけ使える。だから本体で 1 を書いてから、範囲へ 99 を書く（本体だけの検査では別の場所に見える）
RR=f"let ar = array_span(p); store(element(ar, {Z}), usize(1)); %s let h = read(element(ar, {Z})); {XS%'h'}"
ST=f"if ({Z} < len(q)) {{ store(element(q, {Z}), usize(99)); unit }} else {{ unit }};"
BASE=CH+f"fn f(p: ref<write,{A}>, q: span<write,usize>) -> unit {{ {RR%ST} unit }}\n"
OPT=CH+f"fn f(p: ref<write,{A}>, o: Option<span<write,usize>>) -> unit {{ {RR%('match o { None => { unit }, Some(q) => { '+ST+' unit }, };')} unit }}\n"
def two(call,pre='',fns=BASE):
    # call(p,q)：p は ref<read,A> を作る束縛、q は ref<write,A>
    ok=fns+"fn main() -> unit {\n"+pre+A4('a')+A4('b')+"loan_write(a) { |r| loan_write(b) { |w| "+call('r','w')+" unit } };\nunit }\n"
    bad=fns+"fn main() -> unit {\n"+pre+A4('a')+"loan_write(a) { |r| "+call('r','r')+" unit };\nunit }\n"
    return ok,bad
C={}
def add(n,*x,**k): C[n+'/ok'],C[n+'/bad']=two(*x,**k)
add('direct',lambda p,q:f"f({p}, array_span({q}));")
add('option',lambda p,q:f"f({p}, Option<span<write,usize>>::Some(array_span({q})));",fns=OPT)
MID=f"fn mid(p: ref<write,{A}>, q: span<write,usize>) -> unit {{ f(p, q) }}\n"
add('middle',lambda p,q:f"mid({p}, array_span({q}));",fns=BASE+MID)
MO=f"fn mid(p: ref<write,{A}>, q: span<write,usize>) -> unit {{ f(p, Option<span<write,usize>>::Some(q)) }}\n"
add('middle-option',lambda p,q:f"mid({p}, array_span({q}));",fns=OPT+MO)
MU=f"fn mid(p: ref<write,{A}>, o: Option<span<write,usize>>) -> unit {{ match o {{ None => {{ unit }}, Some(q) => {{ f(p, q) }}, }} }}\n"
add('option-middle',lambda p,q:f"mid({p}, Option<span<write,usize>>::Some(array_span({q})));",fns=BASE+MU)
add('arm',lambda p,q:f"if (c) {{ f({p}, array_span({q})) }} else {{ unit }};",pre='let c = chance();\n')
add('loop',lambda p,q:f"loop (i = {Z}) {{ if (i < usize(3)) {{ f({p}, array_span({q})); continue(i + usize(1)); }} else {{ break unit; }} }};")
add('subspan',lambda p,q:f"let s = array_span({q}); f({p}, subspan(s, {Z}, usize(2)));")
add('second-call',lambda p,q:f"{{ {A4('z')} loan_write(z) {{ |y| f({p}, array_span(y)) }} }}; f({p}, array_span({q}));")
add('wref',lambda p,q:f"f({p}, array_span({q}));",fns=CH+f"fn f(p: ref<write,{A}>, q: span<write,usize>) -> unit {{ if ({Z} < len(q)) {{ store(element(q, {Z}), usize(1)); let s = array_span(p); store(element(s, {Z}), usize(99)); let h = read(element(q, {Z})); {XS%'h'} unit }} else {{ unit }} }}\n".replace('span<read','span<read'))
# 要素の型が違う範囲どうし（行の範囲と、行を要素に持つ範囲）
R9="Array<usize,4>{usize(9), usize(9), usize(9), usize(9)}"; ROW="Array<usize,4>{usize(1), usize(1), usize(1), usize(1)}"
NE=f"fn f(p: span<write,usize>, q: span<write,{A}>) -> unit {{ if ({Z} < len(p)) {{ store(element(p, {Z}), usize(1)); if ({Z} < len(q)) {{ let n = {R9}; store(element(q, {Z}), n); unit }} else {{ unit }}; let h = read(element(p, {Z})); {XS%'h'} unit }} else {{ unit }} }}\n"
def ne(q): return NE+"fn main() -> unit {\n"+''.join(f"let {n} = Array<{A},2>{{{ROW}, {ROW}}};\n" for n in 'ab')+f"loan_write(a) {{ |r| loan_write(b) {{ |w| let s = array_span(r); let t = element(s, {Z}); f(array_span(t), array_span({q})); unit }} }};\nunit }}\n"
C['nested/ok'],C['nested/bad']=ne('w'),ne('r')
EL=f"fn f(p: ref<write,usize>, q: span<write,usize>) -> unit {{ store(p, usize(1)); {ST} let h = read(p); {XS%'h'} unit }}\n"
add('elem',lambda p,q:f"let s = array_span({p}); f(element(s, {Z}), array_span({q}));",fns=CH+EL)
# 呼ばれない関数の中だけで重なる：実行されないので受理されてよい
C['uncalled/ok']=BASE+f"fn dead(r: ref<write,{A}>) -> unit {{ f(r, array_span(r)) }}\nfn main() -> unit {{ unit }}\n"
if __name__=='__main__':
    for n,s in C.items():
        if len(sys.argv)>1 and not re.search(sys.argv[1],n): continue
        p='/tmp/w/r/ov.nl'; open(p,'w').write(s); r=run([NC,'--check',p]); print(n,'|','OK' if not r.returncode else diag(r)[:130],flush=True)
