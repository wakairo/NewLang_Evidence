#!/usr/bin/env python3
"""Trial: make C helpers that read or write one value field, and the Pank declarations for them.

    python3 -I fields.py LIST OUT.h OUT.nl

LIST, one item per line ('#' starts a comment):
    header "product.h"
    type gz_state [as PankName]
    get  path[: name] type        read only
    both path[: name] type        read and write
`path` is a field, or fields of nested structs joined by '.'; `type` is a Pank value type
or Array<V,N>, which is copied whole.  No '->', no index, no expression can be written.
"""
import re, sys
CT = {**{f"{s}{n}": f"{'u' if s=='u' else ''}int{n}_t" for s in "iu" for n in (8,16,32,64)}, "usize":"size_t", "bool":"bool"}
ID = r"[A-Za-z_][A-Za-z0-9_]*"
def main(src, h, nl):
    H = ["/* Made by fields.py; edit the list instead. */", "#include <stdbool.h>", "#include <stddef.h>", "#include <stdint.h>", "#include <string.h>"]
    body, N, names, c, p = [], ["// Made by fields.py; edit the list instead."], set(), None, None
    def die(n, m): sys.exit(f"{src}:{n}: {m}")
    def name(n, x):
        if x in names: die(n, f"two helpers named {x}; give one a name")
        names.add(x); return x
    for n, l in enumerate(open(src, encoding="utf-8"), 1):
        l = " ".join(l.split("#")[0].split())
        if not l: continue
        if m := re.fullmatch(r'header "([^"\\]+)"', l): H.append(f'#include "{m[1]}"'); continue
        if m := re.fullmatch(rf"type ({ID})(?: as ({ID}))?", l):
            c, p = m[1], m[2] or m[1]; N.append(f"extern(c) type {p};"); continue
        m = re.fullmatch(rf"(get|both) ({ID}(?:\.{ID})*)(?:: ({ID}))? (?:Array<(\w+),([1-9][0-9]*)>|(\w+))", l)
        if not m: die(n, "not an item this tool can make")
        if not c: die(n, "no type yet")
        mode, path, given, av, an, v = m.groups()
        if (av or v) not in CT: die(n, f"{av or v} is not a value type this tool knows")
        g = name(n, given or f"{p}_{path.replace('.', '_')}"); t = CT[av or v]
        if av:
            pt = f"Array<{av},{an}>"
            same = (f"\t_Static_assert(sizeof s->{path} == {an} * sizeof(s->{path}[0]) && sizeof(s->{path}[0]) == sizeof({t})\n"
                    f"\t\t&& __builtin_types_compatible_p(__typeof__(s->{path}), __typeof__(s->{path}[0])[{an}]), \"{path}: not {pt}\");\n"
                    f"\tif (0) {{ {t} v = s->{path}[0]; (void)v; }}\n")
            body.append(f"static inline void {g}(const {c} *s, {t} *to)\n{{\n{same}\tmemcpy(to, s->{path}, sizeof s->{path});\n}}")
            N.append(f"unchecked extern(c) fn {g}(s: ref<read,{p}>, to: ref<write,{pt}>) -> unit;")
            if mode == "both":
                w = name(n, "set_" + g)
                body.append(f"static inline void {w}({c} *s, const {t} *from)\n{{\n{same}\tmemcpy(s->{path}, from, sizeof s->{path});\n}}")
                N.append(f"unchecked extern(c) fn {w}(s: ref<write,{p}>, from: ref<read,{pt}>) -> unit;")
            continue
        flag = f"\t_Static_assert(_Generic(s->{path}, bool: 1, default: 0), \"{path}: not bool\");\n" if v == "bool" else ""
        body.append(f"static inline {t} {g}(const {c} *s)\n{{\n{flag}\treturn s->{path};\n}}")
        N.append(f"unchecked extern(c) fn {g}(s: ref<read,{p}>) -> {v};")
        if mode == "both":
            w = name(n, "set_" + g)
            # sizeof refuses a bit-field: clang does not warn when a value is cut to its width
            whole = flag or f"\t_Static_assert(sizeof s->{path}, \"\");\n"
            body.append(f"static inline void {w}({c} *s, {t} v)\n{{\n{whole}\ts->{path} = v;\n}}")
            N.append(f"unchecked extern(c) fn {w}(s: ref<write,{p}>, v: {v}) -> unit;")
    guard = ["#pragma GCC diagnostic push"] + [f'#pragma GCC diagnostic error "-W{w}"' for w in ("conversion","sign-conversion","float-conversion","int-conversion","incompatible-pointer-types")]
    open(h, "w").write("\n".join(["#pragma once"] + H + guard + body + ["#pragma GCC diagnostic pop"]) + "\n")
    open(nl, "w").write("\n".join(N) + "\n")
if __name__ == "__main__": main(*sys.argv[1:])
