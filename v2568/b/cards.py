#!/usr/bin/env python3
"""要求のファイルを、中身を見せずに開いて確かめる（鍵なし、0円、外へ何も送らない）。
  python3 cards.py cards-reviewed.zip      版（SHA-256）を確かめ、~/pank-cards に開き、箱の中で全部の試験を流す
画面に出すのは「よし」か「だめ」だけ。名前も中身も出さない。"""
import hashlib, pathlib, shutil, subprocess, sys, zipfile
SHA = "2b290e686435dd70ca7481f20248291949db17c49b7e22e041118834ed805d3f"  # 点検済みの版（#2568 issuecomment-8114000447）
HERE = pathlib.Path(__file__).resolve().parent
TO = pathlib.Path.home() / "pank-cards"


def main(f):
    if hashlib.sha256(f.read_bytes()).hexdigest() != SHA:
        sys.exit("だめ：点検済みの版と違うファイルです。")
    shutil.rmtree(TO, ignore_errors=True)
    TO.mkdir()
    with zipfile.ZipFile(f) as z:
        for i in z.infolist():
            if not (TO / i.filename).resolve().is_relative_to(TO.resolve()) or i.external_attr >> 28 == 0xA:
                sys.exit("だめ：おかしな名前のファイルがあります。")
        z.extractall(TO)
    draw, = TO.rglob("draw.txt")
    if draw.parent != TO:  # 1つ下のフォルダに入っていたら、上へ出す
        for p in list(draw.parent.iterdir()):
            p.rename(TO / p.name)
    print("よし　点検済みの版", flush=True)
    good = True
    for n, name in enumerate((TO / "draw.txt").read_text().split(), 1):
        p = subprocess.run(["docker", "run", "--rm", "--network", "none", "-v", f"{HERE}:/bench:ro", "-v", f"{TO}:/bench/cards:ro", "pank-b", "python3", "/bench/check_card.py", name], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        good &= not p.returncode
        print("だめ" if p.returncode else "よし", f"要求{n}枚目", flush=True)
    print("\n全部よし。" if good else "\nだめな所があります。流さずに、この画面を見せてください。", "外へは何も送っていません。")
    return good


if __name__ == "__main__":
    sys.exit(not main(pathlib.Path(sys.argv[1]).expanduser()))
