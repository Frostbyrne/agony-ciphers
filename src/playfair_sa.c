// Playfair solver: simulated annealing over 5x5 key squares (I/J merged), quadgram scoring.
// usage: playfair_sa quadgrams.f32 ciphertext(A-Z, even length, no J) restarts iters seed
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float Q[26*26*26*26]; static unsigned long long rs;
static inline unsigned rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (unsigned)(rs>>11); }
static inline double U(void){ return (rnd()&0xFFFFFF)/16777216.0; }
int n; char ct[4000], pt[4000];
static void dec(const char*key){ int pos[26]; for(int i=0;i<25;i++) pos[key[i]-'A']=i;
  for(int i=0;i<n;i+=2){ int a=pos[ct[i]-'A'],b=pos[ct[i+1]-'A']; int ra=a/5,ca=a%5,rb=b/5,cb=b%5;
    if(ra==rb){ pt[i]=key[ra*5+(ca+4)%5]; pt[i+1]=key[rb*5+(cb+4)%5]; }
    else if(ca==cb){ pt[i]=key[((ra+4)%5)*5+ca]; pt[i+1]=key[((rb+4)%5)*5+cb]; }
    else { pt[i]=key[ra*5+cb]; pt[i+1]=key[rb*5+ca]; } } }
static double score(const char*key){ dec(key); double s=0; for(int i=0;i+3<n;i++){ int a=pt[i]-'A',b=pt[i+1]-'A',c=pt[i+2]-'A',d=pt[i+3]-'A'; s+=Q[((a*26+b)*26+c)*26+d]; } return s; }
static void mutate(char*k){ int r=rnd()%50; char t[25]; memcpy(t,k,25);
  if(r<44){ int a=rnd()%25,b=rnd()%25; char x=k[a];k[a]=k[b];k[b]=x; }
  else if(r<46){ int a=rnd()%5,b=rnd()%5; for(int j=0;j<5;j++){ k[a*5+j]=t[b*5+j]; k[b*5+j]=t[a*5+j]; } }
  else if(r<48){ int a=rnd()%5,b=rnd()%5; for(int j=0;j<5;j++){ k[j*5+a]=t[j*5+b]; k[j*5+b]=t[j*5+a]; } }
  else if(r<49){ for(int i=0;i<25;i++) k[i]=t[24-i]; }
  else { for(int i=0;i<5;i++) for(int j=0;j<5;j++) k[i*5+j]=t[(4-i)*5+j]; } }
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); if(fread(Q,4,26*26*26*26,f)!=26*26*26*26) return 1; fclose(f);
  f=fopen(argv[2],"r"); int ch; while((ch=fgetc(f))!=EOF){ if(ch>='A'&&ch<='Z'){ ct[n++]=(ch=='J'?'I':ch);} } fclose(f); if(n%2) n--;
  int R=atoi(argv[3]),I=atoi(argv[4]); rs=strtoull(argv[5],0,10)*2654435761ULL+1;
  char best[26]="",key[26],cur[26]; double G=-1e300;
  const char*al="ABCDEFGHIKLMNOPQRSTUVWXYZ";
  for(int r=0;r<R;r++){ memcpy(key,al,25); for(int i=24;i>0;i--){int j=rnd()%(i+1);char t=key[i];key[i]=key[j];key[j]=t;}
    double s=score(key),T=10.0; memcpy(cur,key,25);
    for(int it=0;it<I;it++){ char k2[26]; memcpy(k2,cur,25); mutate(k2); double s2=score(k2);
      if(s2>s || U()<exp((s2-s)/T)){ memcpy(cur,k2,25); s=s2; if(s>G){G=s; memcpy(best,cur,25);} }
      T=10.0*(1.0-(double)it/I)+0.05; } }
  best[25]=0; dec(best); pt[n]=0; printf("%.4f\t%.5f\t%s\t%s\n",G,G/(n-3),best,pt); return 0; }
