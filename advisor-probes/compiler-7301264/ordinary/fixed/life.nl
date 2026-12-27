// One step of the game of life on a board that wraps.
fn at(cells: span<read,u8>, width: usize, height: usize, x: usize, y: usize) -> u8 {
    if (x < width && y < height && len(cells) == width * height) { read(element(cells, y * width + x)) } else { u8(0) }
}
export(c) fn step(nonnull old: span<read,u8>, nonnull next: span<write,u8>, width: usize, height: usize) -> bool {
    if (width == usize(0) || height == usize(0) || width > usize(4096) || height > usize(4096)) { return false; } else { unit };
    if (len(old) != width * height || len(next) != width * height) { return false; } else { unit };
    loop (y = usize(0)) {
        if (y == height) { break true; } else { unit };
        loop (x = usize(0)) {
            if (x == width) { break unit; } else { unit };
            let n = loop (d = usize(0), n = u32(0)) {
                if (d == usize(9)) { break n; } else { unit };
                let xx = { x + width + d % usize(3) - usize(1) } % width;
                let yy = { y + height + d / usize(3) - usize(1) } % height;
                let live = d != usize(4) && at(old, width, height, xx, yy) != u8(0);
                continue(d + usize(1), if (live && n < u32(9)) { n + u32(1) } else { n });
            };
            let here = read(element(old, y * width + x)) != u8(0);
            store(element(next, y * width + x), if (n == u32(3) || here && n == u32(2)) { u8(1) } else { u8(0) });
            continue(x + usize(1));
        };
        continue(y + usize(1));
    }
}
fn main() -> unit { unit }
