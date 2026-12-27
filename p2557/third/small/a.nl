fn cell(w: usize, h: usize, x: usize, y: usize) -> usize {
    if (x >= w || y >= h || w > usize(1000) || h > usize(1000)) { return usize(0); } else { unit };
    { y * w } + x
}
fn main() -> unit { unit }
