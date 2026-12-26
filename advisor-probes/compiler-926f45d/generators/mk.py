import re,sys
sys.path.insert(0,'/tmp/n'); from gen import F as G
O=['fill_tail','swap_ends','partition','memmove_back','pad_left','two_cursor_cmp','interleave','heap_sift','memchr2_lt']
S={n:re.sub(r'(\w+): span<',r'nonnull \1: span<',G[n]) for n in O}
sys.path.insert(0,'/tmp/w/t'); import importlib.util
sp=importlib.util.spec_from_file_location('of','/tmp/w/t/funcs.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
for n in('trim_both','uniq','ring_push','skipn','count_tail','merge','esc','unesc'): S[n]=m.F[n]
open('/tmp/w/t2/funcs.py','w').write('F='+repr(S))
