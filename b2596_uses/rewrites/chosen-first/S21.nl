fn visit(search: ref<write,Search>, maze: span<read,u8>, at: usize, mark: u32) -> unit {
    if (at >= len(maze)) { return unit; } else { };
    if (read(element(maze, at)) != u8(0)) { return unit; } else { };
    let tail = read(search@tail);
    let queue = array_span(search@queue);
    if (tail >= len(queue)) { return unit; } else { };
    let distance = array_span(search@distance);
    if (at >= len(distance)) { return unit; } else { };
    if (read(element(distance, at)) != u32(0)) { return unit; } else { };
    store(search@tail, tail + usize(1));
    store(element(queue, tail), at);
    store(element(distance, at), mark)
}
fn mark_at(search: ref<read,Search>, at: usize) -> u32 {
    let distance = array_span(search@distance);
    if (at < len(distance)) { read(element(distance, at)) } else { u32(0) }
}
fn explore(search: ref<write,Search>, maze: span<read,u8>, width: usize, goal: usize) -> Option<u32> {
    visit(search, maze, usize(0), u32(1));
    loop (head = usize(0)) {
        let reached = mark_at(search, goal);
        if (reached > u32(0)) { return Option<u32>::Some(reached - u32(1)); } else { };
        if (head >= read(search@tail)) { return Option<u32>::None; } else { };
        let queue = array_span(search@queue);
        if (head >= len(queue)) { return Option<u32>::None; } else { };
        let at = read(element(queue, head));
        let mark = mark_at(search, at);
        if (mark == u32(0) || mark == u32(4294967295)) { return Option<u32>::None; } else { };
        visit_around(search, maze, width, at, mark + u32(1));
        continue(head + usize(1));
    }
}
