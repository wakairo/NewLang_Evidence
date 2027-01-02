import subprocess,sys,time,os
s=open('tests/p2596/owner_words.py').read(); g={}
exec(s[:s.index("BEGIN = ")].replace("newlangc, cc = sys.argv[1:]","newlangc, cc = 'x','y'"),g)
F=g['TYPES']+"".join(d+"\n" for d,*_ in g['WORDS'])
for n in(20,80,150,260,400):
    body="match try_allocate_one<N>() { None => { unit }, Some(g) => { let mm0 = Maybe::Yes(own(g, u8(1))); "+"".join(f"let mm{i+1} = swapm(mm{i}, c); " for i in range(n))+f"let z = end_some(mm{n}, c); unit }}, }}"
    t=F+"fn swapm(m: Maybe, c: bool) -> Maybe { match m { No => { Maybe::No }, Yes(x) => { if (c) { close(x); return Maybe::No; } else { unit }; Maybe::Yes(x) }, } }\nfn go(c: bool) -> unit { "+body+" }\nfn main() -> unit { go(u8(1) == u8(1)) }\n"
    open('/tmp/longs.nl','w').write(t); o=[]
    for b in sys.argv[1:]:
        r=[]
        for a in(['--check','/tmp/longs.nl'],['--emit-c17-to','/tmp/longs.c','/tmp/longs.nl']):
            s0=time.time(); p=subprocess.run([b]+a,capture_output=True,text=True); r+= [p.returncode,round(time.time()-s0,2),(p.stderr.split('[')+[''])[1][:28] if p.returncode else '']
        o.append(r)
    print(n,o)
