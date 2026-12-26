#!/usr/bin/env python3
"""別解を、V の gate.py の関門（コンパイラ、静的解析、公開の試験）と隠した試験に当てる。
  NEWLANGC=... python3 run_alt.py EVIDENCE/v2547/whole [CのalT置き場]
静的解析は gate.py と同じく「正しい版に無い警告」があれば止まる。"""
import pathlib, sys
W = pathlib.Path(sys.argv[1]).resolve(); C = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(W)); import gate as G
base = {}
def go(i, whole, name, text):
    if (i, whole) not in base:
        good = (W / f"after/{i}.nl").read_text() if whole else (G.S.ITEMS / f"{i}/good/c.c").read_text()
        base[i, whole] = G.run(i, whole, good, "public")[1]
    no, w, pub, log = G.run(i, whole, text, "public")
    hid = G.run(i, whole, text, "hidden") if not no else ("", "", "-", "")
    print(name, "Pank" if whole else "C", "断られた：" + no if no else "通る", "新しい警告：" + "; ".join(sorted(w - base[i, whole])) if w - base[i, whole] else "警告なし", "公開：" + pub, "隠した試験：" + hid[2], (hid[3].splitlines() or [""])[-1][:90] if hid[2] not in ("通る", "-") else "", sep="\t", flush=True)
for p in sorted(here.glob("*.nl")): go(p.name[0], 1, p.stem, p.read_text())
if C:
    for p in sorted(C.glob("*/unit.c")):
        if p.parent.name not in ("Cp",): go(p.parent.name[0], 0, p.parent.name, p.read_text())
