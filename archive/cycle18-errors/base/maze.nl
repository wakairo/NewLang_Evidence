// The shortest way through a maze, by breadth-first search. The maze is one row after
// another; '#' is a wall, 'S' the start and 'E' the end.
struct Size { width: usize, height: usize }
struct Search { seen: HeapArray<bool>, queue: HeapArray<Step>, head: usize, tail: usize }
struct Step { cell: usize, distance: u32 }

fn find(maze: span<read,u8>, what: u8) -> Option<usize> {
    loop (i = usize(0)) {
        if (i >= len(maze)) { return Option<usize>::None; } else { unit };
        if (read(element(maze, i)) == what) { return Option<usize>::Some(i); } else { continue(i + usize(1)); }
    }
}

// Puts a cell at the end of the queue, unless it is a wall or was already there.
fn visit(maze: span<read,u8>, s: ref<write,Search>, cell: usize, distance: u32) -> unit {
    let seen = array_span(s@seen);
    if (cell >= len(maze) || cell >= len(seen)) { return unit; } else { unit };
    if (read(element(maze, cell)) == u8(35)) { return unit; } else { unit };
    if (read(element(seen, cell))) { return unit; } else { unit };
    store(element(seen, cell), true);
    let queue = array_span(s@queue);
    let tail = read(s@tail);
    if (tail < len(queue)) {
        store(element(queue, tail), Step { cell: cell, distance: distance });
        store(s@tail, tail + usize(1));
    } else { unit }
}

fn next_step(s: ref<write,Search>) -> Option<Step> {
    let queue = array_span(s@queue);
    let head = read(s@head);
    if (head >= read(s@tail) || head >= len(queue)) { return Option<Step>::None; } else { unit };
    store(s@head, head + usize(1));
    Option<Step>::Some(read(element(queue, head)))
}

fn walk(maze: span<read,u8>, size: Size, s: ref<write,Search>, goal: usize) -> Option<u32> {
    loop (turns = usize(0)) {
        let step = match next_step(s) { None => { return Option<u32>::None; }, Some(step) => { step }, };
        let cell = step@cell;
        if (cell == goal) { return Option<u32>::Some(step@distance); } else { unit };
        if (step@distance == u32(4294967295)) { return Option<u32>::None; } else { unit };
        let distance = step@distance + u32(1);
        let width = size@width;
        if (width == usize(0) || cell >= len(maze)) { return Option<u32>::None; } else { unit };
        let column = cell % width;
        if (column > usize(0) && cell > usize(0)) { visit(maze, s, cell - usize(1), distance); } else { unit };
        if (column < { width - usize(1) }) { visit(maze, s, cell + usize(1), distance); } else { unit };
        if (cell >= width) { visit(maze, s, cell - width, distance); } else { unit };
        if (width < { len(maze) - cell }) { visit(maze, s, cell + width, distance); } else { unit };
        if (turns >= len(maze)) { return Option<u32>::None; } else { continue(turns + usize(1)); }
    }
}

fn new_search(cells: usize) -> Option<Search> {
    match try_heap_array<bool>(cells) {
        None => { Option<Search>::None },
        Some(seen) => {
            match try_heap_array<Step>(cells) {
                None => { release_heap(seen); Option<Search>::None },
                Some(queue) => { Option<Search>::Some(Search { seen: seen, queue: queue, head: usize(0), tail: usize(0) }) },
            }
        },
    }
}
fn end_search(s: Search) -> unit {
    let Search { seen, queue, head, tail } = s;
    release_heap(queue);
    release_heap(seen)
}

// The number of steps; -1 if there is no way, -2 if the maze is not one, -3 for no memory.
export(c) fn shortest_way(nonnull maze: span<read,u8>, width: usize, height: usize) -> i64 {
    if (width == usize(0) || height == usize(0)) { return i64(-2); } else { unit };
    if ({ len(maze) / width } != height || { len(maze) % width } != usize(0)) { return i64(-2); } else { unit };
    let start = match find(maze, u8(83)) { None => { return i64(-2); }, Some(i) => { i }, };
    let goal = match find(maze, u8(69)) { None => { return i64(-2); }, Some(i) => { i }, };
    match new_search(len(maze)) {
        None => { i64(-3) },
        Some(s) => {
            let found = loan_write(s) { |w|
                visit(maze, w, start, u32(0));
                walk(maze, Size { width: width, height: height }, w, goal)
            };
            end_search(s);
            match found { None => { i64(-1) }, Some(n) => { i64(n) }, }
        },
    }
}
