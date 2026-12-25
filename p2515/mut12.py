import subprocess,sys,shutil,os,re
S='/home/user/w/mut/src/src/integer_guard.c'; O=open('/home/user/NewLang_Compiler/src/integer_guard.c').read()
SC='/home/user/w/mut/src/src/semantic_check.c'; OC=open('/home/user/NewLang_Compiler/src/semantic_check.c').read()
CC='/home/user/w/mut/src/src/control.c'; OCC=open('/home/user/NewLang_Compiler/src/control.c').read()

RK='''        if (!entry_keeps(body, relation, entry, &kept) ||
            (kept &&
             !exits_keep(body, relation, NL_EXIT_CONTINUE, entry, &kept)))
            return false;
'''
KE='''    if (!entry_keeps(body, relation, entry, kept))
        return false;
'''
LC='''    if (!loop->closed)
        return true;
'''
CK='(entry.facts == loop_entry_facts)'
SKIPE=RK.replace('if (!entry','kept = true;\n        if (!%s && !entry'%CK)
CLOSE='''    if (first < loop->count) {
        refused->kept'''
RP='''    const NLCheckStatus relations = nl_loop_relations_replay(loop->body);'''
M={
'none':[],
'close-unproved':[(CLOSE,CLOSE.replace('first <','false && first <'))],
'nothing-proved':[(RK,'        (void)exits_keep;\n')],
'no-entry':[(RK,RK.replace('!entry_keeps(body, relation, entry, &kept)','!(kept = true)')),(KE,'    (void)entry_keeps; *kept = true;\n')],
'no-entry-check-only':[(RK,SKIPE),(KE,'    *kept = true;\n')],
'entry-of-the-question':[('static bool keep_relation(','static NLIntegerPath asked;\nstatic bool keep_relation('),('    const NLIntegerPath entry = loop_entry(loop, false);\n','    NLIntegerPath entry = asked;\n    entry.finds = false;\n'),('    NLIntegerPath again = path;\n','    NLIntegerPath again = path;\n    if (path.facts != loop_edge_facts) asked = path;\n')],
'entry-without-guards':[('i < loop->guard_count; ++i)','false && i < loop->guard_count; ++i)')],
'entry-innermost-guard-only':[('i < loop->guard_count; ++i)','i < (loop->guard_count > 1); ++i)')],
'no-break':[('? exits_keep(body, &relation, NL_EXIT_BREAK,','? (kept = true) || exits_keep(body, &relation, NL_EXIT_BREAK,')],
'no-continue':[(RK,RK.replace('(kept &&','(kept && false &&')),(LC,'    return true;\n')],
'no-late-continue':[(LC,'    return true;\n')],
'one-falls-alone':[(CLOSE,'''    while (first < loop->count) {
        memmove(&loop->kept[first], &loop->kept[first + 1], (loop->count - first - 1) * sizeof(loop->kept[0]));
        --loop->count;
        if (!relations_kept(body, loop_entry(loop, false), &first)) return NL_CHECK_OUT_OF_MEMORY;
    }
'''+CLOSE)],
'any-atom':[('        if (!own && !before_loop(body, atom))\n            return false;\n','        (void)before_loop;\n')],
'no-refusals':[('LOOP_REFUSALS = 8 ','LOOP_REFUSALS = 0 ')],
'two-refusals':[('LOOP_REFUSALS = 8 ','LOOP_REFUSALS = 2 ')],
'break-by-value':[('!breaks && i < l->atom_count','i < l->atom_count')],
'no-replay':[('CC',RP,'    const NLCheckStatus relations = NL_CHECK_OK;')],
'forget-refused':[('        lists_relation(loop->refused, relation))','        false)')],
}
def put(p,t):
    if open(p).read()!=t: open(p,'w').write(t)
def build(n):
    s,c,cc=O,OC,OCC
    for m in M[n]:
        if m[0]=='CC': assert cc.count(m[1])==1; cc=cc.replace(m[1],m[2])
        else: assert s.count(m[0])==1,(n,s.count(m[0]),m[0]); s=s.replace(*m)
    put(S,s);put(SC,c);put(CC,cc)
    b='/home/user/w/mut/b'
    if not os.path.isdir(b): subprocess.run(['cmake','-G','Ninja','-S','/home/user/w/mut/src','-B',b,'-DNEWLANG_FRONTEND_ONLY=ON','-DBUILD_TESTING=OFF','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_C_COMPILER=gcc-14','-DCMAKE_C_FLAGS=-Wno-error'],check=True,capture_output=True)
    r=subprocess.run(['ninja','-C',b,'newlangc'],capture_output=True,text=True)
    assert r.returncode==0,(n,r.stdout[-1500:])
    os.makedirs('/home/user/w/mut/bin',exist_ok=True); shutil.copy(b+'/newlangc',f'/home/user/w/mut/bin/{n}')
if __name__=='__main__':
    T='/home/user/NewLang_Compiler/tests/p2506/loops.py'
    for n in (sys.argv[1:] or M):
        build(n)
        r=subprocess.run([sys.executable,'/tmp/lt.py',f'/home/user/w/mut/bin/{n}'],capture_output=True,text=True)
        l=[x.split()[0] for x in r.stdout.splitlines() if ' want ' in x]
        print(n,len(l),l[:6],r.stderr[-200:],flush=True)
