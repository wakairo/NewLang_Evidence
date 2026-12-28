"""effect_lines.py NEWLANGC [ARGUMENTS] FILE: like --check, and writes the summaries of --audit-summaries as T's EFFECT lines on stderr."""
import sys,json,subprocess
nc=sys.argv[1]; f=sys.argv[-1]
r=subprocess.run([nc,'--audit-summaries',f],capture_output=True,text=True)
sys.stderr.write(r.stderr)
for l in r.stdout.splitlines():
    if 'SUMMARY-WRONG' in l: sys.stderr.write(l+'\n')
    j=json.loads(l)
    if 'collected' not in j or j['unused']: continue
    for p in j['premises']:
        for k,a in p.items():
            if not k.startswith('live'): continue
            print('EFFECT',j['function'],a,'.','none',file=sys.stderr)
            for e in j['effects']:
                if e['parameter']==a: print('EFFECT',j['function'],a,e['place'],'exchange' if e['kind']=='Exchange' else 'write',file=sys.stderr)
sys.exit(r.returncode)
