"""定義の時だけ規則が緩む所を1つずつ閉じて、どの定義が通らなくなるかを数える（#2596、第35回）。
閉じて初めて断られる定義は、その所に頼っている。要約だけで決めるなら、呼ぶ所で条件を確かめるか「名前が無い」と記録する。
usage: loose35.py WORKTREE BUILD NEWLANGC(元) [番号…]   WORKTREE は main f0115b33 の、変更の無い作業木"""
import sys,os,subprocess,collections,re
from concurrent.futures import ThreadPoolExecutor
import premise35 as P
W,B,K=sys.argv[1:4]; F='src/semantic_check.c'
M=[('L1 返す持ち主の組を見ない','(function->definition ||\n            nl_owner_package_relations','(false ||\n            nl_owner_package_relations'),
('L2 仮引数の ref で数を読む','    if (!check->definition || !check->body_function ||\n        check->body_function > c->function_count ||\n        reference.occurrence_dependency)','    if (true || !check->body_function ||\n        check->body_function > c->function_count ||\n        reference.occurrence_dependency)'),
('L3 仮引数の貸出しを根とみなす','(root.implicit_local || check->definition) &&','(root.implicit_local || false) &&'),
('L4 仮引数の ref で数を書く','    if (!check->definition || !check->body_function ||\n        check->body_function > c->function_count ||\n        place > check->function_place_floor)','    if (true || !check->body_function ||\n        check->body_function > c->function_count ||\n        place > check->function_place_floor)'),
('L5 仮引数の配列の span（貸出し）','(!check->in_source_loan || check->definition) &&\n','(!check->in_source_loan || false) &&\n'),
('L6 仮引数の配列の span（根）','!(check->definition && formal)))','!(false && formal)))'),
('L7 ほかの関数へ渡し直す ref','(caller->definition &&\n                  aggregate_formal_loan','(false &&\n                  aggregate_formal_loan'),
('L8 合流で変わった struct','(check->definition && place <= check->function_place_floor &&\n                   nl_ordinary_copy_product_type','(false && place <= check->function_place_floor &&\n                   nl_ordinary_copy_product_type'),
('L9 合流で変わった直和','(check->definition &&\n                       place <= check->function_place_floor)','(false &&\n                       place <= check->function_place_floor)'),
('L10 確保の無い根（読む、変える）','    return place.governing_domain &&\n           place.governing_domain <= check->symbolic_domains &&\n           place.independent_root','    return false && place.governing_domain <= check->symbolic_domains &&\n           place.independent_root'),
('L11 たどって着いた根が合流の後に残る','    if (!check->symbolic_domains)\n        return false;\n    while','    if (true)\n        return false;\n    while'),
('L12 Domain が1つなら、それが治める','return check->symbolic_domains == 1 ? 1 : 0;','return 0;'),
('L13 くり返しの入口で、Domain が1つなら治める','check->definition && check->symbolic_domains == 1,\n                            span)','false,\n                            span)'),
('L14 持ち主の直和の腕を、全部ためす','!((check->definition && !check->body_call) ||','!(false ||'),
('L15 再帰の関数で、仮引数が指す要素','for (size_t i = 0; check->definition && i < count; ++i)','for (size_t i = 0; false && i < count; ++i)'),
('L16 古い道：1つの byte の記述子','    if (!caller)\n        return check->definition;','    if (!caller)\n        return false;'),
('L17 古い道：4要素の配列','(!check->definition && fn->body != f->body_owner)','(fn->body != f->body_owner)'),
('L18 領域の無い Allocation と Storage を許す','i < c->definition_owner_values &&','false &&','src/raw_storage.c'),
('L19 領域の無い部品を持つ直和を許す','const bool formal = v.fields[i] <= c->definition_owner_values;','const bool formal = false;','src/sum.c'),
('L20 型ごとに Domain の先をたどる（abstract）','check->definition && check->symbolic_domains &&\n        ordinary_root_pointer','false && check->symbolic_domains &&\n        ordinary_root_pointer'),
('L21 Storage の大きさを仮定','if (kind != NL_RAW_ERASE_SLOT && check->definition &&','if (kind != NL_RAW_ERASE_SLOT && false &&'),
('L22 もとの持ち主の部品に、後から領域を付ける','    if (!check->definition || allocation > check->symbolic_owner_values ||','    if (true || allocation > check->symbolic_owner_values ||')]
def ok(k,f): return subprocess.run([k,'--check',f],capture_output=True).returncode
T='/tmp/loose35'; os.makedirs(T,exist_ok=True); E='fn main() -> unit { unit }\n'; fs=[]
for i,t in enumerate(sorted({r[3] for r in P.L})): open(f'{T}/p{i}.nl','w').write(t+E); fs.append(f'{T}/p{i}.nl')
for i,r in enumerate(P.L):
    if r[2]=='良': open(f'{T}/g{i}.nl','w').write(r[3]+r[4]); fs.append(f'{T}/g{i}.nl')
D1=P.SC+'struct Bare { r: ptr<Letter>, o: Allocation, d: LifetimeDomain }\n'; SP='let Claim { root: r1, room: o1, rule: d1 } = a; let Claim { root: r2, room: o2, rule: d2 } = b; '
X={'mix':D1+'fn f(a: Claim, b: Claim) -> Cabinet { '+SP+'let z = shut(Claim { root: r2, room: o1, rule: d2 }); Cabinet::Sealed(Claim { root: r1, room: o2, rule: d1 }) }\n',
 'mixdom':D1+'fn f(a: Claim, b: Claim) -> Cabinet { '+SP+'let z = shut(Claim { root: r2, room: o2, rule: d1 }); Cabinet::Sealed(Claim { root: r1, room: o1, rule: d2 }) }\n',
 'bare':D1+'fn f(a: Bare) -> Cabinet { let Bare { r, o, d } = a; Cabinet::Sealed(Claim { root: r, room: o, rule: d }) }\n',
 'same':D1+'fn f(a: Claim) -> Cabinet { Cabinet::Sealed(a) }\n','part':D1+'fn f(a: Claim) -> Cabinet { let Claim { root, room, rule } = a; Cabinet::Sealed(Claim { root: root, room: room, rule: rule }) }\n',
 'span':'fn g(s: span<write,u8>) -> unit { unit }\nfn f(w: ref<write,Array<u8,4>>) -> unit { g(array_span(w)) }\n','pass':'fn g(w: ref<write,Array<u8,4>>) -> unit { unit }\nfn f(w: ref<write,Array<u8,4>>) -> unit { g(w) }\n',
 'passp':P.PAR+'fn g(w: ref<write,Par>) -> unit { unit }\nfn f(w: ref<write,Par>) -> unit { g(w) }\n',
 'match':D1+'fn f(c: Cabinet) -> u8 { match c { Vacant => { u8(0) }, Sealed(k) => { shut(k) }, } }\n',
 'raw':P.KIT+'fn f(k: Kit) -> Kit { k }\n','half':P.NODE+'fn f(a: Half, b: Half, p: bool, d: LifetimeDomain) -> Two2 { let Half { root: r1, room: o1 } = a; let Half { root: r2, room: o2 } = b; if (p) { Two2 { x: Half { root: r1, room: o1 }, y: Half { root: r2, room: o2 }, d: d } } else { Two2 { x: Half { root: r2, room: o2 }, y: Half { root: r1, room: o1 }, d: d } } }\n'.replace('fn f','struct Two2 { x: Half, y: Half, d: LifetimeDomain }\nfn f',1),
 'one':P.NODE+'fn f(a: Half, b: Half, p: bool, d: ref<read,LifetimeDomain>) -> Pair { let k = if (p) { Pair { x: a, y: b } } else { Pair { x: b, y: a } }; k }\n'.replace('fn f','struct Pair { x: Half, y: Half }\nfn f',1),
 'elem':'fn f(w: ref<write,u8>, n: u8) -> u8 { store(w, n); if (n == u8(0)) { n } else { f(w, n - u8(1)) } }\n'}
for n,t in X.items(): open(f'{T}/x{n}.nl','w').write(t+E); fs.append(f'{T}/x{n}.nl')
GEN='import sys,os;sys.path.insert(0,%r);sys.argv=["x"];T=%r;'%(os.path.dirname(os.path.abspath(__file__)),T)
for fn in '012': subprocess.run([sys.executable,'-c',GEN+'import shared34 as m\nfor i in range(250): open(f"{T}/s%s_{i}.nl","w").write(m.prog(35000000+i))'%fn],env=dict(os.environ,FN=fn),check=True); fs+=[f'{T}/s{fn}_{i}.nl' for i in range(250)]
subprocess.run([sys.executable,'-c',GEN+'import loop34 as m\nfor i in range(250): open(f"{T}/l_{i}.nl","w").write(m.prog(35000000+i))'],check=True); fs+=[f'{T}/l_{i}.nl' for i in range(250)]
subprocess.run([sys.executable,'-c',GEN+'import return34 as m\nfor i,t in enumerate(m.T[::7]): open(f"{T}/r_{i}.nl","w").write(t[2])'],check=True); fs+=sorted(f'{T}/{f}' for f in os.listdir(T) if f.startswith('r_'))
pub=[d+'/'+f for d in('/tmp/trk','/tmp/pool') for f in sorted(os.listdir(d))][::int(os.environ.get('EVERY','4'))]
def run(k,fs):
    with ThreadPoolExecutor(4) as ex: return list(ex.map(lambda f:ok(k,f),fs))
a=run(K,fs+pub); G=[f for f,x in zip(fs+pub,a) if x==0]; print('足した例で元が断る物',[os.path.basename(f) for f,x in zip(fs+pub,a) if x and '/x' in f]); print('元が受理',len(G),'/',len(fs+pub),flush=True)
for n in [int(x) for x in sys.argv[4:]] or range(1,len(M)+1):
    nm,x,y=M[n-1][:3]; f=W+'/'+(M[n-1][3] if len(M[n-1])>3 else F); s=open(f).read(); assert s.count(x)==1,(nm,s.count(x))
    try:
        open(f,'w').write(s.replace(x,y)); q=subprocess.run(['ninja','-C',B,'newlangc'],capture_output=True,text=True)
        if q.returncode: print(nm,'組めない',[l for l in q.stdout.split('\n') if 'error' in l][:2],flush=True); continue
        r=run(B+'/newlangc',G); bad=[g for g,v in zip(G,r) if v]; print(nm,'｜ 断るようになる',len(bad),'｜ 前提の例',sum('/loose35/' in g for g in bad),'｜ 例',[os.path.basename(g) for g in bad if '/x' in g]+[os.path.basename(g) for g in bad[:2]]+[os.path.basename(g) for g in bad if g.split('/')[-1][:2] in('s0','s1','s2','l_','r_')][:3],flush=True)
    finally: open(f,'w').write(s)
