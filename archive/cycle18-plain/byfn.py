"""byfn.py COMPILER FILE... : each function alone with the functions that it calls. A refusal is
counted for the function in which the first place of the diagnostic lies."""
import sys,re,subprocess,tempfile,pathlib,collections
import pank
def pieces(t):
    out=[];
    for m in re.finditer(r'^(?:export\(c\) )?(fn|struct|sum) (\w+)',t,re.M):
        i=t.index('{',m.end()); d=0; j=i
        if m[1]=='fn':            # the body begins behind the result type
            i=t.index('{',t.index('->',m.end())); j=i
        while True:
            c=t[j]
            if t.startswith('//',j): j=t.index('\n',j); continue
            d+=(c=='{')-(c=='}'); j+=1
            if d==0: break
        out.append((m[1],m[2],t[m.start():j]))
    return out
def main(comp,files):
    tot=collections.Counter(); n=0; bad=0
    for f in files:
        t=pathlib.Path(f).read_text(); ps=pieces(t); types=[p[2] for p in ps if p[0]!='fn']; fns={p[1]:p[2] for p in ps if p[0]=='fn'}
        uses={k:{c for c in re.findall(r'\b(\w+)\(',v) if c in fns and c!=k} for k,v in fns.items()}
        seen={}
        for k in fns:
            need=[];st=[k]
            while st:
                x=st.pop()
                if x not in need: need.append(x); st+=uses[x]
            src='\n'.join(types)+'\n'; owner={}
            for x in reversed(need):
                a=src.count('\n')+1; src+=fns[x]+'\n'
                for l in range(a,src.count('\n')+1): owner[l]=(x,l-a)
            p=pathlib.Path(tempfile.gettempdir())/'one.nl'; p.write_text(src)
            r=subprocess.run([comp,'--check',str(p)],capture_output=True,text=True)
            if r.returncode:
                m=re.match(r'.*?:(\d+):\d+-.*?\[([\w-]+)\]: (.*)',r.stdout+r.stderr); w=owner.get(int(m[1]),('types',0)); seen.setdefault((w[0],m[2]),(fns.get(w[0],src).splitlines()[w[1]].strip()[:110],m[3][:90]))
        n+=len(fns); bad+=len({k for k,_ in seen})
        print(pathlib.Path(f).stem,len(fns),'functions,',len({k for k,_ in seen}),'refused themselves')
        for (k,c),(l,msg) in seen.items(): tot[c]+=1; print('   ',c,k,'|',l,'|',msg)
    print(n,bad,dict(tot))
main(sys.argv[1],sys.argv[2:])
