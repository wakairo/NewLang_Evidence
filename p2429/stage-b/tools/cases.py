import sys,subprocess,re
for t,fx in (('allocated_node_test','allocated_node_semantic'),('heap_link_test','heap_link_semantic')):
    src=open(f'tests/integration/{t}.py').read().split('with tempfile')[0]
    sys.argv=['x','/tmp/w/n1',f'tests/fixtures/{fx}.nl']; g={}; exec(src,g)
    for n,text,st,d in g['cases']:
        open(f'/tmp/w/f/{n}.nl','w').write(text)
        r=subprocess.run(['/tmp/w/n1',f'/tmp/w/f/{n}.nl'],capture_output=True,text=True)
        if (r.returncode,)!=(st,) or d not in r.stderr:
            x=''
            if not r.returncode:
                open(f'/tmp/w/f/{n}.c','w').write(r.stdout)
                x=[subprocess.run(['/tmp/w/bin/gcc','-std=c17','-Wall','-Wextra','-Werror','-pedantic-errors','-fsanitize=address,undefined','-Wl,--wrap=malloc',f'/tmp/w/f/{n}.c','/tmp/w/f/wrap.c','-o',f'/tmp/w/f/{n}.x']).returncode]+[subprocess.run([f'/tmp/w/f/{n}.x'],env={'K':str(k)}).returncode for k in (0,1,2)]
            print(t,n,st,d,'->',r.returncode,re.findall(r'\[[A-Z0-9-]+\].*',r.stderr),x)
