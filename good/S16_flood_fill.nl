struct Size { width: usize, height: usize }

fn fill(grid: span<write,u8>, size: Size, x: usize, y: usize, area: ref<write,usize>) -> unit {
    if (x >= size@width || y >= size@height) { return unit; } else { };
    assert(size@width <= usize(100) && size@height <= usize(100));
    let at = y * size@width + x;
    assert(at < len(grid));
    if (read(element(grid, at)) != u8(46)) { return unit; } else { };
    store(element(grid, at), u8(42));
    let so_far = read(area);
    assert(so_far < len(grid));
    store(area, so_far + usize(1));
    fill(grid, size, x + usize(1), y, area);
    fill(grid, size, x, y + usize(1), area);
    if (x > usize(0)) { fill(grid, size, x - usize(1), y, area); } else { };
    if (y > usize(0)) { fill(grid, size, x, y - usize(1), area); } else { };
}

fn area_from(grid: span<write,u8>, size: Size, x: usize, y: usize) -> usize {
    let area = usize(0);
    loan_write(area) { |w| fill(grid, size, x, y, w) };
    area
}

fn largest_area(grid: span<write,u8>, size: Size) -> usize {
    if (size@width == usize(0)) { return usize(0); } else { };
    loop (i = usize(0), best = usize(0)) {
        if (i < len(grid)) {
            let area = area_from(grid, size, i % size@width, i / size@width);
            continue(i + usize(1), if (area > best) { area } else { best });
        } else { break best; }
    }
}

fn main() -> unit {
    let size = Size { width: usize(7), height: usize(5) };
    let map = Array<u8,35>{
        u8(46), u8(46), u8(35), u8(46), u8(46), u8(46), u8(46), u8(35), u8(46), u8(35), u8(46), u8(35), u8(35), u8(35), u8(46), u8(46),
        u8(46), u8(35), u8(46), u8(35), u8(46), u8(35), u8(35), u8(35), u8(35), u8(46), u8(35), u8(46), u8(46), u8(46), u8(46), u8(46),
        u8(35), u8(46), u8(46)
    };
    let corner = loan_write(map) { |w| area_from(array_span(w), size, usize(0), usize(0)) };
    assert(corner == usize(6));
    let again = loan_write(map) { |w| area_from(array_span(w), size, usize(0), usize(0)) };
    assert(again == usize(0));
    let best = loan_write(map) { |w| largest_area(array_span(w), size) };
    assert(best == usize(5));
}
