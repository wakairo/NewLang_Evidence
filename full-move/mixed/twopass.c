/* The original with the shape that the Pank versions have: find the end of the
 * word first, then copy it. Shows how much of the time is the shape. */
#include <stddef.h>
#include <stdint.h>
struct words { uint32_t count; uint32_t longest; };
size_t squeeze(uint8_t *to, const uint8_t *p, struct words *w)
{
	uint8_t *out = to;

	while (*p) {
		const uint8_t *start, *end;

		while (*p == ' ')
			p++;
		start = p;
		while (*p && *p != ' ')
			p++;
		end = p;
		if (end != start) {
			for (p = start; p < end; p++)
				*out++ = *p;
			w->count++;
			if ((uint32_t)(end - start) > w->longest)
				w->longest = (uint32_t)(end - start);
			*out++ = ' ';
		}
	}
	*out = 0;
	return (size_t)(out - to);
}
