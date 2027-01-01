"""Procedural modelling + texture baking. Units cm, y up, camera side = -z."""
import numpy as np, trimesh
from scipy.spatial import ConvexHull, HalfspaceIntersection, cKDTree
from scipy.ndimage import distance_transform_edt
from PIL import Image, ImageDraw, ImageFont
rng=np.random.default_rng(7)
norm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
_H=rng.random((64,64,64))
def noise(p,f=1.,o=4):
    p=np.asarray(p,float)*f+100.;s=0;a=.5;t=0
    for _ in range(o):
        i=np.floor(p).astype(int);w=p-i;w=w*w*(3-2*w);v=0
        for dx in(0,1):
            for dy in(0,1):
                for dz in(0,1): v=v+_H[(i[...,0]+dx)&63,(i[...,1]+dy)&63,(i[...,2]+dz)&63]*np.where(dx,w[...,0],1-w[...,0])*np.where(dy,w[...,1],1-w[...,1])*np.where(dz,w[...,2],1-w[...,2])
        s=s+a*v;t+=a;a*=.5;p=p*2.03+17.1
    return s/t
def lerp(a,b,t): return np.asarray(a)*(1-t[...,None])+np.asarray(b)*t[...,None]
def step(x,e0,e1): t=np.clip((x-e0)/(e1-e0),0,1);return t*t*(3-2*t)
def rot(ax=0,ay=0,az=0):
    a,b,c=np.radians([ax,ay,az]);X=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]);Y=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]]);Z=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]]);return Y@X@Z
def spline(pts,n=8):
    p=np.asarray(pts,float);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        for t in np.arange(n)/n: o.append(.5*((2*q[i])+(q[i+1]-q[i-1])*t+(2*q[i-1]-5*q[i]+4*q[i+1]-q[i+2])*t*t+(3*q[i]-q[i-1]-3*q[i+1]+q[i+2])*t**3))
    o.append(p[-1]);o=np.array(o);o[:,0]=np.maximum(o[:,0],0) if o.shape[1]==2 else o[:,0];return o
class Model:
    def __init__(s): s.parts=[]          # dict P N uv tri mat w h imp (P local copy Q for painting)
    def add(s,P,N,uv,tri,mat,w,h,M=None,t=(0,0,0),imp=1.,gem=None):
        M=np.eye(3) if M is None else M;Q=np.asarray(P,float);W=Q@M.T+np.array(t,float);n=norm(np.asarray(N,float)@M.T);tri=np.asarray(tri)
        c=np.cross(W[tri[:,1]]-W[tri[:,0]],W[tri[:,2]]-W[tri[:,0]]);ok=np.linalg.norm(c,axis=1)>1e-9;tri=tri[ok];c=c[ok];f=(c*n[tri].mean(1)).sum(1)<0;tri=tri.copy();tri[f]=tri[f][:,::-1]
        s.parts.append(dict(P=W,N=n,Q=Q,uv=np.asarray(uv,float),tri=tri,mat=mat,w=w,h=h,imp=imp,gem=gem))
    def grid(s,P,mat,closed_u=False,flip=False,N=None,**k):
        P=np.asarray(P,float);R,C=P.shape[:2]
        if N is None:
            du=np.empty_like(P);dv=np.gradient(P,axis=0) if R>1 else P*0
            if closed_u: q=P[:,:-1];d=(np.roll(q,-1,1)-np.roll(q,1,1));du[:,:-1]=d;du[:,-1]=d[:,0]
            else: du=np.gradient(P,axis=1)
            N=np.cross(dv,du);L=np.linalg.norm(N,axis=-1);bad=L<1e-9
            for r in range(R):
                if bad[r].any(): rr=r+1 if r<R//2 else r-1;N[r]=norm(N[rr]).mean(0) if np.ptp(P[r],axis=0).max()<1e-9 else N[rr]
            N=norm(N)
            if flip:N=-N
        u,v=np.meshgrid(np.linspace(0,1,C),np.linspace(0,1,R));i=np.arange((R-1)*C).reshape(R-1,C)[:,:-1].ravel()
        tri=np.concatenate([np.stack([i,i+1,i+C],1),np.stack([i+1,i+C+1,i+C],1)])
        w=np.linalg.norm(np.diff(P,axis=1),axis=-1).sum(1).max();h=np.linalg.norm(np.diff(P,axis=0),axis=-1).sum(0).max()
        s.add(P.reshape(-1,3),N.reshape(-1,3),np.stack([u,v],-1).reshape(-1,2),tri,mat,w,h,**k)
    def lathe(s,curves,mat,seg=48,**k):
        a=np.linspace(0,2*np.pi,seg+1);a[-1]=a[0]+2*np.pi
        for c in curves:
            c=np.asarray(c,float);d=np.gradient(c,axis=0);n=norm(np.stack([d[:,1],-d[:,0]],1))
            ca,sa=np.cos(a),np.sin(a);P=np.stack([c[:,:1]*ca,np.repeat(c[:,1:],len(a),1),c[:,:1]*sa],-1);N=np.stack([n[:,:1]*ca,np.repeat(n[:,1:],len(a),1),n[:,:1]*sa],-1)
            s.grid(P,mat,N=N,**k)
    def cyl(s,r,y0,y1,mat,seg=32,bev=.0,side=None,**k):
        b=bev or min(r,(y1-y0))*.08
        s.lathe([[(0,y0),(r-b,y0)]],mat,seg,**k);s.lathe([[(r-b,y0),(r-.3*b,y0+.3*b),(r,y0+b)]],mat,seg,**k);s.lathe([[(r,y0+b),(r,y1-b)]],side or mat,seg,**k);s.lathe([[(r,y1-b),(r-.3*b,y1-.3*b),(r-b,y1)]],mat,seg,**k);s.lathe([[(r-b,y1),(0,y1)]],mat,seg,**k)
    def sphere(s,r,mat,seg=24,**k):
        t=np.linspace(-np.pi/2,np.pi/2,seg//2+1);s.lathe([np.stack([np.maximum(r*np.cos(t),0),r*np.sin(t)],1)],mat,seg,**k)
    def tube(s,path,r,mat,seg=12,closed=False,**k):
        p=np.asarray(path,float);n=len(p);T=norm(np.roll(p,-1,0)-np.roll(p,1,0)) if closed else norm(np.gradient(p,axis=0))
        ref=norm(np.cross(p-p.mean(0),np.roll(p-p.mean(0),-1,0)).sum(0)) if closed else np.eye(3)[[2,0,1]][np.abs(T@np.eye(3)[[2,0,1]].T).max(0).argmin()]
        A=norm(np.cross(T,ref));B=np.cross(T,A);R=np.broadcast_to(np.asarray(r,float),(n,)) if np.ndim(r)<2 else None;a=np.linspace(0,2*np.pi,seg+1)
        rx,ry=(R,R) if R is not None else np.asarray(r).T
        N=np.cos(a)[None,:,None]*A[:,None]/1+np.sin(a)[None,:,None]*B[:,None];P=p[:,None]+np.cos(a)[None,:,None]*A[:,None]*np.reshape(rx,(-1,1,1))+np.sin(a)[None,:,None]*B[:,None]*np.reshape(ry,(-1,1,1))
        if closed:P=np.concatenate([P,P[:1]]);N=np.concatenate([N,N[:1]])
        s.grid(P,mat,N=N,**k)
        if not closed:
            for e,sg in((0,-1),(-1,1)): c=P[e];s.add(np.vstack([c,c.mean(0)]),np.tile(T[e]*sg,(len(c)+1,1)),np.vstack([np.stack([.5+.5*np.cos(a),.5+.5*np.sin(a)],1),[[.5,.5]]]),[[i,i+1,len(c)] for i in range(len(c)-1)],mat,2*rx[e],2*ry[e],**k)
    def torus(s,R,r,mat,seg=56,sub=12,**k): a=np.arange(seg)/seg*2*np.pi;s.tube(np.stack([R*np.cos(a),0*a,R*np.sin(a)],1),r,mat,sub,True,**k)
    def hull(s,pts,mat,gem=None,**k):
        pts=np.unique(np.round(np.asarray(pts,float),6),axis=0);h=ConvexHull(pts);eq=h.equations;seen=[]
        for e in eq:
            if any(np.abs(e-q).max()<1e-4 for q in seen):continue
            seen.append(e)
        G=dict(N=np.array(seen)[:,:3],D=-np.array(seen)[:,3],**gem) if gem else None
        for e in seen:
            n=e[:3];f=pts[np.abs(pts@n+e[3])<1e-4];c=f.mean(0);r=f-c;E=np.linalg.svd(r)[2];u=norm(E[0]-n*(E[0]@n));w=np.cross(n,u);f=f[np.argsort(np.arctan2(r@w,r@u))];xy=np.stack([(f-c)@u,(f-c)@w],1);lo,hi=xy.min(0),xy.max(0);sz=np.maximum(hi-lo,1e-6)
            s.add(f,np.tile(n,(len(f),1)),(xy-lo)/sz,[[0,i,i+1] for i in range(1,len(f)-1)],mat,*sz,gem=G,**k)
    def box(s,sx,sy,sz,mat,b=.08,**k):
        h=np.array([sx,sy,sz])/2;p=[]
        for x in(-1,1):
            for y in(-1,1):
                for z in(-1,1):
                    for i in range(3): q=h-b;q[i]=h[i];p.append(q*[x,y,z])
        s.hull(p,mat,**k)
    def prism(s,poly,y0,y1,mat,center=(0,0),side=None,**k):   # star-shaped polygon in xz
        p=np.asarray(poly,float);n=len(p);lo,hi=p.min(0),p.max(0)
        for y,sg in((y0,-1),(y1,1)):
            q=np.vstack([p,[center]]);s.add(np.stack([q[:,0],np.full(n+1,y),q[:,1]],1),np.tile([0,sg,0],(n+1,1)),(q-lo)/(hi-lo),[[i,(i+1)%n,n] for i in range(n)],mat,*(hi-lo),**k)
        cen=np.asarray(center)
        for i in range(n):
            a,b=p[i],p[(i+1)%n];d=b-a;nn=np.array([d[1],0,-d[0]]);nn=nn if nn[[0,2]]@((a+b)/2-cen)>0 else -nn
            s.add([[a[0],y0,a[1]],[b[0],y0,b[1]],[b[0],y1,b[1]],[a[0],y1,a[1]]],np.tile(nn,(4,1)),[[0,0],[1,0],[1,1],[0,1]],[[0,1,2],[0,2,3]],side or mat,np.linalg.norm(d),y1-y0,**k)
    def cut(s,r,h,col,mat=None,n=8,ex=1.,**k):                # faceted gem, table up, girdle at y=0
        pl=[(0,1,0,h*.38),(0,-1,0,h*.9)]
        for i in range(n):
            for off,c,lst in((0,1,((90,0),(42,.0),(-43,0))),(.5,.985,((30,.10),(-50,.04)))):
                a=(i+off)*2*np.pi/n
                for tl,ins in lst:
                    t=np.radians(abs(tl));sg=np.sign(tl);nv=np.array([np.cos(a)*np.sin(t),sg*np.cos(t),np.sin(a)*np.sin(t)]) if tl!=90 else np.array([np.cos(a),0,np.sin(a)]);p=np.array([np.cos(a)*r*(c-ins),sg*(h*.04+ins*h*.9),np.sin(a)*r*(c-ins)]) if tl!=90 else np.array([np.cos(a)*r,0,np.sin(a)*r]);pl.append((*nv,nv@p))
        pl=np.array(pl);V=HalfspaceIntersection(np.c_[pl[:,:3],-pl[:,3]],np.zeros(3)).intersections*[ex,1,1];s.hull(V,mat or gemmat,gem=dict(col=np.array(col)),**k)
def env(d):
    x,y,z=d.T;e=.10+.3*np.clip(y,0,1)
    for L,sh,i in(((.5,.75,-.5),50,5),((-.7,.7,-.2),40,3.5),((.1,.6,.8),30,2.5),((.2,.2,-.95),25,1.6),((-.5,-.6,.6),12,.9)): L=np.array(L)/np.linalg.norm(L);e=e+i*np.clip(d@L,0,1)**sh
    return e
def gemmat(c):
    G=c['gem'];N,D=G['N'],G['D'];p=c['Q']-c['NQ']*1e-6;n=c['NQ'][0];ab=G['col'];sc=np.abs(D).mean();look=c['eyeQ'] if c['eyeQ']@n>.25 else n
    dd=np.broadcast_to(-look,p.shape);ci=-(dd@n);e=1/1.76;dr=e*dd+(e*ci-np.sqrt(1-e*e*(1-ci*ci)))[:,None]*n;T=np.ones_like(p);out=np.zeros_like(p);tint=np.exp(-ab*1.1)
    for _ in range(9):
        nd=dr@N.T;t=np.where(nd>1e-9,(D-p@N.T)/np.where(nd>1e-9,nd,1),1e9);t=np.where(t<1e-7,np.where(nd>1e-6,1e-7,1e9),t);k=t.argmin(1);L=t.min(1);p=p+dr*L[:,None];T=T*np.exp(-ab*(L/sc*.55)[:,None]);n2=N[k];cc=(dr*n2).sum(1);s2=1.76**2*(1-cc*cc);ct=np.sqrt(np.clip(1-s2,0,1));F=np.where(s2>1,1,.075+.925*(1-ct)**5);ex=1.76*dr+(ct-1.76*cc)[:,None]*n2;out+=T*((1-F)*env(ex))[:,None]*tint;T=T*F[:,None];dr=dr-2*cc[:,None]*n2
    return np.clip(1-np.exp(-2.6*(out+.09*tint)),0,1)**(1/2.2),.9,.95
def text(lines,size,W=512,H=256,font='DejaVuSans-Bold'):
    W,H=W*3,H*3                                                  # drawn large so print stays crisp
    im=Image.new('L',(W,H));d=ImageDraw.Draw(im)
    import glob;f=(glob.glob(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),font+'.ttf')) or glob.glob(f'/usr/share/fonts/**/{font}.ttf',recursive=True) or glob.glob('/usr/share/fonts/**/*Bold*.ttf',recursive=True))[0]
    for (x,y,t,s) in lines: d.text((x*W,y*H),t,255,ImageFont.truetype(f,int(s*H)),anchor='mm')
    return np.asarray(im)/255.
def sample(img,x,y):
    H,W=img.shape;ok=(x>=0)&(x<1)&(y>=0)&(y<1);X,Y=np.clip(x*W-.5,0,W-1.001),np.clip(y*H-.5,0,H-1.001);i,j=X.astype(int),Y.astype(int);a,b=X-i,Y-j;return np.where(ok,(img[j,i]*(1-a)+img[j,i+1]*a)*(1-b)+(img[j+1,i]*(1-a)+img[j+1,i+1]*a)*b,0)
def frame(n):                                                    # smooth tangent frame, only singular straight down
    x,y,z=n[...,0],np.maximum(n[...,1],-.9999),n[...,2];a=1/(1+y);T=norm(np.stack([1-x*x*a,-x,-x*z*a],-1));return T,-np.cross(n,T)
def bake(m,eye,S=1024,aoK=20):
    F=m.parts
    def pack(k):
        o=sorted(range(len(F)),key=lambda i:-F[i]['h']*F[i]['imp']);x=y=sh=0;r={}
        for i in o:
            w,h=[int(np.clip(F[i][a]*F[i]['imp']*k,4,S-8))+6 for a in'wh']
            if x+w>S:x=0;y+=sh;sh=0
            r[i]=(x,y,w,h);x+=w;sh=max(sh,h)
            if y+sh>S:return None
        return r
    lo,hi=.01,3000.
    for _ in range(40):
        mid=np.sqrt(lo*hi)
        if pack(mid):lo=mid
        else:hi=mid
    R=pack(lo);pos=np.zeros((S,S,3));nr=np.zeros((S,S,3));Q=np.zeros((S,S,3));uvm=np.zeros((S,S,2));pid=np.full((S,S),-1);VP=[];VN=[];VU=[];TR=[];b=0
    for i,f in enumerate(F):
        x,y,w,h=R[i];px=f['uv']*[w-6,h-6]+[x+3,y+3];VP.append(f['P']);VN.append(f['N']);VU.append(px/S);TR.append(f['tri']+b);b+=len(px)
        for t in f['tri']:
            q=px[t];x0,y0=np.maximum(np.floor(q.min(0)-1).astype(int),0);x1,y1=np.minimum(np.ceil(q.max(0)+1).astype(int),S-1);X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));cx,cy=X+.5,Y+.5
            d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
            if abs(d)<1e-9:continue
            l0=((q[1,1]-q[2,1])*(cx-q[2,0])+(q[2,0]-q[1,0])*(cy-q[2,1]))/d;l1=((q[2,1]-q[0,1])*(cx-q[2,0])+(q[0,0]-q[2,0])*(cy-q[2,1]))/d;l2=1-l0-l1;k=(np.minimum(np.minimum(l0,l1),l2)>=-1e-3)
            if not k.any():continue
            L=np.stack([l0,l1,l2],-1)[k];yy,xx=Y[k],X[k];pos[yy,xx]=L@f['P'][t];nr[yy,xx]=L@f['N'][t];Q[yy,xx]=L@f['Q'][t];uvm[yy,xx]=L@f['uv'][t];pid[yy,xx]=i
    VP=np.vstack(VP);VN=np.vstack(VN);VU=np.vstack(VU);TR=np.vstack(TR);k=pid>=0;nr=norm(nr);size=np.ptp(VP,axis=0).max()
    tm=trimesh.Trimesh(VP,TR,process=False);from trimesh.ray.ray_pyembree import RayMeshIntersector;rt=RayMeshIntersector(tm)
    o=pos[k]+nr[k]*size*2e-3;n=nr[k];occ=np.zeros(len(o));g=np.random.default_rng(1)
    for _ in range(aoK): r=norm(norm(g.normal(size=o.shape))+n*1.001);occ+=rt.intersects_any(o,r)
    ao=np.ones((S,S));ao[k]=1-occ/aoK
    from scipy.ndimage import gaussian_filter;sg_=1.2*max(1,S/1024);w=gaussian_filter(k*1.,sg_);ao=np.where(k,gaussian_filter(ao*k,sg_)/np.maximum(w,1e-6),1)
    D=np.zeros((S,S,4));G=np.zeros((S,S));HM=np.zeros((S,S));hasH=False
    for i,f in enumerate(F):
        q=pid==i
        if not q.any():continue
        A=np.linalg.lstsq(f['Q']-f['Q'].mean(0),f['P']-f['P'].mean(0),rcond=None)[0].T;c=dict(P=pos[q],N=nr[q],Q=Q[q],u=uvm[q][:,0],v=uvm[q][:,1],ao=ao[q],gem=f['gem'])
        if f['gem']:
            t=f['tri'][0];a=f['Q'];nq=norm(np.cross(a[t[1]]-a[t[0]],a[t[2]]-a[t[0]]));nq=nq if nq@(a.mean(0)-0)>0 else -nq;c['NQ']=np.tile(f['gem']['N'][np.argmax(f['gem']['N']@nq)],(q.sum(),1));M=f['M'] if 'M' in f else None
            c['eyeQ']=norm(eye@f['Mx']) if 'Mx' in f else eye
        c.update(w=f['w'],h=f['h']);_r=f['mat'](c);col,gl,sp=_r[:3]
        if len(_r)>3:HM[q]=_r[3];hasH=True
        col=np.asarray(col)*np.ones((q.sum(),3));sh=.35+.65*ao[q] if not f['gem'] else .7+.3*ao[q]
        D[q,:3]=np.clip(col*sh[:,None],0,1);D[q,3]=gl;G[q]=sp*(.4+.6*ao[q])
    NT=None
    if hasH:                                                     # surface depth -> tangent normal map
        def dif(a,ax):
            f1,b1=np.roll(a,-1,ax),np.roll(a,1,ax);sf=np.roll(pid,-1,ax)==pid;sb=np.roll(pid,1,ax)==pid
            if a.ndim==3:sf,sb=sf[...,None],sb[...,None]
            return np.where(sf,f1-a,0)+np.where(sb,a-b1,0),sf*1.+sb*1.
        hx,cx_=dif(HM,1);hy,cy_=dif(HM,0);px_,c1=dif(pos,1);py_,c2=dif(pos,0);hx/=np.maximum(cx_,1);hy/=np.maximum(cy_,1);px_/=np.maximum(c1,1);py_/=np.maximum(c2,1)
        det=(nr*np.cross(px_,py_)).sum(-1);g_=(np.cross(py_,nr)*hx[...,None]+np.cross(nr,px_)*hy[...,None])*np.sign(det)[...,None]/np.maximum(np.abs(det),1e-12)[...,None];L=np.linalg.norm(g_,axis=-1,keepdims=True);g_=g_*np.minimum(1,1.1/np.maximum(L,1e-9));nn=norm(nr-np.where(k[...,None],g_,0))
        T_,B_=frame(nr);NT=np.stack([(nn*T_).sum(-1),(nn*B_).sum(-1)],-1)
    ix=distance_transform_edt(~k,return_distances=False,return_indices=True);D=D[ix[0],ix[1]];G=G[ix[0],ix[1]]
    o=dict(P=VP,N=VN,uv=VU,tri=TR,D=D,G=np.clip(G,0,1))
    if hasH:o['NT']=NT[ix[0],ix[1]]
    return o
_a=Model.add
def add(s,P,N,uv,tri,mat,w,h,M=None,t=(0,0,0),imp=1.,gem=None): _a(s,P,N,uv,tri,mat,w,h,M,t,imp,gem);s.parts[-1]['Mx']=np.eye(3) if M is None else M
Model.add=add
def render(b,R,W=360,bg=(.24,.05,.05)):
    P=b['P'];c=(P.min(0)+P.max(0))/2;p=(P-c)@R.T;n=b['N']@R.T;s=.46*W/np.abs(p[:,:2]).max();im=np.ones((W,W,3))*bg;z=np.full((W,W),1e9);S=b['D'].shape[0];l=norm(np.array([-.45,.65,-.65]));h=norm(l+[0,0,-1])
    for t in b['tri']:
        q=p[t]
        if np.cross(q[1]-q[0],q[2]-q[0])[2]>=0:continue
        x=W/2+q[:,0]*s;y=W/2-q[:,1]*s;X,Y=np.meshgrid(np.arange(max(0,int(x.min())),min(W,int(x.max())+2)),np.arange(max(0,int(y.min())),min(W,int(y.max())+2)));d=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(d)<1e-9:continue
        l0=((y[1]-y[2])*(X-x[2])+(x[2]-x[1])*(Y-y[2]))/d;l1=((y[2]-y[0])*(X-x[2])+(x[0]-x[2])*(Y-y[2]))/d;l2=1-l0-l1;Z=l0*q[0,2]+l1*q[1,2]+l2*q[2,2];m=(np.minimum(np.minimum(l0,l1),l2)>=-1e-4)&(Z<z[Y,X])
        if not m.any():continue
        L=np.stack([l0,l1,l2],-1)[m];nn=norm(L@n[t]);uv=L@b['uv'][t];i,j=np.clip((uv[:,1]*S).astype(int),0,S-1),np.clip((uv[:,0]*S).astype(int),0,S-1);D=b['D'][i,j];g=b['G'][i,j]
        if 'NT' in b:
            o_=nn@R;T_,B_=frame(o_);xy=b['NT'][i,j];nn=norm(T_*xy[:,:1]+B_*xy[:,1:]+o_*np.sqrt(np.clip(1-(xy**2).sum(1,keepdims=True),.01,1)))@R.T
        rf=2*nn*(nn@l)[:,None]-l;e=(.5+.5*(nn[:,1]-.4*nn[:,2]))*.25
        im[Y[m],X[m]]=D[:,:3]*(.5+.65*np.clip(nn@l,0,1))[:,None]+(g*(.45*np.clip(nn@h,0,1)**(8+90*D[:,3]**2)))[:,None]+(D[:,:3]*(e*g)[:,None]);z[Y[m],X[m]]=Z[m]
    return np.clip(im,0,1)
def view(yaw,pitch,roll=0): 
    a=np.radians(-pitch);X=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]);return rot(az=roll)@X@rot(ay=yaw)
