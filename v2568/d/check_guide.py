"""手引きの例を、1つのプログラムとしてコンパイラに通す：python3 check_guide.py NEWLANGC"""
import pathlib, re, subprocess, sys, tempfile
code = "\n".join(re.findall(r"```pank\n(.*?)```", (pathlib.Path(__file__).resolve().parent / "GUIDE.md").read_text(), re.S))
with tempfile.TemporaryDirectory() as x:
    p = pathlib.Path(x) / "guide.nl"
    p.write_text(code)
    r = subprocess.run([sys.argv[1], "--errors=some", "--emit-c-library", x + "/guide", str(p)], capture_output=True, text=True)
print("よし　手引きの例" if not r.returncode else "だめ\n" + r.stderr)
sys.exit(r.returncode)
