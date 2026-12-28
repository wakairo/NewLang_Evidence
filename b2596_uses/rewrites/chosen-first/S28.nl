fn setup(input_size: usize, table_size: usize, output_size: usize) -> Setup {
    match try_heap_array<u8>(input_size) {
        None => { Setup::NoInput },
        Some(input) => {
            match try_heap_array<u32>(table_size) {
                None => { release_heap(input); Setup::NoTable },
                Some(table) => {
                    match try_heap_array<u8>(output_size) {
                        None => { release_heap(input); release_heap(table); Setup::NoOutput },
                        Some(output) => { Setup::Ready(Buffers { input: input, table: table, output: output }) },
                    }
                },
            }
        },
    }
}
fn count_values(input: span<read,u8>, table: span<write,u32>) -> bool {
    let n = len(input);
    loop (left = n) {
        if (left == usize(0) || left > n) { return true; } else { };
        let value = usize(read(element(input, n - left)));
        if (value >= len(table)) { return false; } else { };
        let old = read(element(table, value));
        if (old == u32(4294967295)) { return false; } else { };
        store(element(table, value), old + u32(1));
        continue(left - usize(1));
    }
}
