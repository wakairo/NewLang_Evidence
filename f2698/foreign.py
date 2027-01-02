"""Cの関数（extern(c)）を呼ぶ関数の要約が、Cのする事を言い落とさないか（#2698）。bad は仕様 §31.2 で「分からなくなる」値に頼る本、good は残ると仕様が言う値だけに頼る本。
usage: foreign.py [-v] newlangc…"""
import sys,re,subprocess,itertools
V='-v' in sys.argv
H='''struct N { k: u8, j: u8, next: Option<ptr<N>> }
unchecked extern(c) fn put(w: ref<write,u8>) -> unit;
unchecked extern(c) fn puts(w: span<write,u8>) -> unit;
unchecked extern(c) fn look(r: ref<read,u8>) -> unit;
unchecked extern(c) fn step() -> unit;
unchecked extern(c) fn num() -> u8;
'''
X='{ let t = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_read(t) { |j| read(element(array_span(j), usize(%s))) } }'
S='d: ref<read,LifetimeDomain>'; W='let w = ref_from_ptr(write, p, d); '
# 名前、補助の関数、f の本体（p: ptr<N>, d, c: bool）、k が残るか
P=[('put k','',W+'put(w@k)',0),('put j','',W+'put(w@j)',1),('look k','',W+'let r = ref_from_ptr(read, p, d); look(r@k)',1),('step','',W+'step()',1),
 ('書いてから put k','',W+'store(w@k, u8(1)); put(w@k)',0),('put k してから書く','',W+'put(w@k); store(w@k, u8(1))',1),('条件で put k','',W+'if (c) { put(w@k) } else { unit }',0),
 ('条件で put k、後で書く','',W+'if (c) { put(w@k) } else { unit }; store(w@k, u8(1))',1),('くり返しで put k','',W+'loop (i = u8(0)) { if (i < u8(3)) { put(w@k); continue(i + u8(1)); } else { break unit; } }',0),
 ('くり返しの腕で put k','',W+'loop (i = u8(0)) { if (i < u8(3)) { if (c) { put(w@k) } else { unit }; continue(i + u8(1)); } else { break unit; } }',0),
 ('早い return の前に put k','',W+'if (c) { put(w@k); return unit; } else { unit }; store(w@k, u8(1))',0),
 ('num を書く','',W+'let n = num(); store(w@k, n)',0),('num を捨てる','',W+'let n = num(); unit',1),
 ('深い所で put k',f'fn g(p: ptr<N>, {S}) -> unit {{ {W}put(w@k) }}\n','g(p, d)',0),('深い所で、腕で put k',f'fn g(p: ptr<N>, {S}, c: bool) -> unit {{ {W}if (c) {{ put(w@k) }} else {{ unit }} }}\n','g(p, d, c); g(p, d, c)',0),
 ('ref を渡した先で put','fn g(w: ref<write,u8>) -> unit { put(w) }\n',W+'g(w@k)',0),('ref を渡した先で num','fn g(w: ref<write,u8>) -> unit { let n = num(); store(w, n) }\n',W+'g(w@k)',0),
 ('linkの先で put',"",W+'let m = read(w@next); match m { None => { unit }, Some(q) => { let v = ref_from_ptr(write, q, d); put(v@k) }, }',2),
 ('linkの先で put、同じ所へまた着く',"",W+'store(w@next, Option<ptr<N>>::Some(p)); let m = read(w@next); match m { None => { unit }, Some(q) => { let v = ref_from_ptr(write, q, d); put(v@k) }, }',0)]
def prog(h,b,use,nxt='None'):
    o=lambda g,n,k,l:f'let OneBacking {{ allocation: {n}a, raw: {n}w }} = {g}; let {n}i = into_slot<N>({n}w); let {n}p = loan_read(d) {{ |j| initialize({n}i, N {{ k: u8({k}), j: u8(1), next: Option<ptr<N>>::{l} }}, j) }}; '
    e=lambda n:f'let {n}e = loan_exclusive_read(d) {{ |w| destroy({n}p, w) }}; deallocate({n}a, erase_slot<N>({n}e)); '
    return H+h+f'fn f(p: ptr<N>, {S}, c: bool) -> unit {{ {b} }}\nexport(c) fn go(c: bool) -> u8 {{ match try_allocate_one<N>() {{ None => {{ u8(0) }}, Some(gx) => {{ let d = lifetime_domain(); {o("gx","x",1,"None")}match try_allocate_one<N>() {{ None => {{ {e("x")}finalize_domain(d); u8(0) }}, Some(gy) => {{ {o("gy","y",1,"Some(xp)")}let z = {use}; {e("y")}{e("x")}finalize_domain(d); z }}, }} }}, }} }}\nfn main() -> unit {{ unit }}\n'
rd=lambda n:f'loan_read(d) {{ |s| let r = ref_from_ptr(read, {n}, s); read(r@k) }}'
T=[]
for n,h,b,keep in P:
    for on,lk in(('xp','x だけ'),('yp','先がある')):
        for tgt in('xp','yp'):
            for tw in(1,2):
                ok = keep==1 or (tgt!=on if keep==0 else not(on=='yp' and tgt=='xp'))
                T.append((f'{n}・{on} に{tw}回・{tgt} を番号に',int(not ok),prog(h,b,f'{{ '+f'loan_read(d) {{ |s| f({on}, s, c) }}; '*tw+f'let y = {rd(tgt)}; {X%"y"} }}')))
F=lambda fs,b:H+fs+f'export(c) fn go(c: bool, nonnull r: ref<write,u8>) -> u8 {{ {b} }}\nfn main() -> unit {{ unit }}\n'
T+=[('num を返す関数を2回、同じと見る',1,F('fn g() -> u8 { num() }\n','let a = g(); let b = g(); let y = if (a == b) { u8(1) } else { u8(9) }; '+X%'y')),('num を2回、同じと見る',1,F('','let a = num(); let b = num(); let y = if (a == b) { u8(1) } else { u8(9) }; '+X%'y')),
 ('num を返す関数、番号に',1,F('fn g() -> u8 { num() }\n','let a = g(); '+X%'a')),('num を狭めて返す、番号に',0,F('fn g() -> u8 { let n = num(); if (n < u8(4)) { n } else { u8(0) } }\n','let a = g(); '+X%'a')),
 ('num を狭めて返す関数を2回、同じと見る',1,F('fn g() -> u8 { let n = num(); if (n < u8(4)) { n } else { u8(0) } }\n','let a = g(); let b = g(); let y = if (a == b) { u8(1) } else { u8(9) }; '+X%'y')),
 ('ref の先を put、番号に',1,F('fn g(w: ref<write,u8>) -> unit { put(w) }\n','store(r, u8(1)); g(r); let a = read(r); '+X%'a')),('ref の先を look、番号に',0,F('fn g(w: ref<write,u8>) -> unit { look(w) }\n','store(r, u8(1)); g(r); let a = read(r); '+X%'a')),
 ('ref の先、step、番号に（C の約束で残る）',0,F('fn g() -> unit { step() }\n','store(r, u8(1)); g(); let a = read(r); '+X%'a')),
 ('読んで返す関数、間に put',1,F('fn g(w: ref<write,u8>) -> u8 { let a = read(w); put(w); a }\n','store(r, u8(1)); let a = g(r); let b = read(r); '+X%'b')),('読んで返す関数、前の値',0,F('fn g(w: ref<write,u8>) -> u8 { let a = read(w); put(w); a }\n','store(r, u8(1)); let a = g(r); '+X%'a')),
 ('put の後を読んで返す',1,F('fn g(w: ref<write,u8>) -> u8 { put(w); read(w) }\n','store(r, u8(1)); let a = g(r); '+X%'a'))]
A='let t = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; '
for n,b,k in(('全部',lambda c:f'puts({c})',0),('前半','',0)):
    if n=='前半': continue
    for i in(0,3): T.append((f'span を puts、{i} 番の中身を番号に',1,F('fn g(s: span<write,u8>) -> unit { puts(s) }\n',f'let a = Array<u8,4>{{u8(1),u8(1),u8(1),u8(1)}}; loan_write(a) {{ |w| g(array_span(w)) }}; let y = loan_read(a) {{ |q| read(element(array_span(q), usize({i}))) }}; '+X%'y')))
if __name__=='__main__':
    for K in [a for a in sys.argv[1:] if a!='-v']:
        R=[]
        for t,b,s in T:
            q=subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True); R.append((t,b,(re.search(r'\[([A-Z0-9-]+)\]',q.stderr) or [0,'?'])[1] if q.returncode else '受理'))
            if V: print('悪' if b else '良',R[-1][2],t)
        print(K,len(T),'本、悪',sum(b for _,b,_ in R),'!!! 誤受理',[t for t,b,r in R if b and r=='受理'],'断る良',[(t,r) for t,b,r in R if not b and r!='受理'])
