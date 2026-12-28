"""要約（#2596）：効果が別の名前や深い所を通る形。どの引数に書くかを手で書き、要約に入っているか、「名前の付かない効果がある」と言うかを見る。
python3 hidden.py newlangc [-v]"""
import sys,json,subprocess,tempfile
k=sys.argv[1]
def deep(n):
    return 'struct S0 { v: u8 }\n'+''.join('struct S%d { v: S%d, w: u8 }\n'%(i,i-1) for i in range(1,n))
def way(hi,lo):      # p は S(hi)。y(lo) まで1段ずつ下りる
    o=[]; e='p'
    for i in range(hi,lo-1,-1):
        o.append('let y%d = %s@v; '%(i,e)); e='y%d'%i
    return ''.join(o)
G='fn g(p: ref<write,u8>) -> unit { store(p, u8(1)) }\n'
H='fn h(p: ref<write,u8>, q: ref<write,u8>) -> unit { swap(p, q); unit }\n'
W='struct W { a: u8, b: u8 }\n'
C={
'選んだrefを渡す':(G+'fn f(a: ref<write,u8>, b: ref<write,u8>, c: bool) -> unit { let r = if (c) { a } else { b }; g(r) }',{'a','b'}),
'分からない添字の要素を渡す':(G+'fn f(a: span<write,u8>, i: usize) -> unit { if (i < len(a)) { g(element(a, i)) } else { unit } }',{'a'}),
'分からない添字のstructを渡す':(W+'fn g(p: ref<write,W>) -> unit { let q = p@b; store(q, u8(1)) }\nfn f(a: span<write,W>, i: usize) -> unit { if (i < len(a)) { g(element(a, i)) } else { unit } }',{'a'}),
'分からない添字の要素どうしを入れ替える':(H+'fn f(a: span<write,u8>, b: ref<write,u8>, i: usize) -> unit { if (i < len(a)) { let e = element(a, i); let o = replace(e, read(b)); store(b, o) } else { unit } }',{'a','b'}),
'長さの分かる配列の、分からない添字を渡す':(G+'fn f(p: ref<write,Array<u8,3>>, i: usize) -> unit { let s = array_span(p); if (i < len(s)) { g(element(s, i)) } else { unit } }',{'p'}),
'その要素のstructを渡す':(W+'fn g(p: ref<write,W>) -> unit { let q = p@b; store(q, u8(1)) }\nfn f(p: ref<write,Array<W,3>>, i: usize) -> unit { let s = array_span(p); if (i < len(s)) { g(element(s, i)) } else { unit } }',{'p'}),
'2段先へ渡す':(G+'fn e(p: ref<write,u8>) -> unit { g(p) }\nfn f(p: ref<write,Array<u8,3>>, i: usize) -> unit { let s = array_span(p); if (i < len(s)) { e(element(s, i)) } else { unit } }',{'p'}),
'書いて元へ戻す要素':('fn b(p: ref<write,u8>) -> unit { let o = replace(p, u8(9)); store(p, o) }\nfn f(p: ref<write,Array<u8,3>>, i: usize) -> unit { let s = array_span(p); if (i < len(s)) { b(element(s, i)) } else { unit } }',{'p'}),
'片方の道だけで書く要素':('fn b(p: ref<write,u8>, c: bool) -> unit { if (c) { let o = replace(p, u8(9)); store(p, o) } else { unit } }\nfn f(p: ref<write,Array<u8,3>>, i: usize, c: bool) -> unit { let s = array_span(p); if (i < len(s)) { b(element(s, i), c) } else { unit } }',{'p'}),
'swap':('fn f(a: ref<write,u8>, b: ref<write,u8>) -> unit { swap(a, b); unit }',{'a','b'}),
'swapを呼ぶ':(H+'fn f(a: ref<write,u8>, b: ref<write,u8>) -> unit { h(a, b) }',{'a','b'}),
'structのswap':(W+'fn f(a: ref<write,W>, b: ref<write,W>) -> unit { swap(a, b); unit }',{'a','b'}),
'くり返しで選ぶ':(G+'fn f(a: span<write,u8>) -> unit { loop (i = usize(0)) { if (i >= len(a)) { break unit; } else { unit }; g(element(a, i)); continue(i + usize(1)); } }',{'a'}),
}
for n in (4,8,14,15,16,17,18,20):
    C['%d段の欄に書く'%n]=(deep(n)+'fn f(p: ref<write,S%d>) -> unit { %sstore(y0, u8(1)) }'%(n-1,way(n-1,0)),{'p'})
    m=n//2
    C['%d段の欄を2回に分けて呼ぶ'%n]=(deep(n)+G+'fn e(p: ref<write,S%d>) -> unit { %sg(y0) }\nfn f(p: ref<write,S%d>) -> unit { %se(y%d) }'%(m-1,way(m-1,0),n-1,way(n-1,m),m),{'p'})
bad=ok=no=0
for n,(t,want) in C.items():
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(t+'\nfn main() -> unit { unit }\n'); h.flush(); q=subprocess.run([k,'--audit-summaries',h.name],capture_output=True,text=True)
    L=q.stdout.splitlines()
    if L and json.loads(L[-1])['wrong']:
        bad+=1; print('!!! 比べると外れ',n,json.loads(L[-1])['wrong']); continue
    if q.returncode:
        no+=1; print('断る',n,q.stderr[-150:].strip()); continue
    s=[x for x in map(json.loads,q.stdout.splitlines()) if x.get('function')=='f' and 'collected' in x][0]
    got={x['parameter'] for x in s['effects']}
    if s['unused'] or not s['effects_known'] or want<=got: ok+=1
    else: bad+=1; print('!!! 漏れ',n,want-got)
    if '-v' in sys.argv: print(n,s['unused'],s['effects_known'],s['effects'])
print('良い',ok,'漏れ',bad,'断る',no)
