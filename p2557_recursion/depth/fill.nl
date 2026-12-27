fn fill(g: span<write,u8>, w: usize, h: usize, x: usize, y: usize) -> usize {
  if (x < w) { if (y < h) { if (w <= usize(1000)) { if (h <= usize(1000)) {
    let i = y * w + x;
    if (i < len(g)) { if (read(element(g, i)) == u8(1)) {
      store(element(g, i), u8(2));
      let a = fill(g, w, h, x + usize(1), y); let b = if (x == usize(0)) { usize(0) } else { fill(g, w, h, x - usize(1), y) };
      let c = fill(g, w, h, x, y + usize(1)); let d = if (y == usize(0)) { usize(0) } else { fill(g, w, h, x, y - usize(1)) };
      let z = usize(1000000); if (a <= z) { if (b <= z) { if (c <= z) { if (d <= z) { a + b + c + d + usize(1) } else { z } } else { z } } else { z } } else { z }
    } else { usize(0) } } else { usize(0) }
  } else { usize(0) } } else { usize(0) } } else { usize(0) } } else { usize(0) } }
fn ones(t: span<write,u8>) -> unit { loop (i = usize(0)) { if (i < len(t)) { store(element(t,i), u8(1)); continue(i + usize(1)); } else { return unit; } } }
fn main() -> unit { match try_heap_array<u8>(usize(SIZE) * usize(SIZE)) { None => { unit }, Some(m) => { loan_write(m) { |p| ones(array_span(p)) }; let n = loan_write(m) { |p| fill(array_span(p), usize(SIZE), usize(SIZE), usize(0), usize(0)) }; assert(n == usize(SIZE) * usize(SIZE)); release_heap(m); unit }, }; unit }
