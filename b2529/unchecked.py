#!/usr/bin/env python3
"""unchecked.py generated.c keep: WHAT-IF only. Drop checks at the C boundary.
keep: none, null (1), nonoverlap (1, 2, 3, 5). The compiler does not offer this."""
import re, sys
s = open(sys.argv[1]).read(); keep = sys.argv[2]
i = s.index('static _Noreturn void nl_refuse')
head, tail = s[:i], s[i:]
tail = re.sub(r'\n    nl_apart\(.*?\);', '', tail)
if keep in ('none', 'null'):
    tail = re.sub(r'\n    (const uintptr_t nl_e\d+ =|\(void\)) ?nl_range_end\(.*?\);', '', tail)
if keep == 'none':
    tail = re.sub(r'\n    if \(!nl_a\d+\)\n        nl_refuse\(.*?\);', '', tail)
sys.stdout.write(head + tail)
