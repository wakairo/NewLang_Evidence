"""Check time of a doubly linked chain of n nodes, all alive, each link written and followed once."""
import subprocess, sys, time
sys.path.insert(0, '/home/user/NewLang_Compiler/tests/p2429')
from links import nodes, store, READ, SOME, known
for n in (2, 4, 8, 12, 16, 24):
    b = ''.join(store(i, f'Some(p{i+1})') + store(i + 1, f'Some(p{i})', 'back') for i in range(n - 1))
    b += ''.join(known(READ.replace('p0', f'p{i}').replace('let l ', f'let l{i} ') + f'match l{i} {{ None => {{ assert(false); unit }}, ' + SOME, f'u16({i+2}00)') for i in range(n - 1))
    open('/tmp/sc.nl', 'w').write(nodes(n, b))
    t = time.time(); r = subprocess.run([sys.argv[1], '/tmp/sc.nl'], capture_output=True, text=True)
    print(n, r.returncode, round(time.time() - t, 3), r.stderr[:160].split('error')[-1].strip(), flush=True)
