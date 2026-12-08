// Monoalphabetic substitution by simulated annealing (swap moves, linear cooling, restarts), English quadgrams.
// usage: monosa quadgrams.f32 ct_file(A-Z) restarts iters seed  -> score  score/q  plaintext  key(26 letters: PT for CT A..Z)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float Q[26*26*26*26]; static int n, ct[20000]; static unsigned long long rs;
static inline double U(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (rs>>11)*(1.0/9007199254740992.0); }
static double score(const int*k){ double s=0; int a=k[ct[0]],b=k[ct[1]],c=k[ct[2]];
  for(int i=3;i<n;i++){ int d=k[ct[i]]; s+=Q[((a*26+b)*26+c)*26+d]; a=b;b=c;c=d; } return s; }
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); if(!f||fread(Q,4,26*26*26*26,f)!=26*26*26*26) return 1; fclose(f);
  f=fopen(argv[2],"r"); int ch; while((ch=fgetc(f))!=EOF) if(ch>='A'&&ch<='Z'&&n<20000) ct[n++]=ch-'A'; fclose(f);
  if(n<4){ printf("-99\t-99\t\t\n"); return 0; }
  int R=atoi(argv[3]),I=atoi(argv[4]); rs=strtoull(argv[5],0,10)*2654435761ULL+0x9E3779B97F4A7C15ULL;
  int key[26],best[26]; double G=-1e300; double T0=0.6*sqrt(n)/4.0+0.4;   // temperature in log10 units of total score
  for(int r=0;r<R;r++){
    for(int i=0;i<26;i++) key[i]=i; for(int i=25;i>0;i--){ int j=(int)(U()*(i+1)); int t=key[i];key[i]=key[j];key[j]=t; }
    double cur=score(key), rb=cur; int kb[26]; memcpy(kb,key,sizeof key);
    for(int it=0;it<I;it++){
      double T=T0*(1.0-(double)it/I)+1e-3;
      int a=(int)(U()*26), b=(int)(U()*26); if(a==b) continue;
      int t=key[a]; key[a]=key[b]; key[b]=t; double v=score(key);
      if(v>=cur || U()<exp((v-cur)/T)){ cur=v; if(cur>rb){ rb=cur; memcpy(kb,key,sizeof key);} }
      else { t=key[a]; key[a]=key[b]; key[b]=t; }
    }
    if(rb>G){ G=rb; memcpy(best,kb,sizeof kb); }
  }
  printf("%.4f\t%.5f\t",G,G/(n-3)); for(int i=0;i<n;i++) putchar('A'+best[ct[i]]); printf("\t"); for(int i=0;i<26;i++) putchar('A'+best[i]); printf("\n"); return 0; }
