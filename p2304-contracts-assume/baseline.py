from pathlib import Path
import resource
import subprocess
import sys

resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
root = Path(__file__).resolve().parent
output = root / "baseline"
output.mkdir()
tool = sys.argv[1]
def run(folder, name, *args):
    p = subprocess.run(args, capture_output=True)
    (folder / (name + ".args")).write_text("\n".join(map(str, args)) + "\n")
    (folder / (name + ".stdout")).write_bytes(p.stdout)
    (folder / (name + ".stderr")).write_bytes(p.stderr)
    (folder / (name + ".status")).write_text(str(p.returncode)+"\n")
    print(folder.name, name, p.returncode, len(p.stdout), p.stderr.decode(errors="replace").splitlines()[:1], flush=True)
    return p
for src in sorted((root / "first").glob("*.pank")):
    case = output / src.stem
    case.mkdir()
    named = case / "named.c"
    named.write_bytes(b"prior-c\x00\xff\n")
    run(case,"check",tool,"--check",src)
    for mode in ("check","assume"):
        flag = "--contracts="+mode
        run(case,mode+"-check",tool,flag,"--check",src)
        run(case,mode+"-stdout",tool,flag,src)
        run(case,mode+"-named",tool,flag,"--emit-c17-to",named,src)
        assert named.read_bytes() == b"prior-c\x00\xff\n"
    p=run(case,"default",tool,src)
    if p.returncode == 0:
        for opt in ("-O0","-O2"):
            exe=case/("native"+opt)
            assert run(case,"gcc"+opt,"gcc","-x","c","-std=c17","-pedantic-errors","-Wall","-Wextra","-Werror",opt,case/"default.stdout","-o",exe).returncode == 0
            run(case,"native"+opt,exe)
            exe.unlink()
    assert run(case,"default-named",tool,"--emit-c17-to",named,src).returncode == p.returncode
    assert named.read_bytes() == (p.stdout if p.returncode == 0 else b"prior-c\x00\xff\n")
