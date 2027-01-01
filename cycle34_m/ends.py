"""受け取った持ち主を終わらせる関数の要約への反例探し（#2596、1b・2・3）。ends.py NEWLANGC... """
import sys,os,subprocess,json,re
P='''struct Node { next: Option<ptr<Node>>, v: u8 }
struct O { at: ptr<Node>, mem: Allocation, life: LifetimeDomain }
'''
TAKE='let O { at, mem, life } = o; '
W='loan_read(d) { |s| let r = ref_from_ptr(read, at, s); match read(r@next) { None => { unit }, Some(q) => { let t = ref_from_ptr(write, q, s); store(t@v, u8(200)) }, } }; '
R=W.replace('store(t@v, u8(200))','let z = read(t@v); unit')
KILL='let e = loan_exclusive_read(life) { |z| destroy(at, z) }; finalize_domain(life); deallocate(mem, erase_slot<Node>(e)); '
# x（値3）は外のDomain d の下。o の根も d の下か、自分の Domain の下。
def go(f,call,add,inner='life'):
    return P+f+'''
export(c) fn go() -> u8 { match try_allocate_one<Node>() { None => { u8(0) }, Some(g) => { match try_allocate_one<Node>() { None => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); u8(0) }, Some(h) => {
 let life = lifetime_domain(); let d = lifetime_domain();
 let OneBacking { allocation: am, raw: aw } = g; let OneBacking { allocation: xm, raw: xw } = h; let xs = into_slot<Node>(xw); let as = into_slot<Node>(aw);
 let x = loan_read(d) { |s| initialize(xs, Node { next: Option<ptr<Node>>::None, v: u8(3) }, s) };
 let at = loan_read(life) { |s| initialize(as, Node { next: Option<ptr<Node>>::Some(x), v: u8(1) }, s) };
 let o = O { at: at, mem: am, life: life }; '''+call+''' let v = loan_read(d) { |s| let r = ref_from_ptr(read, x, s); read(r@v) };
 let ex = loan_exclusive_read(d) { |z| destroy(x, z) }; finalize_domain(d); deallocate(xm, erase_slot<Node>(ex)); v + u8('''+str(add)+''')
}, } }, } }
'''
s='d: ref<read,LifetimeDomain>'; W2=W.replace('loan_read(d) { |s| let r = ref_from_ptr(read, at, s);','let nx = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@next) }; match nx {').replace('match read(r@next) {','') 
def W_(act): return 'let nx = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@next) }; match nx { None => { unit }, Some(q) => { let t = ref_from_ptr(write, q, d); '+act+' }, }; '
C='let q = loan_read(d) { |s| close(o, s) };'
L=[('終えるだけ','良',go('fn close(o: O, '+s+') -> u8 { '+TAKE+KILL+'u8(0) }',C,250)),
('中のlinkの先へ書いて終える','悪',go('fn close(o: O, '+s+') -> u8 { '+TAKE+W_('store(t@v, u8(200))')+KILL+'u8(0) }',C,250)),
('中のlinkの先へ書いて終える（値は別に使わない）','良',go('fn close(o: O, '+s+') -> u8 { '+TAKE+W_('store(t@v, u8(200))')+KILL+'u8(0) }',C,0)),
('中のlinkの先を読んで終える','良',go('fn close(o: O, '+s+') -> u8 { '+TAKE+W_('let z = read(t@v); unit')+KILL+'u8(0) }',C,250)),
('補助の関数で先へ書く','悪',go('fn put(o: ptr<Node>, d: ref<read,LifetimeDomain>) -> unit { let t = ref_from_ptr(write, o, d); store(t@v, u8(200)) }\nfn close(o: O, '+s+') -> u8 { '+TAKE+W_('put(q, d)')+KILL+'u8(0) }',C,250)),
('片方の道だけ先へ書く','悪',go('fn close(o: O, c: bool, '+s+') -> u8 { '+TAKE+'if (c) { '+W_('store(t@v, u8(200))').rstrip().rstrip(';')+' } else { unit }; '+KILL+'u8(0) }',C.replace('close(o, s)','close(o, true, s)'),250)),
('別の ptr の先へも書く','悪',go('fn close(o: O, p: ptr<Node>, '+s+') -> u8 { '+TAKE+'let t = ref_from_ptr(write, p, d); store(t@v, u8(200)); '+KILL+'u8(0) }',C.replace('close(o, s)','close(o, x, s)'),250)),
('終えた後に使う','悪',go('fn close(o: O, '+s+') -> u8 { '+TAKE+KILL+'u8(0) }',C+' let w = loan_read(d) { |s| let r = ref_from_ptr(read, at, s); read(r@v) };',0)),
('正常に戻らない道がある','良',go('fn close(o: O, '+s+') -> u8 { '+TAKE+'let n = u8(1); '+KILL+'u8(0) }',C,250)),
('ref なし 終えるだけ','良',go('fn close(o: O) -> u8 { '+TAKE+KILL+'u8(0) }','let q = close(o);',250)),
('ref なし 値を読んで終える','良',go('fn close(o: O) -> u8 { '+TAKE+'let n = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@v) }; '+KILL+'n }','let q = close(o);',250)),
('ref なし 普通の場所へも書く','悪',go('fn close(o: O, k: ref<write,u8>) -> u8 { '+TAKE+'store(k, u8(200)); '+KILL+'u8(0) }','let n = u8(1); let q = loan_write(n) { |k| close(o, k) }; let n2 = n + u8(100);',0)),
('ref なし 普通の場所は書かない','良',go('fn close(o: O, k: ref<read,u8>) -> u8 { '+TAKE+KILL+'read(k) }','let n = u8(1); let q = loan_read(n) { |k| close(o, k) }; let n2 = n + u8(100);',0)),
('ref なし 終えた後に使う','悪',go('fn close(o: O) -> u8 { '+TAKE+KILL+'u8(0) }','let q = close(o); let w = loan_read(d) { |s| let r = ref_from_ptr(read, at, s); read(r@v) };',0)),
('ref なし 先のlinkの先を、自分のDomainで読む','悪',go('fn close(o: O) -> u8 { '+TAKE+'let n = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); match read(r@next) { None => { u8(0) }, Some(y) => { let t = ref_from_ptr(read, y, s); read(t@v) }, } }; '+KILL+'n }','let q = close(o);',0)),
('ref なし linkの先が、もう終わっている','悪',go('fn close(o: O) -> u8 { '+TAKE+'let n = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); match read(r@next) { None => { u8(0) }, Some(y) => { let t = ref_from_ptr(read, y, s); read(t@v) }, } }; '+KILL+'n }','',0).replace(' let v = loan_read(d) { |s| let r = ref_from_ptr(read, x, s); read(r@v) };',' let v = u8(0);').replace('v + u8(0)','close(o)')),
('ref なし linkの先へ、自分のDomainで書く','悪',go('fn close(o: O) -> u8 { '+TAKE+'loan_read(life) { |s| let r = ref_from_ptr(read, at, s); match read(r@next) { None => { unit }, Some(y) => { let t = ref_from_ptr(write, y, s); store(t@v, u8(200)) }, } }; '+KILL+'u8(0) }','let q = close(o);',250)),
('ref なし linkの先が、同じDomainで生きている','悪',go('fn close(o: O) -> u8 { '+TAKE+'let n = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); match read(r@next) { None => { u8(0) }, Some(y) => { let t = ref_from_ptr(read, y, s); read(t@v) }, } }; '+KILL+'n }','let q = close(o);',0).replace('loan_read(d)','loan_read(life)').replace('exclusive_read(d)','exclusive_read(life)').replace('finalize_domain(d); deallocate(xm','deallocate(xm').replace('let d = lifetime_domain();','')),
] # linkの無い型。引数の別の ptr と、中身そのものが ptr の根
def plain(f,close,root='Node',init='Node { v: u8(1) }',own='at: ptr<Node>'):
    t=go(f,'',0).replace('struct Node { next: Option<ptr<Node>>, v: u8 }','struct Node { v: u8 }').replace('at: ptr<Node>',own).replace('Node { next: Option<ptr<Node>>::None, v: u8(3) }','Node { v: u8(3) }').replace('Node { next: Option<ptr<Node>>::Some(x), v: u8(1) }',init).replace(' let v = loan_read(d) { |s| let r = ref_from_ptr(read, x, s); read(r@v) };',' let v = u8(0);').replace('v + u8(0)',close)
    return t.replace('try_allocate_one<Node>() { None => { u8(0) }',f'try_allocate_one<{root}>() {{ None => {{ u8(0) }}').replace('into_slot<Node>(aw)',f'into_slot<{root}>(aw)').replace('deallocate(mem, erase_slot<Node>(e))',f'deallocate(mem, erase_slot<{root}>(e))')
Y='let n = loan_read(life) { |s| let t = ref_from_ptr(read, y, s); read(t@v) }; '
L+=[('linkの無い型、終えるだけ','良',plain('fn close(o: O) -> u8 { '+TAKE+KILL+'u8(0) }','close(o)')),
('linkの無い型、引数の別の ptr の終わった先を読む','悪',plain('fn close(o: O, y: ptr<Node>) -> u8 { '+TAKE+Y+KILL+'n }','close(o, x)')),
('linkの無い型、引数の Option の ptr の終わった先を読む','悪',plain('fn close(o: O, z: Option<ptr<Node>>) -> u8 { '+TAKE+'let n = match z { None => { u8(0) }, Some(y) => { '+Y+'n }, }; '.replace('n }',"n }")+KILL+'n }','close(o, Option<ptr<Node>>::Some(x))')),
('中身が ptr の根、終えるだけ','良',plain('fn close(o: O) -> u8 { '+TAKE+KILL+'u8(0) }','close(o)','ptr<Node>','x','at: ptr<ptr<Node>>')),
('中身が ptr の根、終わった先を読む','悪',plain('fn close(o: O) -> u8 { '+TAKE+'let y = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r) }; '+Y+KILL+'n }','close(o)','ptr<Node>','x','at: ptr<ptr<Node>>')),
('中身が Option の ptr の根、終わった先を読む','悪',plain('fn close(o: O) -> u8 { '+TAKE+'let k = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r) }; let n = match k { None => { u8(0) }, Some(y) => { '+Y+'n }, }; '+KILL+'n }','close(o)','Option<ptr<Node>>','Option<ptr<Node>>::Some(x)','at: ptr<Option<ptr<Node>>>')),
]
bad=0
for N in sys.argv[1:]:
    print('#',N)
    for n,ok,t in L:
        open('/tmp/e.nl','w').write(t); r=[subprocess.run([N,*a,'/tmp/e.nl'],capture_output=True,text=True) for a in(['--check'],['--emit-c-library','/tmp/e'],['--audit-summaries'])]
        m=re.search(r'\[([A-Z0-9-]+)\]',r[0].stderr); d=[x['opened'] for l in r[2].stdout.split('\n') if l.startswith('{"definition":"go"') for x in[json.loads(l)]]; b=ok=='悪' and 0 in(r[0].returncode,r[1].returncode); bad+=b
        print('-',ok,n,'：','通る' if not r[0].returncode else m and m[1],'/','C' if not r[1].returncode else 'Cなし','/',d,'★誤受理' if b else '')
print('誤受理',bad)
