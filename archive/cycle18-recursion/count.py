"""count.py : compiles c/*.c, reads the call graph that the compiler writes, and prints the functions in a cycle of calls."""
import pathlib,re,subprocess,tempfile,collections
here=pathlib.Path(__file__).parent; w=pathlib.Path(tempfile.mkdtemp()); kinds=collections.Counter(); lines=0
for f in sorted((here/'c').glob('*.c')):
    r=subprocess.run(['gcc','-std=gnu17','-O0','-Wall','-Wextra','-c','-fcallgraph-info','-o',str(w/(f.stem+'.o')),str(f)],capture_output=True,text=True)
    if r.stderr: print(f.stem,r.stderr[:600])
    g=collections.defaultdict(set)
    for a,b in re.findall(r'edge: \{ sourcename: "([^"]+)" targetname: "([^"]+)"',(w/(f.stem+'.ci')).read_text()): g[a].add(b)
    def reach(a):
        seen=set(); st=[a]
        while st:
            for y in g.get(st.pop(),()):
                if y not in seen: seen.add(y); st.append(y)
        return seen
    c=[a.split(':')[-1] for a in list(g) if a in reach(a)]; lines+=len(f.read_text().splitlines()); kinds[f.stem[0]]+=bool(c); print(f.stem,'RECURSIVE '+' '.join(sorted(c)) if c else '-')
print(sum(kinds.values()),'of',len(list((here/'c').glob('*.c'))),dict(kinds),lines,'lines')
