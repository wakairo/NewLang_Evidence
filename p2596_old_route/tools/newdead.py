"""delete what neither main nor the seeding API of the unit tests reaches"""
import sys,glob,collections as C,os,re; sys.path.insert(0,'/tmp/o'); from cg import *
KEEPF='semantic.c parser.c semantic_check.c control.c function_body.c raw_storage.c recursive_type.c value_lists.c integer_guard.c main.c'.split()
DROP='nl_node_join_arm_check nl_captured_closure_probe'.split()
files=sorted(glob.glob('src/*.c')+glob.glob('src/*.h')+glob.glob('include/newlang/*.h')); t=C.Counter(); go=True
while go:
    D=load(files); keep=[(f,k) for f in D for k,x in enumerate(D[f][2]) if x[2]=='func' and os.path.basename(f) in KEEPF and x[3][0] not in DROP and not '\n'.join(D[f][1][x[0]:x[1]]).lstrip().startswith('static')]
    alldefs={n for f in D for x in D[f][2] if x[2]=='func' for n in x[3]}
    seen,_=reach(D,['main']+keep); by=C.defaultdict(list)
    for f in D:
        for k,x in enumerate(D[f][2]):
            if x[3]==['struct'] or x[3] and x[3][0] in('_XOPEN_SOURCE','Door','COPY_METADATA'): continue
            if x[2]=='pp' or not x[3] or x[2]=='macro' and x[3][0].endswith('_H'): continue
            if (f,k) in seen and not(x[2]=='proto' and not set(x[3])&alldefs and x[3][0].startswith('nl_')): continue
            t[f]+=x[1]-x[0]; by[f].append(k)
            if '-v' in sys.argv: print(f,x[2],x[3][0],x[1]-x[0])
    go='--go' in sys.argv and bool(by)
    if go:
        for f in by: delete(D,f,by[f])
print(sum(t.values()),t)
