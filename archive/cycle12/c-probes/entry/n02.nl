export(c) fn f(nonnull a: span<write,u8>, nonnull b: span<read,u8>) -> unit { if (len(b) <= len(a)) { copy_elements(a, b) } else { unit } }
