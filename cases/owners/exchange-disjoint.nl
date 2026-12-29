struct Pocket { contents: HeapArray<u8>, tag: u8 }
struct Pair { chosen: Pocket, neighbor: Pocket }
sum Took { Displaced(HeapArray<u8>), Unchanged, }
fn replace_small(dst: ref<write,Pocket>) -> Took {
    match try_heap_array<u8>(usize(2)) {
        None => { Took::Unchanged },
        Some(fresh) => { Took::Displaced(replace(dst@contents, fresh)) },
    }
}
fn via(dst: ref<write,Pocket>, tag_target: ref<write,Pocket>) -> Took {
    store(tag_target@tag, u8(109));
    replace_small(dst)
}
fn handle(r: Took) -> bool {
    match r {
        Displaced(prior) => {
            let n = loan_read(prior) { |p| len(array_span(p)) };
            assert(n == usize(7));
            release_heap(prior);
            true
        },
        Unchanged => { false },
    }
}

fn work(pair: ref<write,Pair>) -> unit {
    let chosen = pair@chosen;
    let neighbor = pair@neighbor;
    let left_before = len(array_span(chosen@contents));
    let sibling = array_span(neighbor@contents);
    let result = via(chosen, neighbor);
    let changed = handle(result);
    let n = len(array_span(chosen@contents));
    if (changed) { assert(n == usize(2)) } else { assert(n == usize(7)) };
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
                    let p = Pair {
                        chosen: Pocket { contents: a, tag: u8(17) },
                        neighbor: Pocket { contents: b, tag: u8(23) }
                    };
                    loan_write(p) { |r| work(r) };
                    let Pair { chosen, neighbor } = p;
                    let Pocket { contents: x, tag: ax } = chosen;
                    let Pocket { contents: y, tag: by } = neighbor;
                    release_heap(x);
                    release_heap(y)
                },
            }
        },
    }
}
