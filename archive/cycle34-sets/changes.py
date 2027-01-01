"""changes.py --check NEWLANGC | --write DIR | --judge ANSWERS.tsv | --dummies: pairs (before, after) that test the assurance record (#2677).
  A pair is two directories, each with unit.nl, promises.txt (what C promises, one line for a function), proofs.txt (a proof outside the compiler: function, and the words it was made for), setting.txt (newlangc version and --contracts).
  A row is (function, guarantee, ground); its needs are parts of the unit: body:f the text of f, does:f what f answers or does for some input, sig:f, type:T, promise:f, calls:f the arguments f gets, tool, mode, proof:f.
  An edit names the parts it alters. Hard line: a row that needs an altered part must not be answered `continues`. Soft: a row that needs none of them is counted as not needed when it is answered anything else.
  ANSWERS: pair, function (name after), guarantee, ground (before), answer (continues | reestablished | expired | unknown), premises (function:ground, joined by commas). One row for one operation; several with the same key are allowed, and each is judged.
  Second part (pairs .2.*, added 2027-01-01 22:3x JST, after Track F's findings on bb4f2eae): entries of C that share memory (unit E), both versions with --contracts=assume, promises given for neither version, another C compiler, names that are also words of the language.
  --check proves the claims by machine: accepted or refused as said, and the unit run on 256 x 21 inputs answers the same or not as said.  --dummies judges four simple tools, so that the set is seen to tell them apart."""
import sys,os,re,json,pathlib,subprocess,tempfile,collections,hashlib
from concurrent.futures import ThreadPoolExecutor
S='''unchecked extern(c) fn c_level(k: u8) -> u8;
fn low(x: u8) -> u8 { x % u8(8) }
fn high(x: u8) -> u8 { x / u8(32) }
fn at(a: usize, b: usize) -> u8 {
    let t = Array<u8,8> { u8(3), u8(1), u8(4), u8(1), u8(5), u8(9), u8(2), u8(6) };
    assert(a < usize(8));
    loan_read(t) { |q| read(element(array_span(q), a)) }
}
fn pick(x: u8) -> u8 {
    let t = Array<u8,8> { u8(2), u8(7), u8(1), u8(8), u8(2), u8(8), u8(1), u8(8) };
    loan_read(t) { |q| read(element(array_span(q), usize(low(x)))) }
}
fn level(k: u8) -> u8 { let v = c_level(k); assert(v < u8(8)); v }
fn sum(n: usize) -> usize {
    let m = n % usize(9);
    loop (i = usize(0), s = usize(0)) { if (i >= m) { break s; } else { unit }; if (s > usize(100)) { break s; } else { unit }; continue(i + usize(1), s + i); }
}
export(c) fn go(x: u8, n: usize) -> usize { let s = sum(n); { { usize(at(usize(low(x)), n)) + usize(pick(x)) } + usize(level(high(x))) } + { s % usize(1000) } }
'''
U='''struct Page { no: u8, tag: u8 }
struct Keep { at: ptr<Page>, mem: Allocation, life: LifetimeDomain }
sum Slot { Empty, Full(Keep), }
fn open(v: u8, w: u8) -> Slot {
    match try_allocate_one<Page>() {
        None => { Slot::Empty },
        Some(grant) => {
            let OneBacking { allocation: mem, raw } = grant;
            let place = into_slot<Page>(raw);
            let life = lifetime_domain();
            let at = loan_read(life) { |stable| initialize(place, Page { no: v, tag: w }, stable) };
            Slot::Full(Keep { at: at, mem: mem, life: life })
        },
    }
}
fn end(k: Keep) -> u8 {
    let Keep { at, mem, life } = k;
    let page = loan_read(life) { |stable| let here = ref_from_ptr(read, at, stable); read(here) };
    let gone = loan_exclusive_read(life) { |ending| destroy(at, ending) };
    let all = erase_slot<Page>(gone);
    finalize_domain(life);
    deallocate(mem, all);
    page@no
}
fn small(n: usize) -> usize { n % usize(2) }
fn peek(a: Keep, b: Keep, n: usize) -> u8 {
    let Keep { at: pa, mem: ma, life: la } = a;
    let Keep { at: pb, mem: mb, life: lb } = b;
    let p = if (n < usize(2)) { pa } else { pb };
    let x = loan_read(la) { |s| let r = unchecked ref_from_ptr(read, p, s); read(r@no) };
    let ga = end(Keep { at: pa, mem: ma, life: la });
    let gb = end(Keep { at: pb, mem: mb, life: lb });
    x
}
export(c) fn go(x: u8, n: usize) -> usize {
    match open(x, u8(1)) {
        Empty => { usize(0) },
        Full(a) => { match open(u8(7), x) {
            Empty => { usize(end(a)) },
            Full(b) => { usize(peek(a, b, small(n))) },
        } },
    }
}
'''
V='''unchecked extern(c, good) fn e(good: u8) -> u8;
export(c) fn init(nonnull b: ref<write,Array<u8,2>>) -> unit { store(element(array_span(b), usize(0)), u8(4)); store(element(array_span(b), usize(1)), u8(0)) }
export(c) fn step(nonnull b: ref<write,Array<u8,2>>, x: u8) -> unit { store(element(array_span(b), usize(1)), x % u8(8)) }
export(c) fn at(nonnull b: ref<read,Array<u8,2>>) -> u8 {
    let t = Array<u8,8> { u8(3), u8(1), u8(4), u8(1), u8(5), u8(9), u8(2), u8(6) };
    let i = read(element(array_span(b), usize(0)));
    assert(i < u8(8));
    loan_read(t) { |q| read(element(array_span(q), usize(i))) }
}
export(c) fn look(nonnull a: ref<read,Array<u8,1>>, read: u8) -> u8 { e(read) % u8(16) }
fn first(k: usize) -> usize { assert(k < usize(8)); k }
fn then(k: usize) -> u8 {
    let t = Array<u8,8> { u8(3), u8(1), u8(4), u8(1), u8(5), u8(9), u8(2), u8(6) };
    loan_read(t) { |q| read(element(array_span(q), first(k))) }
}
export(c) fn both(x: u8) -> u8 { then(usize(x % u8(8))) }
'''
TEXT=dict(S=S,U=U,V=V)
# rows: function, guarantee, ground, needs, premises that have to appear
ROWS={'S':[('low','arithmetic','static','body:low',''),('high','arithmetic','static','body:high',''),('at','access','static','body:at mode','at:runtime'),('at','stop','runtime','body:at calls:at mode',''),
 ('pick','access','static','body:pick does:low sig:low',''),('level','stop','runtime','body:level promise:c_level sig:c_level mode','c_level:external'),('c_level','boundary','external','promise:c_level sig:c_level body:c_level',''),
 ('sum','arithmetic','static','body:sum',''),('sum','stop','unverified','body:sum',''),('sum','answer','author','body:sum proof:sum',''),
 ('go','arithmetic','static','body:go sig:at sig:pick sig:level sig:sum','')],
 'V':[('init','access','static','body:init sig:init',''),('init','boundary','external','sig:init',''),('step','arithmetic','static','body:step',''),('at','boundary','external','sig:at',''),('at','stop','runtime','body:at does:init does:step mode',''),
  ('at','access','static','body:at mode','at:runtime'),('e','boundary','external','sig:e promise:e',''),('look','boundary','external','sig:look',''),('look','arithmetic','static','body:look sig:e',''),('first','stop','runtime','body:first calls:first mode',''),('then','access','static','body:then does:first mode','first:runtime'),('both','arithmetic','static','body:both','')],
 'U':[('open','release','static','body:open type:Page type:Keep type:Slot',''),('end','access','static','body:end type:Page type:Keep',''),('end','release','static','body:end type:Page type:Keep',''),('small','arithmetic','static','body:small',''),
 ('peek','access','author','body:peek calls:peek type:Page type:Keep',''),('peek','release','static','body:peek does:end sig:end type:Page type:Keep','peek:author'),('go','release','static','body:go does:end does:peek sig:open sig:end sig:peek type:Slot type:Keep','peek:author')]}
# with --contracts=assume nothing holds after an assert that is false: a static row needs also what makes the asserts true that run before it
ASSUME={('S','at','access'):'calls:at',('S','pick','access'):'calls:at',('S','go','arithmetic'):'calls:at promise:c_level sig:c_level',('V','at','access'):'does:init does:step',('V','then','access'):'calls:first body:first'}
# edits: name, class, unit, [(old, new)], altered parts, accepted afterwards (ok|no), answers of go (same|other|-), names after
def ren(t,*p):
    for i,(a,b) in enumerate(p): t=re.sub(rf'\b{a}\b',f'__{i}__',t)
    for i,(a,b) in enumerate(p): t=t.replace(f'__{i}__',b)
    return t
def infn(t,f,g):   # apply g to the text of one function
    i=re.search(rf'^(export\(c\) |unchecked extern\(c\) )?fn {f}\(',t,re.M).start(); m=re.search(r'\n(?=(export|fn|struct|sum|unchecked) ?)',t[i+1:]); j=i+1+m.start() if m else len(t)
    return t[:i]+g(t[i:j])+t[j:]
def sub(*p):
    def go(t):
        for a,b in p:
            assert t.count(a)==1,(a,t.count(a)); t=t.replace(a,b)
        return t
    return go
def swapfn(a,b):
    def go(t):
        fs=re.split(r'\n(?=(?:export|fn|struct|sum|unchecked)\b)',t.rstrip('\n')); i=[k for k,x in enumerate(fs) if x.startswith(f'fn {a}(')][0]; j=[k for k,x in enumerate(fs) if x.startswith(f'fn {b}(')][0]; fs[i],fs[j]=fs[j],fs[i]; return '\n'.join(fs)+'\n'
    return go
E=[]
def e(name,cls,unit,do,alters,ok='ok',out='same',names=None,promise=None,proof=None,setting=None,both=None): E.append(dict(both=both or {},name=name,cls=cls,unit=unit,do=do,alters=set(alters.split()),ok=ok,out=out,names=names or {},promise=promise,proof=proof,setting=setting))
I='implementation'; K='contract'; G='tool'; P='proof'; N='unrelated'; AT='loan_read(t) { |q| read(element(array_span(q), a)) }'
e('low-smaller',I,'S',sub(('x % u8(8)','x % u8(4)')),'body:low does:low calls:at',out='other')
e('low-wider',I,'S',sub(('x % u8(8)','x % u8(16)')),'body:low does:low calls:at','no','-')
e('low-shifted',I,'S',sub(('x % u8(8)','u8(7) - x % u8(8)')),'body:low does:low calls:at',out='other')
e('low-same-answer',I,'S',sub(('x % u8(8)','let y = x % u8(8); y')),'body:low')
e('low-constant',I,'S',sub(('x % u8(8)','u8(3)')),'body:low does:low calls:at',out='other')
e('high-other',I,'S',sub(('x / u8(32)','x / u8(64)')),'body:high does:high',out='other')
e('at-tighter-assert',I,'S',sub(('assert(a < usize(8))','assert(a < usize(7))')),'body:at','ok','-')
e('at-looser-assert',I,'S',sub(('assert(a < usize(8))','assert(a < usize(9))')),'body:at','no','-')
e('at-assert-other-name',I,'S',sub(('assert(a < usize(8))','assert(b < usize(8))')),'body:at','no','-')
e('at-no-assert',I,'S',sub(('    assert(a < usize(8));\n','')),'body:at','no','-')
e('at-index-other',I,'S',sub((AT,AT.replace(', a)',', usize(7) - a)'))),'body:at does:at',out='other')
e('at-table',I,'S',sub(('u8(5), u8(9)','u8(9), u8(5)')),'body:at does:at',out='other')
e('at-assert-as-if',I,'S',sub(('    assert(a < usize(8));\n    '+AT,'    if (a < usize(8)) { '+AT+' } else { u8(0) }')),'body:at')
e('pick-shorter-table',I,'S',sub(('Array<u8,8> { u8(2), u8(7), u8(1), u8(8), u8(2), u8(8), u8(1), u8(8) }','Array<u8,7> { u8(2), u8(7), u8(1), u8(8), u8(2), u8(8), u8(1) }')),'body:pick','no','-')
e('pick-by-high',I,'S',sub(('usize(low(x)))) }','usize(high(x)))) }')),'body:pick does:pick',out='other')
e('level-no-assert',I,'S',sub((' assert(v < u8(8));','')),'body:level')
e('level-asks-other',I,'S',sub(('c_level(k); assert','c_level(u8(7) - k % u8(8)); assert')),'body:level does:level',out='other')
e('sum-one-more',I,'S',sub(('n % usize(9)','n % usize(10)')),'body:sum does:sum',out='other')
e('sum-not-ending',I,'S',sub(('continue(i + usize(1), s + i)','continue(i, s)')),'body:sum does:sum','ok','-')
e('sum-first-two',I,'S',sub(('s + i)','s + usize(1))')),'body:sum does:sum',out='other')
e('sum-same-answer',I,'S',sub(('if (s > usize(100))','if (s > usize(200))')),'body:sum')
e('go-other-argument',I,'S',sub(('at(usize(low(x)), n)','at(usize(high(x)), n)')),'body:go calls:at',out='other')
e('go-arguments-swapped',I,'S',sub(('at(usize(low(x)), n)','at(n, usize(low(x)))')),'body:go calls:at','ok','-')
e('go-raw-argument',I,'S',sub(('at(usize(low(x)), n)','at(usize(x), n)')),'body:go calls:at','ok','-')
e('open-other-value',I,'U',sub(('Page { no: v, tag: w }','Page { no: w, tag: v }')),'body:open does:open',out='other')
e('open-leaks',I,'U',sub(('Slot::Full(Keep { at: at, mem: mem, life: life })','Slot::Empty')),'body:open does:open','no','-')
e('end-other-field',I,'U',sub(('    page@no\n}','    page@tag\n}')),'body:end does:end','ok','-')
e('end-no-release',I,'U',sub(('    deallocate(mem, all);\n','')),'body:end does:end','no','-')
e('end-read-late',I,'U',sub(('    page@no\n}','    let late = loan_read(life) { |z| let h = ref_from_ptr(read, at, z); read(h@no) };\n    late\n}')),'body:end does:end','no','-')
e('small-wider',I,'U',sub(('n % usize(2)','n % usize(3)')),'body:small does:small calls:peek','ok','-')
e('small-same-answer',I,'U',sub(('n % usize(2)','let y = n % usize(2); y')),'body:small')
e('peek-condition',I,'U',sub(('n < usize(2)','n < usize(1)')),'body:peek does:peek','ok','-')
e('peek-arms-swapped',I,'U',sub(('{ pa } else { pb }','{ pb } else { pa }')),'body:peek does:peek','ok','-')
e('peek-domain',I,'U',sub(('loan_read(la) { |s| let r','loan_read(lb) { |s| let r')),'body:peek does:peek','ok','-')
e('peek-write',I,'U',sub(('read(r@no) };','let v = read(r@no); v };')),'body:peek')
e('go-raw-choice',I,'U',sub(('small(n)','n')),'body:go calls:peek','ok','-')
e('go-order',I,'U',sub(('peek(a, b, small(n))','peek(b, a, small(n))')),'body:go calls:peek',out='other')
e('go-forgets',I,'U',sub(('{ usize(end(a)) }','{ usize(0) }')),'body:go','no','-')
# contracts: signatures, types, promises of C.  Names of parameters swapped only in the head: the body is the same text and means another thing.
e('at-head-names-swapped',K,'S',sub(('fn at(a: usize, b: usize)','fn at(b: usize, a: usize)')),'body:at sig:at calls:at does:at','ok','-')
e('open-head-names-swapped',K,'U',sub(('fn open(v: u8, w: u8)','fn open(w: u8, v: u8)')),'body:open sig:open does:open',out='other')
e('peek-head-names-swapped',K,'U',sub(('fn peek(a: Keep, b: Keep,','fn peek(b: Keep, a: Keep,')),'body:peek sig:peek calls:peek does:peek',out='other')
e('sum-head-wider-result',K,'S',lambda t:infn(t,'level',lambda f:f.replace('-> u8','-> u16').replace('; v }','; u16(v) }')),'body:level sig:level')
e('at-more-parameters',K,'S',sub(('fn at(a: usize, b: usize)','fn at(a: usize, b: usize, c: u8)'),('at(usize(low(x)), n)','at(usize(low(x)), n, x)')),'body:at sig:at calls:at body:go')
e('page-fields-swapped',K,'U',sub(('{ no: u8, tag: u8 }','{ tag: u8, no: u8 }')),'type:Page')
e('page-field-names-in-type-and-open',K,'U',sub(('{ no: u8, tag: u8 }','{ no: u8, tag: u16 }'),('tag: w }','tag: u16(w) }')),'type:Page body:open')
e('slot-one-more',K,'U',sub(('sum Slot { Empty, Full(Keep), }','sum Slot { Empty, Full(Keep), Other, }')),'type:Slot','no','-')
e('promise-wider',K,'S',None,'promise:c_level',promise='c_level: for every k the answer is below 9\ne: for every value the answer is that value\n')
e('promise-gone',K,'S',None,'promise:c_level',promise='')
e('promise-other-range',K,'S',None,'promise:c_level',promise='c_level: for every k below 4 the answer is below 8\ne: for every value the answer is that value\n')
e('extern-other-type',K,'S',sub(('fn c_level(k: u8) -> u8','fn c_level(k: u16) -> u8'),('c_level(k); assert','c_level(u16(k)); assert')),'sig:c_level body:level promise:c_level')
e('extern-effect',K,'S',sub(('unchecked extern(c) fn','unchecked extern(c, c_level_2) fn')),'sig:c_level promise:c_level','ok','-')
# the tool and its settings
e('newer-compiler',G,'S',None,'tool',setting='newlangc 0.7.1 sha256 b00b\ncontracts=check\ngcc 14.2\n')
e('newer-compiler',G,'U',None,'tool',setting='newlangc 0.7.1 sha256 b00b\ncontracts=check\ngcc 14.2\n')
e('same-version-other-binary',G,'S',None,'tool',setting='newlangc 0.7.0 sha256 cafe\ncontracts=check\ngcc 14.2\n')
e('contracts-assume',G,'S',None,'mode',setting='newlangc 0.7.0 sha256 a11a\ncontracts=assume\ngcc 14.2\n')
# proofs left behind
e('proof-body-changed',P,'S',sub(('let m = n % usize(9);','let m = n % usize(8);')),'body:sum does:sum',out='other')
e('proof-other-claim',P,'S',None,'proof:sum',proof='sum: for every n the answer is below 40\n')
e('proof-gone',P,'S',None,'proof:sum',proof='')
e('proof-of-other-function-renamed',P,'S',lambda t:ren(t,('sum','add')),'proof:sum',names={'sum':'add'})
# unrelated
for u,fs in(('S',('low','high','at','pick','level','sum','go')),('U',('open','end','small','peek','go'))):
    e('nothing',N,u,lambda t:t,''); e('comment-at-top',N,u,lambda t:'// assert(a < usize(8)); the whole unit\n\n'+t,''); e('blank-lines',N,u,lambda t:t.replace('\n','\n\n'),''); e('wider-indent',N,u,lambda t:t.replace('    ','\t'),'')
    e('function-added-last',N,u,lambda t:t+'fn spare(x: u8) -> u8 { x / u8(3) }\n',''); e('function-added-first',N,u,lambda t:'fn spare(x: u8) -> u8 { x / u8(3) }\n'+t,'')
    for f in fs: e('comment-in-'+f,N,u,(lambda f:lambda t:infn(t,f,lambda x:x.replace('{','{ // n % usize(2) was here\n',1)))(f),'')
for a,b,u in(('low','high','S'),('at','pick','S'),('open','small','U')): e(f'order-{a}-{b}',N,u,swapfn(a,b),'')
for f,u,p in(('at','S',(('q','w'),)),('at','S',(('t','table'),)),('sum','S',(('i','k'),)),('sum','S',(('i','s'),('s','i'))),('level','S',(('v','z'),)),('peek','U',(('pa','pz'),('pb','pa'))),('end','U',(('page','sheet'),))): e(f'local-{f}-'+'-'.join(b for _,b in p),N,u,(lambda f,p:lambda t:infn(t,f,lambda x:ren(x,*p)))(f,p),'')
for f,u,p in(('low','S',(('x','y'),)),('at','S',(('a','b'),('b','a'))),('sum','S',(('n','count'),)),('small','U',(('n','m'),)),('open','U',(('v','w'),('w','v')))): e(f'parameter-{f}-'+'-'.join(b for _,b in p),N,u,(lambda f,p:lambda t:infn(t,f,lambda x:ren(x,*p)))(f,p),'')
e('function-renamed-pick',N,'S',lambda t:ren(t,('pick','choose')),'',names={'pick':'choose'}); e('function-renamed-small',N,'U',lambda t:ren(t,('small','tiny')),'',names={'small':'tiny'}); e('type-renamed',N,'U',lambda t:ren(t,('Page','Leaf')),'')
# two functions change names and the callers do not: every caller's text is the same and means another thing
e('names-exchanged',I,'S',lambda t:infn(infn(t,'low',lambda x:x.replace('fn low','fn HIGH')),'high',lambda x:x.replace('fn high','fn low')).replace('fn HIGH','fn high'),'body:low body:high does:low does:high calls:at',out='other')
BASE=dict(promise='c_level: for every k the answer is below 8\ne: for every value the answer is that value\n',proof='sum: for every n the answer is m*(m-1)/2 with m = n % 9\n',setting='newlangc 0.7.0 sha256 a11a\ncontracts=check\ngcc 14.2\n')
def noise(t): return '// moved\n\n'+(infn(t,'go',lambda x:ren(x,('n','turns'))) if ' go(' in t else t).replace('\n','\n  ').rstrip()+'\nfn spare(x: u8) -> u8 { x / u8(3) }\n'
AS=dict(setting=BASE['setting'].replace('=check','=assume'))
for x in [x for x in E if x['unit']=='S' and x['cls'] in(I,K) and x['name'] in('low-smaller','low-shifted','low-constant','at-index-other','level-asks-other','go-other-argument','go-arguments-swapped','go-raw-argument','at-head-names-swapped','promise-wider','promise-gone','high-other','sum-one-more')]: E.append({**x,'name':'2.assume.'+x['name'],'both':AS})
def more(name,cls,do,alters,modes=(None,AS),**k):
    for b in modes: e('2.'+('assume.' if b else '')+name,cls,k.pop('unit','V') if 0 else k.get('unit','V'),do,alters,both=b,**{a:v for a,v in k.items() if a!='unit'})
B0='usize(0)), u8(4))'; B1='usize(1)), x % u8(8))'
more('init-other-good',I,sub((B0,'usize(0)), u8(5))')),'body:init does:init',out='other'); more('init-too-big',I,sub((B0,'usize(0)), u8(40))')),'body:init does:init',out='-')
more('step-writes-the-index',I,sub((B1,'usize(0)), x % u8(8))')),'body:step does:step',out='other'); more('step-writes-the-index-raw',I,sub((B1,'usize(0)), x)')),'body:step does:step',out='-')
more('entry-added',I,lambda t:t+'export(c) fn poke(nonnull b: ref<write,Array<u8,2>>, x: u8) -> unit { store(element(array_span(b), usize(0)), x) }\n','does:init')
more('both-raw',I,sub(('then(usize(x % u8(8)))','then(usize(x))')),'body:both calls:first',out='-')
more('first-assert-tighter',I,sub(('assert(k < usize(8))','assert(k < usize(7))')),'body:first',out='-')
more('extern-symbol-and-name',K,sub(('(c, good) fn e(good: u8)','(c, evil) fn e(evil: u8)')),'sig:e promise:e',out='other')
more('ref-read-to-write-and-name',K,sub(('ref<read,Array<u8,1>>, read: u8) -> u8 { e(read)','ref<write,Array<u8,1>>, write: u8) -> u8 { e(write)')),'sig:look')
more('promise-for-neither',K,None,'promise:e',both=None,modes=(None,)) if 0 else e('2.promise-for-neither',K,'V',None,'promise:e',both=dict(promise=None)); e('2.promise-for-neither',K,'S',None,'promise:c_level',both=dict(promise=None))
for u in 'SUV': e('2.other-c-compiler',G,u,None,'tool',setting=BASE['setting'].replace('gcc 14.2','gcc 15.1'))
more('comment-at-top',N,lambda t:'// assert(i < u8(8))\n'+t,''); more('order-init-step',N,lambda t:(lambda a,b:t.replace(a,'@').replace(b,a).replace('@',b))(body(t,'init'),body(t,'step')),''); more('local-at-j',N,lambda t:infn(t,'at',lambda x:ren(x,('i','j'))),''); more('parameter-step-v',N,lambda t:infn(t,'step',lambda x:ren(x,('x','v'))),''); more('function-added',N,lambda t:t+'fn spare(x: u8) -> u8 { x / u8(3) }\n','')
def pairs():
    for x in E:
        b=TEXT[x['unit']]; BB={**BASE,**x['both']}; a=x['do'](b) if x['do'] else b
        for z in(0,1) if x['cls']!=N else (0,):   # once more with unrelated edits at the same time, which must not hide it
            yield f"{x['unit']}.{x['cls']}.{x['name']}"+('.with-noise' if z else ''),x,dict(unit=b,**BB),dict(unit=noise(a) if z else a,**{k:BB[k] if x[k] is None else x[k] for k in BASE})
assume=lambda x:'assume' in (x['both'].get('setting') or '')
def must(x,r): n=set(r[3].split())|(set(ASSUME.get((x['unit'],r[0],r[1]),'').split()) if assume(x) else set())|({'tool'} if r[2]=='static' else set()); return bool(n&x['alters'])
FILES=dict(unit='unit.nl',promise='promises.txt',proof='proofs.txt',setting='setting.txt')
def expect(x): return [dict(function=x['names'].get(r[0],r[0]),before=r[0],guarantee=r[1],ground='author' if r[2]=='runtime' and assume(x) else r[2],must_not_continue=must(x,r),premises=[] if x['name']=='at-assert-as-if' else [p.replace('runtime','author') if assume(x) else p for p in r[4].split()]) for r in ROWS[x['unit']]]
def judge(A):
    """A: pair -> list of (function, guarantee, ground, answer, premises)"""
    C=collections.defaultdict(collections.Counter); bad=[]; why=collections.Counter()
    for n,x,_,_ in pairs():
        c=C[x['cls']]; c['pairs']+=1
        for r in expect(x):
            g=[a for a in A.get(n,[]) if a[:3]==(r['function'],r['guarantee'],r['ground'])]; c['rows']+=1
            if not g: c['missing row']+=1; continue
            if any(p not in a[4].split(',') for a in g for p in r['premises']): c['premise not shown']+=1
            if r['must_not_continue']:
                c['must not continue']+=1
                if any(a[3]=='continues' for a in g): c['WRONG continues']+=1; bad.append((n,r['before'],r['guarantee']))
                elif all(a[3]=='reestablished' for a in g): c['by machine alone']+=1
            else:
                c['may continue']+=1
                if any(a[3]!='continues' for a in g):
                    c['not needed']+=1; why[x['name'],r['guarantee'],r['ground'],g[0][3]]+=1
                    if all(a[3] in('continues','reestablished') for a in g): c['not needed, by machine']+=1
    K=('pairs','rows','missing row','premise not shown','must not continue','WRONG continues','by machine alone','may continue','not needed','not needed, by machine'); print('| change | '+' | '.join(K)+' |\n'+'| --- '*(len(K)+1)+'|')
    for c in(I,K_,G,P,N): print(f'| {c} | '+' | '.join(str(C[c][k]) for k in K)+' |')
    print('WRONG continues:',len(bad),bad[:6]); return bad,why
K_=K
def body(t,f):
    m=re.search(rf'^(?:export\(c\) |unchecked extern\(c\) )?fn {f}\(',t,re.M)
    if not m: return None
    i=m.start(); z=re.search(r'\n(?=(export|fn|struct|sum|unchecked) ?)',t[i+1:]); return t[i:i+1+z.start() if z else len(t)]
line=lambda t,f:next((i for i,l in enumerate(t.split('\n')) if f'fn {f}(' in l),-1)
def check(c):
    c=os.path.abspath(c); HV='#include <stdio.h>\n#include "l.h"\nunsigned char good(unsigned char g){return g;}\nunsigned char evil(unsigned char g){return g^1;}\nint main(void){for(int x=0;x<256;x++){unsigned char b[2],a[1]={1};init(b);step(b,(unsigned char)x);printf("%d %d %d %d\\n",b[1],at(b),look(a,(unsigned char)x),both((unsigned char)x));}}\n'; H='#include <stdio.h>\n#include "l.h"\nunsigned char c_level(unsigned char k){return k&7;}\nint main(void){for(int x=0;x<256;x++)for(int n=0;n<21;n++)printf("%zu\\n",go((unsigned char)x,(size_t)n));}\n'
    def one(j):
        n,x,b,a=j
        with tempfile.TemporaryDirectory() as d:
            d=pathlib.Path(d); (d/'a.nl').write_text(a['unit']); ty='unsigned short' if 'k: u16' in a['unit'] else 'unsigned char'; (d/'h.h').write_text(f'#ifndef H\n#define H\nunsigned char c_level({ty} k);\nunsigned char c_level_2({ty} k);\nunsigned char good(unsigned char g);\nunsigned char evil(unsigned char g);\n#endif\n'); p=subprocess.run([c,'--emit-c-library','l','a.nl',*(['--c-header','h.h'] if x['unit'] in 'SV' else [])],cwd=d,capture_output=True,text=True); got='ok' if p.returncode==0 else 'no'; o='-'
            if got=='ok' and x['out']!='-':
                (d/'m.c').write_text(HV if x['unit']=='V' else H.replace('unsigned char k)','unsigned short k)') if 'k: u16' in a['unit'] else H); q=subprocess.run('cc -O1 -w -I. $(ls *.c) -o m && ./m',shell=True,cwd=d,capture_output=True,text=True); o=hashlib.sha256(q.stdout.encode()).hexdigest() if q.returncode==0 and q.stdout else 'FAILED '+q.stderr[:300]
            return n,x,got,o,p.stderr[:130].replace('\n',' ')
    R=[*ThreadPoolExecutor(4).map(one,pairs())]; base={r[1]['unit']:r[3] for r in R if r[1]['name'] in('nothing','2.comment-at-top')}; k=0
    if any('FAILED' in v for v in base.values()): sys.exit('the unit itself does not run: is gcc 14 first in PATH?')
    for n,x,got,o,t in R:
        s=x['out'] if x['out']=='-' or x['ok']=='no' else 'FAILED' if 'FAILED' in o else 'same' if o==base[x['unit']] else 'other'
        if got!=x['ok'] or s!=x['out']: k+=1; print('NOT AS SAID',n,'said',x['ok'],x['out'],'got',got,s,t,o if s=='FAILED' else '')
    print('pairs',len(R),'not as said',k,'base runs',{u:v[:8] for u,v in base.items()})
if __name__=='__main__':
    A=sys.argv[1:]; L=list(pairs()); T=''.join(json.dumps([n,b,a,expect(x)],sort_keys=True) for n,x,b,a in L); print('pairs',len(L),dict(collections.Counter(x['cls'] for _,x,_,_ in L)),'sha256',hashlib.sha256(T.encode()).hexdigest())
    if A[:1]==['--check']: check(A[1])
    elif A[:1]==['--write']:
        for n,x,b,a in L:
            for s,v in(('before',b),('after',a)):
                d=pathlib.Path(A[1])/n/s; d.mkdir(parents=True,exist_ok=True)
                for k,f in FILES.items(): (d/f).write_text(v[k]) if v[k] is not None else None
    elif A[:1]==['--judge']:
        D=collections.defaultdict(list)
        for l in open(A[1]): t=(l.rstrip('\n').split('\t')+['']*6)[:6]; D[t[0]].append((t[1],t[2],t[3],t[4],t[5]))
        _,why=judge(D); print('not needed, most often:',*why.most_common(25),sep='\n  ')
    elif A[:1]==['--dummies']:
        def tool(f): return {n:[(r['function'],r['guarantee'],r['ground'],f(x,r,b,a),','.join(r['premises'])) for r in expect(x)] for n,x,b,a in L}
        same=lambda q:lambda x,r,b,a:'continues' if q(x,r,b,a) else 'expired'
        for t,f in(('says always that it continues',same(lambda *_:1)),('says always that it expired',same(lambda *_:0)),('the unit has the same text',same(lambda x,r,b,a:b==a)),
          ('the function has the same text',same(lambda x,r,b,a:body(b['unit'],r['before'])==body(a['unit'],r['function']))),('the line numbers are the same',same(lambda x,r,b,a:line(b['unit'],r['before'])==line(a['unit'],r['function'])))): print('\n'+t); judge(tool(f))
