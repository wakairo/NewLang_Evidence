"""rel.py OUT: the fixed relation set (#2503 1). Each fact is made once, carried to its use in one way, and used. *_BAD differs in one place."""
import os,sys,json,judge3
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
COIN='fn coin() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); true }, } }\n'
# the value v is made by E; `use` needs the fact; fact -> (E, use with a relation or a limit, spoiled use)
G=lambda c,x:f'if ({c}) {{ {x} }} else {{ u8(0) }}'
FACT={
 'bound':('i % usize(8)','read(element(s, v))','read(element(s, v + usize(1)))'),
 'sum':('i % usize(5)',G('off <= usize(3)','read(element(s, off + v))'),G('off <= usize(4)','read(element(s, off + v))')),
 'room':('usize(8) - off',G('i < v','read(element(s, off + i))'),G('i <= v','read(element(s, off + i))')),
 'count':('usize(8) - off','let q = subspan(s, off, v); '+G('i < v','read(element(q, i))'),'let q = subspan(s, off, v); '+G('i <= v','read(element(q, i))')),
}
B='struct B { v: usize, z: u8 }\n'
CARRY={ # name: (what goes before f, statements that bind v from E, rest is inside; row of M's table, expected)
 'let':('','let v = E; U'),
 'afterif':('','let v = E; let z = if (c) { u8(1) } else { u8(2) }; U'),
 'field':(B,'let b = B { v: E, z: u8(1) }; let B { v, z } = b; U'),
 'fieldref':(B,'let b = B { v: E, z: u8(1) }; let v = loan_read(b) { |p| read(p@v) }; U'),
 'place':('','let w = E; let v = loan_read(w) { |p| read(p) }; U'),
 'fnargs':('fn id(v: usize) -> usize { v }\n','let v = id(E); U'),
 'fnret':('fn mk(off: usize, i: usize) -> usize { if (off <= usize(8)) { E } else { usize(0) } }\n','let v = mk(off, i); U'),
 'ifsame':('','let v = if (c) { E } else { E }; U'),
 'ifother':('','let v = if (c) { E } else { usize(0) }; U'),
 'loopbreak':('','let v = loop (j = usize(0)) { if (j < usize(2)) { continue(j + usize(1)); } else { break E; } }; U'),
 'optdirect':('','let o = Option<usize>::Some(E); match o { None => { u8(0) }, Some(v) => { U }, }'),
 'opt':('','let o = if (c) { Option<usize>::Some(E) } else { Option<usize>::None }; match o { None => { u8(0) }, Some(v) => { U }, }'),
 'optfn':('fn mk(off: usize, i: usize) -> Option<usize> { if (off <= usize(8)) { Option<usize>::Some(E) } else { Option<usize>::None } }\n','match mk(off, i) { None => { u8(0) }, Some(v) => { U }, }'),
}
PASS={'let':'表1','afterif':'表1','field':'表1（積への出し入れ）','optdirect':'表1（和への出し入れ）','ifsame':'表4（両方の辺で同じ関係）','ifother':'表4（0 はどの上限も超えない）','opt':'表1と表4（Someを作る辺は1つ）','loopbreak':'表6（breakは1つ）'}
MAY={'fieldref':'表7（場所から読む）','place':'表7（場所から読む）','fnargs':'表11（関数の結果）','fnret':'表11（関数の結果）','optfn':'表11（関数の結果）'}
def prog(pre,body,guard='off <= usize(8)'):
    f=f'if ({guard}) {{ {body} }} else {{ u8(0) }}' if guard else body
    m='let a = Array<u8,8>{'+', '.join(f'u8({k})' for k in range(1,9))+'}; '
    m+='let o = if (coin()) { usize(0) } else { if (coin()) { usize(3) } else { if (coin()) { usize(4) } else { if (coin()) { usize(8) } else { usize(9) } } } }; let j = if (coin()) { usize(0) } else { if (coin()) { usize(4) } else { if (coin()) { usize(5) } else { usize(7) } } }; let k = if (coin()) { true } else { false }; '
    m+='let x = loan_read(a) { |r| f(r, o, j, k) }; let y = loan_read(a) { |r| f(r, usize(2), usize(3), true) }; Yunit'
    return pre+f'fn f(a: ref<read,Array<u8,8>>, off: usize, i: usize, c: bool) -> u8 {{ let s = array_span(a); {f} }}\n'+COIN+f'fn main() -> unit {{ {m} }}\n'
def pretty(t): return t.replace('; ',';\n ').replace('{ if','{\n if').replace('{ let','{\n let').replace('} else','}\n else')
rows=[]
def put(name,fact,carry,want,why,text):
    w={'y':set()}; v=judge3.judge(text.replace('Yunit','unit'),watch=w); bad=name.endswith('_BAD'); y=w['y']
    text=pretty(text.replace('Yunit',f'assert(y == u8({next(iter(y))})); unit' if len(y)==1 else 'unit')); v=judge3.judge(text); e=(v['errors'] or [None])[0]
    assert (v['verdict']=='unsafe')==bad,(name,v); assert not bad or e['kind'] in('bounds','overflow'),(name,e)
    open(f'{OUT}/{name}.nl','w').write(text); rows.append((name,fact,carry,'拒否' if bad else want,why if not bad else e['kind'],v['errors'][0]['line'] if bad else 0,v['paths']))
for F,(E,ok,no) in FACT.items():
    for C,(pre,b) in CARRY.items():
        for bad in(False,True):
            sub=lambda t:t.replace('E;',E+';').replace('E,',E+',').replace('(E)','('+E+')').replace('{ E }','{ '+E+' }')
            limit=F in('bound','sum'); t=prog(sub(pre),sub(b).replace('U',no if bad else ok).replace(f'{chr(0)}',''))
            put(f'{F}_{C}{"_BAD" if bad else ""}',F,C,'通る' if limit or C in PASS else '断ってよい','表3と型の範囲' if limit else PASS.get(C) or MAY[C],t)
# the other side of a join
R=lambda other,use:f'let v = if (c) {{ usize(8) - off }} else {{ {other} }}; {use}'
I=G('i < v','read(element(s, off + i))'); Q='let q = subspan(s, off, v); '+G('i < v','read(element(q, i))')
put('join_room_one_BAD','room','join','','',prog('',R('usize(1)',I)))
put('join_count_one_BAD','count','join','','',prog('',R('usize(1)',Q)))
put('join_room_larger_BAD','room','join','','',prog('',R('usize(8)',I)))
put('join_room_small_guarded','room','join','通る','表4（どちらの辺でも off + v <= 8）',prog('','let v = if (off <= usize(4)) { usize(4) } else { usize(8) - off }; '+I))
put('join_room_small_guarded_BAD','room','join','','',prog('','let v = if (off <= usize(4)) { usize(5) } else { usize(8) - off }; '+I))
put('join_room_unguarded_BAD','room','join','','',prog('','let v = if (c) { usize(8) - off } else { usize(0) }; read(element(s, off + i))'))
W='let v = if (off <= usize(8)) { usize(8) - off } else { usize(0) }; '
put('inner_room','room','inner','正しいが条件外','確認が片方の腕の中だけ。0の辺では off <= 8 が言えない。i < v がその辺を除く',prog('',W+I,None))
put('inner_room_BAD','room','inner','','',prog('',W+G('i <= v','read(element(s, off + i))'),None))
put('inner_count_BAD','count','inner','','',prog('',W+Q,None))
put('inner_room_one_BAD','room','inner','','',prog('',W.replace('usize(0)','usize(1)')+I,None))
put('inner_room_again','room','inner','通る','使う所で off <= 8 も確かめ直す。表3と表4',prog('',W+G('off <= usize(8)',G('i < v','read(element(s, off + i))')),None))
open(f'{OUT}/expected.tsv','w').write('name\tfact\tcarry\texpected\treason\tline\tpaths\n'+''.join('\t'.join(map(str,x))+'\n' for x in rows)); print(len(rows))
