"""値の欄を1つ読む・書くC関数と、そのPankの宣言を、欄の一覧から作る（見積もり用の試し）。
使い方: gen.py 一覧 > 出力。--pank ならPankの宣言。一覧の行: 型 前置き 欄 名前 Pankの型 r|w|rw
欄は a か a.b（中に埋め込まれた struct だけ。ポインタはたどらない）。型の食い違いは、欄の型と同じかを _Static_assert で見る。"""
import sys
C={"i8":"int8_t","u8":"uint8_t","i16":"int16_t","u16":"uint16_t","i32":"int32_t","u32":"uint32_t","i64":"int64_t","u64":"uint64_t","usize":"size_t","bool":"bool"}
pank=sys.argv[1]=="--pank"; rows=[l.split() for l in open(sys.argv[-1]) if l.strip() and l[0]!="#"]
seen=set()
if not pank: print("#include <stdbool.h>\n#include <stdint.h>\n#include <stddef.h>")
for t,p,f,n,v,m in rows:
    assert "->" not in f and "[" not in f, f
    c=C[v]
    if pank:
        if t not in seen: print(f"extern(c) type {t};"); seen.add(t)
        if "r" in m: print(f"unchecked extern(c) fn {p}_{n}(s: ref<read,{t}>) -> {v};")
        if "w" in m: print(f"unchecked extern(c) fn {p}_set_{n}(s: ref<write,{t}>, v: {v}) -> unit;")
    else:
        print(f"_Static_assert(_Generic(((({t} *)0)->{f}), {c}: 1, default: 0), \"{t}.{f} is not {v}\");")
        if "r" in m: print(f"static inline {c} {p}_{n}(const {t} *s) {{ return s->{f}; }}")
        if "w" in m: print(f"static inline void {p}_set_{n}({t} *s, {c} v) {{ s->{f} = v; }}")
