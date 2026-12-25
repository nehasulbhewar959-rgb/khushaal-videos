// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC kern.c -o kern.so -lm
#include <stdint.h>
#include <math.h>
#include <string.h>
static inline float cl(float x){return x<0?0:(x>1?1:x);}
static inline float ss(float x){x=cl(x);return x*x*(3-2*x);}
static inline uint8_t u8(float x){return x<0?0:(x>255?255:(uint8_t)(x+.5f));}
static inline float bil(const uint8_t*a,int W,int x,int y,float fx,float fy){
  const uint8_t*p=a+(long)y*W+x;float t=p[0]+(p[1]-p[0])*fx,b=p[W]+(p[W+1]-p[W])*fx;return t+(b-t)*fy;}
/* 2.5D relit illustration: depth parallax, moving light, stroke-by-stroke line reveal, paint reveal */
void illus(const uint8_t*tone,const uint8_t*line,const uint16_t*ord,const uint8_t*pord,const uint8_t*dep,const int8_t*nrm,const uint8_t*wm,const uint8_t*lut1,const uint8_t*lut2,
  int SW,int SH,const float*P,const uint8_t*lut,uint8_t*out,uint8_t*od,int W,int H){
  const float fx=P[0],fy=P[1],s=P[2],tx=P[3],ty=P[4],dz=P[5],p=P[6],pp=P[7],lx=P[8],ly=P[9],lz=P[10],amb=P[11],kd=P[12],em=P[13];
  const float fog=P[20],lkp=P[24],R2=P[26]*P[26],T=P[25];
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=0;y<H;y++){ uint8_t*o=out+(long)y*W*3; float Y=y-H*.5f;
    for(int x=0;x<W;x++,o+=3){ float X=x-W*.5f,d=.5f,u=0,v=0;
      for(int k=0;k<3;k++){ float sc=1.f/(s*(1+dz*(d-.5f))); u=fx+X*sc+tx*(d-.5f)*2; v=fy+Y*sc+ty*(d-.5f)*2;
        int iu=u<0?0:(u>SW-2?SW-2:(int)u),iv=v<0?0:(v>SH-2?SH-2:(int)v); d=dep[(long)iv*SW+iu]*(1/255.f);}
      float eu=u<SW-1-u?u:SW-1-u,ev=v<SH-1-v?v:SH-1-v,e=ss(eu/46.f+.15f)*ss(ev/60.f+.15f);
      if(u<0)u=0; if(v<0)v=0; if(u>SW-2.01f)u=SW-2.01f; if(v>SH-2.01f)v=SH-2.01f;
      int iu=(int)u,iv=(int)v; float fu=u-iu,fv=v-iv; long i=(long)iv*SW+iu;
      float t=bil(tone,SW,iu,iv,fu,fv)*(1/255.f), l=bil(line,SW,iu,iv,fu,fv)*(1/255.f);
      float oo=ord[i]*(1/65535.f), po=pord[i]*(1/255.f);
      float rl=cl((p-oo)*40.f), fr=(p-oo); fr=(fr>0&&fr<.05f)?(1-fr*20.f):0; float rp=ss((pp-po)*2.6f);
      float nx=nrm[i*3]*(1/127.f),ny=nrm[i*3+1]*(1/127.f),nz=nrm[i*3+2]*(1/127.f);
      float Lx=lx-u,Ly=ly-v,r2=Lx*Lx+Ly*Ly,inv=1.f/sqrtf(r2+lz*lz); float df=(nx*Lx+ny*Ly+nz*lz)*inv; if(df<0)df=0;
      float sh=amb+kd*df*R2/(R2+r2); float val=t*sh; if(t>.7f) val+=(t-.7f)*em;
      int q=(int)(val*1023.f); if(q>1023)q=1023; if(q<0)q=0; const uint8_t*c=lut+q*3; float cc[3]={c[0],c[1],c[2]}; if(wm){float w1=bil(wm,SW,iu,iv,fu,fv)*(1/255.f),w2=bil(wm+(long)SW*SH,SW,iu,iv,fu,fv)*(1/255.f); if(w1>0||w2>0){const uint8_t*a=lut1+q*3,*b=lut2+q*3; for(int k=0;k<3;k++){cc[k]+=(a[k]-cc[k])*w1; cc[k]+=(b[k]-cc[k])*w2;}}}
      float fg=fog*(1-d)*(.75f+.25f*sinf(u*.004f+T*.5f+sinf(v*.006f-T*.3f)*1.7f));
      float lk=l*rl*(1-(1-lkp)*rp)+fr*l*1.6f*p/(p+.02f);
      for(int k=0;k<3;k++){ float b=P[17+k],col=cc[k]; col+=(P[21+k]-col)*fg; col=b+(col-b)*rp*e; col+=P[14+k]*lk*e; o[k]=u8(col);} 
      od[(long)y*W+x]=(uint8_t)(d*255);
    }}}
/* premultiplied BGRA layer over image; if dep given, only where scene is farther than thr */
void over(uint8_t*im,const uint8_t*ly,int stride,const uint8_t*dep,float thr,float soft,float al,int W,int H){
  #pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++){uint8_t*o=im+(long)y*W*3;const uint8_t*l=ly+(long)y*stride;const uint8_t*d=dep?dep+(long)y*W:0;
    for(int x=0;x<W;x++,o+=3,l+=4){ if(!l[3])continue; float a=al; if(d)a*=1-ss((d[x]-thr+soft)/(2*soft)); if(a<=0)continue;
      float ia=1-l[3]*(1/255.f)*a; o[0]=u8(o[0]*ia+l[0]*a);o[1]=u8(o[1]*ia+l[1]*a);o[2]=u8(o[2]*ia+l[2]*a);} }}
/* soft particles n x (x,y,r,z,a,b,g,r) additive-ish; z nearness 0..255 tested against depth */
void parts(uint8_t*im,const uint8_t*dep,const float*F,int n,int W,int H){
  for(int i=0;i<n;i++){const float*f=F+i*8;float r=f[2];int x0=(int)(f[0]-r-1),x1=(int)(f[0]+r+2),y0=(int)(f[1]-r-1),y1=(int)(f[1]+r+2);
    if(x0<0)x0=0;if(y0<0)y0=0;if(x1>W)x1=W;if(y1>H)y1=H;
    for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){ if(dep&&dep[(long)y*W+x]>f[3])continue;
      float dx=x-f[0],dy=y-f[1],q=1-(dx*dx+dy*dy)/(r*r); if(q<=0)continue; q=q*q*f[4]; uint8_t*o=im+((long)y*W+x)*3;
      o[0]=u8(o[0]+(f[5]-o[0]*.55f)*q);o[1]=u8(o[1]+(f[6]-o[1]*.55f)*q);o[2]=u8(o[2]+(f[7]-o[2]*.55f)*q);} }}
/* vignette map u8 (255=1), text shadow u8, grain s8 tile, 3x256 lut */
void finish(uint8_t*im,const uint8_t*vig,const uint8_t*shd,const int8_t*gr,int gw,int gh,int gx,int gy,const uint8_t*lut,int W,int H){
  #pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++){uint8_t*o=im+(long)y*W*3;const int8_t*g=gr+((y+gy)%gh)*gw;
    for(int x=0;x<W;x++,o+=3){float m=vig[(long)y*W+x]*(1/255.f); if(shd)m*=1-shd[(long)y*W+x]*(.72f/255.f); int n=g[(x+gx)%gw];
      for(int k=0;k<3;k++){int q=(int)(lut[k*256+o[k]]*m)+n; o[k]=q<0?0:(q>255?255:q);} }}}
/* mask blend A->B with u8 mask */
void mixm(uint8_t*o,const uint8_t*a,const uint8_t*b,const uint8_t*m,int n){
  #pragma omp parallel for schedule(static)
  for(int i=0;i<n;i++){int q=m[i];for(int k=0;k<3;k++)o[i*3+k]=(a[i*3+k]*(255-q)+b[i*3+k]*q+127)/255;}}
