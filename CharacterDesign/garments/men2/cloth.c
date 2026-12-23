// cloth.c: small position-based cloth solver (XPBD, small steps). Self-made for this project.
// Build: clang -O3 -ffast-math -shared -o work/libcloth.dylib cloth.c
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef double D; typedef int I;
static inline D dot(const D*a,const D*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static inline D clampd(D x,D a,D b){return x<a?a:(x>b?b:x);}
// ---- collider grid
typedef struct {I nx,ny,nz; D lo[3],c; I*start,*item; const D*V,*N; const I*F; I nf; const I*fg;} Grid;
static void grid_free(Grid*g){free(g->start);free(g->item);g->start=g->item=0;}
static D closest_tri(const D*p,const D*a,const D*b,const D*c,D*bc){
  D ab[3],ac[3],ap[3]; for(I k=0;k<3;k++){ab[k]=b[k]-a[k];ac[k]=c[k]-a[k];ap[k]=p[k]-a[k];}
  D d1=dot(ab,ap),d2=dot(ac,ap),v,w; 
  if(d1<=0&&d2<=0){v=0;w=0;goto e;}
  D bp[3]; for(I k=0;k<3;k++)bp[k]=p[k]-b[k]; D d3=dot(ab,bp),d4=dot(ac,bp); if(d3>=0&&d4<=d3){v=1;w=0;goto e;}
  D vc=d1*d4-d3*d2; if(vc<=0&&d1>=0&&d3<=0){v=d1/(d1-d3);w=0;goto e;}
  D cp[3]; for(I k=0;k<3;k++)cp[k]=p[k]-c[k]; D d5=dot(ab,cp),d6=dot(ac,cp); if(d6>=0&&d5<=d6){v=0;w=1;goto e;}
  D vb=d5*d2-d1*d6; if(vb<=0&&d2>=0&&d6<=0){v=0;w=d2/(d2-d6);goto e;}
  D va=d3*d6-d5*d4; if(va<=0&&(d4-d3)>=0&&(d5-d6)>=0){w=(d4-d3)/((d4-d3)+(d5-d6));v=1-w;goto e;}
  D den=1/(va+vb+vc); v=vb*den;w=vc*den;
  e:; bc[0]=1-v-w;bc[1]=v;bc[2]=w; D s=0; for(I k=0;k<3;k++){D q=a[k]+v*ab[k]+w*ac[k]-p[k]; s+=q*q;} return s;
}
static I grid_near(const Grid*g,const D*p,D rad,D*pt,D*n,I*face,D*bco,I mask){
  I a[3],b[3],dm[3]={g->nx,g->ny,g->nz}; for(I k=0;k<3;k++){a[k]=(I)floor((p[k]-rad-g->lo[k])/g->c);b[k]=(I)floor((p[k]+rad-g->lo[k])/g->c); if(a[k]<0)a[k]=0; if(b[k]>=dm[k])b[k]=dm[k]-1; if(a[k]>b[k])return 0;}
  D best=rad*rad,bc[3],bb[3]={0,0,0}; I bf=-1; size_t n_=(size_t)g->nx*g->ny*g->nz;
  for(I z=a[2];z<=b[2];z++)for(I y=a[1];y<=b[1];y++)for(I x=a[0];x<=b[0];x++){size_t id=((size_t)z*g->ny+y)*g->nx+x; I s=g->start[id],e=g->start[id+1];
    for(I i=s;i<e;i++){ if(g->fg&&!(g->fg[g->item[i]]&mask))continue; const I*f=g->F+3*g->item[i]; D d=closest_tri(p,g->V+3*f[0],g->V+3*f[1],g->V+3*f[2],bc); if(d<best){best=d;bf=g->item[i];memcpy(bb,bc,sizeof bc);}}}
  if(bf<0)return 0; const I*f=g->F+3*bf; D l=0; for(I k=0;k<3;k++){pt[k]=0;n[k]=0; for(I j=0;j<3;j++){pt[k]+=bb[j]*g->V[3*f[j]+k]; n[k]+=bb[j]*g->N[3*f[j]+k];} l+=n[k]*n[k];} l=1/sqrt(l+1e-20); for(I k=0;k<3;k++)n[k]*=l; if(face)*face=bf; if(bco)memcpy(bco,bb,sizeof bb); return 1;
}
static void build(Grid*g,const D*V,const D*N,I nv,const I*F,I nf,D c){ // counting sort, plain form
  D lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9}; for(I i=0;i<nf*3;i++)for(I k=0;k<3;k++){D q=V[3*F[i]+k]; if(q<lo[k])lo[k]=q; if(q>hi[k])hi[k]=q;}
  g->c=c; for(I k=0;k<3;k++)g->lo[k]=lo[k]-c*.5; g->nx=(I)((hi[0]-lo[0])/c)+2; g->ny=(I)((hi[1]-lo[1])/c)+2; g->nz=(I)((hi[2]-lo[2])/c)+2; g->V=V;g->N=N;g->F=F;g->nf=nf;
  size_t n=(size_t)g->nx*g->ny*g->nz; g->start=calloc(n+1,sizeof(I)); I*pos=0;
  for(I pass=0;pass<2;pass++){
    if(pass){for(size_t i=0;i<n;i++)g->start[i+1]+=g->start[i]; g->item=malloc(sizeof(I)*(g->start[n]+1)); pos=malloc(sizeof(I)*n); memcpy(pos,g->start,sizeof(I)*n);}
    for(I f=0;f<nf;f++){I a[3],b[3]; for(I k=0;k<3;k++){D m=1e9,M=-1e9; for(I j=0;j<3;j++){D q=V[3*F[3*f+j]+k]; if(q<m)m=q; if(q>M)M=q;} a[k]=(I)((m-g->lo[k])/c); b[k]=(I)((M-g->lo[k])/c);}
      for(I z=a[2];z<=b[2];z++)for(I y=a[1];y<=b[1];y++)for(I x=a[0];x<=b[0];x++){size_t id=((size_t)z*g->ny+y)*g->nx+x; if(!pass)g->start[id+1]++; else g->item[pos[id]++]=f;}}
  } free(pos);
}
// nearest point on a mesh for many points: pt, normal, face, barycentric, signed distance (nan = none in rad)
void nearest(I n,const D*x,const D*V,const D*N,I nv,const I*F,I nf,D rad,D*pt,D*nn,I*face,D*bc,D*sd){
  Grid g; g.fg=0; build(&g,V,N,nv,F,nf,.02); for(I i=0;i<n;i++){ if(!grid_near(&g,x+3*i,rad,pt+3*i,nn+3*i,face+i,bc+3*i,-1)){face[i]=-1;sd[i]=NAN;continue;} D d[3]={x[3*i]-pt[3*i],x[3*i+1]-pt[3*i+1],x[3*i+2]-pt[3*i+2]}; D s=dot(d,nn+3*i),l=sqrt(dot(d,d)); sd[i]=s<0?-l:l; } grid_free(&g);
}
// ---- one frame = nsub small steps
typedef struct { I n; D*x,*v; const D*w; I m; const I*tri; const D*Di,*area,*ks; /*ks: 3 stiffness per tri*/ I nb; const I*bi; const D*bk; /*4*/ const D*bs; /*s,stiff,rest*/ 
 I np; const I*pi; const D*pt,*pk; I ns; const I*si; const D*sr,*sk; I cnv; const D*cv0,*cv1,*cn; I cnf; const I*cf; const D*thick; D mu; D rself; const I*ex0,*ex1; D grav,damp,h; I nsub; D press; D*lift; const I*vg,*fg; /* contact groups: bits of each cloth point and each collider face */ } P;
void frame(P*p){
  I n=p->n; D*x=p->x,*v=p->v; const D*w=p->w; D h=p->h,h2=h*h; D*xp=malloc(sizeof(D)*3*n); D*cp=malloc(sizeof(D)*3*n),*cq=malloc(sizeof(D)*3*n); char*has=calloc(n,1); D*V=malloc(sizeof(D)*3*(p->cnv+1)); Grid g={0}; g.fg=p->vg?p->fg:0;
  I maxp=n*40,npair=0; I*pair=malloc(sizeof(I)*2*maxp);
  for(I s=0;s<p->nsub;s++){
    memcpy(xp,x,sizeof(D)*3*n);
    for(I i=0;i<n;i++){ if(w[i]==0)continue; v[3*i+2]-=p->grav*h; for(I k=0;k<3;k++)x[3*i+k]+=v[3*i+k]*h; }
    if(s%4==0){ // contacts
      if(p->cnf){ D t=(D)(s+4)/p->nsub; if(t>1)t=1; for(I i=0;i<3*p->cnv;i++)V[i]=p->cv0[i]+(p->cv1[i]-p->cv0[i])*t; grid_free(&g); build(&g,V,p->cn,p->cnv,p->cf,p->cnf,.02);
        for(I i=0;i<n;i++)has[i]=w[i]>0&&grid_near(&g,x+3*i,.03,cp+3*i,cq+3*i,0,0,p->vg?p->vg[i]:-1); }
      if(p->rself>0){ D c=p->rself*1.6; I H=1; while(H<2*n)H<<=1; I*hd=malloc(sizeof(I)*H),*nx=malloc(sizeof(I)*n); memset(hd,255,sizeof(I)*H); npair=0;
        #define HS(a,b,c_) ((((unsigned)(a)*73856093u)^((unsigned)(b)*19349663u)^((unsigned)(c_)*83492791u))&(H-1))
        for(I i=0;i<n;i++){ I a=(I)floor(x[3*i]/c),b=(I)floor(x[3*i+1]/c),d=(I)floor(x[3*i+2]/c);
          for(I A=a-1;A<=a+1;A++)for(I B=b-1;B<=b+1;B++)for(I C=d-1;C<=d+1;C++){ unsigned q=HS(A,B,C); for(I j=hd[q];j>=0;j=nx[j]){ if((I)floor(x[3*j]/c)!=A||(I)floor(x[3*j+1]/c)!=B||(I)floor(x[3*j+2]/c)!=C)continue; D e[3]={x[3*i]-x[3*j],x[3*i+1]-x[3*j+1],x[3*i+2]-x[3*j+2]}; if(dot(e,e)>c*c)continue; 
              I lo=p->ex0[i],hi=p->ex0[i+1],ex=0; while(lo<hi){I m=(lo+hi)/2; if(p->ex1[m]<j)lo=m+1; else hi=m;} if(lo<p->ex0[i+1]&&p->ex1[lo]==j)ex=1; if(!ex&&npair<maxp){pair[2*npair]=i;pair[2*npair+1]=j;npair++;} } }
          unsigned q=HS(a,b,d); nx[i]=hd[q]; hd[q]=i; } free(hd);free(nx); }
    }
    for(I i=0;i<p->ns;i++){ I a=p->si[2*i],b=p->si[2*i+1]; D e[3]={x[3*a]-x[3*b],x[3*a+1]-x[3*b+1],x[3*a+2]-x[3*b+2]}; D l=sqrt(dot(e,e))+1e-12,C=l-p->sr[i],W=w[a]+w[b]; if(W==0)continue; D q=-C/(W+1/(p->sk[i]*h2))/l; for(I k=0;k<3;k++){x[3*a+k]+=w[a]*q*e[k];x[3*b+k]-=w[b]*q*e[k];} }
    for(I i=0;i<p->nb;i++){ const I*b=p->bi+4*i; const D*K=p->bk+4*i; D c[3]={0,0,0},W=0; for(I j=0;j<4;j++){for(I k=0;k<3;k++)c[k]+=K[j]*x[3*b[j]+k]; W+=w[b[j]]*K[j]*K[j];} if(W==0)continue; D S=p->bs[3*i]; W=W*S*S+1/(p->bs[3*i+1]*h2); D r=1; if(p->bs[3*i+2]>0){D l=S*sqrt(dot(c,c))+1e-12; r=1-p->bs[3*i+2]/l; if(r<-3)r=-3;} for(I j=0;j<4;j++){D q=-w[b[j]]*S*S*K[j]*r/W; for(I k=0;k<3;k++)x[3*b[j]+k]+=q*c[k];} }
    for(I i=0;i<p->m;i++){ const I*t=p->tri+3*i; const D*d=p->Di+4*i; D*a=x+3*t[0],*b=x+3*t[1],*c=x+3*t[2]; D wa=w[t[0]],wb=w[t[1]],wc=w[t[2]]; 
      for(I q=0;q<3;q++){ D U[3],Vv[3]; for(I k=0;k<3;k++){D e=b[k]-a[k],f=c[k]-a[k]; U[k]=e*d[0]+f*d[2]; Vv[k]=e*d[1]+f*d[3];}
        D K=p->ks[3*i+q]*p->area[i]; if(K<=0)continue;
        if(q<2){ D*G=q?Vv:U; D l=sqrt(dot(G,G))+1e-12,C=l-1; if(C<0)K*=p->press; D gb=d[q],gc=d[2+q],ga=-gb-gc; D W=wa*ga*ga+wb*gb*gb+wc*gc*gc; if(W==0)continue; D L=-C/(W+1/(K*h2))/l; for(I k=0;k<3;k++){a[k]+=wa*ga*L*G[k];b[k]+=wb*gb*L*G[k];c[k]+=wc*gc*L*G[k];} }
        else { D C=dot(U,Vv); D g1[3],g2[3],g0[3]; for(I k=0;k<3;k++){g1[k]=d[0]*Vv[k]+d[1]*U[k]; g2[k]=d[2]*Vv[k]+d[3]*U[k]; g0[k]=-g1[k]-g2[k];} D W=wa*dot(g0,g0)+wb*dot(g1,g1)+wc*dot(g2,g2); if(W==0)continue; D L=-C/(W+1/(K*h2)); for(I k=0;k<3;k++){a[k]+=wa*L*g0[k];b[k]+=wb*L*g1[k];c[k]+=wc*L*g2[k];} } } }
    for(I i=0;i<p->np;i++){ I a=p->pi[i]; if(w[a]==0)continue; D q=1/(1+1/(p->pk[i]*w[a]*h2)); for(I k=0;k<3;k++)x[3*a+k]+=q*(p->pt[3*i+k]-x[3*a+k]); }
    for(I i=0;i<npair;i++){ I a=pair[2*i],b=pair[2*i+1]; D e[3]={x[3*a]-x[3*b],x[3*a+1]-x[3*b+1],x[3*a+2]-x[3*b+2]}; D l2=dot(e,e); if(l2>=p->rself*p->rself)continue; D W=w[a]+w[b]; if(W==0)continue; D l=sqrt(l2)+1e-12,q=(p->rself-l)/l/W; for(I k=0;k<3;k++){x[3*a+k]+=w[a]*q*e[k];x[3*b+k]-=w[b]*q*e[k];} 
      D dv[3]; D fr=.25; for(I k=0;k<3;k++)dv[k]=(x[3*a+k]-xp[3*a+k])-(x[3*b+k]-xp[3*b+k]); D dn=dot(dv,e)/(l*l); for(I k=0;k<3;k++){D tt=dv[k]-dn*e[k]; x[3*a+k]-=fr*w[a]/W*tt; x[3*b+k]+=fr*w[b]/W*tt;} }
    if(p->cnf)for(I i=0;i<n;i++)if(has[i]){ D e[3]; for(I k=0;k<3;k++)e[k]=x[3*i+k]-cp[3*i+k]; D s_=dot(e,cq+3*i); if(s_<p->thick[i]){ D pen=p->thick[i]-s_; if(pen>.004)pen=.004; for(I k=0;k<3;k++)x[3*i+k]+=pen*cq[3*i+k]; D dx[3],dn=0; for(I k=0;k<3;k++)dx[k]=x[3*i+k]-xp[3*i+k]; dn=dot(dx,cq+3*i); D t=0; for(I k=0;k<3;k++){dx[k]-=dn*cq[3*i+k]; t+=dx[k]*dx[k];} t=sqrt(t)+1e-15; D f=p->mu*pen/t; if(f>1)f=1; for(I k=0;k<3;k++)x[3*i+k]-=f*dx[k]; } }
    D dm=1-p->damp*h; if(dm<0)dm=0; D vm=1.5; for(I i=0;i<n;i++){ D l=0; for(I k=0;k<3;k++){v[3*i+k]=(x[3*i+k]-xp[3*i+k])/h*dm; l+=v[3*i+k]*v[3*i+k];} if(l>vm*vm){l=vm/sqrt(l); for(I k=0;k<3;k++)v[3*i+k]*=l;} }
  }
  if(g.start)grid_free(&g); free(xp);free(cp);free(cq);free(has);free(V);free(pair);
}
