# 選ぶ関数の呼出しを、式を書けるいろいろな場所に置く。ASanつきの版でも流す。python3 place.py newlangc…
import sys,subprocess,re,itertools; sys.path.insert(0,'.'); from choose import *
D='''
fn drop1(x: OneBacking) -> unit { %s unit }
fn both(x: OneBacking, y: usize) -> unit { %s unit }
fn yb(y: usize, x: OneBacking) -> unit { %s unit }
fn idd(x: OneBacking) -> OneBacking { x }
fn len1(x: OneBacking) -> usize { %s usize(1) }
fn yes(x: OneBacking) -> bool { %s true }
fn some(x: OneBacking) -> Option<usize> { %s Option<usize>::Some(usize(2)) }
fn tail(k: bool, first: OneBacking, second: OneBacking) -> OneBacking { let y = choose(k, first, second); y }
struct Two { a: usize, b: usize }
fn see(x: usize) -> unit { unit }
fn add2(x: usize, y: usize) -> usize { if (x < usize(9)) { if (y < usize(9)) { x + y } else { x } } else { y } }
'''%((rel('x'),)*6)
K='choose(keep, first, second)'
E_={'drop1':f'drop1({K});','both1':f'both({K}, usize(1));','both-add':f'both({K}, add2(usize(1), usize(2)));','yb':f'yb(add2(usize(1), usize(3)), {K});','idd':f'drop1(idd({K}));','idd2':f'drop1(idd(idd({K})));',
'len':f'let z = len1({K});','lenlit':f'let z = usize(1) + len1({K});','field':f'let z = Two {{ a: len1({K}), b: usize(2) }};','field2':f'let z = Two {{ a: usize(2), b: len1({K}) }}; see(z@a);','if':f'if (yes({K})) {{ unit }} else {{ unit }};',
'ifv':f'let z = if (yes({K})) {{ usize(1) }} else {{ usize(2) }};','match':f'match some({K}) {{ None => {{ unit }}, Some(q) => {{ see(q) }}, }};','assert':f'assert(yes({K}));','sum':f'let z = Option<usize>::Some(len1({K}));','add2a':f'let z = add2(len1({K}), usize(3));','add2b':f'let z = add2(usize(3), len1({K}));',
'store':f'let w = usize(0); loan_write(w) {{ |r| store(r, usize(1)) }}; let z = len1({K});','store-in':f'let w = usize(0); let z = len1({K}); loan_write(w) {{ |r| store(r, z) }}; see(w);','arr':f'let z = Array<usize,2>{{len1({K}), usize(3)}};','block':f'let z = {{ let y = {K}; len1(y) }};','cmp':f'let z = len1({K}) < usize(3);','loopinit':f'loop (i = len1({K})) {{ break unit; }};','tail':'drop1(tail(keep, first, second));','destr':f'let OneBacking {{ allocation: p, raw: q }} = {K}; deallocate(p, q);',
'leak/bad':f'let y = {K};','again/bad':f'drop1({K}); drop1(first);','both-again/bad':f'both({K}, len1(second));','both-first/bad':f'both({K}, len1(first));','yb-first/bad':f'yb(len1(first), {K});','idd-again/bad':f'drop1(idd({K})); drop1(second);','if-again/bad':f'if (yes({K})) {{ drop1(first) }} else {{ unit }};','swap/bad':f'drop1({K}); if (keep) {{ drop1(first) }} else {{ drop1(second) }};','other/bad':f'drop1({K}); if (keep) {{ drop1(second) }} else {{ drop1(first) }};','noend/bad':f'idd({K});'}
for n,m in E_.items():
    r=[]
    for h in (N,N2):
        for k in sys.argv[1:]:
            q=subprocess.run([k,'/dev/stdin'],input=h+prog(good+D,m),capture_output=True,text=True); x=re.search(r'SUMMARY.*|runtime error.*',q.stderr); y=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); r.append('OK' if q.returncode==0 else x.group(0) if x else y.group(1) if y else str(q.returncode))
    print('!!!' if n.endswith('/bad') and 'OK' in r else '   ',n,r)
