export(c) fn text_len(nonnull cstr s: span<read,u8>) -> usize { len(s) }

export(c) fn choose(export: u32, nonnull: u32, cstr: u32) -> u32 {
    if (export == u32(0)) { nonnull } else { cstr }
}

fn main() -> unit { unit }
