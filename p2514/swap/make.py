"""python3 make.py CORE_SWAP_CASES: the ten cores as export(c) units.

Seven differ from the earlier core only in the marks and in `main`. Three took
a struct by reference, which the entry does not pass (71, 163, 187)."""
import re, sys, glob
C = sys.argv[1]
def core(n, kind="ok"):
    f = glob.glob(f"{C}/*/{n}.{kind}.nl") + glob.glob(f"{C}/{n}/{kind}.nl")
    return re.sub(r"fn main\(\) -> unit \{\n.*?\n\}\n", "", open(f[0]).read(), flags=re.S)
def sub(t, *pairs):
    for a, b in pairs:
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    return t
OUT = {
    31: [("fn blanks(", "export(c) fn blanks(")],
    35: [("fn value_kind(value:", "export(c) fn value_kind(cstr value:")],
    61: [("fn has_data(", "export(c) fn has_data(")],
    69: [("fn match_fstype(ty: Option<span<read,u8>>, pattern:", "export(c) fn match_fstype_core(cstr ty: Option<span<read,u8>>, cstr pattern:")],
    133: [("fn is_char(", "export(c) fn is_char(")],
    195: [("fn reply(gitdir:", "export(c) fn reply(cstr gitdir:")],
    307: [("fn past_root(primes:", "export(c) fn past_root(nonnull primes:")],
    71: [("struct Fold { last_width: usize }\n", ""), ("fn adjust_column(s: ref<write,Fold>", "export(c) fn adjust_column_core(nonnull last_width: ref<write,usize>")],
    163: [("struct ByteClass { prints: bool, in_word: bool }\n", ""), ("fn byte_class(isprint: ", "export(c) fn byte_class(nonnull isprint: "), (", isspace: ", ", nonnull isspace: "),
          ("out: ref<write,ByteClass>", "nonnull prints: ref<write,bool>, nonnull in_word: ref<write,bool>"), ("out@prints", "prints"), ("out@in_word", "in_word")],
    187: [("struct Pending { used: usize, column: usize }\n", ""), ("fn blank(s: ref<write,Pending>, buf: span<write,u8>, ch: ", "export(c) fn blank(nonnull filled: ref<write,usize>, nonnull reached: ref<write,usize>, nonnull buf: span<write,u8>, nonnull ch: "),
          ("read(s@column)", "read(reached)"), ("store(s@column,", "store(reached,"), ("read(s@used)", "read(filled)"), ("store(s@used,", "store(filled,")],
}
for n, pairs in OUT.items():
    t = core(n, "ok_check" if n == 187 else "ok")
    if n == 71: t = t.replace("s@last_width", "last_width")
    open(f"c{n}.nl", "w").write(sub(t, *pairs))
