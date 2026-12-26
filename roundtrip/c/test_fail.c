/* Make each allocation fail in turn. After a failure nothing may have changed, and
 * after everything is freed LeakSanitizer must find nothing. */
#define _GNU_SOURCE
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "hexdump.h"
static int left = -1;
static int now(void) { return left >= 0 && left-- == 0; }
static void *t_calloc(size_t n, size_t s) { return now() ? NULL : calloc(n, s); }
static char *t_strdup(const char *s) { return now() ? NULL : strdup(s); }
#include CORE
#define calloc t_calloc
#undef strdup
#define strdup t_strdup
#include "shim_common.h"
#include SHIM
#undef calloc
#undef strdup
int main(void)
{
	for (int text = 0; text < 2; text++)
		for (int k = -1; k < 3; k++) {
			struct list_head head, *p, *n;
			struct hexdump_clr u = { .fmt = "red", .offt = 3, .range = 4, .val = -1, .invert = 1 }, old;
			int count = 0;

			INIT_LIST_HEAD(&head);
			INIT_LIST_HEAD(&u.colorlist);
			u.str = text ? strdup("abcd") : NULL;
			old = u;
			left = k;
			uint8_t r = split_color(&u, 1, &head);
			left = -1;
			list_for_each_safe(p, n, &head) {
				struct hexdump_clr *c = list_entry(p, struct hexdump_clr, colorlist);
				assert(c->offt == 3 && c->range == 1 && c->val == -1 && c->invert == 1 && !strcmp(c->fmt, "red"));
				assert(!text == !c->str && (!text || !strcmp(c->str, "abcd")));
				free(c->str);
				free(c);
				count++;
			}
			assert(r == 0 ? count == 1 && u.offt == 4 && u.range == 3
				      : count == 0 && !memcmp(&u, &old, sizeof(u)));
			assert((r == 1) == (k >= 0 && k < 1 + text));
			free(u.str);
			printf("text %d fail %d: %d\n", text, k, r);
		}
	struct hexdump_clr u = { .offt = 3, .range = 1 };
	struct list_head head;
	INIT_LIST_HEAD(&head);
	assert(split_color(&u, 1, &head) == 2);
	puts("ok");
}
