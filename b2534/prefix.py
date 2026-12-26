#!/usr/bin/env python3
"""How the check grows with the number of calls in main: keeps the first k `let` lines of main, with or without asserts.

usage: prefix.py NEWLANGC PROGRAM.nl [PREFIX_OF_CALL_LINES]   (NEWLANGC is the copy made by instrument.py)"""
import json, os, re, subprocess, sys, tempfile
compiler, source = sys.argv[1:3]
text = open(source).read()
at = text.index('fn main(')
head, lines = text[:at], text[at:].split('\n')
calls = [i for i, l in enumerate(lines) if re.match(r'\s*let v\d+ = ', l)]
print('| calls | asserts | s | verdict | bodies | joins | pairs of facts | states | repeated |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |')
sizes = [k for k in (0, 1, 2, 4, 8, 16, 32, 64) if k < len(calls)] + [len(calls)]
for asserts in (True, False):
    for k in sizes:
        gone = set(calls[k:])
        names = [re.match(r'\s*let (v\d+)', lines[i])[1] for i in gone]
        body = [l for i, l in enumerate(lines) if i not in gone and not (re.match(r'\s*assert\(', l) and (not asserts or any(re.search(rf'\b{n}\b', l) for n in names)))]
        with tempfile.TemporaryDirectory() as d:
            open(d + '/a.nl', 'w').write(head + '\n'.join(body))
            r = subprocess.run([compiler, '--check', d + '/a.nl'], env={**os.environ, 'NLM': '2', 'NLM_OUT': d + '/o'}, capture_output=True, text=True)
            o = json.load(open(d + '/o'))
        s = sum(o['states'])
        print(f"| {k} | {'yes' if asserts else 'no'} | {o['total'] / 2.327e9:.2f} | {'accepted' if r.returncode == 0 else (re.findall(r'\[([A-Z0-9-]+)\]', r.stderr + r.stdout) or ['?'])[0]} | {o['bodies']} | {o['joins']} | {o['join_pairs']} | {s} | {100 * sum(o['again_states']) // max(s, 1)}% |")
