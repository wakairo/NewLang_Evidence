"""four.c が誤りを見つけるかを確かめる。C1 か P2 に、わざと誤りを1つずつ入れる。
  faults.py NEWLANGC DIR C1の誤りの一覧（b2559_c1/faults.py）   PとCの4つの版の置き場所は four.sh と同じ
C1 の26個は Track B の一覧をそのまま使う（読むだけで、動かさない）。P2 の分は V が作った。"""
import ast, os, pathlib, shutil, subprocess, sys, tempfile
N, D, LIST = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(), pathlib.Path(sys.argv[3])
HERE = pathlib.Path(__file__).resolve().parent
C1 = next(ast.literal_eval(n.value) for n in ast.parse(LIST.read_text()).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "F")
P2 = [("if (i >= max_headers) { return Step::Wrong; } else { unit };", ""), ("{ n - at } < usize(9)", "{ n - at } < usize(8)"), ("{ n - at } < usize(4)", "{ n - at } < usize(3)"),
      ("last_len - usize(3)", "last_len - usize(1)"), ("if (after_line)", "if (true)"), ("|| c >= u8(128)", ""), ("|| c == u8(9) || c >= u8(128)", "|| c >= u8(128)"),
      ("return usize(5); };", "return usize(8); };"), ("size(value, trim_end(b, value, value_end))", "size(value, value_end)"), ("if (name_end == at) { return Step::Wrong; } else { unit };", ""),
      ("let named = i == usize(0) ||", "let named ="), ("if (msg == status_end && status_end != text_stop) { return Step::Wrong; } else { unit };", ""),
      ("if (method == method_end || path == path_end) { return Step::Wrong; } else { unit };", ""), ("n >= u8(16) ||", "n >= u8(15) ||"), ("store(digits, u8(0));", ""),
      ("if (n == u8(0)) { return Digits::WrongAt(at); } else { return Digits::End(at); }", "return Digits::End(at);"), ("store(left, l - n);", ""), ("store(rest, left_over)", "store(rest, usize(0))"),
      ("let left_over = if (src < len(b)) { len(b) - src } else { usize(0) };", "let left_over = usize(0);"), ("if (trailer) { store(state, u8(4)); continue(dst, at, State::TrailerStart); } else { unit };", "")]
OPT = "-std=gnu17 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -w".split()
FN = "phr_parse_request phr_parse_response phr_parse_headers phr_decode_chunked phr_decode_chunked_is_in_data".split()


def cc(*a):
    subprocess.run(["gcc-14", *OPT, f"-I{HERE}", *map(str, a)], check=True)


def main():
    missed = 0
    with tempfile.TemporaryDirectory() as w:
        w = pathlib.Path(w)
        name = lambda v: [f"-D{f}={v}_{f}" for f in FN]
        cc(*name("c0"), "-c", D / "c0/picohttpparser.c", "-o", w / "c0.o")
        cc("-DVERSIONS=X(c0_) X(v_)", "-c", HERE / "four.c", "-o", w / "four.o")
        for which, faults in ("C1", C1), ("P2", P2):
            for a, b in [("", "")] + faults:
                src = (D / ("c1/picohttpparser.c" if which == "C1" else "p2/p2.nl")).read_text()
                assert a in src, a
                src = src.replace(a, b, 1) if a else src
                if which == "C1":
                    (w / "m.c").write_text(src)
                else:
                    (w / "m.nl").write_text(src)
                    p = subprocess.run([N, "--emit-c-library", w / "pank", w / "m.nl", "--c-header", D / "p2/phr_out.h"], capture_output=True, text=True)
                    if p.returncode:
                        print(which, "コンパイラが断った", repr(b[:60] or "消した：" + a[:60]), sep="\t")
                        continue
                    (w / "m.c").write_text(f'#include "{D}/p2/entry_p2.c"\n#include "pank.c"\n#include "pank_extern.c"\n')
                cc(*name("v"), f"-I{D}/p2", f"-I{w}", "-c", w / "m.c", "-o", w / "m.o")
                cc(w / "c0.o", w / "m.o", w / "four.o", "-o", w / "t")
                try:
                    bad = subprocess.run([w / "t", "2559", "20000"], capture_output=True, timeout=120).returncode != 0
                except subprocess.TimeoutExpired:
                    bad = True
                if a:
                    missed += not bad
                    print(which, "見つけた" if bad else "見逃した", repr(b[:60]) if b else "消した：" + repr(a[:60]), sep="\t", flush=True)
                else:
                    assert not bad, "元の版が落ちた"
    print(f"見逃し {missed}")


main()
