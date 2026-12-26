# Tags on a shelf

Read a list of commands. Keep tags on a shelf. At the end, write the tags that are left.

**Input.** Commands, one after another. A command is: 1 byte `kind`, 2 bytes `size` (high byte first), then `size` bytes `text`.

- kind `A`: put the tag `text` on the shelf. If the same tag is already there, nothing changes.
- kind `D`: take the tag `text` away. If it is not there, nothing changes.

Two tags are the same when all their bytes are the same. A tag may be empty. A tag that is taken away and put back counts as put at the later time.

**Output.** The tags on the shelf, in the order they were put there. For each: 2 bytes size (high byte first), then the text.

**Answer.**

| Returned | When | `*used` |
| ---: | --- | --- |
| 0 | every command was read | the bytes written |
| 1 | a command has another kind, or goes past the end of the input | 0 |
| 2 | the output does not fit in `cap` | 0 |
| 3 | there is not enough memory | 0 |

Commands are handled from first to last, and the output is written after the last one. If two answers are possible, the one that is met first in this order is returned. An empty input is correct: nothing is written.

**Amounts.** Up to 100,000 commands. With m commands and b bytes of input, the average time is proportional to m + b, and the memory too.
