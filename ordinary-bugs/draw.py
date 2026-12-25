"""くじ。python3 draw.py > ORDER.txt（題材の中身は見ずに、順番だけを決める）"""
import hashlib, pathlib
SEED = "ordinary-bugs-top-2026-12-25"
rows = pathlib.Path(__file__).with_name("candidates.txt").read_text().splitlines()
key = lambda l: hashlib.sha256((SEED + "|" + "|".join(l.split("|")[:2])).encode()).hexdigest()
for i, l in enumerate(sorted(rows, key=key), 1):
    print(i, l, sep="|")
