"""候補を選び、くじの順に並べる。python3 -I select.py CLONES SINCE UNTIL > ORDER.txt （集計は stderr）
CLONES は UPSTREAMS.txt を bare で clone した場所。中身は読まず、履歴の語とファイルの種類だけで選ぶ。
語の決まりは前の調べ（ordinary-bugs/select.py）と同じで、メモリ・後始末の語を持つものに M の印を付ける（印は順番に使わない）。"""
import hashlib, pathlib, re, subprocess, sys
SEED = "track-v-2518-2026-12-25"
SEC = re.compile(r"cve-|security|vulnerab|ghsa|attack|malicious|exploit|fuzz|untrusted|crafted|hostile", re.I)
AI = re.compile(r"claude|anthropic|openai|codex|gemini|copilot|big ?sleep|\bLLM\b|AI[- ](assisted|generated|found)|oss scanner", re.I)
BUG = re.compile(r"\b(leak|crash|segfault|off[- ]by[- ]one|use[- ]after|double[- ]free|uninitiali[sz]ed|out[- ]of[- ]bounds|overrun|underflow|overflow|wrong|incorrect|null pointer|dangling|fix(es)?|regression|truncat)", re.I)
MEM = re.compile(r"leak|crash|segfault|use[- ]after|double[- ]free|uninitiali[sz]ed|out[- ]of[- ]bounds|overrun|overread|buffer|null|dangling|invalid (read|write)|asan|valgrind|sanitizer", re.I)
TEST = re.compile(r"(^|/)(t|tests?|testsuite|test-suite|tests-[^/]*)/|(^|/)(test[-_][^/]*|[^/]*[-_]test)\.[a-z]+$|(^|/)testapi\.c$|(^|/)runtest\.c$", re.I)
clones, since, until = sys.argv[1:]
rows = []
for r in sorted(pathlib.Path(clones).glob("*.git")):
    o = subprocess.run(["git", "-C", str(r), "log", "--no-merges", f"--since={since}", "--name-only", "--format=%x01%H%x02%as%x02%s%x02%b%x03"], capture_output=True).stdout.decode("utf8", "replace")
    n = dict.fromkeys(("all", "bugword", "nonsec", "nonai", "c<=3", "+test"), 0)
    for c in o.split("\x01")[1:]:
        head, files = c.rsplit("\x03", 1)
        h, d, s, b = head.split("\x02", 3)
        if not since <= d <= until: continue
        n["all"] += 1
        if not BUG.search(s + " " + b): continue
        n["bugword"] += 1
        if SEC.search(s + " " + b): continue
        n["nonsec"] += 1
        if AI.search(s + " " + b): continue
        n["nonai"] += 1
        f = [x for x in files.split("\n") if x]
        cs = [x for x in f if x.endswith(".c") and not TEST.search(x)]
        if not 1 <= len(cs) <= 3: continue
        n["c<=3"] += 1
        if not any(TEST.search(x) for x in f): continue
        n["+test"] += 1
        rows.append((hashlib.sha256(f"{SEED}|{r.stem}|{h}".encode()).hexdigest(), r.stem, h[:12], d, "M" if MEM.search(s + " " + b) else "-", s[:90], ",".join(cs)))
    print(r.stem, n, file=sys.stderr)
for i, row in enumerate(sorted(rows), 1): print(i, *row[1:], sep="|")
