struct Node { key: i32, left: usize, right: usize }
struct Tree { nodes: HeapArray<Node>, used: usize }

fn nowhere() -> usize {
    usize(4294967295)
}

fn add_node(t: ref<write,Tree>, key: i32) -> Option<usize> {
    let nodes = array_span(t@nodes);
    let at = read(t@used);
    if (at < len(nodes)) {
        store(element(nodes, at), Node { key: key, left: nowhere(), right: nowhere() });
        store(t@used, at + usize(1));
        Option<usize>::Some(at)
    } else { Option<usize>::None }
}

fn insert(t: ref<write,Tree>, key: i32) -> bool {
    if (read(t@used) == usize(0)) {
        return match add_node(t, key) { None => { false }, Some(at) => { true }, };
    } else { };
    let nodes = array_span(t@nodes);
    loop (at = usize(0)) {
        if (at < len(nodes)) {
            let place = element(nodes, at);
            let node = read(place);
            if (key == node@key) { break false; } else { };
            let next = if (key < node@key) { node@left } else { node@right };
            if (next == nowhere()) {
                match add_node(t, key) {
                    None => { break false; },
                    Some(fresh) => {
                        if (key < node@key) { store(place@left, fresh); } else { store(place@right, fresh); };
                        break true;
                    },
                }
            } else { continue(next); }
        } else { break false; }
    }
}

fn contains(nodes: span<read,Node>, key: i32) -> bool {
    loop (at = usize(0)) {
        if (at < len(nodes)) {
            let node = read(element(nodes, at));
            if (node@key == key) { break true; } else {
                continue(if (key < node@key) { node@left } else { node@right });
            }
        } else { break false; }
    }
}

fn height(nodes: span<read,Node>, at: usize, above: usize) -> usize {
    if (at < len(nodes) && above < usize(64)) {
        let node = read(element(nodes, at));
        let left = height(nodes, node@left, above + usize(1));
        let right = height(nodes, node@right, above + usize(1));
        if (left > right) { left } else { right }
    } else { above }
}

fn insert_all(t: ref<write,Tree>, keys: span<read,i32>) -> usize {
    loop (i = usize(0), added = usize(0)) {
        if (i < len(keys)) {
            assert(added <= i);
            if (insert(t, read(element(keys, i)))) {
                continue(i + usize(1), added + usize(1));
            } else { continue(i + usize(1), added); }
        } else { break added; }
    }
}

fn main() -> unit {
    match try_heap_array<Node>(usize(8)) {
        None => { assert(false); },
        Some(nodes) => {
            let t = Tree { nodes: nodes, used: usize(0) };
            let keys = Array<i32,8>{i32(50), i32(20), i32(80), i32(20), i32(10), i32(30), i32(25), i32(90)};
            let added = loan_write(t) { |w| loan_read(keys) { |k| insert_all(w, array_span(k)) } };
            assert(added == usize(7));
            let has = loan_read(t) { |r| contains(array_span(r@nodes), i32(25)) };
            let lacks = loan_read(t) { |r| contains(array_span(r@nodes), i32(26)) };
            assert(has && !lacks);
            let tall = loan_read(t) { |r| height(array_span(r@nodes), usize(0), usize(0)) };
            assert(tall == usize(4));
            let last = loan_write(t) { |w| insert(w, i32(100)) };
            let refused = loan_write(t) { |w| insert(w, i32(101)) };
            assert(last && !refused);
            let Tree { nodes: memory, used } = t;
            assert(used == usize(8));
            release_heap(memory);
        },
    }
}
