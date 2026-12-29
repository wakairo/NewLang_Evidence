from pathlib import Path
import json

dest = Path("exchange-controls")
dest.mkdir()
header = """struct Pocket { contents: HeapArray<u8>, tag: u8 }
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
"""
single = """fn main() -> unit {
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
"""
paired = """fn main() -> unit {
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
"""
single_work = """fn work(dst: ref<write,Pocket>, fresh: HeapArray<u8>) -> unit {
    let result = via(dst, dst, fresh);
    consume_displaced_f24(result);
    let n = len(array_span(dst@contents));
    assert(n == usize(2));
    let tag = read(dst@tag);
    assert(tag == u8(109))
}
"""
paired_work = """fn work(pair: ref<write,Pair>, fresh: HeapArray<u8>) -> unit {
    let chosen = pair@chosen;
    let neighbor = pair@neighbor;
    let sibling = array_span(neighbor@contents);
    let result = via(chosen, neighbor, fresh);
    consume_displaced_f24(result);
    let n = len(array_span(chosen@contents));
    assert(n == usize(2));
    assert(len(sibling) == usize(3));
    let mark = read(neighbor@tag);
    assert(mark == u8(109))
}
"""
cases = {}
def add(name, source, expectation, trace=None):
    (dest / (name + ".nl")).write_text(header + source)
    record = {"language": "accept" if trace else "reject", "expected": expectation}
    if trace:
        record["trace"] = trace
    cases[name] = record

add("exchange-disjoint-split", paired_work + paired, "disjoint actuals with live sibling and Change; keep selected lengths and release each owner",
    {"0": "A1 A2 A3 F1 F3 F2", "1": "N1", "2": "A1 N2 F1", "3": "A1 A2 N3 F1 F2"})
add("same-actual-split", single_work + single, "same actual root must fall back; separate fields permit this call",
    {"0": "A1 A2 F1 F2", "1": "N1", "2": "A1 N2 F1"})
add("same-actual-live-element-split", single_work.replace(
    "    let result = via(dst, dst, fresh);",
    "    let s = array_span(dst@contents);\n    let old = element(s, usize(0));\n    let result = via(dst, dst, fresh);\n    let v = read(old);") + single, "same actual with the old element live must be refused")
add("stale-field-length-split", paired_work.replace(
    "    let result = via(chosen, neighbor, fresh);",
    "    let earlier = len(array_span(chosen@contents));\n    let result = via(chosen, neighbor, fresh);").replace(
    "    let n = len(array_span(chosen@contents));\n    assert(n == usize(2));",
    """    if (usize(5) < earlier) {
        let s = array_span(chosen@contents);
        let v = read(element(s, usize(5)));
        assert(v == u8(0))
    } else { unit };""") + paired, "length of replaced array cannot bound an element in the new array")
(dest / "oracle.json").write_text(json.dumps(cases, indent=2) + "\n")
