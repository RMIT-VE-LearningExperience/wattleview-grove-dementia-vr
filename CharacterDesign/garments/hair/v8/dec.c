#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include "oodle2.h"
static uint64_t be(uint8_t*p,int n){uint64_t v=0;for(int i=0;i<n;i++)v=v<<8|p[i];return v;}
int main(int c,char**a){FILE*f=fopen(a[1],"rb");fseek(f,atol(a[2]),0);uint8_t h[64];fread(h,1,64,f);uint32_t n=be(h+12,4);uint64_t raw=be(h+16,8);uint64_t bs=1ull<<h[11];uint8_t*t=malloc(4*n);fread(t,4,n,f);FILE*o=fopen(a[3],"wb");uint8_t*d=malloc(bs+64),*s=malloc(bs*2);uint64_t left=raw;printf("bs %llu n %u raw %llu\n",bs,n,raw);
for(uint32_t i=0;i<n;i++){uint32_t z=be(t+4*i,4);uint64_t r=left<bs?left:bs;fread(s,1,z,f);if(z==r)fwrite(s,1,r,o);else{OO_SINTa g=OodleLZ_Decompress(s,z,d,r,OodleLZ_FuzzSafe_Yes,OodleLZ_CheckCRC_No,OodleLZ_Verbosity_None,0,0,0,0,0,0,OodleLZ_Decode_Unthreaded);if(g!=(OO_SINTa)r){printf("bad %u %lld\n",i,(long long)g);return 1;}fwrite(d,1,r,o);}left-=r;}fclose(o);puts("ok");}
