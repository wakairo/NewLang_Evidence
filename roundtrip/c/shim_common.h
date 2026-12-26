/* The owner that Pank holds, made from memory that C got from malloc. */
static pank_MaybeOwner give(void *p, size_t size)
{
	pank_MaybeOwner r = { .tag = p ? 2 : 1 };

	r.some.data = p;
	r.some.length = p ? size : 0;
	return r;
}

/* The struct that both sides name must have one layout. */
#define SAME(f, m) _Static_assert(offsetof(pank_Color, f) == offsetof(struct hexdump_clr, m) \
	&& sizeof(((pank_Color *)0)->f) == sizeof(((struct hexdump_clr *)0)->m), #m)
