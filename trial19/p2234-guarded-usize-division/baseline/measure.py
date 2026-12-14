from pathlib import Path
import json, hashlib, os, subprocess, sys
compiler = Path(sys.argv[1]).resolve()
batch = Path(sys.argv[2]).resolve()
sources = Path(sys.argv[3]).resolve()
env = dict(os.environ, LC_ALL="C")
batch.mkdir(parents=True, exist_ok=True)
def run(dir, label, command, cwd):
    p = subprocess.run(command, capture_output=True, cwd=cwd, env=env, timeout=75)
    (dir / f"{label}.stdout").write_bytes(p.stdout)
    (dir / f"{label}.stderr").write_bytes(p.stderr)
    return {"cmd":list(map(str,command)), "exit":p.returncode,
            "out":len(p.stdout), "err":len(p.stderr),
            "stdout_sha256":hashlib.sha256(p.stdout).hexdigest(),
            "stderr_sha256":hashlib.sha256(p.stderr).hexdigest()}
results = {}
for src in sorted(sources.glob("*.pank")):
    d = batch / src.stem
    d.mkdir()
    sentinel = b"previous complete output\n"
    existing, absent = d / "existing.c", d / "absent.c"
    existing.write_bytes(sentinel)
    metadata = existing.stat()
    obs = {}
    for phase, flags in (("check",["--check"]),("stdout",[]),
                         ("named",["--emit-c17-to",existing]),
                         ("fresh",["--emit-c17-to",absent])):
        obs[phase] = run(d, phase, [compiler,*flags,src.name], sources)
    if obs["stdout"]["exit"] == 0:
        assert existing.read_bytes() == absent.read_bytes() == (d / "stdout.stdout").read_bytes()
        for host in ("gcc","clang"):
            for opt in ("-O0","-O2"):
                label = host+opt
                exe = d / "program"
                obs[label + "-build"] = run(d,label+"-build",[host,"-std=c17","-pedantic-errors","-Wall","-Wextra","-Werror",opt,absent,"-o",exe],d)
                if obs[label + "-build"]["exit"] == 0:
                    obs[label + "-native"] = run(d,label+"-native",[exe],d)
                    exe.unlink()
    else:
        current = existing.stat()
        assert obs["stdout"]["out"] == 0
        assert not absent.exists() and existing.read_bytes()==sentinel
        assert (metadata.st_ino,metadata.st_mtime_ns,metadata.st_ctime_ns)==(current.st_ino,current.st_mtime_ns,current.st_ctime_ns)
    results[src.stem]=obs
    print(src.name, *(obs[k]["exit"] for k in ("check","stdout","named","fresh")), (d / "stdout.stderr").read_text().splitlines()[:1])
cmp = batch/"c-control"
cmp.mkdir()
if (sources/"serial_rate_guard.c").exists():
    for host in ("gcc","clang"):
        for opt in ("-O0","-O2"):
            label=host+opt
            exe=cmp/"control"
            assert run(cmp,label+"-build",[host,"-std=c17","-pedantic-errors","-Wall","-Wextra","-Werror",opt,sources/"serial_rate_guard.c","-o",exe],cmp)["exit"]==0
            assert run(cmp,label+"-native",[exe],cmp)["exit"]==0
            exe.unlink()
            assert (cmp/(label+"-native.stdout")).read_bytes()==b"staged 0 312 2 41\nbusy 1 625 2 42\nzero 2 625 2 43\ncaller 625 2\n"
(batch/"results.json").write_text(json.dumps(results,indent=2)+"\n")
