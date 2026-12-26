#ifndef ONE_CALL
static pank_MaybeOwner pank_c_node_new(void)
{
	return give(calloc(1, sizeof(struct hexdump_clr)), sizeof(struct hexdump_clr));
}
#endif

static pank_MaybeOwner pank_c_text_dup(SPAN from)
{
	pank_MaybeOwner none = { .tag = 2 };

	return from.data ? give(strdup((const char *)from.data), from.length) : none;
}

static void link_unit(pank_List *list, struct hexdump_clr *hc, pank_Color from)
{
	hc->str = from.f0.data;
	hc->offt = from.f1;
	hc->range = from.f2;
	hc->val = from.f3;
	hc->fmt = (const char *)(uintptr_t)from.f4;
	hc->invert = from.f5;
	INIT_LIST_HEAD(&hc->colorlist);
	list_add_tail(&hc->colorlist, (struct list_head *)list);
}

#ifndef ONE_CALL
static void pank_c_link(pank_List *list, nl_heap_array node, pank_Color from)
{
	link_unit(list, node.data, from);
}
#else
/* Takes the text even when it fails. Pank cannot check that it is freed here. */
static _Bool pank_c_link(pank_List *list, pank_Color from)
{
	struct hexdump_clr *hc = calloc(1, sizeof(*hc));

	if (!hc) {
#ifndef FORGET
		free(from.f0.data);
#endif
		return 0;
	}
	link_unit(list, hc, from);
	return 1;
}
#endif

static uint8_t split_color(struct hexdump_clr *u, uint32_t bcnt, struct list_head *list)
{
	pank_Color view = {
		{ u->str, u->str ? strlen(u->str) + 1 : 0 },
		u->offt, u->range, u->val, (uintptr_t)u->fmt, u->invert
	};
	uint8_t r = pank_split_color(&view, bcnt, (pank_List *)list);

	u->offt = view.f1;
	u->range = view.f2;
	return r;
}
