struct Member { type_info: usize, i: usize, a: usize, b: i8, c: i8, ending: u8 }
struct Out { type_info: usize }
export(c) fn tuple_get_item(members: span<read,Member>, item: usize, out: ref<write,Out>) -> bool {
    if (item >= len(members)) { return false; } else { unit };
    let m = read(element(members, item));
    let Member { type_info, i, a, b, c, ending } = m;
    store(out@type_info, type_info);
    true
}

