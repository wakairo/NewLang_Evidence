/* N6: remque の本文から e->next->prev の更新だけを落とした保守ミス。実行しない。musl (MIT) からの変更版。 */
#include <stddef.h>
struct node { struct node *next, *prev; };
static void insque(void *element, void *pred)
{
	struct node *e = element;
	struct node *p = pred;

	if (!p) {
		e->next = e->prev = 0;
		return;
	}
	e->next = p->next;
	e->prev = p;
	p->next = e;
	if (e->next)
		e->next->prev = e;
}
static void remque(void *element)
{
	struct node *e = element;

	if (e->prev)
		e->prev->next = e->next;
}
typedef struct item { struct item *next, *prev; unsigned char payload; } Item;
#define NODE Item
#define INSERT insque
#define REMOVE remque
#include "t2_life.h"
