// Route switchover: one session.
struct Route { limit: u64, used: u64, epoch: u64, ready: bool }
struct Session { sent: u64, turns: u64 }
struct Audit { refused: u64, last: u64 }
struct RouteOwner { at: ptr<Route>, room: Allocation, life: LifetimeDomain }
struct SessionOwner { at: ptr<Session>, room: Allocation, life: LifetimeDomain }
struct AuditOwner { at: ptr<Audit>, room: Allocation, life: LifetimeDomain }
unchecked extern(c) fn host_get(index: u64) -> u64;
unchecked extern(c) fn host_out(code: u64, a: u64, b: u64) -> unit;

fn max_messages() -> u64 { u64(96) }
fn max_limit() -> u64 { u64(5000000) }
fn max_sent() -> u64 { u64(1000000000) }

fn close_route(o: RouteOwner) -> unit {
    let RouteOwner { at, room, life } = o;
    let place = loan_exclusive_read(life) { |e| destroy(at, e) };
    finalize_domain(life);
    deallocate(room, erase_slot<Route>(place))
}
fn close_session(o: SessionOwner) -> unit {
    let SessionOwner { at, room, life } = o;
    let place = loan_exclusive_read(life) { |e| destroy(at, e) };
    finalize_domain(life);
    deallocate(room, erase_slot<Session>(place))
}
fn close_audit(o: AuditOwner) -> unit {
    let AuditOwner { at, room, life } = o;
    let place = loan_exclusive_read(life) { |e| destroy(at, e) };
    finalize_domain(life);
    deallocate(room, erase_slot<Audit>(place))
}

fn prepare(active: ref<read,Route>, standby: ref<write,Route>, limit: u64, epoch: u64) -> u64 {
    if (limit == u64(0) || limit > max_limit()) { return u64(2); } else { unit };
    if (epoch <= read(active@epoch)) { return u64(3); } else { unit };
    store(standby@limit, limit);
    store(standby@used, u64(0));
    store(standby@epoch, epoch);
    store(standby@ready, true);
    u64(0)
}
fn send(active: ref<write,Route>, session: ref<write,Session>, amount: u64) -> u64 {
    let limit = read(active@limit);
    let used = read(active@used);
    let sent = read(session@sent);
    if (used > limit || amount > limit - used) { return u64(4); } else { unit };
    if (sent > max_sent() || amount > max_sent() - sent) { return u64(5); } else { unit };
    store(active@used, used + amount);
    store(session@sent, sent + amount);
    u64(0)
}
fn give_back(active: ref<write,Route>, amount: u64) -> u64 {
    let used = read(active@used);
    if (amount > used) { return u64(6); } else { unit };
    store(active@used, used - amount);
    u64(0)
}
fn may_promote(active: ref<write,Route>, standby: ref<read,Route>, session: ref<write,Session>) -> u64 {
    if (!read(standby@ready)) { return u64(7); } else { unit };
    let turns = read(session@turns);
    if (turns >= max_messages()) { return u64(7); } else { unit };
    store(active@ready, false);
    store(session@turns, turns + u64(1));
    u64(0)
}
fn step(active: ref<write,Route>, standby: ref<write,Route>, session: ref<write,Session>, op: u64, a: u64, b: u64) -> u64 {
    if (op == u64(1)) { return prepare(active, standby, a, b); } else { unit };
    if (op == u64(2)) { return send(active, session, a); } else { unit };
    if (op == u64(3)) { return may_promote(active, standby, session); } else { unit };
    if (op == u64(4)) { return give_back(active, a); } else { unit };
    u64(1)
}
fn note(audit: ref<write,Audit>, code: u64, before: u64) -> unit {
    if (code != u64(0)) {
        if (before < max_messages()) { store(audit@refused, before + u64(1)) } else { unit };
        store(audit@last, code)
    } else { unit }
}
fn turn(active: ptr<Route>, al: ref<read,LifetimeDomain>, standby: ptr<Route>, sl: ref<read,LifetimeDomain>, session: ptr<Session>, ll: ref<read,LifetimeDomain>, audit: ptr<Audit>, ul: ref<read,LifetimeDomain>, op: u64, a: u64, b: u64) -> u64 {
    let x = ref_from_ptr(write, active, al); let y = ref_from_ptr(write, standby, sl); let z = ref_from_ptr(write, session, ll); let w = ref_from_ptr(write, audit, ul); let code = step(x, y, z, op, a, b); note(w, code, read(w@refused)); host_out(code, read(x@epoch), read(x@used)); code }
fn run(first: ptr<Route>, fl: ref<read,LifetimeDomain>, second: ptr<Route>, sl: ref<read,LifetimeDomain>, session: ptr<Session>, ll: ref<read,LifetimeDomain>, audit: ptr<Audit>, ul: ref<read,LifetimeDomain>, count: u64) -> bool {
    loop (i = u64(0), turned = false) {
        if (i >= count || i >= max_messages()) { break !turned; } else { unit };
        let zz = ref_from_ptr(write, session, ll); if (i == u64(1)) { store(zz@sent, u64(0)) } else { unit };
        let op = host_get(u64(3) + i * u64(3)); let a = host_get(u64(4) + i * u64(3)); let b = host_get(u64(5) + i * u64(3));
        let code = if (turned) { turn(second, sl, first, fl, session, ll, audit, ul, op, a, b) } else { turn(first, fl, second, sl, session, ll, audit, ul, op, a, b) };
        continue(i + u64(1), if (op == u64(3) && code == u64(0)) { !turned } else { turned });
    }
}
fn finish(kept: RouteOwner, notes: AuditOwner) -> unit {
    let RouteOwner { at, room, life } = kept;
    loan_read(life) { |s| let r = ref_from_ptr(read, at, s); host_out(u64(100), read(r@epoch), read(r@used)) };
    let AuditOwner { at: n, room: nr, life: nl } = notes;
    loan_read(nl) { |s| let r = ref_from_ptr(read, n, s); host_out(u64(101), read(r@refused), read(r@last)) };
    close_audit(AuditOwner { at: n, room: nr, life: nl });
    close_route(RouteOwner { at: at, room: room, life: life })
}
export(c) fn pilot_main() -> unit {
    let count = host_get(u64(0)); let limit = host_get(u64(1)); let epoch = host_get(u64(2));
    if (limit == u64(0) || limit > max_limit()) { host_out(u64(2), u64(0), u64(0)); return unit; } else { unit };
    let g1 = match try_allocate_one<Route>() { None => { host_out(u64(9), u64(1), u64(0)); return unit; }, Some(g) => { g }, };
    let OneBacking { allocation: r1, raw: w1 } = g1;
    let g2 = match try_allocate_one<Route>() { None => { deallocate(r1, w1); host_out(u64(9), u64(2), u64(0)); return unit; }, Some(g) => { g }, };
    let OneBacking { allocation: r2, raw: w2 } = g2;
    let g3 = match try_allocate_one<Session>() { None => { deallocate(r2, w2); deallocate(r1, w1); host_out(u64(9), u64(3), u64(0)); return unit; }, Some(g) => { g }, };
    let OneBacking { allocation: r3, raw: w3 } = g3;
    let g4 = match try_allocate_one<Audit>() { None => { deallocate(r2, w2); deallocate(r1, w1); host_out(u64(9), u64(4), u64(0)); return unit; }, Some(g) => { g }, };
    let OneBacking { allocation: r4, raw: w4 } = g4;
    let l1 = lifetime_domain(); let l2 = lifetime_domain(); let l3 = lifetime_domain(); let l4 = lifetime_domain();
    let e1 = into_slot<Route>(w1); let e2 = into_slot<Route>(w2); let e3 = into_slot<Session>(w3); let e4 = into_slot<Audit>(w4);
    let p1 = loan_read(l1) { |s| initialize(e1, Route { limit: limit, used: u64(0), epoch: epoch, ready: true }, s) };
    let p2 = loan_read(l2) { |s| initialize(e2, Route { limit: u64(0), used: u64(0), epoch: u64(0), ready: false }, s) };
    let p3 = loan_read(l3) { |s| initialize(e3, Session { sent: u64(0), turns: u64(0) }, s) };
    let p4 = loan_read(l4) { |s| initialize(e4, Audit { refused: u64(0), last: u64(0) }, s) };
    let first_wins = loan_read(l1) { |x| loan_read(l2) { |y| loan_read(l3) { |z| loan_read(l4) { |w| run(p1, x, p2, y, p3, z, p4, w, count) } } } };
    close_session(SessionOwner { at: p3, room: r3, life: l3 });
    let one = RouteOwner { at: p1, room: r1, life: l1 };
    let two = RouteOwner { at: p2, room: r2, life: l2 };
    let kept = if (first_wins) { close_route(two); one } else { close_route(one); two };
    finish(kept, AuditOwner { at: p4, room: r4, life: l4 })
}
