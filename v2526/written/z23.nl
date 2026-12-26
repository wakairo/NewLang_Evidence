struct Gz { avail_in: u32, avail_out: u32, eof: bool, how: i32, junk: i32, again: bool, err: i32, have: u32, next: usize, next_out: usize }
fn gz_avail(s: ref<write,Gz>) -> i32 { i32(0) }
fn inflate(s: ref<write,Gz>) -> i32 { store(s@avail_out, u32(6)); i32(1) }
fn gz_error(s: ref<write,Gz>, e: i32, m: u8) -> unit { store(s@err, e) }
fn gz_decomp(s: ref<write,Gz>) -> i32 {
    let had = read(s@avail_out);
    let ret = loop (r0 = i32(0)) {
        let a = read(s@avail_in);
        if (a == u32(0)) { let g = gz_avail(s); if (g == i32(-1)) { break read(s@err); } else { unit }; } else { unit };
        let a2 = read(s@avail_in);
        if (a2 == u32(0)) { let ag = read(s@again); if (ag) { unit } else { gz_error(s, i32(-5), u8(0)) }; break r0; } else { unit };
        let r = inflate(s);
        let out = read(s@avail_out);
        if (out < had) { store(s@junk, i32(0)) } else { unit };
        if (r == i32(-2) || r == i32(2)) { gz_error(s, i32(-2), u8(1)); break r; } else { unit };
        if (r == i32(-4)) { gz_error(s, i32(-4), u8(2)); break r; } else { unit };
        if (r == i32(-3)) {
            let j = read(s@junk);
            if (j == i32(1)) { store(s@avail_in, u32(0)); store(s@eof, true); store(s@how, i32(0)); break i32(0); } else { unit };
            gz_error(s, i32(-3), u8(3)); break r;
        } else { unit };
        if (out != u32(0) && r != i32(1)) { continue(r); } else { break r; }
    };
    let o2 = read(s@avail_out);
    assert(o2 <= had);
    let h = had - o2;
    store(s@have, h);
    let no = read(s@next_out); let hz = usize(h);
    assert(hz <= no);
    store(s@next, no - hz);
    if (ret == i32(1)) { store(s@junk, i32(0)); store(s@how, i32(0)); return i32(0); } else { unit };
    if (ret != i32(0)) { i32(-1) } else { i32(0) }
}
fn main() -> unit {
    let g = Gz { avail_in: u32(5), avail_out: u32(10), eof: false, how: i32(2), junk: i32(1), again: false, err: i32(0), have: u32(0), next: usize(0), next_out: usize(20) };
    let r = loan_write(g) { |x| gz_decomp(x) };
    assert(r == i32(0)); let h = loan_read(g) { |x| read(x@have) }; assert(h == u32(4)); unit
}
