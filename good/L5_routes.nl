struct Edge { from: usize, to: usize, cost: u32 }
struct Graph { starts: HeapArray<usize>, links: HeapArray<Edge>, nodes: usize, edges: usize }
struct Entry { cost: u32, node: usize }
struct Search { cost: HeapArray<u32>, previous: HeapArray<usize>, waiting: HeapArray<Entry> }
struct Number { value: usize, next: usize }
struct Out { used: usize, full: bool }

fn unreached() -> u32 {
    u32(4294967295)
}

fn nobody() -> usize {
    usize(4294967295)
}

fn parse_number(text: span<read,u8>, from: usize) -> Option<Number> {
    let start = loop (i = from) {
        if (i < len(text)) {
            let c = read(element(text, i));
            if (c == u8(32) || c == u8(10)) { continue(i + usize(1)); } else { break i; }
        } else { return Option<Number>::None; }
    };
    loop (i = start, value = usize(0), any = false) {
        let c = if (i < len(text)) { read(element(text, i)) } else { u8(32) };
        if (c >= u8(48) && c <= u8(57) && i < len(text)) {
            if (value > usize(1000000)) { break Option<Number>::None; } else { };
            continue(i + usize(1), value * usize(10) + usize(c - u8(48)), true);
        } else {
            break if (any) { Option<Number>::Some(Number { value: value, next: i }) } else { Option<Number>::None };
        }
    }
}

fn parse_edge(text: span<read,u8>, from: usize, edge: ref<write,Edge>) -> Option<usize> {
    let a = match parse_number(text, from) { None => { return Option<usize>::None; }, Some(n) => { n }, };
    let b = match parse_number(text, a@next) { None => { return Option<usize>::None; }, Some(n) => { n }, };
    let c = match parse_number(text, b@next) { None => { return Option<usize>::None; }, Some(n) => { n }, };
    if (c@value > usize(1000000)) { return Option<usize>::None; } else { };
    store(edge, Edge { from: a@value, to: b@value, cost: u32(c@value) });
    Option<usize>::Some(c@next)
}

fn read_edges(text: span<read,u8>, edges: span<write,Edge>, nodes: usize) -> usize {
    loop (at = usize(0), count = usize(0)) {
        if (count >= len(edges)) { break count; } else { };
        let place = element(edges, count);
        match parse_edge(text, at, place) {
            None => { break count; },
            Some(next) => {
                let edge = read(place);
                if (edge@from < nodes && edge@to < nodes) {
                    continue(next, count + usize(1));
                } else { continue(next, count); }
            },
        }
    }
}

fn count_starts(starts: span<write,usize>, edges: span<read,Edge>) -> unit {
    loop (i = usize(0)) {
        if (i < len(edges)) {
            let edge = read(element(edges, i));
            if (edge@from < len(starts) && usize(1) < len(starts) - edge@from) {
                let place = element(starts, edge@from + usize(1));
                let old = read(place);
                assert(old < usize(1000000));
                store(place, old + usize(1));
            } else { };
            continue(i + usize(1));
        } else { break unit; }
    };
    loop (i = usize(1)) {
        if (i < len(starts)) {
            let before = read(element(starts, i - usize(1)));
            let here = read(element(starts, i));
            assert(before <= usize(1000000) && here <= usize(1000000));
            store(element(starts, i), before + here);
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn place_links(links: span<write,Edge>, starts: span<read,usize>, filled: span<write,usize>, edges: span<read,Edge>) -> bool {
    loop (i = usize(0)) {
        if (i < len(edges)) {
            let edge = read(element(edges, i));
            if (edge@from >= len(starts) || edge@from >= len(filled)) { break false; } else { };
            let used = read(element(filled, edge@from));
            let start = read(element(starts, edge@from));
            assert(used <= usize(1000000) && start <= usize(1000000));
            let at = start + used;
            if (at >= len(links)) { break false; } else { };
            store(element(links, at), edge);
            store(element(filled, edge@from), used + usize(1));
            continue(i + usize(1));
        } else { break true; }
    }
}

fn fill_graph(g: ref<write,Graph>, edges: span<read,Edge>) -> bool {
    match try_heap_array<usize>(read(g@nodes)) {
        None => { false },
        Some(filled) => {
            count_starts(array_span(g@starts), edges);
            let ok = loan_write(filled) { |w|
                place_links(array_span(g@links), array_span(g@starts), array_span(w), edges)
            };
            release_heap(filled);
            ok
        },
    }
}

fn end_graph(g: Graph) -> unit {
    let Graph { starts, links, nodes, edges } = g;
    release_heap(links);
    release_heap(starts);
}

fn new_graph(nodes: usize, edges: span<read,Edge>) -> Option<Graph> {
    if (nodes > usize(100000)) { return Option<Graph>::None; } else { };
    match try_heap_array<usize>(nodes + usize(1)) {
        None => { Option<Graph>::None },
        Some(starts) => {
            match try_heap_array<Edge>(len(edges)) {
                None => { release_heap(starts); Option<Graph>::None },
                Some(links) => {
                    let g = Graph { starts: starts, links: links, nodes: nodes, edges: len(edges) };
                    let ok = loan_write(g) { |w| fill_graph(w, edges) };
                    if (ok) { Option<Graph>::Some(g) } else { end_graph(g); Option<Graph>::None }
                },
            }
        },
    }
}

fn build_graph(text: span<read,u8>, nodes: usize, most: usize) -> Option<Graph> {
    match try_heap_array<Edge>(most) {
        None => { Option<Graph>::None },
        Some(edges) => {
            let count = loan_write(edges) { |w| read_edges(text, array_span(w), nodes) };
            let graph = loan_read(edges) { |r|
                let all = array_span(r);
                if (count <= len(all)) { new_graph(nodes, subspan(all, usize(0), count)) } else { Option<Graph>::None }
            };
            release_heap(edges);
            graph
        },
    }
}

fn first_link(g: ref<read,Graph>, node: usize) -> usize {
    let starts = array_span(g@starts);
    if (node < len(starts)) { read(element(starts, node)) } else { read(g@edges) }
}

fn sift_up(entries: span<write,Entry>, from: usize) -> unit {
    loop (at = from) {
        if (at > usize(0) && at < len(entries)) {
            let parent = { at - usize(1) } / usize(2);
            let here = element(entries, at);
            let above = element(entries, parent);
            if (read(here@cost) < read(above@cost)) {
                swap(here, above);
                continue(parent);
            } else { break unit; }
        } else { break unit; }
    }
}

fn smaller_child(entries: span<read,Entry>, at: usize) -> usize {
    assert(at < usize(1000000000));
    let left = at * usize(2) + usize(1);
    let right = left + usize(1);
    if (right < len(entries)) {
        let a = read(element(entries, left));
        let b = read(element(entries, right));
        if (b@cost < a@cost) { right } else { left }
    } else { left }
}

fn sift_down(entries: span<write,Entry>) -> unit {
    loop (at = usize(0)) {
        let child = smaller_child(entries, at);
        if (at < len(entries) && child < len(entries)) {
            let here = element(entries, at);
            let below = element(entries, child);
            if (read(below@cost) < read(here@cost)) {
                swap(here, below);
                continue(child);
            } else { break unit; }
        } else { break unit; }
    }
}

fn heap_push(entries: span<write,Entry>, count: ref<write,usize>, entry: Entry) -> bool {
    let at = read(count);
    if (at < len(entries)) {
        store(element(entries, at), entry);
        store(count, at + usize(1));
        sift_up(entries, at);
        true
    } else { false }
}

fn heap_pop(entries: span<write,Entry>, count: ref<write,usize>) -> Option<Entry> {
    let size = read(count);
    if (size == usize(0) || size > len(entries)) { return Option<Entry>::None; } else { };
    let last = size - usize(1);
    let top = read(element(entries, usize(0)));
    store(element(entries, usize(0)), read(element(entries, last)));
    store(count, last);
    sift_down(subspan(entries, usize(0), last));
    Option<Entry>::Some(top)
}

fn relax(g: ref<read,Graph>, entry: Entry, cost: span<write,u32>, previous: span<write,usize>, entries: span<write,Entry>, count: ref<write,usize>) -> bool {
    let links = array_span(g@links);
    assert(entry@node < usize(1000000));
    let end = first_link(g, entry@node + usize(1));
    loop (i = first_link(g, entry@node)) {
        if (i < end && i < len(links)) {
            let link = read(element(links, i));
            let to = link@to;
            if (to >= len(cost) || to >= len(previous)) { break false; } else { };
            if (entry@cost > u32(2000000000) || link@cost > u32(2000000000)) { break false; } else { };
            let next = entry@cost + link@cost;
            if (next < read(element(cost, to))) {
                store(element(cost, to), next);
                store(element(previous, to), entry@node);
                if (!heap_push(entries, count, Entry { cost: next, node: to })) { break false; } else { };
            } else { };
            continue(i + usize(1));
        } else { break true; }
    }
}

fn spread(g: ref<read,Graph>, cost: span<write,u32>, previous: span<write,usize>, entries: span<write,Entry>, count: ref<write,usize>) -> bool {
    loop () {
        match heap_pop(entries, count) {
            None => { break true; },
            Some(entry) => {
                if (entry@node >= len(cost)) { break false; } else { };
                if (entry@cost == read(element(cost, entry@node))) {
                    if (!relax(g, entry, cost, previous, entries, count)) { break false; } else { };
                } else { };
                continue();
            },
        }
    }
}

fn prepare(cost: span<write,u32>, previous: span<write,usize>, from: usize) -> bool {
    loop (i = usize(0)) {
        if (i < len(cost) && i < len(previous)) {
            store(element(cost, i), unreached());
            store(element(previous, i), nobody());
            continue(i + usize(1));
        } else { break unit; }
    };
    if (from < len(cost)) { store(element(cost, from), u32(0)); true } else { false }
}

fn put(out: span<write,u8>, o: ref<write,Out>, c: u8) -> unit {
    let at = read(o@used);
    if (at < len(out)) { store(element(out, at), c); store(o@used, at + usize(1)); } else { store(o@full, true); }
}

fn put_number(out: span<write,u8>, o: ref<write,Out>, value: usize) -> unit {
    if (value >= usize(10)) { put_number(out, o, value / usize(10)); } else { };
    put(out, o, u8(value % usize(10)) + u8(48));
}

fn put_route(out: span<write,u8>, o: ref<write,Out>, previous: span<read,usize>, at: usize, depth: usize) -> unit {
    if (at >= len(previous) || depth == usize(0)) { store(o@full, true); return unit; } else { };
    let before = read(element(previous, at));
    if (before != nobody()) {
        put_route(out, o, previous, before, depth - usize(1));
        put(out, o, u8(62));
    } else { };
    put_number(out, o, at);
}

fn write_answer(out: span<write,u8>, cost: span<read,u32>, previous: span<read,usize>, to: usize) -> Option<usize> {
    if (to >= len(cost)) { return Option<usize>::None; } else { };
    let total = read(element(cost, to));
    if (total == unreached()) { return Option<usize>::None; } else { };
    let o = Out { used: usize(0), full: false };
    loan_write(o) { |w|
        put_route(out, w, previous, to, len(previous));
        put(out, w, u8(61));
        put_number(out, w, usize(total));
    };
    if (o@full) { Option<usize>::None } else { Option<usize>::Some(o@used) }
}

fn new_search(nodes: usize, edges: usize) -> Option<Search> {
    if (edges > usize(1000000)) { return Option<Search>::None; } else { };
    let cost = match try_heap_array<u32>(nodes) { None => { return Option<Search>::None; }, Some(a) => { a }, };
    let previous = match try_heap_array<usize>(nodes) {
        None => { release_heap(cost); return Option<Search>::None; },
        Some(a) => { a },
    };
    match try_heap_array<Entry>(edges + usize(1)) {
        None => { release_heap(previous); release_heap(cost); Option<Search>::None },
        Some(entries) => {
            Option<Search>::Some(Search { cost: cost, previous: previous, waiting: entries })
        },
    }
}

fn end_search(s: Search) -> unit {
    let Search { cost, previous, waiting } = s;
    release_heap(waiting);
    release_heap(previous);
    release_heap(cost);
}

fn search(g: ref<read,Graph>, s: ref<write,Search>, from: usize, to: usize, out: span<write,u8>) -> Option<usize> {
    let cost = array_span(s@cost);
    let previous = array_span(s@previous);
    let waiting = array_span(s@waiting);
    if (!prepare(cost, previous, from)) { return Option<usize>::None; } else { };
    let count = usize(0);
    let done = loan_write(count) { |n|
        heap_push(waiting, n, Entry { cost: u32(0), node: from }) && spread(g, cost, previous, waiting, n)
    };
    if (done) { write_answer(out, cost, previous, to) } else { Option<usize>::None }
}

fn shortest(g: ref<read,Graph>, from: usize, to: usize, out: span<write,u8>) -> Option<usize> {
    match new_search(read(g@nodes), read(g@edges)) {
        None => { Option<usize>::None },
        Some(s) => {
            let answer = loan_write(s) { |w| search(g, w, from, to, out) };
            end_search(s);
            answer
        },
    }
}

fn same(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) != len(b)) { return false; } else { };
    loop (i = usize(0)) {
        if (i < len(a) && i < len(b)) {
            if (read(element(a, i)) == read(element(b, i))) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn route_is(g: ref<read,Graph>, from: usize, to: usize, want: span<read,u8>) -> bool {
    match try_heap_array<u8>(usize(40)) {
        None => { false },
        Some(buffer) => {
            let ok = loan_write(buffer) { |w|
                let out = array_span(w);
                match shortest(g, from, to, out) {
                    None => { len(want) == usize(0) },
                    Some(size) => { if (size <= len(out)) { same(subspan(out, usize(0), size), want) } else { false } },
                }
            };
            release_heap(buffer);
            ok
        },
    }
}

fn clear_labels(labels: span<write,usize>) -> unit {
    loop (i = usize(0)) {
        if (i < len(labels)) {
            store(element(labels, i), nobody());
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn walk_component(g: ref<read,Graph>, labels: span<write,usize>, queue: span<write,usize>, root: usize) -> unit {
    let links = array_span(g@links);
    if (root >= len(labels) || len(queue) == usize(0)) { return unit; } else { };
    store(element(labels, root), root);
    store(element(queue, usize(0)), root);
    let ends = usize(1);
    loan_write(ends) { |e|
        loop (head = usize(0)) {
            if (head < read(e) && head < len(queue)) {
                visit_neighbours(links, labels, queue, e, read(element(queue, head)), root);
                continue(head + usize(1));
            } else { break unit; }
        }
    }
}

fn visit_neighbours(links: span<read,Edge>, labels: span<write,usize>, queue: span<write,usize>, end: ref<write,usize>, node: usize, root: usize) -> unit {
    loop (i = usize(0)) {
        if (i < len(links)) {
            let link = read(element(links, i));
            let other = if (link@from == node) { link@to } else { if (link@to == node) { link@from } else { node } };
            let last = read(end);
            if (other < len(labels) && last < len(queue)) {
                if (read(element(labels, other)) == nobody()) {
                    store(element(labels, other), root);
                    store(element(queue, last), other);
                    store(end, last + usize(1));
                } else { };
            } else { };
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn label_components(g: ref<read,Graph>, labels: span<write,usize>, queue: span<write,usize>) -> usize {
    clear_labels(labels);
    loop (node = usize(0), count = usize(0)) {
        if (node < len(labels)) {
            assert(count <= node);
            if (read(element(labels, node)) == nobody()) {
                walk_component(g, labels, queue, node);
                continue(node + usize(1), count + usize(1));
            } else { continue(node + usize(1), count); }
        } else { break count; }
    }
}

fn count_components(g: ref<read,Graph>) -> usize {
    let nodes = read(g@nodes);
    match try_heap_array<usize>(nodes) {
        None => { usize(0) },
        Some(labels) => {
            match try_heap_array<usize>(nodes) {
                None => { release_heap(labels); usize(0) },
                Some(queue) => {
                    let count = loan_write(labels) { |l|
                        loan_write(queue) { |q| label_components(g, array_span(l), array_span(q)) }
                    };
                    release_heap(queue);
                    release_heap(labels);
                    count
                },
            }
        },
    }
}

fn visit(starts: span<read,usize>, links: span<read,Edge>, marks: span<write,u8>, order: span<write,usize>, left: ref<write,usize>, node: usize, depth: usize) -> bool {
    if (node >= len(marks) || depth == usize(0)) { return false; } else { };
    let mark = read(element(marks, node));
    if (mark == u8(2)) { return true; } else { };
    if (mark == u8(1)) { return false; } else { };
    if (node >= len(starts) || len(starts) - node < usize(2)) { return false; } else { };
    store(element(marks, node), u8(1));
    let end = read(element(starts, node + usize(1)));
    let ok = loop (i = read(element(starts, node))) {
        if (i < end && i < len(links)) {
            let link = read(element(links, i));
            if (visit(starts, links, marks, order, left, link@to, depth - usize(1))) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    };
    if (!ok) { return false; } else { };
    store(element(marks, node), u8(2));
    let free = read(left);
    if (free == usize(0) || free > len(order)) { return false; } else { };
    store(element(order, free - usize(1)), node);
    store(left, free - usize(1));
    true
}

fn dependency_order(g: ref<read,Graph>, marks: span<write,u8>, order: span<write,usize>) -> bool {
    let starts = array_span(g@starts);
    let links = array_span(g@links);
    let left = len(order);
    loan_write(left) { |l|
        loop (node = usize(0)) {
            if (node < len(marks)) {
                if (visit(starts, links, marks, order, l, node, len(marks) + usize(1))) { continue(node + usize(1)); } else { break false; }
            } else { break true; }
        }
    }
}

fn position(order: span<read,usize>, node: usize) -> usize {
    loop (i = usize(0)) {
        if (i < len(order)) {
            if (read(element(order, i)) == node) { break i; } else { continue(i + usize(1)); }
        } else { break nobody(); }
    }
}

fn respects(g: ref<read,Graph>, order: span<read,usize>) -> bool {
    let links = array_span(g@links);
    loop (i = usize(0)) {
        if (i < len(links)) {
            let link = read(element(links, i));
            if (position(order, link@from) < position(order, link@to)) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn has_order(g: ref<read,Graph>) -> bool {
    let nodes = read(g@nodes);
    if (nodes > usize(1000)) { return false; } else { };
    match try_heap_array<u8>(nodes) {
        None => { false },
        Some(marks) => {
            match try_heap_array<usize>(nodes) {
                None => { release_heap(marks); false },
                Some(order) => {
                    let ok = loan_write(marks) { |m| loan_write(order) { |o|
                        let sorted = array_span(o);
                        dependency_order(g, array_span(m), sorted) && respects(g, sorted)
                    } };
                    release_heap(order);
                    release_heap(marks);
                    ok
                },
            }
        },
    }
}

fn check_town(g: ref<read,Graph>) -> unit {
    let far = Array<u8,12>{
        u8(48), u8(62), u8(50), u8(62), u8(49), u8(62), u8(51), u8(62), u8(52), u8(61), u8(50), u8(48)
    };
    let near = Array<u8,5>{u8(50), u8(62), u8(49), u8(61), u8(50)};
    let nowhere = Array<u8,0>{};
    let a = loan_read(far) { |r| route_is(g, usize(0), usize(4), array_span(r)) };
    assert(a);
    let b = loan_read(near) { |r| route_is(g, usize(2), usize(1), array_span(r)) };
    assert(b);
    let c = loan_read(nowhere) { |r| route_is(g, usize(4), usize(0), array_span(r)) };
    assert(c);
    let groups = count_components(g);
    assert(groups == usize(3));
    let ordered = has_order(g);
    assert(ordered);
}

fn main() -> unit {
    let town = Array<u8,49>{
        u8(48), u8(32), u8(49), u8(32), u8(52), u8(10), u8(48), u8(32), u8(50), u8(32), u8(49), u8(10), u8(50), u8(32), u8(49), u8(32),
        u8(50), u8(10), u8(49), u8(32), u8(51), u8(32), u8(53), u8(10), u8(50), u8(32), u8(51), u8(32), u8(56), u8(10), u8(51), u8(32),
        u8(52), u8(32), u8(49), u8(50), u8(10), u8(53), u8(32), u8(54), u8(32), u8(49), u8(10), u8(57), u8(32), u8(49), u8(32), u8(49),
        u8(10)
    };
    let ring = Array<u8,17>{
        u8(48), u8(32), u8(49), u8(32), u8(49), u8(32), u8(49), u8(32), u8(50), u8(32), u8(49), u8(32), u8(50), u8(32), u8(48), u8(32),
        u8(49)
    };
    match loan_read(town) { |r| build_graph(array_span(r), usize(8), usize(20)) } {
        None => { assert(false); },
        Some(g) => {
            assert(g@edges == usize(7));
            loan_read(g) { |r| check_town(r) };
            end_graph(g);
        },
    };
    match loan_read(ring) { |r| build_graph(array_span(r), usize(3), usize(3)) } {
        None => { assert(false); },
        Some(g) => {
            let ordered = loan_read(g) { |r| has_order(r) };
            assert(!ordered);
            end_graph(g);
        },
    };
}
