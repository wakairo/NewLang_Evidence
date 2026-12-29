fn put(x: usize) -> usize { x }
export(c) fn pending() -> usize { unresolved(put(usize(1))) }
