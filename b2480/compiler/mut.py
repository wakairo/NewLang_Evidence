"""Break one guard of the copy at a time; list the bad examples that get through.
usage: mut.py COPY WORK [SUITE.py ...]   (2 workers; a build failure is an error)"""
import sys,os,shutil,subprocess,concurrent.futures as cf
copy,work,*suites=sys.argv[1:]
S='src/semantic_check.c'
M=[("end keeps the facts","            end_members(c, old.governing_domain, 0);","            (void)0;"),
("heap not scanned","            !package_closed(c, p.current_value, domain, 0))","            !package_closed(c, p.current_value, domain, 0) && 0)"),
("join ignores the Domain","        if (!one || (domain && one != domain) || !domain_closed(world, one))","        if (!one)"),
("parent keeps what an edge lost","            i >= edge->member_count || !edge->members[i].live;","            i >= edge->member_count;"),
("iteration start keeps what continue lost","                lost[f] = !(same = false);","                (void)lost;"),
("no default end","        end_members(check->context, 0, 0);","        (void)0;"),
("member aliases unseen","    if (use != PLACE_ACCESS && member_alias(check, place, use)) {","    if (0 && member_alias(check, place, use)) {"),
]
extra=os.path.join(os.path.dirname(os.path.abspath(__file__)),'mut_extra.py')
if os.path.exists(extra): exec(open(extra).read())
def worker(k):
    out=[]; d=f'{work}/src{k}'; b=f'{work}/b{k}'
    shutil.rmtree(d,ignore_errors=True); shutil.copytree(copy,d,ignore=shutil.ignore_patterns('.git'),symlinks=True)
    env=dict(os.environ,CC='gcc-14')
    if not os.path.exists(b+'/build.ninja'):
        subprocess.run(['cmake','-S',d,'-B',b,'-G','Ninja','-DNEWLANG_FRONTEND_ONLY=ON','-DBUILD_TESTING=OFF','-DCMAKE_BUILD_TYPE=Debug','-DCMAKE_C_FLAGS_DEBUG=-O0'],env=env,check=True,capture_output=True)
    src=open(copy+'/'+S).read()
    for name,a,r in M[k::2]:
        assert src.count(a)>=1,(name,a)
        open(d+'/'+S,'w').write(src.replace(a,r,1))
        p=subprocess.run(['ninja','-j2','-C',b,'newlangc'],capture_output=True,text=True)
        if p.returncode: out.append(f'== {name}\nBUILD FAILED '+p.stdout[-600:]); continue
        o=f'== {name}\n'
        for s in suites:
            t=subprocess.run([sys.executable,s,b+'/newlangc',f'{work}/o{k}'],capture_output=True,text=True).stdout
            o+=''.join(l+'\n' for l in t.splitlines() if l.startswith(('BAD','bad')))
        out.append(o)
    return out
with cf.ThreadPoolExecutor(2) as e:
    for r in e.map(worker,range(2)): print("\n".join(r))
