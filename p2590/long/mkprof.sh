# up's src with counting, no practical limit -> prof2; also plain up -> e2
cd /tmp/m; . /tmp/env.sh; rm -rf up2/src; cp -r up/src up2/; cmake --build b22 --target newlangc -j4 2>&1 | grep -E 'error|warning'; cp b22/newlangc $1
python3 - <<'P'
import re
p='/tmp/m/up2/src/integer_guard.c'; s=open(p).read()
s=s.replace('static NLWide linear_maximum(','size_t cnt_t, cnt_tw;\nstatic NLWide linear_maximum(',1)
i=s.index('static bool linear_taken(')
s=s[:i]+s[i:].replace('    l->path = NULL;','    size_t before_w = l->work; ++cnt_t;\n    l->path = NULL;',1).replace('    l->facts = facts;','    cnt_tw += l->work - before_w;\n    l->facts = facts;',1)
a='        first->proof_work += l.work;\n'
assert a in s
s=s.replace(a,a+'''        if (getenv("PROF") && l.wide) {
            fprintf(stderr, "Q t %zu tw %zu site %zu rel %d body %d work %zu atoms %zu found %d\\n", cnt_t, cnt_tw, (size_t)goal->fragment->count, goal->relation != NULL, goal->body != NULL, (size_t)l.work, l.atom_count, *found); cnt_t = cnt_tw = 0; }
''')
if '<stdio.h>' not in s: s='#include <stdio.h>\n#include <stdlib.h>\n'+s
open(p,'w').write(s)
p='/tmp/m/up2/src/semantic_check.c'; s=open(p).read()
s=re.sub(r'ORDINARY_FUNCTION = [0-9_]+','ORDINARY_FUNCTION = 400000000',s)
open(p,'w').write(s)
P
cmake --build b22 --target newlangc -j4 2>&1 | grep -E 'error|warning'; cp b22/newlangc p_$1
