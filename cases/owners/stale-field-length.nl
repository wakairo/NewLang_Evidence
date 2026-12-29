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

fn work(dst: ref<write,Pocket>) -> unit {
    let old = len(array_span(dst@contents));
    let r = via(dst, dst);
    let changed = handle(r);

    if (changed && usize(5) < old) {
        let refreshed = array_span(dst@contents);
        let v = read(element(refreshed, usize(5)));
    } else { unit };

    let tag = read(dst@tag);
    assert(tag == u8(109))
}
fn main() -> unit {
    match try_heap_array<u8>(usize(7)) {
        None => { unit },
        Some(a) => {
            let p = Pocket { contents: a, tag: u8(17) };
            loan_write(p) { |w| work(w) };
            let Pocket { contents, tag } = p;
            release_heap(contents)
        },
    }
}
