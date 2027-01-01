/* Control: when the second table cannot be had, this also releases the generation that should stay. The results stay right. */
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <limits.h>

extern uint64_t pilot_get(uint64_t);
extern void pilot_control(uint64_t);
extern void pilot_out(uint64_t,uint64_t,uint64_t,uint64_t);
extern void pilot_alloc_role(uint64_t);

typedef struct { uint64_t id,lo,hi,v; } Proposal;
static uint64_t *bounds, *values, count, serial, current;
static Proposal *proposals;
static size_t used, cap;

static int fits(uint64_t n,uint64_t r) {
    return n <= (uint64_t)PTRDIFF_MAX / (2 * sizeof(uint64_t)) &&
           n <= (uint64_t)PTRDIFF_MAX / sizeof(uint64_t) &&
           r <= (uint64_t)PTRDIFF_MAX / (5 * sizeof(uint64_t));
}
static int validate(uint64_t lo,uint64_t hi,uint64_t v) {
    if (lo > UINT64_C(4294967296) || hi > UINT64_C(4294967296) || v > UINT32_MAX) return 4;
    if (lo > hi) return 5;
    return 0;
}
static void release_image(void) { free(bounds); free(values); bounds=values=NULL; count=0; current=0; }
static int publish(Proposal *p,size_t n) {
    uint64_t rows=0, last_hi=0,last_v=0;
    int invalid=0,range=0;
    for(size_t i=0;i<n;i++) {
        int e=validate(p[i].lo,p[i].hi,p[i].v);
        if(e==4) range=1; else if(e==5) invalid=1;
    }
    if(serial==UINT64_MAX) range=1;
    if(range) return 4;
    if(invalid) return 5;
    for(size_t i=0;i<n;i++) if(p[i].lo!=p[i].hi) {
        if(rows && p[i].lo < last_hi) return 5;
        if(!(rows && p[i].lo==last_hi && p[i].v==last_v)) rows++;
        last_hi=p[i].hi; last_v=p[i].v;
    }
    if(!fits(rows,0)) return 4;
    uint64_t *b=NULL,*v=NULL;
    if(rows) {
        pilot_alloc_role(1); b=malloc((size_t)rows*2*sizeof(*b));
        if(!b) return 7;
        pilot_alloc_role(2); v=malloc((size_t)rows*sizeof(*v));
        if(!v) {
            free(b);
            if(bounds) { uint64_t *nb=malloc((size_t)count*2*sizeof(*nb)),*nv=malloc((size_t)count*sizeof(*nv));
                if(nb&&nv) { for(uint64_t i=0;i<count;i++){nb[2*i]=bounds[2*i];nb[2*i+1]=bounds[2*i+1];nv[i]=values[i];} free(bounds); free(values); bounds=nb; values=nv; }
                else { free(nb); free(nv); } }
            return 7; }
    }
    uint64_t j=0;
    for(size_t i=0;i<n;i++) if(p[i].lo!=p[i].hi) {
        if(j && b[2*j-1]==p[i].lo && v[j-1]==p[i].v) b[2*j-1]=p[i].hi;
        else { b[2*j]=p[i].lo; b[2*j+1]=p[i].hi; v[j]=p[i].v; j++; }
    }
    release_image(); bounds=b; values=v; count=rows; current=++serial;
    return 0;
}
void pilot_main(void) {
    uint64_t operations=pilot_get(0);
    for(uint64_t op=0;op<operations;op++) {
        pilot_control(op);
        uint64_t base=1+op*6, code=pilot_get(base), a=pilot_get(base+1), b=pilot_get(base+2), c=pilot_get(base+3), d=pilot_get(base+4);
        uint64_t k=0,x=0,y=0,z=0;
        if(code==1) {
            Proposal p={0,a,b,c}; k=(uint64_t)publish(&p,1); if(!k){x=current;y=count;}
        } else if(code==2 || code==3 || code==4) {
            if(!current || (a && a!=current)) k=1;
            else if(code==3) { x=current; y=count; }
            else if(code==4) { if(b>=count){k=2;x=current;} else {x=bounds[2*b];y=bounds[2*b+1];z=values[b];} }
            else if(b>UINT32_MAX) k=4;
            else { k=2; x=current; for(uint64_t i=0;i<count;i++) if(bounds[2*i]<=b && b<bounds[2*i+1]) {k=3;y=values[i];break;} }
        } else if(code==5) release_image();
        else if(code==6) used=0;
        else if(code==7) {
            if(used==cap) {
                size_t nc=cap ? (cap<=SIZE_MAX/2 ? cap*2 : 0) : 8;
                if(!nc || nc>(size_t)PTRDIFF_MAX/sizeof(*proposals)) k=7;
                else { Proposal *q=realloc(proposals,nc*sizeof(*q)); if(!q) k=7; else {proposals=q;cap=nc;} }
            }
            if(!k) proposals[used++]=(Proposal){a,b,c,d};
        } else if(code==8) {
            if(!used) {x=current;y=count;} else k=7; /* COMMIT is not implemented. */
        } else if(code==9) k=2;
        else if(code==10 || code==14) { if(code==14) release_image(); k=10; }
        else if(code==12) { /* Fault configuration is performed by the host at pilot_control. */ }
        else if(code==13) { if(!fits(a,b)) k=4; }
        else if(code==16) { k=(uint64_t)publish(proposals,used); if(!k){x=current;y=count;} }
        else if(code==17) { if(!serial && !current && !used) serial=a; else k=5; }
        else k=5;
        pilot_out(k,x,y,z);
    }
    release_image(); free(proposals); proposals=NULL; used=cap=0;
}
