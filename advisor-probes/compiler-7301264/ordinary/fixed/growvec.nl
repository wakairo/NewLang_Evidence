// A byte buffer that grows, and a hex dump written through it.
struct Buf { data: HeapArray<u8>, used: usize }
fn reserve(b: ref<write,Buf>, need: usize) -> bool {
    let have = len(array_span(b@data));
    if (need <= have) { return true; } else { unit };
    if (need > usize(1000000)) { return false; } else { unit };
    match try_heap_array<u8>(need * usize(2)) {
        None => { false },
        Some(big) => {
            let ok = loan_write(big) { |w|
                let to = array_span(w); let from = array_span(b@data);
                if (len(from) <= len(to)) { copy_elements(subspan(to, usize(0), len(from)), from); true } else { false }
            };
            if (ok) { release_heap(replace(b@data, big)); true } else { release_heap(big); false }
        },
    }
}
fn push(b: ref<write,Buf>, x: u8) -> bool {
    let at = read(b@used);
    if (at >= usize(1000000)) { return false; } else { unit };
    if (!reserve(b, at + usize(1))) { return false; } else { unit };
    let s = array_span(b@data);
    if (at < len(s)) { store(element(s, at), x); store(b@used, at + usize(1)); true } else { false }
}
fn digit(v: u8) -> u8 { if (v < u8(10)) { u8(48) + v } else { if (v < u8(16)) { u8(87) + v } else { u8(63) } } }
fn dump(b: ref<write,Buf>, s: span<read,u8>) -> bool {
    loop (i = usize(0)) {
        if (i == len(s)) { return true; } else { unit };
        let v = read(element(s, i));
        if (!push(b, digit(v / u8(16))) || !push(b, digit(v % u8(16)))) { return false; } else { unit };
        continue(i + usize(1));
    }
}
export(c) fn hex(nonnull s: span<read,u8>, nonnull out: span<write,u8>) -> i64 {
    match try_heap_array<u8>(usize(1)) {
        None => { i64(-1) },
        Some(h) => {
            let b = Buf { data: h, used: usize(0) };
            let ok = loan_write(b) { |w| dump(w, s) };
            let n = loan_read(b) { |r|
                let from = array_span(r@data); let used = read(r@used);
                if (ok && used <= len(from) && used <= len(out)) { copy_elements(subspan(out, usize(0), used), subspan(from, usize(0), used)); i64(u32(used % usize(4294967296))) } else { i64(-2) }
            };
            let Buf { data, used } = b;
            release_heap(data);
            n
        },
    }
}
fn main() -> unit { unit }
