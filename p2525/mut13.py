# 守りを1つずつ外した版を作り、固定の試験、F、乱数のどれが見つけるかを数える。python3 mut13.py [名前...]
import subprocess,sys,shutil,os,re
R='/home/user/NewLang_Compiler/src/integer_guard.c'; S='/home/user/w/mut/src/src/integer_guard.c'; O=open(R).read(); B='/home/user/w/mut/b13'
E='exits_keep(body, &loop->kept[i], NL_EXIT_CONTINUE, entry, kept)'
M={
'none':[],
'arm-may-go-on':[('ended && ended->terminates;','ended;'),('arm > 1 || !choice || choice->normal_arms != 1','arm > 1 || !choice')],
'no-entry':[('    if (!entry_keeps(body, relation, loop_entry(loop, true), kept))\n        return false;','    (void)entry_keeps; *kept = true;')],
'helpers-unproved':[('success && *kept && i < loop->count;','false && i < loop->count;')],
'only-the-wrong-helper':[('        loop->count = i = helpers;\n','        for (size_t j = i + 1; j < loop->count; ++j) loop->kept[j - 1] = loop->kept[j];\n        --loop->count; *kept = true; continue;\n')],
'close-unproved':[('        if (!kept) {\n            refused->kept','        if (false && !kept) {\n            refused->kept')],
'no-break':[('? exits_keep(body, &relation, NL_EXIT_BREAK, entry, &kept)','? (kept = true)')],
'closed-unproved':[('    if (!loop->closed)\n        return true;\n','    return true;\n')],
'exit-never-taken':[('if (wanted->exit && linear_contradicts(l, facts))','if (wanted->exit)')],
'evaluated-later':[('l->atoms[index].value <= within->branch_value_prefix;','true;')],
'one-arm-proves':[('if (proves[0] && proves[1])','if (proves[0] || proves[1])')],
'divisor-zero':[('        goal.constant = 1;\n','        goal.constant = 0;\n')],
'any-atom':[('        if (!own && !before_loop(body, atom))\n            return false;\n','        (void)before_loop;\n')],
'product-once':[(': nl_linear_add(out, &form, factor.constant)',': nl_linear_add(out, &form, 1)')],
'break-by-value':[('    const NLLinearFact *carried = facts;\n','    const NLLinearFact *carried = facts; (void)breaks;\n'),('!breaks && i < l->atom_count','i < l->atom_count')],
'edge-asks-others':[('const size_t results = edge ? 0 : l->atom_count;','const size_t results = l->atom_count;')],
'search-again':[('           lists(loop->trials, loop->trial_count, relation);','           ((void)relation, false);')],
}
if __name__=='__main__':
    os.makedirs('/home/user/w/mut/bin13',exist_ok=True)
    subprocess.run('rm -rf /home/user/w/mut/src && cp -r /home/user/NewLang_Compiler /home/user/w/mut/src && rm -rf /home/user/w/mut/src/.git',shell=True)
    if not os.path.isdir(B): subprocess.run(['cmake','-G','Ninja','-S','/home/user/w/mut/src','-B',B,'-DNEWLANG_FRONTEND_ONLY=ON','-DBUILD_TESTING=OFF','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_C_COMPILER=gcc-14','-DCMAKE_C_FLAGS=-Wno-error'],stdout=subprocess.DEVNULL)
    for n in (sys.argv[1:] or M):
        s=O
        for a,b in M[n]:
            assert s.count(a)==1,(n,s.count(a),a); s=s.replace(a,b)
        open(S,'w').write(s)
        r=subprocess.run(['ninja','-C',B,'newlangc'],capture_output=True,text=True); assert r.returncode==0,(n,r.stdout[-1500:])
        k=f'/home/user/w/mut/bin13/{n}'; shutil.copy(B+'/newlangc',k)
        def out(*a,**x):
            return subprocess.run(a,capture_output=True,text=True,**x).stdout
        l=[x.split()[1] for x in out('python3','/tmp/tv.py',k).splitlines() if x.startswith('XXX')]
        l2=[x.split()[0] for x in out('python3','/tmp/lt.py',k).splitlines() if ' want ' in x]
        z=out('python3','exitmut.py','0','1000000',k,cwd='/home/user/w/c13/f2516',env=dict(os.environ,SEC='15',NOCALL='1')).count('!!!')
        print(n,'| p2525',len(l),l[:3],'| p2506',len(l2),l2[:2],'| random',z,flush=True)
