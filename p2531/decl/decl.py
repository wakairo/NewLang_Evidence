"""Does the C compiler stop a declaration that differs from C's? (#2531)
usage: decl.py COMPILER     (gcc-14, clang)
Each line: what differs, the C declaration, the Pank declaration, the expected answer."""
import subprocess, sys, tempfile, os
U = "unchecked extern(c) fn f"
CASES = [
 ("same", "int f(List *l, const char *s, size_t n);", "(l: ref<write,List>, s: span<read,u8>) -> i32", "ok"),
 ("read of T, const", "int f(const List *l);", "(l: ref<read,List>) -> i32", "ok"),
 ("write of T, const in C", "int f(const List *l);", "(l: ref<write,List>) -> i32", "ok"),
 ("read of T, not const", "int f(List *l);", "(l: ref<read,List>) -> i32", "stop"),
 ("read of span, not const", "int f(char *s, size_t n);", "(s: span<read,u8>) -> i32", "stop"),
 ("read of i8 span, not const", "int f(char *s, size_t n);", "(s: span<read,i8>) -> i32", "stop"),
 ("read of u8 span to void, not const", "int f(void *s, size_t n);", "(s: span<read,u8>) -> i32", "stop"),
 ("read of ref, not const", "int f(signed char *s);", "(s: ref<read,u8>) -> i32", "stop"),
 ("read of ref, same type, not const", "int f(int *s);", "(s: ref<read,i32>) -> i32", "stop"),
 ("write of ref to char", "int f(char *s);", "(s: ref<write,u8>) -> i32", "ok"),
 ("another type of C", "int f(Other *l);", "(l: ref<write,List>) -> i32", "stop"),
 ("one parameter fewer", "int f(int a);", "(a: i32, b: i32) -> i32", "stop"),
 ("one parameter more", "int f(int a, int b, int c);", "(a: i32, b: i32) -> i32", "stop"),
 ("length to unsigned", "int f(const char *s, unsigned n);", "(s: span<read,u8>) -> i32", "stop"),
 ("length before pointer", "int f(size_t n, const char *s);", "(s: span<read,u8>) -> i32", "stop"),
 ("u64 to unsigned long long", "int f(unsigned long long v);", "(v: u64) -> i32", "ok"),
 ("i32 to unsigned long long", "int f(unsigned long long v);", "(v: i32) -> i32", "stop"),
 ("i64 to int", "int f(int v);", "(v: i64) -> i32", "stop"),
 ("u8 to int", "int f(int v);", "(v: u8) -> i32", "ok"),
 ("i32 to pointer", "int f(const char *v);", "(v: i32) -> i32", "stop"),
 ("u32 to double", "int f(double v);", "(v: u32) -> i32", "ok"),
 ("u64 to double", "int f(double v);", "(v: u64) -> i32", "stop"),
 ("i8 span to char", "int f(const char *s, size_t n);", "(s: span<read,i8>) -> i32", "ok"),
 ("u8 span to void", "int f(const void *s, size_t n);", "(s: span<read,u8>) -> i32", "ok"),
 ("u32 span to int", "int f(const int *s, size_t n);", "(s: span<read,u32>) -> i32", "stop"),
 ("u64 span to int", "int f(const int *s, size_t n);", "(s: span<read,u64>) -> i32", "stop"),
 ("u16 span to char", "int f(const char *s, size_t n);", "(s: span<read,u16>) -> i32", "stop"),
 ("span to pointer to pointer", "int f(const char **s, size_t n);", "(s: span<read,u8>) -> i32", "stop"),
 ("long result", "long f(void);", "() -> i32", "stop"),
 ("i32 result as i64", "int f(void);", "() -> i64", "ok"),
 ("i32 result as u64", "int f(void);", "() -> u64", "stop"),
 ("int result as bool", "int f(void);", "() -> bool", "ok"),
 ("void result as i32", "void f(void);", "() -> i32", "stop"),
 ("pointer result", "char *f(void);", "() -> u64", "stop"),
 ("int result as unit", "int f(void);", "() -> unit", "stop"),
 ("void result", "void f(void);", "() -> unit", "ok"),
 ("no parameter names", "int f();", "(a: i32) -> i32", "stop"),
 ("no parameter names, no argument", "int f();", "() -> i32", "stop"),
 ("not declared", "int g(void);", "() -> i32", "stop"),
 ("macro", "int g(int); \n#define f(x) (g(x) + 1)", "(a: i32) -> i32", "ok"),
 ("bool Array", "int f(const bool *p);", "(p: ref<read,Array<bool,3>>) -> i32", "ok"),
 ("struct tag only", "struct List2; int f(struct List2 *p);", "(l: ref<read,List>) -> i32", "stop"),
 # Not found by the comparison. The author keeps this one (section 31.2).
 ("variadic", "int f(const char *s, ...);", "(s: span<read,u8>) -> i32", "ok"),
]
bad = 0
with tempfile.TemporaryDirectory() as d:
    for name, c, pank, want in CASES:
        open(d+"/p.h", "w").write("#include <stdbool.h>\n#include <stddef.h>\n#include <stdint.h>\n"
            "typedef struct List List; typedef struct Other Other;\n" + c + "\n")
        params, result = pank[1:].split(") -> ")
        marked = ", ".join(("nonnull " if "ref<" in p or "span<" in p else "") + p for p in params.replace(", ", "\n").split("\n")) if params else ""
        open(d+"/x.nl", "w").write("extern(c) type List;\n" + U + pank + ";\nexport(c) fn e(%s) -> %s { f(%s) }\n" % (
            marked, result, ", ".join(p.split(":")[0] for p in params.split(", ")) if params else ""))
        p = subprocess.run([sys.argv[1], "--emit-c-library", d+"/x", d+"/x.nl", "--c-header", "p.h"], capture_output=True, text=True)
        got = ["emit:"+p.stderr[:200]] if p.returncode else []
        for cc in ("gcc-14", "clang"):
            for std in ("-std=c17", "-std=gnu11"):
                if p.returncode: break
                r = [subprocess.run([cc, std, "-Wall", "-I"+d, "-c", d+"/"+f, "-o", d+"/o"], capture_output=True, text=True) for f in ("x.c", "x_extern.c")]
                got.append("BODY" if r[0].returncode else "stop" if r[1].returncode else "ok")
        ok = got == [want]*4; bad += not ok
        print("ok  " if ok else "FAIL", name, "|", want if ok else got)
print(len(CASES), "declarations,", bad, "unexpected"); sys.exit(bad != 0)
