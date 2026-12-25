"""渡す文を作る。python3 -I make.py（top/ と medium/ の文から作る。上流は要らない）"""
import difflib, hashlib, pathlib, re, shutil
HERE = pathlib.Path(__file__).resolve().parent
OLD, OUT = HERE.parent, HERE / "prompts"
AROUND = 150
# 判断に要る所：(ファイルの終わりの名前, 目印の正規表現, 前後の行数)
NEED = {
    "A1": [("nl.c", r"^static char DEFAULT_PARTITION_DIVIDERS", 15), ("nl.c", r"^static char \*partition_del", 5)],
    "A2": [("distant.c", r"^struct ref \*guess_distant_head", 60), ("replicate.c", r"distant_head_points_at = guess_distant_head", 60)],
    "A3": [("glexreader.c", r"^g_lexreader_free_value \(GTokenType", 30)],
    "B1": [("run-command.c", r"non-zero number of processes", 40), ("nestrepo-config.c", r"^(static )?int parse_(nestrepo_)?fetchjobs|^int parse_nestrepo_fetchjobs", 25), ("nestrepo--helper.c", r"\.processes = update_data->max_jobs", 25)],
    "B2": [],
    "B3": [("glocalfileoutputstream.c", r"^_g_local_file_output_stream_really_close", 110)],
}
FOCUS = {
    "A1": "src/nl.c の main", "A2": "builtin/replicate.c の update_distant_refs", "A3": "glib/glexreader.c の g_lexreader_input_file と g_lexreader_input_text",
    "B1": "builtin/nestrepo--helper.c の module_update", "B2": "src/printf.c の print_esc、print_esc_string、print_templated", "B3": "gio/gfile.c の g_file_supplant_payload と supplant_payload_write_callback",
}
CAP = "確かで影響の大きいものから順に、最大10件。"
NOCAP = "件数の上限はありません。確かさが低いものも含めて、疑わしいものを全部挙げてください。"


def split(t):
    head, *files = t.split("\n===== ")
    return head, {f.split(" =====\n", 1)[0]: f.split(" =====\n", 1)[1].splitlines() for f in files}


def cut(name, bug, fixed):
    """同じ所を、直す前と後の両方から抜き出す"""
    (head, a), (_, b) = split(bug), split(fixed)
    out = {"bug": [], "fixed": []}
    for f in a:
        same = difflib.SequenceMatcher(None, a[f], b[f], autojunk=False) if a[f] != b[f] else None
        ops = same.get_opcodes() if same else [("equal", 0, len(a[f]), 0, len(b[f]))]
        spans = []
        for tag, i, j, k, l in ops:
            if tag != "equal" and not all(x.startswith("#include") for x in a[f][i:j] + b[f][k:l]):
                spans.append((i - AROUND, j + AROUND))
        for g, pat, n in NEED[name]:
            if f.endswith(g):
                hits = [i for i, x in enumerate(a[f]) if re.search(pat, x)]
                assert hits, (name, pat)
                spans.append((hits[0] - n, hits[0] + n))
        merged = []
        for i, j in sorted((max(0, i), min(len(a[f]), j)) for i, j in spans):
            if merged and i <= merged[-1][1]:
                merged[-1][1] = max(j, merged[-1][1])
            else:
                merged.append([i, j])

        def to_b(i):
            for tag, i0, i1, j0, j1 in ops:
                if tag == "equal" and i0 <= i <= i1:
                    return j0 + i - i0
            raise AssertionError(i)
        for i, j in merged:
            for v, t, x, y in (("bug", a[f], i, j), ("fixed", b[f], to_b(i), to_b(j))):
                out[v].append(f"{f}（{x + 1}〜{y}行だけ） =====\n" + "\n".join(t[x:y]) + "\n")
    note = head.replace("全部のファイルが、今の版に取り込まれています。", "全部のファイルが、今の版に取り込まれています。どのファイルも一部だけを抜き出したもので、途中で始まり、途中で終わります。")
    assert note != head
    return {v: "\n===== ".join([note] + x) for v, x in out.items()}


OUT.mkdir(exist_ok=True)
for name in NEED:
    m = {v: (OLD / "medium/prompts" / f"{name}-{v}.txt").read_text() for v in ("bug", "fixed")}
    texts = {f"M.{v}": t for v, t in m.items()} | {f"F.{v}": t for v, t in cut(name, m["bug"], m["fixed"]).items()}
    if name != "B3":
        texts["L.bug"] = (OLD / "top/prompts" / f"{name}-bug.txt").read_text()
    assert all(t.count(CAP) == 1 for t in texts.values())
    texts["M1.bug"] = m["bug"].replace(CAP, NOCAP)
    texts |= {f"M2.{v}": t.replace(CAP, f"とくに、{FOCUS[name]} を念入りに確かめてください。" + CAP) for v, t in m.items()}
    for k, t in texts.items():
        (OUT / f"{name}.{k}.txt").write_text(t)
        print(f"{hashlib.sha256(t.encode()).hexdigest()}  {name}.{k}.txt")
