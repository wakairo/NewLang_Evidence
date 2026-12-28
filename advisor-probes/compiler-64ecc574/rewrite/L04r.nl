struct Edge { from: usize, to: usize, weight: u32 }
struct Arc { to: usize, weight: u32 }
struct Entry { cost: u32, node: usize }
struct Graph { offsets: HeapArray<usize>, arcs: HeapArray<Arc>, nodes: usize }
struct Queue { entries: HeapArray<Entry>, used: usize }

sum GraphResult { Built(Graph), BadEdge(usize), NoMemory, }

fn unreachable_cost() -> u32 { u32(4294967295) }

fn first_bad_edge(edges: span<read,Edge>, nodes: usize) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < len(edges)) {
            let e = read(element(edges, i));
            if (e@from < nodes && e@to < nodes) {
                continue(i + usize(1));
            } else { break Option<usize>::Some(i); }
        } else { break Option<usize>::None; }
    }
}

fn count_starts(edges: span<read,Edge>, offsets: span<write,usize>) -> unit {
    loop (i = usize(0)) {
        if (i < len(edges)) {
            let e = read(element(edges, i));
            let at = e@from;
            if (at < len(offsets) && at + usize(1) < len(offsets)) {
                let cell = element(offsets, at + usize(1));
                let old = read(cell);
                assert(old <= i);
                store(cell, old + usize(1));
            } else { };
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn add_up(offsets: span<write,usize>) -> unit {
    loop (i = usize(1), total = usize(0)) {
        if (i < len(offsets)) {
            let cell = element(offsets, i);
            let here = read(cell);
            assert(here <= usize(1000000) && total <= usize(1000000));
            store(cell, total + here);
            continue(i + usize(1), total + here);
        } else { break unit; }
    }
}

fn place_arcs(edges: span<read,Edge>, offsets: span<read,usize>, next: span<write,usize>, arcs: span<write,Arc>) -> bool {
    if (len(offsets) < len(next)) {
        return false;
    } else { };
    copy_elements(next, subspan(offsets, usize(0), len(next)));
    loop (i = usize(0)) {
        if (i < len(edges)) {
            let e = read(element(edges, i));
            if (e@from < len(next)) {
                let cell = element(next, e@from);
                let at = read(cell);
                if (at < len(arcs)) {
                    store(element(arcs, at), Arc { to: e@to, weight: e@weight });
                    store(cell, at + usize(1));
                    continue(i + usize(1));
                } else { break false; }
            } else { break false; }
        } else { break true; }
    }
}

fn fill_graph(edges: span<read,Edge>, graph: ref<write,Graph>) -> bool {
    match try_heap_array<usize>(read(graph@nodes)) {
        None => { false },
        Some(next) => {
            let offsets = array_span(graph@offsets);
            count_starts(edges, offsets);
            add_up(offsets);
            let placed = loan_write(next) { |w|
                place_arcs(edges, offsets, array_span(w), array_span(graph@arcs))
            };
            release_heap(next);
            placed
        },
    }
}

fn end_graph(graph: Graph) -> unit {
    let Graph { offsets, arcs, nodes } = graph;
    release_heap(arcs);
    release_heap(offsets)
}

fn build_graph(edges: span<read,Edge>, nodes: usize) -> GraphResult {
    if (nodes > usize(100000)) {
        return GraphResult::NoMemory;
    } else { };
    match first_bad_edge(edges, nodes) {
        Some(at) => { return GraphResult::BadEdge(at); },
        None => { unit },
    };
    let offsets = match try_heap_array<usize>(nodes + usize(1)) {
        None => { return GraphResult::NoMemory; },
        Some(b) => { b },
    };
    let arcs = match try_heap_array<Arc>(len(edges)) {
        None => {
            release_heap(offsets);
            return GraphResult::NoMemory;
        },
        Some(b) => { b },
    };
    let graph = Graph { offsets: offsets, arcs: arcs, nodes: nodes };
    let filled = loan_write(graph) { |w| fill_graph(edges, w) };
    if (filled) {
        GraphResult::Built(graph)
    } else {
        end_graph(graph);
        GraphResult::NoMemory
    }
}

fn arcs_start(graph: ref<read,Graph>, node: usize) -> usize {
    let offsets = array_span(graph@offsets);
    if (node < len(offsets)) { read(element(offsets, node)) } else { usize(0) }
}

fn arcs_end(graph: ref<read,Graph>, node: usize) -> usize {
    let offsets = array_span(graph@offsets);
    if (node < len(offsets) && node + usize(1) < len(offsets)) {
        read(element(offsets, node + usize(1)))
    } else { usize(0) }
}

fn reach(offsets: span<read,usize>, arcs: span<read,Arc>, seen: span<write,bool>, node: usize) -> usize {
    if (node >= len(seen)) {
        return usize(0);
    } else { };
    if (read(element(seen, node))) {
        return usize(0);
    } else { };
    store(element(seen, node), true);
    let end = if (node < len(offsets) && node + usize(1) < len(offsets)) { read(element(offsets, node + usize(1))) } else { usize(0) };
    loop (i = if (node < len(offsets)) { read(element(offsets, node)) } else { usize(0) }, count = usize(1)) {
        if (i < end && i < len(arcs)) {
            let arc = read(element(arcs, i));
            let more = reach(offsets, arcs, seen, arc@to);
            assert(count <= usize(100000) && more <= usize(100000));
            continue(i + usize(1), count + more);
        } else { break count; }
    }
}

fn count_reachable(graph: ref<read,Graph>, start: usize) -> usize {
    match try_heap_array<bool>(read(graph@nodes)) {
        None => { usize(0) },
        Some(seen) => {
            let count = loan_write(seen) { |w| reach(array_span(graph@offsets), array_span(graph@arcs), array_span(w), start) };
            release_heap(seen);
            count
        },
    }
}

fn raise(entries: span<write,Entry>, start: usize) -> unit {
    loop (at = start) {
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

fn lower(entries: span<write,Entry>) -> unit {
    loop (at = usize(0)) {
        if (at < len(entries) / usize(2)) {
            let left = at * usize(2) + usize(1);
            let right = left + usize(1);
            let left_entry = read(element(entries, left));
            let cheaper = if (right < len(entries)) {
                let right_entry = read(element(entries, right));
                if (right_entry@cost < left_entry@cost) { right } else { left }
            } else { left };
            let here = element(entries, at);
            let below = element(entries, cheaper);
            if (read(below@cost) < read(here@cost)) {
                swap(here, below);
                continue(cheaper);
            } else { break unit; }
        } else { break unit; }
    }
}

fn enqueue(queue: ref<write,Queue>, entry: Entry) -> bool {
    let used = read(queue@used);
    let entries = array_span(queue@entries);
    if (used < len(entries)) {
        store(element(entries, used), entry);
        raise(subspan(entries, usize(0), used + usize(1)), used);
        store(queue@used, used + usize(1));
        true
    } else { false }
}

fn dequeue(queue: ref<write,Queue>) -> Option<Entry> {
    let used = read(queue@used);
    let entries = array_span(queue@entries);
    if (used == usize(0) || used > len(entries)) {
        Option<Entry>::None
    } else {
        let last = used - usize(1);
        let top = read(element(entries, usize(0)));
        swap(element(entries, usize(0)), element(entries, last));
        lower(subspan(entries, usize(0), last));
        store(queue@used, last);
        Option<Entry>::Some(top)
    }
}

fn relax(queue: ref<write,Queue>, costs: span<write,u32>, previous: span<write,usize>, entry: Entry, arc: Arc) -> bool {
    let to = arc@to;
    if (to < len(costs) && to < len(previous) && arc@weight < unreachable_cost() - entry@cost) {
        let cost = entry@cost + arc@weight;
        if (cost < read(element(costs, to))) {
            store(element(costs, to), cost);
            store(element(previous, to), entry@node);
            enqueue(queue, Entry { cost: cost, node: to })
        } else { true }
    } else { false }
}

fn relax_all(
    graph: ref<read,Graph>,
    queue: ref<write,Queue>,
    costs: span<write,u32>,
    previous: span<write,usize>,
    entry: Entry
) -> bool {
    let arcs = array_span(graph@arcs);
    let end = arcs_end(graph, entry@node);
    loop (i = arcs_start(graph, entry@node)) {
        if (i < end && i < len(arcs)) {
            if (relax(queue, costs, previous, entry, read(element(arcs, i)))) {
                continue(i + usize(1));
            } else { break false; }
        } else { break true; }
    }
}

fn clear_costs(costs: span<write,u32>) -> unit {
    loop (i = usize(0)) {
        if (i < len(costs)) {
            store(element(costs, i), unreachable_cost());
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn find_costs(
    graph: ref<read,Graph>,
    queue: ref<write,Queue>,
    costs: span<write,u32>,
    previous: span<write,usize>,
    start: usize
) -> bool {
    clear_costs(costs);
    if (start >= len(costs) || start >= len(previous)) {
        return false;
    } else { };
    store(element(costs, start), u32(0));
    store(element(previous, start), start);
    if (!enqueue(queue, Entry { cost: u32(0), node: start })) {
        return false;
    } else { };
    loop () {
        match dequeue(queue) {
            None => { break true; },
            Some(entry) => {
                let at = entry@node;
                let stale = at >= len(costs) || read(element(costs, at)) < entry@cost;
                if (stale || relax_all(graph, queue, costs, previous, entry)) {
                    continue();
                } else { break false; }
            },
        }
    }
}

fn steps_to(costs: span<read,u32>, previous: span<read,usize>, start: usize, goal: usize) -> usize {
    loop (at = goal, steps = usize(1)) {
        if (at < len(previous) && at < len(costs) && steps <= len(previous)) {
            if (at == start) {
                break steps;
            } else {
                if (read(element(costs, at)) == unreachable_cost()) {
                    break usize(0);
                } else { continue(read(element(previous, at)), steps + usize(1)); }
            }
        } else { break usize(0); }
    }
}

struct Route { cost: u32, stops: usize }

fn route_with(graph: ref<read,Graph>, costs: span<write,u32>, start: usize, goal: usize) -> Option<Route> {
    let previous = match try_heap_array<usize>(len(costs)) {
        None => { return Option<Route>::None; },
        Some(b) => { b },
    };
    let entries = match try_heap_array<Entry>(len(array_span(graph@arcs)) + usize(1)) {
        None => {
            release_heap(previous);
            return Option<Route>::None;
        },
        Some(b) => { b },
    };
    let queue = Queue { entries: entries, used: usize(0) };
    let found = loan_write(previous) { |p|
        let from = array_span(p);
        let good = loan_write(queue) { |q| find_costs(graph, q, costs, from, start) };
        if (good && goal < len(costs)) {
            Option<Route>::Some(Route {
                cost: read(element(costs, goal)),
                stops: steps_to(costs, from, start, goal),
            })
        } else { Option<Route>::None }
    };
    let Queue { entries: last_entries, used } = queue;
    release_heap(last_entries);
    release_heap(previous);
    found
}

fn cheapest_route(graph: ref<read,Graph>, start: usize, goal: usize) -> Option<Route> {
    match try_heap_array<u32>(read(graph@nodes)) {
        None => { Option<Route>::None },
        Some(costs) => {
            let route = loan_write(costs) { |w| route_with(graph, array_span(w), start, goal) };
            release_heap(costs);
            route
        },
    }
}

fn count_arrivals(arcs: span<read,Arc>, waiting: span<write,usize>) -> unit {
    loop (i = usize(0)) {
        if (i < len(arcs)) {
            let arc = read(element(arcs, i));
            if (arc@to < len(waiting)) {
                let cell = element(waiting, arc@to);
                let old = read(cell);
                assert(old <= i);
                store(cell, old + usize(1));
            } else { };
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn take_ready(waiting: span<read,usize>, order: span<write,usize>) -> usize {
    loop (node = usize(0), used = usize(0)) {
        if (node < len(waiting) && used < len(order)) {
            if (read(element(waiting, node)) == usize(0)) {
                store(element(order, used), node);
                continue(node + usize(1), used + usize(1));
            } else { continue(node + usize(1), used); }
        } else { break used; }
    }
}

fn finish_node(graph: ref<read,Graph>, waiting: span<write,usize>, order: span<write,usize>, node: usize, start: usize) -> usize {
    let arcs = array_span(graph@arcs);
    let end = arcs_end(graph, node);
    loop (i = arcs_start(graph, node), used = start) {
        if (i < end && i < len(arcs)) {
            let arc = read(element(arcs, i));
            if (arc@to < len(waiting)) {
                let cell = element(waiting, arc@to);
                let left = read(cell);
                if (left == usize(0)) {
                    continue(i + usize(1), used);
                } else {
                    store(cell, left - usize(1));
                    if (left == usize(1) && used < len(order)) {
                        store(element(order, used), arc@to);
                        continue(i + usize(1), used + usize(1));
                    } else { continue(i + usize(1), used); }
                }
            } else { continue(i + usize(1), used); }
        } else { break used; }
    }
}

fn write_order(graph: ref<read,Graph>, waiting: span<write,usize>, order: span<write,usize>) -> usize {
    count_arrivals(array_span(graph@arcs), waiting);
    loop (done = usize(0), used = take_ready(waiting, order)) {
        if (done < used && done < len(order)) {
            let node = read(element(order, done));
            continue(done + usize(1), finish_node(graph, waiting, order, node, used));
        } else { break used; }
    }
}

fn topological_order(graph: ref<read,Graph>, order: span<write,usize>) -> bool {
    match try_heap_array<usize>(read(graph@nodes)) {
        None => { false },
        Some(waiting) => {
            let used = loan_write(waiting) { |w| write_order(graph, array_span(w), order) };
            release_heap(waiting);
            used == read(graph@nodes)
        },
    }
}

fn root_of(parents: span<read,usize>, node: usize) -> usize {
    if (node < len(parents)) {
        let parent = read(element(parents, node));
        if (parent == node) { node } else { root_of(parents, parent) }
    } else { node }
}

fn join_edges(edges: span<read,Edge>, parents: span<write,usize>) -> usize {
    loop (i = usize(0), groups = len(parents)) {
        if (i < len(edges)) {
            let e = read(element(edges, i));
            let a = root_of(parents, e@from);
            let b = root_of(parents, e@to);
            if (a != b && a < len(parents) && groups > usize(0)) {
                store(element(parents, a), b);
                continue(i + usize(1), groups - usize(1));
            } else { continue(i + usize(1), groups); }
        } else { break groups; }
    }
}

fn count_groups(edges: span<read,Edge>, nodes: usize) -> usize {
    match try_heap_array<usize>(nodes) {
        None => { usize(0) },
        Some(parents) => {
            let groups = loan_write(parents) { |w|
                let cells = array_span(w);
                loop (i = usize(0)) {
                    if (i < len(cells)) {
                        store(element(cells, i), i);
                        continue(i + usize(1));
                    } else { break unit; }
                };
                join_edges(edges, cells)
            };
            release_heap(parents);
            groups
        },
    }
}

fn check_graph(graph: ref<read,Graph>) -> unit {
    let reachable = count_reachable(graph, usize(0));
    let from_side = count_reachable(graph, usize(5));
    assert(reachable == usize(5) && from_side == usize(2));
    match cheapest_route(graph, usize(0), usize(4)) {
        None => { assert(false) },
        Some(route) => { assert(route@cost == u32(11) && route@stops == usize(5)) },
    };
    match cheapest_route(graph, usize(0), usize(6)) {
        None => { assert(false) },
        Some(route) => { assert(route@cost == u32(4294967295) && route@stops == usize(0)) },
    };
    let order = Array<usize,7>{usize(0), usize(0), usize(0), usize(0), usize(0), usize(0), usize(0)};
    let sorted = loan_write(order) { |w| topological_order(graph, array_span(w)) };
    let third = loan_read(order) { |r| read(element(array_span(r), usize(2))) };
    let last = loan_read(order) { |r| read(element(array_span(r), usize(6))) };
    assert(sorted && third == usize(2) && last == usize(4));
}

fn result_code(result: GraphResult) -> usize {
    match result {
        Built(graph) => {
            end_graph(graph);
            usize(0)
        },
        BadEdge(at) => { if (at < usize(100)) { at + usize(1) } else { usize(100) } },
        NoMemory => { usize(200) },
    }
}

fn main() -> unit {
    let edges = Array<Edge,8>{
        Edge { from: usize(0), to: usize(1), weight: u32(4) },
        Edge { from: usize(0), to: usize(2), weight: u32(1) },
        Edge { from: usize(2), to: usize(1), weight: u32(2) },
        Edge { from: usize(1), to: usize(3), weight: u32(5) },
        Edge { from: usize(2), to: usize(3), weight: u32(8) },
        Edge { from: usize(3), to: usize(4), weight: u32(3) },
        Edge { from: usize(5), to: usize(6), weight: u32(1) },
        Edge { from: usize(2), to: usize(4), weight: u32(11) }
    };
    let built = loan_read(edges) { |r| build_graph(array_span(r), usize(7)) };
    match built {
        Built(graph) => {
            loan_read(graph) { |g| check_graph(g) };
            end_graph(graph)
        },
        BadEdge(at) => { assert(false) },
        NoMemory => { assert(false) },
    };
    let groups = loan_read(edges) { |r| count_groups(array_span(r), usize(7)) };
    assert(groups == usize(2));
    let too_few_nodes = loan_read(edges) { |r| result_code(build_graph(array_span(r), usize(5))) };
    assert(too_few_nodes == usize(7));
    loan_write(edges) { |w|
        store(element(array_span(w), usize(5)), Edge { from: usize(3), to: usize(0), weight: u32(3) })
    };
    let circular = loan_read(edges) { |r| build_graph(array_span(r), usize(7)) };
    match circular {
        Built(graph) => {
            let order = Array<usize,7>{usize(0), usize(0), usize(0), usize(0), usize(0), usize(0), usize(0)};
            let sorted = loan_read(graph) { |g| loan_write(order) { |w| topological_order(g, array_span(w)) } };
            end_graph(graph);
            assert(!sorted)
        },
        BadEdge(at) => { assert(false) },
        NoMemory => { assert(false) },
    }
}
