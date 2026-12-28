#include <stdint.h>
#include <stdio.h>
extern uint64_t sum35(uint64_t *);
int main(void){
    uint64_t buf[14];
    while(fread(buf+1,8,13,stdin)==13){
        buf[0]=sum35(buf+1);
        if(fwrite(buf,8,14,stdout)!=14)return 2;
    }
    return ferror(stdin)!=0;
}
