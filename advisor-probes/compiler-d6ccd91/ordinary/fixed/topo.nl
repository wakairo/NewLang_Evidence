// An order of tasks in which every task comes after the ones that it needs.
struct Need { task: u32, on: u32 }
fn degrees(needs: span<read,Need>, left: span<write,u32>) -> bool {
    loop (i = usize(0)) {
        if (i >= len(needs)) { return true; } else { unit };
        let e = read(element(needs, i));
        let t = usize(e@task);
        if (t >= len(left) || usize(e@on) >= len(left)) { return false; } else { unit };
        let d = read(element(left, t));
        if (d == u32(4294967295)) { return false; } else { unit };
        store(element(left, t), d + u32(1));
        continue(i + usize(1));
    }
}
fn seed(left: span<read,u32>, order: span<write,u32>) -> usize {
    loop (i = usize(0), n = usize(0)) {
        if (i >= len(left) || n >= len(order) || i > usize(4294967295)) { return n; } else { unit };
        if (read(element(left, i)) == u32(0)) {
            store(element(order, n), u32(i));
            continue(i + usize(1), n + usize(1));
        } else { continue(i + usize(1), n); }
    }
}
fn run(needs: span<read,Need>, left: span<write,u32>, order: span<write,u32>) -> usize {
    loop (done = usize(0), ready = seed(left, order)) {
        if (done >= ready || done >= len(order)) { return done; } else { unit };
        let task = read(element(order, done));
        let more = loop (i = usize(0), n = ready) {
            if (i >= len(needs)) { break n; } else { unit };
            let e = read(element(needs, i));
            if (e@on != task) { continue(i + usize(1), n); } else { unit };
            let t = usize(e@task);
            if (t >= len(left)) { break n; } else { unit };
            let d = read(element(left, t));
            if (d == u32(0)) { break n; } else { unit };
            store(element(left, t), d - u32(1));
            if (d == u32(1)) {
                if (n >= len(order)) { break n; } else { unit };
                store(element(order, n), e@task);
                continue(i + usize(1), n + usize(1));
            } else { continue(i + usize(1), n); }
        };
        continue(done + usize(1), more);
    }
}
fn topo_of(needs: span<read,Need>, order: span<write,u32>) -> bool {
    let n = len(order);
    match try_heap_array<u32>(n) {
        None => { false },
        Some(h) => {
            let done = loan_write(h) { |w|
                let left = array_span(w);
                if (degrees(needs, left)) { run(needs, left, order) } else { usize(0) }
            };
            release_heap(h);
            done == n
        },
    }
}
fn pairs(raw: span<read,u32>, to: span<write,Need>) -> bool {
    loop (i = usize(0), r = usize(0)) {
        if (i >= len(to)) { return true; } else { unit };
        if (r >= len(raw)) { return false; } else { unit };
        if ({ len(raw) - r } < usize(2)) { return false; } else { unit };
        store(element(to, i), Need { task: read(element(raw, r)), on: read(element(raw, r + usize(1))) });
        continue(i + usize(1), r + usize(2));
    }
}
// raw has two numbers for each need: the task, and the one that it needs.
export(c) fn topo(nonnull raw: span<read,u32>, nonnull order: span<write,u32>) -> bool {
    match try_heap_array<Need>(len(raw) / usize(2)) {
        None => { false },
        Some(h) => {
            let filled = loan_write(h) { |w| pairs(raw, array_span(w)) };
            let ok = loan_read(h) { |r| if (filled) { topo_of(array_span(r), order) } else { false } };
            release_heap(h);
            ok
        },
    }
}
