#define HOST_TEST
#include "loader.c"
int main(void){
 UF2_Block blocks[151];
 FILE *f=fopen("ATLAS-Voltmeter.uf2","rb");assert(f);
 int n=fread(blocks,512,151,f);fclose(f);
 assert(n>2 && n==blocks[0].numBlocks);
 WriteState w={0};
 uf2_init();
 #define send(i) uf2_write_block(0,(uint8_t*)&blocks[i],&w)
 blocks[0].familyID++;
 assert(send(0)==-1);blocks[0].familyID--;
 blocks[0].targetAddr=0;assert(send(0)==-2);blocks[0].targetAddr=START;
 assert(!rec.magic);w=(WriteState){0};
 for(int i=n-1;i>=0;i--){assert(!valid());assert(send(i)==512);}
 assert(good && valid());
 rec=(Record){0};w=(WriteState){0};good=false;
 blocks[0].data[0]^=1;
 assert(send(0)==512 && !valid());
 assert(send(0)==512 && w.numWritten==1);
 for(int i=1;i<n-1;i++)assert(send(i)==512);
 assert(send(n-1)==-2 && !valid() && w.aborted);
 puts("TinyUF2 mock flash PASS");
}
