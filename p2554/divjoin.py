"""Random functions that take a divided number through arms and a loop to an index.

usage: divjoin.py COUNT SEED COMPILER...   (the first compiler is the reference)
Prints how the others differ from it, and writes the programs to divjoin-SEED.jsonl."""
import collections
import json
import random
import subprocess
import sys
from multiprocessing import Pool

count, seed = int(sys.argv[1]), int(sys.argv[2])
compilers = sys.argv[3:]


def program(number):
    r = random.Random(number)
    k = lambda: r.choice((1, 2, 2, 3, 4, 8))
    names = ["n", "m"]

    def term():
        x = r.choice(names)
        return r.choice((f"{x} / usize({k()})", f"{x} % usize({k()})", x, f"usize({r.randrange(4)})",
                         f"usize({r.randrange(4)}) / usize({k()})"))

    lines = [f"if (usize({r.randrange(4)}) < len(s)) {{ unit }} else {{ return usize(0); }};"]
    if r.random() < .5:
        lines.append(f"if ({r.choice(names)} <= {r.choice(['len(s)', 'usize(8)', 'm'])}) {{ unit }} else {{ return usize(1); }};")
    for i in range(r.randrange(1, 5)):
        shape = r.random()
        if shape < .4:
            value = f"if ({r.choice('cd')}) {{ {term()} }} else {{ {term()} }}"
        elif shape < .55:
            value = f"loop (i = usize(0), v = {term()}) {{ if (i < usize(3)) {{ continue(i + usize(1), v / usize({k()})); }} else {{ break v; }} }}"
        else:
            value = term()
        if "/" not in value and "%" not in value and shape >= .55:
            value = f"{r.choice(names)} % usize({k()})"
        lines.append(f"let v{i} = {value};")
        names.append(f"v{i}")
    lines.append(r.choice((f"let e = read(element(s, {names[-1]}));", f"let e = subspan(s, usize(0), {names[-1]});",
                           f"let e = len(s) - {names[-1]};")))
    return f"fn f(s: span<read,u8>, n: usize, m: usize, c: bool, d: bool) -> usize {{ {' '.join(lines)} {names[-1]} }}\nfn main() -> unit {{ unit }}\n"


def judge(number):
    text = program(number)
    out = []
    for c in compilers:
        done = subprocess.run([c, "--check", "/dev/stdin"], input=text, capture_output=True, text=True)
        out.append((done.returncode, (done.stderr.split("[") + [""])[1].split("]")[0]))
    return text, out


if __name__ == "__main__":
    total = collections.Counter()
    with Pool(4) as pool, open(f"divjoin-{seed}.jsonl", "w") as file:
        for text, out in pool.imap(judge, range(seed, seed + count), 16):
            file.write(json.dumps({"source": text}) + "\n")
            first = out[0][0]
            total["accepted" if not first else "refused"] += 1
            for i, (code, _) in enumerate(out[1:], 1):
                if bool(code) != bool(first):
                    total[f"{i}: {'lost' if code else 'gained'}"] += 1
    print(dict(total))
