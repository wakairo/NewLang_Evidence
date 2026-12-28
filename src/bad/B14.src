struct Road {
    from: u32,
    to: u32,
    minutes: u32,
    both_ways: bool
}

struct Link {
    to: u32,
    minutes: u32
}

struct Graph {
    first_link: HeapArray<usize>,
    links: HeapArray<Link>
}

struct Waiting {
    minutes: u64,
    place: u32
}

struct Search {
    best: HeapArray<u64>,
    previous: HeapArray<u32>,
    settled: HeapArray<bool>,
    queue: HeapArray<Waiting>,
    queued: usize
}

struct Route {
    minutes: u64,
    stops: usize
}

sum Built {
    Ready(Graph),
    BadRoad(usize),
    NoMemory,
}

sum Found {
    Arrived(Route),
    Unreachable,
    NoSuchPlace,
    RouteTooLong,
}

fn far_away() -> u64 { u64(18446744073709551615) }

fn nowhere() -> u32 { u32(4294967295) }

fn check_roads(roads: span<read,Road>, places: usize) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < len(roads)) {
            let road = read(element(roads, i));
            if (usize(road@from) < places && usize(road@to) < places) {
                continue(i + usize(1));
            } else {
                return Option<usize>::Some(i);
            }
        } else {
            return Option<usize>::None;
        }
    }
}

fn count_links(roads: span<read,Road>) -> usize {
    loop (i = usize(0), count = usize(0)) {
        if (i < len(roads) && count < usize(1000000)) {
            let road = read(element(roads, i));
            let added = if (road@both_ways) { usize(2) } else { usize(1) };
            continue(i + usize(1), count + added);
        } else {
            return count;
        }
    }
}

fn raise(cells: span<write,usize>, at: usize) -> unit {
    if (at < len(cells)) {
        let cell = element(cells, at);
        let old = read(cell);
        if (old < usize(1000000)) {
            store(cell, old + usize(1));
        } else {
        };
    } else {
    };
}

fn count_departures(roads: span<read,Road>, counts: span<write,usize>) -> unit {
    loop (i = usize(0)) {
        if (i < len(roads)) {
            let road = read(element(roads, i));
            raise(counts, usize(road@from) + usize(1));
            if (road@both_ways) {
                raise(counts, usize(road@to) + usize(1));
            } else {
            };
            continue(i + usize(1));
        } else {
            break unit;
        }
    }
}

fn accumulate(counts: span<write,usize>) -> unit {
    loop (i = usize(0), running = usize(0)) {
        if (i < len(counts)) {
            let cell = element(counts, i);
            let here = read(cell);
            if (running <= usize(1000000) && here <= usize(1000000)) {
                store(cell, running + here);
                continue(i + usize(1), running + here);
            } else {
                break unit;
            }
        } else {
            break unit;
        }
    }
}

fn add_link(next: span<write,usize>, links: span<write,Link>, from: u32, link: Link) -> unit {
    let at = usize(from);
    if (at < len(next)) {
        let slot = read(element(next, at));
        if (slot < len(links)) {
            store(element(links, slot), link);
            store(element(next, at), slot + usize(1));
        } else {
        };
    } else {
    };
}

fn place_links(roads: span<read,Road>, next: span<write,usize>, links: span<write,Link>) -> unit {
    loop (i = usize(0)) {
        if (i < len(roads)) {
            let road = read(element(roads, i));
            add_link(next, links, road@from, Link { to: road@to, minutes: road@minutes });
            if (road@both_ways) {
                add_link(next, links, road@to, Link { to: road@from, minutes: road@minutes });
            } else {
            };
            continue(i + usize(1));
        } else {
            break unit;
        }
    }
}

fn fill_graph(graph: ref<write,Graph>, roads: span<read,Road>, next: span<write,usize>) -> bool {
    let first_link = array_span(graph@first_link);
    count_departures(roads, first_link);
    accumulate(first_link);
    if (len(next) == len(first_link)) {
        copy_elements(next, first_link);
        place_links(roads, next, array_span(graph@links));
        true
    } else {
        false
    }
}

fn close_graph(graph: Graph) -> unit {
    let Graph { first_link, links } = graph;
    release_heap(first_link);
    release_heap(links)
}

fn build_graph(roads: span<read,Road>, places: usize) -> Built {
    if (places > usize(100000)) {
        return Built::NoMemory;
    } else {
    };
    match check_roads(roads, places) {
        Some(at) => { return Built::BadRoad(at); },
        None => { unit },
    };
    match try_heap_array<usize>(places + usize(1)) {
        None => { Built::NoMemory },
        Some(first_link) => {
            match try_heap_array<Link>(count_links(roads)) {
                None => {
                    release_heap(first_link);
                    Built::NoMemory
                },
                Some(links) => {
                    let graph = Graph { first_link: first_link, links: links };
                    match try_heap_array<usize>(places + usize(1)) {
                        None => {
                            close_graph(graph);
                            Built::NoMemory
                        },
                        Some(next) => {
                            let filled = loan_write(graph) { |g|
                                loan_write(next) { |n| fill_graph(g, roads, array_span(n)) }
                            };
                            release_heap(next);
                            if (filled) {
                                Built::Ready(graph)
                            } else {
                                close_graph(graph);
                                release_heap(next);
                                Built::NoMemory
                            }
                        },
                    }
                },
            }
        },
    }
}

fn open_search(places: usize, link_count: usize) -> Option<Search> {
    if (link_count > usize(2000000)) {
        return Option<Search>::None;
    } else {
    };
    match try_heap_array<u64>(places) {
        None => { Option<Search>::None },
        Some(best) => {
            match try_heap_array<u32>(places) {
                None => {
                    release_heap(best);
                    Option<Search>::None
                },
                Some(previous) => {
                    match try_heap_array<bool>(places) {
                        None => {
                            release_heap(best);
                            release_heap(previous);
                            Option<Search>::None
                        },
                        Some(settled) => {
                            match try_heap_array<Waiting>(link_count + usize(1)) {
                                None => {
                                    release_heap(best);
                                    release_heap(previous);
                                    release_heap(settled);
                                    Option<Search>::None
                                },
                                Some(queue) => {
                                    Option<Search>::Some(Search {
                                        best: best,
                                        previous: previous,
                                        settled: settled,
                                        queue: queue,
                                        queued: usize(0)
                                    })
                                },
                            }
                        },
                    }
                },
            }
        },
    }
}

fn close_search(search: Search) -> unit {
    let Search { best, previous, settled, queue, queued } = search;
    release_heap(best);
    release_heap(previous);
    release_heap(settled);
    release_heap(queue)
}

fn reset(search: ref<write,Search>) -> unit {
    let best = array_span(search@best);
    let previous = array_span(search@previous);
    let settled = array_span(search@settled);
    loop (i = usize(0)) {
        if (i < len(best) && i < len(previous) && i < len(settled)) {
            store(element(best, i), far_away());
            store(element(previous, i), nowhere());
            store(element(settled, i), false);
            continue(i + usize(1));
        } else {
            break unit;
        }
    };
    store(search@queued, usize(0));
}

fn sift_up(queue: span<write,Waiting>, last: usize) -> unit {
    loop (child = last) {
        if (child == usize(0) || child >= len(queue)) {
            break unit;
        } else {
        };
        let parent = {child - usize(1)} / usize(2);
        if (parent >= len(queue)) {
            break unit;
        } else {
        };
        let above = read(element(queue, parent));
        let here = read(element(queue, child));
        if (here@minutes < above@minutes) {
            swap(element(queue, parent), element(queue, child));
            continue(parent);
        } else {
            break unit;
        }
    }
}

fn sift_down(queue: span<write,Waiting>) -> unit {
    loop (parent = usize(0)) {
        if (parent >= len(queue) || parent > usize(4000000)) {
            break unit;
        } else {
        };
        let left = parent * usize(2) + usize(1);
        let right = left + usize(1);
        if (left >= len(queue)) {
            break unit;
        } else {
        };
        let left_entry = read(element(queue, left));
        let smaller = if (right < len(queue)) {
            let right_entry = read(element(queue, right));
            if (right_entry@minutes < left_entry@minutes) { right } else { left }
        } else {
            left
        };
        if (smaller >= len(queue)) {
            break unit;
        } else {
        };
        let child = read(element(queue, smaller));
        let here = read(element(queue, parent));
        if (child@minutes < here@minutes) {
            swap(element(queue, parent), element(queue, smaller));
            continue(smaller);
        } else {
            break unit;
        }
    }
}

fn enqueue(search: ref<write,Search>, entry: Waiting) -> bool {
    let queue = array_span(search@queue);
    let queued = read(search@queued);
    if (queued < len(queue)) {
        store(element(queue, queued), entry);
        sift_up(queue, queued);
        store(search@queued, queued + usize(1));
        true
    } else {
        false
    }
}

fn dequeue(search: ref<write,Search>) -> Option<Waiting> {
    let queue = array_span(search@queue);
    let queued = read(search@queued);
    if (queued == usize(0) || queued > len(queue)) {
        return Option<Waiting>::None;
    } else {
    };
    let last = queued - usize(1);
    let top = read(element(queue, usize(0)));
    swap(element(queue, usize(0)), element(queue, last));
    sift_down(subspan(queue, usize(0), last));
    store(search@queued, last);
    Option<Waiting>::Some(top)
}

fn improve(search: ref<write,Search>, from: Waiting, link: Link) -> bool {
    let best = array_span(search@best);
    let previous = array_span(search@previous);
    let at = usize(link@to);
    if (at >= len(best) || at >= len(previous)) {
        return false;
    } else {
    };
    let step = u64(link@minutes);
    if (from@minutes > far_away() - step) {
        return false;
    } else {
    };
    let minutes = from@minutes + step;
    if (minutes < read(element(best, at))) {
        store(element(best, at), minutes);
        store(element(previous, at), from@place);
        enqueue(search, Waiting { minutes: minutes, place: link@to })
    } else {
        true
    }
}

fn settle(search: ref<write,Search>, place: u32) -> bool {
    let settled = array_span(search@settled);
    let at = usize(place);
    if (at < len(settled)) {
        let was_settled = replace(element(settled, at), true);
        !was_settled
    } else {
        false
    }
}

fn follow_links(search: ref<write,Search>, graph: ref<read,Graph>, from: Waiting) -> bool {
    let first_link = array_span(graph@first_link);
    let links = array_span(graph@links);
    let at = usize(from@place);
    let after = at + usize(1);
    if (after >= len(first_link)) {
        return false;
    } else {
    };
    let end = read(element(first_link, after));
    loop (i = read(element(first_link, at))) {
        if (i < end && i < len(links)) {
            if (improve(search, from, read(element(links, i)))) {
                continue(i + usize(1));
            } else {
                return false;
            }
        } else {
            return true;
        }
    }
}

fn travel(search: ref<write,Search>, graph: ref<read,Graph>, start: u32) -> bool {
    reset(search);
    let best = array_span(search@best);
    if (usize(start) >= len(best)) {
        return false;
    } else {
    };
    store(element(best, usize(start)), u64(0));
    if (!enqueue(search, Waiting { minutes: u64(0), place: start })) {
        return false;
    } else {
    };
    loop () {
        match dequeue(search) {
            None => { return true; },
            Some(nearest) => {
                if (settle(search, nearest@place)) {
                    if (!follow_links(search, graph, nearest)) {
                        return false;
                    } else {
                    };
                } else {
                };
                continue();
            },
        }
    }
}

fn reverse(stops: span<write,u32>) -> unit {
    loop (low = usize(0), high = len(stops)) {
        if (high > usize(0) && low < high - usize(1) && high <= len(stops)) {
            let last = high - usize(1);
            swap(element(stops, low), element(stops, last));
            continue(low + usize(1), last);
        } else {
            break unit;
        }
    }
}

fn trace_back(search: ref<read,Search>, goal: u32, stops: span<write,u32>) -> Found {
    let best = array_span(search@best);
    let previous = array_span(search@previous);
    let at = usize(goal);
    if (at >= len(best)) {
        return Found::NoSuchPlace;
    } else {
    };
    let minutes = read(element(best, at));
    if (minutes == far_away()) {
        return Found::Unreachable;
    } else {
    };
    loop (place = goal, count = usize(0)) {
        if (count >= len(stops)) {
            return Found::RouteTooLong;
        } else {
        };
        store(element(stops, count), place);
        let here = usize(place);
        let before = if (here < len(previous)) { read(element(previous, here)) } else { nowhere() };
        if (before == nowhere()) {
            let used = count + usize(1);
            reverse(subspan(stops, usize(0), used));
            return Found::Arrived(Route { minutes: minutes, stops: used });
        } else {
            continue(before, count + usize(1));
        }
    }
}

fn town_roads() -> Array<Road,10> {
    Array<Road,10>{
        Road { from: u32(0), to: u32(1), minutes: u32(7), both_ways: true },
        Road { from: u32(0), to: u32(2), minutes: u32(9), both_ways: true },
        Road { from: u32(0), to: u32(5), minutes: u32(14), both_ways: true },
        Road { from: u32(1), to: u32(2), minutes: u32(10), both_ways: true },
        Road { from: u32(1), to: u32(3), minutes: u32(15), both_ways: true },
        Road { from: u32(2), to: u32(3), minutes: u32(11), both_ways: true },
        Road { from: u32(2), to: u32(5), minutes: u32(2), both_ways: true },
        Road { from: u32(3), to: u32(4), minutes: u32(6), both_ways: true },
        Road { from: u32(5), to: u32(4), minutes: u32(9), both_ways: false },
        Road { from: u32(6), to: u32(0), minutes: u32(1), both_ways: false }
    }
}

fn check_route(search: ref<read,Search>, goal: u32, minutes: u64, wanted: span<read,u32>) -> unit {
    let stops = Array<u32,8>{u32(0), u32(0), u32(0), u32(0), u32(0), u32(0), u32(0), u32(0)};
    let found = loan_write(stops) { |w| trace_back(search, goal, array_span(w)) };
    match found {
        Arrived(route) => {
            assert(route@minutes == minutes);
            assert(route@stops == len(wanted))
        },
        Unreachable => { assert(false) },
        NoSuchPlace => { assert(false) },
        RouteTooLong => { assert(false) },
    };
    loan_read(stops) { |r|
        let got = array_span(r);
        loop (i = usize(0)) {
            if (i < len(wanted) && i < len(got)) {
                let stop = read(element(got, i));
                let want = read(element(wanted, i));
                assert(stop == want);
                continue(i + usize(1));
            } else {
                break unit;
            }
        }
    }
}

fn check_town(search: ref<write,Search>, graph: ref<read,Graph>) -> unit {
    let from_station = travel(search, graph, u32(0));
    assert(from_station);
    let to_harbour = Array<u32,4>{u32(0), u32(2), u32(5), u32(4)};
    loan_read(to_harbour) { |r| check_route(search, u32(4), u64(20), array_span(r)) };
    let to_park = Array<u32,3>{u32(0), u32(2), u32(3)};
    loan_read(to_park) { |r| check_route(search, u32(3), u64(20), array_span(r)) };
    let short_list = Array<u32,2>{u32(0), u32(0)};
    let farm = loan_write(short_list) { |w| trace_back(search, u32(6), array_span(w)) };
    let farm_unreachable = match farm {
        Arrived(_) => { false },
        Unreachable => { true },
        NoSuchPlace => { false },
        RouteTooLong => { false },
    };
    assert(farm_unreachable);
    let long_way = loan_write(short_list) { |w| trace_back(search, u32(4), array_span(w)) };
    let too_long = match long_way {
        Arrived(_) => { false },
        Unreachable => { false },
        NoSuchPlace => { false },
        RouteTooLong => { true },
    };
    assert(too_long);
    let from_harbour = travel(search, graph, u32(4));
    assert(from_harbour);
    let back = Array<u32,4>{u32(4), u32(3), u32(2), u32(5)};
    loan_read(back) { |r| check_route(search, u32(5), u64(19), array_span(r)) };
}

fn check_bad_road() -> unit {
    let roads = Array<Road,2>{
        Road { from: u32(0), to: u32(1), minutes: u32(1), both_ways: true },
        Road { from: u32(1), to: u32(2), minutes: u32(1), both_ways: true }
    };
    let built = loan_read(roads) { |r| build_graph(array_span(r), usize(2)) };
    match built {
        Ready(graph) => {
            close_graph(graph);
            assert(false)
        },
        BadRoad(at) => { assert(at == usize(1)) },
        NoMemory => { assert(false) },
    }
}

fn main() -> unit {
    check_bad_road();
    let roads = town_roads();
    let built = loan_read(roads) { |r| build_graph(array_span(r), usize(7)) };
    match built {
        BadRoad(_) => { assert(false) },
        NoMemory => { unit },
        Ready(graph) => {
            let link_count = loan_read(graph@links) { |l| len(array_span(l)) };
            assert(link_count == usize(18));
            match open_search(usize(7), link_count) {
                None => { unit },
                Some(search) => {
                    loan_write(search) { |s|
                        loan_read(graph) { |g| check_town(s, g) }
                    };
                    close_search(search)
                },
            };
            close_graph(graph)
        },
    }
}
