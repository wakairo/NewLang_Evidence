#include "newlang/semantic.h"
#include "newlang/usize_addition.h"

#include <stdio.h>

#define LOG_ROUTE(name, label)                                                \
    NLCheckStatus __real_##name(const NLCheckedFragment *, char **, size_t *); \
    NLCheckStatus __wrap_##name(const NLCheckedFragment *entry, char **out,     \
                                size_t *length)                               \
    {                                                                         \
        const NLCheckStatus status = __real_##name(entry, out, length);        \
        fprintf(stderr, "route %s status=%d bytes=%zu\n", label, (int)status,   \
                status == NL_CHECK_OK ? *length : 0);                          \
        return status;                                                        \
    }

LOG_ROUTE(nl_division_usize_c17, "division")
LOG_ROUTE(nl_remainder_usize_c17, "remainder")
LOG_ROUTE(nl_quantity_usize_c17, "composition")
