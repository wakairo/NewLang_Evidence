"""The two programs that join the packet: which shapes of the same choice pass?"""
from conv import *
import sys
B=sys.argv[1]
t=conv(open('/tmp/m13/tests/p2199/fixtures/LT-same-true.nl').read())
i=t.index('let selected = if');j=t.index('let Packet{',i);
V={'as it is':t[i:j],
'both arms plain':'let selected = if (keep_first) { packet } else { packet };\n',
'no choice':'let selected = packet;\n',
'known false':t[i:j]}
for k,v in V.items():print(k,ch(t[:i]+v+t[j:],B))
k=t.index('                    let empty_h = loan_exclusive_read(life_h)',j)
rest=t[j:k]
print('use inside each arm',ch(t[:i]+'if (keep_first) {'+rest.replace('=selected','=packet')+' unit } else {'+rest.replace('=selected','=packet')+' unit };\n'+t[k:],B))
one='''struct Pair { a: Allocation, s: Storage }
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(b) => { let OneBacking { allocation, raw } = b; let p = Pair { a: allocation, s: raw }; let k = usize(1) < usize(2); let q = if (k) { p } else { p }; let Pair { a, s } = q; deallocate(a, s); unit }, } }
'''
print('minimal',ch(one,B));print('minimal OneBacking',ch(one.replace('let OneBacking { allocation, raw } = b; let p = Pair { a: allocation, s: raw };','let p = b;').replace('let Pair { a, s } = q; deallocate(a, s)','let OneBacking { allocation, raw } = q; deallocate(allocation, raw)'),B))
fn='''struct Pair { a: Allocation, s: Storage }
fn pick(k: bool, p: Pair) -> Pair { if (k) { p } else { p } }
fn main() -> unit { unit }
'''
print('function',ch(fn,B))
opt='''struct Pair { a: Allocation, s: Storage }
fn wrap(p: Pair) -> Option<Pair> { Option<Pair>::Some(p) }
fn main() -> unit { unit }
'''
print('option',ch(opt,B))
