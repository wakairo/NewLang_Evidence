// 上流のCから境目を写した物と、Pankの版を、同じ入力で比べる。上流：SQLite（パブリックドメイン）、curl（curl license）、libxml2（MIT）
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "all.h"
typedef uint8_t u8;
#define CK(x) do { if(!(x)) { printf("違い: %s:%d\n", __FILE__, __LINE__); exit(1); } } while(0)
#define ISBLANK(x) ((x)==' '||(x)=='\t')
static unsigned rnd(void){ static uint32_t s=12345; s^=s<<13; s^=s>>17; s^=s<<5; return s; }
static int get2byte(const u8*p){ return p[0]<<8|p[1]; }
static void put2byte(u8*p,int v){ p[0]=(u8)(v>>8); p[1]=(u8)v; }

// 19：近道（直した後の版）
static int fast_c(u8*data,int usableSize,int hdr,int cellOffset,int nCell,int nMaxFrag){
  int pc,cbrk;
  if( (int)data[hdr+7]<=nMaxFrag ){
    int iFree = get2byte(&data[hdr+1]);
    if( iFree ){
      int iFree2 = get2byte(&data[iFree]);
      if( 0==iFree2 || (data[iFree2]==0 && data[iFree2+1]==0) ){
        u8 *pEnd = &data[cellOffset + nCell*2]; u8 *pAddr; int sz2 = 0;
        int sz = get2byte(&data[iFree+2]); int top = get2byte(&data[hdr+5]);
        if( iFree2 ){
          if( iFree+sz>iFree2 ) return 0;
          sz2 = get2byte(&data[iFree2+2]);
          memmove(&data[iFree+sz+sz2], &data[iFree+sz], iFree2-(iFree+sz));
          sz += sz2;
        }
        cbrk = top+sz;
        memmove(&data[cbrk], &data[top], iFree-top);
        for(pAddr=&data[cellOffset]; pAddr<pEnd; pAddr+=2){
          pc = get2byte(pAddr);
          if( pc<iFree ){ put2byte(pAddr, pc+sz); }
          else if( pc<iFree2 ){ put2byte(pAddr, pc+sz2); }
        }
        return cbrk;
      }
    }
  }
  return 1;
}
static int slow_c(u8*data,const u8*src,int usableSize,int cellOffset,int nCell,const int*cs){
  int cbrk=usableSize,iCellFirst=cellOffset+2*nCell,i;
  for(i=0;i<nCell;i++){ u8*pAddr=&data[cellOffset+i*2]; int pc=get2byte(pAddr),size;
    if( pc<iCellFirst || pc>usableSize-4 ) return 0;
    size=cs[i]; cbrk-=size;
    if( cbrk<iCellFirst || pc+size>usableSize ) return 0;
    put2byte(pAddr,cbrk); memcpy(&data[cbrk],&src[pc],size); }
  return cbrk;
}
static int slow_p(u8*data,const u8*src,int usable,int co,int n,const int*cs){
  int end=usable,first=co+2*n;
  for(int i=0;i<n;i++){ int pc=get2byte(&data[co+2*i]); if(pc<first||pc>usable-4) return 0;
    end=(int)l19_1_place(data,usable,src,usable,co+2*i,pc,cs[i],end,first); if(!end) return 0; }
  return end;
}
static void t19(void){
  enum{U=1024}; static u8 a[U],b[U],src[U]; int hit=0,bad=0;
  for(int r=0;r<20000;r++){
    int cs[40],n=0,at,nf=(int)(rnd()%3),f[2]={0,0},fs[2]={0,0},k=0,pos[40]; int hdr=rnd()%2?0:100, co=hdr+8, total=2+(int)(rnd()%30);
    for(int i=0;i<U;i++) a[i]=(u8)rnd();
    at=300+(int)(rnd()%100); int top=at;
    for(int i=0;i<total && at+30<U;i++){ int s=4+(int)(rnd()%20);
      if(k<nf && i && rnd()%6==0 && !(k && f[k-1]+fs[k-1]==at)){ f[k]=at; fs[k++]=s; } else { pos[n]=at; cs[n++]=s; } at+=s; }
    if(at<U){ if(at+4<=U && n){ cs[n-1]+=0; } }
    put2byte(a+hdr+1,f[0]); put2byte(a+hdr+5,top); a[hdr+7]=(u8)(rnd()%4); if(k){ put2byte(a+f[0],f[1]); put2byte(a+f[0]+2,fs[0]); } if(k>1){ put2byte(a+f[1],0); put2byte(a+f[1]+2,fs[1]); }
    if(k>1 && rnd()%8==0){ put2byte(a+f[0]+2,f[1]-f[0]+1+(int)(rnd()%5)); bad++; }   // 重なる空き（壊れたページ）
    for(int i=0;i<n;i++) put2byte(a+co+2*i,pos[i]);
    memcpy(b,a,U); memcpy(src,a,U);
    int x=fast_c(a,U,hdr,co,n,2), y=(int)l19_3_fast(b,U,hdr,co,n,2); CK(x==y); CK(!memcmp(a,b,U)); hit+=x>1;
    memcpy(a,src,U); memcpy(b,src,U); if(rnd()%9==0) { int j=(int)(rnd()%n); put2byte(a+co+2*j,(int)(rnd()%2000)); memcpy(b,a,U); }
    x=slow_c(a,src,U,co,n,cs); y=slow_p(b,src,U,co,n,cs); CK(x==y); if(x) CK(!memcmp(a,b,U));
  }
  printf("19 近道 %d回、壊れたページ %d回\n",hit,bad);
}
// 41：直した後と、変更の前
static size_t more_c(char*buffer,size_t fullsize,const char*post,int64_t postsize,int64_t sp,int v){
  if(v==3 && sp>0 && sp<(int64_t)fullsize && sp<postsize) fullsize=(size_t)sp;
  else if(postsize<=(int64_t)fullsize){ memcpy(buffer,post,(size_t)postsize); return (size_t)postsize; }
  memcpy(buffer,post,fullsize); return fullsize;
}
static void t41(void){ for(int r=0;r<20000;r++){ u8 p[64],a[64],b[64]; for(int i=0;i<64;i++){p[i]=(u8)rnd();a[i]=b[i]=(u8)rnd();}
  size_t n=rnd()%65,m=rnd()%65; int64_t s=(int64_t)(rnd()%80)-5;
  size_t x=more_c((char*)a,m,(char*)p,(int64_t)n,s,3); CK(x==l41_3_more(b,m,p,n,s)); CK(!memcmp(a,b,x));
  x=more_c((char*)a,m,(char*)p,(int64_t)n,s,1); CK(x==l41_1_more(b,m,p,n,s)); CK(!memcmp(a,b,x)); } }
// 53：実際の使い方と同じに、広げながら足す
static int xmlGrowCapacity(int c,int max){ int extra; if(c>=max) return -1; extra=(c+1)/2; if(c>max-extra) return max; return c+extra; }
static void t53(void){ for(int max=200;max<1000;max+=37) for(int v=1;v<3;v++){ size_t size=100,n=0; u8*b=malloc(size); int cs=100; int over=0;
  while(n<1200){ int g=0; if((int)n+1>=cs){ if(v==1) cs*=2; else { g=xmlGrowCapacity(cs,max); if(g<0) over=1; else cs=g; } }
    if(v==1){ size_t k=l53_1_grow(n,size); if(k){ b=realloc(b,k); size=k; } CK((int)size==cs); int ok=l53_1_add(b,size,n,(u8)n,max); n++; CK(ok==!((int)n>max)); if(!ok) break; }
    else { size_t k=l53_2_grow(n,size,max); CK((k>(size_t)max)==over); if(over) break; if(k){ b=realloc(b,k); size=k; } CK((int)size==cs); l53_2_add(b,size,n,(u8)n); n++; } }
  for(size_t i=0;i<n;i++) CK(b[i]==(u8)i); free(b); } }
static void t04(void){ static const uint64_t m[]={0x4000,0x40000,0x400000,0x10000,0x800,0x800000,0x1000000,0x2000000,0x10000000,0x8000001,0x4000000,0x40000000,0x20000000,0x80000000,2,0x80,0x400,0x1000,0x10ull<<32,0x20ull<<32,0x40ull<<32};
  for(int r=0;r<200000;r++){ uint64_t f=((uint64_t)rnd()<<32|rnd())&0x7fffffffffull,g=f; uint32_t op=998+rnd()%30; int on=(int)(rnd()%3)-1; bool k=l04_next_flags(op,on,&g,1);
    CK(k==(op>=1002&&op<=1022)); if(k){ if(on>0) f|=m[op-1002]; else if(!on) f&=~m[op-1002]; } CK(f==g); } }
static void t11(void){ for(int r=0;r<50000;r++){ char a[20],b[20]; int n=(int)(rnd()%19); for(int i=0;i<n;i++) a[i]=" \tab"[rnd()%4]; a[n]=0; memcpy(b,a,20);
  size_t len=strlen(a); while(len && ISBLANK(a[len-1])){ a[len-1]=0; len--; } CK(l11_trim_end((u8*)b,20,strlen(b))==len); CK(!strcmp(a,b));
  const char*w=a; while(*w&&ISBLANK(*w)) w++; CK(l11_skip_front((u8*)b)==(size_t)(w-a)); } }
static void t28(void){ for(int r=0;r<50000;r++){ char u[20],h[20],p[20],x[20],y[20]; int n=(int)(rnd()%19); for(int i=0;i<n;i++) u[i]="ab:/?#"[rnd()%6]; u[n]=0;
  const char*q=u; while(*q && !(*q=='/'||*q=='?'||*q=='#')) q++; size_t l=(size_t)(q-u); memcpy(h,u,l); h[l]=0; strcpy(p,q);
  CK(l28_split_host((u8*)x,20,(u8*)y,20,(u8*)u)==l); CK(!strcmp(h,x)); CK(!strcmp(p,y)); } }
// 33：元の判断の順のまま、値だけを返す形に写した物
static int kind_c(const u8*c,size_t avail,int terminate,int misc){ if(avail<1) return 0; if(c[0]!='<') return 1; if(!terminate&&avail<2) return 0; if(!misc&&c[1]=='/') return 2; if(c[1]=='?') return 3; if(c[1]=='!'){
  if(!terminate&&avail<3) return 0; if(c[2]=='-'){ if(!terminate&&avail<4) return 0; if(c[3]=='-') return 4; } else if(misc){ if(!terminate&&avail<9) return 0; if(!memcmp(c+2,"DOCTYPE",7)) return 6; }
  else if(c[2]=='['){ if(!terminate&&avail<9) return 0; if(!memcmp(c+2,"[CDATA[",7)) return 5; } } return 7; }
static void t33(void){ static const char*s[]={"<!DOCTYPE","<![CDATA[","<!--x","</a","<?x","<a","text","<!-x","<!DOCTYPX","<![CDATAx","<!x"}; long n=0;
  for(size_t i=0;i<sizeof s/sizeof*s;i++) for(size_t l=0;l<=strlen(s[i]);l++) for(int t=0;t<2;t++) for(int m=0;m<2;m++){ u8 b[16]={0}; memcpy(b,s[i],l); int x=kind_c(b,l,t,m),y=l33_next_kind(b,l,t,m); if(x!=y){ printf("33 違い [%.*s] terminate=%d misc=%d C=%d Pank=%d\n",(int)l,b,t,m,x,y); n++; } } CK(!n); }
int main(void){ t19(); t41(); t53(); t04(); t11(); t28(); t33(); puts("一致"); }
