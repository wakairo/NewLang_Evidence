exec(open('lib.py').read().split('for f in')[0].replace("'],f]","]").replace("else ['--check']),f]","else ['--check']),f,*(['--c-header',H] if lib else [])]"))
import glob; H=sys.argv[1]
for f in sys.argv[2:]:
    for l in(0,1): print(os.path.basename(f),'C' if l else 'check',run('nl_m',f,l),'|',run('nl_g',f,l),flush=True)
