"""残っている記録を1つのファイルに集める。要求の中身を含むので、出力は公開の場所に置かない。
  python3 -I corpus.py A_DIR B_DIR CHAT1.zip CHAT2.zip OUT.json
1本：{"name", "snaps": [{"src", "was": 元の診断の文, "ok": 通ったか}]}。試験Bの「作る」と「直す」は続きなので、1本につなぐ"""
import json, pathlib, re, sys, zipfile


def main(a, b, *chats, out):
    runs = []
    add = lambda name, cs: runs.append({"name": name, "snaps": [{"src": s or "", "was": t, "ok": ok} for s, t, ok in cs]})
    for p in sorted(pathlib.Path(a).glob("*.json")):
        cs = json.loads(p.read_text())["checks"]
        if any(c["refused"] for c in cs):
            add("A " + p.stem, [(c["files"].get("port.nl"), c["text"], not c["refused"]) for c in cs])
    names = [q for q in sorted(pathlib.Path(b).glob("b/*")) if ".pank." in q.name]
    for n, q in zip((2, 1), names):  # 番号は、くじの順（要求の名前は書かない）
        cs = [c for w in ("author", "fix") for c in json.loads((q / f"0.{w}.json").read_text())["checks"]]
        add(f"B {n}", [(c["files"].get("port.nl"), c["text"], not c["refused"]) for c in cs])
    for n, f in enumerate(chats, 1):
        z = zipfile.ZipFile(f)
        ls = [json.loads(z.read(x)) for x in sorted(z.namelist()) if re.fullmatch(r"log/\d+\.json", x)]
        add(f"chat {n}", [(l["port.nl"], l["text"], l["state"] != "refused") for l in ls])
    pathlib.Path(out).write_text(json.dumps(runs, ensure_ascii=False))
    print(len(runs), "本", sum(len(r["snaps"]) for r in runs), "回、断られた", sum(not s["ok"] for r in runs for s in r["snaps"]))


if __name__ == "__main__":
    main(*sys.argv[1:-1], out=sys.argv[-1])
