"""31番以降を、開発用と本番用に分ける。中身を見ずに番号だけで決める。python3 split.py
奇数番＝開発用（dev/ORDER.txt）、偶数番＝本番用（番号とハッシュだけを MAIN_ORDER.txt に書く）。"""
import hashlib, pathlib
here = pathlib.Path(__file__).resolve().parent
rows = [l.split("|", 6) for l in (here.parent / "ORDER.txt").read_text().splitlines()]
rows = [r for r in rows if int(r[0]) >= 31]
(here / "ORDER.txt").write_text("".join("|".join(r) + "\n" for r in rows if int(r[0]) % 2))
(here / "MAIN_ORDER.txt").write_text("".join(f"{r[0]} {hashlib.sha256('|'.join(r[1:3]).encode()).hexdigest()[:16]}\n" for r in rows if not int(r[0]) % 2))
print(sum(int(r[0]) % 2 for r in rows), "と", sum(1 - int(r[0]) % 2 for r in rows))
