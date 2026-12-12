#ifndef R_TRIAL12_NODES_H
#define R_TRIAL12_NODES_H

#if defined(R_TRIAL12_WATCH_CONTINUATION)
#include <stdio.h>
static inline void r_observe_binding(unsigned scope, unsigned binding,
                                     unsigned kind, const void *value)
{
    if (scope == 5u && binding == 10u && kind == 4u)
        printf("CONT %u\n", (unsigned)*(const uint8_t *)value);
}
#define NL_NODE_BIND(scope, binding, kind, value) \
    r_observe_binding((scope), (binding), (kind), (value))
#else
#define NL_NODE_BIND(...) ((void)0)
#endif
#define NL_NODE_REPLACE(...) ((void)0)
#define NL_NODE_ARM(...) ((void)0)
#define NL_NODE_RELOAN(...) ((void)0)
#define NL_NODE_FINISH() ((void)0)

#endif
