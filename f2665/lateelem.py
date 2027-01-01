"""HeapArray の要素と欄：同じ値 b を書いた配列どうしを、要素だけ写すか、配列ごと入れ替えて、遅れて別の値を届ける。b について確かめた事で使う。python3 lateelem.py newlangc…"""
import sys,run,collections
from concurrent.futures import ThreadPoolExecutor
L=[]
def add(n,ok,body,pre=''): L.append((n,'良' if ok else '悪',f'''struct J {{ n: usize, b: HeapArray<usize> }}
struct P {{ x: usize, y: usize }}
struct W {{ p: P, z: u8 }}
{pre}fn f(b: usize, w: usize, c: bool) -> u8 {{ if (b < usize(4)) {{ unit }} else {{ return u8(0); }}; let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; {body} }}
export(c) fn go(c: bool, d: bool) -> u8 {{ f(usize(3), usize(99), c) }}
fn main() -> unit {{ unit }}
'''))
at=lambda e:f'loan_read(t) {{ |s| read(element(array_span(s), {e})) }}'
def els(h,i,ty): return f'element(array_span({"r@b" if ty=="欄" else "r"}), {i})'
for ty in('裸','欄'):
  for K in(1,2,3):
    for ok in(1,0):
      for how in('要素を写す','配列ごと','要素を写す 添字が変数','関数で写す'):
        ix='usize(0)' if how!='要素を写す 添字が変数' else 'k0'
        n=K+1; A=[f'c{j}' for j in range(n)]
        rdv=lambda v:f'loan_read({v}) {{ |r| read({els(v,ix,ty)}) }}'
        wr=lambda v,x:(f'loan_write({v}) {{ |r| {"put(" if how=="関数で写す" else "store("}{els(v,ix,ty)}, {x}) }}; ')
        pre='fn put(r: ref<write, usize>, v: usize) -> unit { store(r, v); }\n' if how=='関数で写す' else ''
        ini=''.join((f'let {v} = J {{ n: usize(0), b: g{j} }}; ' if ty=='欄' else f'let {v} = g{j}; ') for j,v in enumerate(A))
        ini+='let k0 = if (c) { usize(0) } else { usize(1) }; '
        ini+=''.join(wr(v,'b' if (j<K or ok) else 'w') for j,v in enumerate(A))
        if how=='配列ごと':
          fld='r@b' if ty=='欄' else 'r'
          sh='match try_heap_array<usize>(usize(2)) { None => { unit }, Some(z0) => { '+f'loan_write(z0) {{ |r| store(element(array_span(r), usize(0)), {"b" if ok else "w"}) }}; '+''.join(f'let z{K-j+1} = loan_write(c{j}) {{ |r| replace({fld}, z{K-j}) }}; ' for j in range(K,-1,-1))+f'release_heap(z{K+1}) }}, }}; '
        else: sh=''.join(f'let t{j} = {rdv(f"c{j+1}")}; '+wr(f'c{j}',f't{j}') for j in range(K))
        end=''.join((f'let J {{ n: m{j}, b: q{j} }} = {v}; release_heap(q{j}); ' if ty=='欄' else f'release_heap({v}); ') for j,v in enumerate(A))
        for pl in('後','中','前に読む'):
          use=f'let o = {{ let v = {rdv("c0")}; {at("v")} }}; '
          if pl=='後': b=ini+f'loop (i = u8(0)) {{ if (i >= u8({K+1})) {{ break unit; }} else {{ unit }}; {sh}continue(i + u8(1)); }}; '+use
          elif pl=='中': b=ini+f'loop (i = u8(0)) {{ if (i >= u8({K+2})) {{ break unit; }} else {{ unit }}; {use}{sh}continue(i + u8(1)); }}; let o = u8(0); '
          else: b=ini+f'let e = {rdv("c0")}; if (e < usize(4)) {{ unit }} else {{ {end}return u8(0); }}; loop (i = u8(0)) {{ if (i >= u8({K+2})) {{ break unit; }} else {{ unit }}; {use}{sh}continue(i + u8(1)); }}; let o = u8(0); '
          b+=end+'o'
          for j in range(n-1,-1,-1):
            fl=''.join(f'release_heap(g{q}); ' for q in range(j)); b=f'match try_heap_array<usize>(usize(2)) {{ None => {{ {fl}u8(0) }}, Some(g{j}) => {{ {b} }}, }}'
          add(f'{ty} K{K} {how} {pl}',ok,b,pre)
# 入れ子の struct を、全体、内側、欄で書く
for K in(1,2,3):
  for ok in(1,0):
    for how in('全体','内側','欄','混ぜる','欄を入れ違え'):
      v0='W { p: P { x: b, y: b }, z: u8(0) }'; ini=''.join(f'let c{j} = {v0}; ' for j in range(K))+f'let c{K} = {v0 if ok else "W { p: P { x: w, y: b }, z: u8(0) }"}; '
      sh=''
      for j in range(K):
        h=how if how!='混ぜる' else('全体','内側','欄')[j%3]
        a=f'c{j+1}'; d=f'c{j}'
        if h=='全体': sh+=f'let t{j} = loan_read({a}) {{ |r| read(r) }}; loan_write({d}) {{ |r| store(r, t{j}) }}; '
        elif h=='内側': sh+=f'let t{j} = loan_read({a}) {{ |r| let q = r@p; read(q) }}; loan_write({d}) {{ |r| let q = r@p; store(q, t{j}) }}; '
        elif h=='欄': sh+=f'let t{j} = loan_read({a}) {{ |r| let q = r@p; read(q@x) }}; loan_write({d}) {{ |r| let q = r@p; store(q@x, t{j}) }}; '
        else: sh+=f'let t{j} = loan_read({a}) {{ |r| let q = r@p; read(q@x) }}; let s{j} = loan_read({a}) {{ |r| let q = r@p; read(q@y) }}; loan_write({d}) {{ |r| let q = r@p; store(q@y, t{j}); store(q@x, s{j}) }}; '
      for pl in('後','中'):
        for fx in 'xy':
          use=f'let o = {{ let v = loan_read(c0) {{ |r| let q = r@p; read(q@{fx}) }}; {at("v")} }}; '
          N=K+2
          add(f'入れ子 K{K} {how} {pl} {fx}',ok or (fx=='y' if how!='欄を入れ違え' else fx==('x' if K%2 else 'y')),ini+(f'loop (i = u8(0)) {{ if (i >= u8({N})) {{ break unit; }} else {{ unit }}; {sh}continue(i + u8(1)); }}; {use}o' if pl=='後' else f'loop (i = u8(0)) {{ if (i >= u8({N})) {{ break unit; }} else {{ unit }}; {use}{sh}continue(i + u8(1)); }}; u8(0)'))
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
            if V and q: print(n,ok,q,lb,g,r[:40])
        print('##',k,len(L),dict(by),dg.most_common(8))
        for a,b in bad.items(): print('  ',a,len(b),b[:14])
