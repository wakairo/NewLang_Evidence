import sys,collections
from sym import *
P=collections.Counter();K=collections.Counter();A=collections.Counter();X=collections.Counter();T=collections.Counter()
import re
LN={}
def kind(ch):
    n,l=ch[0]; n2,l2=ch[1] if len(ch)>1 else ('','')
    ln=int(re.sub(r'\D','',l.split(':')[-1]) or 0); ln2=int(re.sub(r'\D','',l2.split(':')[-1]) or 0)
    if n=='seal_nodes': return 'seal bytes' if ln==362 else 'seal nodes'
    if n=='copy_array' or n=='nl_sem_clone' or n=='copy_name':
        if n=='copy_name': return 'names'
        q=ln2 if n=='copy_array' else ln
        return {127:'types',173:'names',189:'values',195:'places',201:'domains',208:'scopes'}.get(q,'other tables')
    if n=='nl_copy_state_anchor': return {99:'places',100:'values'}.get(ln,'other tables')
    if n=='append_storage':
        return {'nl_sem_new_value':'values','nl_sem_new_place':'places'}.get(n2,'names' if 'bind' in n2 else 'other tables')
    if n=='nl_checked_add': return 'checked nodes'
    return 'other'
def asker(ch):
    names=[c[0] for c in ch]
    for i,n in enumerate(names):
        if n=='seal_nodes': return '7 seal'
        if n in('nl_if_field_prepare',): return '1 if: before (nl_if_field_prepare)'+(' 2nd copy (anchor)' if names[0]=='nl_copy_state_anchor' else '')
        if n in('nl_if_return_before','nl_if_return_after'): return '3 return before/after'+(' 2nd copy (anchor)' if names[0]=='nl_copy_state_anchor' else '')
        if n.startswith('nl_control_state'): return '4 exit state (control_state)'
        if n=='nl_loop_header_open' or n.startswith('nl_loop'): return '5 loop'
    if names[0] in('copy_array','nl_sem_clone','copy_name'):
        for n in names:
            if n in('source_if','match_sum','source_match','source_return'): return '2 arm world ('+n+')'
        j=next((n for n in names if n not in('copy_array','nl_sem_clone','copy_name')),'?'); return '2 other clone ('+j+')'
    if names[0]=='append_storage': return '6 growth of live worlds'
    return '8 other'
trunc=0
for r in R:
    if not r[0]: continue
    ch=chain(r); k=kind(ch); a=asker(ch); K[k]+=r[0]; A[a]+=r[0]; X[(a,k)]+=r[0]
    names={c[0] for c in ch}
    T['definition' if 'check_definition_path' in names else 'entry' if names&{'export_call_check','check_fragment'} else 'deep (cut)']+=r[0]
tot=sum(K.values()); print('total MB',tot>>20,'peak',peak>>20)
for t,C in(('content',K),('asked by',A),('phase',T)):
    print('--',t)
    for k,v in C.most_common(18): print(f'{v/2**20:8.0f} {100*v/tot:5.1f}% {k}')
