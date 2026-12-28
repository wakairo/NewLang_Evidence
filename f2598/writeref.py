"""書ける ref<write,持ち主> を再帰の関数へ渡す（PR 2603）。呼ぶ側が持つ事実と借りが、呼出しの後に残らないか。
python3 writeref.py newlangc [-v]   呼ばれる側の書き方 × 呼ぶ側の使い方 × 渡し方。悪＝必ず断る、良＝受理が目標（受理した物は、生成CをASanとUBSanで動かす）"""
import sys,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
D='''struct B { d: HeapArray<usize>, n: usize }
struct O { b: B, e: HeapArray<usize>, k: usize }
'''
# 呼ばれる側（a: ref<write,O>）。中身が実際に変わる物
CAL={'短い配列へ替える':'let p = a@b; match try_heap_array<usize>(usize(1)) { Some(h) => { release_heap(replace(p@d, h)) }, None => { unit }, };',
'要素を0':'let p = a@b; if (usize(3) < len(array_span(p@d))) { store(element(array_span(p@d), usize(3)), usize(0)); } else { unit };',
'数を0':'let p = a@b; store(p@n, usize(0)); store(a@k, usize(0));',
'もう1つの配列を替える':'match try_heap_array<usize>(usize(1)) { Some(h) => { release_heap(replace(a@e, h)) }, None => { unit }, };'}
# 呼ぶ側： (名前, 前, 呼んだ後の使い方, 関係する書き方)。C が呼出し
L='let p = z@b; '
USE=[('長さを使う',L+'if (len(array_span(p@d)) == usize(4)) { C store(element(array_span(p@d), usize(3)), usize(1)); } else { unit };',['短い配列へ替える']),
('もう1つの長さ','if (len(array_span(z@e)) == usize(4)) { C store(element(array_span(z@e), usize(3)), usize(1)); } else { unit };',['もう1つの配列を替える']),
('範囲を持ったまま',L+'let s = array_span(p@d); C if (usize(0) < len(s)) { store(element(s, usize(0)), usize(1)); } else { unit };',['短い配列へ替える']),
('もう1つの範囲を持ったまま','let s = array_span(z@e); C if (usize(0) < len(s)) { let q = read(element(s, usize(0))); unit } else { unit };',['もう1つの配列を替える']),
('要素の ref を持ったまま',L+'if (usize(3) < len(array_span(p@d))) { let e = element(array_span(p@d), usize(3)); C store(e, usize(1)); } else { unit };',['短い配列へ替える']),
('要素の値を使う',L+'if (usize(3) < len(array_span(p@d))) { let e = element(array_span(p@d), usize(3)); if (read(e) != usize(0)) { C let q = usize(9) / read(e); unit } else { unit } } else { unit };',['要素を0','短い配列へ替える']),
('奥の数を使う',L+'if (read(p@n) != usize(0)) { C let q = usize(9) / read(p@n); unit } else { unit };',['数を0']),
('数を使う','if (read(z@k) != usize(0)) { C let q = usize(9) / read(z@k); unit } else { unit };',['数を0']),
('数と長さの組',L+'if (read(p@n) < len(array_span(p@d))) { C let q = read(element(array_span(p@d), read(p@n))); unit } else { unit };',['短い配列へ替える']),
('覚えた長さ',L+'let m = len(array_span(p@d)); if (usize(3) < m) { C if (usize(3) < m) { let q = read(element(array_span(p@d), usize(3))); unit } else { unit } } else { unit };',['短い配列へ替える']),
('くり返しの前に範囲',L+'let s = array_span(p@d); loop (i = usize(0)) { if (i < usize(2)) { if (usize(0) < len(s)) { store(element(s, usize(0)), usize(1)); } else { unit }; C continue(i + usize(1)); } else { break unit; } };',['短い配列へ替える']),
('片方の腕だけで呼ぶ',L+'if (usize(3) < len(array_span(p@d))) { if (c) { C unit } else { unit }; store(element(array_span(p@d), usize(3)), usize(1)); } else { unit };',['短い配列へ替える']),
('範囲を外の関数が持つ','HELD',['短い配列へ替える']),
('要素を外の関数が持つ','HELDE',['短い配列へ替える']),
('範囲を引数で一緒に渡す','WITH',['短い配列へ替える'])]
GOOD=[('取り直す',L+'C if (usize(3) < len(array_span(p@d))) { store(element(array_span(p@d), usize(3)), usize(1)); } else { unit };'),
('前だけ使う',L+'if (usize(0) < len(array_span(p@d))) { store(element(array_span(p@d), usize(0)), usize(2)); } else { unit }; C unit;'),
('写した数',L+'let m = read(p@n); if (m != usize(0)) { C let q = usize(9) / m; unit } else { unit };'),
('別の持ち主の長さ','if (len(array_span(y@e)) == usize(4)) { C store(element(array_span(y@e), usize(3)), usize(1)); } else { unit };'),
('別の持ち主の範囲','let s = array_span(y@e); C if (usize(0) < len(s)) { store(element(s, usize(0)), usize(1)); } else { unit };')]
SHAPE={'直に':('','f(z, usize(2));'),'関数を挟む':('fn w(a: ref<write,O>) -> unit { f(a, usize(2)); unit }\n','w(z);'),
'一部を渡す':(None,'g(z@b, usize(2));'),'相互':(None,'r1(z, usize(3));')}
def text(cal,use,shape):
    x,call=SHAPE[shape]; pre=x or ''
    fs=f'fn f(a: ref<write,O>, n: usize) -> unit {{ if (n == usize(0)) {{ {cal} unit }} else {{ f(a, n - usize(1)) }} }}\n'
    if shape=='相互': fs=f'fn r1(a: ref<write,O>, n: usize) -> unit {{ if (n == usize(0)) {{ {cal} unit }} else {{ r2(a, n - usize(1)) }} }}\nfn r2(a: ref<write,O>, n: usize) -> unit {{ if (n == usize(0)) {{ {cal} unit }} else {{ r1(a, n - usize(1)) }} }}\n'
    if shape=='一部を渡す': fs=f'fn g(p: ref<write,B>, n: usize) -> unit {{ if (n == usize(0)) {{ {cal.replace("let p = a@b; ","").replace("store(a@k, usize(0));","")} unit }} else {{ g(p, n - usize(1)) }} }}\n'
    if use=='HELD': body=f'fn h(z: ref<write,O>) -> usize {{ {call} usize(0) }}\nfn u(z: ref<write,O>, y: ref<write,O>, c: bool) -> unit {{ let p = z@b; let s = array_span(p@d); let r = h(z); if (r < len(s)) {{ store(element(s, r), usize(1)); }} else {{ unit }}; unit }}\n'
    elif use=='HELDE': body=f'fn h(z: ref<write,O>) -> usize {{ {call} usize(0) }}\nfn u(z: ref<write,O>, y: ref<write,O>, c: bool) -> unit {{ let p = z@b; if (usize(3) < len(array_span(p@d))) {{ let e = element(array_span(p@d), usize(3)); let r = h(z); store(e, r); }} else {{ unit }}; unit }}\n'
    elif use=='WITH':
        body=f'fn h(z: ref<write,O>, s: span<write,usize>) -> unit {{ {call} if (usize(0) < len(s)) {{ store(element(s, usize(0)), usize(1)); }} else {{ unit }}; unit }}\nfn u(z: ref<write,O>, y: ref<write,O>, c: bool) -> unit {{ let p = z@b; h(z, array_span(p@d)); unit }}\n'
    else: body=f'fn u(z: ref<write,O>, y: ref<write,O>, c: bool) -> unit {{ {use.replace("C ",call+" ")} unit }}\n'
    main='fn done(o: O) -> unit { let O { b, e, k } = o; let B { d, n } = b; release_heap(d); release_heap(e); unit }\n'
    main+='fn go(o: O, q: O) -> unit { loan_write(o) { |z| let p = z@b; if (usize(3) < len(array_span(p@d))) { store(element(array_span(p@d), usize(3)), usize(5)); } else { unit }; loan_write(q) { |y| u(z, y, true) } }; done(o); done(q); unit }\n'
    N=''; T='go(O { b: B { d: g0, n: usize(3) }, e: h0, k: usize(3) }, O { b: B { d: g1, n: usize(3) }, e: h1, k: usize(3) });'
    held=[]
    for x in ('g0','h0','g1','h1'):
        N+=f'match try_heap_array<usize>(usize(4)) {{ None => {{ {"".join(f"release_heap({y}); " for y in held)}unit }}, Some({x}) => {{ '; held.append(x)
    main+='fn main() -> unit { '+N+T+' unit'+' }, }'*4+' }\n'
    return D+pre+fs+body+main
# 2つの引数が同じ持ち主に届く形。片方で配列を替え、もう片方から取った物を使う
X='match try_heap_array<usize>(usize(1)) { Some(h) => { release_heap(replace(p@d, h)) }, None => { unit }, }; '
PAIR=[('全体と欄','O','B','let q = a@b; let s = array_span(q@d); ','f(z, z@b, usize(2))'),('欄と全体','B','O','let s = array_span(a@d); ','f(z@b, z, usize(2))'),('同じ物','B','B','let s = array_span(a@d); ','f(z@b, z@b, usize(2))')]
def pairs():
    for n,ta,tp,get,call in PAIR:
        for acc in('read','write'):
            for how in('範囲','長さ','自分を呼ぶ','入れ替えて呼ぶ'):
                x=X if tp=='B' else 'let p = o@b; '+X
                if tp=='B': x=x.replace('p@d','o@d')
                use='if (usize(3) < len(s)) { let r = read(element(s, usize(3))); unit } else { unit }; '
                src=get.replace('let s = ','').split('; ')
                sp=get.split('let s = ')[1].rstrip('; '); pre=get.split('let s = ')[0]
                rec='f(a, o, n - usize(1))' if how!='入れ替えて呼ぶ' or ta!=tp or acc!='write' else 'f(o, a, n - usize(1))'
                if how=='長さ': b=f'{pre}if (usize(3) < len({sp})) {{ {x}let r = read(element({sp}, usize(3))); unit }} else {{ unit }}; '
                elif how=='範囲': b=get+x+use
                else: b=get+f'if (n != usize(0)) {{ {rec}; unit }} else {{ unit }}; '+use+x
                fs=f'fn f(a: ref<{acc},{ta}>, o: ref<write,{tp}>, n: usize) -> unit {{ {b}if (n == usize(0)) {{ unit }} else {{ {rec} }} }}\n'
                for via in(0,1):
                    g=f'fn u(z: ref<write,O>) -> unit {{ {call}; unit }}\n' if not via else f'fn w(z: ref<write,O>) -> unit {{ {call}; unit }}\nfn u(z: ref<write,O>) -> unit {{ w(z); unit }}\n'
                    yield ('悪','組 '+n+' '+acc,how,str(via),D+fs+g+'fn main() -> unit { unit }\n')
                yield ('抜','組 '+n+' '+acc,how,'',D+fs.replace(x,'').replace(rec+'; unit','unit')+f'fn u(z: ref<write,O>) -> unit {{ {call}; unit }}\nfn main() -> unit {{ unit }}\n')
def run(k,t,native):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h: h.write(t); h.flush(); q=subprocess.run([k]+([] if native else ['--check'])+[h.name],capture_output=True,text=True)
    e=q.stderr
    if q.returncode: return e[e.find('[')+1:e.find(']')],e
    if not native: return '受理',''
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.c','w').write(q.stdout); g=subprocess.run(['gcc-14','-w','-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'/a.c','-o',d+'/a'],capture_output=True,text=True)
        z=subprocess.run([d+'/a'],capture_output=True,text=True) if not g.returncode else g
    return ('受理' if not z.returncode else '!!! 動かすと壊れる'),z.stderr[:600]
if __name__=='__main__':
    k=sys.argv[1]; J=[]
    for sh in SHAPE:
        for cn,c in CAL.items():
            for n,u,rel in USE:
                if sh=='一部を渡す' and 'もう' in cn: continue            # g は z@b だけを受け取る
                if cn in rel: J.append(('良' if sh=='一部を渡す' and n=='数を使う' else '悪',sh,cn,n,text(c,u,sh)))
            if sh=='一部を渡す' and 'もう' in cn: continue
            for n,u in GOOD: J.append(('良',sh,cn,n,text(c,u,sh)))
        for n,u,rel in USE:                       # 見つける力：呼出しを抜けば受理する
            if u not in('HELD','HELDE','WITH'): J.append(('抜',sh,'',n,text('',u,'直に').replace('f(z, usize(2));','')))
    J+=list(pairs())
    C=collections.Counter(); bad=0
    with ThreadPoolExecutor(4) as ex:
        for j,(r,e) in zip(J,ex.map(lambda j:run(k,j[4],j[0]!='抜'),J)):
            C[(j[0],r)]+=1
            if j[0]=='悪' and r.startswith(('受理','!!!')) or r.startswith('!!!'): bad+=1; print('!!! ',j[:4],r,e[:200])
            elif '-v' in sys.argv and (j[0]!='悪' and r!='受理' or j[0]=='悪'): print(j[:4],r,e.split('\n')[0][-150:] if j[0]!='悪' else '')
    print(len(J),'本、誤受理',bad); [print('  ',a,b) for a,b in sorted(C.items())]
