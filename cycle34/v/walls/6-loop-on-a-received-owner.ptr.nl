struct Out { kind: u64, a: u64, b: u64 }
struct Route { port: u64, weight: u64, hits: u64 }
struct Owner { at: ptr<Route>, room: Allocation, life: LifetimeDomain }
sum Hold { Empty, One(Owner), }
fn open(p: u64, w: u64) -> Hold {
    match try_allocate_one<Route>() {
        None => { Hold::Empty },
        Some(g) => {
            let OneBacking { allocation, raw } = g; let e = into_slot<Route>(raw); let life = lifetime_domain();
            let at = loan_read(life) { |s| initialize(e, Route { port: p, weight: w, hits: u64(0) }, s) };
            Hold::One(Owner { at: at, room: allocation, life: life })
        },
    }
}
fn shut(o: Owner) -> unit {
    let Owner { at, room, life } = o; let e = loan_exclusive_read(life) { |x| destroy(at, x) };
    let raw = erase_slot<Route>(e); finalize_domain(life); deallocate(room, raw)
}
fn drop(h: Hold) -> unit { match h { Empty => { unit }, One(o) => { shut(o) }, } }
unchecked extern(c) fn host_get(i: u64) -> u64;
fn hit(p: ptr<Route>, l: ref<read,LifetimeDomain>, v: u64) -> unit { let r = ref_from_ptr(write, p, l); store(r@hits, v) }
fn serve(o: Owner, m: u64) -> unit {
    let Owner { at, room, life } = o;
    loan_read(life) { |l| loop (i = u64(0)) { if (i >= m) { break unit; } else { unit }; hit(at, l, host_get(i)); continue(i + u64(1)); } };
    shut(Owner { at: at, room: room, life: life })
}
export(c) fn pilot_main() -> unit {
    let n = host_get(u64(0)); let m = if (n > u64(1000)) { u64(1000) } else { n };
    match open(u64(1), u64(2)) { Empty => { unit }, One(o) => { serve(o, m) }, }
}
