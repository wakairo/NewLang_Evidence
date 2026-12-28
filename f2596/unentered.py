"""来ない腕の注意（UNENTERED-ARM）が、版によって消えないかを見る36組。python3 unentered.py 基準 候補…"""
import sys
import subprocess,tempfile; F=tempfile.mktemp(suffix='.nl')
H='''struct P { i: usize, j: usize }
fn g0(n: usize, m: usize) -> usize { if (n < m) { n } else { m } }
fn g1(a: ref<write,usize>, n: usize, m: usize) -> usize { store(a, n); if (n < m) { n } else { m } }
fn g2(a: ref<write,usize>, n: usize) -> usize { store(a, n); n }
fn g3(a: ref<write,usize>) -> usize { read(a) }
'''
S='fn t(a: ref<write,usize>, b: ref<write,usize>, n: usize) -> usize { let r = read(b); if (%s) { %s unit } else { unit }; usize(0) }'
for cond in ('usize(9) <= usize(1)','usize(0) < usize(0)','n < n','r < r'):
  for arm in ('let x = g0(usize(0), usize(0)); let y = usize(9) / x;','let x = g0(n, usize(2)); let y = usize(1) - x;','let x = g1(a, usize(0), usize(0)); let y = usize(9) / x;','let x = g1(a, n, usize(2)); let y = usize(1) - x;','let x = g2(a, usize(0)); let y = usize(9) / x;','let x = g3(a); let y = usize(9) / x;','let x = g1(a, usize(0), usize(0)); let y = usize(9) / n;','let y = usize(9) / usize(0);','let x = g2(a, usize(5)); let y = usize(2) - x;'):
    open(F,'w').write(H+S%(cond,arm)+'\nfn main() -> unit { unit }\n')
    o=[]
    for k in sys.argv[1:]:
        q=subprocess.run([k,'--check',F],capture_output=True,text=True); o.append(f"{q.returncode}{'注' if 'UNENTERED' in q.stderr else '-'}")
    print(cond,'|',arm,o, '<<<' if len(set(o))>1 else '')
