import os
os.environ['OUT']='/tmp/s/loop'
src=open('/tmp/s/gen56.py').read().split('# 1: the node')[0]; exec(src)
def loop(b,n=2): return f'let n = usize({n});\nloop (i = usize(0)) {{ if (i < n) {{\n'+b+'continue(i + usize(1)); } else { break unit; } };\n'
one=lambda b: nodes(2,b)
w('p_link_in_body_not_followed',one(loop(link('p0',some('p1')))))
w('p_same_iteration',one(loop(link('p0',some('p1'))+get()+fol())))
w('n_arm_node_next_iteration',one(link('p0',some('p1'))+loop(get()+fol()+arm(2,link('p0',some('p2'))))))
w('n_arm_node_after_loop',one(link('p0',some('p1'))+loop(arm(2,link('p0',some('p2'))))+get()+fol()))
w('p_fresh_each_iteration',one(loop(arm(2,link('p0',some('p2'))+get()+fol()+link('p0',NONE)))))
w('p_unchanged_link_followed',one(link('p0',some('p1'))+loop(get()+fol())))
w('p_link_after_loop',one(loop(link('p0',some('p1')))+get()+fol()))
w('p_copy_after_loop',one(loop(link('p0',some('p1')))+get()+'let l2 = l;\n'))
