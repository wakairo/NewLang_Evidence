#ifdef R_TRIAL12_WATCH_PREIF_COPY
#include <stdio.h>
static inline void r_preif_copy(unsigned scope, unsigned binding, unsigned kind,
                                const void *value)
{
    if (scope == 6u && kind == 4u) {
        if (binding == 31u)
            printf("PREIF-BOOL %u\n", (unsigned)*(const uint8_t *)value);
        if (binding == 32u)
            printf("PREIF-COPY %u\n", (unsigned)*(const uint8_t *)value);
    }
}
#define NL_NODE_BIND(scope, binding, kind, value) \
    r_preif_copy((scope), (binding), (kind), (value))
#define NL_NODE_REPLACE(...) ((void)0)
#define NL_NODE_ARM(...) ((void)0)
#define NL_NODE_RELOAN(...) ((void)0)
#define NL_NODE_FINISH() ((void)0)
#else
#include "r_nodes.h"
#endif
