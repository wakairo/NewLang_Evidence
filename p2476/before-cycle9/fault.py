import re
def ed(p,*prs):
    s=open(p).read()
    for a,b in prs:
        assert s.count(a)==1,(p,s.count(a),a); s=s.replace(a,b)
    if 'nlf(' in s:
        s='#include <stdlib.h>\n#include <string.h>\nstatic int nlf(const char *k){const char *e=getenv("NLF");return e&&!strcmp(e,k);}\n'+s
    open(p,'w').write(s)
R='/home/user/m9s/src/'
ed(R+'semantic_check.c',
 ('''    if (!joined_link &&
        ((c->places[facts.place - 1].governing_domain != domain &&''','''    if (!joined_link &&
        ((!nlf("check-domain") && c->places[facts.place - 1].governing_domain != domain &&'''),
 ('''                   .lifetime_domain = domain,
                   .li''','''                   .lifetime_domain = domain + nlf("record-domain"),
                   .li''') if False else ('return add(check,\n               (NLCheckedNodeView){\n                   .kind = NL_CHECKED_REF_FROM_PTR,','if (nlf("record-domain")) ++domain;\n    if (nlf("record-scope")) { ++facts.scope; c->values[ref - 1].reference.scope = facts.scope; }\n    if (nlf("record-place")) ++facts.incarnation;\n    return add(check,\n               (NLCheckedNodeView){\n                   .kind = NL_CHECKED_REF_FROM_PTR,'),
 ('        if (domain != old.governing_domain) {','        if (!nlf("check-end-domain") && domain != old.governing_domain) {'),
)
ed(R+'raw_storage.c',('if (allocation.allocation_region != range.region) {','if (!nlf("check-region") && allocation.allocation_region != range.region) {'))
ed(R+'checked_c_node.c',
 ('                p.temp, out->temp, stable.temp, write ? 1u : 0u,\n                v->lifetime_place, v->lifetime_incarnation, rv.reference.scope,','                p.temp, out->temp, stable.temp, write ? 1u : 0u,\n                v->lifetime_place, v->lifetime_incarnation + nlf("hook-place"), rv.reference.scope + nlf("hook-scope"),'),
 ('"NL_HEAP_RELEASE(nl_v_%zu.handle,nl_v_%zu.bytes,nl_v_%zu."\n                   "length);','nlf("hook-region") ? "NL_HEAP_RELEASE(nl_v_%zu.handle,nl_v_%zu.bytes+1,nl_v_%zu."\n                   "length);\\nfree(nl_v_%zu.handle);\\nnl_v_%zu.handle=NULL;"\n                   "\\nnl_v_%zu.bytes=NULL;\\n(void)nl_v_%zu;\\n" : "NL_HEAP_RELEASE(nl_v_%zu.handle,nl_v_%zu.bytes,nl_v_%zu."\n                   "length);'),
)
ed(R+'checked_c_five.c',('v->lifetime_incarnation, v->reference_result.scope, type,','v->lifetime_incarnation + nlf("hook-place"), v->reference_result.scope + nlf("hook-scope"), type,'))
