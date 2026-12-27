"""Test files that only removed tests used: python3 orphans.py OLDSRC OLDBUILD OLDTESTS NEWSRC NEWBUILD NEWTESTS"""
import subprocess,re,os,json,sys
def live(S,B,Tj):
    S=os.path.realpath(S)+'/'
    allf=[f for f in subprocess.run(['git','ls-files','--cached'],capture_output=True,text=True,cwd='/home/user/w/wt_a').stdout.split('\n') if f.startswith('tests/') and f.endswith(('.c','.h','.py','.sh','.cmake','.inc','.json','.txt')) and not f.endswith('CMakeLists.txt') and os.path.exists(S+f)]
    names={}
    for f in allf:
        b=os.path.basename(f);names.setdefault(b,[]).append(f)
        if f.endswith('.py'):names.setdefault(b[:-3],[]).append(f)
    fs=set(allf);q=[]
    for e in json.load(open(B+'/compile_commands.json')):
        q.append(os.path.realpath(e['file']).replace(S,''))
    for t in json.load(open(Tj))['tests']:
        for a in t.get('command',[]):
            a=os.path.normpath(a)
            if a.startswith(S):
                r=a[len(S):]
                if os.path.isdir(a):q+=[]
                else:q.append(r)
    for f in subprocess.run(['git','ls-files','--cached'],capture_output=True,text=True,cwd='/home/user/w/wt_a').stdout.split('\n'):
        if f.startswith(('.github/','ci/','scripts/','cmake/','oracle/')) or f.endswith('CMakeLists.txt'):
            if os.path.exists(S+f) and not f.endswith('.tsv'):
                q+=[p for p in re.findall(r'tests/[\w./-]+',open(S+f,errors='replace').read()) if p in fs]
    L=set()
    while q:
        f=q.pop()
        if f in L or not os.path.isfile(S+f):continue
        L.add(f)
        if not f.endswith(('.c','.h','.py','.sh','.cmake','.inc','CMakeLists.txt')):continue
        s=open(S+f,errors='replace').read();d=os.path.dirname(f)
        for w in set(re.findall(r'[\w.-]+',s)):
            for t in names.get(w,()):
                td=os.path.dirname(t)
                if t not in L and (td==d or td=='tests/support' or os.path.basename(td) in s or (d.startswith(td+'/') and td!='tests')):q.append(t)
    return L&fs
a=live(*sys.argv[1:4]);b=live(*sys.argv[4:7]);print('\n'.join(sorted(a-b)))
