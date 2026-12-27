// The number of islands of 1 in a board; the islands are gone after it.
fn sink(board: span<write,u8>, width: usize, height: usize, x: usize, y: usize) -> unit {
    if (x >= width || y >= height || width > usize(10000) || height > usize(10000)) { return unit; } else { unit };
    let i = { y * width } + x;
    if (i >= len(board)) { return unit; } else { unit };
    if (read(element(board, i)) != u8(49)) { return unit; } else { unit };
    store(element(board, i), u8(48));
    sink(board, width, height, x + usize(1), y);
    sink(board, width, height, x, y + usize(1));
    if (x > usize(0)) { sink(board, width, height, x - usize(1), y); } else { unit };
    if (y > usize(0)) { sink(board, width, height, x, y - usize(1)); } else { unit }
}
export(c) fn islands(nonnull board: span<write,u8>, width: usize) -> usize {
    if (width == usize(0) || width > usize(10000)) { return usize(0); } else { unit };
    let height = len(board) / width;
    loop (i = usize(0), count = usize(0)) {
        if (i >= len(board) || count > i) { return count; } else { unit };
        if (read(element(board, i)) == u8(49)) {
            sink(board, width, height, i % width, i / width);
            continue(i + usize(1), count + usize(1));
        } else { continue(i + usize(1), count); }
    }
}
