# Change 1: count the tags

The output says how many times each tag was put on the shelf. For each tag: 2 bytes size, **4 bytes count** (high byte first), then the text.

The count starts at 1 when the tag is put there, and grows by 1 for each later `A` with the same tag. `D` takes the tag away whatever its count is; if the tag is put back, the count starts at 1 again. The order does not change when the count grows.
