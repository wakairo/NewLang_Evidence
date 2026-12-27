"""Fold what is always false once LiveTail does not exist. pe.py FILE..."""
import sys,re
import tree_sitter_c as tc
from tree_sitter import Language,Parser
P=Parser(Language(tc.language()))
FIELDS=set("""live_tail_target custody_recipient owner_producer custody_call custody_extraction custody_none_site custody_selected_variant
packet_fork packet_origin producer producer_call producer_entry producer_return producer_local packet_entry packet_post packet_retained_post packet_parent packet_match
custody_entry custody_post custody_call_id custody_policy_world custody_continuation_world custody_continuations custody_final_post custody_join custody_binding custody_floor
custody_origin custody_origin_match custody_packet custody_old_none custody_sink custody_recipient_body custody_pending custody_continuation custody_extracted custody_final_none
custody_recovered custody_saved custody_definition destroy_custody_world destroy_packet_world destroy_producer_world destroy_producer_local""".split())
CALLS=set("""nl_custody_signature nl_producer_signature nl_transport_entry custody_type nl_packet_inherited nl_packet_available_inherited nl_packet_receiving_after_join
nl_packet_arm_retained nl_packet_arm_closed nl_producer_valid nl_checked_producer_valid nl_checked_custody_valid""".split())
CALLS|=set(a for a in sys.argv[1:] if a.startswith('nl_'))
log=[]
def T(n):return n.text.decode()
def strip(n):
    while n.type=='parenthesized_expression':
        k=[c for c in n.named_children if c.type!='comment'];n=k[0]
    return n
def const(n):
    n=strip(n);t=T(n)
    if t in('0','false','NULL','0U'):return 0
    if t in('1','true'):return 1
    if n.type=='number_literal':
        try:return int(re.sub('[uUlL]','',t),0)
        except:pass
    return None
def isz(n):
    n=strip(n);return T(n) in('0','false','1','true')
def calls(n):
    r=[]
    if n.type=='call_expression':r.append(T(n.child_by_field_name('function')))
    for c in n.children:r+=calls(c)
    return r
def false_atom(n):
    if n.type=='field_expression' and T(n.child_by_field_name('field')) in FIELDS:
        return not T(n.child_by_field_name('argument')).endswith('family')
    if n.type in('field_expression','subscript_expression'):
        return false_atom(n.child_by_field_name('argument'))
    if n.type=='call_expression' and T(n.child_by_field_name('function')) in CALLS:return True
    return False
def lval(n):
    p=n.parent
    if p.type=='sizeof_expression' or p.parent.type=='sizeof_expression':return True
    if p.type=='assignment_expression' and p.child_by_field_name('left')==n:return True
    if p.type in('update_expression',):return True
    if p.type=='pointer_expression' and p.child_by_field_name('operator') and T(p.child_by_field_name('operator'))=='&':return True
    if p.type=='field_expression' or p.type=='subscript_expression':return p.child_by_field_name('argument')==n
    return False
def GONE(n):return '' if n.parent.type in('compound_statement','case_statement') else ';'
M='/*@*/'
def edits(src):
    root=P.parse(src).root_node;E=[]
    def put(n,t):E.append((n.start_byte,n.end_byte,t))
    def boolctx(n):
        p=n.parent
        while p.type=='parenthesized_expression':
            if p.parent.type in('if_statement','while_statement'):return True
            p=p.parent
        return p.type in('conditional_expression',) and False
    def wrap(n,parent_outer):
        # text of kept operand of a dropped && or ||
        return T(n)
    def go(n):
        ty=n.type
        if ty=='expression_statement':
            e=next((c for c in n.named_children if c.type!='comment'),None)
            if e is not None and e.type=='assignment_expression':
                l=e.child_by_field_name('left')
                if false_atom(l):
                    if calls(e.child_by_field_name('right')) : log.append('drop assign '+T(n)[:150])
                    put(n,GONE(n));return
        if false_atom(n):
            if not lval(n):put(n,'0')
            else:log.append('lval '+T(n.parent)[:120])
            return
        if ty=='if_statement':
            c=const(n.child_by_field_name('condition'))
            cs=n.child_by_field_name('condition')
            if c is not None and isz(cs):
                a=n.child_by_field_name('alternative');b=n.child_by_field_name('consequence')
                if c:keep=b
                else:keep=[x for x in a.named_children if x.type!='comment'][0] if a else None
                if keep is None:
                    if n.parent.type=='else_clause':put(n.parent,'')
                    else:put(n,GONE(n))
                    return
                t=T(keep)
                inelse=n.parent.type=='else_clause' or n.parent.type in('if_statement','for_statement','while_statement')
                if keep.type=='compound_statement' and not inelse:
                    if not any(x.type=='declaration' for x in keep.named_children):t=t[1:-1]
                put(n,t);return
        if ty=='unary_expression' and T(n.child_by_field_name('operator'))=='!':
            c=const(n.child_by_field_name('argument'))
            if c is not None:put(n,'0' if c else '1');return
        if ty=='conditional_expression':
            c=const(n.child_by_field_name('condition'))
            if c is not None:
                put(n,T(n.child_by_field_name('consequence' if c else 'alternative')));return
        if ty=='parenthesized_expression' and n.parent.type not in('if_statement','while_statement','switch_statement','do_statement'):
            k=strip(n)
            if M not in T(n) and not isz(k):
                for c in n.children:
                    if go(c)=='STOP':return 'STOP'
                return
            if const(k) is not None and isz(k):put(n,T(k));return
            if n.parent.type=='binary_expression' and k.type=='binary_expression':
                po=T(n.parent.child_by_field_name('operator'));ko=T(k.child_by_field_name('operator'))
                if po==ko and po in('&&','||') :put(n,T(k));return
            if n.parent.type=='binary_expression' and k.type in('field_expression','identifier','call_expression','unary_expression'):put(n,T(k));return
            if n.parent.type=='binary_expression' and T(n.parent.child_by_field_name('operator')) in('&&','||') and k.type=='binary_expression' and T(k.child_by_field_name('operator')) in('==','!=','<','>','<=','>='):put(n,T(k));return
            if n.parent.type in('return_statement','init_declarator') and k.type!='comma_expression':pass
        if ty=='binary_expression':
            o=T(n.child_by_field_name('operator'));l=n.child_by_field_name('left');r=n.child_by_field_name('right');a=const(l);b=const(r)
            if o in('&&','||'):
                stop=0 if o=='&&' else 1
                if a is not None:
                    put(n,str(stop) if bool(a)==bool(stop) else M+T(r));return
                if b is not None:
                    if bool(b)==bool(stop):
                        if calls(l):log.append(f'{o}{stop} drops '+T(l)[:200].replace('\n',' '))
                        put(n,str(stop))
                    else:put(n,M+T(l))
                    return
            if a is not None and b is not None:
                v={'==':a==b,'!=':a!=b,'<':a<b,'>':a>b,'<=':a<=b,'>=':a>=b}.get(o)
                if v is not None:put(n,str(int(v)));return
        if ty=='declaration':
            d=[c for c in n.named_children if c.type=='init_declarator']
            if len(d)==1 and re.match(r'const (bool|NLTypeId|NLValueId|NLSymbolId|NLCheckedNodeId|size_t|NLPlaceId)\b',T(n)) and const(d[0].child_by_field_name('value')) is not None and n.parent.type=='compound_statement' and d[0].child_by_field_name('declarator').type=='identifier' and T(strip(d[0].child_by_field_name('value'))) in('0','1'):
                name=T(d[0].child_by_field_name('declarator'));v=T(strip(d[0].child_by_field_name('value')))
                def rep(m):
                    if m.type=='identifier' and T(m)==name:put(m,v)
                    for c in m.children:rep(c)
                for s in n.parent.children:
                    if s.start_byte>n.end_byte:rep(s)
                put(n,'');return 'STOP'
        for c in n.children:
            if go(c)=='STOP':return 'STOP'
    go(root);return E
for f in sys.argv[1:]:
    if f.startswith('nl_'):continue
    src=open(f,'rb').read();n=0
    while True:
        E=edits(src)
        if not E:break
        E.sort();out=[];p=0
        for a,b,t in E:
            if a<p:continue
            out.append(src[p:a]);out.append(t.encode());p=b;n+=1
        src=b''.join(out)+src[p:]
        if n>100000:raise SystemExit('loop')
    open(f,'wb').write(src.replace(b'/*@*/',b''));print(f,n)
print('\n'.join(dict.fromkeys(log)))
