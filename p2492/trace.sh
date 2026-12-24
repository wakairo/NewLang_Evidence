# usage: trace.sh file.nl : first checked node that the C17 plan refuses
cd /home/user/NewLang_Compiler; cp src/c17_copy_call_internal.h /tmp/keep.h; python3 - <<'E'
p='src/c17_copy_call_internal.h';s=open(p).read()
i=s.index("static bool copy_call_expression(CopyCallPlan *plan, CopyCallFrame *frame,\n                                 NLCheckedNodeId id, size_t depth)\n{")
s=s[:i]+s[i:].replace("copy_call_expression(","copy_call_expression_(",1)
j=s.index("\n}\n",i)+3
s=s[:j]+"""static bool copy_call_expression(CopyCallPlan *plan, CopyCallFrame *frame,
                                 NLCheckedNodeId id, size_t depth)
{ bool r=copy_call_expression_(plan,frame,id,depth); const NLCheckedNodeView*n=nl_checked_node_view(frame->fragment,id);
 if(!r) { fprintf(stderr,"FALSE id %zu kind %d at %zu-%zu\\n",id,n?(int)n->kind:-1,n?n->span.start_byte:0,n?n->span.end_byte:0);} return r;}
"""+s[j:]
open(p,'w').write(s)
E
bash /tmp/dbg.sh; ../w/dbg/newlangc --emit-c17-to /tmp/zz.c $1 2>&1 | head -4; cp /tmp/keep.h src/c17_copy_call_internal.h
