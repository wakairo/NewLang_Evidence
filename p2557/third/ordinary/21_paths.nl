struct Edge { from: usize, to: usize, cost: u32 }
fn far() -> u32 { u32(4294967295) }
fn relax(d: span<write,u32>, edges: span<read,Edge>) -> bool {
    loop (i = usize(0), changed = false) {
        if (i >= len(edges)) { return changed; } else { unit };
        let e = read(element(edges, i));
        if (e@from >= len(d) || e@to >= len(d)) { continue(i + usize(1), changed); } else { unit };
        let a = read(element(d, e@from));
        let b = read(element(d, e@to));
        if (a == far() || e@cost > { far() - a }) { continue(i + usize(1), changed); } else { unit };
        let c = a + e@cost;
        if (c < b) { store(element(d, e@to), c); continue(i + usize(1), true); } else { continue(i + usize(1), changed); }
    }
}
fn shortest(d: span<write,u32>, edges: span<read,Edge>, start: usize) -> bool {
    loop (i = usize(0)) {
        if (i >= len(d)) { break unit; } else { unit };
        store(element(d, i), if (i == start) { u32(0) } else { far() });
        continue(i + usize(1));
    };
    loop (round = usize(0)) {
        if (round >= len(d)) { return false; } else { unit };
        if (relax(d, edges)) { continue(round + usize(1)); } else { return true; }
    }
}
fn main() -> unit {
    let e = Array<Edge,3>{Edge { from: usize(0), to: usize(1), cost: u32(4) }, Edge { from: usize(1), to: usize(2), cost: u32(1) }, Edge { from: usize(0), to: usize(2), cost: u32(9) }};
    let d = Array<u32,3>{u32(0), u32(0), u32(0)};
    let ok = loan_write(d) { |w| loan_read(e) { |r| shortest(array_span(w), array_span(r), usize(0)) } };
    assert(ok);
    let two = loan_read(d) { |r| read(element(array_span(r), usize(2))) };
    assert(two == u32(5));
}
