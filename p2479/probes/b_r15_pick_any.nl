fn pick(f: bool, a: OneBacking, b: OneBacking) -> OneBacking { if (f) { let OneBacking { allocation, raw } = b; deallocate(allocation, raw); a } else { let OneBacking { allocation, raw } = a; deallocate(allocation, raw); b } }
fn main() -> unit { unit }
