#!/usr/bin/env python3
"""Compile a core with ../core-swap/tools/nl2core.py, then take out the bodies of
the functions named c_*. Their declarations stay, and the C file that includes
the output must define them.   usage: bind.py NEWLANGC SOURCE.nl OUTPUT.c"""
import re, subprocess, sys
tool = "/home/user/NewLang_Evidence/core-swap/tools/nl2core.py"
subprocess.run([sys.executable, tool, *sys.argv[1:4]], check=True)
c = open(sys.argv[3]).read()
c, n = re.subn(r"^static [^;{}\n]*\bpank_c_\w+\([^;{}\n]*\)\n\{\n.*?^\}\n", "", c, flags=re.M | re.S)
want = len(re.findall(r"^fn c_\w+", open(sys.argv[2]).read(), re.M))
assert n == want, (n, want)
# One name for the types that the hand-written C has to spell.
for t, name in ((r"\{ uint64_t f0; uint64_t f1; \}", "pank_List"), (r"\{ nl_heap_array f0; \}", "pank_Node"), (r"\{ [^}]*int64_t[^}]*\}", "pank_Color"),
                (r"\{ uint8_t tag; union \{ nl_heap_array some; \}; \}", "pank_MaybeOwner")):
    m = re.search(r"^typedef struct " + t + r" (\w+);", c, re.M)
    if m: c = re.sub(rf"\b{m[1]}\b", name, c)
open(sys.argv[3], "w").write(c)
