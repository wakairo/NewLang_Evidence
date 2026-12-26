/* A small C function written for this trial: pointers move, a struct is updated
 * through a pointer, and a loop holds another loop. */
#include <stddef.h>
#include <stdint.h>
struct words { uint32_t count; uint32_t longest; };
size_t squeeze(uint8_t *to, const uint8_t *p, struct words *w)
{
	uint8_t *out = to;

	while (*p) {
		const uint8_t *start;

		while (*p == ' ')
			p++;
		start = p;
		while (*p && *p != ' ')
			*out++ = *p++;
		if (p != start) {
			w->count++;
			if ((uint32_t)(p - start) > w->longest)
				w->longest = (uint32_t)(p - start);
			*out++ = ' ';
		}
	}
	*out = 0;
	return (size_t)(out - to);
}
