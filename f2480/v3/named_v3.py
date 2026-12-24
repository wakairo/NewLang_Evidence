"""The library-repeated body: y is read, then a node found through a link (y itself) is released."""
import random, model_v3 as m
m.PRECISE = m.SETS_APART = True
class NoFail(random.Random):
    def random(self): return .9
def prog():
    return [('add','p0','a'), ('add','p1','a'), ('set','p0',0,'p1','a'), ('ne','p0','p1'),
            ('each', [('use','p1','a'), ('if', [('get','o0','p0',0,'a'), ('unwrap','p2','o0'), ('ne','p0','p2'),
             ('set','p0',0,None,'a'), ('rel','p2','a')], [])])]
for off in (True, False):
    R = {k: not (off and k == 'each_head') for k in m.RULES}
    m.TRACE.clear(); p = prog()
    try: m.check(m.Abs(), p, R)
    except m.Reject: print('each checked', 'once' if off else 'like a loop', '| rejected'); continue
    out = set()
    for sd in range(40):
        h = m.Heap(R, random.Random(sd))
        try: m.TRACE.clear(); m.run(h, p)
        except m.Broken as e: out.add(str(e))
        except m.Stop: pass
    print('each checked', 'once' if off else 'like a loop', '| accepted |', out)
