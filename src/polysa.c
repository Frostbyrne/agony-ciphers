// Periodic polyalphabetic solver by simulated annealing with quadgram scoring.
// Modes: 0 Vigenere, 1 Beaufort, 2 Quagmire I (keyed PT alph), 3 Quagmire II (keyed CT alph), 4 Quagmire III (same keyed), 5 Quagmire IV (two keyed), 6 Porta
// usage: polysa quadgrams.f32 ct.txt mode period restarts iters seed
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float Q[26*26*26*26]; static unsigned long long rs;
static inline unsigned rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (unsigned)(rs>>11); }
static inline double U(void){ return (rnd()&0xFFFFFF)/16777216.0; }
int n,mode,per; int ct[2000],pt[2000];
typedef struct { int PA[26],CA[26],CAinv[26],k[64]; } K;
static void inv(K*x){ for(int i=0;i<26;i++) x->CAinv[x->CA[i]]=i; }
static void dec(const K*x){
  for(int i=0;i<n;i++){ int c=ct[i],k=x->k[i%per];
    if(mode==1){ pt[i]=(k-c+26)%26; }
    else if(mode==6){ // Porta: 13 alphabets, key pair index k%13; reciprocal
      int s=k/2; if(c<13) pt[i]=13+((c+s)%13); else pt[i]=((c-13-s)%13+13)%13; }
    else { int j=(x->CAinv[c]-k+26)%26; pt[i]=x->PA[j]; } } }
static double score(const K*x){ dec(x); double s=0; for(int i=0;i+3<n;i++) s+=Q[((pt[i]*26+pt[i+1])*26+pt[i+2])*26+pt[i+3]]; return s; }
static void randperm(int*a){ for(int i=0;i<26;i++) a[i]=i; for(int i=25;i>0;i--){int j=rnd()%(i+1);int t=a[i];a[i]=a[j];a[j]=t;} }
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); if(fread(Q,4,26*26*26*26,f)!=26*26*26*26) return 1; fclose(f);
  f=fopen(argv[2],"r"); int ch; while((ch=fgetc(f))!=EOF) if(ch>='A'&&ch<='Z') ct[n++]=ch-'A'; fclose(f);
  mode=atoi(argv[3]); per=atoi(argv[4]); int R=atoi(argv[5]),I=atoi(argv[6]); rs=strtoull(argv[7],0,10)*2654435761ULL+7;
  int keyedPA=(mode==2||mode==4||mode==5), keyedCA=(mode==3||mode==4||mode==5);
  K best; double G=-1e300;
  for(int r=0;r<R;r++){ K x; for(int i=0;i<26;i++){x.PA[i]=i;x.CA[i]=i;}
    if(keyedPA) randperm(x.PA); if(keyedCA){ if(mode==4) memcpy(x.CA,x.PA,sizeof x.PA); else randperm(x.CA);} inv(&x);
    for(int i=0;i<per;i++) x.k[i]=rnd()%26;
    double s=score(&x),T0=4.0; K cur=x;
    for(int it=0;it<I;it++){ K y=cur; int m=rnd()%3;
      if(m==0 || (!keyedPA&&!keyedCA)) y.k[rnd()%per]=rnd()%26;
      else { int a=rnd()%26,b=rnd()%26;
        if(keyedPA && (m==1 || !keyedCA)){ int t=y.PA[a];y.PA[a]=y.PA[b];y.PA[b]=t; if(mode==4) memcpy(y.CA,y.PA,sizeof y.PA); }
        else { int t=y.CA[a];y.CA[a]=y.CA[b];y.CA[b]=t; if(mode==4) memcpy(y.PA,y.CA,sizeof y.CA); }
        inv(&y); }
      double s2=score(&y),T=T0*(1.0-(double)it/I)+0.02;
      if(s2>=s || U()<exp((s2-s)/T)){ cur=y; s=s2; if(s>G){G=s;best=cur;} } } }
  dec(&best); printf("%.4f\t%.5f\t",G,G/(n-3)); for(int i=0;i<n;i++) putchar('A'+pt[i]); printf("\t"); for(int i=0;i<per;i++) putchar('A'+best.k[i]); printf("\n"); return 0; }
