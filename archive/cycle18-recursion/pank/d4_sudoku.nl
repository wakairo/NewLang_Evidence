// Solves a sudoku in its place. 0 stands for an empty cell.
fn get(board: span<read,u8>, row: usize, column: usize) -> u8 {
    if (row >= usize(9) || column >= usize(9)) { return u8(0); } else { unit };
    let i = { row * usize(9) } + column;
    if (i < len(board)) { read(element(board, i)) } else { u8(0) }
}
fn allowed(board: span<read,u8>, row: usize, column: usize, digit: u8) -> bool {
    if (row >= usize(9) || column >= usize(9)) { return false; } else { unit };
    let top = { row / usize(3) } * usize(3);
    let left = { column / usize(3) } * usize(3);
    loop (i = usize(0)) {
        if (i >= usize(9)) { return true; } else { unit };
        if (get(board, row, i) == digit || get(board, i, column) == digit) { return false; } else { unit };
        if (get(board, top + { i / usize(3) }, left + { i % usize(3) }) == digit) { return false; } else { unit };
        continue(i + usize(1));
    }
}
fn solve(board: span<write,u8>, from: usize) -> bool {
    loop (at = from) {
        if (at >= len(board) || at >= usize(81)) { return true; } else { unit };
        if (read(element(board, at)) != u8(0)) { continue(at + usize(1)); } else { unit };
        loop (digit = u8(1)) {
            if (digit > u8(9)) { break unit; } else { unit };
            if (allowed(board, at / usize(9), at % usize(9), digit)) {
                store(element(board, at), digit);
                if (solve(board, at + usize(1))) { return true; } else { unit };
                store(element(board, at), u8(0));
            } else { unit };
            continue(digit + u8(1));
        };
        return false;
    }
}
export(c) fn sudoku(nonnull board: span<write,u8>) -> bool {
    if (len(board) != usize(81)) { false } else { solve(board, usize(0)) }
}
