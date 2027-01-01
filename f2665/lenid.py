"""長さと、長さの元の数が、別々に遅れて変わる形（PR 2672 の2点）。python3 lenid.py newlangc…
良＝最後まで長さ b の配列だけ。悪＝どこかで長さ w の配列が h0 に届く。使う側は、b について確かめた事で h0 を読む。"""
import sys,run,collections
from concurrent.futures import ThreadPoolExecutor
L=[]
def add(n,ok,body): L.append((n,'良' if ok else '悪',f'''fn sw(r: ref<write, B>, x: HeapArray<u8>) -> HeapArray<u8> {{ replace(r@h, x) }}
struct B {{ h: HeapArray<u8> }}
fn f(b: usize, w: usize, c: bool) -> u8 {{ if (b < usize(3)) {{ return u8(0); }} else {{ unit }}; {body} }}
export(c) fn go(c: bool, d: bool) -> u8 {{ let x0 = f(usize(9), usize(1), c); f(usize(6), usize(2), c) }}
fn main() -> unit {{ unit }}
'''))
def mk(h,n,rest,fail): return f'match try_heap_array<u8>({n}) {{ None => {{ {fail} u8(0) }}, Some({h}) => {{ {rest} }}, }}'
USE={'定数':'usize(2)','元の数':'b - usize(1)','写し':'{ let e = b; e - usize(1) }'}
def use(h,i): return f'loan_read({h}) {{ |r| let s = array_span(r); read(element(s, {i})) }}'
def uses(h,i): return f'loan_read({h}) {{ |r| let s = array_span(r@h); read(element(s, {i})) }}'
for st in(0,1):
  T=lambda x:f'B {{ h: {x} }}' if st else x
  U=uses if st else use
  rel=lambda x:f'let B {{ h: z{x} }} = {x}; release_heap(z{x});' if st else f'release_heap({x});'
  for un,i in USE.items():
    # 1) 片方の腕だけで入れ替える。span を前に取らず、合流の後に使う
    for ok in(1,0):
      n='b' if ok else 'w'; nm=f'{"欄" if st else "裸"} {un} '
      inner=lambda b:mk('g0','b',f'let h0 = {T("g0")}; '+mk('g1',n,('' if st else 'let h1 = g1; ')+b,rel('h0')),'')
      fin=f'let v = {U("h0",i)}; {rel("h0")} v'
      SW='loan_write(h0) { |w| replace(w@h, g1) }' if st else 'loan_write(h0) { |w| replace(w, h1) }'
      add(nm+'if 片腕',ok,inner(f'if (c) {{ let o = {SW}; release_heap(o); }} else {{ release_heap({"g1" if st else "h1"}); }}; {fin}'))
      add(nm+'if 両腕',ok,inner(f'if (c) {{ let o = {SW}; release_heap(o); }} else {{ let o = {SW}; release_heap(o); }}; {fin}'))
      add(nm+'match 片腕',ok,inner(f'let t = if (c) {{ Option<u8>::Some(u8(1)) }} else {{ Option<u8>::None }}; match t {{ Some(x) => {{ let o = {SW}; release_heap(o); }}, None => {{ release_heap({"g1" if st else "h1"}); }}, }}; {fin}'))
      # 前に長さを聞いた答えを、入替えの後に使う
      ln=f'loan_read(h0) {{ |r| len(array_span({"r@h" if st else "r"})) }}'
      add(nm+'長さを先に聞く',ok,inner(f'let m = {ln}; if (c) {{ let o = {SW}; release_heap(o); }} else {{ release_heap({"g1" if st else "h1"}); }}; let v = if (usize(2) < m) {{ {U("h0","usize(2)" )} }} else {{ u8(0) }}; {rel("h0")} v'))
      # くり返しの中で作って入れ替える。長さの数は外の場所から読み、それも遅れて変わる
      for K in(0,1,2,3):
        for how in('数だけ','数と配列','関数'):
          qs='let e = b; '+''.join(f'let q{j} = e; ' for j in range(K))+f'let q{K} = {n}; '
          sh=''.join(f'let t{j} = loan_read(q{j+1}) {{ |r| read(r) }}; loan_write(q{j}) {{ |w| store(w, t{j}) }}; ' for j in range(K))
          at='@h' if st else ''
          put=('let o = loan_write(h0) { |r| sw(r, k) };' if how=='関数' else 'let o = loan_write(h0) { |r| replace(r'+at+', k) };')+' release_heap(o);'
          if how=='関数' and not st: continue
          new=f'let m = loan_read(q0) {{ |r| read(r) }}; let d = match try_heap_array<u8>(m) {{ None => {{ u8(0) }}, Some(g) => {{ let k = g; {put} u8(1) }}, }}; '
          chk=f'let y = {U("h0",i)}; ' if how=='数と配列' else ''
          N=K+1
          add(nm+f'くり返しで作る K{K} {how}',ok,qs+mk('g0','b',f'let h0 = {T("g0")}; loop (i = u8(0)) {{ if (i >= u8({N})) {{ break unit; }} else {{ unit }}; {new}{chk}{sh}continue(i + u8(1)); }}; {fin}',''))
      at='@h' if st else ''
      # 前からある数へ、くり返しの中の数から戻る
      add(nm+'作ってから戻す',ok,mk('g0','b',f'let h0 = {T("g0")}; loop (i = u8(0)) {{ if (i >= u8(3)) {{ break unit; }} else {{ unit }}; let y = {U("h0",i)}; let m = if (i == u8(1)) {{ {n} }} else {{ b }}; let d = match try_heap_array<u8>(m) {{ None => {{ u8(0) }}, Some(g) => {{ let k = g; let o = loan_write(h0) {{ |r| replace(r{at}, k) }}; release_heap(o); u8(1) }}, }}; continue(i + u8(1)); }}; {fin}',''))
if __name__=='__main__':
    V='-v' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g: run.run(k,g[2]),L))
        by=collections.Counter(); bad=collections.defaultdict(list); dg=collections.Counter()
        for (n,ok,t),(q,lb,g,r) in zip(L,R):
            by[ok+('受理' if q==0 else '断る')]+=1
            if ok=='悪' and (q==0 or lb==0): bad['誤受理 '+r[:4]].append(n)
            elif r and r!='動いた': bad['!!! '+r[:100]].append(n)
            elif (q==0)!=(lb==0): bad['食い違い'].append(n)
            if q: dg[ok+' '+g]+=1
            if V: print(n,ok,q,lb,g,r[:40])
        print('##',k,len(L),dict(by),dg.most_common(8))
        for a,b in bad.items(): print('  ',a,len(b),b[:14])
