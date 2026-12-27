"""Remove tests from the CMake files of a tree: python3 prune_cmake.py TREE TRACE DEL_FILE BUILD(ctest json)
A trace names each expanded command with its lines."""
import json,re,sys,os,collections,subprocess
R=sys.argv[1].rstrip('/')+'/';dele=set(open(sys.argv[3]).read().split());J=json.load(open(sys.argv[4]))
ev=[]
for l in open(sys.argv[2]):
    try:e=json.loads(l)
    except ValueError:continue
    if e.get('file','').startswith(R) and '/.deps/' not in e['file']:ev.append((e['file'][len(R):],e['line'],e.get('line_end',e['line']),e['cmd'].lower(),e['args']))
at=collections.defaultdict(list)
for f,a,b,c,args in ev:at[f,a,b,c].append(args)
use=collections.defaultdict(set)
for t in J['tests']:
    for a in t.get('command',[]):
        for p in re.split(r'[=;,]',a):use[os.path.basename(p)].add(t['name'])
targets={x[0] for (f,a,b,c),v in at.items() if c=='add_executable' for x in v}
gone={t for t in targets if use[t] and use[t]<=dele}
print('targets removed',len(gone))
drop=collections.defaultdict(set);edits=collections.defaultdict(list);manual=[]
def mark(f,a,b):drop[f]|=set(range(a,b+1))
for (f,a,b,c),v in at.items():
    if c=='add_test':
        n=[x[1] if x[0]=='NAME' else x[0] for x in v]
        if all(x in dele for x in n):mark(f,a,b)
        elif any(x in dele for x in n):manual.append((f,a,b,'add_test',[x for x in n if x in dele]))
    elif c=='set_tests_properties':
        names=[x for y in v for x in y[:y.index('PROPERTIES')]]
        if all(x in dele for x in names):mark(f,a,b)
        elif any(x in dele for x in names):edits[f].append((a,b,[x for x in names if x in dele]))
    elif c in('add_executable','set_target_properties') or c.startswith('target_'):
        n=[x[0] for x in v]
        if all(x in gone for x in n):mark(f,a,b)
        elif any(x in gone for x in n):manual.append((f,a,b,c,[x for x in n if x in gone]))
    elif c=='add_dependencies' and any(set(x)&gone for x in v):manual.append((f,a,b,c,v))
for f in set(drop)|set(edits):
    L=open(R+f).read().split('\n')
    for a,b,names in edits[f]:
        if a in drop[f]:continue
        t='\n'.join(L[a-1:b])
        for n in names:
            u=re.sub(r'(?<=[\s(])'+re.escape(n)+r'(?=\s)\s?','',t)
            if u==t:manual.append((f,a,b,'name in set_tests_properties',n))
            t=u
        L[a-1]=t
        for i in range(a,b):L[i]=None
    out=[l for i,l in enumerate(L,1) if i not in drop[f] and l is not None]
    s='\n'.join(out);old=None
    while old!=s:
        old=s
        s=re.sub(r'(?m)^[ \t]*foreach\([^()]*\)\s*\n(?:[ \t]*(?:set|get_filename_component)\([^()]*\)\s*\n)*[ \t]*endforeach\([^()]*\)[ \t]*(?:\n|\Z)','',s)
        s=re.sub(r'(?m)^[ \t]*if\([^\n]*\)\s*\n[ \t]*endif\([^()]*\)[ \t]*(?:\n|\Z)','',s)
    open(R+f,'w').write(s)
for m in manual:print('MANUAL',m)
