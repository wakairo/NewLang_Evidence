import subprocess,re,os,glob,json,collections as C
os.chdir('/tmp/w/o1'); W='/tmp/w/o1/'
files=subprocess.run(['git','ls-files'],capture_output=True,text=True).stdout.split('\n')[:-1]
T={f for f in files if f.startswith('tests/')}
used=set()
for l in open('/tmp/o/acc/log'):
    l=os.path.normpath(l.strip())
    if l.startswith(W): used.add(l[len(W):])
# compiled sources and headers
for l in subprocess.run(['ninja','-C','/tmp/b/t','-t','deps'],capture_output=True,text=True).stdout.split('\n'):
    l=os.path.normpath(l.strip())
    if l.startswith(W): used.add(l[len(W):])
# commands of tests, CMake files, tables
cm=json.loads(subprocess.run(['ctest','--show-only=json-v1'],cwd='/tmp/b/t',capture_output=True,text=True).stdout)
for t in cm['tests']:
    for a in t.get('command',[]):
        for m in re.findall(r'/tmp/w/o1/[^\s;]*',a): used.add(os.path.normpath(m)[len(W):])
for f in files:
    if os.path.basename(f)=='CMakeLists.txt' or f.endswith('.cmake'):
        t=open(f).read(); d=os.path.dirname(f)
        for m in re.findall(r'[\w./${}-]+\.(?:c|h|py|nl|json|tsv|txt|sh)\b',t):
            for b in ('',d): used.add(os.path.normpath(os.path.join(b,m.replace('${CMAKE_CURRENT_SOURCE_DIR}/','').replace('${CMAKE_CURRENT_LIST_DIR}/',d+'/'))))
for f in('ci/minimum/corpus.tsv','tests/p2596/kept.tsv'):
    for l in open(f): used.add('tests/'+l.split('\t')[0]); used.add(l.split('\t')[0])
used.add('tests/p2596/kept_programs')
U=T&used
json.dump(sorted(T-U),open('/tmp/o/unused.json','w'))
print(len(T),len(U),len(T-U)); print(C.Counter(os.path.splitext(f)[1] for f in T-U).most_common(20)); print(C.Counter(os.path.splitext(f)[1] for f in U).most_common(12))
print(sum(os.path.getsize(f) for f in T-U)/1e6,'MB')
