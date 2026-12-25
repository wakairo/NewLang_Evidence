"""渡す文を作る（2段目）。python3 -I make.py
最初の段の文から埋め草のファイルだけを除く。頼む文、残すファイルの順、名前は同じ。"""
import hashlib, pathlib, sys
here = pathlib.Path(__file__).resolve().parent
top = here.parent / "top"
src = (top / "make.py").read_text().split("\ndef git(")[0]
ns = {"__file__": str(top / "make.py")}
sys.argv = ["make.py", "."]
exec(src, ns)
text = (top / "make.py").read_text()
swap_ns = dict(ns); exec("def swap(" + text.split("def swap(")[1].split("\ndef rename(")[0], swap_ns)
(here / "prompts").mkdir(exist_ok=True)
for name, (p, fix, target, need, _) in ns["ITEMS"].items():
    if name == "B3":
        continue  # 最初の段に埋め草が無く、文が同じになる
    keep = {swap_ns["swap"](f, ns["WORDS"][p]) for f in [target] + need}
    for v in ("bug", "fixed"):
        head, *files = (top / "prompts" / f"{name}-{v}.txt").read_text().split("\n===== ")
        left = [f for f in files if f.split(" =====\n")[0] in keep]
        assert len(left) == len(keep), (name, keep)
        t = "\n===== ".join([head] + left)
        (here / "prompts" / f"{name}-{v}.txt").write_text(t)
        print(f"{hashlib.sha256(t.encode()).hexdigest()}  {name}-{v}.txt")
        if v == "bug":
            print(name, t.count("\n"), "行", len(left), "ファイル", len(t), "文字", file=sys.stderr)
