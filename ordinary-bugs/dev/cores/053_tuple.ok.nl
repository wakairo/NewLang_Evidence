fn item_size(sizes: span<read,u32>, i: usize) -> Option<u32> {
    if (i < len(sizes)) { Option<u32>::Some(read(element(sizes, i))) } else { Option<u32>::None }
}
fn main() -> unit { unit }
