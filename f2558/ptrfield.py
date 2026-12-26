# 数の欄や欄の欄を指すポインタを、作る場所×運び方×使い方で総当たりする（PR 2563 の 6c182a15）。受理したら必ずCにして、ASan と -O3 で動かす。
#   python3 ptrfield.py newlangc…    !!! は、Cにならない、動かして異常、持ち主が消えた後の読みの受理
import sys,subprocess,tempfile,itertools,collections,re
from concurrent.futures import ThreadPoolExecutor
D='''struct Q { x: u8, y: u16 }
struct P { a: u8, q: Q, b: bool }
fn mk()->P { P{a:u8(5),q:Q{x:u8(6),y:u16(700)},b:true} }
fn idp(p: ptr<u8>)->ptr<u8> { p }
fn to(r: ref<read,u8>)->ptr<u8> { ptr_from_ref(r) }
fn pick(c: bool, p: ptr<u8>, q: ptr<u8>)->ptr<u8> { if (c) { p } else { q } }
fn rd(r: ref<read,u8>)->u8 { read(r) }
'''
MAKE={'欄':('w@a',5),'欄の欄':('let q = w@q; q@x',6)}
CARRY={'そのまま':'z','関数':'idp(z)','腕':'if (c) { z } else { z }','選ぶ':'pick(c, z, z)','くり返し':'loop (i = usize(0), k = z) { if (i < usize(3)) { continue(i + usize(1), k); } else { break k; } }','Option':'{ let o = Option<ptr<u8>>::Some(z); match o { None => { z }, Some(t) => { t }, } }'}
def progs():
    for (mn,(m,v)),(cn,c),via,ln in itertools.product(MAKE.items(),CARRY.items(),('直接','関数で'),('loan_read','loan_write')):
        *pre,last=m.split('; '); pre=''.join(x+'; ' for x in pre); mk=f'{pre}{"to" if via=="関数で" else "ptr_from_ref"}({last})'
        for use,dead in (('unit',False),('let o = loan_read_ptr(k) { |r| rd(r) }; assert(o == u8(%d))'%v,False)):
            u=use+('' if use=='unit' else '; unit')
            yield f'{mn}/{cn}/{via}/{ln}/{"使わない" if use=="unit" else "読む"}',D+f'fn go(c: bool)->unit {{ let v = mk(); let z = {ln}(v) {{ |w| {mk} }}; let k = {c}; {u} }}\nfn main()->unit {{ go(true); go(false); unit }}\n',False
            yield f'{mn}/{cn}/{via}/{ln}/消えた後{"使わない" if use=="unit" else "読む"}',D+f'fn go(c: bool)->unit {{ let k = {{ let v = mk(); let z = {ln}(v) {{ |w| {mk} }}; {c} }}; {u} }}\nfn main()->unit {{ go(true); go(false); unit }}\n',use!='unit'
def run(k,n,t,dead):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t); q=subprocess.run([k,'--check',d+'/i.nl'],capture_output=True,text=True)
        if q.returncode: return n,(re.search(r'\[([\w-]+)\]',q.stderr) or [0,'CRASH'])[1]
        if dead: return n,'!!! 消えた後の読みを受理'
        q=subprocess.run([k,'--emit-c17-to',d+'/o.c',d+'/i.nl'],capture_output=True,text=True)
        if q.returncode: return n,'!!! Cにならない'
        for cc,f in(('gcc-14',['-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all']),('gcc-14',['-O3']),('clang',['-O3'])):
            q=subprocess.run([cc,'-std=c17','-Wall','-Wextra','-Werror','-Wno-unused',*f,d+'/o.c','-o',d+'/x'],capture_output=True,text=True)
            if q.returncode: return n,'!!! 組み立て '+(re.findall('error: .*',q.stderr) or [q.stderr[:80]])[0][:80]
            q=subprocess.run([d+'/x'],capture_output=True,text=True)
            if q.returncode: return n,'!!! 動かして異常 '+cc+f[0]+q.stderr[:80]
        return n,'OK'
for k in sys.argv[1:]:
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda a:run(k,*a),progs()))
    print(k,collections.Counter(r for _,r in R)); G={}
    for n,r in R:
        if r!='OK': G.setdefault(r,[]).append(n)
    for r,n in G.items(): print('  ',r,len(n),n[:3])
