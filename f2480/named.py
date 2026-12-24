"""Named operation sequences: accepted with one rule off, rejected with all rules on."""
import random
import f2480_model as m
cases = {
 'kill_call: a copy of x is used after a function released x': ('kill_call',
   [('add','p1','a'), ('copy','p0','p1'), ('call',[('p1','a')],[('rel','p1','a')]), ('use','p0','a')]),
 'same_set: a cross-set link lets a node be freed while a ref to it is live': ('same_set',
   [('add','p0','a'), ('add','p1','b'), ('set','p0',0,'p1','b'), ('get','o0','p0',0,'a'), ('unwrap','p2','o0'),
    ('loan','p2','a',[('set','p0',0,None,'a'), ('rel','p1','b')])]),
 'by_ident: after swapping two sets, a link crosses sets': ('by_ident',
   [('add','p0','b'), ('swap',), ('add','p1','b'), ('set','p0',0,'p1','b')]),
 'root_only: a field ptr is "different" from its own node': ('root_only',
   [('add','p0','a'), ('inner','p1','p0','a'), ('ne','p0','p1'), ('rel','p0','a'), ('use','p1','a')]),
 'dec_out: pop the head of a singly linked list': ('dec_out',
   [('add','p0','a'), ('add','p1','a'), ('set','p0',0,'p1','a'), ('rel','p0','a')]),
}
class NoFail(random.Random):
    def random(self): return .9
for name, (rule, prog) in cases.items():
    for off in (True, False):
        R = {k: not (off and k == rule) for k in m.RULES}
        try: m.check(m.Abs(), prog, R)
        except m.Reject: print(name, '|', 'off' if off else 'on ', '| rejected'); continue
        h = m.Heap(R, NoFail())
        if rule == 'same_set':          # look past the crossed link itself, to what it leads to
            h.audit = lambda: None; h.node = lambda p, pl: h.v[p][0]
        try: m.run(h, prog); out = 'runs without a violation'
        except m.Broken as e: out = 'BROKEN: %s' % e
        except m.Stop: out = 'stopped at a runtime test'
        print(name, '|', 'off' if off else 'on ', '| accepted |', out)
