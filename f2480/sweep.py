"""The one-pass sweep that the contract's `r K` needs: keep the next node across a releasing call."""
import f2480_model as m
R = {k: True for k in m.RULES}
sweep = [('add','p0','a'), ('add','p1','a'), ('add','p2','a'), ('set','p0',0,'p1','a'), ('set','p1',0,'p2','a'),
         ('get','o0','p1',0,'a'), ('unwrap','p3','o0'), ('ne','p3','p1'), ('ne','p0','p1')]
unlink_release = [('set','p0',0,None,'a'), ('set','p1',0,None,'a'), ('ne','p0','p1'), ('rel','p1','a')]
forms = {'release written in the loop body': sweep + unlink_release + [('use','p3','a')],
         'release through a function(root, x)': sweep + [('call', [('p0','a'),('p1','a')], unlink_release), ('use','p3','a')],
         'same, and p3 not compared with x': [s for s in sweep if s != ('ne','p3','p1')] + [('call', [('p0','a'),('p1','a')], unlink_release), ('use','p3','a')]}
for m.PRECISE in (False, True):
    for name, prog in forms.items():
        try: m.check(m.Abs(), prog, R); v = 'accepted'
        except m.Reject: v = 'rejected'
        print('precise' if m.PRECISE else 'plain  ', '|', name, '|', v)
