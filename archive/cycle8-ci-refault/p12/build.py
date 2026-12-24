"""build.py TREE OUT: ASan build of the p1643 program with fault 12 on (bad) and off (good).
The instrumented control.c gives reference counts a settable upper limit and logs every count change."""
import subprocess,sys,re
from pathlib import Path
T,O=Path(sys.argv[1]),Path(sys.argv[2]); O.mkdir(exist_ok=True)
s=(T/'src/control.c').read_text(); L=s.split('\n')
assert L[890]=='    if (status != NL_CHECK_OK) {' and 'retain_target(body->function_target)' in L[889]
def inst(s):
    a='    if (t->owners == SIZE_MAX)\n        return NL_CHECK_RESOURCE_LIMIT;\n    ++t->owners;\n'
    assert s.count(a)==1
    s=s.replace(a,'    if (t->owners >= t12_limit) {\n        t12_log("refuse", t, t->owners);\n        return NL_CHECK_RESOURCE_LIMIT;\n    }\n    ++t->owners;\n    t12_log("retain", t, t->owners);\n')
    a='    if (t != NULL && --t->owners == 0)\n        free(t);\n'; assert s.count(a)==1
    s=s.replace(a,'    if (t != NULL) {\n        t12_log("release", t, t->owners - 1);\n        if (--t->owners == 0)\n            free(t);\n    }\n')
    a='    *t = (NLControlTarget){kind, 1};\n'; assert s.count(a)==1
    s=s.replace(a,a+'    t12_log("create", t, 1);\n')
    return 'typedef __SIZE_TYPE__ t12_size;\nextern t12_size t12_limit;\nvoid t12_log(const char *, const void *, t12_size);\n'+s
bad=L[:]; bad[890]='    if (0 && (status != NL_CHECK_OK)) {'
(O/'good.c').write_text(inst(s)); (O/'bad.c').write_text(inst('\n'.join(bad)))
main=(T/'tests/p1643/probe.c').read_text().replace('"../p1638/probe.c"',f'"{T}/tests/p1638/probe.c"').replace('int main(int argc, char **argv)','int p1643_main(int argc, char **argv)')
p38=(T/'tests/p1638/probe.c').read_text().replace('    if (!fail_after)\n','    if (t12_fail())\n        return NULL;\n    if (!fail_after)\n',1)
(O/'p1638.inc').write_text('#include <stdbool.h>\nstatic bool t12_fail(void);\n'+p38)
main=main.replace(f'"{T}/tests/p1638/probe.c"','"p1638.inc"')
i=main.index('NLCheckStatus __wrap_nl_control_quantity_return_receipt_issue('); j=main.index('\n}\n',i)+3
main=main[:i]+'''NLCheckStatus t12_issue_wrap(NLCheckedFragment *, const NLCheckedFragment *, NLCheckedNodeId, const NLSemanticContext *);
NLCheckStatus __wrap_nl_control_quantity_return_receipt_issue(NLCheckedFragment *b, const NLCheckedFragment *c, NLCheckedNodeId i, const NLSemanticContext *w)
{ return t12_issue_wrap(b, c, i, w); }
'''+main[j:]
(O/'p1643.inc').write_text(main)
cc=['gcc-14','-std=c17','-g','-O0','-fsanitize=address','-fno-omit-frame-pointer','-I',str(T/'include'),'-I',str(T/'src'),'-I',str(O)]
cm=(T/'CMakeLists.txt').read_text(); src=set(re.findall(r'src/\w+\.c',cm))-{'src/main.c','src/control.c'}
jobs=[(T/p,O/(Path(p).stem+'.o')) for p in sorted(src)]+[(O/'good.c',O/'v_good.o'),(O/'bad.c',O/'v_bad.o'),(Path(__file__).with_name('probe12.c'),O/'v_probe.o')]
import concurrent.futures as cf
def go(j):
    r=subprocess.run([*cc,'-c',j[0],'-o',j[1]],capture_output=True,text=True); return j[0],r.returncode,r.stderr
with cf.ThreadPoolExecutor(2) as e:
    for n,c,err in e.map(go,jobs):
        if c: print('FAIL',n,err[:600])
objs=[str(j[1]) for j in jobs if not j[1].name.startswith('v_')]
for v in('good','bad'):
    r=subprocess.run([*cc,O/'v_probe.o',O/f'v_{v}.o',*objs,'-Wl,--wrap=malloc','-Wl,--wrap=calloc','-Wl,--wrap=realloc','-Wl,--wrap=nl_h_custody_seal_result','-Wl,--wrap=nl_control_quantity_return_receipt_issue','-o',O/v],capture_output=True,text=True)
    print(v,r.returncode,r.stderr[-800:])
