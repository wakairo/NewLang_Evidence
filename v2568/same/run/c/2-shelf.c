#include "run.h"
#include <stdbool.h>
#include <stdlib.h>

enum { SIZE = 4, HEAD = 1 + SIZE, COUNT = 4 };
#define BAD SIZE_MAX

/* What command number k (from 0) makes: a tag of `size` bytes at in[at], added `times` times.
   `times` is 0 when the command put no new tag on the shelf, or when the tag was taken away.
   `slot` is where its chain starts, `next` the next tag in the chain, counted from 1; 0 is the end. */
struct item { size_t at, size, times, slot, next; };
/* A tag on the shelf and the one that links to it, both counted from 1. 0: none; for `before`: the head. */
struct found { size_t it, before; };

/*@
  // out[to ..] at L is what in[from ..] was at K.
  predicate copied{K, L}(uint8_t *out, integer to, uint8_t *in, integer from, integer size) =
    \forall integer x; to <= x < to + size ==> \at(out[x], L) == \at(in[x - to + from], K);
  predicate stays{K, L}(uint8_t *out, integer to) =
    \forall integer x; 0 <= x < to ==> \at(out[x], L) == \at(out[x], K);
  lemma stays_on{J, K, L}: \forall uint8_t *p, integer n;
    stays{J, K}(p, n) && stays{K, L}(p, n) ==> stays{J, L}(p, n);
  lemma copied_from{J, K, L}: \forall uint8_t *out, *in, integer to, from, size, n;
    copied{K, L}(out, to, in, from, size) && stays{J, K}(in, n) && 0 <= from && from + size <= n ==>
      copied{J, L}(out, to, in, from, size);
*/

/* out[to ..] = in[from ..] */
/*@ requires \valid(out + (to .. to + size - 1)) && \valid_read(in + (from .. from + size - 1));
    requires \separated(out + (to .. to + size - 1), in + (from .. from + size - 1));
    requires to + size <= 0x7FFFFFFFFFFFFFFF && from + size <= 0x7FFFFFFFFFFFFFFF;
    assigns out[to .. to + size - 1];
    ensures copied{Pre, Post}(out, to, in, from, size); */
static void copy(uint8_t *out, size_t to, const uint8_t *in, size_t from, size_t size) {
    /*@ loop invariant 0 <= i <= size;
        loop invariant copied{Pre, Here}(out, to, in, from, i);
        loop invariant \forall integer y; from <= y < from + size ==> in[y] == \at(in[y], Pre);
        loop assigns i, out[to .. to + size - 1];
        loop variant size - i; */
    for (size_t i = 0; i < size; i++) {
        out[to + i] = in[from + i];
        //@ assert out[to + i] == \at(in[\at(from + i, Here)], Pre);
        //@ assert \forall integer x; to <= x < to + i ==> out[x] == \at(in[\at(x - to + from, Here)], Pre);
    }
}

/* ---- The chains. ---- */
/* For the proof only: when each tag came to the front of its chain. The links go to smaller ranks. */
//@ ghost int rank[100001];
//@ ghost int clock;
/*@
  // The links go to smaller ranks, stay in their slot, reach only tags on the shelf, and jump over none.
  predicate on{L}(struct item *items, integer h, integer j) = items[j].times > 0 && items[j].slot == h;
  predicate ranks{L}(struct item *items, integer k) = k <= 100000 &&
    (\forall integer j; 0 <= j < k && items[j].times > 0 ==> 0 <= rank[j] < clock) &&
    (\forall integer i, j; 0 <= i < k && 0 <= j < k && i != j && items[i].times > 0 && items[j].times > 0 ==>
      rank[i] != rank[j]);
  predicate heads_ok{L}(struct item *items, size_t *heads, integer slots, integer k) =
    \forall integer h; 0 <= h < slots ==> 0 <= heads[h] <= k && (heads[h] > 0 ==> on(items, h, heads[h] - 1));
  predicate heads_all{L}(struct item *items, size_t *heads, integer slots, integer k) =
    \forall integer j; 0 <= j < k && items[j].times > 0 ==>
      0 <= items[j].slot < slots && 0 < heads[items[j].slot] && rank[j] <= rank[heads[items[j].slot] - 1];
  predicate nexts_ok{L}(struct item *items, integer k) =
    \forall integer i; 0 <= i < k && items[i].times > 0 ==> 0 <= items[i].next <= k &&
      (items[i].next > 0 ==> on(items, items[i].slot, items[i].next - 1) && rank[items[i].next - 1] < rank[i]);
  predicate nexts_all{L}(struct item *items, integer k) =
    \forall integer i, j; 0 <= j < k && 0 <= i < k && items[i].times > 0 && items[j].times > 0 &&
      items[j].slot == items[i].slot && rank[j] < rank[i] ==> 0 < items[i].next && rank[j] <= rank[items[i].next - 1];
  predicate chains{L}(struct item *items, size_t *heads, integer slots, integer k) =
    heads_ok(items, heads, slots, k) && heads_all(items, heads, slots, k) &&
    nexts_ok(items, k) && nexts_all(items, k) && ranks(items, k);
  predicate room_for{L}(struct item *items, size_t *heads, integer slots) =
    \valid(items + (0 .. slots - 1)) && \valid(heads + (0 .. slots - 1)) &&
    \separated(items + (0 .. slots - 1), heads + (0 .. slots - 1));
*/

/*@
  // All that the output reads of item j, but not its times, is as it was.
  predicate kept{K, L}(struct item *items, integer j) =
    \at(items[j].at, L) == \at(items[j].at, K) && \at(items[j].size, L) == \at(items[j].size, K) &&
    \at(items[j].slot, L) == \at(items[j].slot, K);
*/

/*@
  // Between two moments, nothing that a chain is made of changed.
  predicate still{K, L}(struct item *items, size_t *heads, integer slots, integer k) =
    (\forall integer j; 0 <= j < k ==> (\at(items[j].times, L) > 0 <==> \at(items[j].times, K) > 0) &&
      \at(items[j].slot, L) == \at(items[j].slot, K) && \at(items[j].next, L) == \at(items[j].next, K) &&
      \at(rank[j], L) == \at(rank[j], K)) &&
    (\forall integer j; 0 <= j < slots ==> \at(heads[j], L) == \at(heads[j], K)) && \at(clock, L) == \at(clock, K);
  lemma still_heads_ok{K, L}: \forall struct item *items, size_t *heads, integer slots, k;
    chains{K}(items, heads, slots, k) && still{K, L}(items, heads, slots, k) ==> heads_ok{L}(items, heads, slots, k);
  lemma still_heads_all{K, L}: \forall struct item *items, size_t *heads, integer slots, k;
    chains{K}(items, heads, slots, k) && still{K, L}(items, heads, slots, k) ==> heads_all{L}(items, heads, slots, k);
  lemma still_nexts_ok{K, L}: \forall struct item *items, size_t *heads, integer slots, k;
    chains{K}(items, heads, slots, k) && still{K, L}(items, heads, slots, k) ==> nexts_ok{L}(items, k);
  lemma still_nexts_all{K, L}: \forall struct item *items, size_t *heads, integer slots, k;
    chains{K}(items, heads, slots, k) && still{K, L}(items, heads, slots, k) ==> nexts_all{L}(items, k);
  lemma still_ranks{K, L}: \forall struct item *items, size_t *heads, integer slots, k;
    chains{K}(items, heads, slots, k) && still{K, L}(items, heads, slots, k) ==> ranks{L}(items, k);
  // Item k is new at the front of chain h.
  predicate linked_in{K, L}(struct item *items, size_t *heads, integer slots, integer k, integer h) =
    0 <= k < 100000 && 0 <= h < slots && 0 <= \at(clock, K) &&
    (\forall integer j; 0 <= j < k ==> \at(items[j].times, L) == \at(items[j].times, K) &&
      \at(items[j].slot, L) == \at(items[j].slot, K) && \at(items[j].next, L) == \at(items[j].next, K) &&
      \at(rank[j], L) == \at(rank[j], K)) &&
    (\forall integer j; 0 <= j < slots ==> \at(heads[j], L) == (j == h ? k + 1 : \at(heads[j], K))) &&
    \at(items[k].times, L) == 1 && \at(items[k].slot, L) == h && \at(items[k].next, L) == \at(heads[h], K) &&
    \at(rank[k], L) == \at(clock, K) && \at(clock, L) == \at(clock, K) + 1;
  lemma linked_heads_ok{K, L}: \forall struct item *items, size_t *heads, integer slots, k, h;
    chains{K}(items, heads, slots, k) && linked_in{K, L}(items, heads, slots, k, h) ==> heads_ok{L}(items, heads, slots, k + 1);
  lemma linked_heads_all{K, L}: \forall struct item *items, size_t *heads, integer slots, k, h;
    chains{K}(items, heads, slots, k) && linked_in{K, L}(items, heads, slots, k, h) ==> heads_all{L}(items, heads, slots, k + 1);
  lemma linked_nexts_ok{K, L}: \forall struct item *items, size_t *heads, integer slots, k, h;
    chains{K}(items, heads, slots, k) && linked_in{K, L}(items, heads, slots, k, h) ==> nexts_ok{L}(items, k + 1);
  lemma linked_nexts_all{K, L}: \forall struct item *items, size_t *heads, integer slots, k, h;
    chains{K}(items, heads, slots, k) && linked_in{K, L}(items, heads, slots, k, h) ==> nexts_all{L}(items, k + 1);
  lemma linked_ranks{K, L}: \forall struct item *items, size_t *heads, integer slots, k, h;
    chains{K}(items, heads, slots, k) && linked_in{K, L}(items, heads, slots, k, h) ==> ranks{L}(items, k + 1);
*/

/* Counts one more `A` for the tag `it`. */
/*@ requires room_for(items, heads, slots) && 0 <= k <= slots;
    requires chains(items, heads, slots, k);
    requires 0 < it <= k && 0 < items[it - 1].times < SIZE_MAX;
    assigns items[it - 1].times;
    ensures \forall integer j; 0 <= j < k ==> kept{Pre, Post}(items, j) &&
      items[j].times == \old(items[j].times) + (j == it - 1 ? 1 : 0);
    ensures chains(items, heads, slots, k); */
static void more(struct item *items, size_t it) /*@ ghost (size_t *heads, size_t slots, size_t k) */ {
    items[it - 1].times++;
    /*@ assert \forall integer j; 0 <= j < k ==> kept{Pre, Here}(items, j) &&
          items[j].next == \at(items[j].next, Pre) &&
          items[j].times == \at(items[j].times, Pre) + (j == it - 1 ? 1 : 0); */
    //@ assert \forall integer j; 0 <= j < slots ==> heads[j] == \at(heads[j], Pre);
    //@ assert still{Pre, Here}(items, heads, slots, k);
    //@ assert heads_ok(items, heads, slots, k);
    //@ assert heads_all(items, heads, slots, k);
    //@ assert nexts_ok(items, k);
    //@ assert nexts_all(items, k);
    //@ assert ranks(items, k);
}

/* Puts the new item k in front of the chain of its slot. */
/*@ requires room_for(items, heads, slots) && 0 <= k < slots && items[k].slot < slots;
    requires k < 100000 && 0 <= clock < 1000000;
    requires chains(items, heads, slots, k);
    assigns items[k], heads[0 .. slots - 1], rank[k], clock;
    ensures clock == \old(clock) + 1;
    ensures \forall integer j; 0 <= j <= k ==> kept{Pre, Post}(items, j) &&
      items[j].times == (j == k ? 1 : \old(items[j].times));
    ensures heads_ok(items, heads, slots, k + 1);
    ensures heads_all(items, heads, slots, k + 1);
    ensures nexts_ok(items, k + 1);
    ensures nexts_all(items, k + 1);
    ensures ranks(items, k + 1); */
static void link(struct item *items, size_t *heads, size_t k) /*@ ghost (size_t slots) */ {
    size_t h = items[k].slot;
    items[k].times = 1;
    items[k].next = heads[h];
    heads[h] = k + 1;
    //@ ghost rank[k] = clock;
    //@ ghost clock++;
    /*@ assert \forall integer j; 0 <= j < k ==> items[j].times == \at(items[j].times, Pre) &&
          items[j].slot == \at(items[j].slot, Pre) && items[j].next == \at(items[j].next, Pre); */
    //@ assert items[k].times == 1 && items[k].slot == h && items[k].next == \at(heads[\at(h, Here)], Pre);
    //@ assert \forall integer j; 0 <= j < slots && j != h ==> heads[j] == \at(heads[j], Pre);
    //@ assert heads[h] == k + 1;
    //@ assert linked_in{Pre, Here}(items, heads, slots, k, h);
}

/* Takes the tag f.it out of the chain of slot h. `find` has moved it to the front. */
/*@ requires room_for(items, heads, slots) && 0 <= k <= slots && h < slots;
    requires chains(items, heads, slots, k);
    requires 0 < f.it <= k && on(items, h, f.it - 1);
    requires f.before == 0 && heads[h] == f.it;
    assigns items[0 .. k - 1], heads[h];
    ensures \forall integer j; 0 <= j < k ==> kept{Pre, Post}(items, j) &&
      items[j].times == (j == f.it - 1 ? 0 : \old(items[j].times));
    ensures heads_ok(items, heads, slots, k);
    ensures heads_all(items, heads, slots, k);
    ensures nexts_ok(items, k);
    ensures nexts_all(items, k);
    ensures ranks(items, k); */
static void unlink(struct item *items, size_t *heads, size_t h, struct found f) /*@ ghost (size_t slots, size_t k) */ {
    size_t next = items[f.it - 1].next;
    //@ assert next > 0 ==> on(items, h, next - 1) && next != f.it;
    /*@ assert \forall integer j; 0 <= j < k && on(items, h, j) && j != f.it - 1 ==>
          0 < next && rank[j] <= rank[next - 1]; */
    //@ assert \forall integer j; 0 <= j < slots && j != h ==> heads[j] != f.it;
    //@ assert \forall integer j; 0 <= j < k && items[j].times > 0 ==> items[j].next != f.it;
    items[f.it - 1].times = 0;
    if (f.before) {
        items[f.before - 1].next = next;
    } else {
        heads[h] = next;
        /*@ assert \forall integer j; 0 <= j < k ==> items[j].slot == \at(items[j].slot, Pre) &&
              items[j].next == \at(items[j].next, Pre) &&
              items[j].times == (j == f.it - 1 ? 0 : \at(items[j].times, Pre)); */
        //@ assert \forall integer j; 0 <= j < slots ==> heads[j] == (j == h ? next : \at(heads[j], Pre));
        //@ assert heads_ok(items, heads, slots, k);
        //@ assert heads_all(items, heads, slots, k);
        /*@ assert \forall integer j; 0 <= j < k && items[j].times > 0 && items[j].next > 0 ==> items[j].next != f.it &&
              \at(on(items, \at(items[j].slot, Here), \at(items[j].next, Here) - 1), Pre); */
        /*@ assert \forall integer j; 0 <= j < k && items[j].times > 0 && items[j].next > 0 ==>
              on(items, items[j].slot, items[j].next - 1); */
        //@ assert nexts_ok(items, k);
        //@ assert nexts_all(items, k);
        //@ assert ranks(items, k);
    }
}

/*@
  lemma more_heads_ok{L}: \forall struct item *items, size_t *heads, integer slots, k;
    0 <= k < 100000 && chains(items, heads, slots, k) && items[k].times == 0 ==> heads_ok{L}(items, heads, slots, k + 1);
  lemma more_heads_all{L}: \forall struct item *items, size_t *heads, integer slots, k;
    0 <= k < 100000 && chains(items, heads, slots, k) && items[k].times == 0 ==> heads_all{L}(items, heads, slots, k + 1);
  lemma more_nexts_ok{L}: \forall struct item *items, size_t *heads, integer slots, k;
    0 <= k < 100000 && chains(items, heads, slots, k) && items[k].times == 0 ==> nexts_ok{L}(items, k + 1);
  lemma more_nexts_all{L}: \forall struct item *items, size_t *heads, integer slots, k;
    0 <= k < 100000 && chains(items, heads, slots, k) && items[k].times == 0 ==> nexts_all{L}(items, k + 1);
  lemma more_ranks{L}: \forall struct item *items, size_t *heads, integer slots, k;
    0 <= k < 100000 && chains(items, heads, slots, k) && items[k].times == 0 ==> ranks{L}(items, k + 1);
*/

/* Item k, not on the shelf yet. */
/*@ requires room_for(items, heads, slots) && 0 <= k < slots && slot < slots && k < 100000;
    requires chains(items, heads, slots, k);
    assigns items[k];
    ensures items[k].at == at && items[k].size == size && items[k].slot == slot && items[k].times == 0;
    ensures \forall integer j; 0 <= j < k ==> kept{Pre, Post}(items, j) && items[j].times == \old(items[j].times);
    ensures chains(items, heads, slots, k);
    ensures chains(items, heads, slots, k + 1); */
static void fill(struct item *items, size_t k, size_t at, size_t size, size_t slot) /*@ ghost (size_t *heads, size_t slots) */ {
    struct item *new = &items[k];
    new->at = at;
    new->size = size;
    new->times = 0;
    new->slot = slot;
    new->next = 0;
    /*@ assert \forall integer j; 0 <= j < k ==> kept{Pre, Here}(items, j) &&
          items[j].times == \at(items[j].times, Pre) && items[j].next == \at(items[j].next, Pre); */
    //@ assert \forall integer j; 0 <= j < slots ==> heads[j] == \at(heads[j], Pre);
    //@ assert still{Pre, Here}(items, heads, slots, k);
    //@ assert heads_ok(items, heads, slots, k);
    //@ assert heads_all(items, heads, slots, k);
    //@ assert nexts_ok(items, k);
    //@ assert nexts_all(items, k);
    //@ assert ranks(items, k);
}

/*@
  // Tag a is taken from behind tag p and put in front of its chain h, which began with `first`.
  // (a, p: from 0; next, first: links, so from 1.)
  predicate before_move{K}(struct item *items, size_t *heads, integer slots, integer k, integer h, integer a, integer p, integer next, integer first) =
    chains(items, heads, slots, k) && 0 <= a < k && 0 <= p < k && a != p && 0 <= h < slots &&
    on(items, h, a) && on(items, h, p) && 0 < first <= k && heads[h] == first && first - 1 != a &&
    items[a].next == next && items[p].next == a + 1 && rank[a] < rank[p];
  predicate move{K, L}(struct item *items, size_t *heads, integer slots, integer k, integer h, integer a, integer p, integer next, integer first) =
    (\forall integer j; 0 <= j < k ==> \at(items[j].times, L) == \at(items[j].times, K) &&
      \at(items[j].slot, L) == \at(items[j].slot, K) &&
      \at(items[j].next, L) == (j == a ? first : j == p ? next : \at(items[j].next, K))) &&
    (\forall integer j; 0 <= j < slots ==> \at(heads[j], L) == (j == h ? a + 1 : \at(heads[j], K))) &&
    (\forall integer j; 0 <= j < k && j != a ==> \at(rank[j], L) == \at(rank[j], K)) &&
    \at(rank[a], L) == \at(clock, K) && \at(clock, L) == \at(clock, K) + 1 && 0 <= \at(clock, K);
  lemma one_link{K}: \forall struct item *items, size_t *heads, integer slots, k, h, a, p, next, first, j;
    before_move{K}(items, heads, slots, k, h, a, p, next, first) && 0 <= j < k && items[j].times > 0 && j != p ==> items[j].next != a + 1;
  lemma not_to_a{K, L}: \forall struct item *items, size_t *heads, integer slots, k, h, a, p, next, first, j;
    before_move{K}(items, heads, slots, k, h, a, p, next, first) && move{K, L}(items, heads, slots, k, h, a, p, next, first) && 0 <= j < k && \at(items[j].times, L) > 0 ==>
      \at(items[j].next, L) != a + 1;
  lemma move_heads_ok{K, L}: \forall struct item *items, size_t *heads, integer slots, k, h, a, p, next, first;
    before_move{K}(items, heads, slots, k, h, a, p, next, first) ==> move{K, L}(items, heads, slots, k, h, a, p, next, first) ==> heads_ok{L}(items, heads, slots, k);
  lemma move_ranks{K, L}: \forall struct item *items, size_t *heads, integer slots, k, h, a, p, next, first;
    before_move{K}(items, heads, slots, k, h, a, p, next, first) ==> move{K, L}(items, heads, slots, k, h, a, p, next, first) ==> ranks{L}(items, k);
  lemma move_heads_all{K, L}: \forall struct item *items, size_t *heads, integer slots, k, h, a, p, next, first;
    before_move{K}(items, heads, slots, k, h, a, p, next, first) ==> move{K, L}(items, heads, slots, k, h, a, p, next, first) ==> heads_all{L}(items, heads, slots, k);
  lemma move_nexts_ok{K, L}: \forall struct item *items, size_t *heads, integer slots, k, h, a, p, next, first;
    before_move{K}(items, heads, slots, k, h, a, p, next, first) ==> move{K, L}(items, heads, slots, k, h, a, p, next, first) ==> nexts_ok{L}(items, k);
  lemma move_nexts_all{K, L}: \forall struct item *items, size_t *heads, integer slots, k, h, a, p, next, first;
    before_move{K}(items, heads, slots, k, h, a, p, next, first) ==> move{K, L}(items, heads, slots, k, h, a, p, next, first) ==> nexts_all{L}(items, k);
*/

/* ---- What the commands mean. Everything here is about the bytes `in` only. ----
   pos k:      where command k starts           size k: the size of its text
   same a b:   commands a and b have the same text
   good k:     command k is whole and has a known kind;   ok k: commands 0 .. k-1 are good
   times m t:  how often the text of command t has been put, after the first m commands; 0: not on the shelf
   owner m t:  the command that put it at the place that it has then; -1: not on the shelf
   room m k:   the bytes of output for the tags of the commands 0 .. k-1, after m commands */
/*@
  logic integer four{L}(uint8_t *in, integer p) =
    in[p] * 16777216 + in[p + 1] * 65536 + in[p + 2] * 256 + in[p + 3];
  lemma four_range{L}: \forall uint8_t *in, integer p; 0 <= four(in, p) <= 4294967295;
  logic integer size_at{L}(uint8_t *in, integer p) = four(in, p + 1);
  logic integer pos{L}(uint8_t *in, integer k) =
    k <= 0 ? 0 : pos(in, k - 1) + 5 + size_at(in, pos(in, k - 1));
  logic integer size{L}(uint8_t *in, integer k) = size_at(in, pos(in, k));
  logic integer kind{L}(uint8_t *in, integer k) = in[pos(in, k)];

  predicate eq{L}(uint8_t *in, integer a, integer b, integer len) =
    \forall integer i; 0 <= i < len ==> in[a + i] == in[b + i];
  predicate same{L}(uint8_t *in, integer a, integer b) =
    size(in, a) == size(in, b) && eq(in, pos(in, a) + 5, pos(in, b) + 5, size(in, a));

  predicate good{L}(uint8_t *in, integer n, integer k) =
    pos(in, k) + 5 <= n && pos(in, k) + 5 + size(in, k) <= n &&
    (kind(in, k) == 'A' || kind(in, k) == 'D');
  predicate ok{L}(uint8_t *in, integer n, integer k) =
    \forall integer j; 0 <= j < k ==> good(in, n, j);

  logic integer times{L}(uint8_t *in, integer m, integer t) =
    m <= 0 ? 0 :
    same(in, m - 1, t) ? (kind(in, m - 1) == 'A' ? times(in, m - 1, t) + 1 : 0) :
    times(in, m - 1, t);
  logic integer owner{L}(uint8_t *in, integer m, integer t) =
    m <= 0 ? -1 :
    same(in, m - 1, t) ?
      (kind(in, m - 1) == 'A' ? (times(in, m - 1, t) == 0 ? m - 1 : owner(in, m - 1, t)) : -1) :
    owner(in, m - 1, t);

  logic integer room{L}(uint8_t *in, integer m, integer k) =
    k <= 0 ? 0 : room(in, m, k - 1) + (owner(in, m, k - 1) == k - 1 ? 8 + size(in, k - 1) : 0);

  // The tag of command j stands in the output, at its place: size, times, text.
  predicate written{P, L}(uint8_t *in, uint8_t *out, integer m, integer j, integer o) =
    four{L}(out, o) == size{P}(in, j) && four{L}(out, o + 4) == times{P}(in, m, j) &&
    copied{P, L}(out, o + 8, in, pos{P}(in, j) + 5, size{P}(in, j));
  predicate outputs{P, L}(uint8_t *in, uint8_t *out, integer m, integer k) =
    \forall integer j; 0 <= j < k && owner{P}(in, m, j) == j ==>
      written{P, L}(in, out, m, j, room{P}(in, m, j));
  predicate output{P, L}(uint8_t *in, uint8_t *out, integer m) = outputs{P, L}(in, out, m, m);
  // The tags of the commands 0 .. k-1 have their place in out[0 .. to-1], and what stands there stays.
  predicate places{P}(uint8_t *in, integer m, integer k, integer to) =
    \forall integer j; 0 <= j < k && owner{P}(in, m, j) == j ==>
      0 <= room{P}(in, m, j) && room{P}(in, m, j) + 8 + size{P}(in, j) <= to && 0 <= size{P}(in, j);
  lemma outputs_stay{P, K, L}: \forall uint8_t *in, uint8_t *out, integer m, k, to;
    places{P}(in, m, k, to) && outputs{P, K}(in, out, m, k) && stays{K, L}(out, to) ==> outputs{P, L}(in, out, m, k);
*/

/* The same text. */
/*@
  lemma eq_last{L}: \forall uint8_t *in, integer a, b, len; 0 <= len && eq(in, a, b, len + 1) ==>
    in[a + len] == in[b + len];
  lemma same_refl{L}: \forall uint8_t *in, integer a; same(in, a, a);
  lemma same_sym{L}: \forall uint8_t *in, integer a, b; same(in, a, b) ==> same(in, b, a);
  lemma same_trans{L}: \forall uint8_t *in, integer a, b, c; same(in, a, b) && same(in, b, c) ==> same(in, a, c);
*/

/* ---- What the table holds after k commands. ---- */
/*@
  logic integer hash{L}(uint8_t *in, integer a, integer len) =
    len <= 0 ? 5381 : (hash(in, a, len - 1) * 33 + in[a + len - 1]) % 4294967291;
  logic integer slot{L}(uint8_t *in, integer slots, integer k) =
    hash(in, pos(in, k) + 5, size(in, k)) % slots;

  predicate facts{L}(uint8_t *in, struct item *items, integer slots, integer k) =
    \forall integer j; 0 <= j < k ==>
      items[j].at == pos(in, j) + 5 && items[j].size == size(in, j) && size(in, j) <= 4294967295 &&
      items[j].slot == slot(in, slots, j) && items[j].slot < slots;
  predicate same_slot{L}(uint8_t *in, integer slots) =
    \forall integer a, b; same(in, a, b) ==> slot(in, slots, a) == slot(in, slots, b);
*/

/*@ ghost
  /@ requires 0 < slots;
     assigns \nothing;
     ensures same_slot(in, slots); @/
  void hash_lemma(const uint8_t *in, size_t slots) {
    size_t i = 0;
    /@ loop invariant 0 <= i <= 4294967295;
       loop invariant \forall integer a, b, l; l <= i && eq(in, a, b, l) ==> hash(in, a, l) == hash(in, b, l);
       loop assigns i;
       loop variant 4294967295 - i; @/
    while (i < 4294967295) {
      /@ assert \forall integer a, b; eq(in, a, b, i + 1) ==> eq(in, a, b, i); @/
      /@ assert \forall integer a, b; eq(in, a, b, i + 1) ==> in[a + i] == in[b + i]; @/
      /@ assert \forall integer a, b; eq(in, a, b, i + 1) ==> hash(in, a, i) == hash(in, b, i); @/
      /@ assert \forall integer a; hash(in, a, i + 1) == (hash(in, a, i) * 33 + in[a + i]) % 4294967291; @/
      /@ assert \forall integer a, b; eq(in, a, b, i + 1) ==> hash(in, a, i + 1) == hash(in, b, i + 1); @/
      i++;
    }
  }
*/

/*@ requires i <= 0x7FFFFFFFFFFFFFF0 && \valid_read(in + (i .. i + 3));
    assigns \nothing;
    ensures \result == four(in, i);
    ensures \result <= 4294967295; */
static size_t get(const uint8_t *in, size_t i) {
    return (size_t)in[i] * 16777216 + (size_t)in[i + 1] * 65536 + (size_t)in[i + 2] * 256 + in[i + 3];
}

/*@ requires to <= 0x7FFFFFFFFFFFFFF0 && \valid(out + (to .. to + 7));
    requires size <= 0xFFFFFFFF && times <= 0xFFFFFFFF;
    assigns out[to .. to + 7];
    ensures four(out, to) == size;
    ensures four(out, to + 4) == times; */
static void put(uint8_t *out, size_t to, size_t size, size_t times) {
    out[to] = (uint8_t)(size / 16777216);
    out[to + 1] = (uint8_t)(size / 65536 % 256);
    out[to + 2] = (uint8_t)(size / 256 % 256);
    out[to + 3] = (uint8_t)(size % 256);
    out[to + 4] = (uint8_t)(times / 16777216);
    out[to + 5] = (uint8_t)(times / 65536 % 256);
    out[to + 6] = (uint8_t)(times / 256 % 256);
    out[to + 7] = (uint8_t)(times % 256);
}

/*@ requires 0 < slots;
    requires at + size <= 0x7FFFFFFFFFFFFFFF && \valid_read(in + (at .. at + size - 1));
    assigns \nothing;
    ensures \result == hash(in, at, size) % slots;
    ensures \result < slots; */
static size_t slot_of(const uint8_t *in, size_t at, size_t size, size_t slots) {
    size_t h = 5381;
    /*@ loop invariant 0 <= i <= size;
        loop invariant h == hash(in, at, i) && h < 4294967291;
        loop assigns i, h;
        loop variant size - i; */
    for (size_t i = 0; i < size; i++) h = (h * 33 + in[at + i]) % 4294967291;
    return h % slots;
}

/*@ requires \valid_read(in + (a .. a + size - 1)) && \valid_read(in + (b .. b + size - 1));
    requires a + size <= 0x7FFFFFFFFFFFFFFF && b + size <= 0x7FFFFFFFFFFFFFFF;
    assigns \nothing;
    ensures \result <==> eq(in, a, b, size); */
static bool equal(const uint8_t *in, size_t a, size_t b, size_t size) {
    /*@ loop invariant 0 <= i <= size;
        loop invariant eq(in, a, b, i);
        loop assigns i;
        loop variant size - i; */
    for (size_t i = 0; i < size; i++)
        if (in[a + i] != in[b + i]) return false;
    return true;
}

/*@ predicate table{L}(uint8_t *in, integer n, struct item *items, size_t *heads, integer slots, integer k) =
      0 <= k < slots && n <= 0x4000000000000000 && \valid_read(in + (0 .. n - 1)) &&
      room_for(items, heads, slots) && ok(in, n, k) && facts(in, items, slots, k) &&
      chains(items, heads, slots, k);
    predicate here{L}(uint8_t *in, integer n, integer k, integer at, integer size) =
      good(in, n, k) && at == pos(in, k) + 5 && size == size(in, k); */

/* The tag on the shelf with the text of command k, which is in[at .. at + size - 1], in slot h.
   Moves it to the front of its chain, so `before` is 0 when there is one. */
/*@ requires table(in, n, items, heads, slots, k) && here(in, n, k, at, size);
    requires h == slot(in, slots, k) && h < slots && same_slot(in, slots);
    requires k < 100000 && 0 <= clock < 1000000;
    assigns items[0 .. slots - 1], heads[0 .. slots - 1], rank[0 .. 100000], clock;
    ensures \forall integer j; 0 <= j < k ==> kept{Pre, Post}(items, j) && items[j].times == \old(items[j].times);
    ensures heads_ok(items, heads, slots, k);
    ensures heads_all(items, heads, slots, k);
    ensures nexts_ok(items, k);
    ensures nexts_all(items, k);
    ensures ranks(items, k);
    ensures \old(clock) <= clock <= \old(clock) + 1;
    ensures \result.it <= k && (\result.it > 0 ==> \result.before == 0);
    ensures \result.it == 0 ==>
      \forall integer j; 0 <= j < k && items[j].times > 0 ==> !same(in, j, k);
    ensures \result.it > 0 ==> on(items, h, \result.it - 1) && same(in, \result.it - 1, k);
    ensures \result.it > 0 ==> heads[h] == \result.it; */
static struct found find(const uint8_t *in, struct item *items, size_t *heads, size_t h,
                         size_t at, size_t size) /*@ ghost (size_t n, size_t slots, size_t k) */ {
    struct found f = {heads[h], 0};
    /*@ loop invariant 0 <= f.it <= k && 0 <= f.before <= k;
        loop invariant f.it > 0 ==> on(items, h, f.it - 1);
        loop invariant f.before == 0 ==> heads[h] == f.it;
        loop invariant f.before > 0 ==> items[f.before - 1].next == f.it && on(items, h, f.before - 1);
        loop invariant \forall integer j; 0 <= j < k && on(items, h, j) &&
          (f.it == 0 || rank[j] > rank[f.it - 1]) ==> !same(in, j, k);
        loop assigns f;
        loop variant f.it == 0 ? 0 : rank[f.it - 1] + 1; */
    while (f.it) {
        const struct item *it = &items[f.it - 1];
        //@ assert good(in, n, f.it - 1);
        //@ assert it->at + it->size <= n;
        if (it->size == size && equal(in, it->at, at, size)) break;
        //@ assert !same(in, f.it - 1, k);
        /*@ assert \forall integer j; 0 <= j < k && on(items, h, j) && rank[j] >= rank[f.it - 1] ==> !same(in, j, k); */
        f.before = f.it;
        f.it = it->next;
    }
    //@ assert f.it > 0 ==> same(in, f.it - 1, k);
    if (f.it && f.before) {
        size_t next = items[f.it - 1].next, first = heads[h];
        //@ assert first > 0 && first != f.it && on(items, h, first - 1);
        //@ assert before_move(items, heads, slots, k, h, f.it - 1, f.before - 1, next, first);
        //@ ghost moving: ;
        items[f.before - 1].next = next;
        items[f.it - 1].next = first;
        heads[h] = f.it;
        //@ ghost rank[f.it - 1] = clock;
        //@ ghost clock++;
        /*@ assert \forall integer j; 0 <= j < k ==> kept{Pre, Here}(items, j) &&
              items[j].times == \at(items[j].times, Pre) &&
              items[j].next == (j == f.it - 1 ? first : j == f.before - 1 ? next : \at(items[j].next, Pre)); */
        //@ assert \forall integer j; 0 <= j < slots ==> heads[j] == (j == h ? f.it : \at(heads[j], Pre));
        //@ assert \forall integer j; 0 <= j < k && j != f.it - 1 ==> rank[j] == \at(rank[j], Pre);
        //@ assert before_move{moving}(items, heads, slots, k, h, f.it - 1, f.before - 1, next, first);
        //@ assert move{moving, Here}(items, heads, slots, k, h, f.it - 1, f.before - 1, next, first);
        //@ assert heads_ok(items, heads, slots, k);
        //@ assert ranks(items, k);
        //@ assert heads_all(items, heads, slots, k);
        //@ assert nexts_ok(items, k);
        //@ assert nexts_all(items, k);
        f.before = 0;
    }
    return f;
}

/* ---- One more command. ---- */
/*@
  lemma other{L}: \forall uint8_t *in, integer k, t; 0 <= k && !same(in, k, t) ==>
    times(in, k + 1, t) == times(in, k, t) && owner(in, k + 1, t) == owner(in, k, t);
  lemma put_new{L}: \forall uint8_t *in, integer k, t; 0 <= k && same(in, k, t) && kind(in, k) == 'A' &&
    times(in, k, t) == 0 ==> times(in, k + 1, t) == 1 && owner(in, k + 1, t) == k;
  lemma put_again{L}: \forall uint8_t *in, integer k, t; 0 <= k && same(in, k, t) && kind(in, k) == 'A' &&
    times(in, k, t) != 0 ==> times(in, k + 1, t) == times(in, k, t) + 1 && owner(in, k + 1, t) == owner(in, k, t);
  lemma taken{L}: \forall uint8_t *in, integer k, t; 0 <= k && same(in, k, t) && kind(in, k) == 'D' ==>
    times(in, k + 1, t) == 0 && owner(in, k + 1, t) == -1;

  // The times that belong at place t: 0 when the tag there is gone.
  logic integer count{L}(uint8_t *in, integer m, integer t) =
    owner(in, m, t) == t ? times(in, m, t) : 0;

  // What the item of each command holds.
  predicate counts{L}(uint8_t *in, struct item *items, integer k) =
    \forall integer j; 0 <= j < k ==> items[j].times == count(in, k, j);

  // As `counts` after m commands, but nothing about item i.
  predicate counts_but{L}(uint8_t *in, struct item *items, integer k, integer m, integer i) =
    \forall integer j; 0 <= j < k && j != i ==> items[j].times == count(in, m, j);
  lemma counts_all{L}: \forall uint8_t *in, struct item *items, integer k, i; 0 <= k &&
    counts_but(in, items, k, k + 1, i) && (0 <= i < k ==> items[i].times == count(in, k + 1, i)) &&
    items[k].times == count(in, k + 1, k) ==> counts(in, items, k + 1);

  // About all texts t: the same text has the same times and owner; the owner has the same text.
  predicate alike{L}(uint8_t *in, integer k) =
    \forall integer a, b; 0 <= a && 0 <= b && same(in, a, b) ==>
      times(in, k, a) == times(in, k, b) && owner(in, k, a) == owner(in, k, b);
  predicate owned_by{L}(uint8_t *in, integer k, integer t) =
    0 <= times(in, k, t) <= k &&
    (times(in, k, t) == 0 ==> owner(in, k, t) == -1) &&
    (times(in, k, t) > 0 ==> 0 <= owner(in, k, t) < k && same(in, owner(in, k, t), t));
  predicate owned{L}(uint8_t *in, integer k) =
    \forall integer t; 0 <= t ==> owned_by(in, k, t);

  lemma owned_put{L}: \forall uint8_t *in, integer k, t; 0 <= k && owned_by(in, k, t) &&
    kind(in, k) == 'A' ==> owned_by(in, k + 1, t);
  lemma owned_taken{L}: \forall uint8_t *in, integer k, t; 0 <= k && owned_by(in, k, t) &&
    kind(in, k) == 'D' ==> owned_by(in, k + 1, t);
  lemma alike_step{L}: \forall uint8_t *in, integer k; 0 <= k && alike(in, k) &&
    (kind(in, k) == 'A' || kind(in, k) == 'D') ==> alike(in, k + 1);
  lemma owned_step{L}: \forall uint8_t *in, integer k; 0 <= k && owned(in, k) &&
    (kind(in, k) == 'A' || kind(in, k) == 'D') ==> owned(in, k + 1);

  lemma count_other{L}: \forall uint8_t *in, integer k, j; 0 <= j < k && !same(in, k, j) ==>
    count(in, k + 1, j) == count(in, k, j);
  lemma count_gone{L}: \forall uint8_t *in, integer k, j; 0 <= j < k && owned(in, k) &&
    (kind(in, k) == 'A' || kind(in, k) == 'D') && count(in, k, j) == 0 ==> count(in, k + 1, j) == 0;
  lemma count_more{L}: \forall uint8_t *in, integer k, j; 0 <= j < k && same(in, k, j) &&
    kind(in, k) == 'A' && count(in, k, j) > 0 ==> count(in, k + 1, j) == count(in, k, j) + 1;
  lemma count_taken{L}: \forall uint8_t *in, integer k, j; 0 <= j && 0 <= k && same(in, k, j) &&
    kind(in, k) == 'D' ==> count(in, k + 1, j) == 0;
  lemma count_first{L}: \forall uint8_t *in, integer k; 0 <= k && kind(in, k) == 'A' &&
    times(in, k, k) == 0 ==> count(in, k + 1, k) == 1;
  lemma count_known{L}: \forall uint8_t *in, integer k; 0 <= k && kind(in, k) == 'A' && owned_by(in, k, k) &&
    times(in, k, k) > 0 ==> count(in, k + 1, k) == 0;
  // A text on the shelf is found at its owner.
  lemma owned_at{L}: \forall uint8_t *in, integer k, t; 0 <= t && owned(in, k) ==> owned_by(in, k, t);
  lemma alike_at{L}: \forall uint8_t *in, integer k, a, b; 0 <= a && 0 <= b && alike(in, k) && same(in, a, b) ==>
    count(in, k, a) == (owner(in, k, b) == a ? times(in, k, b) : 0);
  lemma found_at{L}: \forall uint8_t *in, integer k; 0 <= k && alike(in, k) && owned_by(in, k, k) &&
    times(in, k, k) > 0 ==> 0 <= owner(in, k, k) < k && same(in, owner(in, k, k), k) &&
      count(in, k, owner(in, k, k)) == times(in, k, k);

*/

/* Command k with the text in[at .. at + size - 1]: puts the tag, or takes it away. */
/*@ requires table(in, n, items, heads, slots, k) && here(in, n, k, at, size);
    requires counts(in, items, k) && alike(in, k) && owned(in, k) && same_slot(in, slots);
    requires k < 100000 && size <= 4294967295;
    requires put ? kind(in, k) == 'A' : kind(in, k) == 'D';
    requires 0 <= clock <= 2 * k;
    assigns items[0 .. slots - 1], heads[0 .. slots - 1], rank[0 .. 100000], clock;
    ensures 0 <= clock <= 2 * (k + 1);
    ensures facts(in, items, slots, k + 1);
    ensures counts(in, items, k + 1);
    ensures chains(items, heads, slots, k + 1); */
static void step(const uint8_t *in, struct item *items, size_t *heads, size_t slots, size_t k,
                 size_t at, size_t size, bool put) /*@ ghost (size_t n) */ {
    size_t h = slot_of(in, at, size, slots);
    struct found f = find(in, items, heads, h, at, size) /*@ ghost (n, slots, k) */;
    //@ assert facts(in, items, slots, k);
    //@ assert owned_by(in, k, k);
    /*@ assert f.it == 0 ==> times(in, k, k) == 0; */
    /*@ assert f.it > 0 ==> times(in, k, k) == items[f.it - 1].times == count(in, k, f.it - 1); */
    /*@ assert \forall integer j; 0 <= j < k && items[j].times > 0 && j != f.it - 1 ==> !same(in, k, j); */
    //@ assert counts_but(in, items, k, k + 1, f.it - 1);
    //@ assert !put ==> count(in, k + 1, k) == 0;
    //@ assert put && f.it > 0 ==> count(in, k + 1, k) == 0;
    //@ assert put && f.it == 0 ==> count(in, k + 1, k) == 1;
    //@ assert put && f.it > 0 ==> count(in, k + 1, f.it - 1) == items[f.it - 1].times + 1;
    //@ assert !put && f.it > 0 ==> count(in, k + 1, f.it - 1) == 0;
    fill(items, k, at, size, h) /*@ ghost (heads, slots) */;
    //@ assert facts(in, items, slots, k);
    //@ assert items[k].at == pos(in, k) + 5 && items[k].size == size(in, k) && items[k].slot == slot(in, slots, k);
    //@ assert facts(in, items, slots, k + 1);
    //@ assert counts_but(in, items, k, k + 1, f.it - 1);
    if (!f.it) {
        if (put) link(items, heads, k) /*@ ghost (slots) */;
        //@ assert items[k].times == count(in, k + 1, k);
        //@ assert counts_but(in, items, k, k + 1, f.it - 1);
        //@ assert facts(in, items, slots, k + 1);
        //@ assert \forall integer j; 0 <= j < k ==> items[j].times == count(in, k + 1, j);
        //@ assert items[k].times == count(in, k + 1, k);
        //@ assert counts(in, items, k + 1);
    } else if (put) {
        more(items, f.it) /*@ ghost (heads, slots, k + 1) */;
        //@ assert items[f.it - 1].times == count(in, k + 1, f.it - 1);
        //@ assert items[k].times == count(in, k + 1, k);
        //@ assert counts_but(in, items, k, k + 1, f.it - 1);
        //@ assert facts(in, items, slots, k + 1);
        //@ assert \forall integer j; 0 <= j < k ==> items[j].times == count(in, k + 1, j);
        //@ assert items[k].times == count(in, k + 1, k);
        //@ assert counts(in, items, k + 1);
    } else {
        unlink(items, heads, h, f) /*@ ghost (slots, k + 1) */;
        //@ assert items[f.it - 1].times == count(in, k + 1, f.it - 1);
        //@ assert items[k].times == count(in, k + 1, k);
        //@ assert counts_but(in, items, k, k + 1, f.it - 1);
        //@ assert facts(in, items, slots, k + 1);
        //@ assert \forall integer j; 0 <= j < k ==> items[j].times == count(in, k + 1, j);
        //@ assert items[k].times == count(in, k + 1, k);
        //@ assert counts(in, items, k + 1);
    }
}

/* The number of commands, or BAD. */
/*@ requires n <= 0x4000000000000000 && \valid_read(in + (0 .. n - 1));
    requires slots == n / 5 + 1;
    requires \valid(items + (0 .. slots - 1)) && \valid(heads + (0 .. slots - 1));
    requires \separated(items + (0 .. slots - 1), heads + (0 .. slots - 1));
    requires \forall integer h; 0 <= h < slots ==> heads[h] == 0;
    requires !ok(in, n, 100001);
    assigns items[0 .. slots - 1], heads[0 .. slots - 1], rank[0 .. 100000], clock;
    ensures \result == BAD ==> \exists integer k; 0 <= k && ok(in, n, k) && pos(in, k) < n && !good(in, n, k);
    ensures \result != BAD ==> \result <= 100000 && \result < slots && ok(in, n, \result) && pos(in, \result) == n;
    ensures \result != BAD ==> facts(in, items, slots, \result) && counts(in, items, \result) && owned(in, \result); */
static size_t read_all(const uint8_t *in, size_t n, struct item *items, size_t *heads, size_t slots) {
    size_t k = 0;
    //@ ghost hash_lemma(in, slots);
    //@ ghost clock = 0;
    /*@ loop invariant 0 <= i <= n && i == pos(in, k) && 0 <= 5 * k <= i;
        loop invariant ok(in, n, k);
        loop invariant k <= 100000;
        loop invariant facts(in, items, slots, k);
        loop invariant counts(in, items, k);
        loop invariant chains(items, heads, slots, k);
        loop invariant alike(in, k);
        loop invariant owned(in, k);
        loop invariant 0 <= clock <= 2 * k;
        loop assigns i, k, items[0 .. slots - 1], heads[0 .. slots - 1], rank[0 .. 100000], clock;
        loop variant n - i; */
    for (size_t i = 0; i < n; k++) {
        if (n - i < HEAD) return BAD;
        size_t size = get(in, i + 1);
        if (size > n - i - HEAD) return BAD;
        if (in[i] != 'A' && in[i] != 'D') return BAD;
        //@ assert size == size(in, k) && in[i] == kind(in, k);
        //@ assert good(in, n, k);
        //@ assert ok(in, n, k + 1);
        //@ assert k < 100000;
        //@ assert k < slots;
        //@ assert room_for(items, heads, slots);
        step(in, items, heads, slots, k, i + HEAD, size, in[i] == 'A') /*@ ghost (n) */;
        i += HEAD + size;
    }
    return k;
}

/*@ requires n <= 0x4000000000000000 && cap <= 0x4000000000000000;
    requires \valid_read(in + (0 .. n - 1)) && \valid(out + (0 .. cap - 1)) && \valid(used);
    requires \valid_read(items + (0 .. m - 1)) && m <= 100000;
    requires \separated(in + (0 .. n - 1), out + (0 .. cap - 1));
    requires \separated(used, items + (0 .. m - 1));
    requires ok(in, n, m) && facts(in, items, slots, m) && counts(in, items, m) && owned(in, m);
    assigns out[0 .. cap - 1], *used;
    ensures \result <==> room{Pre}(in, m, m) <= cap;
    ensures \result ==> *used == room{Pre}(in, m, m) && output{Pre, Post}(in, out, m);
    ensures !\result ==> *used == \old(*used); */
static bool write_all(const uint8_t *in, const struct item *items, size_t m,
                      uint8_t *out, size_t cap, size_t *used) /*@ ghost (size_t n, size_t slots) */ {
    size_t to = 0;
    /*@ loop invariant 0 <= k <= m && 0 <= pos{Pre}(in, k);
        loop invariant to == room{Pre}(in, m, k) && to <= cap;
        loop invariant stays{Pre, Here}(in, n);
        loop invariant places{Pre}(in, m, k, to);
        loop invariant outputs{Pre, Here}(in, out, m, k);
        loop assigns k, to, out[0 .. cap - 1];
        loop variant m - k; */
    for (size_t k = 0; k < m; k++) {
        const struct item *it = &items[k];
        //@ assert owner{Pre}(in, m, k) == k <==> it->times > 0;
        if (!it->times) {
            //@ assert owner{Pre}(in, m, k) != k;
            //@ assert places{Pre}(in, m, k + 1, to);
            //@ assert outputs{Pre, Here}(in, out, m, k + 1);
            continue;
        }
        //@ assert good{Pre}(in, n, k);
        if (cap - to < SIZE + COUNT || it->size > cap - to - SIZE - COUNT) {
            //@ assert room{Pre}(in, m, k + 1) > cap;
            /*@ ghost size_t j = k + 1;
                /@ loop invariant k + 1 <= j <= m && room{Pre}(in, m, j) > cap;
                   loop assigns j;
                   loop variant m - j; @/
                while (j < m) j++; */
            return false;
        }
        //@ assert it->at == pos{Pre}(in, k) + 5 && it->size == size{Pre}(in, k) && it->times == times{Pre}(in, m, k);
        //@ assert it->at + it->size <= n && to + 8 + it->size <= cap;
        //@ ghost putting: ;
        put(out, to, it->size, it->times);
        //@ ghost copying: ;
        /*@ assert \forall integer y; 0 <= y < n ==> in[y] == \at(in[y], putting); */
        //@ assert stays{Pre, putting}(in, n);
        //@ assert stays{Pre, Here}(in, n);
        //@ assert \forall integer x; 0 <= x < to ==> out[x] == \at(out[x], putting);
        copy(out, to + SIZE + COUNT, in, it->at, it->size);
        /*@ assert \forall integer i; 0 <= i < to ==> out[i] == \at(out[i], putting); */
        /*@ assert \forall integer y; 0 <= y < n ==> in[y] == \at(in[y], copying); */
        //@ assert stays{Pre, copying}(in, n);
        //@ assert stays{Pre, Here}(in, n);
        //@ assert it->at == pos{Pre}(in, k) + 5 && it->size == size{Pre}(in, k) && 0 <= pos{Pre}(in, k);
        //@ assert copied{copying, Here}(out, to + 8, in, it->at, it->size);
        //@ assert copied{Pre, Here}(out, to + 8, in, it->at, it->size);
        //@ assert stays{copying, Here}(out, to + 8);
        //@ assert four(out, to) == four{copying}(out, to) && four(out, to + 4) == four{copying}(out, to + 4);
        //@ assert four(out, to) == size{Pre}(in, k);
        //@ assert four(out, to + 4) == times{Pre}(in, m, k);
        //@ assert written{Pre, Here}(in, out, m, k, to);
        //@ assert stays{putting, Here}(out, to);
        //@ assert outputs{Pre, Here}(in, out, m, k);
        //@ assert outputs{Pre, Here}(in, out, m, k + 1);
        //@ assert places{Pre}(in, m, k, to + 8 + it->size);
        //@ assert room{Pre}(in, m, k) == to && it->size == size{Pre}(in, k) && 0 <= size{Pre}(in, k);
        //@ assert places{Pre}(in, m, k + 1, to + 8 + it->size);
        to += SIZE + COUNT + it->size;
    }
    *used = to;
    return true;
}

/* NULL, or `most` new items. */
/*@ assigns \nothing;
    ensures \result != \null ==> \valid(\result + (0 .. most - 1)); */
static struct item *new_items(size_t most) {
    if (most > SIZE_MAX / sizeof(struct item)) return NULL;
    return calloc(most, sizeof(struct item));
}

/* NULL, or `most` new numbers, all 0. */
/*@ assigns \nothing;
    ensures \result != \null ==> \valid(\result + (0 .. most - 1));
    ensures \result != \null ==> \forall integer h; 0 <= h < most ==> \result[h] == 0; */
static size_t *new_heads(size_t most) {
    if (most > SIZE_MAX / sizeof(size_t)) return NULL;
    return calloc(most, sizeof(size_t));
}

/*@ requires P1: \valid_read(in + (0 .. n - 1)) && \valid(out + (0 .. cap - 1)) && \valid(used);
    requires P1: \separated(in + (0 .. n - 1), out + (0 .. cap - 1), used);
    requires P2: n <= 0x4000000000000000 && cap <= 0x4000000000000000;
    requires P2: !ok(in, n, 100001);
    ensures \result == 0 || \result == 1 || \result == 2 || \result == 3;
    ensures \result != 0 ==> *used == 0;
    ensures \result == 0 ==> \exists integer m; 0 <= m && ok{Pre}(in, n, m) && pos{Pre}(in, m) == n &&
      *used == room{Pre}(in, m, m) <= cap && output{Pre, Post}(in, out, m);
    ensures \result == 1 ==> \exists integer k; 0 <= k && ok{Pre}(in, n, k) && pos{Pre}(in, k) < n && !good{Pre}(in, n, k);
    ensures \result == 2 ==> \exists integer m; 0 <= m && ok{Pre}(in, n, m) && pos{Pre}(in, m) == n &&
      room{Pre}(in, m, m) > cap; */
int run(const uint8_t *in, size_t n, uint8_t *out, size_t cap, size_t *used) {
    *used = 0;
    int code = 3;
    size_t most = n / HEAD + 1;
    struct item *items = new_items(most);
    size_t *heads = new_heads(most);
    if (items && heads) {
        /*@ admit P4: \separated(in + (0 .. n - 1), out + (0 .. cap - 1), used,
                                 items + (0 .. most - 1), heads + (0 .. most - 1)); */
        size_t m = read_all(in, n, items, heads, most);
        if (m == BAD) code = 1;
        else code = write_all(in, items, m, out, cap, used) /*@ ghost (n, most) */ ? 0 : 2;
    }
    free(items);
    free(heads);
    return code;
}
