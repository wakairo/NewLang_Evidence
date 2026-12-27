"""usage: faults.py REPO WORK  Break one line of the compiler at a time; the tests of p2576 must fail each time."""
import subprocess,sys,shutil,os
R,W=sys.argv[1:3]; only=sys.argv[3:]
F=[
('bounds-off','src/semantic_check.c','    if (!fits)\n        unproved(check, view(check, offset)->span, "RAW-BOUNDS",','    fits = true;\n    if (!fits)\n        unproved(check, view(check, offset)->span, "RAW-BOUNDS",'),
('byte-one-past','src/integer_guard.c','.constant = (count ? 0 : 1) - (NLWide)length','.constant = -(NLWide)length'),
('source-bound-off','src/semantic_check.c','            !raw_bounds(check, args[3], args[4], source) ||\n',''),
('defined-off','src/semantic_check.c','if (read && !nl_raw_defined_at(c, claim, offset))','if (read && !nl_raw_defined_at(c, claim, offset) && false)'),
('join-first-arm','src/raw_storage.c','        for (size_t edge = 0; edge < count; ++edge) {\n            const NLRawRegionEntry *const from','        for (size_t edge = 0; edge < 1; ++edge) {\n            const NLRawRegionEntry *const from'),
('join-offsets-first-arm','src/raw_storage.c','            size_t edge = 0;\n            while (','            size_t edge = count;\n            while ('),
('no-change-seen','src/semantic_check.c','(updated || link_pointer || raw_bytes_changed(c, post, 2))','(updated || link_pointer || (raw_bytes_changed(c, post, 2) && false))'),
('state-shared-any','src/raw_storage.c','a.validity != NL_RAW_DEFINED || b.validity','a.validity != NL_RAW_DEFINED && b.validity'),
('header-not-compared','src/control.c',' ||\n        !nl_raw_includes(start, b))',')'),
('written-kept-by-unspecified','src/raw_storage.c','    if (status == NL_CHECK_OK)\n        c->regions[range.region - 1].written_count = 0;',''),
('written-kept-by-copy','src/raw_storage.c','if (status == NL_CHECK_OK && !defined)','if (status == NL_CHECK_OK && !defined && false)'),
('copy-keeps-old-state','src/raw_storage.c','{lo - start, hi - lo, old.state};\n                defined','{lo - start, hi - lo, {NL_RAW_DEFINED, false, 0}};\n                defined'),
('copy-source-unread','src/raw_storage.c','if (!defined_range(c, read))','if (false && !defined_range(c, read))'),
('filled-too-far','src/raw_storage.c','destination.start + to.upper, count.lower - slack}','destination.start + to.lower, count.lower}'),
('filled-upper-count','src/raw_storage.c','slack >= count.lower ||','slack >= count.upper ||'),
('reach-short','src/raw_storage.c','rest : slack + count};','rest : count};'),
('uncertain-write-defines','src/raw_storage.c','    if (offset.lower == offset.upper) {\n        const NLRawInterval byte','    if (offset.lower <= offset.upper) {\n        const NLRawInterval byte'),
('read-lowest-only','src/raw_storage.c','offset.upper - offset.lower + 1});\n}\n\n/* One','1});\n}\n\n/* One'),
('c-memcpy','src/c17_copy_call_internal.h','"memmove((unsigned char *)*nl','"memcpy((unsigned char *)*nl'),
('c-operands-swapped','src/c17_copy_call_internal.h','"((unsigned char *)*nl_actual_%zu_0)[nl_actual_%zu_1] "','"((unsigned char *)*nl_actual_%zu_0)[nl_actual_%zu_1 * 0] "'),
('storage-lent-while-moved','src/semantic_check.c','    if (conflicts(check, place, PLACE_ACCESS, value, span))\n        return false;\n    *claim','    *claim'),
('writes-loan','src/semantic_check.c','const bool raw = !write && !field && !s->data.loan.from_ptr &&','const bool raw = !field && !s->data.loan.from_ptr &&'),
('c-proof-off','src/c17_copy_call_internal.h','!nl_integer_replay_raw_range(f, id','0 && !nl_integer_replay_raw_range(f, id'),
]
src=W+'/src'
if not os.path.isdir(src):
    subprocess.run(['cp','-r','--reflink=auto',R,src],check=True) if False else subprocess.run(['rsync','-a','--exclude=.git','--exclude=.deps','--exclude=tests',R+'/',src+'/'],check=True)
    os.symlink(R+'/tests',src+'/tests')
env=dict(os.environ,CC='gcc-14')
if not os.path.isdir(W+'/b'):
    subprocess.run(['cmake','-S',src,'-B',W+'/b','-G','Ninja','-DNEWLANG_FRONTEND_ONLY=ON','-DBUILD_TESTING=OFF','-DCMAKE_BUILD_TYPE=Release'],check=True,env=env,stdout=subprocess.DEVNULL)
T=R+'/tests/p2576/run.py'
def go(name):
    q=subprocess.run(['ninja','-C',W+'/b','newlangc'],capture_output=True,text=True)
    if q.returncode: return 'BUILD '+[l for l in q.stdout.split('\n') if 'error' in l][0][:200]
    ps={p:subprocess.Popen([sys.executable,'-B',T,W+'/b/newlangc','gcc-14','address,undefined',p],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True) for p in ('right','wrong','0','1')}
    out=[]
    for p,x in ps.items():
        e=x.communicate()[1]
        if x.returncode: out.append(p+':'+e.strip().split('\n')[-1][:70])
    return out or 'SURVIVES'
if 1: print('none',go('none'),flush=True)
for n,f,a,b in F:
    if only and n not in only: continue
    t=open(R+'/'+f).read()
    if t.count(a)!=1: print(n,'COUNT',t.count(a)); continue
    open(src+'/'+f,'w').write(t.replace(a,b)); r=go(n); print(n,r,flush=True)
    open(src+'/'+f,'w').write(t)
