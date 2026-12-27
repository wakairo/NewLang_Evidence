"""collect.py RESDIR DEST: keep verdicts and diagnostics (paths shortened) of one measured set."""
import sys, os, shutil
res, dest = sys.argv[1:3]; os.makedirs(dest + "/diag", exist_ok=True)
clean = lambda s: s.replace(os.path.abspath(res) + "/w/", "")
open(dest + "/results.json", "w").write(clean(open(res + "/results.json").read()))
for f in sorted(os.listdir(res + "/w")):
    if f.endswith(".diag") and os.path.getsize(f"{res}/w/{f}"):
        open(f"{dest}/diag/{f[:-5]}.txt", "w").write(clean(open(f"{res}/w/{f}").read()))
