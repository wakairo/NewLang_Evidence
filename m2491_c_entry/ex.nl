fn cfg_value_kind(value: Option<span<read,u8>>) -> u8 {
    match value {
        None => { u8(0) },
        Some(text) => { if (len(text) == usize(0)) { u8(1) } else { u8(2) } },
    }
}
fn cfg_find(text: span<read,u8>, x: u8, out: ref<write,usize>) -> bool {
    store(out, usize(0));
    loop (i = usize(0)) {
        if (i < len(text)) {
            if (read(element(text, i)) == x) { store(out, i); return true; } else { continue(i + usize(1)); }
        } else { return false; }
    }
}
fn table_at(t: ref<read,Array<bool,4>>, d: Option<i32>, std: i32) -> i32 {
    match d { None => { std }, Some(v) => { if (read(element(array_span(t), usize(0)))) { v } else { std } } }
}
fn main() -> unit {
    let a = Array<u8,2>{u8(1), u8(2)};
    let n = usize(9);
    let t = Array<bool,4>{true, false, true, false};
    let k = loan_read(a) { |r| cfg_value_kind(Option<span<read,u8>>::Some(array_span(r))) };
    let b = loan_read(a) { |r| loan_write(n) { |w| cfg_find(array_span(r), u8(2), w) } };
    let z = loan_read(t) { |r| table_at(r, Option<i32>::Some(i32(1)), i32(2)) };
    unit
}
