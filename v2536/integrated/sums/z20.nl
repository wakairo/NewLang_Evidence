struct GzFile { mode: i32, input: HeapArray<u8>, output: HeapArray<u8> }
fn free_state(f: GzFile) -> unit { let GzFile { mode, input, output } = f; release_heap(input); release_heap(output) }
fn gzclose_r(f: GzFile) -> i32 { free_state(f); i32(1) }
fn gzclose_w(f: GzFile) -> i32 { free_state(f); i32(2) }
fn gzclose(file: Option<GzFile>) -> i32 {
    match file {
        None => { i32(-2) },
        Some(f) => {
            let mode = loan_read(f) { |r| read(r@mode) };
            if (mode == i32(7247)) { gzclose_r(f) } else { gzclose_w(f) }
        },
    }
}
fn open(mode: i32) -> Option<GzFile> {
    let a = match try_heap_array<u8>(usize(8)) { None => { return Option<GzFile>::None; }, Some(x) => { x }, };
    let b = match try_heap_array<u8>(usize(8)) { None => { release_heap(a); return Option<GzFile>::None; }, Some(x) => { x }, };
    Option<GzFile>::Some(GzFile { mode: mode, input: a, output: b })
}
fn main() -> unit {
    let r = gzclose(open(i32(7247))); let w = gzclose(open(i32(31153))); let n = gzclose(Option<GzFile>::None);
    assert(n == i32(-2)); assert(r == i32(1) || r == i32(-2)); assert(w == i32(2) || w == i32(-2)); unit
}
