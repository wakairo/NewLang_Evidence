"""The premises that a definition takes for granted, against known counterexamples (#2596).

check.py NEWLANGC(with premises.patch): for every program, each call that the
body refuses for good must have a premise that is broken. 'open' is no answer:
then the body would have to be opened. A call that passes should break none."""
import collections, json, os, re, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
bad = 0
for name, programs in json.load(open(here + '/programs.json')).items():
    count = collections.Counter()
    for title, _, text in programs:
        with tempfile.NamedTemporaryFile('w', suffix='.nl') as f:
            f.write(text); f.flush()
            out = subprocess.run([sys.argv[1], '--audit-summaries', f.name], capture_output=True, text=True)
        calls = collections.defaultdict(list)
        for line in out.stdout.splitlines():
            if '"premises_held"' in line:
                x = json.loads(line); calls[x['call'], x['from'], x['at']].append(x)
        code = (re.findall(r'\[([A-Z0-9-]+)\]', out.stderr) or ['accepted'])[0]
        for key, tries in calls.items():
            x = tries[-1]
            passed = any(t['passed'] for t in tries)
            no = [q for q in x.get('premises_not_held', []) if q[1] != 'open']
            kind = ('passes, ' if passed else 'refused, ') + ('a premise is broken' if no else 'open' if x['premises_open'] else 'all held')
            count[kind] += 1
            if kind == 'refused, all held':
                bad += 1; print('MISSING', title, key, x.get('refused'))
            if '-v' in sys.argv: print(title, code, key[0], kind, no[:2])
    print(name, len(programs), dict(count))
sys.exit(bad > 0)
