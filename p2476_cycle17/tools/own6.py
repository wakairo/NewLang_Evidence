from own2h import *
import own2h
N="struct Node { next: Option<ptr<Node>>, payload: u8 }\n"
def raw(name,work,good=True,helps=''):
    own2h.T=N+helps+"fn work(n: usize) -> unit { BODY unit }\nfn main() -> unit { work(usize(1)); work(usize(3)); unit }\nPRE\n"
    go(name,work,good=good)
REQ="let r = try_allocate_one<Node>(); "
END="match q { None => { unit }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(allocation, raw); unit } }"
raw('request plain',REQ+"let q = r; "+END+";")
raw('request same',REQ+f"let q = if ({I}) {{ r }} else {{ r }}; "+END+";")
raw('request, old name',REQ+f"let q = if ({I}) {{ r }} else {{ r }}; "+END+"; "+END.replace('match q','match r')+";",good=False)
raw('request, one arm ends',REQ+f"let q = if ({I}) {{ {END.replace('match q','match r')}; r }} else {{ r }}; "+END+";",good=False)
raw('request never ended',REQ+f"let q = if ({I}) {{ r }} else {{ r }}; ",good=False)
raw('request two different',REQ+"let t = try_allocate_one<Node>(); "+f"let q = if ({I}) {{ r }} else {{ t }}; "+END+";",good=False)
A="match try_allocate_one<Node>() { None => { unit }, Some(bundle) => { let OneBacking { allocation, raw } = bundle; %s unit } }"
S2="let s0 = into_slot<Node>(raw); let life = lifetime_domain(); "
INI="initialize(%s, Node { next: Option<ptr<Node>>::None, payload: u8(7) }, x)"
FINP="let e = loan_exclusive_read(life) { |x| destroy(p, x) }; let f = erase_slot<Node>(e); finalize_domain(life); deallocate(allocation, f);"
raw('slot, then a node',A%(S2+f"let s = if ({I}) {{ s0 }} else {{ s0 }}; let p = loan_read(life) {{ |x| {INI%'s'} }}; "+FINP)+";")
raw('slot, node from both names',A%(S2+f"let s = if ({I}) {{ s0 }} else {{ s0 }}; let p = loan_read(life) {{ |x| {INI%'s'} }}; let q = loan_read(life) {{ |x| {INI%'s0'} }}; "+FINP)+";",good=False)
raw('slot, one arm fills it',A%(S2+f"let s = if ({I}) {{ let p = loan_read(life) {{ |x| {INI%'s0'} }}; s0 }} else {{ s0 }}; let f = erase_slot<Node>(s); finalize_domain(life); deallocate(allocation, f);")+";",good=False)
raw('slot, erased then made again in an arm',A%(f"let s0 = into_slot<Node>(raw); let s = if ({I}) {{ let f = erase_slot<Node>(s0); into_slot<Node>(f) }} else {{ s0 }}; let f = erase_slot<Node>(s); deallocate(allocation, f);")+";")
raw('domain, node left alive',A%(S2+f"let p = loan_read(life) {{ |x| {INI%'s0'} }}; let d = if ({I}) {{ life }} else {{ life }}; finalize_domain(d); deallocate(allocation, raw);")+";",good=False)
raw('allocation, given in an arm to a call',A%(f"let a = if ({I}) {{ allocation }} else {{ keep(allocation) }}; deallocate(a, raw);")+";",helps="fn keep(a: Allocation) -> Allocation { a }\n")
raw('allocation, ended in an arm',A%(f"let a = if ({I}) {{ deallocate(allocation, raw); allocation }} else {{ allocation }}; deallocate(a, raw);")+";",good=False)
raw('allocation of another node',A%("match try_allocate_one<Node>() { None => { deallocate(allocation, raw); unit }, Some(b2) => { let OneBacking { allocation: a2, raw: r2 } = b2; "+f"let a = if ({I}) {{ allocation }} else {{ allocation }}; deallocate(a, r2); deallocate(a2, raw); unit }} }};")+";",good=False)
raw('allocation of another node, control',A%("match try_allocate_one<Node>() { None => { deallocate(allocation, raw); unit }, Some(b2) => { let OneBacking { allocation: a2, raw: r2 } = b2; "+f"let a = if ({I}) {{ allocation }} else {{ allocation }}; deallocate(a, raw); deallocate(a2, r2); unit }} }};")+";")
raw('allocations exchanged',A%("match try_allocate_one<Node>() { None => { deallocate(allocation, raw); unit }, Some(b2) => { let OneBacking { allocation: a2, raw: r2 } = b2; "+f"let a = if ({I}) {{ allocation }} else {{ a2 }}; deallocate(a, raw); unit }} }};")+";",good=False)
