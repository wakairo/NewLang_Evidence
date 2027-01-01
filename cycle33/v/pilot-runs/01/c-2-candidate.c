#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>

extern uint64_t pilot_get(uint64_t);
extern void pilot_control(uint64_t);
extern void pilot_out(uint64_t,uint64_t,uint64_t,uint64_t);
/*@ assigns \nothing; */
extern void pilot_alloc_role(uint64_t);
/*@ assigns \nothing; */
extern uint64_t pilot_storage_len(void);
/*@ assigns \nothing; ensures \result <= 255 || \result == UINT64_MAX; */
extern uint64_t pilot_storage_read(uint64_t);
/*@ assigns \nothing; ensures \result <= 1; */
extern uint64_t pilot_storage_write(uint64_t,uint64_t);
/*@ assigns \nothing; ensures \result <= 2; */
extern uint64_t pilot_storage_commit(uint64_t,uint64_t);
/*@ assigns \nothing; ensures \result <= 1; */
extern uint64_t pilot_storage_truncate(uint64_t);

enum { OK, NO_GENERATION, ABSENT, FOUND, RANGE, INVALID, CONFLICT, OOM, WRITE_INTERRUPTED, ACK_LOST, READ_INTERRUPTED, REPLAY };
typedef struct { uint64_t id, lo, hi, value, serial; } Receipt;
typedef struct Entry { uint64_t id, lo, hi, value; int fresh; struct Entry *next; } Entry;
typedef struct { uint64_t *bounds; uint32_t *values; size_t n; } Image;
typedef struct { Image image, history; uint64_t historical; Receipt *receipts; size_t nr; uint64_t serial, visible; Entry *head, *tail; size_t np; int needs_recovery, discarded; } Ledger;
#define DOMAIN UINT64_C(4294967296)
#define MAGIC UINT64_C(0x324752454744454c)
#define MARKER UINT64_C(0xa7)

static void drop_image(Image *p) { free(p->bounds); free(p->values); memset(p,0,sizeof *p); }
static void drop_batch(Ledger *s) { Entry *p=s->head; while (p) { Entry *q=p->next; free(p); p=q; } s->head=s->tail=NULL; s->np=0; }
/*@ assigns \nothing;
    ensures (\result != 0) <==>
        (n <= PTRDIFF_MAX / (2 * sizeof(uint64_t)) &&
         n <= PTRDIFF_MAX / sizeof(uint32_t) &&
         r <= PTRDIFF_MAX / sizeof(Receipt));
*/
static int fits(uint64_t n,uint64_t r) { return n <= (uint64_t)PTRDIFF_MAX/(2*sizeof(uint64_t)) && n <= (uint64_t)PTRDIFF_MAX/sizeof(uint32_t) && r <= (uint64_t)PTRDIFF_MAX/sizeof(Receipt); }
/*@ requires \valid(x); */
static int make_image(Image *x,size_t n) {
    *x=(Image){0}; if (!fits(n,0)) return RANGE; if (!n) return OK;
    pilot_alloc_role(1); x->bounds=malloc((n+n)*sizeof(uint64_t)); if (!x->bounds) return OOM;
    pilot_alloc_role(2); x->values=malloc(n*sizeof(uint32_t)); if (!x->values) { drop_image(x); return OOM; }
    x->n=n; return OK;
}
/*@ requires at <= UINT64_MAX - 7;
    requires \valid(out);
    assigns *out;
    ensures \result == 0 || \result == 1;
    ensures \result == 1 ==> \initialized(out);
*/
static int read64(uint64_t at,uint64_t *out) {
    uint64_t x=0;
    /*@ loop invariant 0 <= i <= 8;
        loop assigns i, x;
        loop variant 8 - i;
    */
    for (unsigned i=0;i<8;i++) {
        uint64_t b=pilot_storage_read(at+i);
        if (b==UINT64_MAX) return 0;
        switch (i) {
        case 0: x |= b; break;
        case 1: x |= b * UINT64_C(256); break;
        case 2: x |= b * UINT64_C(65536); break;
        case 3: x |= b * UINT64_C(16777216); break;
        case 4: x |= b * UINT64_C(4294967296); break;
        case 5: x |= b * UINT64_C(1099511627776); break;
        case 6: x |= b * UINT64_C(281474976710656); break;
        default: x |= b * UINT64_C(72057594037927936); break;
        }
    }
    *out=x; return 1;
}
/* Records are length-delimited and end in an atomic marker. */
/*@ requires \valid(end) && \valid(last);
    requires \separated(end,last);
    assigns *end, *last;
    ensures \result == OK || \result == READ_INTERRUPTED;
    ensures *last == UINT64_MAX || (*last < *end && *end - *last >= 41);
    ensures (*last == UINT64_MAX) <==> (*end == 0);
*/
static int scan(uint64_t *end,uint64_t *last) {
    uint64_t len=pilot_storage_len(), pos=0; *last=UINT64_MAX; *end=0;
    /*@ loop invariant pos <= len;
        loop invariant *end == pos;
        loop invariant *last == UINT64_MAX || (*last < pos && pos - *last >= 41);
        loop invariant (*last == UINT64_MAX) <==> (pos == 0);
        loop assigns pos, *end, *last;
        loop variant len - pos;
    */
    while (len-pos>=40) {
        uint64_t h[5];
        /*@ loop invariant 0 <= j <= 5;
            loop assigns j, h[0..4];
            loop variant 5 - j;
        */
        for (unsigned j=0;j<5;j++) if (!read64(pos+8*j,&h[j])) return READ_INTERRUPTED;
        if (h[0]!=MAGIC || h[1]<40 || h[1]>len-pos-1) break;
        uint64_t mark=pilot_storage_read(pos+h[1]); if (mark==UINT64_MAX) return READ_INTERRUPTED;
        if (mark!=MARKER) break;
        *last=pos; pos+=h[1]+1; *end=pos;
    }
    return OK;
}
/*@ requires \valid(p);
    requires *p <= UINT64_MAX - 8;
    assigns *p;
    ensures \old(*p) <= *p <= \old(*p) + 8;
    ensures \result == 1 ==> *p == \old(*p) + 8;
    ensures \result == 0 || \result == 1;
*/
static int write64(uint64_t *p,uint64_t v) {
    /*@ loop invariant 0 <= i <= 8;
        loop invariant *p == \at(*p,Pre) + i;
        loop assigns i, *p;
        loop variant 8 - i;
    */
    for (unsigned i=0;i<8;i++) {
        if (!pilot_storage_write(*p,(v>>(8*i))&255)) return 0;
        ++*p;
    }
    return 1;
}
/*@ requires \valid_read(x);
    requires x->n <= PTRDIFF_MAX / (2 * sizeof(uint64_t));
    requires nr <= PTRDIFF_MAX / sizeof(Receipt);
    requires \valid_read(x->bounds + (0 .. 2*x->n-1));
    requires \valid_read(x->values + (0 .. x->n-1));
    requires \valid_read(r + (0 .. nr-1));
    requires \valid_read(hist);
    requires hist->n <= PTRDIFF_MAX / (2 * sizeof(uint64_t));
    requires \valid_read(hist->bounds + (0 .. 2*hist->n-1));
    requires \valid_read(hist->values + (0 .. hist->n-1));
    assigns \nothing;
*/
static int durable(const Image *x,const Receipt *r,size_t nr,uint64_t serial,const Image *hist,uint64_t historical) {
    if (x->n > (UINT64_MAX-40)/24 || nr > (UINT64_MAX-40-(uint64_t)x->n*24)/40) return RANGE;
    uint64_t length=40+(uint64_t)x->n*24+(uint64_t)nr*40;
    if (length > UINT64_MAX-16 || hist->n > (UINT64_MAX-length-16)/24) return RANGE;
    length += 16+(uint64_t)hist->n*24;
    if (length==UINT64_MAX) return RANGE;
    uint64_t end,last; int e=scan(&end,&last); (void)last; if (e) return e;
    /* The address space cannot hold this record and its marker. */
    if (end>UINT64_MAX-length-1) return WRITE_INTERRUPTED;
    if (pilot_storage_len()!=end && !pilot_storage_truncate(end)) return WRITE_INTERRUPTED;
    uint64_t p=end;
    if (!write64(&p,MAGIC) || !write64(&p,length) || !write64(&p,serial) || !write64(&p,x->n) || !write64(&p,nr)) return WRITE_INTERRUPTED;
    /*@ loop invariant 0 <= i <= x->n;
        loop invariant p == end + 40 + 24*i;
        loop assigns i,p;
        loop variant x->n - i;
    */
    for (size_t i=0;i<x->n;i++) if (!write64(&p,x->bounds[2*i]) || !write64(&p,x->bounds[2*i+1]) || !write64(&p,x->values[i])) return WRITE_INTERRUPTED;
    /*@ loop invariant 0 <= i <= nr;
        loop invariant p == end + 40 + 24*x->n + 40*i;
        loop assigns i,p;
        loop variant nr - i;
    */
    for (size_t i=0;i<nr;i++) if (!write64(&p,r[i].id) || !write64(&p,r[i].lo) || !write64(&p,r[i].hi) || !write64(&p,r[i].value) || !write64(&p,r[i].serial)) return WRITE_INTERRUPTED;
    if (!write64(&p,historical) || !write64(&p,hist->n)) return WRITE_INTERRUPTED;
    /*@ loop invariant 0 <= i <= hist->n;
        loop invariant p == end + 40 + 24*x->n + 40*nr + 16 + 24*i;
        loop assigns i,p;
        loop variant hist->n-i;
    */
    for(size_t i=0;i<hist->n;i++) if(!write64(&p,hist->bounds[2*i]) || !write64(&p,hist->bounds[2*i+1]) || !write64(&p,hist->values[i])) return WRITE_INTERRUPTED;
    uint64_t z=pilot_storage_commit(p,MARKER); return z==0?WRITE_INTERRUPTED:z==2?ACK_LOST:OK;
}
static int recover(Ledger *s) {
    uint64_t end,last; int e=scan(&end,&last); (void)end; if (e) return e;
    Image x={0}, h={0}; Receipt *r=NULL; uint64_t serial=s->serial,n=0,nr=0,hs=0,hn=0;
    if (last!=UINT64_MAX) {
        if (!read64(last+16,&serial) || !read64(last+24,&n) || !read64(last+32,&nr)) return READ_INTERRUPTED;
        if (!fits(n,nr)) return RANGE;
        e=make_image(&x,(size_t)n); if(e) return e;
        if (nr) { pilot_alloc_role(3); r=malloc((size_t)nr*sizeof *r); if (!r) { drop_image(&x); return OOM; } }
        uint64_t p=last+40;
        for (size_t i=0;i<(size_t)n;i++) { uint64_t v; if (!read64(p,&x.bounds[2*i]) || !read64(p+8,&x.bounds[2*i+1]) || !read64(p+16,&v)) { e=READ_INTERRUPTED; goto fail; } x.values[i]=(uint32_t)v; p+=24; }
        for (size_t i=0;i<(size_t)nr;i++) { if (!read64(p,&r[i].id) || !read64(p+8,&r[i].lo) || !read64(p+16,&r[i].hi) || !read64(p+24,&r[i].value) || !read64(p+32,&r[i].serial)) { e=READ_INTERRUPTED; goto fail; } p+=40; }
        if(!read64(p,&hs) || !read64(p+8,&hn)) { e=READ_INTERRUPTED; goto fail; } p+=16;
        if(!fits(hn,0)) { e=RANGE; goto fail; }
        e=make_image(&h,(size_t)hn); if(e) goto fail;
        for(size_t i=0;i<(size_t)hn;i++) { uint64_t v; if(!read64(p,&h.bounds[2*i]) || !read64(p+8,&h.bounds[2*i+1]) || !read64(p+16,&v)) { e=READ_INTERRUPTED; goto fail; } h.values[i]=(uint32_t)v; p+=24; }
    }
    drop_image(&s->image); drop_image(&s->history); s->history=h; s->historical=hs; free(s->receipts); s->image=x; s->receipts=r; s->nr=(size_t)nr; s->serial=serial; s->visible=last==UINT64_MAX?0:serial; return OK;
fail: drop_image(&x); drop_image(&h); free(r); return e;
}
/*@ requires \valid_read(e) && \valid_read(r);
    assigns \nothing;
    ensures (\result != 0) <==> (e->lo == r->lo && e->hi == r->hi && e->value == r->value);
*/
static int eq(const Entry *e,const Receipt *r) { return e->lo==r->lo && e->hi==r->hi && e->value==r->value; }
/*@ requires \valid_read(a) && \valid_read(b);
    assigns \nothing;
    ensures (\result != 0) <==> (a->lo == b->lo && a->hi == b->hi && a->value == b->value);
*/
static int same(const Entry *a,const Entry *b) { return a->lo==b->lo && a->hi==b->hi && a->value==b->value; }
/*@ requires \valid_read(s);
    requires \valid_read(s->receipts + (0 .. s->nr-1));
    assigns \nothing;
    ensures (\result != 0) <==> (\exists integer k; 0 <= k < s->nr && s->receipts[k].id == id);
*/
static int old_id(const Ledger *s,uint64_t id) {
    /*@ loop invariant 0 <= i <= s->nr;
        loop invariant \forall integer k; 0 <= k < i ==> s->receipts[k].id != id;
        loop assigns i;
        loop variant s->nr - i;
    */
    for(size_t i=0;i<s->nr;i++) if(s->receipts[i].id==id) return 1;
    return 0;
}
static int earlier(const Ledger *s,const Entry *e) { for(const Entry *p=s->head;p!=e;p=p->next) if(p->id==e->id) return 1; return 0; }
static int is_new(const Ledger *s,const Entry *e) { return !old_id(s,e->id) && !earlier(s,e); }
static int validate(Ledger *s,int batch,size_t *fresh) {
    *fresh=0;
    for (Entry *p=s->head;p;p=p->next) if (p->lo>DOMAIN || p->hi>DOMAIN || p->value>UINT32_MAX) return RANGE;
    if (batch) { for (Entry *p=s->head;p;p=p->next) { p->fresh=is_new(s,p); if (p->fresh) ++*fresh; } if (*fresh && s->serial==UINT64_MAX) return RANGE; if (*fresh>SIZE_MAX-s->nr || !fits(0,(uint64_t)(s->nr+*fresh))) return RANGE; }
    else if (s->serial==UINT64_MAX) return RANGE;
    uint64_t last=0, last_lo=0; int have=0, have_lo=0;
    for (Entry *p=s->head;p;p=p->next) {
        if (p->lo>p->hi || (batch && !p->id)) return INVALID;
        if (!batch) {
            if (have_lo && p->lo<=last_lo) return INVALID;
            last_lo=p->lo; have_lo=1;
            if (p->lo!=p->hi) { if (have && p->lo<last) return INVALID; last=p->hi; have=1; }
        }
    }
    if (batch) for (Entry *p=s->head;p;p=p->next) {
        for(size_t i=0;i<s->nr;i++) if (s->receipts[i].id==p->id && !eq(p,&s->receipts[i])) return CONFLICT;
        for(Entry *q=s->head;q!=p;q=q->next) if(q->id==p->id && !same(p,q)) return CONFLICT;
    }
    return OK;
}
/* The direct replacement list is already validated as ordered/disjoint. */
static int build_direct(const Ledger *s,Image *out) {
    for(int pass=0;pass<2;pass++) {
        size_t count=0; uint64_t hi=0,value=0; int have=0;
        for(Entry *p=s->head;p;p=p->next) {
            if(p->lo==p->hi) continue;
            if(have && hi==p->lo && value==p->value) {
                if(pass) out->bounds[2*(count-1)+1]=p->hi;
            } else {
                if(!fits((uint64_t)count+1,0)) { if(pass) drop_image(out); return RANGE; }
                if(pass) { out->bounds[2*count]=p->lo; out->bounds[2*count+1]=p->hi; out->values[count]=(uint32_t)p->value; }
                ++count;
            }
            hi=p->hi; value=p->value; have=1;
        }
        if(!pass) { int e=make_image(out,count); if(e) return e; }
    }
    return OK;
}
static int build_image(const Ledger *s,int batch,Image *out) {
    if(!batch) return build_direct(s,out);
    size_t base=batch && s->visible?s->image.n:0;
    for(int pass=0;pass<2;pass++) {
        size_t count=0; uint64_t lo=0,prevhi=0,prevval=0; int prev=0;
        for (;;) {
            uint64_t hi=DOMAIN; int found=0;
            for(size_t j=0;j<base;j++) {
                uint64_t l=s->image.bounds[2*j], h=s->image.bounds[2*j+1];
                if(l>lo && (!found || l<hi)) { hi=l; found=1; }
                if(h>lo && (!found || h<hi)) { hi=h; found=1; }
            }
            for(Entry *p=s->head;p;p=p->next) if(p->lo<p->hi && (!batch || p->fresh)) {
                if(p->lo>lo && (!found || p->lo<hi)) { hi=p->lo; found=1; }
                if(p->hi>lo && (!found || p->hi<hi)) { hi=p->hi; found=1; }
            }
            if(!found) break;
            uint64_t v=0; int present=0;
            for(size_t j=0;j<base;j++) if(s->image.bounds[2*j]<=lo && lo<s->image.bounds[2*j+1]) { present=1; v=s->image.values[j]; break; }
            for(Entry *p=s->head;p;p=p->next) if((!batch || p->fresh) && p->lo<=lo && lo<p->hi) { present=1; v=p->value; }
            if(!present) prev=0;
            else {
                if(prev && prevhi==lo && prevval==v) { if(pass) out->bounds[2*(count-1)+1]=hi; }
                else {
                    if(!fits((uint64_t)count+1,0)) { if(pass) drop_image(out); return RANGE; }
                    if(pass) { out->bounds[2*count]=lo; out->bounds[2*count+1]=hi; out->values[count]=(uint32_t)v; }
                    ++count;
                }
                prev=1; prevhi=hi; prevval=v;
            }
            lo=hi;
        }
        if(!pass) { int e=make_image(out,count); if(e) return e; }
    }
    return OK;
}
static int publish(Ledger *s,Image *x,Receipt *r,size_t nr,int replace_receipts) {
    uint64_t serial=s->serial+1; int e=durable(x,r,nr,serial,&s->image,s->visible);
    if(e!=OK && e!=ACK_LOST) return e;
    drop_image(&s->history); s->history=s->image; s->historical=s->visible; s->image=*x; memset(x,0,sizeof *x);
    if(replace_receipts) { free(s->receipts); s->receipts=r; s->nr=nr; }
    s->serial=serial; s->visible=serial; return e;
}
/*@ requires \valid(s);
    behavior mismatch:
      assumes generation == 0 || generation != s->historical;
      assigns \nothing;
      ensures \result == INVALID;
*/
static int retire(Ledger *s,uint64_t generation) {
    if(!generation || generation!=s->historical) return INVALID;
    Image empty={0};
    int e=durable(&s->image,s->receipts,s->nr,s->serial,&empty,0);
    if(e==OK || e==ACK_LOST) { drop_image(&s->history); s->historical=0; }
    return e;
}
static int commit_batch(Ledger *s,int batch) {
    size_t fresh; int e=validate(s,batch,&fresh); if(e) return e;
    if(batch && !s->np) return OK;
    if(batch && !fresh) return REPLAY;
    Image x={0}; e=build_image(s,batch,&x); if(e) return e;
    Receipt *r=s->receipts; size_t nr=s->nr;
    if(batch) {
        nr+=fresh; pilot_alloc_role(3); r=malloc(nr*sizeof *r); if(!r) { drop_image(&x); return OOM; }
        if(s->nr) memcpy(r,s->receipts,s->nr*sizeof *r);
        size_t j=s->nr;
        for(Entry *p=s->head;p;p=p->next) if(p->fresh) { r[j++]=(Receipt){p->id,p->lo,p->hi,p->value,s->serial+1}; }
    }
    e=publish(s,&x,r,nr,batch); drop_image(&x); if(batch && e!=OK && e!=ACK_LOST) free(r); return e;
}
/* Read committed metadata without allocation. This lets a failed-reopen
   caller establish range/syntax/conflict results before recovery can OOM. */
typedef struct { uint64_t last, serial, n, nr; } DiskInfo;
/*@ requires \valid(d);
    assigns *d;
    ensures \result == OK || \result == RANGE || \result == READ_INTERRUPTED;
*/
static int disk_info(DiskInfo *d) {
    uint64_t end; int e=scan(&end,&d->last); (void)end;
    if(e) return e;
    d->serial=d->n=d->nr=0;
    if(d->last!=UINT64_MAX &&
       (!read64(d->last+16,&d->serial) || !read64(d->last+24,&d->n) ||
        !read64(d->last+32,&d->nr))) return READ_INTERRUPTED;
    return fits(d->n,d->nr)?OK:RANGE;
}
/*@ requires \valid_read(d) && \valid_read(p);
    requires \valid(found) && \valid(conflict);
    requires \separated(found,conflict,d,p);
    requires d->last == UINT64_MAX ||
        d->last + 40 + 24 * d->n + 40 * d->nr <= UINT64_MAX;
    assigns *found, *conflict;
    ensures \result == OK || \result == READ_INTERRUPTED;
*/
static int disk_find(const DiskInfo *d,const Entry *p,int *found,int *conflict) {
    *found=0; *conflict=0;
    if(d->last==UINT64_MAX) return OK;
    uint64_t at=d->last+40+d->n*24;
    /*@ loop invariant 0 <= i <= d->nr;
        loop invariant at == d->last + 40 + 24*d->n + 40*i;
        loop assigns i,at,*found,*conflict;
        loop variant d->nr-i;
    */
    for(uint64_t i=0;i<d->nr;i++,at+=40) {
        uint64_t id,lo,hi,value;
        if(!read64(at,&id)) return READ_INTERRUPTED;
        if(id!=p->id) continue;
        if(!read64(at+8,&lo) || !read64(at+16,&hi) || !read64(at+24,&value)) return READ_INTERRUPTED;
        *found=1; *conflict=lo!=p->lo || hi!=p->hi || value!=p->value;
        break;
    }
    return OK;
}
static int preflight_shadow(Ledger *s,int batch,const DiskInfo *d) {
    for(Entry *p=s->head;p;p=p->next)
        if(p->lo>DOMAIN || p->hi>DOMAIN || p->value>UINT32_MAX) return RANGE;
    if(!batch) {
        Ledger tmp={0}; tmp.serial=d->serial; tmp.head=s->head;
        size_t fresh; return validate(&tmp,0,&fresh);
    }
    size_t fresh=0; int conflict=0;
    for(Entry *p=s->head;p;p=p->next) {
        int found,bad; int e=disk_find(d,p,&found,&bad); if(e) return e;
        if(bad) conflict=1;
        for(Entry *q=s->head;q!=p;q=q->next) if(q->id==p->id && !same(p,q)) conflict=1;
        if(!found && !earlier(s,p)) ++fresh;
    }
    if(fresh && d->serial==UINT64_MAX) return RANGE;
    if(d->nr>SIZE_MAX || fresh>SIZE_MAX-(size_t)d->nr || !fits(0,d->nr+fresh)) return RANGE;
    for(Entry *p=s->head;p;p=p->next) if(!p->id || p->lo>p->hi) return INVALID;
    return conflict?CONFLICT:OK;
}
/* Open a private restoration after a failed reopen. It remains unpublished
   until a new marker succeeds; the staged list is borrowed, not owned. */
static int open_shadow(Ledger *s,Ledger *shadow) {
    memset(shadow,0,sizeof *shadow);
    shadow->head=s->head; shadow->tail=s->tail; shadow->np=s->np;
    shadow->serial=s->serial;
    int e=recover(shadow);
    if(!e && s->discarded) { drop_image(&shadow->image); drop_image(&shadow->history); shadow->visible=0; shadow->historical=0; }
    return e;
}
static void close_shadow(Ledger *s,Ledger *shadow,int publish_shadow) {
    if(publish_shadow) {
        drop_image(&s->image); drop_image(&s->history); free(s->receipts);
        s->history=shadow->history; memset(&shadow->history,0,sizeof shadow->history); s->historical=shadow->historical;
        s->image=shadow->image; memset(&shadow->image,0,sizeof shadow->image);
        s->receipts=shadow->receipts; shadow->receipts=NULL;
        s->nr=shadow->nr; s->serial=shadow->serial; s->visible=shadow->visible;
        s->needs_recovery=0; s->discarded=0;
    }
    drop_image(&shadow->image); drop_image(&shadow->history); free(shadow->receipts);
}
void pilot_main(void) {
    Ledger s={0}; uint64_t fixture_seed=0, count=pilot_get(0);
    for(uint64_t op=0;op<count;op++) {
        pilot_control(op); uint64_t a[6]; for(unsigned j=0;j<6;j++) a[j]=pilot_get(1+op*6+j);
        uint64_t kind=OK,x=0,y=0,z=0;
        switch(a[0]) {
        case 1: {
            if(a[1]>DOMAIN || a[2]>DOMAIN || a[3]>UINT32_MAX) { kind=RANGE; break; }
            Ledger shadow={0}, *t=&s; int shadowed=s.needs_recovery;
            if(shadowed) {
                DiskInfo disk; kind=disk_info(&disk); if(kind) break;
                if(disk.last==UINT64_MAX) disk.serial=s.serial;
                if(disk.serial==UINT64_MAX) { kind=RANGE; break; }
                if(a[1]>a[2]) { kind=INVALID; break; }
                kind=open_shadow(&s,&shadow); if(kind) break; t=&shadow;
            }
            if(t->serial==UINT64_MAX) kind=RANGE;
            else if(a[1]>a[2]) kind=INVALID;
            else {
                Image im={0}; kind=make_image(&im,a[1]<a[2]?1:0);
                if(!kind) {
                    if(im.n) { im.bounds[0]=a[1]; im.bounds[1]=a[2]; im.values[0]=(uint32_t)a[3]; }
                    kind=publish(t,&im,t->receipts,t->nr,0); drop_image(&im);
                }
            }
            if(shadowed) close_shadow(&s,&shadow,kind==OK || kind==ACK_LOST);
            if(kind==OK) { x=s.visible; y=s.image.n; } break;
        }
        case 2: case 3: case 4: {
            if(a[0]==2 && a[2]>UINT32_MAX) { kind=RANGE; break; }
            Image *im=&s.image; uint64_t selected=s.visible;
            if(a[1] && a[1]==s.historical) { im=&s.history; selected=s.historical; }
            else if(!selected || (a[1] && a[1]!=selected)) { kind=NO_GENERATION; break; }
            if(a[0]==3) { x=selected; y=im->n; break; }
            if(a[0]==4) { if(a[2]>=im->n) { kind=ABSENT; x=selected; } else { size_t i=(size_t)a[2]; x=im->bounds[2*i]; y=im->bounds[2*i+1]; z=im->values[i]; } break; }
            kind=ABSENT; x=selected; for(size_t i=0;i<im->n;i++) if(im->bounds[2*i]<=a[2] && a[2]<im->bounds[2*i+1]) { kind=FOUND; y=im->values[i]; break; } break;
        }
        case 5: drop_image(&s.image); drop_image(&s.history); s.visible=0; s.historical=0; if(s.needs_recovery) s.discarded=1; break;
        case 6: drop_batch(&s); break;
        case 7: {
            if(s.np==SIZE_MAX) { kind=OOM; break; } Entry *p=malloc(sizeof *p); if(!p) { kind=OOM; break; }
            *p=(Entry){a[1],a[2],a[3],a[4],0,NULL}; if(s.tail) s.tail->next=p; else s.head=p; s.tail=p; ++s.np; break;
        }
        case 8: case 16: {
            Ledger shadow={0}, *t=&s; int shadowed=s.needs_recovery && (a[0]==16 || s.np!=0);
            if(shadowed) {
                for(Entry *p=s.head;p;p=p->next)
                    if(p->lo>DOMAIN || p->hi>DOMAIN || p->value>UINT32_MAX) { kind=RANGE; break; }
                if(kind) break;
                DiskInfo disk; kind=disk_info(&disk); if(kind) break;
                if(disk.last==UINT64_MAX) disk.serial=s.serial;
                kind=preflight_shadow(&s,a[0]==8,&disk); if(kind) break;
                kind=open_shadow(&s,&shadow); if(kind) break; t=&shadow;
            }
            kind=commit_batch(t,a[0]==8);
            if(shadowed) close_shadow(&s,&shadow,kind==OK || kind==ACK_LOST);
            if(kind==OK || kind==REPLAY) { x=s.visible; y=s.image.n; } break;
        }
        case 9: {
            Ledger shadow={0}, *t=&s; int shadowed=s.needs_recovery;
            if(shadowed) { kind=open_shadow(&s,&shadow); if(kind) break; t=&shadow; }
            kind=ABSENT; for(size_t i=0;i<t->nr;i++) if(t->receipts[i].id==a[1]) { kind=REPLAY; x=t->receipts[i].serial; break; }
            if(shadowed) close_shadow(&s,&shadow,0);
            break;
        }
        case 10: kind=recover(&s); if(!kind) { s.needs_recovery=0; x=s.visible; y=s.image.n; } break;
        case 11: kind=retire(&s,a[1]); break;
        case 12: break;
        case 13: if(!fits(a[1],a[2])) kind=RANGE; break;
        case 14: drop_image(&s.image); drop_image(&s.history); s.historical=0; free(s.receipts); s.receipts=NULL; s.nr=0; s.serial=fixture_seed; s.visible=0; drop_batch(&s); s.needs_recovery=1; s.discarded=0; kind=recover(&s); if(!kind) { s.needs_recovery=0; x=s.visible; y=s.image.n; } break;
        case 17: fixture_seed=s.serial=a[1]; break;
        default: kind=INVALID; break;
        }
        pilot_out(kind,x,y,z);
    }
    drop_image(&s.image); drop_image(&s.history); free(s.receipts); drop_batch(&s);
}
