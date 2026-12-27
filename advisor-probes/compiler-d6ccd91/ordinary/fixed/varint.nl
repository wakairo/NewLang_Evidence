struct Num { value: u64, used: usize }
sum Got { Done(Num), Short, Long }
export(c) fn put_varint(nonnull out: span<write,u8>, v: u64) -> usize {
    loop (i = usize(0), x = v) {
        if (i >= len(out)) { return usize(0); } else { unit };
        let low = u8(x % u64(128));
        let rest = x / u64(128);
        if (rest == u64(0)) { store(element(out, i), low); return i + usize(1); } else { unit };
        store(element(out, i), low + u8(128));
        continue(i + usize(1), rest);
    }
}
fn get(s: span<read,u8>) -> Got {
    loop (i = usize(0), v = u64(0), scale = u64(1)) {
        if (i >= len(s)) { return Got::Short; } else { unit };
        let c = read(element(s, i));
        let d = u64(c % u8(128));
        if (d > { u64(18446744073709551615) / scale }) { return Got::Long; } else { unit };
        let part = d * scale;
        if (part > { u64(18446744073709551615) - v }) { return Got::Long; } else { unit };
        let sum = v + part;
        if (c < u8(128)) { return Got::Done(Num { value: sum, used: i + usize(1) }); } else { unit };
        if (scale > u64(72057594037927936)) { return Got::Long; } else { unit };
        continue(i + usize(1), sum, scale * u64(128));
    }
}
export(c) fn sum_varints(nonnull s: span<read,u8>, nonnull total: ref<write,u64>) -> i32 {
    loop (i = usize(0), t = u64(0)) {
        if (i >= len(s)) { store(total, t); return i32(0); } else { unit };
        match get(subspan(s, i, len(s) - i)) {
            Short => { return i32(1); },
            Long => { return i32(2); },
            Done(n) => {
                if (n@used > { len(s) - i } || n@used == usize(0)) { return i32(3); } else { unit };
                if (n@value > { u64(18446744073709551615) - t }) { return i32(4); } else { unit };
                continue(i + n@used, t + n@value);
            },
        }
    }
}
