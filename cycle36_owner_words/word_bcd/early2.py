import subprocess,sys,itertools
sys.path.insert(0,'/home/user/c36/stack')
from ways36 import H
BB=sys.argv[1:]
# 早い return が呼ぶ側の持ち物へ残す効果：番号、link、値の欄。match の種類ごと
SETK='loan_read(e) { |t| let w = ref_from_ptr(write, q, t); store(w@k, u8(9)) }; '
SETL='loan_read(e) { |t| let w = ref_from_ptr(write, q, t); store(w@next, Option<ptr<N>>::None) }; '
EFF={'番号':SETK,'link':SETL,'結果':'','無し':''}
G='c == u8(0)'
def body(eff,ret,good): return f'if ({G}) {{ {EFF[eff]}return u8({9 if eff=="結果" else 2}); }} else {{ unit }}; '
MATCH={'確保':lambda b:f'match try_allocate_one<N>() {{ None => {{ {b}u8(2) }}, Some(g) => {{ end(own(g, u8(1))); u8(3) }}, }}',
'確保のSome':lambda b:f'match try_allocate_one<N>() {{ None => {{ u8(2) }}, Some(g) => {{ end(own(g, u8(1))); {b}u8(3) }}, }}',
'HeapArray':lambda b:f'match try_heap_array<u8>(usize(1)) {{ None => {{ {b}u8(2) }}, Some(h) => {{ release_heap(h); u8(3) }}, }}',
'HeapArrayのSome':lambda b:f'match try_heap_array<u8>(usize(1)) {{ None => {{ u8(2) }}, Some(h) => {{ release_heap(h); {b}u8(3) }}, }}',
'コピー':lambda b:f'match j {{ None => {{ {b}u8(2) }}, Some(z) => {{ u8(3) }}, }}',
'持ち主No':lambda b:f'match m {{ No => {{ {b}u8(2) }}, Yes(x) => {{ end(x); u8(3) }}, }}',
'持ち主Yes':lambda b:f'match m {{ No => {{ u8(2) }}, Yes(x) => {{ end(x); {b}u8(3) }}, }}',
'持ち主Yes前':lambda b:f'match m {{ No => {{ u8(2) }}, Yes(x) => {{ {b.replace("return","end(x); return")}end(x); u8(3) }}, }}',
'借りた直和':lambda b:f'let r = loan_read(j) {{ |s| match s {{ None => {{ u8(2) }}, Some(z) => {{ u8(3) }}, }} }}; match j {{ None => {{ {b}r }}, Some(z) => {{ r }}, }}',
'作った持ち主':lambda b:f'match try_allocate_one<N>() {{ None => {{ u8(2) }}, Some(g) => {{ let n = own(g, u8(1)); let o = if (c < u8(3)) {{ end(n); Maybe::No }} else {{ Maybe::Yes(n) }}; match o {{ No => {{ {b}u8(2) }}, Yes(x) => {{ end(x); u8(3) }}, }} }}, }}',
'if':lambda b:f'if (c < u8(3)) {{ {b}u8(2) }} else {{ u8(3) }}',
'loopのmatch':lambda b:f'loop (i = u8(0)) {{ if (i < u8(3)) {{ match j {{ None => {{ {b}unit }}, Some(z) => {{ unit }}, }}; continue(i + u8(1)); }} else {{ break i; }} }}; u8(3)'}
PAD={'そのまま':lambda m:m,'letの後':lambda m:f'let r0 = {{ {m} }}; r0','ifの中':lambda m:f'if (c < u8(7)) {{ {m} }} else {{ u8(3) }}'}
MK={'不明':'let m = if (b == u8(0)) { end(x); Maybe::No } else { Maybe::Yes(x) }; ','No':'end(x); let m = Maybe::No; ','Yes':'let m = Maybe::Yes(x); '}
TAB='let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; let z = loan_read(t) { |s| read(element(array_span(s), usize(v))) }; '
USE={'番号':'let v = loan_read(d) { |t| let w = ref_from_ptr(read, p, t); read(w@k) }; '+TAB,'結果':TAB,'無し':TAB,
'link':'let l = loan_read(d) { |t| let w = ref_from_ptr(read, p, t); read(w@next) }; let v = match l { None => { u8(9) }, Some(z) => { u8(1) }, }; '+TAB}
def run(b,t,c='--check'):
    p=subprocess.run(['/home/user/build/'+b,c,'/dev/stdin'],input=t,capture_output=True,text=True); return 'ok' if not p.returncode else (p.stderr.split('[')[1].split(']')[0] if '[' in p.stderr else p.stderr[:60])
tot={b:[0,0] for b in BB}; n=0
for (mn,M),(pn,P),(kn,K),e in itertools.product(MATCH.items(),PAD.items(),MK.items(),EFF):
    f=f'fn f(m: Maybe, e: ref<read,LifetimeDomain>, q: ptr<N>, c: u8, j: Option<u8>) -> u8 {{ {"" if "持ち主" in mn and "作" not in mn else "drop(m); "}{P(M(body(e,0,0)))} }}'
    f=f.replace('loan_read(e) { |t| ','{ let t = e; ')
    t=H+'fn drop(m: Maybe) -> unit { match m { No => { unit }, Yes(x) => { end(x) }, } }\n'+f+f'\nfn go(g: OneBacking, h: OneBacking, b: u8, c: u8, j: Option<u8>) -> unit {{ let x = own(g, u8(1)); let y = own(h, u8(1)); {K}let Own {{ r: p, a: a, d: d }} = y; loan_read(d) {{ |t| let w = ref_from_ptr(write, p, t); store(w@next, Option<ptr<N>>::Some(p)) }}; let {"v" if e in("結果","無し") else "u"} = loan_read(d) {{ |t| f(m, t, p, c, j) }}; {USE[e]}end(Own {{ r: p, a: a, d: d }}) }}\nfn main() -> unit {{ unit }}\n'
    dead=(kn=='No' and '持ち主Yes' in mn) or (kn=='Yes' and mn=='持ち主No')
    bad=e!='無し' and not dead; n+=1
    r=[run(x,t) for x in BB]
    for x,y in zip(BB,r): tot[x][0]+=bad and y=='ok'; tot[x][1]+=(not bad) and y!='ok'
    if (bad and 'ok' in r) or len(set(r))>1 or (r[0] not in('ok','SPAN-ELEMENT-BOUNDS')): print('!!' if bad and 'ok' in r else '  ',mn,pn,kn,e,r)
print(n,'誤受理、断る良',tot)
