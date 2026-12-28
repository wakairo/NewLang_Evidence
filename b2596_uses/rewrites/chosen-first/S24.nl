fn put_big(out: span<write,u8>, value: u64) -> unit {
    if (len(out) > usize(8)) { return unit; } else { };
    loop (left = len(out), rest = value) {
        if (left == usize(0)) { return unit; } else { };
        let at = left - usize(1);
        assert(at < len(out));
        store(element(out, at), u8(rest % u64(256)));
        continue(at, rest / u64(256));
    }
}
fn checksum(data: span<read,u8>) -> u16 {
    let sum = loop (left = len(data), sum = u32(0)) {
        if (left == usize(0)) { break sum; } else { };
        let at = left - usize(1);
        assert(at < len(data));
        let next = sum % u32(65536) + u32(read(element(data, at)));
        continue(at, next);
    };
    u16(sum % u32(65536))
}
