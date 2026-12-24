struct Ct { freq: u16, len: u16 }

fn len_at(tree: ref<read,Array<Ct,16>>, n: usize) -> u16 {
    if (n >= usize(16)) { return u16(0); } else { unit };
    let c = read(element(array_span(tree), n));
    let Ct { freq, len } = c;
    len
}

fn bump(bl: ref<write,Array<Ct,16>>, at: usize, by: u16) -> unit {
    if (at >= usize(16)) { return unit; } else { unit };
    let b = array_span(bl);
    let c = read(element(b, at));
    let Ct { freq, len } = c;
    if (freq > u16(60000)) { return unit; } else { unit };
    if (by > u16(138)) { return unit; } else { unit };
    let more = freq + by;
    store(element(b, at), Ct { freq: more, len: len })
}

fn scan_tree(tree: ref<read,Array<Ct,16>>, bl: ref<write,Array<Ct,16>>, max_code: usize) -> unit {
    if (max_code >= usize(15)) { return unit; } else { unit };
    let first = len_at(tree, usize(0));
    let zero = first == u16(0);
    let mc = if (zero) { u16(138) } else { u16(7) };
    let mn = if (zero) { u16(3) } else { u16(4) };
    loop (n = usize(0), prev = u16(65535), next = first, count = u16(0), max = mc, min = mn) {
        if (n >= usize(15)) { return unit; } else { unit };
        if (n > max_code) { return unit; } else { unit };
        let cur = next;
        let nx = len_at(tree, n + usize(1));
        if (count > u16(200)) { return unit; } else { unit };
        let c = count + u16(1);
        let same = cur == nx;
        let more = c < max;
        let go = if (more) { same } else { false };
        if (go) { continue(n + usize(1), prev, nx, c, max, min); } else { unit };
        let zero_run = cur == u16(0);
        let short = c < min;
        let at = if (short) { usize(cur) } else { if (zero_run) { if (c <= u16(10)) { usize(14) } else { usize(15) } } else { usize(13) } };
        let by = if (short) { c } else { u16(1) };
        let changed = if (short) { false } else { if (zero_run) { false } else { if (cur == prev) { false } else { true } } };
        if (changed) { bump(bl, usize(cur), u16(1)); unit } else { unit };
        bump(bl, at, by);
        if (nx == u16(0)) { continue(n + usize(1), cur, nx, u16(0), u16(138), u16(3)); } else { unit };
        if (same) { continue(n + usize(1), cur, nx, u16(0), u16(6), u16(3)); } else { unit };
        continue(n + usize(1), cur, nx, u16(0), u16(7), u16(4));
    }
}

fn main() -> unit {
    let z = Ct { freq: u16(0), len: u16(0) };
    let a = Ct { freq: u16(0), len: u16(2) };
    let t = Array<Ct,16>{a, a, a, a, a, z, z, z, z, z, z, z, z, z, z, z};
    let b = Array<Ct,16>{z, z, z, z, z, z, z, z, z, z, z, z, z, z, z, z};
    loan_read(t) { |r| loan_write(b) { |w| scan_tree(r, w, usize(4)) } };
    let twos = loan_read(b) { |r| let c = read(element(array_span(r), usize(2))); let Ct { freq, len } = c; freq };
    let reps = loan_read(b) { |r| let c = read(element(array_span(r), usize(13))); let Ct { freq, len } = c; freq };
    assert(twos == u16(1));
    assert(reps == u16(1));
    unit
}
