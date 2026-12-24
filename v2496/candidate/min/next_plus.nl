fn at(a: ref<read,Array<u8,8>>, have: usize, next: usize, j: usize) -> u8 {
    if (have > usize(8)) { return u8(0); } else { unit };
    if (next > have) { return u8(0); } else { unit };
    let tail = have - next;
    if (j >= tail) { return u8(0); } else { unit };
    read(element(array_span(a), next + j))
}

fn main() -> unit { unit }
