"""ladder_time.py COMPILER SET: seconds of --check for 2, 4, 6, 8 choices that stay alive, the best of 7."""
import subprocess,sys,time
c=sys.argv[1]
for s in('side','side-back','side-fn','chain','chain-fn'):
    o=[]
    for n in(2,4,6,8):
        b=9
        for _ in range(7): t=time.perf_counter(); subprocess.run([c,'--check',f'{sys.argv[2]}/ladder/ptr.{s}.{n}.nl'],capture_output=True); b=min(b,time.perf_counter()-t)
        o.append(b)
    print(s,[f'{x*1000:.1f} ms' for x in o],f'8/4 = {o[3]/o[1]:.1f}')
