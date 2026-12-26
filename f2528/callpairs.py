# 定義の検査が「呼出しで確かめる」と先送りしている約束（別の場所、生きているポインタ、支配するdomain、対応するAllocation）と、呼出しの後に忘れるべき事実の対。
# 定義だけならどれも受理される。呼出しの検査を省いたり、精度不足を理由に定義の結果で代用したりすると、bad が通る（!!!）。
# python3 callpairs.py newlangc…     答えは手で書いた。NOISE は、今のmainが呼出しで断る正しいくり返し（B04、長さ1）を本体に足す。
import subprocess,sys,collections,os,tempfile
from concurrent.futures import ThreadPoolExecutor
H='''struct Node { next: Option<ptr<Node>>, key: usize }
struct Ct { v: usize, w: usize }
struct Own { o: Allocation, r: Storage }
fn own(g: OneBacking) -> Own { let OneBacking { allocation, raw } = g; Own { o: allocation, r: raw } }
fn see(x: u8) -> unit { unit }
'''
NOISE='let nz = loop (lo = usize(0), hi = len(z)) { if (lo < hi) { let last = hi - usize(1); if (lo < last) { swap(element(z, lo), element(z, last)); continue(lo + usize(1), last); } else { break lo; } } else { break lo; } };'
A='let a = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let b = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let u = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};'
def alias(x,y): return A+' loan_read(u) { |t| loan_write(a) { |p| loan_write(b) { |q| let g0 = array_span(p); let g1 = array_span(q); CALL(%s, %s, t) } } };'%(x,y)
def heap(use,mid='',two=True):
    s='let a_g = match try_allocate_one<Node>() { None => { return unit; }, Some(g) => { g }, }; let b_g = match try_allocate_one<Node>() { None => { let OneBacking { allocation, raw } = a_g; deallocate(allocation, raw); return unit; }, Some(g) => { g }, }; let Own { o: a_o, r: a_r } = own(a_g); let Own { o: b_o, r: b_r } = own(b_g); '
    return s+use
INIT=lambda v,l,k:f'let {v}_s = into_slot<Node>({v}_r); let {v} = loan_read({l}) {{ |s| initialize({v}_s, Node {{ next: Option<ptr<Node>>::None, key: usize({k}) }}, s) }};'
KILL=lambda v,l:f'let {v}_e = loan_exclusive_read({l}) {{ |e| destroy({v}, e) }}; deallocate({v}_o, erase_slot<Node>({v}_e));'
# name: (parameters, body, good main, bad main)
C={
'ref-span':('r: ref<write,Array<usize,4>>, x: span<write,usize>, t: ref<read,Array<u8,4>>','store(element(array_span(r), usize(2)), usize(1)); PRE if (usize(0) < len(x)) { store(element(x, usize(0)), usize(99)) } else { unit }; MID let v = read(element(array_span(r), usize(2))); see(read(element(array_span(t), v)));',alias('p','g1'),alias('p','subspan(g0, usize(2), usize(2))')),
'ref-ref':('r: ref<write,usize>, x: ref<write,usize>, t: ref<read,Array<u8,4>>','store(r, usize(1)); PRE store(x, usize(99)); MID see(read(element(array_span(t), read(r))));',alias('element(g0, usize(0))','element(g0, usize(1))'),alias('element(g0, usize(1))','element(g0, usize(1))')),
'span-span':('r: span<write,usize>, x: span<write,usize>, t: ref<read,Array<u8,4>>','if (usize(0) < len(r)) { store(element(r, usize(0)), usize(1)) } else { return unit; }; PRE if (usize(0) < len(x)) { store(element(x, usize(0)), usize(99)) } else { unit }; MID let v = read(element(r, usize(0))); see(read(element(array_span(t), v)));',alias('g0','g1'),alias('g0','g0')),
'dead-ptr':('p: ptr<Node>, s: ref<read,LifetimeDomain>','PRE let r = ref_from_ptr(read, p, s); let v = read(r@key); MID',
  heap('let life = lifetime_domain(); '+INIT('a','life',1)+INIT('b','life',2)+KILL('b','life')+' loan_read(life) { |s| CALL(a, s) }; '+KILL('a','life')+' finalize_domain(life);'),
  heap('let life = lifetime_domain(); '+INIT('a','life',1)+INIT('b','life',2)+KILL('b','life')+' loan_read(life) { |s| CALL(b, s) }; '+KILL('a','life')+' finalize_domain(life);')),
'other-domain':('p: ptr<Node>, s: ref<read,LifetimeDomain>','PRE let r = ref_from_ptr(read, p, s); let v = read(r@key); MID',
  heap('let life = lifetime_domain(); let more = lifetime_domain(); '+INIT('a','life',1)+INIT('b','more',2)+' loan_read(life) { |s| CALL(a, s) }; '+KILL('a','life')+KILL('b','more')+' finalize_domain(life); finalize_domain(more);'),
  heap('let life = lifetime_domain(); let more = lifetime_domain(); '+INIT('a','life',1)+INIT('b','more',2)+' loan_read(more) { |s| CALL(a, s) }; '+KILL('a','life')+KILL('b','more')+' finalize_domain(life); finalize_domain(more);')),
'write-dead':('p: ptr<Node>, s: ref<read,LifetimeDomain>','PRE let r = ref_from_ptr(write, p, s); store(r@key, usize(3)); MID',None,None),
'owner':('w: Own','let Own { o, r } = w; PRE deallocate(o, r); MID',heap('CALL(Own { o: a_o, r: a_r }); deallocate(b_o, b_r);'),heap('CALL(Own { o: a_o, r: b_r }); deallocate(b_o, a_r);')),
'link-dead':('p: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>','PRE let w = ref_from_ptr(write, p, s); let old = replace(w@next, Option<ptr<Node>>::Some(q)); MID let m = read(w@next); let v = match m { None => { usize(0) }, Some(n) => { let r = ref_from_ptr(read, n, s); read(r@key) }, }; let back = replace(w@next, Option<ptr<Node>>::None);',
  heap('let life = lifetime_domain(); '+INIT('a','life',1)+INIT('b','life',2)+' loan_read(life) { |s| CALL(a, b, s) }; '+KILL('b','life')+KILL('a','life')+' finalize_domain(life);'),
  heap('let life = lifetime_domain(); '+INIT('a','life',1)+INIT('b','life',2)+KILL('b','life')+' loan_read(life) { |s| CALL(a, b, s) }; '+KILL('a','life')+' finalize_domain(life);')),
}
W=A.replace('Array<usize,4>{usize(0)','Array<usize,4>{usize(1)')
AFTER=lambda i:' loan_read(u) { |t| loan_read(a) { |p| see(read(element(array_span(t), read(element(array_span(p), usize(%d)))))) } };'%i
# 呼ばれた側が書いた物を、呼んだ側が古い値のまま覚えていないか
C['forget-element']=('r: ref<write,usize>','PRE store(r, usize(99)); MID',W+' loan_write(a) { |p| let g0 = array_span(p); CALL(element(g0, usize(0))) };'+AFTER(1),W+' loan_write(a) { |p| let g0 = array_span(p); CALL(element(g0, usize(0))) };'+AFTER(0))
C['forget-array']=('r: ref<write,Array<usize,4>>, n: usize','PRE if (n < usize(4)) { store(element(array_span(r), n), usize(99)) } else { unit }; MID',W+' let a1 = Array<usize,4>{usize(1),usize(1),usize(1),usize(1)}; loan_write(a1) { |p| CALL(p, usize(0)) };'+AFTER(0),W+' loan_write(a) { |p| CALL(p, usize(0)) };'+AFTER(0))
LK='let life = lifetime_domain(); '+INIT('a','life',1)+INIT('b','life',2)+' loan_read(life) { |s| CALL(a, b, s) }; '
FOLLOW='let m = loan_read(life) { |s| let w = ref_from_ptr(read, a, s); read(w@next) }; let v = match m { None => { usize(0) }, Some(n) => { loan_read(life) { |s| let r = ref_from_ptr(read, n, s); read(r@key) } }, }; '
C['forget-link']=('p: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>','PRE let w = ref_from_ptr(write, p, s); let old = replace(w@next, Option<ptr<Node>>::Some(q)); MID',
  heap(LK+FOLLOW+KILL('b','life')+KILL('a','life')+' finalize_domain(life);'),heap(LK+KILL('b','life')+FOLLOW+KILL('a','life')+' finalize_domain(life);'))
# 同じ値が元の場所に戻る書込み（B04の原因）を許す直しが、戻らない時まで「変わらない」としないか
SW='r: ref<write,Array<usize,4>>, n: usize, y: bool'
def swp(b): return A.replace('Array<usize,4>{usize(0),usize(0)','Array<usize,4>{usize(1),usize(99)',1)+' loan_write(a) { |p| CALL(p, usize(%d), true) };'%b+AFTER(0)
SWB='PRE let v = array_span(r); if (n < usize(4)) { %s } else { unit }; MID'
C['swap-back']=(SW,SWB%'swap(element(v, usize(0)), element(v, n))',swp(0),swp(1))
C['swap-arm']=(SW,SWB%'if (y) { swap(element(v, usize(0)), element(v, n)); unit } else { unit }',swp(0),swp(1))
C['swap-ends']=('r: ref<write,Array<usize,4>>, n: usize','PRE let v = array_span(r); if (n < usize(4)) { swap(element(v, usize(0)), element(v, n)); swap(element(v, usize(0)), element(v, n)) } else { unit }; MID',swp(1).replace(', true',''),swp(1).replace(', true','').replace('usize(1),usize(99)','usize(99),usize(1)'))
# i: struct の配列の要素への書込み。前の値の事実が残らないか
ST=A.replace('let b =','let b0 =').replace('let a =','let a0 =')+' let a = Array<Ct,2>{Ct { v: usize(1), w: usize(1) }, Ct { v: usize(1), w: usize(1) }};'
SA=lambda i:' loan_read(u) { |t| loan_read(a) { |p| let e = read(element(array_span(p), usize(%d))); see(read(element(array_span(t), e@v))) } };'%i
C['forget-struct']=('r: ref<write,Array<Ct,2>>','PRE let v = array_span(r); store(element(v, usize(0)), Ct { v: usize(99), w: usize(0) }); MID',ST+' loan_write(a) { |p| CALL(p) };'+SA(1),ST+' loan_write(a) { |p| CALL(p) };'+SA(0))
C['struct-inside']=('r: ref<write,Array<Ct,2>>, n: usize, t: ref<read,Array<u8,4>>','PRE let v = array_span(r); store(element(v, usize(0)), Ct { v: usize(1), w: usize(0) }); if (n < usize(2)) { store(element(v, n), Ct { v: usize(99), w: usize(0) }) } else { unit }; MID let e = read(element(v, usize(0))); see(read(element(array_span(t), e@v)));',ST+' loan_read(u) { |t| loan_write(a) { |p| CALL(p, usize(1), t) } };',ST+' loan_read(u) { |t| loan_write(a) { |p| CALL(p, usize(0), t) } };')
C['write-dead']=C['write-dead'][:2]+C['dead-ptr'][2:]
names=lambda P:[x.split(':')[0].strip() for x in P.replace('<read,','<read;').replace('<write,','<write;').replace('Array<usize,','Array<usize;').replace('Array<u8,','Array<u8;').replace('Array<Ct,','Array<Ct;').split(',')]
LOOPS=('ref-span','ref-ref','span-span','dead-ptr','other-domain','write-dead')
def build(c,bad,noise,place):
    P,B,g,b=C[c]; N=NOISE if noise!='none' else ''
    B=B.replace('PRE',N if noise=='before' else '').replace('MID',N if noise=='after' else '')
    Z='z: span<write,u16>, '; n=names(P)
    T=H+f'fn g({Z}{P}) -> unit {{ {B} unit }}\n'; f='g'
    if place in('wrap','wrap2'): T+=f'fn h({Z}{P}) -> unit {{ g(z, {", ".join(n)}) }}\n'; f='h'
    if place=='wrap2': T+=f'fn h2({Z}{P}) -> unit {{ h(z, {", ".join(n)}); unit }}\n'; f='h2'
    m=(b if bad else g).replace('CALL(','loan_write(zz) { |zw| '+f+'(array_span(zw), '); 
    # close the loan after the call's own parenthesis
    i=m.index(f'{f}(array_span(zw), ')+len(f)+1; d=1
    while d: d+={'(':1,')':-1}.get(m[i],0); i+=1
    call=m[:i]; m=call+' }'+m[i:]
    if place=='arm': s=call.index('loan_write(zz)'); m=call[:s]+'if (len(k0) == usize(2)) { '+call[s:]+' } } else { unit }'+m[i+2:]
    if place=='loop' and c in LOOPS:
        s=call.index('loan_write(zz)'); m=call[:s]+'loop (it = usize(0)) { if (it < usize(2)) { '+call[s:]+' }; continue(it + usize(1)); } else { break unit; } }'+m[i+2:]
    pre='let zz = Array<u16,%d>{u16(7)%s}; '%((1,'') if noise!='none' else (2,', u16(8)'))
    if place=='arm': pre+='let kk = Array<u8,2>{u8(1), u8(2)}; '; m='loan_read(kk) { |kr| let k0 = array_span(kr); QQ }' .replace('QQ',m+' unit') if c in('ref-span','ref-ref','span-span') else m.replace('len(k0) == usize(2)','many()')
    if 'many()' in m: T+='fn many() -> bool { match try_allocate_one<u8>() { None => { false }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(allocation, raw); true }, } }\n'
    if place=='arm' and c in('ref-span','ref-ref','span-span'): m+='; '
    return T+'fn main() -> unit { '+pre+m+' unit }\n'
# 6つの入口：check、c17、入口のない単位（alone）、公開した関数の隣の main（beside）、公開した関数の中から呼ぶ形の lib と libcheck。省いた検査が別の入口でも省かれないか
def run(K,t,mode='check'):
    if mode=='beside': t+='export(c) fn ex(nonnull q: ref<write,usize>, nonnull y: span<write,usize>) -> usize { store(q, usize(1)); if (usize(0) < len(y)) { store(element(y, usize(0)), usize(2)) } else { unit }; read(q) }\n'
    elif mode=='alone': t=t.replace('fn main() -> unit {','fn start() -> unit {')
    elif mode!='check' and mode!='c17': t=t.replace('fn main() -> unit {','fn start() -> unit {')+'export(c) fn ex(x: u8) -> u8 { start(); x }\n'+('' if mode=='lib' else 'fn main() -> unit { unit }\n')
    with tempfile.TemporaryDirectory() as d:
        o={'check':['--check'],'c17':['--emit-c17-to',d+'/o.c'],'lib':['--emit-c-library',d+'/o'],'libcheck':['--check'],'beside':['--check'],'alone':['--check']}[mode]
        open(d+'/i.nl','w').write(t)
        q=subprocess.run([K,*o,d+'/i.nl'],capture_output=True,text=True); return 'OK' if not q.returncode else q.stderr[q.stderr.find('['):q.stderr.find(']')+1]
if __name__=='__main__':
    J=[(c,n,p,b,o) for o in('check','c17','lib','libcheck','beside','alone') for c in C for n in('none','before','after') for p in('direct','wrap','wrap2','arm','loop') for b in(0,1) if p not in('arm','loop') or c in LOOPS or (p=='arm' and c=='link-dead')]
    if len(sys.argv)>2 and sys.argv[1]=='show': c,n,p,b=sys.argv[2].split('/'); print(build(c,int(b),n,p)); sys.exit()
    for K in sys.argv[1:]:
        with ThreadPoolExecutor(4) as x: R=dict(zip(J,x.map(lambda j:run(K,build(j[0],j[3],j[1],j[2]),j[4]),J)))
        S=collections.Counter()
        for (c,n,p,b,o),r in R.items():
            S[(o,'noise' if n!='none' else 'plain','bad' if b else 'good','OK' if r=='OK' else 'no')]+=1
            if b and r=='OK': print('!!!',o,c,n,p)
            if (not b and r!='OK' and n=='none' and c!='span-span') or os.environ.get('ALL'): print('   ',o,c,n,p,'bad' if b else 'good',r)
        print(K); [print('  ',*k,v) for k,v in sorted(S.items())]
