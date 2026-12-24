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
        if (c < min) { bump(bl, usize(cur), c) } else {
            if (cur == u16(0)) {
                if (c <= u16(10)) { bump(bl, usize(14), u16(1)) } else { bump(bl, usize(15), u16(1)) }
            } else {
                if (cur == prev) { unit } else { bump(bl, usize(cur), u16(1)) };
                bump(bl, usize(13), u16(1))
            }
        };
        if (nx == u16(0)) { continue(n + usize(1), cur, nx, u16(0), u16(138), u16(3)); } else { unit };
        if (same) { continue(n + usize(1), cur, nx, u16(0), u16(6), u16(3)); } else { unit };
        continue(n + usize(1), cur, nx, u16(0), u16(7), u16(4));
    }
}

fn main() -> unit { unit }
