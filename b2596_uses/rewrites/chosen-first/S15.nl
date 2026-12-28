fn alive_at(cells: span<read,bool>, width: usize, x: usize, y: usize) -> bool {
    if (x >= width) { return false; } else { };
    if (width > usize(1024)) { return false; } else { };
    if (y >= usize(1024)) { return false; } else { };
    let start = y * width;
    if (start >= len(cells)) { return false; } else { };
    let rest = subspan(cells, start, len(cells) - start);
    if (x < len(rest)) { read(element(rest, x)) } else { false }
}
fn one_if(cells: span<read,bool>, width: usize, x: usize, y: usize) -> u32 {
    if (alive_at(cells, width, x, y)) { u32(1) } else { u32(0) }
}
fn across(cells: span<read,bool>, width: usize, x: usize, y: usize) -> u32 {
    let left = if (x > usize(0)) { one_if(cells, width, x - usize(1), y) } else { u32(0) };
    let right = if (x < usize(1024)) { one_if(cells, width, x + usize(1), y) } else { u32(0) };
    left + right
}
fn neighbours(cells: span<read,bool>, width: usize, x: usize, y: usize) -> u32 {
    if (x >= usize(1024)) { return u32(0); } else { };
    if (y >= usize(1024)) { return u32(0); } else { };
    let above = if (y == usize(0)) { u32(0) } else {
        across(cells, width, x, y - usize(1)) + one_if(cells, width, x, y - usize(1))
    };
    let below = across(cells, width, x, y + usize(1)) + one_if(cells, width, x, y + usize(1));
    above + across(cells, width, x, y) + below
}
