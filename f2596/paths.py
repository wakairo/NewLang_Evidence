"""要約（#2596）：定義を「実行時の選び方」ごとに2回以上検査する関数。両方の道で成り立つ関係だけが残り、効果は両方の分が残るか。
python3 paths.py newlangc two_paths.nl     two_paths.nl は PR 2602 の tests/p2596 の物。戻り値と、片方だけの書込みを替えて流す"""
import sys,re,json,subprocess,tempfile
k,src=sys.argv[1],open(sys.argv[2]).read()
i=src.index('fn work('); j=src.index('fn main()'); HEAD,WORK=src[:i],src[i:j]
T='struct P { i: u8, j: u8 }\nsum V { A(u8), B, C(u8), }\n'
n,m=7,4   # 正解を求める時の n と m（m < n にはならない場合も下で見る）
S=lambda x:f'P {{ i: {x[0]}, j: {x[1]} }}'
CASES=[('u8','n','m'),('u8','m','n'),('u8','n','u8(3)'),('u8','u8(3)','n'),('u8','u8(1)','u8(9)'),('u8','u8(9)','u8(1)'),('u8','n','if (n < m) { n } else { m }'),('u8','if (n < m) { n } else { m }','n'),('u8','if (n < m) { m } else { n }','n'),
('u8','if (n < m) { n } else { m }','if (n < m) { m } else { n }'),('bool','true','false'),('bool','false','true'),('bool','true','true'),
('P',S(('u8(1)','n')),S(('u8(2)','n'))),('P',S(('n','m')),S(('m','n'))),('P',S(('n','u8(1)')),S(('n','m'))),
('V','V::A(n)','V::B'),('V','V::B','V::A(n)'),('V','V::A(u8(1))','V::A(u8(5))'),('V','V::A(n)','V::C(n)'),('V','V::C(m)','V::A(m)'),('V','V::A(n)','V::A(m)'),('V','V::B','V::B'),('V','V::A(m)','V::A(n)')]
def val(e,n,m):
    e=e.strip()
    if e.startswith('if'): a=[x.strip() for x in re.findall(r'\{ (\w+) \}',e)]; return {'n':n,'m':m}[a[0] if n<m else a[1]]
    if e in('n','m'): return {'n':n,'m':m}[e]
    if e in('true','false'): return int(e=='true')
    if e.startswith('u8('): return int(e[3:-1])
    if e.startswith('P'): a=re.search(r'i: (.*), j: (.*) \}',e); return {'i':val(a[1],n,m),'j':val(a[2],n,m)}
    a=re.fullmatch(r'V::(\w)(?:\((.*)\))?',e); return (a[1],val(a[2],n,m) if a[2] else None)
def at(v,p):      # 場所の値。来ない枝なら None
    if p=='.': return v
    if p[0]=='?': return v[1] if v[0]==p[1] else None
    return v[p]
bad=tot=refused=0; WR=[('store(out, u8(9));',''),('','store(out, u8(9));')]
for R,a,b in CASES:
    for w1,w2 in WR:
        for early in(0,1):     # 途中で return する形
            body=WORK.replace('out: ref<write,u8>) -> u8','out: ref<write,u8>, n: u8, m: u8) -> '+R).replace('store(out, u8(9));','')
            # 2つの道は、最初の if の後の場所の中身だけが違う。その if の中で result に書いた値を返す
            init={'u8':'u8(0)','bool':'false','P':'P { i: u8(0), j: u8(0) }','V':'V::B'}[R]
            body=body.replace('let result = u8(0);',f'let result = {init};').replace('if (pick) {\n                                loan_read','if (pick) { '+w1+'\n                                loan_read').replace('loan_write(result) { |r| store(r, u8(2)) }',f'let ra = {a}; loan_write(result) {{ |r| store(r, ra) }}').replace('} else {\n                                loan_write(result) { |r| store(r, u8(3)) }','} else { '+w2+f'\n                                let rb = {b}; loan_write(result) {{ |r| store(r, rb) }}')
            assert 'ra)' in body and 'rb)' in body
            if early: body=body.replace('    result\n}','    if (n == u8(77)) { return result; } else { unit };\n    result\n}')
            t=T+HEAD+body+'fn main() -> unit { unit }\n'
            with tempfile.NamedTemporaryFile('w',suffix='.nl') as h: h.write(t); h.flush(); q=subprocess.run([k,'--audit-summaries',h.name],capture_output=True,text=True)
            if q.returncode: refused+=1; print('断る',R,a,b,q.stderr[-200:]) if refused<3 else 0; continue
            s={x['function']:x for x in map(json.loads,q.stdout.splitlines()) if 'collected' in x}['work']; tot+=1; err=[]
            if s['unused']: err.append('要約なし '+s['unused'])
            if not any(x['parameter']=='out' for x in s['effects']): err.append('書込みの漏れ')
            for x in s['relations']:
                for e in(a,b,{'u8':'u8(0)','bool':'false','P':'P { i: u8(0), j: u8(0) }','V':'V::B'}[R]):
                    for N,M in((7,4),(4,7),(0,0),(255,3)):
                        v=at(val(e,N,M),x['place'])
                        if v is None: continue
                        if isinstance(v,tuple):
                            z='ABC'.index(v[0])+1
                            if x.get('variant',z)!=z or x.get('absent_variants',0)>>(z-1)&1: err.append(('枝',x,e))
                            continue
                        if isinstance(v,dict): continue
                        P={'n':N,'m':M}
                        if not x.get('from',0)<=v<=x.get('to',v): err.append(('範囲',x,e))
                        if 'entry_value_of' in x and P[x['entry_value_of']]!=v: err.append(('同じ',x,e))
                        if any(v>P[y] for y in x.get('at_most',[])) or any(v<P[y] for y in x.get('at_least',[])): err.append(('大小',x,e))
            if '-v' in sys.argv: print(R,a,'/',b,s['relations'])
            if err: bad+=1; print('!!!',R,a,'/',b,'return' if early else '',err[0]) if bad<6 else 0
print(tot,'本、要約の誤り',bad,'断る',refused)
