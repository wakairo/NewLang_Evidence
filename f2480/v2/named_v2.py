"""Sequences against the second version of the rules. m.PRECISE is on, as the second version has it."""
import random
import model_v2 as m
m.PRECISE = True
class NoFail(random.Random):
    def random(self): return .9
    def randrange(self, *a): return 1        # each loop runs once
def show(name, prog, rule=None, apart=False):
    m.SETS_APART = apart
    for off in ((True, False) if rule else (False,)):
        R = {k: not (off and k == rule) for k in m.RULES}
        tag = name + (' | as written' if off else ' | with the fix' if rule else ' | sets apart' if apart else ' | as written')
        try: m.check(m.Abs(), prog, R)
        except m.Reject: print(tag, '| rejected'); continue
        h = m.Heap(R, NoFail())
        try: m.run(h, prog); out = 'runs without a violation'
        except m.Broken as e: out = 'BROKEN: %s' % e
        except m.Stop: out = 'stopped at a runtime test'
        print(tag, '| accepted |', out)
show('6 stale false edge', [('add','p0','a'), ('add','p1','a'), ('set','p0',0,'p1','a'), ('ne','p0','p1'), ('relb','k0','p1','a'),
     ('get','o0','p0',0,'a'), ('unwrap','p2','o0'), ('set','p0',0,None,'a'), ('rel','p2','a'), ('iffalse','k0'), ('use','p1','a')], 'pend_kill')
show('7 ptr the loop never mentions, released inside', [('add','p0','a'), ('add','p1','a'), ('set','p1',0,'p0','a'),
     ('loop',[('get','o0','p1',0,'a'), ('unwrap','p2','o0'), ('ne','p1','p2'), ('set','p1',0,None,'a'), ('rel','p2','a')]), ('use','p0','a')], 'loop_env')
two = [('add','p0','a'), ('add','p1','b')]
for apart in (False, True):
    show('8 two sets, release written in place', two + [('rel','p0','a'), ('use','p1','b')], apart=apart)
    show('8 two sets, release in a function', two + [('call',[('p0','a')],[('rel','p0','a')]), ('use','p1','b')], apart=apart)
