struct Pocket { contents: HeapArray<u8>, tag: u8 }
struct Pair { chosen: Pocket, neighbor: Pocket }
sum Took { Displaced(HeapArray<u8>), Unchanged, }
fn exchange(dst: ref<write,Pocket>, fresh: HeapArray<u8>) -> Took {
    let old = replace(dst@contents, fresh);
    Took::Displaced(old)
}
fn via(dst: ref<write,Pocket>, tag_target: ref<write,Pocket>, fresh: HeapArray<u8>) -> Took {
    store(tag_target@tag, u8(109));
    exchange(dst, fresh)
}
fn consume_displaced_f24(result: Took) -> unit {
    match result {
        Displaced(prior) => {
            let n = loan_read(prior) { |p| len(array_span(p)) };
            assert(n == usize(7));
            release_heap(prior)
        },
        Unchanged => { unit },
    }
}
fn work(pair: ref<write,Pair>, fresh: HeapArray<u8>) -> unit {
    let chosen = pair@chosen;
    let neighbor = pair@neighbor;
    let sibling = array_span(neighbor@contents);
    let earlier = len(array_span(chosen@contents));
    let result = via(chosen, neighbor, fresh);
    consume_displaced_f24(result);
    if (usize(5) < earlier) {
        let s = array_span(chosen@contents);
        let v = read(element(s, usize(5)));
        assert(v == u8(0))
    } else { unit };
    assert(len(sibling) == usize(3));
    let mark = read(neighbor@tag);
    assert(mark == u8(109))
}
fn main() -> unit {
    match try_heap_array<u8>(usize(7)) {
        None => { unit },
        Some(a) => {
            match try_heap_array<u8>(usize(3)) {
                None => { release_heap(a) },
                Some(b) => {
                    match try_heap_array<u8>(usize(2)) {
                        None => { release_heap(a); release_heap(b) },
                        Some(fresh) => {
                            let p = Pair {
                                chosen: Pocket { contents: a, tag: u8(17) },
                                neighbor: Pocket { contents: b, tag: u8(23) }
                            };
                            loan_write(p) { |r| work(r, fresh) };
                            let Pair { chosen, neighbor } = p;
                            let Pocket { contents: x, tag: xt } = chosen;
                            let Pocket { contents: y, tag: yt } = neighbor;
                            release_heap(x);
                            release_heap(y)
                        },
                    }
                },
            }
        },
    }
}
