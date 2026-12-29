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
fn work(dst: ref<write,Pocket>, fresh: HeapArray<u8>) -> unit {
    let s = array_span(dst@contents);
    if (usize(0) < len(s)) {
        let element_before = element(s, usize(0));
        let result = via(dst, dst, fresh);
        let value_after = read(element_before);
        assert(value_after == u8(0));
        consume_displaced_f24(result)
    } else { release_heap(fresh) }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(7)) {
        None => { unit },
        Some(a) => {
            match try_heap_array<u8>(usize(2)) {
                None => { release_heap(a) },
                Some(fresh) => {
                    let p = Pocket { contents: a, tag: u8(17) };
                    loan_write(p) { |r| work(r, fresh) };
                    let Pocket { contents, tag } = p;
                    release_heap(contents)
                },
            }
        },
    }
}
