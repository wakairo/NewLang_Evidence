// Route switchover: one session.
struct Route { limit: u64, used: u64, epoch: u64, ready: bool }
struct Session { sent: u64, turns: u64 }
struct RouteOwner { at: ptr<Route>, room: Allocation, life: LifetimeDomain }
struct SessionOwner { at: ptr<Session>, room: Allocation, life: LifetimeDomain }
sum MaybeRoute { NoRoute, GotRoute(RouteOwner), }
sum MaybeSession { NoSession, GotSession(SessionOwner), }

unchecked extern(c) fn host_get(index: u64) -> u64;
unchecked extern(c) fn host_out(code: u64, a: u64, b: u64) -> unit;

fn max_messages() -> u64 { u64(4096) }
fn max_limit() -> u64 { u64(1000000) }
fn max_sent() -> u64 { u64(1000000000) }

fn open_route(limit: u64, epoch: u64, ready: bool) -> MaybeRoute {
    match try_allocate_one<Route>() {
        None => { MaybeRoute::NoRoute },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let place = into_slot<Route>(raw);
            let life = lifetime_domain();
            let at = loan_read(life) { |s| initialize(place, Route { limit: limit, used: u64(0), epoch: epoch, ready: ready }, s) };
            MaybeRoute::GotRoute(RouteOwner { at: at, room: allocation, life: life })
        },
    }
}
fn open_session() -> MaybeSession {
    match try_allocate_one<Session>() {
        None => { MaybeSession::NoSession },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let place = into_slot<Session>(raw);
            let life = lifetime_domain();
            let at = loan_read(life) { |s| initialize(place, Session { sent: u64(0), turns: u64(0) }, s) };
            MaybeSession::GotSession(SessionOwner { at: at, room: allocation, life: life })
        },
    }
}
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
    if (amount > limit) { return u64(4); } else { unit };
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
fn show(code: u64, route: ref<read,Route>) -> unit { host_out(code, read(route@epoch), read(route@used)) }
// Answers whether `first` is the active one at the end.
fn run(first: ref<write,Route>, second: ref<write,Route>, session: ref<write,Session>, count: u64) -> bool {
    loop (i = u64(0), turned = false) {
        if (i >= count || i >= max_messages()) { break !turned; } else { unit };
        let op = host_get(u64(3) + i * u64(3));
        let a = host_get(u64(4) + i * u64(3));
        let b = host_get(u64(5) + i * u64(3));
        let code = if (turned) { step(second, first, session, op, a, b) } else { step(first, second, session, op, a, b) };
        let now = if (op == u64(3) && code == u64(0)) { !turned } else { turned };
        if (now) { show(code, second) } else { show(code, first) };
        continue(i + u64(1), now);
    }
}
fn finish(kept: RouteOwner) -> unit {
    let RouteOwner { at, room, life } = kept;
    loan_read(life) { |s| let r = ref_from_ptr(read, at, s); host_out(u64(100), read(r@epoch), read(r@used)) };
    close_route(RouteOwner { at: at, room: room, life: life })
}
fn serve(f: RouteOwner, g: RouteOwner, s: SessionOwner, count: u64) -> unit {
    let RouteOwner { at: fa, room: fr, life: fl } = f;
    let RouteOwner { at: ga, room: gr, life: gl } = g;
    let SessionOwner { at: sa, room: sr, life: sl } = s;
    let first_wins = loan_read(fl) { |x| loan_read(gl) { |y| loan_read(sl) { |z| let r1 = ref_from_ptr(write, fa, x); let r2 = ref_from_ptr(write, ga, y); let r3 = ref_from_ptr(write, sa, z); run(r1, r2, r3, count) } } };
    close_session(SessionOwner { at: sa, room: sr, life: sl });
    let one = RouteOwner { at: fa, room: fr, life: fl };
    let two = RouteOwner { at: ga, room: gr, life: gl };
    let kept = if (first_wins) { close_route(two); one } else { close_route(one); two };
    finish(kept)
}
export(c) fn pilot_main() -> unit {
    let count = host_get(u64(0));
    let limit = host_get(u64(1));
    let epoch = host_get(u64(2));
    if (limit == u64(0) || limit > max_limit()) { host_out(u64(2), u64(0), u64(0)); return unit; } else { unit };
    match open_route(limit, epoch, true) {
        NoRoute => { host_out(u64(9), u64(1), u64(0)) },
        GotRoute(f) => {
            match open_route(u64(0), u64(0), false) {
                NoRoute => { close_route(f); host_out(u64(9), u64(2), u64(0)) },
                GotRoute(g) => {
                    match open_session() {
                        NoSession => { close_route(g); close_route(f); host_out(u64(9), u64(3), u64(0)) },
                        GotSession(s) => { serve(f, g, s, count) },
                    }
                },
            }
        },
    }
}
