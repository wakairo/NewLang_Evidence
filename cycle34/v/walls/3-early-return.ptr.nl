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
fn take_one(h: Hold, n: Hold, p: u64) -> Hold { if (p == u64(1)) { drop(h); return n; } else { unit }; drop(n); h }
fn main() -> unit { unit }
