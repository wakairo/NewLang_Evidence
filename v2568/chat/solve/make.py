"""一式を作る。箱 pank-b の中で流す。要求の中身は画面に出さない（出すのは「よし」「だめ」だけ）
  docker run --rm --network none -v V2568:/v:ro -v CARDS:/bench/cards:ro -v OUT:/out pank-b python3 /v/chat/solve/make.py CARD OUTNAME
/v/chat/kit/pankc は、静的に組み立てたコンパイラ（../README.md）"""
import io, pathlib, sys, tempfile, zipfile
sys.dont_write_bytecode = True
sys.path[:0] = ["/v/b", "/bench"]
import sandbox
from variant import variant
V = pathlib.Path("/v")
sandbox.HERE = V / "b"  # run.h と drive.c は今の版
SEEDS = (90001, 90002, 90003)  # 隠した試験の種（1）とは別
CAPS = lambda i: (1 << 16, 0, 2 * len(i) + 1)


def entry(z, name, data):
    z.writestr(zipfile.ZipInfo(name, (2026, 12, 27, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)


def main(card, name):
    cards = pathlib.Path("/bench/cards")
    s = sandbox.importlib.util.spec_from_file_location("model", cards / card / "model.py")
    m = sandbox.importlib.util.module_from_spec(s); s.loader.exec_module(m)
    sandbox.model = lambda _: m
    with tempfile.TemporaryDirectory() as x:
        x = pathlib.Path(x)
        (x / "show").mkdir()
        rows = [f"{i.hex() or '-'} 65536 {a} {o.hex() or '-'}  # {t}" for t, i in m.public(0) for a, o in (m.run(0, i, 1 << 16),)]
        examples = "# input cap returned output\n" + "\n".join(rows) + "\n"
        secret = {i for _, i in m.hidden(0, 1, 1500)}
        rnd = [i for k in SEEDS for _, i in m.randoms(0, k, 100) if all(m.allowed(0, i, c) for c in CAPS(i)) and len(i) < 1 << 16]
        rnd = [i for i in dict.fromkeys(rnd) if i not in secret]
        # 正しいCの解（書いた人の物と、点検した人の別解）で、例とでたらめな入力が通ること
        right = [f for f in (cards / card / "solutions/0.c", cards / card / "other/0.c", cards / card / "good" / f"{card}.c") if f.exists()]
        good = bool(right) and len(rnd) >= 100
        for f in right:
            (x / "unit.c").write_text(variant(f.read_text(), 0) if "good" in f.parts else f.read_text())
            with tempfile.TemporaryDirectory() as y:
                b = sandbox.Build("c", x, pathlib.Path(y))
                bad = b.drive([(i, 1 << 16, 0, m.run(0, i, 1 << 16)) for _, i in m.public(0)] + [(i, c, f, m.run(0, i, c)) for i in rnd for c in CAPS(i) for f in (0, 2)])[0] if not b.log else True
            good &= not bad
        pyz = io.BytesIO()
        with zipfile.ZipFile(pyz, "w") as z:
            entry(z, "__main__.py", (V / "chat/solve/tool.py").read_bytes())
            entry(z, "pankc", (V / "chat/kit/pankc").read_bytes())
            entry(z, "run.h", (V / "b/run.h").read_bytes())
            entry(z, "drive.c", (V / "b/drive.c").read_bytes())
            entry(z, "examples.txt", examples)
            entry(z, "random.txt", "\n".join(i.hex() or "-" for i in rnd))
        with zipfile.ZipFile(f"/out/{name}.zip", "w") as z:
            entry(z, "task/REQUIREMENTS.md", (cards / card / "0.md").read_text())
            entry(z, "task/examples.txt", examples)
            entry(z, "task/run.h", (V / "b/run.h").read_bytes())
            entry(z, "task/GUIDE.md", (V / "b/GUIDE.md").read_bytes())
            entry(z, "task/SPEC.md", (V / "b/SPEC.md").read_bytes())
            entry(z, "task/check.pyz", pyz.getvalue())
    print("よし" if good else "だめ", f"{name}：例とでたらめな入力 {len(rnd)}個が、正しいCの解 {len(right)}本で通る")
    return good


if __name__ == "__main__":
    sys.exit(not main(*sys.argv[1:]))
