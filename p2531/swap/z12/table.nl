// write_table of zlib 1.3.2 (crc32.c), z12
extern(c) type FILE;
unchecked extern(c) fn fputc(c: i32, out: ref<write,FILE>) -> i32;

fn put_hex(out: ref<write,FILE>, v: u32) -> unit {
    fputc(i32(48), out);
    fputc(i32(120), out);
    loop (i = usize(0), rest = v) {
        if (i < usize(8)) {
            let n = i32(rest / u32(268435456));
            fputc(if (n < i32(10)) { i32(48) + n } else { i32(87) + n }, out);
            let low = rest % u32(268435456);
            continue(i + usize(1), low * u32(16));
        } else { break unit; }
    }
}
fn put_spaces(out: ref<write,FILE>, count: usize) -> unit {
    loop (i = usize(0)) { if (i < count) { fputc(i32(32), out); continue(i + usize(1)); } else { break unit; } }
}
export(c) fn write_table(nonnull out: ref<write,FILE>, nonnull table: span<read,u32>) -> unit {
    let k = len(table);
    loop (n = usize(0)) {
        if (n < k) {
            let q = n % usize(5);
            if (n > usize(0)) { if (q == usize(0)) { put_spaces(out, usize(4)) } else { unit } } else { unit };
            put_hex(out, read(element(table, n)));
            let left = k - n;
            if (left > usize(1)) {
                fputc(i32(44), out);
                fputc(if (q == usize(4)) { i32(10) } else { i32(32) }, out);
            } else { unit };
            continue(n + usize(1));
        } else { break unit; }
    }
}
