struct Color { range: u64, text: HeapArray<u8> }
fn copy_text(from: span<read,u8>, to: span<write,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(from)) {
            if (i < len(to)) { store(element(to, i), read(element(from, i))); continue(i + usize(1)); } else { return unit; }
        } else { return unit; }
    }
}
fn clone_color(c: ref<read,Color>, range: u64) -> Color {
    Color { range: range, text: read(c@text) }
}
fn end_color(c: Color) -> unit { let Color { range, text } = c; release_heap(text) }
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => {
            let c = Color { range: u64(2), text: b };
            let d = loan_read(c) { |r| clone_color(r, u64(1)) };
            end_color(d);
            end_color(c)
        },
    }
}
