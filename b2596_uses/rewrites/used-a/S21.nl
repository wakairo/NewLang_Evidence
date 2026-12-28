fn beside(width: usize, size: usize, at: usize, way: usize) -> Option<usize> {
    if (width == usize(0) || at >= size) { return Option<usize>::None; } else { };
    let column = at % width;
    if (way == usize(0)) { if (column == usize(0) || at == usize(0)) { return Option<usize>::None; } else { return Option<usize>::Some(at - usize(1)); } } else { };
    if (way == usize(1)) { if (width - column < usize(2)) { return Option<usize>::None; } else { return Option<usize>::Some(at + usize(1)); } } else { };
    if (way == usize(2)) { if (at < width) { return Option<usize>::None; } else { return Option<usize>::Some(at - width); } } else { };
    if (width >= size - at) { return Option<usize>::None; } else { };
    Option<usize>::Some(at + width)
}
fn visit_around(search: ref<write,Search>, maze: span<read,u8>, width: usize, at: usize, mark: u32) -> unit {
    loop (way = usize(0)) {
        if (way == usize(4)) { break unit; } else { };
        if (way > usize(4)) { break unit; } else { };
        match beside(width, len(maze), at, way) { None => { }, Some(to) => { visit(search, maze, to, mark); }, };
        continue(way + usize(1));
    }
}
