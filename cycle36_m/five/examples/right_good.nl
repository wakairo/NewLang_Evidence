unchecked extern(c) fn h() -> u8;
unchecked extern(c) fn hb() -> bool;
struct Node { next: Option<ptr<Node>>, v: u8 }
struct O { at: ptr<Node>, mem: Allocation, life: LifetimeDomain }
fn mk(g: OneBacking, v: u8) -> O { let OneBacking { allocation: al, raw: rw } = g; let se = into_slot<Node>(rw); let li = lifetime_domain(); let pt = loan_read(li) { |s| initialize(se, Node { next: Option<ptr<Node>>::None, v: v }, s) }; O { at: pt, mem: al, life: li } }
fn fin(o: O) -> u8 { let O { at, mem, life } = o; let v = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@v) }; let e = loan_exclusive_read(life) { |z| destroy(at, z) }; let r = erase_slot<Node>(e); finalize_domain(life); deallocate(mem, r); v }
fn f(o: O) -> O { let O { at, mem, life } = o; let k = loan_read(life) { |s| let r = ref_from_ptr(write, at, s); ptr_from_ref(r) }; O { at: k, mem: mem, life: life } }
export(c) fn go(a: u8, c: bool) -> u8 { match try_allocate_one<Node>() { None => { u8(0) }, Some(g) => { let k = f(mk(g, u8(1))); let O { at, mem, life } = k; let v = loan_read(life) { |s| let r = ref_from_ptr(write, at, s); store(r@v, a); read(r@v) }; let z = fin(O { at: at, mem: mem, life: life }); v }, } }
