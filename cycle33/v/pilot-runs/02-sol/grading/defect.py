# The c-1 defect: entries left "fresh" by a failed COMMIT, then SNAPSHOT_BATCH on a ledger that REOPEN failed to load.
# usage: defect.py BINARY  (serialized operations as in TASK.md)
import subprocess,sys
def ops(n): return [[6],[7,1,0,10,5],[8],[12,5,0,1],[14]]+[[7,i+2,20+2*i,21+2*i,7] for i in range(n)]+[[12,2,0,1],[8],[16],[9,1],[9,2],[3,0]]
for n in (1,40):
    o=ops(n); w=[len(o)]+[v for x in o for v in (x+[0]*6)[:6]]
    p=subprocess.run([sys.argv[1]],input=(' '.join(map(str,w))+'\n').encode(),capture_output=True)
    e=[l for l in p.stderr.decode(errors='replace').split('\n') if l and not l.startswith('PILOT')]
    print(n,'staged: exit',p.returncode,'| last rows',p.stdout.decode().split('\n')[-5:-1],'|',[l[:110] for l in e if 'ERROR' in l or 'candidate' in l or 'pointer' in l or 'chunk' in l or 'malloc' in l][:2])
