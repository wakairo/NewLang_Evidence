// Every op 1 makes a new record. The old one serves until the new one is there; op 2 writes the one in use; op 3 changes roles.
struct Route { limit: u64, used: u64, epoch: u64 }
struct Owner { at: ptr<Route>, room: Allocation, life: LifetimeDomain }
sum Hold { Empty, One(Owner), }
unchecked extern(c) fn host_get(i: u64) -> u64;
unchecked extern(c) fn host_out(code: u64, a: u64, b: u64) -> unit;
fn open(limit: u64, epoch: u64) -> Hold {
    match try_allocate_one<Route>() {
        None => { Hold::Empty },
        Some(g) => {
            let OneBacking { allocation, raw } = g; let e = into_slot<Route>(raw); let life = lifetime_domain();
            let at = loan_read(life) { |s| initialize(e, Route { limit: limit, used: u64(0), epoch: epoch }, s) };
            Hold::One(Owner { at: at, room: allocation, life: life })
        },
    }
}
fn shut(o: Owner) -> unit {
    let Owner { at, room, life } = o; let e = loan_exclusive_read(life) { |x| destroy(at, x) };
    let raw = erase_slot<Route>(e); finalize_domain(life); deallocate(room, raw)
}
fn drop(h: Hold) -> unit { match h { Empty => { unit }, One(o) => { shut(o) }, } }
fn spend(r: ref<write,Route>, n: u64) -> u64 {
    let limit = read(r@limit); let used = read(r@used);
    if (used > limit || n > limit - used) { u64(4) } else { store(r@used, used + n); u64(0) }
}
fn use(o: Owner, n: u64) -> Owner {
    let Owner { at, room, life } = o;
    let code = loan_read(life) { |s| spend(ref_from_ptr(write, at, s), n) };
    host_out(u64(2), code, n);
    Owner { at: at, room: room, life: life }
}
fn tell(o: Owner) -> Owner {
    let Owner { at, room, life } = o;
    loan_read(life) { |s| let r = ref_from_ptr(read, at, s); host_out(u64(100), read(r@epoch), read(r@used)) };
    Owner { at: at, room: room, life: life }
}
// The new record, or the old one when there is no memory.
fn renew(old: Owner, limit: u64, epoch: u64) -> Owner {
    match open(limit, epoch) {
        Empty => { host_out(u64(1), u64(9), epoch); old },
        One(new) => { shut(old); host_out(u64(1), u64(0), epoch); new },
    }
}
export(c) fn pilot_main() -> unit {
    let n = host_get(u64(0)); let m = if (n > u64(1000)) { u64(1000) } else { n };
    match open(u64(100), u64(1)) {
        Empty => { host_out(u64(9), u64(1), u64(0)) },
        One(first) => {
            match open(u64(50), u64(2)) {
                Empty => { shut(first); host_out(u64(9), u64(2), u64(0)) },
                One(second) => {
                    loop (i = u64(0), active = first, standby = second) {
                        if (i >= m) { shut(tell(active)); shut(tell(standby)); break unit; } else { unit };
                        let op = host_get(i * u64(2) + u64(1)); let a = host_get(i * u64(2) + u64(2));
                        if (op == u64(1)) { continue(i + u64(1), renew(active, a, i), standby); } else { unit };
                        if (op == u64(2)) { continue(i + u64(1), use(active, a), standby); } else { unit };
                        continue(i + u64(1), standby, active);
                    }
                },
            }
        },
    }
}
