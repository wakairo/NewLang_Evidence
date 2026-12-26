/* What lib/mbsalign.c lends to mbs.nl. */
#include <ctype.h>
#include <string.h>
#include <wchar.h>
#include <wctype.h>

static inline void mbs_restart(mbstate_t *st)
{
	memset(st, 0, sizeof(*st));
}
