/* TRUSTED contracts of the C library and of the Pank runtime, used in place of the calls. */
/* pf_copy = memmove on bytes. */
/*@ requires \valid(to + (0 .. n - 1)); requires \valid_read(from + (0 .. n - 1));
    terminates \true; exits \false; assigns to[0 .. n - 1]; */
static void pf_copy(uint8_t *to, const uint8_t *from, size_t n);
/* pf_try = nl_try_heap_array = calloc: fails, or gives fresh zeroed memory (premise P4).
   Fresh = apart from the ranges of this call of `run` (pf_in, pf_out, pf_used) and from the allocation before. */
nl_heap_array pf_last;
/*@ axiomatic pf { logic uint8_t *pf_in; logic uint8_t *pf_out; logic size_t *pf_used; logic integer pf_n; logic integer pf_cap; } */
/*@ requires \valid(a) && length > 0;
    requires size == sizeof(Item) || size == sizeof(size_t);
    terminates \true; exits \false; assigns *a, pf_last;
    ensures a->length == length && pf_last == *a;
    behavior item: assumes size == sizeof(Item);
      ensures \result ==> \valid((Item *)a->data + (0 .. length - 1));
      ensures \result ==> \separated((Item *)a->data + (0 .. length - 1), pf_in + (0 .. pf_n - 1), pf_out + (0 .. pf_cap - 1), pf_used);
    behavior number: assumes size == sizeof(size_t);
      ensures \result ==> \valid((size_t *)a->data + (0 .. length - 1));
      ensures \result ==> \separated((size_t *)a->data + (0 .. length - 1), pf_in + (0 .. pf_n - 1), pf_out + (0 .. pf_cap - 1), pf_used);
      ensures \result ==> \separated((size_t *)a->data + (0 .. length - 1), (Item *)\old(pf_last.data) + (0 .. \old(pf_last.length) - 1));
      ensures \result ==> \forall integer k; 0 <= k < length ==> ((size_t *)a->data)[k] == 0; */
static _Bool pf_try(nl_heap_array *a, size_t length, size_t size);
/* pf_release = free. That nothing is used after it, and that it is called once, is proved by the Pank compiler, not here. */
/*@ terminates \true; exits \false; assigns \nothing; */
static void pf_release(nl_heap_array a);
