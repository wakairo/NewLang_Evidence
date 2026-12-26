unchecked extern(c) fn f(a: span<write,u8>, b: span<read,u8>) -> unit;
export(c) fn g(nonnull s: span<write,u8>) -> unit { f(s, s); }
