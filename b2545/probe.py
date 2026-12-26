#!/usr/bin/env python3
"""probe.py TREE: after memo.py. NLC_PROBE=n: search with a limit of n first; only an undecided one asks the cache.
NLC_DROP=1024 also keys the facts that are not equal. NLC_DROP=2048 trusts a `true` of `agreed` that met the small limit."""
import sys
from pathlib import Path
p = Path(sys.argv[1]) / 'src/linear_facts.c'; s = p.read_text()
def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
one('        if (f->unequal) continue; /* no search reads it */', '        if (f->unequal && !(nlc.drop & 1024)) continue; /* no search reads it */')
one('    n->hash = nlc.drop & 16 ? h & 4095 : h;', '    n->hash = nlc.drop & 16 ? h & 4095 : h;\n    n->zero = nlc_unequal; n->hash ^= n->zero * UINT64_C(0x9E3779B97F4A7C15);')
one('        c_make(&u.node, &f->form, s, id);\n', '        nlc_unequal = f->unequal;\n        c_make(&u.node, &f->form, s, id);\n        nlc_unequal = 0;\n')
one('static void c_make(', 'static uint32_t nlc_unequal;\nstatic void c_make(')
one('(nlm.states_limit ? nlm.states_limit : MAX_COMBINATIONS)', '(nlc_probing ? nlc_probing : nlm.states_limit ? nlm.states_limit : MAX_COMBINATIONS)')
one('static bool at_most_zero(Search *, const NLLinearForm *goal, size_t depth);', 'static size_t nlc_probing;\nstatic bool at_most_zero(Search *, const NLLinearForm *goal, size_t depth);')
one('static void nlc_put(', '''static bool proves(Search *search, const NLLinearForm *goal);
static int nlc_probe(const Search *whole, const NLLinearForm *goal)
{
    static int small = -1;
    if (small < 0) small = getenv("NLC_PROBE") ? atoi(getenv("NLC_PROBE")) : 0;
    if (!small) return 2;
    Search s = *whole;
    nlc_probing = (size_t)small;
    const bool found = goal ? proves(&s, goal) : contradicts(&s);
    nlc_probing = 0;
    const bool met = s.combinations == (size_t)small;
    nlm.states[nlm.loop > 0][nlm.kind] += s.combinations;
    if (!met) return found;
    if (found && (!s.used || nlc.drop & 2048)) return 1; /* a proof is a proof */
    if (found) ++nlc.undecided;
    return 2;
}
static void nlc_put(''')
for g in ('goal', 'NULL'):
    s = s.replace(f'    const int earlier = nlc_get(&search, {g});\n', f'''    const int probe = nlc_probe(&search, {g});
    if (probe < 2 && !nlc.verify)
        return probe;
    const int earlier = nlc_get(&search, {g});
''').replace(f'''        nlc_put(&search, {g}, found);
''', f'''        nlc_put(&search, {g}, found);
    if (probe < 2)
        nlc.probe_wrong += probe != found;
''')
one('M(peak);', 'M(undecided); M(probe_wrong); M(peak);')
p.write_text(s)
h = p.parent / 'nlm.h'; t = h.read_text(); h.write_text(t.replace('wrong_true, stored', 'wrong_true, undecided, probe_wrong, stored'))
