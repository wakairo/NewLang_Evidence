struct Color { range: usize, invert: i32 }
export(c) fn clone_color(nonnull src: ref<read,Color>, bcnt: usize) -> bool { read(src@range) > bcnt }
