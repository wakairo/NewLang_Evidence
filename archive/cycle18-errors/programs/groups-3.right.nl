// Which points are connected? Union-find with halved paths.
fn root(parent: span<write,u32>, of: usize) -> usize {
    loop (i = of) {
        if (i >= len(parent)) { return of; } else { unit };
        let p = usize(read(element(parent, i)));
        if (p == i || p >= len(parent)) { return i; } else { unit };
        // The grandparent becomes the parent.
        let above = read(element(parent, p));
        store(element(parent, i), above);
        continue(usize(above));
    }
}

// True if two groups became one.
fn unite(parent: span<write,u32>, size: span<write,u32>, a: usize, b: usize) -> bool {
    let x = root(parent, a);
    let y = root(parent, b);
    if (x == y) { return false; } else { unit };
    if (x >= len(parent) || y >= len(parent) || x >= len(size) || y >= len(size)) { return false; } else { unit };
    let sx = read(element(size, x));
    let sy = read(element(size, y));
    // All sizes together are the number of points, which is a u32.
    let free = u32(4294967295) - sy;
    assert(sx <= free);
    let small = if (sx < sy) { x } else { y };
    let large = if (sx < sy) { y } else { x };
    if (large > usize(4294967295)) { return false; } else { unit };
    store(element(parent, small), u32(large));
    store(element(size, large), sx + sy);
    true
}

fn count_groups(parent: span<write,u32>, size: span<write,u32>, edges: span<read,u32>) -> Option<usize> {
    loop (i = usize(0)) {
        if (i >= len(parent) || i >= len(size)) { break unit; } else { unit };
        if (i > usize(4294967295)) { return Option<usize>::None; } else { unit };
        store(element(parent, i), u32(i));
        store(element(size, i), u32(1));
        continue(i + usize(1));
    };
    loop (e = usize(0), groups = len(parent)) {
        if (e >= len(edges)) { return Option<usize>::Some(groups); } else { unit };
        if ({ len(edges) - e } < usize(2)) { return Option<usize>::None; } else { unit };
        let a = usize(read(element(edges, e)));
        let b = usize(read(element(edges, e + usize(1))));
        if (a >= len(parent) || b >= len(parent)) { return Option<usize>::None; } else { unit };
        if (unite(parent, size, a, b)) {
            assert(groups > usize(0));
            continue(e + usize(2), groups - usize(1));
        } else { continue(e + usize(2), groups); }
    }
}

// labels gets the first point of the group of each point.
fn label(parent: span<write,u32>, first: span<write,u32>, labels: span<write,u32>) -> unit {
    loop (i = usize(0)) {
        if (i >= len(labels) || i > usize(4294967295)) { return unit; } else { unit };
        let r = root(parent, i);
        if (r < len(first)) {
            // The size array is used again: 0 says that the group has no first point yet.
            let f = element(first, r);
            if (read(f) == u32(0) && i < usize(4294967295)) { store(f, u32(i) + u32(1)); } else { unit };
            let v = read(f);
            if (v > u32(0)) { store(element(labels, i), v - u32(1)); } else { unit };
        } else { unit };
        continue(i + usize(1));
    }
}
fn clear(s: span<write,u32>) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            store(element(s, i), u32(0));
            continue(i + usize(1));
        } else { return unit; }
    }
}

// The number of groups; -1 for an edge that is not one, -2 for no memory.
export(c) fn group_points(nonnull edges: span<read,u32>, nonnull labels: span<write,u32>) -> i64 {
    match try_heap_array<u32>(len(labels)) {
        None => { i64(-2) },
        Some(parents) => {
            match try_heap_array<u32>(len(labels)) {
                None => { release_heap(parents); i64(-2) },
                Some(sizes) => {
                    let found = loan_write(parents) { |p|
                        loan_write(sizes) { |s|
                            let parent = array_span(p);
                            let size = array_span(s);
                            let n = count_groups(parent, size, edges);
                            match n {
                                None => { unit },
                                Some(_) => { clear(size); label(parent, size, labels); },
                            };
                            n
                        }
                    };
                    release_heap(sizes);
                    release_heap(parents);
                    match found {
                        None => { i64(-1) },
                        Some(n) => { if (n <= usize(4294967295)) { i64(n) } else { i64(-1) } },
                    }
                },
            }
        },
    }
}
