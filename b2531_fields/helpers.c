#include "product.h"
size_t get_total(const counter *s) { return s->total; }
size_t get_room(const counter *s) { return s->room; }
uint32_t get_key(const counter *s) { return s->key; }
bool get_closed(const counter *s) { return s->closed; }
void set_total(counter *s, size_t v) { s->total = v; }
void set_room(counter *s, size_t v) { s->room = v; }
