"""型の組合せ（#2662）: 中身の型 × 包み方 × 運び方。
使い方: combos.py NEWLANGC [出力先]
表の「許す」を仕様から先に決め（TABLE）、各組の最小のプログラムを作り、
--check とCの生成の答えを並べる。A 許す、D Deferred、R 断る、N 文が決めていない（合否に数えない）。"""
import subprocess,re,sys,os
N=sys.argv[1]; O=sys.argv[2] if len(sys.argv)>2 else 'types-out'; os.makedirs(O,exist_ok=True)
FREE_OWNER='''let Owner { at, alloc, life } = X;
    let sl = loan_exclusive_read(life) { |z| destroy(at, z) }; let raw2 = erase_slot<u16>(sl);
    finalize_domain(life); deallocate(alloc, raw2);'''
OWN='struct Owner { at: ptr<u16>, alloc: Allocation, life: LifetimeDomain }\n'
# 名前: (型, 宣言, 値を作って {} の中で続ける形, 値 X を使い終える文)
def plain(e): return lambda body: f'let v0 = {e};\n    {body}'
def heap(body): return f'match try_heap_array<u8>(usize(2)) {{ None => {{ unit }}, Some(v0) => {{\n    {body} unit }}, }};'
def hstr(body): return f'match try_heap_array<u8>(usize(2)) {{ None => {{ unit }}, Some(h0) => {{ let v0 = H {{ data: h0, n: u8(1) }};\n    {body} unit }}, }};'
def owner(body): return f'''match try_allocate_one<u16>() {{ None => {{ unit }}, Some(g) => {{
    let OneBacking {{ allocation: al, raw: rw }} = g; let se = into_slot<u16>(rw); let li = lifetime_domain();
    let pt = loan_read(li) {{ |s| initialize(se, u16(7), s) }}; let v0 = Owner {{ at: pt, alloc: al, life: li }};
    {body} unit }}, }};'''
def grant(body): return f'''match try_allocate_one<u16>() {{ None => {{ unit }}, Some(g) => {{
    let OneBacking {{ allocation: al, raw: rw }} = g; let v0 = G {{ alloc: al, raw: rw }};
    {body} unit }}, }};'''
def ptrv(body): return f'let base = u16(7); let v0 = loan_read(base) {{ |r| ptr_from_ref(r) }};\n    {body}'
def spanv(body): return f'let arr = Array<u8,2>{{u8(1), u8(2)}}; loan_read(arr) {{ |ar| let v0 = array_span(ar);\n    {body} unit }};'
def refv(body): return f'let base = u16(7); loan_read(base) {{ |v0|\n    {body} unit }};'
T={
'u8':('u8','',plain('u8(3)'),'let u = X;'),
'u16':('u16','',plain('u16(3)'),'let u = X;'),
'm8':('m8','',plain('m8(3)'),'let u = X;'),
'bool':('bool','',plain('true'),'let u = X;'),
'byte':('byte','',plain('byte(u8(3))'),'let u = X;'),
'unit':('unit','',plain('unit'),'let u = X;'),
'struct':('S','struct S { a: u8, b: u16 }\n',plain('S { a: u8(1), b: u16(2) }'),'let u = X@a;'),
'sum':('E','sum E { Off, On(u8), }\n',plain('E::On(u8(1))'),'let u = match X { Off => { u8(0) }, On(k) => { k }, };'),
'Array':('Array<u8,2>','',plain('Array<u8,2>{u8(1), u8(2)}'),'let u = X;'),
'ptr':('ptr<u16>','',ptrv,'let u = X;'),
'link struct':('L','struct L { next: Option<ptr<L>>, k: u8 }\n',plain('L { next: Option<ptr<L>>::None, k: u8(1) }'),'let u = X@k;'),
'HeapArray':('HeapArray<u8>','',heap,'release_heap(X);'),
'struct with HeapArray':('H','struct H { data: HeapArray<u8>, n: u8 }\n',hstr,'let H { data, n } = X; release_heap(data);'),
'LifetimeDomain':('LifetimeDomain','',plain('lifetime_domain()'),'finalize_domain(X);'),
'Owner':('Owner',OWN,owner,FREE_OWNER),
'struct with LifetimeDomain':('K','struct K { life: LifetimeDomain, n: u8 }\n',plain('K { life: lifetime_domain(), n: u8(1) }'),'let K { life, n } = X; finalize_domain(life);'),
'grant struct':('G','struct G { alloc: Allocation, raw: Storage }\n',grant,'let G { alloc, raw } = X; deallocate(alloc, raw);'),
'span':('span<read,u8>','',spanv,'let u = len(X);'),
'ref':('ref<read,u16>','',refv,'let u = read(X);'),
}
# 中身: そのまま(引数,戻り値) 積 直和 Option。1文字は全部の運び方に同じ
TABLE={k:('A','A','A','A') for k in T}
TABLE.update({'sum':('A','D','A','A'),'Array':('A','D','D','D'),'ptr':('A','D','A','A'),'link struct':('A','N','A','A'),
 'struct with HeapArray':('A','N','A','A'),'LifetimeDomain':('A','A','A','D'),'struct with LifetimeDomain':('A','D','A','D'),'grant struct':('A','D','A','D'),'Owner':('A','D','A','D'),'span':('AR','R','D','ARR'),'ref':('AR','D','D','D')})
W={'plain':('{t}','','{v}',None),
'struct':('W','struct W {{ f: {t}, g: u8 }}\n','W {{ f: {v}, g: u8(9) }}','let W {{ f, g }} = {x}; '),
'sum':('U','sum U {{ Nil, Full({t}), }}\n','U::Full({v})',None),
'Option':('Option<{t}>','','Option<{t}>::Some({v})',None)}
def finish(w,use,x,tail=''):
    if w=='plain': return use.replace('X',x)
    if w=='struct': return f'let W {{ f, g }} = {x}; '+use.replace('X','f')
    n,s=('Nil','Full') if w=='sum' else ('None','Some')
    return f'match {x} {{ {n} => {{ unit }}, {s}(q) => {{ {use.replace("X","q")} unit }}, }};'
def program(c,w,k):
    t,decl,make,use=T[c]; wt,wd,wv,_=W[w]; wt=wt.format(t=t); pre=decl+wd.format(t=t); val=wv.format(t=t,v='v0')
    if k=='arg': f=f'fn eat(a: {wt}) -> unit {{ {finish(w,use,"a")} unit }}\n'; body=f'let v1 = {val}; eat(v1);'
    if k=='ret': f=f'fn give(a: {t}) -> {wt} {{ {val.replace("v0","a")} }}\n'; body=f'let v1 = give(v0); {finish(w,use,"v1")}'
    if k=='match': f=''; body=f'let v1 = {val}; {finish(w,use,"v1")}'
    if c=='span' and w=='Option' and k!='ret': body=body.replace('let v1 = '+val+'; eat(v1)','eat('+val+')')
    return pre+f+'fn work() -> unit {\n    '+make(body)+' unit\n}\nfn main() -> unit { work() }\n'
def ask(f,*a):
    r=subprocess.run([N,*a,f],capture_output=True,text=True)
    if r.returncode==0: return 'ok'
    m=re.search(r'\[([A-Z0-9-]+)\]',r.stdout+r.stderr); return m.group(1) if m else f'exit {r.returncode}'
print('| 中身 | 包み方 | 運び方 | 表 | --check | C | 合うか |\n| --- | --- | --- | --- | --- | --- | --- |')
bad=0
for c in T:
    for i,w in enumerate(W):
        for j,k in enumerate(('arg','ret','match')):
            if k=='match' and w in('plain','struct'): continue
            e=TABLE[c][i]; e=e[j] if len(e)>1 else e
            f=f'{O}/{c}-{w}-{k}.nl'.replace(' ','_'); open(f,'w').write(program(c,w,k))
            a=ask(f,'--check'); b=ask(f,'--emit-c17-to',f+'.c') if a=='ok' else '-'
            good=(a=='ok' and b=='ok') if e=='A' else e=='N' or a!='ok'; bad+=not good
            print(f'| {c} | {w} | {k} | {e} | {a} | {b} | {"" if good else "違う"} |')
print('\n表と違う組:',bad)
