fn item_size(sizes: span<read,u32>, i: usize) -> Option<u32> {
    if (i == len(sizes)) { Option<u32>::None } else { Option<u32>::Some(read(element(sizes, i))) }
}
fn main() -> unit { unit }
