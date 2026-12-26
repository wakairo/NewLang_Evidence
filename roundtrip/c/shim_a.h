SAME(f0, colorlist.next);
SAME(f1, colorlist.prev);
SAME(f2, fmt);
SAME(f3, offt);
SAME(f4, range);
SAME(f5, val);
SAME(f6, str);
SAME(f7, invert);
_Static_assert(sizeof(pank_Color) == sizeof(struct hexdump_clr), "size");

#ifdef NAMED
#define NODE pank_Node
#define MEM(n) (n).f0.data
#else
#define NODE nl_heap_array
#define MEM(n) (n).data
#endif

#ifndef NO_TEXT
static _Bool pank_c_has_text(const pank_Color *from)
{
	return ((const struct hexdump_clr *)from)->str != NULL;
}

static pank_MaybeOwner pank_c_text_dup(const pank_Color *from)
{
	const char *s = ((const struct hexdump_clr *)from)->str;

	return give(strdup(s), strlen(s) + 1);
}

#endif

static pank_MaybeOwner pank_c_node_new(void)
{
	return give(calloc(1, sizeof(struct hexdump_clr)), sizeof(struct hexdump_clr));
}

static void link_unit(pank_List *list, void *node, const pank_Color *from, size_t range, char *str)
{
	struct hexdump_clr *hc = node;

	memcpy(hc, from, sizeof(*hc));
	hc->str = str;
	hc->range = range;
	INIT_LIST_HEAD(&hc->colorlist);
	list_add_tail(&hc->colorlist, (struct list_head *)list);
}

static void pank_c_link(pank_List *list, NODE node, const pank_Color *from, size_t range)
{
	link_unit(list, MEM(node), from, range, ((const struct hexdump_clr *)from)->str);
}

#ifndef NO_TEXT
static void pank_c_link_text(pank_List *list, NODE node, const pank_Color *from,
			     size_t range, nl_heap_array text)
{
	link_unit(list, MEM(node), from, range, text.data);
}

#endif

static uint8_t split_color(struct hexdump_clr *u, uint32_t bcnt, struct list_head *list)
{
	return pank_split_color((pank_Color *)u, bcnt, (pank_List *)list);
}
