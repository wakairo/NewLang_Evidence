struct Message { code: u8 }
fn inspect(source: ref<read,u8>) -> u8 {
    read(source)
}
