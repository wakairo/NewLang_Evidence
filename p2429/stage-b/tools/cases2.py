import sys,subprocess,re,json
T={'two_heap_test':('tests/fixtures/two_heap_semantic.nl','x'),'allocated_join_test':('tests/fixtures/allocated_join_semantic.nl',),'five_root_source_test':None}
import glob
def nat(n,c):
    f=f'/tmp/w/f/{n}'; open(f+'.c','w').write(c)
    r=[subprocess.run(['/tmp/w/bin/gcc','-std=c17','-Wall','-Wextra','-Werror','-pedantic-errors','-fsanitize=address,undefined','-Wl,--wrap=malloc',f+'.c','/tmp/w/f/wrap.c','-o',f+'.x']).returncode]
    return r+[subprocess.run([f+'.x'],env={'K':str(k)},stderr=subprocess.DEVNULL).returncode for k in range(8)]
def go(name,cases,comp='/tmp/w/n1'):
    for c in cases:
        n,text,st,d=c[:4]
        open(f'/tmp/w/f/{n}.nl','w').write(text)
        r=subprocess.run([comp,f'/tmp/w/f/{n}.nl'],capture_output=True,text=True)
        if r.returncode!=st or d not in r.stderr:
            print(name,'|',n,'|',st,d,'->',r.returncode,re.findall(r'\[([A-Z0-9-]+)\]',r.stderr), nat(n,r.stdout) if not r.returncode else '')
if __name__=='__main__':
    import shlex
    for t in ('two_heap_test','allocated_join_test','five_root_source_test'):
        p=f'tests/integration/{t}.py'; src=open(p).read().split('with tempfile')[0]
        fx={'two_heap_test':sorted(glob.glob('tests/fixtures/two_heap*.nl'))[0],'allocated_join_test':'tests/fixtures/nested_allocation_join.nl','five_root_source_test':'y'}[t]
        sys.argv=['x','/tmp/w/n1',fx]+(['z'] if t.startswith('two') else [])
        g={'__file__':p}; exec(src,g); go(t,g['cases'])
