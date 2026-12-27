fn alive(cells: span<read,bool>, width: usize, x: usize, y: usize) -> usize {
    if (width == usize(0) || x >= width) {
        return usize(0);
    } else { };
    let height = len(cells) / width;
    if (y < height) {
        if (read(element(cells, y * width + x))) { usize(1) } else { usize(0) }
    } else {
        usize(0)
    }
}

fn neighbours(cells: span<read,bool>, width: usize, x: usize, y: usize) -> usize {
    if (x >= usize(10000) || y >= usize(10000)) {
        return usize(0);
    } else { };
    loop (k = usize(0), sum = usize(0)) {
        if (k < usize(9)) {
            let nx = x + k % usize(3);
            let ny = y + k / usize(3);
            if (k == usize(4) || nx == usize(0) || ny == usize(0)) {
                continue(k + usize(1), sum);
            } else { };
            let one = alive(cells, width, nx - usize(1), ny - usize(1));
            if (one == usize(1)) {
                continue(k + usize(1), sum + usize(1));
            } else {
                continue(k + usize(1), sum);
            }
        } else {
            break sum;
        }
    }
}

fn advance(next: span<write,bool>, cells: span<read,bool>, width: usize) -> unit {
    if (width == usize(0)) {
        return unit;
    } else { };
    loop (i = usize(0)) {
        if (i < len(cells) && i < len(next)) {
            let n = neighbours(cells, width, i % width, i / width);
            let lives = n == usize(3) || n == usize(2) && read(element(cells, i));
            store(element(next, i), lives);
            continue(i + usize(1));
        } else {
            break unit;
        }
    }
}

fn population(cells: span<read,bool>) -> usize {
    loop (i = usize(0), n = usize(0)) {
        if (i < len(cells)) {
            continue(i + usize(1), if (read(element(cells, i))) { n + usize(1) } else { n });
        } else {
            break n;
        }
    }
}

fn run(cells: span<write,bool>, scratch: span<write,bool>, width: usize, generations: usize) -> bool {
    if (len(cells) != len(scratch)) {
        return false;
    } else { };
    loop (g = usize(0)) {
        if (g < generations) {
            advance(scratch, cells, width);
            copy_elements(cells, scratch);
            continue(g + usize(1));
        } else {
            break true;
        }
    }
}

fn set(cells: span<write,bool>, at: usize) -> unit {
    if (at < len(cells)) { store(element(cells, at), true) } else { }
}

fn main() -> unit {
    let cells = Array<bool,36>{false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false};
    let scratch = cells;
    loan_write(cells) { |w|
        let s = array_span(w);
        set(s, usize(1));
        set(s, usize(8));
        set(s, usize(12));
        set(s, usize(13));
        set(s, usize(14));
    };
    let ok = loan_write(cells) { |c|
        loan_write(scratch) { |s| run(array_span(c), array_span(s), usize(6), usize(4)) }
    };
    assert(ok);
    let count = loan_read(cells) { |r| population(array_span(r)) };
    let tail = loan_read(cells) { |r| read(element(array_span(r), usize(1))) };
    let nose = loan_read(cells) { |r| read(element(array_span(r), usize(15))) };
    assert(count == usize(5));
    assert(!tail);
    assert(nose);
}
