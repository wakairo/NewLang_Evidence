"""返ってきた result.zip を採点する。外へは何も送らない。要求の中身は出さない。
  python3 grade.py CARDS N result.zip     N：draw.txt の何枚目か。箱 pank-b で、毎回の検査を流し直し、最後の port.nl を隠した試験にかける"""
import collections, json, pathlib, re, subprocess, sys, tempfile, zipfile
HERE = pathlib.Path(__file__).resolve().parent
B = HERE.parents[1] / "b"


def box(cards, w, *cmd):
    return subprocess.run(["docker", "run", "--rm", "--network", "none", "-v", f"{B}:/bench:ro", "-v", f"{cards}:/bench/cards:ro", "-v", f"{w}:/w", "pank-b", *cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def main(cards, n, f):
    cards = pathlib.Path(cards).resolve()
    card = (cards / "draw.txt").read_text().split()[int(n) - 1]
    z = zipfile.ZipFile(f)
    names = z.namelist()
    logs = [json.loads(z.read(x)) for x in sorted(names) if re.fullmatch(r"log/\d+\.json", x)]
    with tempfile.TemporaryDirectory() as w:
        w = pathlib.Path(w); w.chmod(0o777)
        same, codes = 0, collections.Counter()
        for l in logs:
            (w / "port.nl").write_text(l["port.nl"] or "")
            p = box(cards, w, "sh", "-c", "cd /tmp && /opt/newlangc --emit-c-library port /w/port.nl 2>&1")
            e = re.findall(r"error\((\w+)\)\[([\w-]+)\]", p.stdout)
            was = re.findall(r"error\((\w+)\)\[([\w-]+)\]", l["text"])
            mixed = "must be Pank" in l["text"] or not l["port.nl"]
            same += mixed or e == was and (l["state"] == "refused") == bool(p.returncode)
            if l["state"] == "refused":
                codes[" ".join(was[0]) if was else "その他"] += 1
            print(l["check"], l["state"], *was[:1], len((l["port.nl"] or "").splitlines()), "行")
        last = z.read("port.nl").decode() if "port.nl" in names else ""
        (w / "port.nl").write_text(last)
        g = json.loads(box(cards, w, "python3", "/bench/sandbox.py", "grade", card, "0", "pank", "/w").stdout)
    print(f"\n検査 {len(logs)}回、断られた {sum(codes.values())}回：{dict(codes.most_common())}")
    print(f"手元で流し直して同じ答え：{same}/{len(logs)}　最後の物を検査していた：{bool(logs) and logs[-1]['port.nl'] == last}")
    print(f"組み立て {g['built']}　隠した試験 {g['pass']}（{g['cases']}件）　{g['kinds']}　unchecked {len(re.findall(r'unchecked', re.sub(r'//.*', '', last)))}")


if __name__ == "__main__":
    main(*sys.argv[1:])
