// z-buffered triangle rasterizer: side view (screen x = model z, screen y = -model y), textured by UV (nearest).
// args: P.bin I.bin UV.bin tex.raw texW texH out.raw S W H near(1: camera at +x, -1: at -x)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(int c,char**v){
 FILE*f; long nv,ni;
 f=fopen(v[1],"rb");fseek(f,0,2);nv=ftell(f)/12;rewind(f);float*P=malloc(nv*12);fread(P,12,nv,f);fclose(f);
 f=fopen(v[2],"rb");fseek(f,0,2);ni=ftell(f)/24;rewind(f);long long*I=malloc(ni*24);fread(I,24,ni,f);fclose(f);
 f=fopen(v[3],"rb");float*UV=malloc(nv*8);fread(UV,8,nv,f);fclose(f);
 int tw=atoi(v[5]),th=atoi(v[6]);unsigned char*T=malloc((long)tw*th*3);f=fopen(v[4],"rb");fread(T,1,(long)tw*th*3,f);fclose(f);
 float S=atof(v[8]);int W=atoi(v[9]),H=atoi(v[10]);float sd=atof(v[11]);
 float zmin=1e9,ymax=-1e9;for(long i=0;i<nv;i++){if(P[i*3+2]<zmin)zmin=P[i*3+2];if(P[i*3+1]>ymax)ymax=P[i*3+1];}
 float*Z=malloc((long)W*H*4);unsigned char*O=calloc((long)W*H*4,1);for(long i=0;i<(long)W*H;i++)Z[i]=-1e9;
 float*sx=malloc(nv*4),*sy=malloc(nv*4),*dp=malloc(nv*4);
 for(long i=0;i<nv;i++){sx[i]=(P[i*3+2]-zmin)*S+20;sy[i]=(ymax-P[i*3+1])*S+20;dp[i]=sd*P[i*3];}
 for(long t=0;t<ni;t++){long a=I[t*3],b=I[t*3+1],cc=I[t*3+2];
  float x0=sx[a],y0=sy[a],x1=sx[b],y1=sy[b],x2=sx[cc],y2=sy[cc];
  float ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(ar)<1e-9)continue;
  int mnx=(int)floorf(fminf(x0,fminf(x1,x2))),mxx=(int)ceilf(fmaxf(x0,fmaxf(x1,x2)));
  int mny=(int)floorf(fminf(y0,fminf(y1,y2))),mxy=(int)ceilf(fmaxf(y0,fmaxf(y1,y2)));
  if(mnx<0)mnx=0;if(mny<0)mny=0;if(mxx>=W)mxx=W-1;if(mxy>=H)mxy=H-1;
  for(int y=mny;y<=mxy;y++)for(int x=mnx;x<=mxx;x++){float px=x+.5f,py=y+.5f;
   float w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))/ar,w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))/ar,w2=1-w0-w1;
   if(w0<0||w1<0||w2<0)continue;float d=w0*dp[a]+w1*dp[b]+w2*dp[cc];long k=(long)y*W+x;if(d<=Z[k])continue;Z[k]=d;
   float u=w0*UV[a*2]+w1*UV[b*2]+w2*UV[cc*2],vv=w0*UV[a*2+1]+w1*UV[b*2+1]+w2*UV[cc*2+1];
   int tx=(int)(u*tw),ty=(int)(vv*th);if(tx<0)tx=0;if(tx>=tw)tx=tw-1;if(ty<0)ty=0;if(ty>=th)ty=th-1;
   unsigned char*s=T+((long)ty*tw+tx)*3;O[k*4]=s[0];O[k*4+1]=s[1];O[k*4+2]=s[2];O[k*4+3]=255;}}
 f=fopen(v[7],"wb");fwrite(O,1,(long)W*H*4,f);fclose(f);return 0;}
