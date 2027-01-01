from kit import *
import os
def font_file(name):                                            # this folder first, then the system fonts
    import glob;return (glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),name+'.ttf')) or glob.glob(f'/usr/share/fonts/**/{name}.ttf',recursive=True))[0]
# ---------- materials: return colour, gloss, specular
def metal(base,dark=.75,f=.8,gl=.55,sp=.7,scr=.06):
    base=np.array(base)
    def m(c):
        P=c['P'];n=noise(P,f);s=noise(P*[1,9,1],2.5,2);k=(dark+(1-dark)*2*n)*(1+scr*(s-.5)*4);k=k*(.72+.28*step(c['ao'],.25,.8));return base*k[:,None],gl*(.8+.4*n),sp*(.85+.3*n)
    return m
GOLD=metal((.80,.57,.13));OLDG=metal((.68,.47,.13),.6,1.2,.45,.6);SILV=metal((.66,.68,.71));PLAT=metal((.74,.75,.77),.85,.5,.6,.8);STEEL=metal((.42,.44,.47),.7,1.,.5,.6);DARK=metal((.10,.105,.12),.8,1.,.5,.45);BRASS=metal((.62,.45,.18),.6,1.,.45,.55);BLACK=metal((.05,.05,.055),.9,1,.75,.6)
def wood(c): P=c['P'];r=noise(P*[1,6,1],.9,3);g=.5+.5*np.sin(r*38);return lerp((.13,.055,.03),(.30,.14,.07),g*.7+.3*r),.4,.3
def flat(col,gl=.4,sp=.3): return lambda c:(np.array(col)*(.92+.16*noise(c['P'],2))[:,None],gl,sp)
def glow(col,axis=1,f=2.):
    def m(c): n=noise(c['P'],f);return np.clip(lerp(np.array(col)*.55,np.minimum(np.array(col)*1.25+.28,1),step(n,.3,.7)),0,1)/(.35+.65*c['ao'])[:,None],.8,.6
    return m
RED,BLU,GRN,WHT,PUR=(.15,2.6,2.2),(2.6,1.3,.12),(2.4,.25,1.6),(.12,.08,.05),(1.0,2.4,.25)
ring=lambda n,r,y=0,o=0:[(np.array([r*np.cos(a),y,r*np.sin(a)]),a) for a in (np.arange(n)+o)*2*np.pi/n]
I=[]
def item(key,name,short,desc,price,w,h,kg,yaw,pitch,roll=0):
    def d(f): I.append(dict(key=key,name=name,short=short,desc=desc,price=price,w=w,h=h,kg=kg,view=(yaw,pitch,roll),f=f));return f
    return d
def outward(a,tilt=0): return rot(ay=90-np.degrees(a))@rot(ax=90-tilt)     # local +y -> radial out

@item('admirals_compass',"Admiral's Brass Compass",'Compass',"A heavy ship's compass from a private maritime collection. The needle still points north, which is more than can be said for most of its previous owners.",380000,1,1,.3,-18,58)
def _(m):
    m.lathe([[(0,0),(2.9,0)],spline([(2.9,0),(3.35,.25),(3.45,.8),(3.3,1.25)],6),[(3.3,1.25),(3.0,1.4)],[(3.0,1.4),(2.75,1.05)]],BRASS,56)
    tx=text([(.5,.12,'N',.16),(.88,.5,'E',.13),(.5,.88,'S',.13),(.12,.5,'W',.13)],0,512,512)
    def dial(c):
        x,z=c['Q'][:,0],c['Q'][:,2];r=np.hypot(x,z);a=np.arctan2(z,x);col=lerp((.80,.72,.54),(.66,.55,.36),noise(c['Q'],1.2));T=lambda n,w:np.abs((a*n/(2*np.pi)+.5)%1-.5)*2*np.pi*r/n<w
        ink=((r>2.45)&T(72,.018))|((r>2.3)&T(8,.035))|(np.abs(r-2.62)<.02)|(np.abs(r-1.15)<.015);k=np.cos(4*a);star=(r<1.55*np.abs(np.cos(2*a))**6+.16);ink=ink|(star&(np.sin(8*a)>0))
        col[ink]=(.08,.06,.05);col[star&~ink]=(.55,.13,.10);t=sample(tx,.5+x/5.0,.5-z/5.0);return lerp(col,np.tile((.08,.06,.05),(len(x),1)),t),.35,.2
    m.lathe([[(2.75,1.05),(0,1.05)]],dial,56,imp=2)
    m.hull([(0,1.22,2.1),(-.2,1.22,0),(.2,1.22,0),(0,1.32,0),(0,1.17,0)],flat((.62,.07,.06),.6,.5),M=rot(ay=24),imp=2);m.hull([(0,1.22,-2.1),(-.2,1.22,0),(.2,1.22,0),(0,1.32,0),(0,1.17,0)],SILV,M=rot(ay=24),imp=2)
    m.sphere(.18,GOLD,16,t=(0,1.3,0));m.cyl(.42,-.35,.35,BRASS,20,M=rot(az=90)@np.eye(3),t=(0,.7,3.75));m.torus(.75,.13,BRASS,32,10,t=(0,.7,4.6))

@item('golden_king',"Grandmaster's Golden King",'King',"The king from a tournament set that was split up at auction decades ago. Solid gold on an onyx foot. The other thirty-one pieces are still missing.",460000,1,2,.6,-20,14)
def _(m):
    m.lathe([[(0,0),(2.1,0)],spline([(2.1,0),(2.25,.3),(2.1,.65)],6),[(2.1,.65),(1.85,.7)]],BLACK,48)
    m.lathe([spline([(1.85,.7),(1.9,.95),(1.6,1.2)],6),spline([(1.6,1.2),(1.25,1.7),(.85,2.8),(.72,4.2),(.80,5.2)],8),spline([(.80,5.2),(1.3,5.3),(1.35,5.5),(.95,5.65)],5),spline([(.95,5.65),(1.1,5.8),(.8,5.98)],5),spline([(.8,5.98),(.95,6.6),(1.3,7.5)],7),spline([(1.3,7.5),(1.38,7.62),(1.2,7.75)],4),spline([(1.2,7.75),(.75,8.15),(.25,8.3),(0,8.32)],6)],GOLD,48)
    m.box(.34,1.35,.3,GOLD,.06,t=(0,8.95,0));m.box(1.0,.34,.3,GOLD,.06,t=(0,9.1,0))
    for p,a in ring(10,1.12,6.95): m.cut(.17,.2,RED,n=6,M=outward(a,-18),t=p)

@item('ruby_hourglass','Ruby Sand Hourglass','Hourglass',"The sand inside is crushed ruby. It runs for exactly forty minutes, and nobody remembers who ordered it that way.",690000,1,2,.9,-22,10)
def _(m):
    for y in(0,8.9): m.lathe([[(0,y),(2.3,y)],spline([(2.3,y),(2.5,y+.15),(2.5,y+.45),(2.3,y+.6)],5),[(2.3,y+.6),(0,y+.6)]],wood,48)
    for y in(.6,8.72): m.lathe([[(1.75,y),(1.75,y+.18)]],GOLD,48);m.lathe([[(1.75,y+(.18 if y<1 else 0)),(1.2,y+(.18 if y<1 else 0))][::1 if y<1 else -1]],GOLD,48)
    prof=spline([(1.25,.78),(1.55,1.4),(1.5,2.6),(.9,3.9),(.2,4.75),(.9,5.6),(1.5,6.9),(1.55,8.1),(1.25,8.72)],8)
    def glass(c):
        y=c['Q'][:,1];a=np.arctan2(c['Q'][:,2],c['Q'][:,0]);w=.06*np.sin(3*a);sand=((y<2.35+w+.2*np.cos(a*2))|((y>4.75)&(y<6.5+w)));g=lerp((.55,.66,.70),(.78,.86,.88),step(np.cos(a*2+.6),-.2,1));n=noise(c['Q'],14,2);s=lerp((.42,.02,.03),(.86,.12,.13),n);return np.where(sand[:,None],s,g),np.where(sand,.8,.95),.95
    m.lathe([prof],glass,48,imp=1.3);m.torus(.3,.12,GOLD,28,10,t=(0,4.75,0))
    for p,a in ring(4,2.02,0,.5):
        y=np.linspace(.6,8.9,46);t=y*2.2;m.tube(np.stack([p[0]+.05*np.cos(t),y,p[2]+.05*np.sin(t)],1),.14+.06*np.cos((y-4.75)*3)**2,GOLD,10)

@item('star_iron','Star-Iron Meteorite','Meteorite',"A meteorite core with veins of metal that shift color in the light. The lab that was studying it stopped answering calls, and the paperwork stops there too.",820000,1,1,2.4,-25,22)
def _(m):
    s=trimesh.creation.icosphere(4,1.);v=np.array(s.vertices);d=.74+.5*noise(v,1.3,3)+.10*noise(v,4,2)
    for c in norm(rng.normal(size=(16,3))): d-=.13*np.exp(-((v-c)**2).sum(1)/.05)
    P=v*d[:,None]*[3.4,2.5,2.8];n=trimesh.Trimesh(P,s.faces,process=False).vertex_normals;P[:,1]-=P[:,1].min()
    def rock(c):
        q=c['Q'];n0=noise(q,3);w=np.abs(noise(q,.75,4)-.5);v=1-step(w,.012,.05);h=noise(q,.35,2)*9+q[:,1]*.8;iri=lerp((.60,.60,.64),np.array([.5,.5,.55]),n0)*.62+.30*np.cos(h[:,None]+np.array([0,1.6,3.0]))+.06;b=lerp((.08,.07,.07),(.27,.22,.19),step(noise(q,2.2),.3,.75));return lerp(b,np.clip(iri,0,1),v),.25+.6*v,.25+.7*v
    # six projected charts
    f=s.faces;fn=trimesh.Trimesh(P,f,process=False).face_normals;k=np.abs(fn).argmax(1)*2+(fn[np.arange(len(f)),np.abs(fn).argmax(1)]>0)
    for i in range(6):
        t=f[k==i];u,inv=np.unique(t,return_inverse=True);p=P[u];q=np.delete(p,i//2,1);lo=q.min(0);sz=np.ptp(q,axis=0);m.add(p,n[u],(q-lo)/sz,inv.reshape(-1,3),rock,*sz)

@item('blood_signet','Bloodstone Signet Ring','Signet',"A gold signet ring with a ruby the size of a thumbnail. The crest has been filed off, and whoever did it was in a hurry.",950000,1,1,.05,-32,24)
def _(m):
    a=np.arange(64)/64*2*np.pi;top=np.clip(np.sin(a),0,1)**3;m.tube(np.stack([1.05*np.cos(a),1.2+1.05*np.sin(a),0*a],1),np.stack([.14+.13*top,.24+.38*top],1),GOLD,16,True)
    m.lathe([spline([(.35,2.15),(.62,2.4),(.80,2.75)],6),[(.80,2.75),(.68,2.78)],[(.68,2.78),(.6,2.6)]],GOLD,40);m.cut(.68,.62,RED,n=10,t=(0,2.82,0),imp=2.2)
    for p,g in ring(8,.74,2.8,.5): m.sphere(.085,GOLD,12,t=p)
    for sx in(-1,1):
        for z in(-.22,.22): m.cut(.13,.14,WHT,n=6,M=rot(az=-sx*52),t=(sx*.88,2.12,z),imp=2)

@item('platinum_ingot','Platinum Reserve Ingot','Platinum',"One kilo of certified platinum from a reserve that officially never lost anything. The serial number says otherwise.",1250000,2,1,1.,-24,46)
def _(m):
    tx=text([(.5,.20,'NORVINSK RESERVE',.135),(.5,.48,'PLATINUM',.24),(.5,.72,'1000 g   999.5',.13),(.5,.89,'No. 004417',.09)],0,1024,512)
    def top(c):
        x,z=.5+c['Q'][:,0]/8.2,.5-c['Q'][:,2]/3.7;col,g,s=PLAT(c);t=sample(tx,x,z);e=sample(tx,x+.0025,z+.005)-sample(tx,x-.0025,z-.005);bd=np.maximum(np.abs(x-.5)*2,np.abs(z-.5)*2);k=(np.abs(bd-.97)<.012);return np.clip(col*(1-.42*t+.3*e-.35*k)[:,None],0,1),g*(1-.5*t),s*(1-.4*t)
    b=.12;h=1.5;pts=[]
    for sx in(-1,1):
        for sz in(-1,1): pts+=[(sx*(4.9-b),0,sz*2.5),(sx*4.9,0,sz*(2.5-b)),(sx*(4.9-b),b,sz*2.55),(sx*4.95,b,sz*(2.5-b)),(sx*(4.4-b),h-b,sz*2.1),(sx*4.4,h-b,sz*(2.1-b)),(sx*(4.4-b),h,sz*(2.1-b))]
    m.hull(pts,lambda c:top(c) if c['N'][0][1]>.9 else PLAT(c))

@item('jeweled_chalice','Chalice of Saint Orest','Chalice',"A gold cup set with rubies and sapphires, lifted from a monastery treasury. The monks have offered a reward, and so have several people who are not monks.",1500000,1,2,1.1,-20,24)
def _(m):
    m.lathe([[(0,0),(2.3,0)],spline([(2.3,0),(2.4,.2),(2.2,.42)],5),spline([(2.2,.42),(1.5,.75),(.7,1.3),(.42,2.2)],7),spline([(.42,2.2),(.85,2.5),(.95,2.8),(.85,3.1),(.42,3.4)],7),spline([(.42,3.4),(.45,4.0),(1.1,4.5),(1.95,5.4),(2.25,6.7),(2.35,8.)],8),spline([(2.35,8.),(2.3,8.1),(2.2,8.)],4)],GOLD,56)
    m.lathe([spline([(2.2,8.),(2.1,6.7),(1.75,5.5),(.9,4.75),(0,4.6)],8)],OLDG,48)
    for i,(p,a) in enumerate(ring(8,2.27,6.35)): m.lathe([[(.44,-.1),(.44,.02)],[(.44,.02),(.33,.05)]],OLDG,20,M=outward(a,-10),t=p);m.cut(.36,.15,[RED,BLU][i%2],n=8,M=outward(a,-10),t=p,imp=1.6);
    for y,r in((5.72,2.08),(7.05,2.31)): m.torus(r,.085,OLDG,56,8,t=(0,y,0))
    for p,a in ring(6,.93,2.8): m.cut(.2,.2,GRN,n=6,M=outward(a),t=p,imp=1.6)
    for p,a in ring(16,1.78,.66): m.sphere(.12,OLDG,10,t=p)

@item('emerald_monolith','Emerald Monolith','Emerald',"A single emerald crystal the length of a hand, mounted on a gold base. Geologists insist that a stone this size and this clean cannot exist.",1950000,1,2,.7,-14,14)
def _(m):
    def crystal(c):
        col,g,s=gemmat(c);q=c['Q'];n=noise(q*[1,.35,1],1.5,5);v=1-step(np.abs(n-.5),.0,.03);y=(q[:,1]+4)/8.5;col=col*(.62+.75*step(n,.32,.68))[:,None]*(.75+.4*y)[:,None];return np.clip(lerp(col,np.minimum(col*1.3+[.10,.22,.14],1),v*.6),0,1),g,s
    P=[];n=6
    for i in range(n):
        a=(i+.5)*2*np.pi/n;ex=1+.12*np.cos(2*a);P+=[(1.25*ex*np.cos(a),1.0,1.25*ex*np.sin(a)),(1.5*ex*np.cos(a),2.2,1.5*ex*np.sin(a)),(1.42*ex*np.cos(a),6.7+.5*np.cos(a),1.42*ex*np.sin(a)),(.62*np.cos(a)+.1,8.5+.2*np.cos(a),.62*np.sin(a))]
    P+=[(.2,9.0,.1)];P=np.array(P)-[0,4.8,0];h=ConvexHull(P);m.hull(P,crystal,gem=dict(col=np.array(GRN)),t=(0,4.8,0),imp=1.3)
    m.lathe([[(0,0),(2.1,0)],spline([(2.1,0),(2.2,.2),(2.05,.4)],5),spline([(2.05,.4),(1.6,.6),(1.55,1.0),(1.75,1.35)],6),[(1.75,1.35),(1.45,1.4)],[(1.45,1.4),(1.2,1.0)]],GOLD,48)
    for p,a in ring(6,1.6,1.3,.0): m.tube(spline([p,p*[.98,1,.98]+[0,.55,0],p*[.86,1,.86]+[0,1.15,0]],5),np.linspace(.2,.08,11),GOLD,8)
    for p,a in ring(12,2.08,.2): m.sphere(.1,GOLD,10,t=p)

@item('jade_bi_disc','Imperial Jade Disc','Jade',"A carved jade disc on its original stand, older than most countries. It survived dynasties, wars and customs inspections before it reached Tarkov.",2300000,2,2,1.6,-24,8)
def _(m):
    M=rot(ax=90);t0=(0,8.1,0)
    def jade(c):
        q=c['Q'];r=np.hypot(q[:,0],q[:,2]);a=np.arctan2(q[:,2],q[:,0]);n=noise(q,.35,5);col=lerp((.16,.40,.24),(.56,.76,.55),step(n,.3,.72));col=lerp(col,np.tile((.62,.50,.30),(len(r),1)),.55*step(noise(q+31,.28,3),.6,.75));sh=0
        for k,R in enumerate((2.55,3.35,4.15,4.95,5.75)):
            N=int(R*5.6);aa=((a*N/(2*np.pi)+.5*(k%2))%1-.5)*2*np.pi*R/N;d=np.hypot(aa,r-R);sh=sh+.30*(1-step(d,.18,.27))-.42*np.exp(-((d-.30)/.05)**2)+.12*(aa+(r-R))*(d<.27)
        for R in(1.75,1.95,6.35,6.55): sh=sh-.4*np.exp(-((r-R)/.045)**2)
        return np.clip(col*(1+sh)[:,None],0,1),.8,.6
    e=.42;m.lathe([[(1.5,-e),(6.8,-e)],spline([(6.8,-e),(7.02,0),(6.8,e)],6),[(6.8,e),(1.5,e)],spline([(1.5,e),(1.38,0),(1.5,-e)],6)],jade,72,M=M,t=t0,imp=1.2)
    m.box(9.5,.7,3.6,wood,.15,t=(0,.35,0));m.box(7.6,.5,2.4,wood,.12,t=(0,.95,0))
    for s in(-1,1): m.hull([(s*x,y,z) for x,y in((1.6,1.1),(4.4,1.1),(4.5,2.9),(3.6,2.6),(1.6,1.45)) for z in(-1.0,1.0)],wood);m.sphere(.42,GOLD,18,t=(s*4.35,3.05,0))

@item('neural_core','Prototype Neural Core','NeuralCore',"An engineering sample of a processor that was never announced. The company denies it exists and has sent three teams to get it back.",2700000,1,1,.1,-30,52)
def _(m):
    tx=text([(.5,.27,'ORRIN',.19),(.5,.52,'NC-9',.28),(.5,.77,'SAMPLE 03',.11)],0,1024,1024)
    def pcb(c):
        x,z=c['Q'][:,0],c['Q'][:,2];col=lerp((.02,.10,.09),(.03,.17,.14),noise(c['Q'],2));g=.5
        if abs(c['N'][0][1])>.9:
            gx,gz=np.abs((x/.36)%1-.5),np.abs((z/.36)%1-.5);b=np.maximum(np.abs(x),np.abs(z));pad=(b>2.45)&(b<3.05)&(gx<.3)&(gz<.3);tr=(np.minimum(np.abs(((x+z)/.5)%1-.5),np.abs(((x-z)/.5)%1-.5))<.05)&(b<2.45);col[tr]=(.05,.32,.26);col[pad]=(.85,.62,.18);tri=(x<-2.75)&(z<-2.75)&(x+z<-5.75);col[tri]=(.9,.7,.2)
        return col,g,.4
    m.box(6.6,.28,6.6,pcb,.05,t=(0,.35,0),imp=1.2)
    def lid(c):
        x,z=c['Q'][:,0],c['Q'][:,2];col,g,s=PLAT(c);col=col*.86
        if c['N'][0][1]>.9: t=sample(tx,.5+x/3.8,.5-z/3.8);b=np.maximum(np.abs(x),np.abs(z));ln=np.abs(b-1.72)<.03;col=np.where((t>.5)[:,None],(.10,.11,.13),col);col=np.where(ln[:,None],(.05,.55,.70),col)
        return col,g,s
    m.box(4.1,.42,4.1,lid,.12,t=(0,.7,0),imp=1.8)
    for sx in(-1,1):
        for k in range(5): m.box(.26,.16,.42,DARK if k%2 else BRASS,.03,t=(sx*2.27,.56,-1.5+k*.75),imp=.6);m.box(.42,.16,.26,BRASS if k%2 else DARK,.03,t=(-1.5+k*.75,.56,sx*2.27),imp=.6)

@item('black_vault_drive','Black Vault Drive','VaultDrive',"An armored data drive that is still locked. Nobody knows what is on it, but the bidding started before it was even stolen.",3200000,1,1,.4,-28,44)
def _(m):
    tx=text([(.5,.3,'VAULT//07',.34),(.5,.72,'LEVEL BLACK - DO NOT CONNECT',.12)],0,1024,256)
    def shell(c):
        col,g,s=DARK(c);col=col*1.25;x,z=c['Q'][:,0],c['Q'][:,2]
        if c['N'][0][1]>.9:
            t=sample(tx,.5+x/4.6,.5-(z+2.6)/1.3);col=np.where((t>.5)[:,None],(.78,.80,.82),col);st=(z>-4.35)&(z<-3.85)&(np.abs(x)<2.4);h=((x+z)/.5)%1<.5;col=np.where((st&h)[:,None],(.85,.62,.05),col)
        return col,g,s
    p=[]
    for sx in(-1,1):
        for sz in(-1,1): p+=[(sx*2.6,y,sz*4.7) for y in(.12,1.2)]+[(sx*3.1,y,sz*4.2) for y in(.12,1.2)]+[(sx*2.5,y,sz*4.55) for y in(0,1.32)]+[(sx*2.95,y,sz*4.1) for y in(0,1.32)]
    m.hull(p,shell,imp=1.1)
    m.box(3.7,.16,3.7,STEEL,.05,t=(0,1.36,1.3))
    def core(c):
        x,z=c['Q'][:,0],c['Q'][:,2];r=np.hypot(x,z);a=np.arctan2(z,x);k=(np.abs(r-1.05)<.09)|(np.abs(r-.62)<.05)|((r<.32))|((r>.62)&(r<1.05)&(np.abs((a*6/np.pi)%1-.5)<.09));return np.where(k[:,None],(.25,.88,1.),(.02,.10,.16)),.85,.7
    m.lathe([[(1.45,1.44),(1.45,1.62)],[(1.45,1.62),(1.28,1.62)],[(1.28,1.62),(1.25,1.5)]],SILV,40,t=(0,0,1.3));m.lathe([[(1.25,1.5),(0,1.5)]],core,40,t=(0,0,1.3),imp=2)
    for sx in(-1,1):
        m.box(.16,.3,4.4,glow((.10,.62,.85)),.04,t=(sx*3.08,.68,.4))
        for sz in(-1,1): m.cyl(.24,1.25,1.42,STEEL,6,t=(sx*2.35,0,sz*3.95+.0))
    m.box(2.2,.5,.3,GOLD,.04,t=(0,.66,4.72))

@item('bio_sample','Sealed Bio-Sample Canister','BioSample',"A cryogenic canister from a closed research wing, still cold and still sealed. The buyers will pay any price for it, on the condition that it stays that way.",3900000,1,2,1.8,-20,12)
def _(m):
    m.lathe([[(0,0),(1.9,0)],spline([(1.9,0),(2.1,.15),(2.1,.35)],4),[(2.1,.35),(2.1,1.7)],[(2.1,1.7),(1.8,1.95)]],STEEL,48);m.lathe([[(1.8,7.1),(2.1,7.35)],[(2.1,7.35),(2.1,8.5)],spline([(2.1,8.5),(2.0,8.8),(1.6,8.95)],5),[(1.6,8.95),(.9,8.95)],[(.9,8.95),(.9,9.5)],spline([(.9,9.5),(.8,9.65),(0,9.65)],4)],STEEL,48)
    def haz(c): a=np.arctan2(c['Q'][:,2],c['Q'][:,0]);y=c['Q'][:,1];k=((a*2.1*1.2+y)/.7)%1<.5;return np.where(k[:,None],(.86,.62,.04),(.06,.06,.06)),.4,.35
    for y in(.75,7.65): m.lathe([[(2.13,y),(2.13,y+.55)]],haz,48);m.lathe([[(2.1,y),(2.13,y)]],DARK,48);m.lathe([[(2.13,y+.55),(2.1,y+.55)]],DARK,48)
    def fluid(c):
        q=c['Q'];y=q[:,1];n=noise(q*[1,.7,1],1.1,4);v=1-step(np.abs(n-.5),.0,.09);col=lerp((.30,.02,.38),(.80,.16,.78),step(n,.3,.7));col=lerp(col,np.tile((1.,.75,1.),(len(y),1)),v*.6);top=y>6.55;return np.where(top[:,None],(.62,.70,.74),col),.92,.9
    m.lathe([[(1.62,1.95),(1.62,7.1)]],fluid,48,imp=1.4);
    for p,a in ring(4,1.86,0,.5): m.tube(np.stack([[p[0]]*2,[1.75,7.3],[p[2]]*2],1),.19,SILV,10)
    m.torus(1.72,.1,DARK,48,8,t=(0,4.5,0));m.tube(spline([(-1.3,8.9,0),(-1.35,10.1,0),(-.8,10.7,0),(.8,10.7,0),(1.35,10.1,0),(1.3,8.9,0)],6),.17,DARK,10)

@item('fusion_cell','Experimental Fusion Cell','FusionCell',"A portable reactor core from a program that lost its funding, its building and its staff in the same week. The core is warm to the touch.",4800000,1,2,3.5,-24,14)
def _(m):
    for y,s in((0,1),(9.4,-1)):
        f=lambda q:[(r,y+s*h) for r,h in q][::s]
        m.lathe([f([(0,0),(2.1,0)]),f([(2.1,0),(2.5,.35)]),f([(2.5,.35),(2.5,1.3)]),f([(2.5,1.3),(2.2,1.55)]),f([(2.2,1.55),(1.1,1.55)])],STEEL,40);m.lathe([f([(2.54,.65),(2.54,1.0)])],lambda c:((.9,.40,.05),.5,.4),40)
    m.lathe([[(1.15,1.55),(1.15,7.85)]],glow((.18,.80,.92),1,.9),40,imp=1.4)
    for y in(2.6,4.0,5.4,6.8): m.torus(1.32,.2,BRASS,44,10,t=(0,y,0))
    for p,a in ring(6,2.0): m.tube(np.stack([[p[0]]*2,[1.4,8.0],[p[2]]*2],1),.21,DARK,12);m.cyl(.32,4.3,5.1,SILV,12,t=(p[0],0,p[2]))
    m.cyl(1.0,9.4,9.8,DARK,28);m.cyl(.55,9.8,10.1,GOLD,24);m.lathe([[(.35,10.12),(0,10.12)]],glow((.18,.80,.92)),20)

@item('celestial_sphere','Celestial Armillary Sphere','Armillary',"A golden model of the heavens with a lapis globe at its center, built for a court astronomer. Every ring still turns, and every one is worth more than a house.",5900000,2,2,3.2,-22,12)
def _(m):
    m.lathe([[(0,0),(3.6,0)],spline([(3.6,0),(3.8,.3),(3.5,.65)],5),spline([(3.5,.65),(2.2,1.0),(1.0,1.6),(.55,2.6)],7),spline([(.55,2.6),(.95,2.9),(1.0,3.2),(.5,3.5)],6),spline([(.5,3.5),(.4,4.0),(.55,4.5)],5)],GOLD,56)
    C=(0,10.2,0)
    def band(R,w,th,M,mat=GOLD):
        e=th/2
        def tick(c):
            col,g,s=mat(c);q=c['Q'];a=np.arctan2(q[:,2],q[:,0]);k=(np.abs((a*36/np.pi)%1-.5)<.07)&(np.abs(q[:,1])<w*.33)|(np.abs(np.abs(q[:,1])-w*.38)<.025);return col*np.where(k,.35,1)[:,None],g,s
        m.lathe([[(R+e,-w/2),(R+e,w/2)],[(R-e,w/2),(R-e,-w/2)]],tick,72,M=M,t=C);m.lathe([[(R+e,w/2),(R-e,w/2)],[(R-e,-w/2),(R+e,-w/2)]],mat,72,M=M,t=C)
    band(5.9,.75,.22,rot(ax=90));band(5.6,.6,.2,rot(ax=90,ay=90));band(5.3,.9,.2,rot(az=23.5));band(4.6,.5,.18,rot(az=-35,ay=30),OLDG);band(3.9,.45,.18,rot(ax=62,ay=-40),OLDG)
    def globe(c):
        q=c['Q'];n=noise(q,.62,5);land=step(n,.515,.545);b=lerp((.03,.09,.36),(.08,.22,.62),noise(q,2.4));st=noise(q,9,1)>.86;b=np.where((st)[:,None],(.80,.66,.25),b);return lerp(b,np.tile((.80,.58,.16),(len(n),1)),land),.8,.75
    m.sphere(2.15,globe,40,t=C,imp=1.4);d=rot(az=23.5)@np.array([0,1.,0]);m.tube(np.array([C-d*6.6,C+d*6.6]),.11,GOLD,10)
    for s in(-1,1): m.sphere(.34,GOLD,18,t=C+s*d*6.6)
    m.tube(spline([(0,4.4,0),(0,4.45,0),(0,4.5,0)],2),.7,GOLD,16)

@item('crimson_crown','The Crimson Crown','Crown',"The crown of a dynasty that the history books say never existed. Solid gold, crimson velvet and rubies no museum could insure. People have started wars over less.",8500000,2,2,2.3,-14,20)
def _(m):
    m.lathe([[(6.0,0),(6.25,.1)],[(6.25,.1),(6.3,.5)],[(6.3,.5),(6.1,.6)],[(6.1,.6),(6.2,2.2)],[(6.2,2.2),(6.42,2.3)],[(6.42,2.3),(6.42,2.7)],[(6.42,2.7),(6.0,2.75)],[(6.0,2.75),(5.8,0)]],GOLD,80)
    def velvet(c): q=c['Q'];a=np.arctan2(q[:,2],q[:,0]);f=.5+.5*np.sin(a*16);n=noise(q,5,3);return lerp((.22,.008,.02),(.60,.03,.06),f*.55+n*.45),.1,.1
    y=spline([(5.8,1.0),(5.75,3.2),(5.3,5.4),(3.6,7.0),(1.4,7.3),(0,7.1)],7);m.lathe([y],velvet,64,imp=.8)
    H=lambda x:2.6
    for i,(p,a) in enumerate(ring(8,1)):
        big=i%2==0;h=4.6 if big else 3.0;w=1.35 if big else 1.0;S=np.array([(-.55,0),(-.42,.30),(-1,.50),(-.72,.68),(-.30,.62),(0,1),(.30,.62),(.72,.68),(1,.50),(.42,.30),(.55,0)])*[w,h]
        r0=6.2;bend=lambda q,off:np.array([[(r0+off+.09*v)*np.cos(a+u/r0),2.6+v,(r0+off+.09*v)*np.sin(a+u/r0)] for u,v in q]);c0=np.array([[0,.45*h]]);n=len(S);F=np.vstack([S,c0]);lo,hi=S.min(0),S.max(0);nr=np.array([np.cos(a),0,np.sin(a)])
        for off,sg in((.2,1),(-.12,-1)): m.add(bend(F,off),np.tile(nr*sg,(n+1,1)),(F-lo)/(hi-lo),[[j,(j+1)%n,n] for j in range(n)],GOLD,*(hi-lo))
        A,B=bend(S,-.12),bend(S,.2);cc=bend(c0,0)[0]
        for j in range(n-1):
            k=j+1;nn=np.cross(A[k]-A[j],B[j]-A[j]);md=(A[j]+A[k])/2-cc;nn=nn if nn@md>0 else -nn;m.add([A[j],A[k],B[k],B[j]],np.tile(nn,(4,1)),[[0,0],[1,0],[1,1],[0,1]],[[0,1,2],[0,2,3]],GOLD,np.linalg.norm(A[k]-A[j]),.32)
        m.sphere(.36 if big else .28,GOLD if big else SILV,16,t=bend([(0,h+.18)],.04)[0]);m.cut(.52 if big else .36,.45,RED if big else BLU,n=8,M=outward(a,-5),t=bend([(0,h*.44)],.25)[0],imp=1.7)
    for i,(p,a) in enumerate(ring(16,6.22,1.4,.5)): m.cut(.5 if i%2 else .36,.42,RED if i%2 else GRN,n=8,M=outward(a),t=p,imp=1.6)
    for s in(0,90):
        t=np.linspace(0,np.pi,40);q=np.stack([5.95*np.cos(t)*(1-.0*t),3.2+5.4*np.sin(t)**.8-.6*np.exp(-((t-np.pi/2)/.25)**2),0*t],1);m.tube(q@rot(ay=s+0).T,.24,GOLD,10)
    m.sphere(.8,GOLD,24,t=(0,8.7,0));m.box(.36,1.7,.3,GOLD,.06,t=(0,10.1,0));m.box(1.2,.36,.3,GOLD,.06,t=(0,10.3,0));m.cut(.26,.25,RED,n=6,M=rot(ax=-90),t=(0,10.3,-.18),imp=2)

# ================= tech items =================
COPPER=metal((.72,.36,.18),.7,1.,.55,.65)
def pcbmat(a=(.02,.09,.13),b=(.03,.15,.20),line=(.06,.30,.38)):
    def f(c):
        q=c['Q'];x,z=q[:,0],q[:,2];col=lerp(a,b,noise(q,2))
        if abs(c['N'][0][1])>.9:
            t=(np.abs(((x+z)/.55)%1-.5)<.06)&(noise(q,.8,2)>.48)|(np.abs((x/.42)%1-.5)<.05)&(noise(q+9,.8,2)>.55);col[t]=line;d=(np.hypot((x/.55)%1-.5,(z/.55)%1-.5)<.10)&(noise(q+20,1.1,2)>.52);col[d]=(.78,.60,.22)
        return col,.5,.4
    return f
PCB=pcbmat()
CY,OR=(.16,.80,.95),(1.,.45,.08)

@item('photonic_memory','Photonic Memory Module','PhotonRAM',"A memory stick that moves data with light instead of electricity. Forty were made for a military supercomputer, and thirty-nine are accounted for.",1150000,2,1,.12,-22,50)
def _(m):
    def board(c):
        col,g,s=PCB(c);x,z=c['Q'][:,0],c['Q'][:,2];k=(z<-1.35)&(np.abs((x/.30)%1-.5)<.34)&(np.abs(x+.9)>.25)&(np.abs(x)<6.3)
        if abs(c['N'][0][1])>.9: col[k]=(.88,.66,.20)
        return col,np.where(k,.7,g),np.where(k,.8,s)
    m.box(13.2,.16,3.6,board,.03,t=(0,.45,0),imp=1.2)
    tx=text([(.30,.5,'PHOTON-X',.52),(.78,.36,'512 TB',.34),(.78,.72,'OPTICAL BUS',.2)],0,1536,256)
    def spr(c):
        col,g,s=DARK(c);x,z=c['Q'][:,0],c['Q'][:,2];col=col*1.5
        if c['N'][0][1]>.9: t=sample(tx,.5+x/11.5,.5-z/1.95);k=np.abs(((x+z*1.0)/1.0)%1-.5)<.04;col=np.where((k&(np.abs(x-1.6)<.7))[:,None],CY,col);col=np.where((t>.5)[:,None],(.86,.88,.90),col)
        return col,g,s
    p=[(x,y,z) for y in(0,.36) for x,z in((-6.4,-.85),(6.4,-.85),(6.4,.75),(5.7,1.2),(-5.7,1.2),(-6.4,.75))]
    for y in(.55,0): m.hull([(a,y+b*(1 if y else .9),z+.25) for a,b,z in p],spr if y else DARK,imp=1.4 if y else .5)
    m.box(11.8,.62,.42,glow(CY,0,1.2),.1,t=(0,.46,1.78),imp=1.2)
    for s in(-1,1): m.box(.5,.75,.55,STEEL,.06,t=(s*6.2,.46,1.72));m.cyl(.16,.9,1.0,GOLD,12,t=(s*5.7,0,-.25))

@item('holo_cube','Holographic Data Cube','DataCube',"Crystal storage in a machined frame. One cube holds everything a small country knows about its citizens, which is exactly what this one does.",2150000,1,1,.6,-32,26)
def _(m):
    h=2.6
    def crys(c):
        q=c['Q'];g=1.0;d=np.min([np.sort(np.stack([np.abs(((q[:,i]/g)+.5)%1-.5) for i in range(3)],1),1)[:,1]],axis=0);n=noise(q,.7,4);b=lerp((.02,.10,.24),(.08,.42,.70),step(n,.3,.7));nd=np.max(np.abs(c['N'][0]));k=np.stack([np.abs(((q[:,i]/g)+.5)%1-.5) for i in range(3) if abs(c['N'][0][i])<.9],1);ln=k.min(1)<.035;pt=np.hypot(k[:,0],k[:,-1])<.17;on=noise(np.round(q/g)*3.7,1,1)>.45;b=np.where(ln[:,None],(.25,.75,.92),b);b=np.where((pt&on)[:,None],(.85,1.,1.),b);b=np.where((pt&~on)[:,None],(1.,.62,.20),b);return b,.92,.9
    m.box(4.7,4.7,4.7,crys,.05,t=(0,h,0),imp=1.3)
    for a in range(3):
        for s in(-1,1):
            for r in(-1,1):
                d=[.62]*3;d[a]=3.6;t=np.array([0,h,0.]);o=[i for i in range(3) if i!=a];t[o[0]]+=s*2.3;t[o[1]]+=r*2.3;m.box(*d,STEEL,.12,t=t,imp=.8)
    for x in(-1,1):
        for y in(-1,1):
            for z in(-1,1): m.box(1.15,1.15,1.15,DARK,.2,t=(x*2.2,h+y*2.2,z*2.2),imp=.8);m.cyl(.24,0,.1,GOLD,10,M=rot(ax=-90) if z<0 else rot(ax=90),t=(x*2.2,h+y*2.2,z*2.75),imp=1)

@item('helix_accelerator','Helix-9 Compute Accelerator','Helix-9',"A graphics card that was never meant for graphics. It was built to break encryption, and the export ban on it is longer than its manual.",3100000,2,1,1.4,-22,54)
def _(m):
    m.box(14.4,.2,6.0,PCB,.04,t=(0,.35,0),imp=.8);m.box(14.0,1.5,5.7,DARK,.1,t=(0,1.2,0),imp=.8)
    for k in range(23): m.box(.12,1.2,5.86,SILV,.02,t=(-6.6+k*.6,1.25,0),imp=.35)
    def shroud(c):
        q=c['Q'];col,g,s=DARK(c);col=col*1.6;x,z=q[:,0],q[:,2]
        if c['N'][0][1]>.9: k=np.abs(((x-z*.8)/2.4)%1-.5)<.035;col=np.where(k[:,None],(.95,.40,.06),col)
        return col,g,s
    m.box(14.6,.55,6.2,shroud,.18,t=(0,2.15,0),imp=1.3)
    for cx in(-4.65,0,4.65):
        m.lathe([[(2.25,2.42),(2.25,2.72)],[(2.25,2.72),(2.05,2.72)],[(2.05,2.72),(2.05,2.46)]],STEEL,44,t=(cx,0,0));m.lathe([[(2.05,2.46),(0,2.46)]],flat((.03,.03,.035)),36,t=(cx,0,0),imp=.6)
        for i in range(9):
            a=i*2*np.pi/9;f=lambda r,o,y:(r*np.cos(a+o),y,r*np.sin(a+o));m.hull([f(.6,0,2.48),f(.6,.42,2.60),f(1.95,.22,2.48),f(1.95,.62,2.66),f(.6,0,2.52),f(.6,.42,2.64),f(1.95,.22,2.52),f(1.95,.62,2.70)],flat((.17,.18,.20),.6,.4),t=(cx,0,0),imp=.7)
        def hub(c,cx=cx): r=np.hypot(c['Q'][:,0],c['Q'][:,2]);col,g,s=STEEL(c);k=(np.abs(r-.47)<.06)|(r<.16);return np.where(k[:,None],OR,col),g,s
        m.lathe([[(.66,2.46),(.66,2.78)],[(.66,2.78),(0,2.78)]],hub,28,t=(cx,0,0),imp=1.3)
    m.box(.16,3.0,6.6,SILV,.03,t=(-7.4,1.4,0))
    for z in(-1.8,0,1.8): m.box(.1,.55,1.2,BLACK,.02,t=(-7.5,1.1,z),imp=.6)
    def con(c): x=c['Q'][:,0];k=np.abs((x/.28)%1-.5)<.33;return np.where(k[:,None],(.88,.66,.20),(.03,.12,.15)),.7,.7
    m.box(7.2,.18,.7,con,.02,t=(-1.6,.35,-3.25));tx=text([(.5,.5,'HELIX-9',.8)],0,768,128)
    def label(c): t=sample(tx,.5+c['Q'][:,0]/5,.5-c['Q'][:,1]/.8);return np.where((t>.5)[:,None],np.minimum(np.array(OR)*1.1,1),(.05,.05,.06)),.6,.5
    m.box(5.6,.85,.1,label,.02,t=(2.6,1.35,-2.95),imp=1.5);m.box(1.6,.6,.7,BLACK,.05,t=(5.4,2.6,2.75))

@item('server_blade','Liquid-Cooled AI Server Blade','AI Blade',"A blade pulled from the rack of a machine that ran an entire war game by itself. The coolant is fresh, so somebody was still using it.",5300000,2,2,6.5,-26,48)
def _(m):
    W,L=11.,13.
    m.box(W,.3,L,STEEL,.04,t=(0,.15,0),imp=.7);m.box(W-.7,.14,L-1.0,PCB,.03,t=(0,.4,.1),imp=1.1)
    for s in(-1,1): m.box(.25,2.0,L,STEEL,.04,t=(s*(W/2-.12),1.0,0),imp=.7)
    m.box(W,2.0,.25,STEEL,.04,t=(0,1.0,L/2-.12),imp=.7)
    for i in range(6):
        x=-4.4+i*1.76
        def bay(c):
            col,g,s=DARK(c);q=c['Q'];x,y=q[:,0],q[:,1]
            if c['N'][0][2]<-.9: v=(np.abs((x/.2)%1-.5)<.25)&(np.abs(y+.1)<.45)&(np.abs(x)<.6);col=np.where(v[:,None],(.015,.015,.02),col*1.5);k=(np.abs(y-.65)<.09)&(np.abs(x+.4)<.14);col=np.where(k[:,None],(.2,1.,.45),col);k=(np.abs(y-.65)<.09)&(np.abs(x-.05)<.14);col=np.where(k[:,None],CY,col)
            return col,g,s
        m.box(1.62,1.8,1.6,bay,.06,t=(x,1.0,-L/2+.8),imp=1.2)
    tx=text([(.5,.4,'ORRIN',.26),(.5,.7,'AX-40',.2)],0,512,512);cp=[(-2.4,-1.6),(-2.4,2.6)]
    def plate(c):
        col,g,s=COPPER(c);q=c['Q']
        if c['N'][0][1]>.9:t=sample(tx,.5+q[:,0]/2.7,.5-q[:,2]/2.7);col=np.where((t>.5)[:,None],(.12,.05,.03),col)
        return col,g,s
    for x,z in cp: m.box(3.6,.3,3.6,GRNPAD,.05,t=(x,.6,z),imp=.6);m.box(3.0,.75,3.0,plate,.12,t=(x,1.1,z),imp=1.3);[m.cyl(.3,1.45,1.75,SILV,14,t=(x+a,0,z)) for a in(-.8,.8)]
    for x,z in cp:
        for k in range(4): m.box(.28,1.2,3.6,DARK if k%2 else flat((.10,.22,.42),.5,.4),.04,t=(x+2.35+k*.48,1.05,z),imp=.5)
    def tb(a,col): m.tube(spline(a,7),.24,flat(col,.8,.7),12)
    tb([(-3.2,1.7,-1.6),(-3.2,2.15,-1.2),(-3.2,2.2,.5),(-3.2,2.15,2.2),(-3.2,1.7,2.6)],(.05,.35,.75));tb([(-1.6,1.7,-1.6),(-1.6,2.1,-2.3),(-.4,2.15,-3.4),(1.8,2.1,-3.5),(3.6,1.9,-3.2),(4.2,1.5,-2.2)],(.70,.07,.06));tb([(-1.6,1.7,2.6),(-1.6,2.1,3.4),(-.4,2.15,4.9),(1.8,2.1,5.1),(3.6,1.9,4.9),(4.2,1.5,4.0)],(.05,.35,.75))
    m.box(1.9,1.5,7.4,BLACK,.15,t=(4.1,1.2,.9));m.box(.9,.12,5.6,glow(CY,2,1.),.03,t=(4.1,1.98,.9),imp=1.5)
def GRNPAD(c): return PCB(c)

@item('quantum_core','Cryogenic Quantum Computer Core','QuantumCore',"The golden heart of a quantum computer, stripped from its cooling tank. There are maybe a dozen in the world, and governments keep count of them.",7400000,2,2,4.2,-20,8)
def _(m):
    disc=lambda r,y,t,mat=GOLD:m.lathe([[(0,y),(r-.08,y)],[(r-.08,y),(r,y+.08),(r,y+t-.08),(r-.08,y+t)],[(r-.08,y+t),(0,y+t)]],mat,56)
    disc(5.4,0,.5,DARK);disc(5.4,15.5,.6,STEEL)
    for p,a in ring(3,4.95,0,.25): m.tube(np.stack([[p[0]]*2,[.4,15.6],[p[2]]*2],1),.26,DARK,12);m.sphere(.38,STEEL,14,t=(p[0],16.15,p[2]))
    lv=[(4.1,13.2),(3.6,10.7),(3.1,8.3),(2.6,6.1)]
    for (r,y) in lv:
        def hole(c):
            col,g,s=GOLD(c);q=c['Q'];x,z=q[:,0],q[:,2];rr=np.hypot(x,z)
            if abs(c['N'].mean(0)[1])>.9:k=np.hypot((x/.62)%1-.5,(z/.62)%1-.5)<.2;col=np.where((k&(rr<r-.35))[:,None],(.16,.08,.02),col)
            return col,g,s
        disc(r,y,.32,hole)
    ys=[15.5]+[y for _,y in lv]+[4.6]
    for i in range(5):
        hi,lo=ys[i],ys[i+1]+.3;R=[3.6,3.1,2.6,2.1,1.5][i]
        for p,a in ring(6,R,0,.5*(i%2)): m.tube(np.stack([[p[0]]*2,[lo-.05,hi+.05],[p[2]]*2],1),.12,GOLD if i else SILV,8,imp=.7)
        for p,a in ring(5,R*.55,0,.3*i):
            t=np.linspace(0,1,56);am=.20*np.sin(np.pi*t)**.5;m.tube(np.stack([p[0]+am*np.cos(t*38),lo+(hi-lo)*t,p[2]+am*np.sin(t*38)],1),.075,COPPER if i%2 else SILV,6,imp=.7)
    m.cyl(1.75,4.1,4.6,GOLD,36);m.cyl(1.35,1.9,4.1,GOLD,36,side=lambda c:(lambda r:(np.where((np.abs(c['Q'][:,1]-3.0)<.42)[:,None],np.array(CY)*(.8+.4*noise(c['Q'],1.5))[:,None],r[0]),r[1],r[2]))(OLDG(c)),imp=1.3)
    for y in(2.35,3.65):m.torus(1.38,.1,SILV,40,8,t=(0,y,0))
    for p,a in ring(8,1.35,1.75): m.cyl(.13,1.55,1.95,GOLD,8,t=(p[0]*.8,0,p[2]*.8),imp=.7)
    m.cyl(1.0,15.9,16.5,GOLD,28)
    for p,a in ring(6,2.6,16.1): m.cyl(.3,16.05,16.7,SILV,12,t=(p[0],0,p[2]),imp=.8)

# ================= expansion: valuables =================
def leaf(a,b): return lambda c:(lerp(a,b,noise(c['Q'],1.5)),.5,.4)
def tubeM(m,pts,r,mat,n=7,seg=10,**k): m.tube(spline(pts,n),r,mat,seg,**k)
@item('gilded_watch','Gilded Pocket Watch','Watch',"A gold pocket watch stopped at 04:17. The engraving inside the lid was a love letter until somebody scratched it out.",340000,1,1,.15,-18,58)
def _(m):
    m.lathe([[(0,0),(2.4,0)],spline([(2.4,0),(2.9,.25),(2.95,.6),(2.75,.95)],6),[(2.75,.95),(2.45,1.05)],[(2.45,1.05),(2.35,.85)]],GOLD,56)
    R=['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI'];tx=text([(.5+.36*np.sin(i*np.pi/6),.5-.36*np.cos(i*np.pi/6),s,.075) for i,s in enumerate(R)]+[(.5,.33,'NORVINSK',.04)],0,768,768)
    def dial(c):
        x,z=c['Q'][:,0],c['Q'][:,2];r=np.hypot(x,z);a=np.arctan2(z,x);col=lerp((.90,.87,.78),(.80,.75,.62),noise(c['Q'],1.5));t=sample(tx,.5+x/4.7,.5-z/4.7);k=(np.abs((a*30/np.pi)%1-.5)>.42)&(r>2.1)&(r<2.25)|(np.abs(r-2.27)<.015)|(np.abs(np.hypot(x,z+.95)-.48)<.02);col=lerp(col,np.tile((.06,.05,.05),(len(r),1)),np.maximum(t,k));return col,.5,.3
    m.lathe([[(2.35,.85),(0,.85)]],dial,56,imp=2)
    for ang,L,w in((128.5,1.15,.13),(102,1.75,.09)): m.hull([(0,.95,-.3),(-w,.95,.2),(w,.95,.2),(0,.95,L),(0,1.02,.2),(0,.92,.2)],flat((.05,.06,.16),.8,.7),M=rot(ay=ang),imp=2)
    m.cyl(.12,.85,1.06,GOLD,12);m.cyl(.36,2.85,3.6,OLDG,18,M=rot(ax=90),t=(0,.55,0));m.torus(.62,.11,GOLD,32,10,t=(0,.55,4.1))
    for i in range(6): m.torus(.27,.075,GOLD,16,8,M=rot(ax=90*(i%2),ay=20*i),t=(.35+.36*i*np.cos(.35*i),.42,4.75+.12*i-.15*i*i*.6))

@item('black_pearls','String of Black Pearls','Pearls',"Forty natural black pearls, matched by hand over eleven years. They came up for sale the day after their owner disappeared.",430000,1,1,.1,-20,50)
def _(m):
    
    def pearl(c):
        q=c['P'];N=c['N'];h=N[:,1]*2.2+N[:,0]*1.3+noise(q,.3,2)*3;iri=.5+.5*np.cos(h[:,None]+np.array([0,2.1,4.2]));return lerp((.17,.17,.21),(.30,.30,.36),noise(q,.9,2))+iri*np.array([.20,.17,.24]),.95,.95
    f=lambda a:np.array([(2.35+.40*np.sin(3*a+.6)+.18*np.cos(2*a))*np.cos(a)*1.05,0,(2.35+.40*np.sin(3*a+.6)+.18*np.cos(2*a))*np.sin(a)*.95])
    dn=np.linspace(0,2*np.pi,2001);pp=np.array([f(a) for a in dn]);L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pp,axis=0),axis=1))]);n=22;R=L[-1]/n/2*.985
    for i in range(n):
        a=np.interp((i+.5)/n*L[-1],L,dn);p=f(a)
        if i==5:m.sphere(R,GOLD,20,t=p+[0,R,0],imp=1.5);m.cut(R*.62,R*.5,RED,n=8,t=p+[0,2*R-.02,0],imp=2)
        else:m.sphere(R,pearl,22,t=p+[0,R,0])

@item('sunken_coins','Sunken Treasury Coins','Coins',"Gold coins from a shipwreck that three countries claim. The salvage crew's paperwork lists them as ballast.",490000,1,1,.6,-25,38)
def _(m):
    def face(c):
        q=c['Q'];x,z=q[:,0],q[:,2];r=np.hypot(x,z);a=np.arctan2(z,x);col,g,s=OLDG(c);col=col*1.15
        if abs(c['N'].mean(0)@np.array([0,1,0]))>.3 or True:
            st=r<(.62+.18*np.cos(6*a));e=(np.abs(r-(.62+.18*np.cos(6*a)))<.05);d=(np.abs((a*16/np.pi)%1-.5)<.22)&(np.abs(r-1.08)<.06);k=np.where(e|d,.5,np.where(st,1.12,.92));col=col*k[:,None]
        return np.clip(col,0,1),g,s
    g=np.random.default_rng(5)
    def coin(M,t): R=1.3;h=.2;m.lathe([[(0,0),(1.18,0)],[(1.18,0),(R,.03),(R,h-.03),(1.18,h)]],GOLD,30,M=M,t=t);m.lathe([[(1.18,h),(0,h)]],face,30,M=M,t=t)
    for (x,z,n) in((-1.35,.5,8),(1.25,1.1,5),(.55,-1.5,3)):
        for i in range(n): coin(rot(ay=g.uniform(0,360)),(x+g.uniform(-.1,.1),i*.205,z+g.uniform(-.1,.1)))
    coin(rot(az=-27,ay=20)@rot(ax=4),(-1.0,.55,-1.7));coin(rot(az=38,ay=65),(2.7,.75,-.9));coin(rot(ay=40),(-2.9,0,-1.2));coin(rot(ax=-62,ay=-12),(.65,1.15,-.35+.2))

@item('moon_vase','Porcelain Moon Vase','Moon Vase',"Hand-painted porcelain from a palace kiln that only ran for nine years. It has survived everything except your backpack.",640000,1,2,.9,-15,12)
def _(m):
    def porc(c):
        q=c['Q'];y=q[:,1];a=np.arctan2(q[:,2],q[:,0]);base=lerp((.86,.88,.90),(.93,.94,.95),noise(q,.6));ink=np.zeros(len(y))
        for Y in(.75,1.0,7.35,7.6,8.9): ink=np.maximum(ink,1-step(np.abs(y-Y),.03,.07))
        w=.18*np.sin(a*9);ink=np.maximum(ink,(1-step(np.abs(y-1.55-w),.05,.12)));ink=np.maximum(ink,1-step(np.abs(y-6.8-.16*np.sin(a*12)),.04,.10))
        for k in range(4):
            da=(a-k*np.pi/2+.35+np.pi)%(2*np.pi)-np.pi;u=da*2.7;v=y-4.2-.25*(-1)**k;r=np.hypot(u,v);t=np.arctan2(v,u);p=1.0*(.62+.38*np.abs(np.cos(2.5*t)));ink=np.maximum(ink,.55*(r<p)*(r>.28));ink=np.maximum(ink,(1-step(np.abs(r-p),.03,.08)));ink=np.maximum(ink,(1-step(np.abs(r-.28),.03,.07)));ink=np.maximum(ink,.5*((np.abs(np.sin(2.5*t))<.10)&(r<p)))
        vine=np.abs(noise(q*[1,1,1]+7,.9,2)-.5)<.012;ink=np.maximum(ink,.55*vine*((y>2)&(y<6.5)));return lerp(base,np.tile((.05,.12,.48),(len(y),1)),np.clip(ink,0,1)),.92,.7
    m.lathe([[(0,0),(1.35,0)],spline([(1.35,0),(1.4,.35),(1.9,1.4),(2.65,3.2),(2.75,4.6),(2.1,6.4),(1.15,7.4),(.95,8.2),(1.25,9.0),(1.3,9.15)],9),spline([(1.3,9.15),(1.2,9.22),(1.05,9.0)],4)],porc,60,imp=1.3);m.lathe([spline([(1.05,9.0),(.8,8.2),(.95,7.4),(.6,6.9),(0,6.8)],6)],flat((.55,.57,.60)),40,imp=.5)

@item('damascus_dagger','Damascus Ceremonial Dagger','Dagger',"A folded-steel dagger with a gold hilt, made to be worn and never used. There is a nick in the edge that suggests otherwise.",790000,1,2,.5,-8,10,-28)
def _(m):
    def dam(c):
        q=c['Q'];w=noise(q*[1.,.30,1.],1.1,2);l=.5+.5*np.sin(w*34+np.abs(q[:,0])*16+q[:,1]*1.1);return lerp((.26,.27,.30),(.70,.72,.76),step(l,.15,.85)),.75,.85
    P=[]
    for y,w,t in((3.7,.62,.16),(6.0,.74,.17),(8.0,.55,.13),(9.6,.28,.08)): P+=[(-w,y,0),(w,y,0),(0,y,-t),(0,y,t)]
    m.hull(P+[(0,10.6,0)],dam,imp=1.4)
    m.lathe([spline([(0,-.55),(.45,-.4),(.55,0),(.35,.35)],6),spline([(.35,.35),(.42,.9),(.34,1.6),(.42,2.3),(.34,3.0)],6),[(.34,3.0),(.5,3.15)]],GOLD,28)
    for i in range(7): m.torus(.40,.055,OLDG,24,8,t=(0,.7+i*.33,0),M=rot(ax=14))
    tubeM(m,[(-1.75,3.95,0),(-1.4,3.45,0),(-.6,3.4,0),(0,3.45,0),(.6,3.4,0),(1.4,3.45,0),(1.75,3.95,0)],.2,GOLD,6,12)
    for s in(-1,1): m.sphere(.28,GOLD,16,t=(s*1.8,4.05,0))
    m.lathe([[(0,3.1),(.62,3.15)],[(.62,3.15),(.62,3.75)],[(.62,3.75),(0,3.8)]],GOLD,24)
    for z in(-1,1): m.cut(.34,.28,RED,n=8,M=rot(ax=z*90),t=(0,3.45,z*.6),imp=2);m.cut(.24,.2,RED,n=8,M=rot(ax=z*90),t=(0,-.05,z*.5),imp=2)

@item('ancient_amber','Amber with Ancient Wasp','Amber',"Golden amber with a wasp sealed inside, perfect down to the wings. It is forty million years old and still looks annoyed.",870000,1,1,.2,-15,34)
def _(m):
    s=trimesh.creation.icosphere(4,1.);v=np.array(s.vertices);d=1+.16*(noise(v,1.1,3)-.5)*2;P=v*d[:,None]*[2.7,1.5,2.2];n=trimesh.Trimesh(P,s.faces,process=False).vertex_normals;P[:,1]+=1.6
    el=lambda x,z,cx,cz,a,b,r=0:((np.cos(r)*(x-cx)+np.sin(r)*(z-cz))/a)**2+((-np.sin(r)*(x-cx)+np.cos(r)*(z-cz))/b)**2
    def amb(c):
        q=c['Q'];n=noise(q,.8,4);col=lerp((.50,.17,.015),(.96,.58,.09),step(n,.28,.72));h=(q[:,1]-1.6)/1.5;col=col*(.72+.38*np.clip(h,0,1))[:,None];b=noise(q+5,3.2,1)>.82;col=np.where(b[:,None],np.minimum(col*1.45+.05,1),col)
        if True:
            x,z=q[:,0]+.1,q[:,2]+.25;top=c['N'][:,1]>.15;ink=0*x
            for e in(el(x,z,0,.72,.24,.24),el(x,z,0,.28,.33,.32),el(x,z,0,-.45,.30,.52)): ink=np.maximum(ink,1-step(e,.75,1.1))
            stripe=(np.abs((z/.24)%1-.5)<.16)&(z<-.05)
            for sg in(-1,1):
                w=el(x,z,sg*.72,.02,.70,.20,sg*.45);ink=np.maximum(ink,.42*(w<1));ink=np.maximum(ink,.8*(np.abs(w-1)<.12))
                for k,(ex,ez) in enumerate(((.95,.95),(1.05,.35),(.95,-.55))):
                    A=np.array([sg*.2,.4-.15*k]);B=np.array([sg*ex,ez+.1]);t=np.clip(((x-A[0])*(B-A)[0]+(z-A[1])*(B-A)[1])/((B-A)@(B-A)),0,1);dd=np.hypot(x-A[0]-t*(B-A)[0],z-A[1]-t*(B-A)[1]+.12*np.sin(t*np.pi));ink=np.maximum(ink,1-step(dd,.02,.055))
                A=np.array([sg*.1,.9]);B=np.array([sg*.5,1.35]);t=np.clip(((x-A[0])*(B-A)[0]+(z-A[1])*(B-A)[1])/((B-A)@(B-A)),0,1);ink=np.maximum(ink,1-step(np.hypot(x-A[0]-t*(B-A)[0],z-A[1]-t*(B-A)[1]),.015,.045))
            dark=np.where((stripe&(np.abs(x)<.3))[:,None],(.42,.20,.02),(.07,.03,.01));col=lerp(col,dark,ink*top*.92)
        return np.clip(col,0,1),.93,.85
    f=s.faces;fn=trimesh.Trimesh(P,f,process=False).face_normals;k=np.abs(fn*[.7,1.5,.7]).argmax(1)*2+(np.take_along_axis(fn,np.abs(fn*[.7,1.5,.7]).argmax(1)[:,None],1)[:,0]>0)
    for i in range(6):
        t=f[k==i];u,inv=np.unique(t,return_inverse=True);p=P[u];q=np.delete(p,i//2,1);lo=q.min(0);sz=np.ptp(q,axis=0);m.add(p,n[u],(q-lo)/sz,inv.reshape(-1,3),amb,*sz,imp=1.4 if i==3 else 1)

@item('sapphire_scarab','Sapphire Scarab','Scarab',"A sapphire scarab from a tomb that was sealed twice. The second seal was the one that carried a warning.",1400000,1,1,.35,-28,44)
def _(m):
    def shell(c):
        q=c['Q'];x,z=q[:,0],q[:,2];n=noise(q,1.1,4);col=lerp((.02,.07,.42),(.10,.34,.88),step(n,.3,.7));g=np.abs(np.sin(np.abs(x)*7))<.10;col=np.where(((np.abs(x)<.045)|(np.abs(z-.75)<.05))[:,None],(.80,.58,.14),col*np.where(g&(z<.7),.6,1)[:,None]);return col,.93,.9
    s=24;th=np.linspace(0,np.pi/2,14);ph=np.linspace(0,2*np.pi,49);G=np.stack([1.75*np.outer(np.sin(th),np.cos(ph)),.35+1.35*np.outer(np.cos(th),np.ones(49)),2.3*np.outer(np.sin(th),np.sin(ph))],-1);N=norm((G-[0,.35,0])/np.array([1.75,1.35,2.3])**2);m.grid(G,shell,N=N,imp=1.4)
    m.hull([(a*1.72*np.cos(p),y,a*2.27*np.sin(p)) for p in np.linspace(0,2*np.pi,28,endpoint=False) for y,a in((.1,.94),(.38,1.03))],GOLD)
    m.sphere(.85,shell,24,M=np.diag([1.15,.8,.75]),t=(0,.7,2.5));
    for sg in(-1,1):
        m.sphere(.17,flat((.75,.05,.06),.95,.9),12,t=(sg*.6,.95,2.95));tubeM(m,[(sg*.35,.7,3.0),(sg*.6,.75,3.5),(sg*.25,.7,3.8)],.1,GOLD,5,8)
        for z,o in((1.7,1.1),(.1,.1),(-1.4,-1.1)): tubeM(m,[(sg*1.4,.4,z),(sg*2.2,.75,z+o*.35),(sg*2.75,.15,z+o*.8),(sg*3.0,.1,z+o*1.25)],np.linspace(.17,.08,16),GOLD,5,8)
    m.cut(.42,.35,RED,n=10,t=(0,1.72,-.35),imp=2);m.lathe([[(.5,1.6),(.5,1.75),(.4,1.8)]],GOLD,24,t=(0,0,-.35))

@item('fire_opal_egg','Fire Opal Egg','Opal Egg',"An egg carved from a single fire opal and held in golden claws. It is warm, and the jeweler who set it swore that it moved.",3700000,1,2,1.2,-20,12)
def _(m):
    def opal(c):
        q=c['Q'];y=q[:,1]-5.1;a=np.arctan2(q[:,2],q[:,0]);r=np.floor(y/.52);u=(a*8/np.pi+.5*(r%2))%1-.5;v=y/.52-r;d=np.hypot(u*1.15,(v-.95)*.95);sc=step(d,.55,.98);h=noise(q,.8,3)*13+y*.7+r*.4+np.floor(a*8/np.pi+.5*(r%2))*1.9;iri=.5+.5*np.cos(h[:,None]+np.array([0.,1.5,3.6]));col=lerp((.72,.13,.03),(.98,.50,.10),noise(q,.9,3));col=col*.62+iri*np.array([.45,.42,.40]);return np.clip(col*(1.08-.62*sc)[:,None],0,1),.93,.9
    t=np.linspace(-np.pi/2,np.pi/2,30);R=2.3*np.cos(t)*(1-.13*np.sin(t));m.lathe([np.stack([np.maximum(R,0),5.1+3.1*np.sin(t)],1)],opal,60,imp=1.4)
    m.lathe([[(0,0),(2.0,0)],spline([(2.0,0),(2.15,.25),(1.9,.5)],5),spline([(1.9,.5),(1.0,.8),(.7,1.3),(1.1,1.8)],6),[(1.1,1.8),(0,1.9)]],GOLD,44)
    for p,a in ring(5,1,0,.3):
        f=lambda r,y:(r*np.cos(a),y,r*np.sin(a));tubeM(m,[f(.9,1.6),f(1.75,2.1),f(2.32,3.3),f(2.5,4.6),f(2.3,5.8)],np.concatenate([np.linspace(.24,.2,18),np.linspace(.19,.06,11)]),GOLD,7,10);m.cut(.2,.18,RED,n=6,M=outward(a,-25),t=f(1.95,.32),imp=1.6)

@item('sovereign_scepter',"Sovereign's Scepter",'Scepter',"The scepter of a ruling house, solid gold from end to end. Whoever holds it gets to make the rules, at least until the extract.",4700000,1,3,1.9,-15,8,0)
def _(m):
    m.lathe([spline([(0,0),(.55,.1),(.75,.6),(.5,1.1),(.35,1.4)],7),spline([(.35,1.4),(.55,1.6),(.35,1.8)],5),[(.35,1.8),(.35,12.5)],spline([(.35,12.5),(.6,12.7),(.8,13.1),(.5,13.5),(.4,13.8)],6)],GOLD,32)
    for i in range(3):
        t=np.linspace(0,1,60);a=t*4*2*np.pi+i*2*np.pi/3;m.tube(np.stack([.38*np.cos(a),2.0+4.2*t,.38*np.sin(a)],1),.08,OLDG,6)
    for y in(6.5,9.2,12.2): m.torus(.42,.14,GOLD,28,10,t=(0,y,0))
    def velv(c):n=noise(c['Q'],5,3);return lerp((.16,.01,.03),(.42,.02,.07),n),.12,.1
    m.lathe([[(.41,6.7),(.41,9.0)]],velv,28)
    m.sphere(1.55,lambda c:(lambda n:(lerp((.03,.05,.30),(.10,.22,.70),step(n,.3,.7)),.93,.9))(noise(c['Q'],.9,4)),32,t=(0,15.3,0),imp=1.3)
    for ay in(0,90): 
        t=np.linspace(0,2*np.pi,49)[:-1];m.tube(np.stack([1.62*np.cos(t),15.3+1.62*np.sin(t),0*t],1)@rot(ay=ay+20).T,.13,GOLD,10,True)
    m.torus(1.62,.14,GOLD,48,10,t=(0,15.3,0))
    for p,a in ring(8,1.72,15.3): m.cut(.2,.18,RED if int(round(a*4/np.pi))%2 else WHT,n=6,M=outward(a),t=p,imp=1.7)
    m.lathe([spline([(.25,16.85),(.5,17.05),(.25,17.3)],5)],GOLD,24);m.cut(.62,.75,RED,n=8,M=rot(ax=0),t=(0,17.9,0),imp=2)

@item('winter_star','The Winter Star Diamond','Winter Star',"A blue-white diamond with no recorded sale, because every owner lost it instead. It is the most valuable thing you will ever carry out of a raid.",9500000,1,1,.2,-16,30)
def _(m):
    m.lathe([[(0,0),(1.9,0)],spline([(1.9,0),(2.05,.2),(1.85,.42)],5),spline([(1.85,.42),(1.0,.65),(.55,1.1),(.62,1.5)],6),[(.62,1.5),(0,1.55)]],PLAT,44)
    ICE=(.62,.22,.07);m.cut(2.15,1.95,ICE,n=12,t=(0,3.35,0),imp=1.5)
    for p,a in ring(6,1,0,.5):
        f=lambda r,y:(r*np.cos(a),y,r*np.sin(a));tubeM(m,[f(.5,1.3),f(1.1,1.75),f(1.85,2.7),f(2.28,3.4),f(2.0,3.72)],np.linspace(.16,.09,29),PLAT,7,10)
    for p,a in ring(12,1.95,.21): m.cut(.15,.14,(1.6,.7,.08),n=6,M=outward(a),t=p,imp=1.6)

# ================= expansion: tech =================
OLIVE=metal((.20,.23,.15),.8,1.,.3,.25,.02);RUB=metal((.06,.06,.065),.9,2.,.25,.2,.02)
@item('battery_array','Solid-State Battery Array','Battery',"A prototype battery that charges in nine seconds and lasts for nine years. The oil company that bought the patent would like it back.",360000,1,1,.9,-28,34)
def _(m):
    m.box(6.2,.5,4.6,RUB,.12,t=(0,.25,0));m.box(6.2,.45,4.6,RUB,.12,t=(0,4.4,0))
    def cell(c):
        q=c['Q'];y=q[:,1];col=lerp((.05,.30,.22),(.08,.46,.33),noise(q,1));col=np.where((y>3.2)[:,None],(.70,.72,.74),col);k=np.abs(y-2.9)<.07;col=np.where(k[:,None],(.95,.80,.10),col);return col,.7,.5
    for x in(-2.0,0,2.0):
        for z in(-1.2,1.2): m.lathe([[(.92,.5),(.92,4.2)]],cell,28,t=(x,0,z))
    for x in(-3.0,3.0):
        for z in(-2.2,2.2): m.box(.3,4.2,.3,STEEL,.05,t=(x,2.3,z))
    def top(c):
        x,z=c['Q'][:,0],c['Q'][:,2];col,g,s=PCB(c);b=(np.abs(z)<.35)&(np.abs(x)<2.2);i=np.floor((x+2.2)/.88);on=b&(((x+2.2)/.88)%1<.75);col=np.where(on[:,None]&(i<4)[:,None],(.20,.95,.45),np.where(on[:,None],(.10,.18,.14),col));return col,.7,.5
    m.box(5.2,.14,3.6,top,.03,t=(0,4.68,0),imp=1.4)
    for x,cc in((-1.9,(.75,.07,.06)),(1.9,(.04,.04,.05))): m.cyl(.36,4.7,5.2,COPPER,18,t=(x,0,-1.25));m.torus(.42,.12,flat(cc),24,8,t=(x,4.82,-1.25))

@item('field_radio','Encrypted Field Transceiver','Fieldcom',"A military radio that hops channels a thousand times a second. The last message on it is still waiting for an answer.",430000,1,2,1.3,-26,16)
def _(m):
    m.box(4.6,7.2,2.2,OLIVE,.28,t=(0,3.6,0),imp=1.1)
    for y in(.35,6.85): m.box(4.85,.6,2.45,RUB,.15,t=(0,y,0))
    tx=text([(.05,.0,'',.1),(.5,.24,'CH 0417  ENC',.17),(.5,.52,'148.250',.32),(.5,.82,'NO REPLY',.15)],0,512,256)
    def scr(c):
        q=c['Q'];col=np.tile((.03,.12,.07),(len(q),1)).astype(float)
        if c['N'][0][2]<-.9:t=sample(tx,.5+q[:,0]/3.0,.5-q[:,1]/1.5);col=lerp(col,np.tile((.45,1.,.55),(len(q),1)),t);col=col*(.85+.15*(np.abs((q[:,1]/.06)%1-.5)>.2))[:,None]
        return col,.9,.6
    m.box(3.5,2.0,.2,BLACK,.05,t=(0,5.3,-1.12));m.box(3.1,1.6,.2,scr,.03,t=(0,5.3,-1.18),imp=2)
    for r in range(4):
        for k in range(3):
            lb='123456789*0#'[r*3+k];ti=text([(.5,.5,lb,.8)],0,96,64)
            def key(c,ti=ti):
                q=c['Q'];col=np.tile((.12,.12,.12),(len(q),1)).astype(float)
                if c['N'][0][2]<-.9: col=lerp(col,np.tile((.85,.85,.75),(len(q),1)),sample(ti,.5+q[:,0]/.8,.5-q[:,1]/.5))
                return col,.4,.3
            m.box(.85,.52,.25,key,.06,t=(-1.05+k*1.05,3.6-r*.72,-1.15),imp=1.3)
    m.cyl(.32,7.1,7.7,STEEL,18,t=(-1.6,0,0));m.tube(np.stack([[-1.6]*2,[7.6,12.0],[0]*2],1),.17,RUB,12);m.sphere(.24,RUB,12,t=(-1.6,12.0,0))
    for x in(0,1.4): m.cyl(.45,7.1,7.75,RUB,14,t=(x,0,0));m.box(.08,.05,.4,flat((.9,.9,.85)),.01,t=(x,7.77,-.15))
    m.box(.2,1.3,1.0,flat((.70,.28,.04)),.06,t=(-2.38,4.9,0))

@item('thermal_sensor','Thermal Targeting Sensor','ThermSensor',"The eye out of an attack helicopter, still sealed in its housing. It can see a warm engine from eleven kilometers away.",550000,1,1,1.6,-38,20)
def _(m):
    M=rot(ax=-90)
    m.lathe([[(0,-2.6),(2.1,-2.6)],[(2.1,-2.6),(2.3,-2.4),(2.3,1.6),(2.1,1.8)],[(2.1,1.8),(2.0,1.8)],[(2.0,1.8),(2.0,2.6)],[(2.0,2.6),(2.25,2.7),(2.25,3.3),(2.05,3.4)],[(2.05,3.4),(1.75,3.4)],[(1.75,3.4),(1.7,2.9)]],DARK,48,M=M,t=(0,2.9,0))
    def lens(c):
        q=c['Q'];r=np.hypot(q[:,0],q[:,2]);a=np.arctan2(q[:,2],q[:,0]);col=lerp((.30,.03,.10),(.95,.42,.05),step(r,.1,1.6));h=np.exp(-((q[:,0]+.6)**2+(q[:,2]-.7)**2)/.12)+.5*np.exp(-((q[:,0]-.7)**2+(q[:,2]+.7)**2)/.05);v=.5+.5*np.sin(r*5+a);return np.clip(lerp(col,np.tile((.30,.12,.55),(len(r),1)),v*.45)+h[:,None]*.6,0,1),.95,.95
    m.lathe([spline([(1.7,2.9),(1.2,3.12),(.6,3.24),(0,3.28)],6)],lens,44,M=M,t=(0,2.9,0),imp=1.8)
    for y in(-1.8,-1.2,-.6): m.torus(2.32,.13,STEEL,48,8,M=M,t=(0,2.9,-y*-1))
    m.box(3.4,.5,3.6,STEEL,.08,t=(0,.25,.2));m.box(1.6,.8,2.4,DARK,.1,t=(0,.7,.2))
    for x in(-1.3,1.3):
        for z in(-1.2,1.6): m.cyl(.22,.45,.62,GOLD,6,t=(x,0,z))
    def lab(c):
        q=c['Q'];col=np.tile((.78,.66,.08),(len(q),1)).astype(float);k=(np.abs((q[:,2]/.18)%1-.5)<.22)&(np.abs(q[:,0])<.32);col[k]=(.05,.05,.05);return col,.4,.3
    m.box(.9,.08,1.5,lab,.02,t=(0,5.22,.5),imp=1.5);tubeM(m,[(0,3.4,2.6),(0,3.6,3.5),(.9,2.4,4.0),(1.3,.6,3.4),(1.0,.4,2.2)],.24,RUB,8,12);m.cyl(.5,2.4,2.9,GOLD,16,M=rot(ax=90),t=(0,3.4,0))

@item('silicon_wafer','Etched Silicon Wafer','Wafer',"A finished wafer from a chip plant that no longer exists. Each square is a processor two generations ahead of anything in the stores.",620000,1,1,.1,-20,48)
def _(m):
    def waf(c):
        q=c['Q'];x,z=q[:,0],q[:,2];r=np.hypot(x,z);p=.62;gx,gz=(x/p)%1,(z/p)%1;st=(gx<.07)|(gz<.07);ix,iz=np.floor(x/p),np.floor(z/p);full=(np.hypot((ix+.5)*p,(iz+.5)*p)<2.85);h=x*.75+z*.45+.8*np.sin(z*.6);iri=.5+.45*np.cos(h[:,None]*1.6+np.array([0,2.1,4.2]));blk=np.where((gx>.12)&(gx<.5)&(gz>.12)&(gz<.6),.78,np.where((gx>.55)&(gz>.55),1.15,.95));col=iri*.62*blk[:,None]+.10;col=np.where(st[:,None]|~full[:,None],np.array([.42,.43,.47])*(.9+.2*iri[:,:1]),col);return np.clip(col,0,1),.95,.95
    m.lathe([[(0,.42),(3.2,.42)],[(3.2,.42),(3.25,.47),(3.2,.52)],[(3.2,.52),(0,.52)][::1]],waf,64,imp=1.5)
    m.lathe([[(3.25,0),(3.9,0)],[(3.9,0),(4.0,.12),(4.0,.75),(3.9,.87)],[(3.9,.87),(3.35,.87)],[(3.35,.87),(3.25,.6),(3.25,0)]],RUB,64)
    for p,a in ring(6,3.42,.62): m.box(.5,.16,.35,GOLD,.04,M=rot(ay=-np.degrees(a)),t=(p[0]*.97,.62,p[2]*.97))
    tx=text([(.5,.5,'LOT 77-A',.75)],0,256,64)
    def tag(c):q=c['Q'];t=sample(tx,.5+q[:,0]/1.7,.5-q[:,2]/.42) if c['N'][0][1]>.9 else 0*q[:,0];return lerp(np.tile((.85,.85,.82),(len(q),1)),np.tile((.05,.05,.05),(len(q),1)),t),.4,.3
    m.box(1.8,.08,.46,tag,.02,t=(0,.9,-3.63),imp=2)

@item('cyberdeck','Rugged Cyberdeck Terminal','Cyberdeck',"A homemade hacking terminal in a combat case. The owner left a session open, and it is connected to something large.",990000,2,2,2.6,-24,30)
def _(m):
    m.box(10,1.3,6.6,OLIVE,.25,t=(0,.65,0));
    for x in(-4.8,4.8):
        for z in(-3.1,3.1): m.box(1.0,1.5,1.0,RUB,.2,t=(x,.7,z))
    m.box(9.0,.12,5.4,BLACK,.03,t=(0,1.32,0))
    g=np.random.default_rng(3)
    for r in range(5):
        for k in range(13):
            if r==4 and 3<k<9:continue
            col=(.62,.22,.04) if(r,k)in((0,0),(2,12),(4,12)) else (.17,.18,.19);m.box(.52,.24,.52,flat(col,.35,.3),.07,t=(-3.75+k*.62,1.48,1.55-r*.66),imp=.6)
    m.box(3.0,.24,.52,flat((.17,.18,.19),.35,.3),.07,t=(-.03,1.48,-1.09));m.cyl(.32,1.35,1.75,flat((.75,.08,.05),.7,.5),20,t=(4.2,0,.8),bev=.1)
    M=rot(ax=18);t0=(0,1.3,2.9);m.box(10,5.8,.7,OLIVE,.25,M=M,t=np.array(t0)+M@[0,3.0,.2])
    lines=['> uplink ..... OK','> bypass layer 7','  [########--] 82%','> 14 nodes found','> trace: none','> _']
    from PIL import ImageFont;tx=text([(.33,.12+.155*i,s,.092) for i,s in enumerate(lines)],0,1024,512,'DejaVuSansMono-Bold')
    def scr(c):
        q=c['Q'];x,y=q[:,0],q[:,1];col=np.tile((.012,.05,.06),(len(q),1)).astype(float)
        if c['N'][0][2]<-.9:
            t=sample(tx,.5+x/8.4,.5-y/4.4);col=lerp(col,np.tile((.25,.95,.75),(len(q),1)),t);gx=(x-1.2)/2.6;gy=(y+.2)/2.6;ins=(gx>0)&(gx<1)&(np.abs(gy)<.55);w=np.abs(gy-.32*np.sin(gx*9)*np.exp(-gx))<.014;gr=(np.abs((gx*6)%1-.5)>.47)|(np.abs((gy*6)%1-.5)>.47);col=np.where((ins&gr)[:,None],(.03,.22,.24),col);col=np.where((ins&w)[:,None],(1.,.55,.12),col)
        return col,.92,.6
    m.box(8.8,4.7,.12,BLACK,.03,M=M,t=np.array(t0)+M@[0,3.0,-.2]);m.box(8.4,4.4,.12,scr,.02,M=M,t=np.array(t0)+M@[0,3.0,-.25],imp=1.6)
    for x in(-3.6,3.6): m.tube(np.array([[x-.7,1.35,2.95],[x+.7,1.35,2.95]]),.26,STEEL,12)
    for x in(-4.4,-3.8): m.tube(np.array(t0)+(np.array([[x,5.7,.3],[x,8.2,.3]])@M.T),.12,RUB,10)

@item('recon_drone','Phantom Recon Drone','ReconDrone',"A silent recon drone with a military camera and no serial number. Its memory card holds nine hours of footage of your hideout.",1350000,2,2,1.1,-30,34)
def _(m):
    m.hull([(sx*x,y,sz*z) for sx in(-1,1) for sz in(-1,1) for x,y,z in((1.5,1.6,2.6),(1.9,2.1,2.2),(1.2,2.9,1.8),(1.7,1.6,2.2),(1.9,2.1,1.4))],DARK,imp=1.3)
    m.box(1.5,.12,2.0,glow((.95,.30,.05),2),.04,t=(0,2.93,0),imp=1.3)
    for sx in(-1,1):
        for sz in(-1,1):
            c=np.array([sx*4.3,2.5,sz*4.1]);m.tube(np.array([[sx*1.2,2.1,sz*1.4],c]),np.array([[.42,.26],[.28,.2]]),STEEL,12);m.cyl(.62,2.1,3.05,DARK,22,t=(c[0],0,c[2]));m.cyl(.2,3.05,3.3,GOLD,12,t=(c[0],0,c[2]))
            m.torus(2.35,.13,RUB,44,8,t=(c[0],2.95,c[2]));
            for k in range(3): a=k*np.pi/3+.4*sx;d=np.array([np.cos(a),0,np.sin(a)]);m.tube(np.array([[c[0],2.4,c[2]],[c[0],2.9,c[2]]]) if 0 else np.array([c+[0,-.1,0],c+d*2.33+[0,.42,0]]),.07,RUB,6)
            for b in(0,1):
                a=.7*sx+.5*sz+b*np.pi;d=np.array([np.cos(a),0,np.sin(a)]);e=np.array([-d[2],0,d[0]]);o=np.array([c[0],3.25,c[2]]);m.hull([o+d*.1+e*.12,o+d*.1-e*.12,o+d*.9+e*.27+[0,.05,0],o+d*.9-e*.2,o+d*2.1+e*.12+[0,.03,0],o+d*2.1-e*.08,o+d*.9+[0,.10,0],o+d*2.1+[0,.06,0],o+d*.1+[0,.08,0]],flat((.24,.25,.27),.7,.5))
            m.tube(np.array([[c[0],2.1,c[2]],[c[0],.9,c[2]]]),.13,RUB,8);m.sphere(.17,flat((.9,.08,.06) if sz>0 else (.1,.85,.3),.8,.6),10,t=(c[0],2.0,c[2]-.62))
    m.sphere(.95,DARK,28,t=(0,1.25,-2.0));m.cyl(.55,.55,1.05,STEEL,24,M=rot(ax=-90),t=(0,1.2,-2.0));L=lambda c:(lambda r:(lerp((.02,.03,.06),(.12,.30,.62),step(r,.1,.42)),.95,.95))(np.hypot(c['Q'][:,0],c['Q'][:,2]))
    m.lathe([spline([(.44,1.07),(.25,1.15),(0,1.18)],5)],L,24,M=rot(ax=-90),t=(0,1.2,-2.0),imp=2.5)

@item('guidance_core','Satellite Guidance Core','SatCore',"The navigation core of a spy satellite, wrapped in gold foil. It came down in the wrong country, and everyone has noticed.",2450000,2,2,4.,-30,24)
def _(m):
    def foil(c):
        q=c['Q'];e=.12;g=noise(q*[1,1.3,1],1.0,3)-noise(q*[1,1.3,1]+[e,e,e],1.0,3);g2=noise(q+9,2.4,2)-noise(q+9+[e,-e,e],2.4,2);col=lerp((.55,.31,.05),(1.,.78,.28),step(g*4+g2*2.2+.5,.12,.88));return col,.75,.85
    m.box(5.4,5.4,5.4,foil,.25,t=(0,4.0,0),imp=1.3)
    for x in(-1,1):
        for z in(-1,1): m.box(.5,6.0,.5,SILV,.08,t=(x*2.7,4.0,z*2.7));m.tube(np.array([[x*2.7,1.2,z*2.7],[x*3.3,0.1,z*3.3]]),.2,STEEL,10);m.cyl(.45,0,.18,STEEL,16,t=(x*3.3,0,z*3.3))
    def sol(c):
        q=c['Q'];x,y=q[:,0],q[:,1];col=lerp((.03,.05,.22),(.06,.12,.42),noise(q,1.2));k=(np.abs((x/.7)%1-.5)>.455)|(np.abs((y/.7)%1-.5)>.455)
        if abs(c['N'][0][2])>.9: col=np.where(k[:,None],(.66,.68,.72),col)
        return col,.92,.8
    for s in(-1,1): m.tube(np.array([[s*2.7,4.3,0],[s*3.8,4.3,0]]),.22,STEEL,10);m.box(3.5,4.9,.16,sol,.03,M=rot(ax=-12),t=(s*5.5,4.3,0),imp=1.1);m.box(3.7,.18,.24,SILV,.03,M=rot(ax=-12),t=(s*5.5,4.3+2.45,-.5));m.box(3.7,.18,.24,SILV,.03,M=rot(ax=-12),t=(s*5.5,4.3-2.45,.5))
    D=rot(ax=-28,ay=12);t=(0,7.6,0);pr=spline([(0,0),(.9,.12),(1.7,.5),(2.35,1.1)],6);m.lathe([pr],WHTM,44,M=D,t=t);m.lathe([[(2.35,1.1),(2.42,1.2),(2.3,1.2)]],SILV,44,M=D,t=t);m.lathe([(pr+[-.02,.08])[::-1]*[1,1]],WHTM,44,M=D,t=t)
    for p,a in ring(3,1.6,.55): m.tube(np.array([p,[0,1.9,0]])@D.T+t,.05,STEEL,6)
    m.sphere(.25,GOLD,14,t=D@[0,1.95,0]+t);m.cyl(.5,6.6,7.7,STEEL,18)
    def port(c):q=c['Q'];r=np.hypot(q[:,0],q[:,2]);return np.where((r<.55)[:,None],(.05,.45,.60),(.06,.06,.07))*(1-.6*(np.abs(r-.35)<.05))[:,None],.93,.9
    m.cyl(.95,2.65,3.0,SILV,28,M=rot(ax=-90),t=(0,4.4,0));m.lathe([[(.75,3.01),(0,3.01)]],port,28,M=rot(ax=-90),t=(0,4.4,0),imp=2)
def WHTM(c):return lerp((.74,.75,.77),(.90,.91,.92),noise(c['Q'],1.)),.6,.5

@item('neural_headset','Neural Interface Headset','NeuroLink',"A headset that reads thoughts before you finish having them. The test subjects all described the same dream.",3450000,2,2,.7,-34,18)
def _(m):
    a=np.linspace(-.25,np.pi+.25,44);P=np.stack([4.3*np.cos(a),4.2+4.6*np.sin(a),0*a],1);m.tube(P,np.stack([np.full(44,.22),np.full(44,.75)],1),WHTM,18,imp=1.2);m.tube(P*[.955,1,1]+[0,.15*0,0],np.stack([np.full(44,.14),np.full(44,.55)],1),RUB,14)
    for s in(-1,1):
        M=rot(az=-s*90);t=(s*4.25,2.9,0);m.lathe([[(0,-.55),(1.5,-.55)],spline([(1.5,-.55),(1.75,-.2),(1.7,.35),(1.4,.7)],6),[(1.4,.7),(0,.78)]],WHTM,40,M=M,t=t);m.torus(1.25,.42,RUB,36,12,M=M,t=(s*3.55,2.9,0))
        def ringm(c):q=c['Q'];r=np.hypot(q[:,0],q[:,2]);k=(np.abs(r-.85)<.10)|(r<.28);an=np.arctan2(q[:,2],q[:,0]);d=(np.abs((an*4/np.pi)%1-.5)<.10)&(r<.85)&(r>.28);return np.where((k|d)[:,None],(.35,.80,1.),(.07,.08,.10)),.92,.8
        m.lathe([[(1.15,.79),(0,.82)]],ringm,40,M=M,t=t,imp=2.2)
    for i,(x,z) in enumerate(((-2.6,-1.5),(0,-1.9),(2.6,-1.5),(-2.6,1.5),(0,1.9),(2.6,1.5))):
        y=4.2+4.6*np.sqrt(max(0,1-(x/4.3)**2));tubeM(m,[(x,y,0),(x,y+.1,z*.45),(x*.97,y-.35,z*.9),(x*.92,y-1.1,z)],.12,STEEL,6,8);m.lathe([[(0,-.12),(.42,-.12)],[(.42,-.12),(.42,.12)],[(.42,.12),(0,.12)]],GOLD,18,M=rot(ax=60*np.sign(z)),t=(x*.92,y-1.15,z))
    tubeM(m,[(-4.4,2.2,-1.2),(-4.2,1.4,-2.8),(-2.8,1.0,-4.0),(-1.6,1.1,-4.4)],.16,STEEL,8,10);m.sphere(.38,RUB,14,t=(-1.5,1.12,-4.42));m.box(2.2,.16,.55,glow((.30,.75,1.)),.05,t=(0,9.0,0),imp=1.6)

@item('bionic_hand','Military Bionic Hand','BionicHand',"A combat prosthetic with a grip that can crush an engine block. It still twitches now and then, even with no power connected.",4500000,1,2,1.5,-18,10)
def _(m):
    m.lathe([[(0,0),(1.55,0)],[(1.55,0),(1.7,.2),(1.7,1.1),(1.5,1.3)],[(1.5,1.3),(1.25,1.4)],[(1.25,1.4),(1.25,2.2)]],DARK,40);m.lathe([[(1.72,.5),(1.72,.8)]],glow((.95,.12,.08)),40)
    for k in(0,1,2): m.torus(1.27,.1,STEEL,36,8,t=(0,1.55+k*.25,0))
    m.hull([(sx*x,y,sz*z) for sx in(-1,1) for sz in(-1,1) for x,y,z in((1.2,2.2,.62),(1.85,3.6,.62),(1.95,5.1,.55),(1.35,2.4,.35),(2.05,4.4,.35))],WHTM,imp=1.2)
    m.box(2.3,1.9,.25,DARK,.12,t=(0,3.9,-.66));m.lathe([[(.62,0),(.62,.16)],[(.62,.16),(.48,.18)]],STEEL,28,M=rot(ax=-90),t=(0,3.9,-.76));m.lathe([[(.48,.12),(0,.14)]],glow((.95,.12,.08)),28,M=rot(ax=-90),t=(0,3.9,-.76),imp=2)
    def finger(b,az,curl,L,w=.38):
        p=np.array(b,float);ax=0
        for i,l in enumerate(L):
            ax-=curl[i];M=rot(az=az)@rot(ax=ax);d=M@np.array([0,1.,0]);side=M@np.array([1.,0,0]);m.tube(np.array([p-side*w*1.12,p+side*w*1.12]),w*.78,STEEL,14);k=w*(1-.1*i);m.box(k*2,l-.38,k*1.9,WHTM if i<2 else RUB,.12,M=M,t=p+d*l*.52);m.box(k*.5,l*.5,.1,GOLD if i==0 else DARK,.03,M=M,t=p+d*l*.52+M@np.array([0,0,-k*.98]),imp=.8);p=p+d*l
    for b,az,L in(((-1.45,5.35,0),7,(1.35,1.0,.85)),((-.5,5.5,0),2,(1.55,1.15,.9)),((.5,5.45,0),-3,(1.45,1.05,.88)),((1.45,5.2,0),-9,(1.15,.85,.75))): finger(b,az,(8,20,18),L)
    finger((-1.95,3.3,-.15),46,(18,16,14),(1.25,1.0,.8),.42)
    for x in(-.9,0,.9): tubeM(m,[(x*.9,1.6,1.2),(x*1.3,2.8,1.0),(x*1.2,4.2,.8),(x*1.1,5.2,.35)],.11,flat((.62,.05,.04) if x else (.08,.20,.55)),7,8)

@item('antimatter_trap','Antimatter Containment Trap','Antimatter',"A magnetic bottle holding less than a gram of antimatter. If it ever switches off, there will be nobody left to file the complaint.",9800000,2,2,5.5,-24,18)
def _(m):
    m.lathe([[(0,0),(4.6,0)],[(4.6,0),(4.8,.25),(4.8,.8),(4.5,1.1)],[(4.5,1.1),(2.2,1.3)],[(2.2,1.3),(0,1.3)]],DARK,56)
    m.lathe([[(4.82,.4),(4.82,.65)]],glow((.62,.18,.95)),56)
    C=np.array([0,6.6,0])
    def core(c):
        N=c['N'];n=noise(N*1.0,2.3,4);v=1-step(np.abs(n-.5),0,.07);return np.clip(lerp((.40,.08,.80),(.80,.45,1.),step(n,.3,.7))+v[:,None]*[.5,.5,.4],0,1)/(.4+.6*c['ao'])[:,None],.95,.9
    m.sphere(1.35,core,36,t=C,imp=1.6)
    for ay,ax,R in((0,90,3.9),(60,90,3.9),(120,90,3.9)):
        t=np.arange(72)/72*2*np.pi;P=np.stack([R*np.cos(t),R*np.sin(t),0*t],1)@rot(ay=ay).T+C;m.tube(P,.30,STEEL,12,True)
        for k in range(10):
            b=(k+.5)/10*2*np.pi
            if abs(np.cos(b))<.35:continue
            s=np.linspace(b-.13,b+.13,8);m.tube(np.stack([R*np.cos(s),R*np.sin(s),0*s],1)@rot(ay=ay).T+C,.46,COPPER if k%2 else GOLD,14)
    m.torus(3.95,.34,DARK,72,12,t=C)
    for p,a in ring(12,3.95,6.6,.5): m.sphere(.2,glow((.62,.18,.95)),10,t=p*[1.09,1,1.09])
    for s in(-1,1): m.lathe([[(1.0,s*4.5+0),(.95,s*3.2)][::s],[(.95,s*3.2),(.35,s*1.9)][::s],[(.35,s*1.9),(0,s*1.85)][::s]],SILV,32,t=C);m.torus(.98,.14,GOLD,32,8,t=C+[0,s*3.3,0])
    m.cyl(1.25,1.2,2.4,STEEL,32);m.cyl(1.25,10.7,11.4,STEEL,32);m.lathe([[(.7,11.42),(0,11.42)]],glow((.62,.18,.95)),24,imp=1.5)
    for p,a in ring(4,3.6,0,.5): m.box(1.1,.55,1.5,STEEL,.1,M=rot(ay=90-np.degrees(a)),t=(p[0],1.35,p[2]));m.box(.7,.1,.5,flat((.90,.70,.05)),.02,M=rot(ay=90-np.degrees(a)),t=(p[0],1.66,p[2]))

# ================= rarity =================
RARITY=dict(
 Common='admirals_compass golden_king gilded_watch black_pearls sunken_coins battery_array field_radio thermal_sensor',
 Uncommon='ruby_hourglass star_iron blood_signet moon_vase damascus_dagger ancient_amber photonic_memory silicon_wafer cyberdeck',
 Rare='platinum_ingot jeweled_chalice emerald_monolith jade_bi_disc neural_core sapphire_scarab holo_cube helix_accelerator recon_drone guidance_core',
 Epic='black_vault_drive bio_sample fusion_cell fire_opal_egg sovereign_scepter server_blade neural_headset bionic_hand',
 Legendary='celestial_sphere crimson_crown winter_star quantum_core antimatter_trap')
for _k,_v in RARITY.items():
    for _i in _v.split(): next(x for x in I if x['key']==_i)['rarity']=_k
TECH=set('photonic_memory holo_cube helix_accelerator server_blade quantum_core battery_array field_radio thermal_sensor silicon_wafer cyberdeck recon_drone guidance_core neural_headset bionic_hand antimatter_trap'.split())
assert len(I)==40 and all('rarity' in x for x in I) and sum(len(v.split()) for v in RARITY.values())==40

# ================= Tarkov pack: worn documents, folders and coins =================
def aged(mat,amt=1.,sat=.85,dirt=(.10,.075,.05),scr=1.):
    def m(c):
        col,g,s=mat(c);P=c['P'];col=np.asarray(col)*np.ones((len(P),3));g=g*np.ones(len(P));s=s*np.ones(len(P));L=col.mean(1,keepdims=True);col=L+(col-L)*sat
        n=noise(P,.55,5);n2=noise(P+40,2.6,4);gr=np.clip(step(n*.6+n2*.4,.46,.68)*.5+(1-step(c['ao'],.3,.8))*.7,0,1)*amt;col=lerp(col,np.array(dirt)*(.7+.6*n2)[:,None],gr*.75);k=np.zeros(len(P))
        for i,v in enumerate(((1,.25,.3),(-.35,.2,1),(.6,.9,-.5))):
            w=np.abs(((P@norm(np.array(v,float))*2.3+noise(P,.25,2)*3)%1)-.5);k=np.maximum(k,(w<.012+.010*n2)*(noise(P+i*13,1.1,2)>.56))
        return np.clip(col+(.07*k*scr*(g>.2))[:,None],0,1),g*(1-.5*gr),s*(1-.55*gr)
    return m
def worn(m,**k):
    for p in m.parts:
        if p['gem'] is None:p['mat']=aged(p['mat'],**k)
def page(W,H,draw,bg=(222,214,188)):
    im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im);import glob
    def F(s,mono=False,bold=True):return ImageFont.truetype(font_file('DejaVuSans'+('Mono' if mono else '')+('-Bold' if bold else '')),int(s))
    draw(im,d,F);return np.asarray(im)/255.
def lines(d,x0,x1,y,n,dy,col=(60,56,52),seed=1,w=5):
    r=np.random.default_rng(seed)
    for i in range(n):
        x=x0;end=x1-(r.uniform(.1,.6)*(x1-x0) if i%6==5 else r.uniform(0,.05)*(x1-x0))
        while x<end:
            l=r.uniform(14,58);d.rectangle([x,y,min(x+l,end),y+w],fill=col);x+=l+9
        y+=dy
    return y
def stamp(im,t,xy,s,col,ang,F,box=True):
    f=F(s);w=int(f.getlength(t))+44;h=int(s*1.7);l=Image.new('L',(w,h));q=ImageDraw.Draw(l);q.text((w/2,h/2),t,font=f,fill=215,anchor='mm')
    if box:q.rectangle([4,4,w-5,h-5],outline=215,width=7)
    a=np.asarray(l)*(.45+.55*(np.random.default_rng(3).random((h//6+1,w//6+1)).repeat(6,0).repeat(6,1)[:h,:w]>.22));l=Image.fromarray(a.astype('u1')).rotate(ang,expand=True,resample=Image.BICUBIC);im.paste(Image.new('RGB',l.size,col),(int(xy[0]-l.width/2),int(xy[1]-l.height/2)),l)
def shot(img,sx,sz,edge=(.78,.74,.62),face=1,gl=.15,sp=.1,stain=.45,sg=1):
    img=np.asarray(Image.fromarray((img*255).round().astype('u1')).resize((img.shape[1]*3,img.shape[0]*3),Image.LANCZOS))/255.
    H,W=img.shape[:2]
    def m(c):
        q=c['Q'];n=noise(q,1.6,4);ax=2 if face==1 else 1
        if c['N'][0][face]*sg>.8 or (face==2 and c['N'][0][2]<-.8):
            x=np.clip(((.5+q[:,0]/sx)*W).astype(int),0,W-1);y=np.clip(((.5-q[:,ax]/sz)*H).astype(int),0,H-1);col=img[y,x]*(.86+.22*n)[:,None]
        else:
            e=np.array(edge)*(.8+.35*n)[:,None];col=e*(.82+.18*(np.abs((q[:,1]/.05)%1-.5)>.2))[:,None] if abs(c['N'][0][1])<.5 else e
        return lerp(col,np.tile((.40,.30,.17),(len(q),1)),stain*step(noise(q+9,.75,3),.56,.72)),gl,sp
    return m
def sheet(m,sx,sz,y,img,rotY=0,t=(0,0),imp=1.3,th=.03,**k): m.box(sx,th,sz,shot(img,sx,sz,**k),.008,M=rot(ay=rotY),t=(t[0],y,t[1]),imp=imp)
def leather(a,b,gl=.35):
    def m(c):n=noise(c['Q'],1.2,4);g=noise(c['Q'],9,2);return lerp(a,b,n)*(.82+.36*g)[:,None],gl,.3
    return m
def card(a,b):return lambda c:(lerp(a,b,noise(c['Q'],1.4,4)),.2,.12)
MANILA=((.50,.38,.20),(.68,.55,.33));INK=(48,46,46);REDI=(150,28,26)
def clip(m,x,y,z,ry=0,s=1.):
    p=np.array([(0,0,.9),(0,0,-.9),(.18,0,-1.12),(.42,0,-.9),(.42,0,.75),(.30,0,.95),(.12,0,.75),(.12,0,-.6)])*s;m.tube(spline(p@rot(ay=ry).T+[x,y,z],5),.045,STEEL,6,imp=.7)
def letter(seed,head,n=22,st=None):
    def d(im,q,F):
        W,H=im.size;q.text((W/2,60),head,font=F(38),fill=INK,anchor='mm');q.line([60,100,W-60,100],fill=INK,width=4);lines(q,60,W-60,130,n,(H-220)/n,seed=seed)
        if st:stamp(im,*st,F)
    return d

@item('personnel_file','TerraGroup Personnel File','TG File',"A personnel file from the TerraGroup office. The photo has been torn out, and the last entry only says 'reassigned to level -2'.",330000,1,1,.2,-16,56)
def _(m):
    m.box(6.4,.07,8.4,card(*MANILA),.02,t=(0,.05,0))
    for i,(r,x,z) in enumerate(((3,.25,.1),(-2,-.1,.2),(1.5,.15,-.15))):sheet(m,5.9,7.9,.12+i*.045,page(600,800,letter(i+2,'TERRAGROUP LABS')),r,(x,z),.8)
    def cover(im,d,F):
        d.text((330,120),'TERRAGROUP',font=F(66),fill=INK,anchor='mm');d.text((330,180),'PERSONNEL FILE',font=F(40),fill=INK,anchor='mm');d.rectangle([70,250,250,470],outline=INK,width=5);d.rectangle([84,264,236,456],fill=(186,170,132))
        for i,t in enumerate(('NAME','DEPT','LEVEL','STATUS')):d.text((290,262+i*54),t+':',font=F(28),fill=INK);d.rectangle([420,270+i*54,600 if i%2 else 560,290+i*54],fill=(38,36,36))
        lines(d,70,610,520,5,34,seed=8);stamp(im,'REASSIGNED',(360,735),60,REDI,13,F)
    m.box(6.4,.07,8.4,shot(page(660,860,cover,(168,136,84)),6.4,8.4,edge=MANILA[1]),.02,M=rot(az=1.6,ay=-1.5),t=(0,.36,0),imp=1.5);m.box(1.9,.06,.5,card(*MANILA),.02,t=(1.9,.05,4.35));clip(m,-2.1,.50,3.6);worn(m,amt=.7)

@item('evacuation_list','Port Evacuation List','Evac List',"The passenger list for the last ship out of the Tarkov terminal. Two hundred names, and most of them are crossed out.",370000,1,1,.4,-18,54)
def _(m):
    m.box(6.2,.22,8.8,lambda c:(lerp((.20,.11,.05),(.36,.21,.10),noise(c['Q']*[1,1,.25],2.2,3)),.3,.25),.06,t=(0,.11,0))
    def L(im,d,F):
        d.text((300,52),'TERMINAL PORT OF TARKOV',font=F(30),fill=INK,anchor='mm');d.text((300,96),'EVACUATION LIST',font=F(42),fill=INK,anchor='mm');r=np.random.default_rng(4)
        for i in range(17):
            y=140+i*37;d.text((40,y),f'{i+112}',font=F(20,True),fill=INK);w=r.uniform(150,290);d.rectangle([100,y+5,100+w,y+17],fill=(66,62,58));d.rectangle([430,y+5,430+r.uniform(50,120),y+17],fill=(66,62,58));d.line([40,y+31,560,y+31],fill=(150,142,120),width=2)
            if r.random()<.62:d.line([90,y+8+r.uniform(-4,4),110+w,y+14+r.uniform(-5,5)],fill=(150,24,22),width=6)
    sheet(m,5.6,7.7,.25,page(600,800,letter(5,'ANNEX')),2.5,(.1,-.3),.7);sheet(m,5.6,7.7,.30,page(600,790,L),-1.2,(0,-.35),1.7)
    m.box(3.2,.35,.9,STEEL,.08,t=(0,.42,3.9));m.cyl(.16,-1.5,1.5,STEEL,14,M=rot(az=90),t=(0,.62,3.65));m.torus(.42,.09,STEEL,22,8,M=rot(ax=70),t=(0,.62,4.35))
    m.tube(np.array([[2.35,.42,-3.4],[2.75,.42,1.2]]),.13,flat((.55,.42,.06),.4,.3),8);m.hull([(2.35+.12*np.cos(a),.42+.12*np.sin(a),-3.4) for a in np.arange(6)*np.pi/3]+[(2.31,.42,-3.85)],flat((.62,.48,.32)));worn(m,amt=.7)

@item('commemorative_coin','Norvinsk Commemorative Coin','NV Coin',"Struck for the opening of the Norvinsk Special Economic Region. The coin outlasted the region.",350000,1,1,.05,-20,52)
def _(m):
    m.lathe([[(0,0),(2.9,0)],[(2.9,0),(3.0,.1),(3.0,.5),(2.9,.6)],[(2.9,.6),(2.35,.6)],[(2.35,.6),(2.3,.42)]],lambda c:((np.array((.10,.11,.13))*(.8+.5*noise(c['Q'],2))[:,None]),.75,.5),60)
    tx=text([(.5+.40*np.sin(a),.5-.40*np.cos(a),ch,.075) for ch,a in zip('NORVINSK REGION',np.linspace(-1.25,1.25,15))]+[(.5,.88,'2009',.09)],0,700,700)
    def face(c):
        q=c['Q'];x,z=q[:,0],q[:,2];r=np.hypot(x,z);col,g,s=SILV(c);t=lambda dx,dz:sample(tx,.5+(x+dx)/4.7,.5-(z+dz)/4.7);sky=np.zeros(len(x))
        for bx,w,h in((-1.0,.28,.75),(-.55,.35,1.25),(-.05,.3,.95),(.4,.4,1.55),(.9,.26,.7)):sky=np.maximum(sky,((np.abs(x-bx)<w/2+.05)&(z>-.55)&(z<-.55+h))*1.)
        wave=(z<-.62)&(z>-1.15)&(np.abs((z*4.5+.35*np.sin(x*5))%1-.5)<.2);e=.55*(t(.03,.03)-t(-.03,-.03));k=1-.38*np.maximum(np.maximum(t(0,0),sky*.75),wave*.7)+e;k=k*(1-.45*((np.abs(r-2.12)<.025)|(np.abs(r-1.62)<.02)));return np.clip(col*k[:,None]*[1.03,1,.93],0,1),g,s
    m.lathe([[(2.3,.42),(2.3,.62),(2.22,.68)],[(2.22,.68),(2.16,.60)]],SILV,60);m.lathe([[(2.16,.60),(0,.60)]],face,60,imp=2.4);worn(m,amt=.55)

@item('usec_contract','USEC Contract Folder','USEC File',"Signed contracts for USEC operators working for TerraGroup. Clause 14 explains why nobody was ever going to be flown home.",610000,1,1,.3,-18,54)
def _(m):
    BL=((.05,.09,.16),(.09,.15,.25));m.box(6.6,.08,8.6,card(*BL),.02,t=(0,.05,0))
    for i in range(5):sheet(m,6.0,8.0,.12+i*.045,page(600,800,letter(20+i,'SERVICE CONTRACT')),(2.5,-3,1,-1,2)[i],(.15*(i%3),.1*(i%2)),.6)
    def cov(im,d,F):
        w=(196,200,204);d.text((330,250),'USEC',font=F(150),fill=w,anchor='mm');d.text((330,350),'UNITED SECURITY',font=F(40),fill=w,anchor='mm');d.rectangle([90,430,570,610],fill=(206,198,172));d.text((330,472),'CONTRACT  RR-0417',font=F(34),fill=INK,anchor='mm');lines(d,120,540,510,3,28,seed=5);stamp(im,'VOID',(480,720),80,(168,34,30),-12,F)
    m.box(6.6,.08,8.6,shot(page(660,860,cov,(24,38,62)),6.6,8.6,edge=BL[1]),.02,M=rot(az=1.2,ay=1),t=(0,.42,0),imp=1.6);RB=flat((.03,.03,.035),.2,.1)
    for x in(2.6,):m.box(.28,.06,8.75,RB,.02,M=rot(az=1.2,ay=1),t=(x,.53,0));m.box(.28,.5,.06,RB,.02,t=(x+.05,.27,4.36));m.box(.28,.5,.06,RB,.02,t=(x-.05,.27,-4.36))
    worn(m,amt=.75)

@item('bear_orders','BEAR Field Orders','BEAR Orders',"A leather map case with sealed BEAR orders. The date on the envelope is two days before the conflict officially began.",680000,1,1,.6,-18,50)
def _(m):
    LE=leather((.13,.08,.04),(.26,.16,.08));m.box(7.0,.7,6.6,LE,.18,t=(0,.35,0));m.box(6.2,.1,5.8,leather((.09,.055,.03),(.16,.10,.05)),.03,t=(0,.72,0))
    def mp(im,d,F):
        g=np.random.default_rng(6);W,H=im.size
        for k in range(9):
            pts=[(x,60*k+40+42*np.sin(x/90+k*.7)+16*np.sin(x/37+k)) for x in range(0,W+20,20)];d.line(pts,fill=(128,112,70),width=3)
        d.line([(0,380),(160,340),(300,360),(420,250),(W,200)],fill=(70,96,120),width=20);d.line([(90,H),(210,300),(480,120),(560,0)],fill=(150,70,50),width=7)
        for i in range(14):x,y=g.uniform(30,W-60),g.uniform(30,H-50);d.rectangle([x,y,x+22,y+16],fill=(84,74,62))
        for x in range(0,W,100):d.line([x,0,x,H],fill=(170,158,122),width=1)
        for y in range(0,H,100):d.line([0,y,W,y],fill=(170,158,122),width=1)
        d.ellipse([370,140,480,250],outline=(170,26,24),width=8);d.line([300,320,390,240],fill=(170,26,24),width=8)
    sheet(m,5.9,5.3,.80,page(620,560,mp,(196,186,146)),-4,(-.35,.35),1.5)
    def env(im,d,F):
        d.line([0,0,310,170,620,0],fill=(120,96,58),width=5);stamp(im,'TOP SECRET',(310,255),58,REDI,0,F);d.text((310,345),'BEAR  FIELD ORDERS',font=F(34),fill=INK,anchor='mm')
    m.box(4.6,.12,3.0,shot(page(620,400,env,(172,142,92)),4.6,3.0,edge=(.55,.44,.28)),.02,M=rot(ay=7),t=(.7,.92,-1.2),imp=1.8);m.lathe([[(.42,0),(.45,.08),(.3,.14)],[(.3,.14),(0,.13)]],flat((.42,.04,.04),.6,.45),22,t=(-1.05,.98,-.75))
    for x in(-2.4,2.4):m.box(.6,.12,2.0,LE,.03,t=(x,.80,-2.9));m.box(.85,.18,.6,BRASS,.05,t=(x,.86,-3.1))
    worn(m,amt=.8)

@item('bunker_blueprints','Reserve Bunker Blueprints','Blueprints',"Original construction plans for the bunkers under the Reserve base. They show one more level than anyone has found.",890000,2,1,.4,-20,42)
def _(m):
    def bp(c):
        q=c['Q'];x=q[:,1];a=np.arctan2(q[:,2],q[:,0])*1.1;b=lerp((.05,.12,.27),(.08,.19,.38),noise(q,1.4));k=(np.abs((x/.5)%1-.5)<.02)|(np.abs((a/.5)%1-.5)<.025);col=np.where(k[:,None],(.20,.32,.50),b);r=(np.abs((x/2.3)%1-.5)<.33)&(np.abs((a/1.6)%1-.5)<.30);r2=(np.abs((x/2.3)%1-.5)<.30)&(np.abs((a/1.6)%1-.5)<.265);return np.where((r&~r2)[:,None],(.72,.78,.84),col),.2,.12
    ln=lambda c:(lerp((.60,.62,.60),(.78,.79,.75),noise(c['Q'],1.5)),.2,.1)
    for (z,y,L,ry) in((0,1.0,12.2,0),(-1.9,.95,11.2,3),(-.95,2.55,11.8,-3)):
        M=rot(ay=ry)@rot(az=90);t=(L/2,y,z);sp=np.linspace(0,1,80);R=.98-.34*sp;th=sp*5.2*np.pi
        m.cyl(.98,0,L,ln,40,side=bp,M=M,t=tuple(np.array(t)+0),bev=.02,imp=1.25)
        for e in(-.01,L+.01):
            for rr in(.78,.6,.42,.26):m.torus(rr,.028,flat((.32,.36,.42)),30,5,M=M,t=tuple(np.array(t)+M@np.array([0,e,0])))
    for x in(-3.2,3.2):
        a=np.linspace(0,2*np.pi,41)[:-1];m.tube(np.stack([np.full(40,x),1.62+1.72*np.sin(a),-.95+2.15*np.cos(a)],1)+np.stack([0*a,-.12*np.cos(2*a),0*a],1),.09,flat((.42,.34,.20)),7,True)
    tx=page(420,200,lambda im,d,F:(d.text((210,48),'OBJECT 1407',font=F(44),fill=INK,anchor='mm'),d.text((210,104),'LEVEL -4',font=F(40),fill=REDI,anchor='mm'),lines(d,40,380,146,1,20,seed=3)))
    m.box(3.0,.05,1.4,shot(tx,3.0,1.4,face=1),.01,M=rot(ax=-24,ay=4),t=(.4,3.52,-1.55),imp=2.2);worn(m,amt=.7)

@item('rouble_roll','Roll of Silver Roubles','Silver Roll',"Old silver roubles in bank paper, from a safe deposit box that was registered to nobody.",590000,1,1,.5,-24,30)
def _(m):
    COIN=metal((.50,.50,.48),.6,1.2,.45,.6,.05)
    def face(c):
        q=c['Q'];x,z=q[:,0],q[:,2];r=np.hypot(x,z);a=np.arctan2(z,x);col,g,s=COIN(c);w=(np.abs(r-1.02-.05*np.sin(9*a))<.05)&(z<.6);one=(np.abs(x)<.13)&(np.abs(z-.05)<.52)|(np.abs(x)<.32)&(np.abs(z+.45)<.07);ring=(np.abs(r-1.22)<.03);k=np.where(one,1.18,np.where(w|ring,.55,.95));return np.clip(col*k[:,None],0,1),g,s
    def coin(M,t):m.lathe([[(0,0),(1.4,0)],[(1.4,0),(1.5,.04),(1.5,.17),(1.4,.21)]],COIN,36,M=M,t=t);m.lathe([[(1.4,.21),(0,.21)]],face,36,M=M,t=t,imp=1.5)
    M=rot(ay=-28)@rot(az=90);o=np.array([1.2,1.62,.9])
    def pap(c):
        q=c['Q'];n=noise(q,1.3,4);col=lerp((.42,.33,.20),(.62,.52,.35),n);b=(np.abs(q[:,1]-2.6)<.5);return np.where(b[:,None],np.array((.42,.09,.07))*(.8+.4*n)[:,None],col),.15,.1
    m.lathe([[(1.62,.6),(1.62,5.0)],[(1.62,5.0),(1.5,5.12),(.5,5.16)],[(.5,5.16),(0,5.12)],[(1.55,.6),(1.62,.6)]],pap,44,M=M,t=o,imp=1.3)
    for i in range(6):coin(M@rot(ay=i*40),o+M@np.array([0,.95-.21*i-(.05*i*i*.35),0]))
    for M2,t in((rot(ay=20),(2.6,0,-2.4)),(rot(ay=70),(3.0,.21,-2.1)),(rot(ay=5,ax=8),(-.4,.02,-2.7)),(rot(az=-24,ay=30),(4.5,.62,-.6))):coin(M2,t)
    worn(m,amt=.8)

@item('access_ledger','Lab Access Ledger','Ledger',"The handwritten log from the Lab's main elevator. Every entry has a time in. The last eleven have no time out.",1350000,1,1,1.1,-22,46)
def _(m):
    BK=leather((.06,.08,.07),(.12,.15,.13));pg=lambda c:(lerp((.55,.49,.36),(.74,.68,.53),noise(c['Q'],1.5))*(.8+.2*(np.abs((c['Q'][:,1]/.07)%1-.5)>.22))[:,None],.1,.08)
    m.box(6.8,.2,8.8,BK,.05,t=(0,.1,0));m.box(6.3,1.2,8.3,pg,.04,t=(.12,.8,0));m.box(.32,1.6,8.8,leather((.16,.05,.04),(.26,.09,.07)),.1,t=(-3.35,.8,0))
    def cov(im,d,F):
        W,H=im.size;d.rectangle([26,26,W-26,H-26],outline=(96,84,50),width=6);d.rectangle([130,170,W-110,450],fill=(208,198,166));d.text((350,225),'TERRAGROUP LABS',font=F(38),fill=INK,anchor='mm');d.text((350,290),'ACCESS LOG',font=F(56),fill=INK,anchor='mm');d.text((350,350),'MAIN ELEVATOR',font=F(32),fill=INK,anchor='mm');d.line([180,405,520,405],fill=INK,width=3);stamp(im,'DO NOT REMOVE',(350,640),46,(150,34,28),0,F)
    m.box(6.8,.2,8.8,shot(page(680,880,cov,(24,32,28)),6.8,8.8,edge=(.09,.11,.10),stain=.25,gl=.35,sp=.25),.05,M=rot(az=.8),t=(0,1.52,0),imp=1.6)
    for x in(-1,1):
        for z in(-1,1):m.hull([(x*3.45,1.62+y,z*4.45) for y in(0,.06)]+[(x*2.5,1.62+y,z*4.45) for y in(0,.06)]+[(x*3.45,1.62+y,z*3.5) for y in(0,.06)],BRASS,imp=.8)
    tubeM(m,[(1.2,1.0,-4.1),(1.25,.75,-4.6),(1.1,.1,-5.0),(1.3,.06,-5.7)],.13,flat((.45,.05,.05)),6,6);worn(m,amt=.85)

@item('field_journal',"Lab Doctor's Field Journal",'Journal',"Notes from a doctor who worked for TerraGroup before he started working for himself. The locals at the resort recognize the handwriting.",1700000,1,1,.4,-20,48)
def _(m):
    LE=leather((.15,.07,.035),(.30,.15,.07));pg=lambda c:(lerp((.56,.48,.33),(.76,.68,.50),noise(c['Q'],1.5))*(.8+.2*(np.abs((c['Q'][:,1]/.06)%1-.5)>.22))[:,None],.1,.08);m.box(10.2,.16,7.2,LE,.05,t=(0,.08,0))
    for s in(-1,1):m.box(4.8,.6,6.7,pg,.05,M=rot(az=s*3),t=(s*2.45,.5,0))
    def pgA(im,d,F):
        r=np.random.default_rng(9)
        for i in range(19):
            y=50+i*34;x=40
            while x<(470 if i%5 else 300):
                w=r.uniform(24,70);p=[(x+k*4,y+7*np.sin(k*1.3+r.uniform(0,2))+r.uniform(-2,2)) for k in range(int(w/4))];d.line(p,fill=(40,46,84),width=4);x+=w+14
        d.ellipse([300,470,420,590],outline=(110,60,40),width=14)
    def pgB(im,d,F):
        c=(52,46,44);d.ellipse([170,60,330,250],outline=c,width=5);d.line([250,250,250,470],fill=c,width=5)
        for s in(-1,1):
            d.line([250,290,250+s*120,360,250+s*150,470],fill=c,width=5)
            for k in range(4):d.arc([250-70,290+k*36,250+70,340+k*36],200 if s<0 else -20,340 if s<0 else 20,fill=c,width=3)
        d.line([290,150,440,110],fill=(150,30,28),width=5);d.text((400,84),'T-17?',font=F(34),fill=(150,30,28),anchor='mm');lines(d,40,460,520,4,32,(40,46,84),seed=6,w=4);d.ellipse([205,320,285,400],outline=(150,30,28),width=6);[d.ellipse([x-6,y-6,x+6,y+6],fill=(96,22,18)) for x,y in((400,560),(430,600),(380,620),(440,540))]
    for s,p in((-1,pgA),(1,pgB)):m.box(4.7,.03,6.6,shot(page(500,700,p,(206,190,150)),4.7,6.6,stain=.6),.008,M=rot(az=s*3),t=(s*2.44,.815,0),imp=1.6)
    tubeM(m,[(.1,.75,3.3),(.05,.72,0),(.15,.70,-3.3),(.35,.15,-3.9),(.2,.08,-5.0)],.10,flat((.40,.05,.05)),7,6)
    M=rot(ay=62);m.tube(np.array([[0,0,-1.9],[0,0,1.6]])@M.T+[2.6,1.12,1.2],.15,DARK,10);m.tube(np.array([[0,0,1.6],[0,0,2.0]])@M.T+[2.6,1.12,1.2],np.array([[.13,.13],[.03,.03]]),SILV,8);worn(m,amt=.8)

@item('coin_album',"Numismatist's Coin Album",'Coin Album',"A complete collection of Norvinsk coinage, except for one empty slot. The collector was still looking for the last one.",1600000,2,1,1.2,-16,50)
def _(m):
    LE=leather((.10,.035,.035),(.20,.07,.06));m.box(13.6,.2,7.0,LE,.06,t=(0,.1,0));VEL=lambda c:(np.array((.045,.07,.065))*(.7+.7*noise(c['Q'],6,3))[:,None],.05,.04);A=metal((.66,.49,.17),.6,1.2,.45,.6);B=metal((.55,.55,.53),.6,1.2,.45,.6);CC=metal((.46,.25,.13),.6,1.2,.4,.5);n=0
    for s in(-1,1):
        m.box(6.4,.28,6.5,lambda c:(lerp((.42,.37,.27),(.56,.50,.38),noise(c['Q'],1.5)),.15,.1),.05,t=(s*3.35,.34,0));m.box(5.9,.06,6.0,VEL,.02,t=(s*3.35,.50,0))
        for i in range(3):
            for j in range(3):
                n+=1;x=s*3.35+(i-1)*1.9;z=(j-1)*1.9;MT=(A,B,CC)[(i+2*j+n)%3];R=.74-.08*((i+j)%3)
                m.lathe([[(.84,.53),(.84,.57),(.78,.57)]],flat((.02,.03,.03)),26,t=(x,0,z),imp=.6)
                if n==14:continue
                def face(c,MT=MT,R=R,v=n):
                    q=c['Q'];r=np.hypot(q[:,0],q[:,2])/R;a=np.arctan2(q[:,2],q[:,0]);col,g,sp=MT(c);k=(np.abs(r-.86)<.04)|(np.abs(r-(.42+.12*np.cos((3+v%4)*a)))<.06)|((r<.14));return np.clip(col*np.where(k,.55,1.05)[:,None],0,1),g,sp
                m.lathe([[(R,.53),(R,.64)],[(R,.64),(R*.95,.67)]],MT,30,t=(x,0,z));m.lathe([[(R*.95,.67),(0,.67)]],face,30,t=(x,0,z),M=rot(ay=n*37),imp=1.6)
    for z in(-2.2,0,2.2):m.torus(.36,.08,STEEL,20,8,M=rot(ax=90),t=(0,.42,z))
    worn(m,amt=.65)

@item('bravery_medal','Medal for the Defense of Norvinsk','Medal',"Awarded once, posthumously, in a ceremony that was never announced. The name on the back has been scratched off.",1250000,1,1,.2,-20,44)
def _(m):
    m.box(6.2,1.5,7.6,leather((.12,.03,.03),(.22,.06,.055)),.2,t=(0,.75,0));SA=lambda c:(lerp((.40,.36,.27),(.60,.55,.43),noise(c['Q'],1.3,3))*(.9+.1*np.sin(c['Q'][:,0]*7+noise(c['Q'],1)*8))[:,None],.25,.15);m.box(5.4,.1,6.8,SA,.04,t=(0,1.52,0));M=rot(ax=20);t0=np.array([0,1.5,3.8]);m.box(6.2,6.6,.8,leather((.12,.03,.03),(.22,.06,.055)),.2,M=M,t=t0+M@[0,3.3,.2]);m.box(5.4,5.8,.1,SA,.04,M=M,t=t0+M@[0,3.3,-.23])
    def rib(c):x=c['Q'][:,0];col=np.where((np.abs(x)<.28)[:,None],(.60,.55,.42),np.where((np.abs(x)<.72)[:,None],(.10,.17,.12),(.42,.07,.06)));return col*(.8+.4*noise(c['Q']*[9,1,1],2,2))[:,None],.15,.1
    m.box(2.3,.14,2.5,rib,.03,t=(0,1.66,1.75),imp=1.6);m.box(2.6,.2,.3,OLDG,.06,t=(0,1.68,3.05));m.torus(.3,.07,OLDG,20,8,t=(0,1.70,.35))
    S=np.array([[r*np.sin(a),r*np.cos(a)] for i in range(10) for r,a in((1.75 if i%2==0 else .82,i*np.pi/5),)])
    for sc,y0,y1,mt in((1.,1.6,1.78,OLDG),(.80,1.78,1.88,metal((.45,.06,.05),.8,1,.75,.6))):m.prism(S*sc+[0,-1.35],y0,y1,mt,center=(0,-1.35))
    tx=text([(.5,.36,'NORVINSK',.17),(.5,.62,'2010',.22)],0,512,512)
    def fc(c):col,g,s=OLDG(c);return np.clip(col*(1.1-.6*sample(tx,.5+c['Q'][:,0]/1.35,.5-c['Q'][:,2]/1.35))[:,None],0,1),g,s
    m.lathe([[(.68,1.88),(.68,1.96),(.62,2.0)]],OLDG,34,t=(0,0,-1.35));m.lathe([[(.62,2.0),(0,2.0)]],fc,34,t=(0,0,-1.35),imp=2.2);worn(m,amt=.7)

@item('bearer_bonds','Norvinsk Bank Bearer Bonds','Bonds',"A strapped bundle of bearer bonds from the Bank of Norvinsk. The bank is gone, but somebody abroad still pays out on them.",2600000,1,1,.8,-22,46)
def _(m):
    def bond(im,d,F):
        W,H=im.size;g=(52,84,66);d.rectangle([22,22,W-22,H-22],outline=g,width=16);d.rectangle([50,50,W-50,H-50],outline=g,width=3)
        for x in range(60,W-60,16):
            for y in(30,H-30):d.ellipse([x-5,y-5,x+5,y+5],fill=(198,190,158))
        d.text((W/2,112),'BANK OF NORVINSK',font=F(50),fill=g,anchor='mm');d.text((W/2,176),'BEARER BOND',font=F(36),fill=INK,anchor='mm');d.text((W/2,270),'1 000 000',font=F(84),fill=g,anchor='mm');lines(d,120,W-120,340,3,26,seed=4)
        for r in(62,52,30):d.ellipse([170-r,H-130-r,170+r,H-130+r],outline=(140,40,34),width=5)
        d.text((W-210,H-110),'No. 0417',font=F(36,True),fill=(150,30,28),anchor='mm')
    im=page(860,600,bond,(206,200,168));pg=lambda c:(lerp((.58,.56,.44),(.76,.74,.60),noise(c['Q'],1.5))*(.76+.24*(np.abs((c['Q'][:,1]/.075)%1-.5)>.22))[:,None],.12,.08)
    for i,(h,r) in enumerate(((.8,2),(.7,-3),(.75,1.5))):m.box(8.4,h,5.9,pg,.03,M=rot(ay=r),t=(.1*i,.4+.76*i,0))
    sheet(m,8.4,5.9,2.36,im,-2.5,(.2,.05),1.8);ST=lambda c:(lerp((.42,.33,.18),(.56,.46,.28),noise(c['Q'],2)),.15,.1)
    for x in(2.75,):m.box(1.1,.06,6.2,ST,.02,M=rot(ay=-2.5),t=(x,2.44,0));m.box(1.1,2.45,.07,ST,.02,t=(x-.13,1.22,-3.08));m.box(1.1,2.45,.07,ST,.02,t=(x+.13,1.22,3.08))
    worn(m,amt=.7)

@item('black_dossier','Sealed Black Dossier','Black File',"A TerraGroup dossier sealed with wax and wire. Everyone who was cleared to read it is on the list inside.",3600000,1,1,.6,-18,50)
def _(m):
    BK=card((.030,.030,.034),(.065,.063,.066));m.box(6.8,.09,8.8,BK,.02,t=(0,.05,0))
    for i in range(7):sheet(m,6.2,8.1,.13+i*.05,page(600,800,letter(40+i,'LEVEL BLACK')),(-3,2,3.5,-1.5,1,-2.5,2)[i],(.12*(i%3),.08*(i%2)),.5)
    def cov(im,d,F):
        g=(150,142,120);d.rectangle([34,34,646,846],outline=(70,66,58),width=4);d.text((340,130),'TERRAGROUP',font=F(58),fill=g,anchor='mm');d.text((340,190),'INTERNAL - LEVEL BLACK',font=F(32),fill=g,anchor='mm');d.rectangle([110,590,570,760],fill=(196,186,154));d.text((340,632),'PROJECT ARCHIVE',font=F(36),fill=INK,anchor='mm');[d.rectangle([140,664+i*30,(520,440,480)[i],682+i*30],fill=(26,25,25)) for i in range(3)];stamp(im,'EYES ONLY',(450,280),50,(160,30,28),14,F)
    m.box(6.8,.09,8.8,shot(page(680,880,cov,(20,20,22)),6.8,8.8,edge=(.05,.05,.055),stain=.15,gl=.3,sp=.2),.02,M=rot(az=1.),t=(0,.56,0),imp=1.7);W=STEEL
    m.tube(np.array([[-3.5,.60,.35],[3.5,.70,.35]]),.06,W,6);m.tube(np.array([[-.05,.68,4.5],[.05,.68,-4.5]]),.06,W,6);WX=flat((.45,.035,.035),.7,.5)
    m.lathe([[(1.25,.60),(1.32,.75),(1.12,.92)],[(1.12,.92),(.92,.86)],[(.92,.86),(0,.86)]],WX,32,t=(0,0,.35),imp=1.4);m.lathe([[(.72,.86),(.66,.93),(.60,.86)]],WX,28,t=(0,0,.35));m.box(.16,.09,.9,WX,.03,t=(0,.88,.35));m.box(.70,.09,.17,WX,.03,t=(0,.88,.74));m.tube(np.array([[.9,.75,-.3],[2.0,.72,-1.6]]),.05,W,6);worn(m,amt=.6)

@item('rouble_chest','Smuggled Gold in Ammo Can','Gold Can',"An ammunition can packed with gold roubles. Somebody paid for a way out of Tarkov and never got to use it.",3900000,2,2,7.5,-28,34)
def _(m):
    GR=metal((.17,.20,.12),.75,1.,.3,.3,.06);w,h,l=5.2,5.4,9.0
    for s in(-1,1):m.box(.22,h,l,GR,.05,t=(s*(w/2-.1),h/2,0))
    tx=text([(.5,.30,'7.62x39',.24),(.5,.58,'LOT 14-07',.17),(.5,.80,'660 PCS',.14)],0,768,384)
    def fr(c):
        col,g,s=GR(c)
        if c['N'][0][2]<-.9:t=sample(tx,.5+c['Q'][:,0]/4.4,.5-c['Q'][:,1]/2.4);col=lerp(col,np.tile((.62,.56,.24),(len(t),1)),t*.8)
        return col,g,s
    m.box(w,h,.22,fr,.05,t=(0,h/2,-l/2+.1),imp=1.5);m.box(w,h,.22,GR,.05,t=(0,h/2,l/2-.1));m.box(w,.2,l,GR,.05,t=(0,.1,0));M=rot(ax=-0,az=-68);t0=np.array([w/2,h,0]);m.box(w+.3,.55,l+.3,GR,.12,M=rot(az=-104),t=(w/2+.55,h-2.35,0));m.box(.3,1.2,2.2,STEEL,.06,t=(-w/2-.12,h-.9,0));tubeM(m,[(-w/2-.1,h*.55,-1.6),(-w/2-.7,h*.42,-1.4),(-w/2-.7,h*.42,1.4),(-w/2-.1,h*.55,1.6)],.13,STEEL,5,8)
    CN=metal((.70,.50,.15),.6,1.2,.5,.65);m.box(w-.5,.3,l-.5,metal((.36,.25,.08),.5,2.2,.3,.4),.05,t=(0,h-1.35,0));g=np.random.default_rng(11)
    def face(c):
        q=c['Q'];r=np.hypot(q[:,0],q[:,2]);a=np.arctan2(q[:,2],q[:,0]);col,gl,s=CN(c);k=(np.abs(r-.74)<.04)|(np.abs(r-(.36+.10*np.cos(5*a)))<.05);return np.clip(col*np.where(k,.52,1.05)[:,None],0,1),gl,s
    def coin(M,t):m.lathe([[(.92,0),(.95,.06),(.92,.14)]],CN,20,M=M,t=t,imp=.7);m.lathe([[(.92,.14),(0,.14)]],face,20,M=M,t=t,imp=.9)
    for i in range(46):
        x=g.uniform(-w/2+1.15,w/2-1.15);z=g.uniform(-l/2+1.15,l/2-1.15);hh=h-1.2+.75*np.exp(-(x*x/3+z*z/9))*g.uniform(.3,1.1);coin(rot(ax=g.uniform(-34,34),az=g.uniform(-34,34)),(x,hh,z))
    for M2,t in((rot(ay=10),(-1.5,0,-6.0)),(rot(ay=50),(.6,0,-6.6)),(rot(ax=6),(-.9,.15,-6.4))):coin(M2,t)
    worn(m,amt=.75)

@item('norvinsk_agreement','The Norvinsk Agreement','Agreement',"The original agreement between the Norvinsk administration and TerraGroup, signed and sealed. It proves who knew, and there are people who would burn the city down again to get it back.",9200000,2,1,.9,-14,46)
def _(m):
    LE=leather((.16,.04,.035),(.28,.08,.06));m.box(13.0,.35,9.2,LE,.12,t=(0,.17,0));m.box(.5,.45,9.2,leather((.10,.025,.02),(.18,.05,.04)),.1,t=(0,.2,0));pg=lambda c:(lerp((.58,.51,.36),(.76,.69,.52),noise(c['Q'],1.5)),.12,.08)
    for x in(-1,1):
        for z in(-1,1):m.hull([(x*6.55,.36+y,z*4.65) for y in(0,.09)]+[(x*5.2,.36+y,z*4.65) for y in(0,.09)]+[(x*6.55,.36+y,z*3.3) for y in(0,.09)],OLDG)
    def L(im,d,F):
        d.rectangle([24,24,576,776],outline=(120,92,42),width=7);d.text((300,110),'THE NORVINSK',font=F(48),fill=INK,anchor='mm');d.text((300,164),'AGREEMENT',font=F(48),fill=INK,anchor='mm')
        for r in(74,60):d.ellipse([300-r,290-r,300+r,290+r],outline=(120,92,42),width=7)
        d.polygon([(300+(52 if i%2==0 else 22)*np.sin(i*np.pi/5),290-(52 if i%2==0 else 22)*np.cos(i*np.pi/5)) for i in range(10)],fill=(120,92,42));lines(d,70,530,410,10,33,seed=12)
    def R(im,d,F):
        d.rectangle([24,24,576,776],outline=(120,92,42),width=7);lines(d,70,530,70,11,33,seed=15);g=np.random.default_rng(2)
        for x,t in((70,'TERRAGROUP'),(320,'NORVINSK ADM.')):
            p=[(x+k*7,500+18*np.sin(k*.9+x)+g.uniform(-7,7)) for k in range(29)];d.line(p,fill=(30,36,90),width=5);d.line([x,540,x+210,540],fill=INK,width=3);d.text((x+105,562),t,font=F(22),fill=INK,anchor='mm')
    for s,p in((-1,L),(1,R)):m.box(5.7,.16,8.2,pg,.03,t=(s*3.15,.42,0));m.box(5.6,.03,8.1,shot(page(600,800,p,(214,200,160)),5.6,8.1,stain=.5),.008,t=(s*3.15,.52,0),imp=1.7)
    WX=flat((.48,.035,.035),.7,.5)
    for x in(2.0,4.35):
        m.box(.36,.03,2.4,flat((.36,.06,.05)),.008,M=rot(ay=9),t=(x-.15,.56,-3.3));m.box(.36,.03,2.4,flat((.42,.34,.16)),.008,M=rot(ay=-9),t=(x+.15,.555,-3.3));m.lathe([[(.72,.55),(.76,.66),(.62,.78)],[(.62,.78),(.5,.73)],[(.5,.73),(0,.73)]],WX,26,t=(x,0,-2.55),imp=1.5);m.lathe([[(.3,.73),(.26,.79),(.0,.80)]],WX,5,t=(x,0,-2.55))
    M=rot(ay=-58);m.tube(np.array([[0,0,-2.3],[0,0,1.7]])@M.T+[-3.0,.72,-2.5],.17,BLACK,12);m.tube(np.array([[0,0,1.7],[0,0,2.35]])@M.T+[-3.0,.72,-2.5],np.array([[.14,.14],[.03,.03]]),GOLD,10);m.torus(.18,.04,GOLD,16,6,M=M@rot(ax=90),t=(M@np.array([0,0,-.3]))+[-3.0,.72,-2.5]);worn(m,amt=.6)

NEW=dict(Common='personnel_file evacuation_list commemorative_coin',Uncommon='usec_contract bear_orders bunker_blueprints rouble_roll',Rare='access_ledger field_journal coin_album bravery_medal bearer_bonds',Epic='black_dossier rouble_chest',Legendary='norvinsk_agreement')
for _k,_v in NEW.items():
    for _i in _v.split(): next(x for x in I if x['key']==_i)['rarity']=_k
DOCS=set('personnel_file evacuation_list usec_contract bear_orders bunker_blueprints access_ledger field_journal bearer_bonds black_dossier norvinsk_agreement'.split())
assert len(I)==55 and all('rarity' in x for x in I) and len({x['key'] for x in I})==55

# ================= Medical pack: clean, modern medical valuables =================
def clean(m):pass
CYA,AMB,VIO,LIM=(.10,.78,.86),(.95,.55,.10),(.62,.24,.92),(.35,.85,.30)
def art(W,H,draw):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);import glob
    def F(s,mono=False,bold=True):return ImageFont.truetype(font_file('DejaVuSans'+('Mono' if mono else '')+('-Bold' if bold else '')),int(s))
    draw(im,d,F);return np.asarray(im)/255.
def put(base,img,u,v):
    H,W=img.shape[:2];ok=(u>=0)&(u<1)&(v>=0)&(v<1);p=img[np.clip((v*H).astype(int),0,H-1),np.clip((u*W).astype(int),0,W-1)];return lerp(base,p[:,:3],p[:,3]*ok)
def dec(mat,img,ax,at,su,sv,va,vs=1,off=(0,0),wear=0.):        # print on one flat face: axis, face position, size, vertical axis
    def m(c):
        col,g,s=mat(c);q=c['Q'];col=np.asarray(col)*np.ones((len(q),3))
        if np.abs(q[:,ax]-at).max()<2e-3:
            n=put(col,img,.5+(q[:,2 if ax==0 else 0]-off[0])/su,.5-vs*(q[:,va]-off[1])/sv);col=lerp(n,col,wear*step(noise(q+21,1.7,4),.56,.68))
        return col,g,s
    return m
def wrap(mat,img,y0,y1,span,wear=0.):                           # label round a lathe part, facing the camera
    def m(c):
        col,g,s=mat(c);q=c['Q'];col=np.asarray(col)*np.ones((len(q),3));a=(np.arctan2(q[:,2],q[:,0])+np.pi/2+np.pi)%(2*np.pi)-np.pi;n=put(col,img,.5+a/span,1-(q[:,1]-y0)/(y1-y0));return lerp(n,col,wear*step(noise(q+5,1.9,4),.58,.7)),g,s
    return m
cross=lambda d,x,y,r,col:(d.rectangle([x-r,y-r*.33,x+r,y+r*.33],fill=col),d.rectangle([x-r*.33,y-r,x+r*.33,y+r],fill=col))
SS=metal((.70,.72,.75),.88,.6,.8,.85,.03);TI=metal((.50,.53,.60),.88,.7,.75,.8,.03);PLW=flat((.84,.86,.88),.65,.5);PLG=flat((.50,.54,.58),.6,.45);OLV=PLW;RUB=flat((.07,.075,.085),.6,.4);VEL=lambda c:(lerp((.05,.09,.22),(.09,.15,.33),noise(c['P'],3.,3)),.15,.12);FOAM=lambda c:(np.array((.105,.105,.11))*(.75+.5*noise(c['P'],11,2))[:,None],.08,.05)
def tray(m,w,h,l,mat,lin,th=.22,front=None):                     # open box standing on y=0
    m.box(w,th,l,mat,.05,t=(0,th/2,0));m.box(w-2*th,.06,l-2*th,lin,.01,t=(0,th+.02,0),imp=1.3)
    for s in(-1,1):m.box(th,h,l,mat,.05,t=(s*(w-th)/2,h/2,0))
    m.box(w,h,th,front or mat,.05,t=(0,h/2,-(l-th)/2),imp=1.3);m.box(w,h,th,mat,.05,t=(0,h/2,(l-th)/2))
def lid(m,w,h,l,y,mat,ang=104,inner=None):                       # hinged at the back edge, standing open
    M=rot(ax=ang);o=np.array([0,y,l/2]);P=lambda *p:M@np.array(p,float)+o
    m.box(w,.2,l,mat,.05,M=M,t=P(0,h-.1,-l/2));m.box(w-.3,.05,l-.3,inner or mat,.01,M=M,t=P(0,h-.24,-l/2),imp=1.9)
    for s in(-1,1):m.box(.2,h,l,mat,.05,M=M,t=P(s*(w-.2)/2,h/2,-l/2))
    m.box(w,h,.2,mat,.05,M=M,t=P(0,h/2,-l+.1));m.box(w,h,.2,mat,.05,M=M,t=P(0,h/2,-.1))
def rods(m,M,t,segs,mat,seg=14,**k): m.lathe([np.array(c,float) for c in segs],mat,seg,M=M,t=t,**k)
LZ=rot(ax=90)                                                   # lay a standing part down along z
def glassy(col,top,liq,lev,fr=0.):
    def m(c):
        q=c['Q'];y=q[:,1];a=np.arctan2(q[:,2],q[:,0]);g=lerp(np.array(col)*.75,np.minimum(np.array(col)*1.25,1),step(np.cos(a*2+.5),-.2,1));g=np.where((y<lev)[:,None],np.array(liq)*(.8+.4*step(np.cos(a*2+.5),-.2,1))[:,None],g);return lerp(g,np.tile((.72,.76,.78),(len(q),1)),fr*step(noise(q,2.2,4),.42,.6)),.9,.85
    return m
CLOTH=lambda c:(lerp((.36,.37,.30),(.50,.50,.42),noise(c['P'],1.3,4))*(.86+.14*np.sign(np.sin(c['P'][:,0]*26)*np.sin(c['P'][:,2]*26)))[:,None],.08,.05)

_ico=trimesh.creation.icosphere(4,1.);_iv=np.array(_ico.vertices)
def blob(m,fn,mat,M=None,t=(0,0,0),imp=1.,lvl=None):            # displaced sphere, unwrapped in six charts
    M=np.eye(3) if M is None else M;I0=_ico if lvl is None else trimesh.creation.icosphere(lvl,1.);v=np.array(I0.vertices);P=fn(v);f=I0.faces;nr=trimesh.Trimesh(P,f,process=False).vertex_normals;fn_=trimesh.Trimesh(P,f,process=False).face_normals;ax=np.abs(fn_).argmax(1);k=ax*2+(fn_[np.arange(len(f)),ax]>0)
    for c in range(6):
        F=f[k==c]
        if len(F)==0:continue
        u=np.unique(F);r=np.full(len(v),-1);r[u]=np.arange(len(u));o=[i for i in range(3) if i!=c//2];q=P[u][:,o];lo,hi=q.min(0),q.max(0);m.add(P[u],nr[u],(q-lo)/(hi-lo),r[F],mat,*(hi-lo),M=M,t=t,imp=imp)
BLK=metal((.055,.06,.07),.9,.8,.85,.7,.02);CHR=metal((.80,.82,.85),.92,.5,.95,1.,.02);BLUE=flat((.06,.30,.62),.75,.55)
def along(a,b):                                                 # rotation taking local +y to the direction a->b
    Y=norm(np.asarray(b,float)-np.asarray(a,float));X=norm(np.cross(Y,[.13,.21,1.]));return np.stack([X,Y,np.cross(X,Y)],1)
def base(m,r,h=.9,top=BLK,rim=GOLD): m.lathe([[(0,0),(r-.1,0)],[(r-.1,0),(r,.12),(r,h*.45)]],BLK,48);m.lathe([[(r,h*.45),(r,h*.62)]],rim,48);m.lathe([[(r,h*.62),(r*.94,h)],[(r*.94,h),(0,h)]],top,48)

@item('golden_capsule','Golden Capsule','Capsule',"A solid gold capsule filled with a compound worth more than the gold. The dosage is one, for life.",340000,1,1,.3,-20,26)
def _(m):
    M=rot(ay=24)@rot(az=-64);o=np.array([-2.5,1.55,0]);r=1.5;t=np.linspace(0,np.pi/2,12);R=flat((.80,.05,.07),.95,.85);g=np.random.default_rng(4)
    m.lathe([np.stack([r*np.sin(t),-r*np.cos(t)],1)+[0,0],[(r,0),(r,2.3)],[(r,2.3),(r*.86,2.3)]],GOLD,40,M=M,t=o,imp=1.4)
    for i in range(46):
        a=g.uniform(0,6.28);q=r*.80*np.sqrt(g.random());m.sphere(.26,(GOLD,glow(CYA),PLW)[i%3],10,M=M,t=M@np.array([q*np.cos(a),g.uniform(2.1,3.5)-.25*q,q*np.sin(a)])+o,imp=.8)
    d=3.75;m.lathe([[(r*.9,d),(r*1.04,d)],[(r*1.04,d),(r*1.04,d+1.7)],np.stack([r*1.04*np.cos(t),d+1.7+r*1.04*np.sin(t)],1)],R,40,M=M,t=o,imp=1.4);m.torus(r*1.05,.07,GOLD,40,8,M=M,t=M@np.array([0,d+.35,0])+o)
    for i,(x,z) in enumerate(((.2,-2.3),(.95,-2.0),(-.6,-2.6),(1.7,-2.5),(.55,-3.0))):m.sphere(.28,(glow(CYA),GOLD,PLW)[i%3],12,t=(x,.28,z))
    clean(m)

@item('crystal_syringe','Crystal Syringe','Syringe',"A cut-glass syringe with gold fittings, filled and never used. Whoever it was meant for had an appointment they did not keep.",370000,1,2,.2,-16,44)
def _(m):
    M=rot(ay=18)@rot(az=-38);o=np.array([0,1.3,0]);K=dict(M=M,t=o)
    def tk(im,d,F):
        for i in range(21):y=20+i*23;d.rectangle([40,y,(150 if i%5==0 else 100),y+6],fill=(24,40,60));(i%5==0) and d.text((172,y+3),str(10-i//2),font=F(34),fill=(24,40,60),anchor='lm')
    gl=glassy((.70,.86,.92),0,(.10,.78,.88),4.3);m.lathe([[(.95,0),(.95,6.4)]],wrap(gl,art(260,500,tk),.4,6.0,1.7),36,imp=2,**K);m.lathe([[(.32,-.55),(.95,0)]],GOLD,36,**K)
    m.lathe([[(.32,-1.3),(.32,-.55)]],GOLD,20,**K);m.lathe([[(.0,-1.55),(.18,-1.5),(.32,-1.3)]],GOLD,20,**K);m.lathe([[(.01,-4.6),(.055,-4.2),(.055,-1.45)]],CHR,10,imp=1.5,**K)
    m.lathe([[(.95,6.4),(1.15,6.4)],[(1.15,6.4),(1.15,6.65)],[(1.15,6.65),(.3,6.65)]],GOLD,36,**K);m.box(3.9,.24,1.0,GOLD,.1,M=M,t=M@np.array([0,6.5,0])+o)
    m.lathe([[(.22,6.6),(.22,9.4)]],CHR,16,**K);m.lathe([[(.0,9.35),(.5,9.4)],[(.5,9.4),(.5,9.65)],[(.5,9.65),(0,9.65)]],GOLD,24,**K);m.torus(.72,.17,GOLD,32,10,M=M@rot(ax=90),t=M@np.array([0,10.45,0])+o)
    m.cut(.34,.34,RED,M=M@rot(ax=-90),t=M@np.array([0,6.55,-.5])+o,imp=2);clean(m)

@item('silver_otoscope','Platinum Otoscope','Otoscope',"A platinum otoscope from a royal physician's bag. He heard everything, which is why he retired so far away.",390000,1,1,.3,-64,16)
def _(m):
    def grip(c):col,g,s=BLK(c);q=c['Q'];a=np.arctan2(q[:,2],q[:,0]);k=np.abs(np.sin(a*9+q[:,1]*3))*np.abs(np.sin(a*9-q[:,1]*3));return col*(.7+1.6*k)[:,None],g,s
    m.lathe([[(0,0),(.85,0)],[(.85,0),(1.0,.15),(1.0,.8)]],PLAT,36);m.lathe([[(1.0,.8),(1.0,5.4)]],grip,36,imp=1.5);m.lathe([[(1.0,5.4),(1.08,5.5),(1.08,6.0)],[(1.08,6.0),(.6,6.5)],[(.6,6.5),(.52,7.4)]],GOLD,36)
    c0=np.array([0,8.3,0]);M=rot(ax=-90-8);m.lathe([[(0,-1.1),(1.25,-1.1)],[(1.25,-1.1),(1.3,-.9),(1.3,.5)],[(1.3,.5),(.95,1.0)]],PLAT,40,M=M,t=c0,imp=1.3);m.lathe([[(.95,1.0),(.34,3.1)],[(.34,3.1),(.22,3.15)]],BLK,32,M=M,t=c0);m.lathe([[(.24,3.1),(0,3.1)]],glow((.95,.95,.75)),20,M=M,t=c0);m.torus(.98,.09,glow(CYA),32,8,M=M,t=M@np.array([0,1.0,0])+c0);m.torus(1.3,.12,GOLD,36,8,M=M,t=M@np.array([0,-.95,0])+c0)
    m.cyl(.4,0,.35,GOLD,20,M=rot(az=-90),t=(.95,4.6,0));m.cyl(.35,0,.25,GOLD,20,M=rot(az=90),t=(-.98,4.9,0));m.cyl(.22,.2,.3,glow(LIM),14,M=rot(az=90),t=(-.98,4.9,0));clean(m)

@item('bionic_eye','Bionic Eye','Bionic Eye',"A working artificial eye with forty times zoom. It still tracks movement, so most people keep it facing the wall.",680000,1,1,.2,-30,12)
def _(m):
    c0=np.array([0,3.5,0]);r=2.5
    def eye(c):
        q=c['Q']/r;th=np.arccos(np.clip(-q[:,2],-1,1));a=np.arctan2(q[:,1],q[:,0]);n=noise(np.stack([a*5,th*3,0*a],1),1.5,3);w=lerp((.84,.85,.87),(.95,.95,.95),noise(q*3,1.));ve=(np.abs(noise(q*2+5,1.,3)-.5)<.012)&(th>.75);w=np.where(ve[:,None],np.array((.10,.62,.80)),w)
        ir=lerp((.02,.25,.45),(.15,.95,1.),np.clip(n*1.3-.1+.25*np.sin(a*24),0,1));col=np.where((th<.56)[:,None],ir,w);col=np.where((np.abs(th-.56)<.035)[:,None],(.03,.035,.045),col);col=np.where(((np.abs(th-.38)<.018)&(np.abs((a*6/np.pi)%1-.5)<.38))[:,None],(.95,.75,.25),col);col=np.where((th<.20)[:,None],(.01,.012,.02),col);col=np.where((th<.07)[:,None],(.95,.15,.10),col);return col,.95,.95
    t=np.linspace(-np.pi/2,np.pi/2,33);M=rot(ax=-90);m.lathe([np.stack([np.maximum(r*np.cos(t),0),r*np.sin(t)],1)],lambda c:eye(dict(c,Q=c['Q']@M.T)),56,M=M,t=c0,imp=2)
    Mb=rot(ax=90);z=lambda y:c0+np.array([0,0,y]);m.torus(2.42,.2,CHR,56,10,M=Mb,t=z(.75));m.torus(2.05,.16,GOLD,52,10,M=Mb,t=z(1.5))
    m.cyl(1.5,1.9,3.0,BLK,36,M=Mb,t=c0);m.cyl(1.0,2.9,3.7,CHR,32,M=Mb,t=c0);m.torus(1.52,.1,glow(CYA),40,8,M=Mb,t=z(2.5))
    for i,(p,a) in enumerate(ring(7,.62)):q=Mb@np.array(p)+z(3.6);m.tube(spline([q,q+[.1*np.cos(a),-.1,1.0],q+[.5*np.cos(a*2),-.9,2.0],q+[.9*np.cos(a),-2.2-.3*np.sin(a),2.6]],6),.13,(GOLD,BLUE,flat((.8,.08,.08),.7,.5))[i%3],8)
    for p,a in ring(8,2.45,0):m.cyl(.13,-.1,.14,GOLD,10,M=Mb@outward(a),t=Mb@np.array(p)+z(.75))
    base(m,2.1,.7);m.tube(np.array([[0,.6,.6],[0,1.3,.75]]),.4,CHR,16);a=np.linspace(-2.3,-.84,26);m.tube(np.stack([2.72*np.cos(a),3.5+2.72*np.sin(a),0*a+.75],1),.2,CHR,10);clean(m)

@item('pacemaker','Titanium Pacemaker','Pacemaker',"A prototype pacemaker with a battery that outlives its owner. This one has already outlived two.",740000,1,1,.1,-16,48)
def _(m):
    def sq(p):return p
    K=rot()@np.diag([1.18,1.,1.]);TX=art(700,500,lambda im,d,F:(d.text((350,120),'CARDIA',font=F(104),fill=(30,48,70),anchor='mm'),d.text((350,215),'DUAL LEAD  /  40 YR',font=F(44),fill=(30,48,70),anchor='mm'),d.line([(60,350),(230,350),(265,300),(305,420),(345,270),(385,370),(420,350),(640,350)],fill=(220,30,40),width=14)))
    def face(c):col,g,s=TI(c);q=c['Q'];return put(col*1.15,TX,.5+q[:,0]/3.9,.5-(q[:,2]+.45)/3.1),g,s
    m.lathe([[(0,0),(2.3,0)],spline([(2.3,0),(2.75,.25),(2.85,.65),(2.75,1.05),(2.3,1.3)],6)],TI,56,M=K);m.lathe([[(2.3,1.3),(0,1.3)]],face,56,M=K,imp=2);m.torus(2.86,.07,GOLD,56,8,M=K,t=(0,.65,0))
    m.box(4.1,1.05,1.5,flat((.45,.72,.84),.95,.85),.28,t=(0,.66,3.0));
    for x in(-1,1):m.cyl(.36,-.2,.75,GOLD,20,M=rot(ax=90),t=(x*1.1,.66,3.6))
    W=flat((.86,.88,.90),.7,.5);P=([(-1.1,.66,4.3),(-1.3,.6,5.4),(-3.2,.3,5.8),(-4.6,.25,3.8),(-4.5,.25,.5),(-4.0,.25,-2.2),(-2.2,.25,-3.9),(-.3,.25,-3.7)],[(1.1,.66,4.3),(1.2,.6,5.0),(3.0,.3,5.4),(4.5,.25,3.6),(4.6,.25,.6),(4.1,.25,-2.4),(3.0,.25,-4.2),(1.6,.25,-4.7)])
    for p,g_ in zip(P,((.85,.07,.08),(.08,.35,.80))):
        q=spline(p,10);m.tube(q,.19,W,10);m.tube(q[-9:-4],.235,GOLD,12);m.tube(q[-3:],.25,flat(g_,.8,.6),12);d=norm(q[-1]-q[-2]);k=np.linspace(0,1,40);X=norm(np.cross(d,[0,1,0]));m.tube(q[-1]+np.outer(k*1.1,d)+.16*(np.outer(np.cos(k*22),X)+np.outer(np.sin(k*22),[0,1,0])),.05,GOLD,6,imp=1.5)
    clean(m)

@item('spine_implant','Titanium Spine Implant','Spine',"Five printed vertebrae on a titanium frame, made to measure. The patient was two metres tall, and is now rather shorter.",860000,1,2,1.4,-32,12)
def _(m):
    BO=lambda c:(lerp((.82,.80,.74),(.95,.94,.90),noise(c['P'],1.,3)),.6,.45);off=lambda y:np.array([0,y,.5*np.sin(y*.32)]);y=.3
    for i in range(5):
        k=1.12-.07*i;o=off(y)+[0,0,.9];M=np.diag([1.22,1.,1.])*k;m.lathe([[(0,0),(1.65,0)],spline([(1.65,0),(1.78,.2),(1.45,.85),(1.45,1.1),(1.78,1.75),(1.65,1.95)],5),[(1.65,1.95),(0,1.95)]],BO,40,M=np.diag([1.22*k,1.,k]),t=o)
        for s in(-1,1):m.tube(spline([o+[s*1.0*k,1.1,-1.2*k],o+[s*1.5*k,1.15,-1.9*k],o+[s*2.9*k,1.45,-2.1*k]],7),np.linspace(.52,.3,15)*k,BO,12);m.sphere(.34*k,BO,12,t=o+[s*2.9*k,1.45,-2.1*k])
        m.hull([o+np.array(p)*[k,1,k] for p in((-.55,1.4,-1.5),(.55,1.4,-1.5),(-.5,.5,-1.6),(.5,.5,-1.6),(-.17,.8,-3.9),(.17,.8,-3.9),(-.17,-.1,-3.9),(.17,-.1,-3.9))],BO)
        for s in(-1,1):b=o+[s*1.15*k,1.0,-2.0*k];m.cyl(.42,0,.9,(GOLD,BLUE)[i%2],18,M=rot(ax=-90),t=b);m.cyl(.2,.85,.98,BLK,6,M=rot(ax=-90),t=b)
        if i<4:m.lathe([[(1.55,1.95),(1.72,2.15),(1.55,2.36)]],glow(CYA),40,M=np.diag([1.2*k,1.,k]),t=o)
        y+=2.36
    for s in(-1,1):m.tube(np.array([off(.3+2.36*i+1.0)+[s*1.15*(1.12-.07*i),0,.9-2.0*(1.12-.07*i)-.55] for i in np.linspace(-.25,4.25,24)]),.2,CHR,14)
    clean(m)

@item('diamond_molar','Diamond Molar','Molar',"An oversized molar with a gold crown and a flawless diamond filling. It was the prize at a dentists' convention that ended in gunfire.",920000,1,1,.9,-22,18)
def _(m):
    EN=lambda c:(lerp((.86,.86,.84),(.97,.97,.96),noise(c['P'],.9,3)),.92,.85)
    def cr(v):
        a=np.abs(v)**2.6;q=v/(a.sum(1)**(1/2.6))[:,None];P=q*[2.3,1.75,2.0];P[:,0]*=1+.06*q[:,1];P[:,2]*=1+.06*q[:,1];top=step(q[:,1],.55,.95);P[:,1]+=top*(.42*np.cos(q[:,0]*np.pi*1.05+np.pi)*1.+.34*np.cos(q[:,2]*np.pi*1.05+np.pi));return P
    c0=np.array([0,5.0,0]);blob(m,cr,lambda c:(np.where((c['Q'][:,1]>.15+.16*np.sin(np.arctan2(c['Q'][:,2],c['Q'][:,0])*4))[:,None],GOLD(c)[0]*1.05,EN(c)[0]),.9,.9),t=c0,imp=1.6)
    for x in(-1,1):
        for z in(-1,1):m.tube(spline([(x*.95,4.3,z*.8),(x*1.15,3.1,z*.95),(x*1.05,1.9,z*.85),(x*.75,1.0,z*.6)],7),np.linspace(.98,.28,22),EN,18)
    m.cut(1.05,.95,WHT,M=rot(ax=-90),t=(0,4.75,-2.0),imp=2.4);m.torus(1.08,.14,GOLD,36,10,M=rot(ax=90),t=(0,4.75,-2.02))
    for p,a in ring(8,1.08):m.sphere(.13,GOLD,8,t=rot(ax=90)@np.array(p)+[0,4.75,-2.14])
    base(m,2.6,1.1);clean(m)

@item('asclepius_rod','Golden Rod of Asclepius','Asclepius',"The healer's staff in solid gold, with an emerald-scaled snake. It hung over the door of a hospital that turned people away.",1250000,1,2,1.8,-18,10)
def _(m):
    m.lathe([[(0,0),(2.5,0)],[(2.5,0),(2.6,.15),(2.6,.55)]],BLK,48);m.lathe([[(2.6,.55),(2.5,.72)],[(2.5,.72),(2.0,.72)]],GOLD,48);m.lathe([[(2.0,.72),(1.9,1.2)],[(1.9,1.2),(0,1.2)]],BLK,48)
    y=np.linspace(1.1,14,60);m.tube(np.stack([.05*np.sin(y*2),y,.05*np.cos(y*1.7)],1),.42+.04*np.sin(y*3.1),GOLD,18,imp=1.3);m.lathe([spline([(.45,13.8),(.8,14.1),(.55,14.5)],6)],GOLD,28);m.cut(.95,1.3,(2.6,1.0,.10),M=rot(ax=180),t=(0,15.2,0),imp=2);[m.tube(spline([(.5*np.cos(a),14.3,.5*np.sin(a)),(.95*np.cos(a),14.8,.95*np.sin(a)),(.85*np.cos(a),15.5,.85*np.sin(a))],5),.1,GOLD,8) for _,a in ring(4,1,0,.5)]
    n=260;u=np.linspace(0,1,n);a=-.5*np.pi+u*2*np.pi*3.6;R=np.interp(u,[0,.1,.85,1],[1.5,1.25,.98,1.35]);yy=1.45+u*10.6;p=np.stack([R*np.cos(a),yy,R*np.sin(a)],1);rr=np.interp(u,[0,.12,.5,.9,1],[.05,.28,.47,.40,.34])
    def sc(c):
        q=c['Q'];k=c['v']*150;h=c['u']*14;f=np.abs(((k+h)%1)-.5)+np.abs(((k-h)%1)-.5);col=lerp((.01,.20,.09),(.06,.68,.30),np.clip(1.15-f*1.1,0,1));return np.where((f>.86)[:,None],np.array((.75,.56,.16)),col),.9,.85
    m.tube(p,rr,sc,16,imp=2);e=p[-1];d=np.array([-.25,.25,-1.]);d=norm(d);M=along((0,0,0),d)
    m.tube(np.array([p[-1],e+d*.5+[0,.15,0]]),.35,sc,14);hc=e+d*.95+[0,.22,0]
    blob(m,lambda v:v*np.array([.62,.95,.42])*np.stack([1-.35*np.clip(v[:,1],0,1),1+0*v[:,0],1-.3*np.clip(v[:,1],0,1)],1),lambda c:(lerp((.03,.42,.18),(.08,.72,.34),noise(c['Q'],3.)),.9,.85),M=M,t=hc,lvl=3)
    for s in(-1,1):m.sphere(.13,flat((.95,.08,.06),.95,.9),10,t=hc+M@np.array([s*.42,.30,0])+[0,.17,0])
    f=hc+d*.9;[m.tube(spline([f-d*.1,f+d*.5,f+d*.9+[s*.22,.08,0]],5),.05,flat((.85,.08,.1),.7,.5),6) for s in(-1,1)];clean(m)

@item('nano_surgeon','Micro-Surgery Robot','Surgeon Bot',"A six-legged robot that operates from the inside. Nobody has found the remote, and it sometimes changes position overnight.",1500000,1,1,.6,-28,26)
def _(m):
    c0=np.array([0,3.3,0]);blob(m,lambda v:v*np.array([2.2,1.35,2.5]),PLW,t=c0,imp=1.4);M=np.diag([1.,1.,1.136]);m.torus(2.2,.17,BLK,56,10,M=M,t=c0);m.torus(2.28,.07,glow(CYA),56,8,M=M,t=c0)
    F=rot(ax=-90);f=c0+[0,.12,-2.1];m.cyl(.95,0,.55,BLK,32,M=F,t=f);m.lathe([[(.78,.55),(.5,.75),(0,.82)]],lambda c:(lerp((.95,.05,.05),(.20,.01,.02),np.clip(np.hypot(c['Q'][:,0],c['Q'][:,2])/.75,0,1)),.95,.95),30,M=F,t=f,imp=2);m.torus(.95,.1,GOLD,32,8,M=F,t=f+[0,0,-.5])
    m.cyl(.9,1.1,1.5,GOLD,32,t=c0);m.cyl(.5,1.45,1.62,glow(CYA),24,t=c0);m.tube(spline([c0+[.9,1.0,.9],c0+[1.1,2.0,1.2],c0+[1.0,2.9,1.8]],6),np.linspace(.1,.04,13),CHR,8);m.sphere(.16,flat((.9,.1,.1),.8,.7),12,t=c0+[1.0,2.95,1.85])
    for s in(-1,1):
        for i,z in enumerate((-1.45,0,1.45)):
            a=c0+[s*1.9*(1 if i==1 else .8),-.1,z];k=np.array([s*(4.1 if i==1 else 3.7),4.6,z*2.0]);t=np.array([s*(5.6 if i==1 else 5.0),0,z*2.9]);m.sphere(.45,BLK,16,t=a);m.tube(np.array([a,k]),np.array([[.3,.3],[.22,.22]]),PLW,12);m.sphere(.42,GOLD,16,t=k);w=k*.35+t*.65;m.tube(np.array([k,w]),np.array([[.24,.24],[.17,.17]]),CHR,12);m.sphere(.22,glow(CYA),12,t=w);m.tube(np.array([w,t]),np.array([[.17,.17],[.02,.02]]),CHR,10)
    clean(m)

@item('bioprinted_kidney','Bio-Printed Kidney','Kidney',"A living kidney grown on a gold lattice. It fits everyone, which has made it very popular and very hard to keep.",1750000,1,1,.8,-16,12)
def _(m):
    c0=np.array([0,5.0,0])
    def kd(v):P=v*np.array([1.75,2.75,1.35]);P[:,0]+=.34*v[:,1]**2*1.9-.5;d=np.exp(-((v-np.array([1,0,0]))**2).sum(1)/.28);P[:,0]-=1.0*d;return P
    def mt(c):
        q=c['Q'];n=noise(q,1.1,4);col=lerp((.45,.03,.05),(.82,.11,.12),n);h=np.abs(((q@np.array([.8,.9,.1])*1.15)%1)-.5);g=np.abs(((q@np.array([-.8,.9,-.1])*1.15)%1)-.5);k=np.maximum(step(h,.44,.48),step(g,.44,.48));return lerp(col,np.tile((.98,.74,.26),(len(q),1)),k),.92,.9
    M=rot(az=-10);blob(m,kd,mt,M=M,t=c0,imp=2)
    for z,y,co,e in((-.45,.45,(.85,.05,.07),(3.7,6.3)),(.1,-.05,(.08,.28,.82),(4.1,4.9)),(.3,-.55,(.92,.72,.25),(3.0,1.2))):m.tube(spline([c0+[.1,y,z],c0+[1.3,y,z],(e[0]*.72,(c0[1]+y+e[1])/2,z),(e[0],e[1],z)],8),np.linspace(.42,.34,25),flat(co,.85,.7),14);d=norm(np.array([e[0]*.28,e[1]-(c0[1]+y+e[1])/2,0]));m.cyl(.48,-.2,.25,CHR,20,M=along((0,0,0),d),t=(e[0],e[1],z))
    R=3.9;a=np.linspace(-.28*np.pi,1.28*np.pi,70);m.tube(np.stack([R*np.cos(a)-.1,5.0+R*np.sin(a),0*a+.1],1),np.tile([.22,.34],(70,1)),CHR,10)
    for an in(.5*np.pi,.80*np.pi,1.14*np.pi):o=np.array([np.cos(an),np.sin(an),0]);p0=np.array([-.1,5,.1])+o*3.75;l=(1.1,1.35,1.3)[int(an*2.2)%3];m.tube(np.array([p0,p0-o*l]),np.array([[.2,.2],[.07,.07]]),GOLD,12);m.sphere(.3,glow(CYA),14,t=p0+o*.3)
    base(m,2.9,1.1);m.box(1.2,1.6,.8,CHR,.15,t=(-1.9,1.6,.1));m.box(1.2,1.6,.8,CHR,.15,t=(1.9,1.6,.1));clean(m)

@item('cryo_cell_tank','Cryogenic Stem Cell Tank','Stem Cells',"A tank of stem cells held at minus 196 degrees. The keypad code is the birthday of someone who is still inside.",2000000,2,2,8.5,-24,16)
def _(m):
    W=PLW;m.lathe([[(0,.5),(3.2,.5)],spline([(3.2,.5),(3.75,.8),(3.9,1.5)],6)],BLK,64);m.lathe([[(3.9,1.5),(3.9,2.0)]],glow(CYA),64);m.lathe([[(3.9,2.0),(3.9,7.2)]],W,64,imp=1.3);m.lathe([[(3.9,7.2),(4.02,7.25),(4.02,7.6),(3.9,7.65)]],GOLD,64);m.lathe([spline([(3.9,7.65),(3.7,8.7),(2.7,9.6),(1.7,9.9)],8)],CHR,64);m.lathe([[(1.7,9.9),(1.7,10.7)]],BLK,40);m.lathe([[(1.7,10.7),(2.1,10.75),(2.1,11.4)],[(2.1,11.4),(1.85,11.65)],[(1.85,11.65),(0,11.65)]],W,40)
    m.torus(1.0,.2,GOLD,32,10,t=(0,12.3,0));m.cyl(.25,11.6,12.3,CHR,14);[m.tube(np.array([[0,12.3,0],[np.cos(a),12.3,np.sin(a)]]),.12,GOLD,8) for a in(0,2.09,4.19)]
    F=rot(ax=-90);o=np.array([-.5,4.9,-3.3]);m.lathe([[(0,0),(2.05,0)],[(2.05,0),(2.05,.95),(1.9,1.1)],[(1.9,1.1),(1.55,1.1)],[(1.55,1.1),(1.5,.95)]],CHR,48,M=F,t=o)
    def cells(c):
        q=c['Q'];x=q[:,[0,2]]*1.9;ce=np.floor(x);b=np.full(len(q),9.);e=np.zeros(len(q))
        for dx in(-1,0,1):
            for dy in(-1,0,1):k=ce+[dx,dy];h=np.modf(np.abs(np.sin(k@np.array([[127.1,269.5],[311.7,183.3]]))*43758.5))[0];r=np.linalg.norm(x-k-.15-h*.7,axis=1);e=np.where(r<b,h[:,0],e);b=np.minimum(b,r)
        col=lerp((.02,.16,.34),(.10,.66,.86),np.clip(1-b*1.3,0,1));col=np.where((np.abs(b-.42)<.06)[:,None],(.65,1.,1.),col);return np.where((b<.15)[:,None],np.where((e>.5)[:,None],(.95,.45,.85),(1.,.85,.4)),col),.95,.95
    m.lathe([[(1.5,.95),(0,.95)]],cells,48,M=F,t=o,imp=2.4)
    for p,a in ring(10,1.8):m.cyl(.11,0,.13,GOLD,8,M=F,t=F@(np.array(p)+[0,1.08,0])+o)
    M=rot(ay=-38);k=M@np.array([0,0,-3.95]);DS=art(300,420,lambda im,d,F_:(d.rectangle([20,20,280,140],fill=(8,16,22)),d.text((150,80),'-196°C',font=F_(58,True),fill=(90,235,255),anchor='mm'),[d.rounded_rectangle([40+j*80,170+i*78,100+j*80,230+i*78],10,fill=(226,230,234)) for i in range(3) for j in range(3)]))
    m.box(1.7,2.6,.3,dec(BLK,DS,2,-.15,1.6,2.45,1),.06,M=M,t=k+[0,5.0,0],imp=2)
    for an in(80,-100):Q=rot(ay=an);m.tube(spline([Q@np.array(p) for p in((-1.4,6.6,-3.8),(-1.4,6.7,-4.9),(0,6.7,-5.1),(1.4,6.7,-4.9),(1.4,6.6,-3.8))],6),.25,BLK,10)
    for p,a in ring(4,2.9,0,.5):m.cyl(.55,0,.6,BLK,16,t=p)
    clean(m)

@item('pulse_defibrillator','Pulse-X Defibrillator','Pulse-X',"A carbon and gold defibrillator built for a private jet. It has restarted four hearts and two engines.",2350000,2,2,4.2,-26,24)
def _(m):
    Y=flat((.93,.66,.05),.75,.55);C=BLK
    m.box(11.5,6.6,5.0,C,.8,t=(0,3.5,0));m.box(11.8,1.0,5.3,Y,.4,t=(0,1.3,0));m.box(11.8,1.0,5.3,Y,.4,t=(0,5.9,0))
    def S(im,d,F):
        d.rectangle([0,0,640,400],fill=(6,12,18))
        for i in range(0,640,40):d.line([i,0,i,400],fill=(14,34,44),width=1)
        for i in range(0,400,40):d.line([0,i,640,i],fill=(14,34,44),width=1)
        p=[];[p.extend([(x,230),(x+40,230),(x+54,200),(x+68,230),(x+80,250),(x+96,70),(x+112,320),(x+126,230),(x+150,190),(x+175,230)]) for x in(0,190,380)];d.line(p,fill=(70,255,140),width=8);d.text((626,50),'72',font=F(84),fill=(70,255,140),anchor='rm');d.text((20,365),'360 J   READY',font=F(38,True),fill=(255,200,60),anchor='lm')
    m.box(6.6,4.0,.25,dec(C,art(640,400,S),2,-.125,6.3,3.7,1),.05,t=(-1.8,3.55,-2.6),imp=2);F=rot(ax=-90);m.cyl(1.1,0,.55,flat((.88,.07,.07),.8,.65),36,M=F,t=(3.7,4.2,-2.45));m.torus(1.15,.13,GOLD,40,8,M=F,t=(3.7,4.2,-2.6));m.hull([(3.7+x,4.2+y,z) for z in(-2.99,-3.06) for x,y in((.15,.75),(-.42,-.05),(0,-.05))],PLW,imp=2);m.hull([(3.7+x,4.2+y,z) for z in(-2.99,-3.06) for x,y in((-.15,-.75),(.42,.08),(0,.08))],PLW,imp=2)
    for i in range(3):m.cyl(.3,0,.3,(glow(LIM),glow(AMB),PLW)[i],18,M=F,t=(2.7+i*1.0,2.35,-2.45))
    for s in(-1,1):
        o=np.array([s*2.9,6.75,.1]);M=rot(ay=s*6);m.box(3.3,.35,3.7,CHR,.14,M=M,t=o+[0,.1,0]);m.box(3.0,.7,3.4,(flat((.85,.08,.08),.75,.6),BLUE)[s>0],.3,M=M,t=o+[0,.6,0]);[m.tube(np.array([[0,.8,z],[0,1.75,z*.92]])@M.T+o,.34,C,14) for z in(-1.1,1.1)];m.tube(np.array([[0,1.75,-1.45],[0,1.75,1.45]])@M.T+o,.42,C,16);m.cyl(.24,0,.14,glow(CYA),14,t=o+M@np.array([0,2.1,-.7]))
        k=np.linspace(0,1,150);q=spline([o+[0,1.75,1.3],o+[s*.6,1.6,2.9],[s*6.3,5.2,3.0],[s*6.7,2.6,1.4],[s*5.6,1.9,.6]],38);q=q[np.linspace(0,len(q)-1,150).astype(int)];m.tube(q+np.stack([0*k,.2*np.sin(k*130),.2*np.cos(k*130)],1)*np.minimum(1,8*k*(1-k))[:,None],.14,C,6)
    clean(m)

@item('neural_brain','Synthetic Brain','Synth Brain',"An artificial brain wired with gold. It was switched on once for nine seconds, and the team spent the rest of the night unplugging things.",3600000,2,2,2.9,-34,18)
def _(m):
    c0=np.array([0,7.1,0])
    def rid(q):return 1-np.abs(np.sin((noise(q,.62,3)*9+noise(q+30,1.3,2)*2.2)*np.pi))
    def br(s):
        def f(v):P=v*np.array([2.1,2.35,3.5]);P[:,1]-=.5*np.clip(-v[:,1],0,1)**2*-1.2*0;P[:,1]=np.where(P[:,1]<-1.1,-1.1+(P[:,1]+1.1)*.45,P[:,1]);x=P[:,0]*s;P[:,0]=s*np.where(x<-.9,-.9+(x+.9)*.25,x);return P*(1-.085*step(rid(P+s*7),.45,1.))[:,None]
        return f
    def mt(s):
        def g(c):q=c['Q'];r=step(rid(q+s*7),.42,.98);n=noise(q,2.,3);col=lerp(lerp((.86,.42,.50),(.98,.62,.66),n),np.tile((.40,.07,.17),(len(q),1)),r);return lerp(col,np.tile((.15,.95,1.),(len(q),1)),step(r,.93,1.)*(noise(q,.5,2)>.52)),.85,.75
        return g
    for s in(-1,1):blob(m,br(s),mt(s),t=c0+[s*1.02,0,0],imp=2,lvl=4)
    def ce(c):q=c['Q'];k=np.abs(np.sin(q[:,1]*9));return lerp((.50,.14,.22),(.92,.52,.56),k),.8,.6
    blob(m,lambda v:v*np.array([1.7,.95,1.2]),ce,t=c0+[0,-1.7,1.9],lvl=3);m.tube(spline([c0+[0,-1.3,.8],c0+[0,-2.6,1.0],c0+[0,-4.3,.6],[0,1.6,.3]],8),np.linspace(.62,.4,25),flat((.95,.72,.70),.7,.5),16)
    for i in range(7):m.torus(.6-.022*i,.1,GOLD,24,8,t=c0+[0,-2.35-i*.42,.95-.06*i])
    a=np.arange(64)/64*2*np.pi;m.tube(np.stack([3.55*np.cos(a),0*a+6.5,4.05*np.sin(a)],1),np.tile([.2,.34],(64,1)),GOLD,10,True)
    for i in range(10):
        an=(i+.5)*2*np.pi/10;p=np.array([3.55*np.cos(an),6.6,4.05*np.sin(an)]);q=np.array([2.72*np.cos(an),7.9+.35*(i%2),3.0*np.sin(an)]);m.tube(spline([p,p*[1.03,1,1.03]+[0,1.0,0],q*[1.12,1,1.12]+[0,.5,0],q],6),.1,CHR,8);m.sphere(.27,glow(CYA),14,t=q*[1.03,1,1.03]);m.cyl(.2,-.15,.3,BLK,12,t=p)
    base(m,3.3,1.4);m.torus(2.4,.12,glow(CYA),44,8,t=(0,1.45,0));[m.tube(spline([(2.3*np.cos(an),1.3,2.3*np.sin(an)),(3.2*np.cos(an),3.4,3.5*np.sin(an)),(3.55*np.cos(an),6.4,4.05*np.sin(an))],7),.2,CHR,10) for an in(.9,2.24,4.04,5.38)];clean(m)

@item('surgical_arm','Autonomous Surgical Arm','Surgical Arm',"A robotic arm that can operate without a surgeon. The last log entry says the procedure was a success and that nobody had asked for it.",4200000,2,2,7.2,-24,14)
def _(m):
    W=PLW;m.cyl(3.0,0,.9,BLK,56);m.lathe([[(3.0,.9),(3.0,1.1)]],glow(CYA),56);m.cyl(2.7,1.0,2.2,W,56,bev=.3);m.cyl(1.7,2.1,3.2,BLK,40);X=rot(az=90)
    def joint(p,r,w):m.cyl(r,-w,w,W,40,M=X,t=p,bev=.2);m.torus(r*.72,.09,glow(CYA),36,8,M=X,t=np.array(p)+[w+.02,0,0]);m.torus(r*.72,.09,glow(CYA),36,8,M=X,t=np.array(p)-[w+.02,0,0]);[m.cyl(r*.5,-w-.12,w+.12,GOLD,28,M=X,t=p)]
    A=np.array([0,4.5,.6]);Bp=np.array([0,10.6,3.3]);Cp=np.array([0,12.0,-3.2]);D_=np.array([0,8.9,-5.0])
    m.hull([(x,y,z) for x in(-1.1,1.1) for y,z in((2.8,-.7),(2.8,1.9),(4.6,-.5),(4.6,1.7))],W);joint(A,1.55,1.35)
    def limb(a,b,r0,r1,mt=W):M=along(a,b);L=np.linalg.norm(b-a);m.lathe([spline([(r0*.8,.6),(r0,1.4),((r0+r1)/2,L*.5),(r1,L-1.2),(r1*.8,L-.5)],6)],mt,36,M=M,t=a,imp=1.2);m.lathe([[(r0*1.03,1.5),(r0*1.03,1.75)]],GOLD,36,M=M,t=a);m.lathe([[((r0+r1)/2*1.02,L*.5),((r0+r1)/2*1.02,L*.5+.9)]],BLUE,36,M=M,t=a)
    limb(A,Bp,1.15,.95);joint(Bp,1.3,1.15);limb(Bp,Cp,.98,.75);joint(Cp,1.0,.9);limb(Cp,D_,.68,.55,CHR)
    m.tube(spline([A+[1.5,.3,.9],A+[2.1,2.6,2.4],Bp+[1.9,-1.0,1.2],Bp+[1.5,.9,.3],(Bp+Cp)/2+[1.3,1.0,0],Cp+[1.0,.7,.4]],12),.17,BLK,8);joint(D_,.72,.62);T=D_+[0,-2.3,-.3];M=along(D_,T);m.cyl(.62,.5,1.5,BLK,28,M=M,t=D_);m.cyl(.45,1.45,2.0,GOLD,24,M=M,t=D_);m.torus(.63,.07,glow(CYA),28,8,M=M,t=D_+(T-D_)*.45)
    m.hull([T+np.array(p) for p in((-.22,.4,-.07),(.22,.4,-.07),(-.22,.4,.07),(.22,.4,.07),(-.3,-1.0,0),(.3,-.7,0),(-.28,-2.3,0),(.12,-1.5,.03),(.12,-1.5,-.03))],CHR,imp=2)
    for s in(-1,1):m.tube(spline([T+[s*.3,.5,0],T+[s*1.1,-.2,-.1],T+[s*1.0,-1.2,-.1],T+[s*.55,-1.9,-.1]],6),np.linspace(.15,.06,19),CHR,8)
    m.box(2.7,.75,.08,dec(W,art(500,140,lambda im,d,F:d.text((250,70),'MEDEX-1',font=F(96),fill=(20,110,150),anchor='mm')),2,-.04,2.5,.7,1),.01,t=(0,1.6,-2.69),imp=2);clean(m)

@item('panacea','Panacea','Panacea',"One dose that cures anything. Three companies, two governments and every man in Tarkov with a rifle would like to be the one who drinks it.",9600000,1,2,1.6,-20,12)
def _(m):
    base(m,2.9,1.2);m.torus(2.25,.13,glow(CYA),48,8,t=(0,1.22,0));c0=np.array([0,5.3,0]);r=2.45
    def liq(c):
        q=c['Q'];a=np.arctan2(q[:,2],q[:,0]);w=noise(q*[1,.8,1]+noise(q,.5,2)[:,None]*2.,.75,4);sw=.5+.5*np.sin(a*2+q[:,1]*1.7+w*9);col=lerp((.02,.42,.62),(.20,.98,.95),sw);col=lerp(col,np.tile((1.,.80,.30),(len(q),1)),step(w,.50,.66));col=lerp(col,np.tile((1.,1.,.96),(len(q),1)),(noise(q,6.,2)>.73)*.9);top=q[:,1]>1.35+.08*np.sin(a*3);return np.where(top[:,None],np.array((.74,.90,.94)),col),.97,.95
    t=np.linspace(-np.pi/2,1.16,26);m.lathe([np.stack([np.maximum(r*np.cos(t),0),r*np.sin(t)],1)],liq,60,t=c0,imp=2);G=flat((.74,.90,.94),.97,.9);x,y=r*np.cos(1.16),r*np.sin(1.16);m.lathe([spline([(x,y),(.78,2.7),(.70,3.6),(.72,4.3)],6)],G,40,t=c0);m.lathe([spline([(.72,4.25),(1.05,4.4),(1.05,4.75),(.8,4.9)],5),[(.8,4.9),(0,4.9)]],GOLD,40,t=c0);m.torus(.82,.11,GOLD,32,8,t=c0+[0,2.75,0]);m.cut(.85,1.2,(2.6,1.3,.12),M=rot(ax=180),t=c0+[0,5.75,0],imp=2)
    [m.tube(spline([c0+[.7*np.cos(a),4.85,.7*np.sin(a)],c0+[.95*np.cos(a),5.4,.95*np.sin(a)],c0+[.7*np.cos(a),6.05,.7*np.sin(a)]],5),.09,GOLD,8) for _,a in ring(4,1,0,.5)]
    for i,(_,a) in enumerate(ring(3,1,0,.58)):
        e=np.array([np.cos(a),0,np.sin(a)]);P=[(2.3,1.1),(2.0,1.9),(2.55,3.2),(2.68,5.0),(2.45,6.3),(1.7,7.45),(.85,8.1)];m.tube(spline([e*q+[0,h,0] for q,h in P],8),np.interp(np.linspace(0,1,49),[0,.3,.8,1],[.3,.2,.15,.1]),GOLD,12);m.sphere(.38,GOLD,14,t=e*2.35+[0,1.2,0]);m.cut(.32,.34,(RED,GRN,PUR)[i],n=6,M=outward(a),t=e*2.86+[0,5.0,0],imp=1.6);m.torus(.34,.08,GOLD,20,6,M=outward(a),t=e*2.80+[0,5.0,0])
    a=np.linspace(0,2*np.pi*1.0,80);m.torus(2.52,.11,GOLD,56,8,t=c0+[0,-.3,0]);clean(m)

MED=dict(Common='golden_capsule crystal_syringe silver_otoscope',Uncommon='bionic_eye pacemaker spine_implant diamond_molar',Rare='asclepius_rod nano_surgeon bioprinted_kidney cryo_cell_tank pulse_defibrillator',Epic='neural_brain surgical_arm',Legendary='panacea')
for _k,_v in MED.items():
    for _i in _v.split(): next(x for x in I if x['key']==_i)['rarity']=_k
MEDS=set(' '.join(MED.values()).split())
assert len(I)==70 and len(MEDS)==15 and all('rarity' in x for x in I) and len({x['key'] for x in I})==70

# ================= Detail pass: engraving, panel lines, carbon weave, extra hardware =================
def _tag(f,k):f.k=k;return f
for _m,_k in((GOLD,'gold'),(OLDG,'gold'),(CHR,'chrome'),(SS,'chrome'),(TI,'ti'),(PLAT,'chrome'),(BLK,'carbon'),(PLW,'panel'),(BLUE,'enamel')):_m.k=_k
_flat0,_glow0,_dec0,_wrap0=flat,glow,dec,wrap
def flat(*a,**k):return _tag(_flat0(*a,**k),'enamel')
def glow(*a,**k):return _tag(_glow0(*a,**k),'glow')
def dec(*a,**k):return _tag(_dec0(*a,**k),'decal')
def wrap(*a,**k):return _tag(_wrap0(*a,**k),'decal')
_MT=[text([(.5,.5,t,.62)],0,512,64) for t in('TG-MED 07','STERILE','No. 0417','CLASS III','SERVICE','CAUTION 12V')]
def sky(n,s=1.):                                                # baked studio reflection: dark horizon, soft boxes
    y=n[:,1]+.22*n[:,0];a=np.arctan2(n[:,0],-n[:,2]);r=.62+.30*step(y,-.5,.9)+.55*np.exp(-((y-.42)/.13)**2)*(.6+.4*np.cos(a*2+.7))-.38*np.exp(-((y-.04)/.10)**2)+.30*np.exp(-((a+.75)/.16)**2)*(np.abs(y)<.9)+.16*np.exp(-((a-1.2)/.10)**2);return 1+(r-.8)*s
def hsh(a,b):return np.modf(np.abs(np.sin(a*127.1+b*311.7)*43758.5))[0]
ln=lambda d,w:1-step(d,w*.5,w)
def rich(m):
    for p in m.parts:
        if p['gem'] is not None:continue
        p['mat']=_rich(p['mat'],getattr(p['mat'],'k',None),p['w'],p['h'],bool(np.allclose(p['P'][p['uv'][:,0]<1e-9].mean(0),p['P'][p['uv'][:,0]>1-1e-9].mean(0),atol=1e-3)) if (p['uv'][:,0]<1e-9).any() and (p['uv'][:,0]>1-1e-9).any() else False,len(p['P'])>12)
def _rich(mat,k,w,h,loop,curved):
    sm=min(w,h)
    def f(c):
        r=mat(c);col,g,s=r[:3];n=len(c['Q']);col=np.asarray(col)*np.ones((n,3));g=g*np.ones(n);s=s*np.ones(n);H=np.zeros(n) if len(r)<4 else r[3];x,y=c['u']*w,c['v']*h;ex=np.minimum(x,w-x) if not loop else np.full(n,9.);ey=np.minimum(y,h-y);e=np.minimum(ex,ey)
        K=lambda per:max(1,round(w/per))/w                          # whole number of repeats round a closed part
        if k=='gold':
            if sm>.34 and max(w,h)>.9:
                kx=K(.62)*2*np.pi;yy=y/h;b=.5+.5*np.sign(ey-.07);rows=max(1,round(h/.55));yr=(yy*rows)%1;A=np.abs(yr-.5-.30*np.sin(x*kx));B=np.abs(yr-.5+.30*np.sin(x*kx));C=np.abs(np.hypot(((x*kx/np.pi)%1-.5)*.62,(yr-.5)*.55)-.12);E=np.maximum(np.maximum(ln(A,.10),ln(B,.10)),ln(C,.05))*b;E=np.maximum(E,ln(np.abs(ey-.07),.03))
                col=col*(1-.62*E)[:,None];H=H-.028*E
            elif max(w,h)>1.2:z=np.abs(((y if h>w else x)/.16)%1-.5);col=col*(.72+.56*z)[:,None];H=H+.012*z
            col=np.clip(col*sky(c['N'],1.05)[:,None],0,1);g=np.full(n,.86);s=np.full(n,.95)
        elif k in('chrome','ti'):
            b=noise(np.stack([x*.5,y*16,0*x],-1),1.,2);col=col*(.90+.2*b)[:,None]
            if sm>.5:
                rg=np.maximum(ln(np.abs(ey-.10),.030),ln(np.abs(ey-.17),.022));col=col*(1-.55*rg)[:,None];H=H-.02*rg
                if h>1.2 and w>1.5:
                    t=np.abs((x*K(.9))%1-.5)/K(.9);a=(np.abs(y-h*.5)<.34*min(h,2.))&(t<.05);col=np.where(a[:,None],col*.45,col);H=H-.03*a
            if k=='ti':col=col*(1+.10*np.stack([np.sin(c['P'][:,1]*.9+2),0*x,np.sin(c['P'][:,1]*.9)],-1))
            col=np.clip(col*sky(c['N'],1.35)[:,None],0,1);g=np.full(n,.9);s=np.full(n,1.)
        elif k=='carbon':
            q=.15;i,j=np.floor(x/q),np.floor(y/q);tw=((i+j)%4<2);fx,fy=(x/q)%1-.5,(y/q)%1-.5;sh=np.where(tw,1-4*fx*fx*.6,1-4*fy*fy*.6);col=np.array((.030,.033,.040))+np.array((.105,.115,.135))*(np.where(tw,.85,.40)*sh)[:,None]
            if sm>.5:rg=ln(np.abs(e-.09),.03);col=np.where((rg>.5)[:,None],(.30,.24,.11),col)
            H=H+.006*sh;col=np.clip(col*sky(c['N'],.8)[:,None],0,1);g=np.full(n,.9);s=np.full(n,.8)
        elif k=='panel' and sm>.7:
            pw,ph=2.1,1.35;kx=max(1,round(w/pw)) if loop or w>1.5 else 1;ky=max(1,round(h/ph)) if h>1.2 else 1;Y=c['v']*ky;j=np.floor(np.clip(Y,0,ky-1e-6));X=c['u']*kx+(.5*(j%2) if loop else 0);i=np.floor(X)%kx;fx=(X-np.floor(X))*w/kx;fy=(Y-j)*h/ky;W_,H_=w/kx,h/ky;d=np.minimum(np.minimum(fx,W_-fx),np.minimum(fy,H_-fy));t=hsh(i+w,j+h*3)
            col=col*(.90+.14*hsh(i+3,j+7))[:,None];col=np.where((t>.86)[:,None],col*np.array((.50,.56,.62)),col);se=ln(d,.045);col=col*(1-.80*se)[:,None];H=H-.035*se;hi=ln(np.abs(d-.075),.03);col=np.clip(col*(1+.14*hi)[:,None],0,1)
            bx,by=np.minimum(fx,W_-fx)-.19,np.minimum(fy,H_-fy)-.19;rr=np.hypot(bx,by);bo=rr<.075;col=np.where(bo[:,None],np.array((.42,.45,.50))*(1-.6*(np.abs(bx+by)<.022))[:,None],col);col=np.where(((rr>=.075)&(rr<.10))[:,None],col*.45,col);H=np.where(bo,H+.02,H)
            ve=(t<.20)&(np.abs(fx-W_/2)<W_*.30)&(np.abs(fy-H_/2)<H_*.26);sl=ve&((fy/.15)%1<.5);col=np.where(sl[:,None],(.05,.055,.065),col);H=np.where(sl,H-.05,H)
            lb=(t>.34)&(t<.66)&(W_>1.1)
            if lb.any():
                a=np.zeros(n)
                for z,tx in enumerate(_MT):
                    q=lb&(np.floor(t*97)%len(_MT)==z)
                    if q.any():a[q]=sample(tx,(fx[q]-W_/2)/1.25+.5,.5-(fy[q]-H_*.42)/.156)
                col=lerp(col,np.tile((.10,.16,.24),(n,1)),a*.85);br=lb&(np.abs(fx-W_/2)<.5)&(np.abs(fy-H_*.42+.15)<.022);col=np.where(br[:,None],(.06,.55,.70),col)
            col=np.clip(col*sky(c['N'],.42)[:,None],0,1);g=np.full(n,.72);s=np.full(n,.6)
        elif k=='enamel' and sm>.45:
            q=.20;a=np.stack([x/q,y/q/1.1547],-1);b1=np.abs((a-np.round(a))*[1,1.1547]);a2=a-[.5,.5];b2=np.abs((a2-np.round(a2))*[1,1.1547]);hx=lambda b:np.maximum(b[:,0],b[:,0]*.5+b[:,1]*.866);hd=np.minimum(hx(b1),hx(b2));ed=step(hd,.36,.48)*(e>.20);col=col*(1-.38*ed)[:,None];H=H-.012*ed;ps=ln(np.abs(e-.14),.035) if sm>.8 else 0*x;col=np.where((ps>.5)[:,None],(.86,.66,.24),col);col=np.clip(col*sky(c['N'],.75)[:,None],0,1);g=np.full(n,.88);s=np.full(n,.85)
        elif k=='glow' and sm>.28:
            a=np.abs(((x*K(.30)))%1-.5);b=np.abs(((y/.30)+.5*(np.floor(x*K(.30))%2))%1-.5);ce=np.maximum(step(a,.38,.47),step(b,.38,.47));col=np.clip(col*(1-.55*ce)[:,None]+.18*(np.maximum(a,b)<.16)[:,None],0,1)
        elif k=='decal':g=np.maximum(g,.6)
        else:
            po=noise(c['Q'],7.,2);H=H+.018*(po-.5)*(k is None);col=np.clip(col*sky(c['N'],.45)[:,None],0,1)
        return col,g,s,H
    return f
# ---- extra hardware
Fz=rot(ax=-90)
def bolts(m,n,r,o,M=None,s=.13,mt=None,off=0,hx=True):
    M=np.eye(3) if M is None else M
    for p,a in ring(n,r,0,off):m.cyl(s,-.02,s*.8,mt or CHR,6 if hx else 10,M=M,t=M@np.array(p)+np.array(o,float))
def gems(m,n,r,o,cols,M=None,s=.16,off=0):
    for i,(p,a) in enumerate(ring(n,r,0,off)):
        K=np.eye(3) if M is None else M;Z=K@outward(a);q=K@np.array(p)+np.array(o,float);m.cut(s,s,cols[i%len(cols)],n=6,M=Z,t=q);m.torus(s*1.08,s*.24,GOLD,14,6,M=Z,t=q)
def gauge(m,o,r=.7,M=None,a=.6,co=(.85,.1,.1)):
    M=Fz if M is None else M;o=np.array(o,float);m.lathe([[(r,0),(r,.28),(r*.86,.36)],[(r*.86,.36),(r*.80,.28)]],GOLD,30,M=M,t=o)
    def fc(c):
        q=c['Q']/r;rr=np.hypot(q[:,0],q[:,2]);t=np.arctan2(q[:,2],q[:,0]);col=np.tile((.93,.94,.94),(len(q),1));k=(rr>.56)&(rr<.72)&(np.abs((t*12/np.pi)%1-.5)>.36);col[k]=(.06,.08,.10);k=(rr>.58)&(rr<.74)&(t>.9)&(t<2.0);col[k]=co;u=q[:,0]*np.cos(a)+q[:,2]*np.sin(a);v=-q[:,0]*np.sin(a)+q[:,2]*np.cos(a);col[(u>-.15)&(u<.6)&(np.abs(v)<.05)]=(.75,.05,.05);col[rr<.12]=(.1,.1,.12);return col,.9,.8
    m.lathe([[(r*.82,.28),(0,.28)]],_tag(fc,'decal'),30,M=M,t=o,imp=1.8)
def piston(m,a,b,r=.16):
    a,b=np.array(a,float),np.array(b,float);c=a*.45+b*.55;m.tube(np.array([a,c]),r,BLK,12);m.tube(np.array([c,b]),r*.55,CHR,10)
    for p in(a,b):m.sphere(r*1.25,GOLD,12,t=p)
    m.cyl(r*1.15,-.08,.08,GOLD,14,M=along(a,b),t=c)
def cable(m,pts,r=.09,co=None,n=8,cl=3):
    q=spline(pts,n);m.tube(q,r,co or BLK,8)
    for i in np.linspace(0,len(q)-1,cl+2).astype(int)[1:-1]:m.cyl(r*1.6,-.09,.09,GOLD,10,M=along(q[i-1],q[min(i+1,len(q)-1)]),t=q[i])
def leaf(m,o,d,up,l=.9,w=.28,mt=None):
    o,d,up=np.array(o,float),norm(np.array(d,float)),norm(np.array(up,float));sd=norm(np.cross(d,up));up=np.cross(sd,d);m.hull([o,o+d*l*.45+sd*w,o+d*l*.45-sd*w,o+d*l*.45+up*w*.35,o+d*l*.75+sd*w*.55,o+d*l*.75-sd*w*.55,o+d*l+up*w*.5,o+d*l*.4-up*w*.12],mt or GOLD,imp=1.2)
def plate(m,o,w,h,t1,t2='',M=None,mt=None):
    a=art(int(w*220),int(h*220),lambda im,d,F:(d.rectangle([6,6,im.width-7,im.height-7],outline=(30,22,8),width=5),d.text((im.width/2,im.height*(.36 if t2 else .5)),t1,font=F(min(im.height*(.40 if t2 else .6),im.width*1.35/len(t1))),fill=(30,22,8),anchor='mm'),t2 and d.text((im.width/2,im.height*.73),t2,font=F(min(im.height*.24,im.width*1.35/len(t2))),fill=(30,22,8),anchor='mm')))
    m.box(w,h,.1,_dec_k(mt or metal((.86,.66,.26),.92,.6,.85,.9,.02),a,w,h),.02,M=M,t=o,imp=2)
def _dec_k(mt,a,w,h):return dec(mt,a,2,-.05,w*.96,h*.96,1)
def crown(m,r,y,n=12,l=.55,t=(0,0,0)):
    for p,a in ring(n,r,y):leaf(m,np.array(p)+t,[np.cos(a)*.35,1,np.sin(a)*.35],[np.cos(a),0,np.sin(a)],l,l*.34)
def foot(m,r,h,key,sub,g=True):                                  # ornate base dressing
    bolts(m,16,r*.80,(0,h,0),s=.09,mt=GOLD,hx=False);m.torus(r*.97,.07,GOLD,56,8,t=(0,h-.02,0));m.torus(r*1.0,.06,GOLD,56,8,t=(0,.16,0))
    g and gems(m,12,r+.01,(0,h*.54,0),(RED,BLU,GRN),s=min(.13,h*.13));plate(m,(0,h*.55,-r-.07),min(2.2,r*.95),h*.62,key,sub)
def X1(m):
    base(m,2.6,1.0);foot(m,2.6,1.0,'AURUM','1 DOSE')
def xf(m,M,t,i0=0):
    for p in m.parts[i0:]:p['P']=p['P']@M.T+t;p['N']=p['N']@M.T;p['Mx']=M@p['Mx']
def x_capsule(m):
    M0=rot(ay=24)@rot(az=-64);o=np.array([-2.5,1.55,0])
    for y,mt in((.05,CHR),(.55,GOLD),(1.95,GOLD),(4.3,GOLD),(5.35,GOLD)):m.torus(1.53 if y<3 else 1.57,.075,mt,44,8,M=M0,t=M0@np.array([0,y,0])+o)
    gems(m,10,1.5,M0@np.array([0,1.25,0])+o,(RED,WHT),M=M0,s=.20);gems(m,10,1.56,M0@np.array([0,4.83,0])+o,(WHT,BLU),M=M0,s=.20)
    for p,a in ring(8,1.5,0,.5):
        for y,L in((-.05,-1),):leaf(m,M0@(np.array(p)*.99+[0,y,0])+o,M0@np.array([np.cos(a)*-.35,-1,np.sin(a)*-.35]),M0@np.array([np.cos(a),-.3,np.sin(a)]),1.0,.30)
    for p,a in ring(3,1.25,0,.1):m.tube(np.array([M0@(np.array(p)+[0,2.0,0])+o,M0@(np.array(p)+[0,4.0,0])+o]),.07,GOLD,8)
    M=rot(ax=0);i=len(m.parts);xf(m,np.eye(3),np.array([0,1.55,0]));m.box(6.6,.5,3.6,BLK,.16,t=(.1,.3,0));m.box(6.3,.12,3.3,GOLD,.04,t=(.1,.6,0))
    for x in(-1.9,1.9):
        for s in(-1,1):m.tube(spline([(x,.6,s*1.1),(x,1.3,s*1.5),(x+.1,2.2,s*1.62)],7),np.linspace(.2,.12,15),GOLD,10);m.sphere(.22,GOLD,12,t=(x+.1,2.3,s*1.62))
    for q in m.parts[:i]:pass
    plate(m,(.1,.32,-1.86),2.6,.42,'AURUM  /  1 DOSE');[m.cyl(.13,.62,.75,CHR,6,t=(x,0,z)) for x in(-2.9,3.1) for z in(-1.3,1.3)]
def x_syringe(m):
    M=rot(ay=18)@rot(az=-38);o=np.array([0,1.3,0]);P=lambda *p:M@np.array(p,float)+o
    for y,r in((.12,1.0),(.45,.99),(6.05,.99),(6.3,1.0)):m.torus(r,.085,GOLD,40,8,M=M,t=P(0,y,0))
    for p,a in ring(4,1.03,0,.10):
        if np.sin(a)<-.8:continue
        m.tube(np.array([P(p[0],.2,p[2]),P(p[0],6.3,p[2])]),.085,GOLD,8);[m.sphere(.13,GOLD,10,t=P(p[0],y,p[2])) for y in(1.7,3.2,4.7)]
    gems(m,8,.99,P(0,6.18,0),(RED,BLU),M=M,s=.13);gems(m,8,.72,P(0,-.2,0),(GRN,WHT),M=M,s=.12);m.torus(.33,.07,CHR,24,8,M=M,t=P(0,-.75,0));m.torus(.33,.07,CHR,24,8,M=M,t=P(0,-1.05,0))
    for y in np.linspace(7.0,9.0,9):m.torus(.23,.045,GOLD,18,6,M=M,t=P(0,y,0))
    for s in(-1,1):m.torus(.34,.09,GOLD,22,8,M=M,t=P(s*1.95,6.5,0));m.cut(.22,.22,BLU,M=M,t=P(s*1.95,6.58,0));leaf(m,P(s*.5,9.7,0),M@np.array([s*.9,.8,0]),M@np.array([0,0,-1.]),.75,.22)
    for p,a in ring(6,.95,0):leaf(m,P(*(np.array(p)+[0,.0,0])),M@np.array([-np.cos(a)*.75,-.8,-np.sin(a)*.75]),M@np.array([np.cos(a),-.6,np.sin(a)]),.8,.26)
def x_otoscope(m):
    c0=np.array([0,8.3,0]);M=rot(ax=-98);P=lambda *p:M@np.array(p,float)+c0
    bolts(m,10,1.12,P(0,-1.1,0),M@rot(ax=180),s=.09,mt=GOLD);m.lathe([[(.62,-1.1),(.62,-1.42),(.5,-1.5)]][::1],CHR,28,M=M@np.diag([1,1,1]),t=c0);m.cyl(.55,1.05,1.5,_tag(lambda c:(np.tile((.10,.35,.55),(len(c['Q']),1))*(1.6-np.hypot(c['Q'][:,0],c['Q'][:,2])*1.6)[:,None],.97,1.),'decal'),28,M=M@rot(ax=180),t=c0)
    for y in(-.6,-.2,.2):m.torus(1.31,.06,CHR,40,8,M=M,t=P(0,y,0))
    for y in np.linspace(1.35,2.7,5):m.torus(.95-(y-1.)*.29,.045,GOLD,26,6,M=M,t=P(0,y,0))
    gauge(m,(1.3,8.3,0),.6,rot(az=-90));gauge(m,(-1.3,8.3,0),.6,rot(az=90),1.9)
    for y in(.95,1.25,5.15):m.torus(1.03,.08,GOLD,40,8,t=(0,y,0))
    for s in(-1,1):m.box(.16,2.3,.75,_tag(lambda c:(np.tile((.02,.05,.06),(len(c['Q']),1))+np.array((.05,.8,.75))*((np.abs((c['Q'][:,1]/.26)%1-.5)<.3)&(c['Q'][:,1]<.5))[:,None],.9,.8),'decal'),.05,t=(s*1.02,2.8,0),imp=2);m.box(.12,2.6,1.0,GOLD,.04,t=(s*.97,2.8,0))
    bolts(m,12,.95,(0,6.0,0),s=.08,mt=CHR);gems(m,8,.80,(0,6.28,0),(BLU,WHT),s=.13);cable(m,[(0,.1,.9),(.3,-.0,1.7),(.9,.35,2.3),(1.2,1.4,2.2),(.6,5.2,1.5),(.3,7.5,1.2)],.09,cl=5)
def x_eye(m):
    c0=np.array([0,3.5,0]);B=rot(ax=90);z=lambda q:c0+np.array([0,0,q])
    m.torus(2.72,.13,BLK,60,10,M=B,t=z(.75));bolts(m,20,2.72,z(.62),B@rot(ax=180),s=.10,mt=GOLD);bolts(m,14,2.06,z(1.66),B,s=.10)
    for p,a in ring(24,2.5,0):m.box(.10,.26,.34,GOLD,.02,M=B@outward(a),t=B@np.array(p)*1.05+z(.95),imp=.6)
    for p,a in ring(4,1,0,.5):piston(m,B@np.array(p)*2.45+z(1.0),B@np.array(p)*1.45+z(2.9),.15)
    for y in np.linspace(1.95,2.35,3):m.torus(1.62,.06,CHR,40,6,M=B,t=z(y))
    for y in(2.75,2.95):m.torus(1.50,.07,GOLD,40,6,M=B,t=z(y))
    bolts(m,8,.8,z(3.7),B,s=.1,mt=GOLD)
    for i,(p,a) in enumerate(ring(9,1.15,0,.3)):q=B@np.array(p)+z(3.0);cable(m,[q,q+[.2*np.cos(a),-.2,.9],q+[.3*np.cos(a),-1.4,1.3+.2*np.sin(a*3)],[.9*np.cos(a*2),.8,1.9+.2*np.sin(a)]],.07,(BLUE,GOLD,BLK)[i%3],6,2)
    th=.60;Mf=rot(ax=-90);m.torus(2.5*np.sin(th)*1.01,.07,GOLD,48,8,M=Mf,t=c0+[0,0,-2.5*np.cos(th)*1.01])
    for p,a in ring(3,1,0,.08):d=Mf@np.array(p);u=np.array([.72,1.1,1.5,1.95]);m.tube(np.array([c0+2.56*(np.sin(t)*d+np.cos(t)*np.array([0,0,-1.])) for t in np.linspace(.62,1.85,18)]),np.tile([.05,.15],(18,1)),CHR,8);[m.sphere(.12,GOLD,8,t=c0+2.60*(np.sin(t)*d+np.cos(t)*np.array([0,0,-1.]))) for t in u]
    foot(m,2.1,.7,'OCULUS 40x','SN 0017')
def x_pace(m):
    K=np.diag([1.18,1.,1.])
    for p,a in ring(14,2.52,0,.5):m.cyl(.12,1.2,1.34,GOLD,6,t=(p[0]*1.18,0,p[2]))
    m.torus(2.2,.05,GOLD,60,8,M=K,t=(0,1.31,0));m.torus(2.86,.05,CHR,60,8,M=K,t=(0,.40,0));m.torus(2.80,.05,CHR,60,8,M=K,t=(0,.92,0))
    def pcb(c):
        q=c['Q'];x=np.minimum(np.abs((q[:,0]/.22)%1-.5),np.abs((q[:,2]/.22)%1-.5));n=hsh(np.floor(q[:,0]/.22),np.floor(q[:,2]/.22));col=np.where(((x<.08)&(n>.35))[:,None],(.80,.62,.22),(.02,.20,.16));return np.where((n>.93)[:,None],(.2,1.,.9),col),.8,.7
    m.lathe([[(.78,1.30),(.78,1.40),(.70,1.45)]],GOLD,32,t=(0,0,1.45));m.lathe([[(.72,1.37),(0,1.37)]],_tag(pcb,'decal'),32,t=(0,0,1.45),imp=2.2);m.box(.5,.12,.5,BLK,.02,t=(0,1.42,1.45));m.box(.24,.06,.24,glow(CYA),.01,t=(0,1.49,1.45))
    for s in(-1,1):
        for zz in(2.6,2.95,3.3):m.torus(.30,.06,GOLD,18,6,M=rot(ax=90),t=(s*1.1,1.02,zz))
        m.box(.26,.1,1.2,GOLD,.03,t=(s*1.1,1.2,3.0));m.cyl(.16,1.12,1.3,CHR,6,t=(s*1.75,0,3.0));gems(m,1,.0,(s*1.62,1.33,1.45),(RED if s<0 else BLU,),M=rot(az=90) ,s=.17)
    m.box(.5,.25,1.1,PLW,.05,t=(0,1.25,3.0));m.box(.3,.06,.7,glow(LIM),.01,t=(0,1.4,3.0))
    for X,Z,r in((-4.55,1.2,10),(-4.2,-1.6,-20),(4.6,1.2,-5),(4.35,-1.5,14)):m.cyl(.27,-.35,.35,CHR,16,M=rot(ay=r)@rot(ax=90),t=(X,.25,Z));m.torus(.28,.06,GOLD,18,6,M=rot(ay=r)@rot(ax=90),t=(X,.25,Z))
def x_spine(m):
    off=lambda y:np.array([0,y,.5*np.sin(y*.32)])
    for i in range(5):
        k=1.12-.07*i;o=off(.3+2.36*i)+[0,0,.9]
        for p,a in ring(6,1.5,0,.25):
            if np.sin(a)<-.5:continue
            m.cyl(.13*k,0,.12,CHR,6,M=outward(a),t=o+np.array([p[0]*1.22*k*.98,1.0,p[2]*k*.98]))
        m.box(2.3*k,.34,.22,(CHR,GOLD)[i%2],.06,t=o+[0,1.0,-2.75*k]);m.cyl(.2,-.1,.16,GOLD,6,M=Fz,t=o+[0,1.0,-2.85*k]);m.torus(1.66*k,.06,GOLD,44,6,M=np.diag([1.22,1,1]),t=o+[0,.28,0]);m.torus(1.66*k,.06,GOLD,44,6,M=np.diag([1.22,1,1]),t=o+[0,1.68,0])
        for s in(-1,1):m.sphere(.17*k,glow(CYA),10,t=o+[s*3.15*k,1.5,-2.2*k]);m.torus(.30*k,.06,GOLD,16,6,M=along((0,0,0),(s*1.4,.3,-.2)),t=o+[s*2.55*k,1.38,-2.05*k])
        if i<4:
            for s,co in((-1,flat((.86,.08,.10),.8,.6)),(1,BLUE)):cable(m,[o+[s*1.95*k,.9,-.4],o+[s*2.5*k,1.6,-.7],o+[s*2.45*k,2.6,-.6],off(.3+2.36*(i+1))+[s*1.9*(k-.07),.9,.5]],.10,co,6,1)
            [piston(m,o+[s*.72*k,1.45,1.55*k],off(.3+2.36*(i+1))+[s*.72*(k-.07),.5,.9+1.55*(k-.07)],.12) for s in(-1,1)]
    xf(m,np.eye(3),np.array([0,1.1,0]));i=len(m.parts);base(m,2.9,1.1);xf(m,np.eye(3),np.array([0,0,.2]),i);i=len(m.parts);foot(m,2.9,1.1,'VERTEX V5','TITANIUM');xf(m,np.eye(3),np.array([0,0,.2]),i)
def x_molar(m):
    for p,a in ring(8,1.36,0,.5):q=rot(ax=90)@np.array(p)+[0,4.75,-1.96];m.cut(.17,.17,(RED,BLU)[int(a*9)%2],n=6,M=rot(ax=-90),t=q);m.torus(.19,.045,GOLD,14,6,M=rot(ax=90),t=q)
    for x in(-1,1):
        for z in(-1,1):
            p=spline([(x*.95,4.3,z*.8),(x*1.15,3.1,z*.95),(x*1.05,1.9,z*.85),(x*.75,1.0,z*.6)],12);n=len(p);r=np.linspace(1.02,.30,n);a=np.linspace(0,5.5*np.pi,n)*x+z;q=p+np.stack([r*np.cos(a),0*a,r*np.sin(a)],1);m.tube(q,np.linspace(.11,.06,n),GOLD,8);[leaf(m,q[j],[np.cos(a[j]+1.2*x),.5,np.sin(a[j]+1.2*x)],[np.cos(a[j]),0,np.sin(a[j])],.55,.17) for j in range(3,n-4,5)]
            m.torus(.40,.09,GOLD,20,8,t=(x*.78,1.12,z*.62))
    t=np.linspace(0,2*np.pi,73)[:-1];yy=.16*np.sin(t*4)+.15;f=lambda t,y:np.array([np.sign(np.cos(t))*abs(np.cos(t))**.77*2.33,5.+y,np.sign(np.sin(t))*abs(np.sin(t))**.77*2.03]);m.tube(np.array([f(a,b) for a,b in zip(t,yy)]),.08,GOLD,8,True)
    for a in np.linspace(0,2*np.pi,15)[:-1]:
        if np.sin(a)<-.75:continue
        q=f(a,-.12+.16*np.sin(a*4)+.15-.1);n=norm(np.array([np.cos(a),0,np.sin(a)]));m.sphere(.13,GOLD,8,t=q);m.sphere(.09,GOLD,8,t=q+[0,-.2,0])
    for x,z in((-1,-.9),(1.05,-.8),(-1,.9),(1.05,.9)):V_=np.vstack([p['P'] for p in m.parts if len(p['P'])>150 and p['P'][:,1].min()>2.5]);yt=V_[np.hypot(V_[:,0]-x,V_[:,2]-z)<.3][:,1].max();m.cut(.26,.26,WHT,n=8,t=(x,yt+.03,z));m.torus(.28,.08,GOLD,18,6,t=(x,yt-.01,z))
    foot(m,2.6,1.1,'GRAND PRIX','DENTAL CONGRESS')
def x_rod(m):
    for y in(2.0,4.2,6.4,8.6,10.8,12.9):m.lathe([spline([(.46,y-.2),(.68,y),(.46,y+.2)],4)],CHR if int(y)%2 else GOLD,26);gems(m,5,.60,(0,y,0),(RED,BLU,WHT),s=.11,off=.05)
    for s in(-1,1):
        st=spline([(s*.9,1.2,-1.2),(s*1.9,2.0,-1.0),(s*2.3,3.4,-.5),(s*2.0,4.9,-.1)],12);m.tube(st,np.linspace(.10,.04,len(st)),GOLD,8)
        for j in range(2,len(st),3):
            d=norm(st[min(j+1,len(st)-1)]-st[j-1])
            for q in(-1,1):leaf(m,st[j],d*.7+np.array([q*.7*s,.1,-.25]),[0,.1,-1],.78,.20)
    for i,(p,a) in enumerate(ring(14,.58,14.0)):leaf(m,p,[np.cos(a)*.6,.8,np.sin(a)*.6],[np.cos(a),-.3,np.sin(a)],.7,.17)
    gems(m,16,2.6,(0,.35,0),(RED,BLU,GRN,WHT),s=.14);bolts(m,20,2.25,(0,.72,0),s=.07,mt=CHR,hx=False);m.torus(2.6,.07,GOLD,56,8,t=(0,.08,0));plate(m,(0,.98,-1.98),1.9,.42,'PRIMUM NON NOCERE',M=rot(ax=10));m.torus(1.96,.07,GOLD,48,8,t=(0,1.2,0));[leaf(m,(1.9*np.cos(a),1.22,1.9*np.sin(a)),[-np.cos(a),.12,-np.sin(a)],[0,1,0],1.0,.28) for _,a in ring(12,1,0)]
def x_bot(m):
    c0=np.array([0,3.3,0]);f=c0+[0,.12,-2.1]
    for s in(-1,1):
        for z,r in((-.7,20),(.9,-14)):m.hull([c0+np.array([s*x,y,z+d]) for x,y in((1.15,1.28),(1.95,.78),(1.05,1.10),(1.85,.60)) for d in(-.65,.65)],_tag(lambda c,s=s:BLUE(c),'enamel'));[m.cyl(.09,0,.1,GOLD,6,M=rot(az=-s*28),t=c0+[s*1.55,1.06,z+d]) for d in(-.42,.42)]
        m.cyl(.34,0,.4,BLK,20,M=Fz,t=f+[s*1.05,.45,.25]);m.lathe([[(.27,.4),(0,.46)]],glow(CYA),20,M=Fz,t=f+[s*1.05,.45,.25]);m.torus(.34,.06,GOLD,20,6,M=Fz,t=f+[s*1.05,.45,-.12])
        q=c0+[s*1.1,-.75,-1.9];e=q+[s*.5,-.5,-1.2];w=e+[-s*.45,-.6,-.9];m.sphere(.27,BLK,12,t=q);m.tube(np.array([q,e]),.15,CHR,10);m.sphere(.22,GOLD,12,t=e);m.tube(np.array([e,w]),.12,PLW,10);m.sphere(.16,glow(AMB),10,t=w);m.hull([w+np.array(p) for p in((-.1,0,0),(.1,0,0),(0,.05,0),(0,-.9,-.35),(0,-.25,-.35),(0,0,-.1))],CHR)
        for i,z in enumerate((-1.45,0,1.45)):
            a=c0+[s*1.9*(1 if i==1 else .8),-.1,z];k=np.array([s*(4.1 if i==1 else 3.7),4.6,z*2.0]);t=np.array([s*(5.6 if i==1 else 5.0),0,z*2.9]);w=k*.35+t*.65;u=np.array([0,-.42,0]);piston(m,a+[s*.3,-.35,0],a*.3+k*.7+u,.13);cable(m,[a+[0,.35,0],a*.6+k*.4+[0,.75,0],a*.2+k*.8+[0,.55,0],k+[s*.1,.38,0]],.06,(BLUE,GOLD,BLK)[i],5,2);m.torus(.43,.08,BLK,20,8,M=rot(ax=90,ay=30*s),t=k);M=along(k,w);m.lathe([[(.30,.5),(.38,.7),(.34,1.5),(.25,1.75)]],PLW,16,M=M,t=k);m.torus(.37,.05,GOLD,16,6,M=M,t=k+M@np.array([0,.72,0]));M2=along(a,k);[m.torus(.30,.055,GOLD,16,6,M=M2,t=a+(k-a)*z2) for z2 in(.3,.5)]
    bolts(m,8,.72,c0+[0,1.5,0],s=.08);bolts(m,12,.95,f+[0,0,-.52],Fz,s=.07,mt=CHR)
    m.cyl(.8,-.25,.25,BLK,28,M=rot(ax=90),t=c0+[0,0,2.45]);[m.box(.08,.9,.3,GOLD,.02,t=c0+[x,0,2.75]) for x in(-.45,-.15,.15,.45)]
def x_kidney(m):
    c0=np.array([0,5.,0]);M=rot(az=-10)
    def sp(v):
        v=norm(np.atleast_2d(np.array(v,float)));P=v*np.array([1.75,2.75,1.35]);P[:,0]+=.34*v[:,1]**2*1.9-.5;P[:,0]-=np.exp(-((v-np.array([1,0,0]))**2).sum(1)/.28);return P@M.T+c0
    for co,z0,f in((flat((.95,.10,.12),.9,.8),-1.,1),(flat((.12,.35,.95),.9,.8),-.8,-1)):
        for k in range(4):
            t=np.linspace(0,1,26);a=f*(.35+.55*k)*t+.12*np.sin(t*7+k);v=np.stack([.9-1.7*t,np.sin(a)*1.1*t**.7+.06*f,z0*(.35+.75*np.sin(t*2.4))],1);q=sp(v);m.tube(q,np.linspace(.17,.04,26),co,8);j=14;b=v[j]+np.outer(np.linspace(0,1,12),[-.5,-f*.55,0])+0;m.tube(sp(b),np.linspace(.09,.03,12),co,6)
    R=3.9;cc=np.array([-.1,5.,.1])
    for an in np.linspace(-.22*np.pi,1.22*np.pi,23):
        o=np.array([np.cos(an),np.sin(an),0]);m.cyl(.09,0,.12,GOLD,6,M=Fz,t=cc+o*R+[0,0,-.33])
    a=np.linspace(-.26*np.pi,1.26*np.pi,70)
    for dz in(-.3,.3):m.tube(np.stack([cc[0]+4.02*np.cos(a),5+4.02*np.sin(a),0*a+.1+dz],1),.07,GOLD,8)
    for an in(.30*np.pi,.97*np.pi):o=np.array([np.cos(an),np.sin(an),0]);piston(m,cc+o*3.7,cc+o*2.75,.14)
    gauge(m,(-2.9,2.0,-.75),.55);gauge(m,(2.9,2.0,-.75),.55,None,2.)
    for s in(-1,1):m.box(1.4,1.0,1.0,BLK,.12,t=(s*1.9,1.5,-.1));bolts(m,4,.5,(s*1.9,2.42,.1),s=.08,mt=GOLD,off=.5);cable(m,[(s*2.3,1.4,.6),(s*3.6,2.0,1.1),(s*4.4,4.0,.7),(s*3.7,6.4 if s<0 else 3.2,.4)],.10,(BLUE,BLK)[s>0],8,3)
    m.cyl(.9,1.1,1.7,CHR,32,t=(0,0,.1));m.lathe([[(.75,1.7),(0,1.75)]],glow(CYA),32,t=(0,0,.1));bolts(m,8,.82,(0,1.7,.1),s=.07,mt=GOLD)
    for x,y,z in((3.7,6.3,-.45),(4.1,4.9,.1)):m.torus(.5,.09,GOLD,22,8,M=along((0,0,0),(1,.5,0)),t=(x-.1,y,z))
    foot(m,2.9,1.1,'RENAL-X','BIOPRINT 04')
def x_cryo(m):
    for y in(2.9,6.6):m.torus(3.95,.09,CHR,72,8,t=(0,y,0))
    bolts(m,28,3.2,(0,9.12,0),s=.12,mt=GOLD);bolts(m,12,1.85,(0,11.6,0),s=.10,mt=GOLD);bolts(m,14,1.95,(0,9.84,0),s=.11)
    for p,a in ring(18,4.0,7.42):m.cyl(.12,0,.14,CHR,6,M=outward(a),t=p)
    A=lambda an,r,y:np.array([r*np.sin(np.radians(an)),y,-r*np.cos(np.radians(an))])
    for i,an in enumerate((-58,-74)):m.tube(spline([A(an,2.3,9.6),A(an,3.5,9.9),A(an,4.45,9.0),A(an,4.5,7.2),A(an,4.5,4.0),A(an,4.3,2.6),A(an,3.8,2.3)],9),.20,(GOLD,BLUE)[i],12);[m.torus(.25,.08,CHR,18,8,t=A(an,4.5,y)) for y in(4.2,5.6,7.0)]
    m.torus(.55,.11,flat((.88,.08,.08),.8,.6),26,8,M=rot(ay=66)@rot(ax=90),t=A(-66,5.05,5.6));m.tube(np.array([A(-66,4.3,5.6),A(-66,5.1,5.6)]),.13,CHR,10);m.tube(np.array([A(-58,4.5,5.6),A(-74,4.5,5.6)]),.22,CHR,12)
    K=rot(ay=-24);gauge(m,K@np.array([0,7.95,-3.75]),.72,rot(ay=-24)@rot(ax=-62));K=rot(ay=10);gauge(m,K@np.array([0,7.95,-3.75]),.72,K@rot(ax=-62),2.1)
    for s in(-1,1):m.tube(spline([(s*1.2,11.1,-1.6),(s*1.8,10.9,-2.2),(s*2.1,9.9,-2.5),(s*2.2,9.3,-2.5)],6),.11,BLK,8)
    L=art(600,190,lambda im,d,F:(d.rectangle([0,0,600,190],fill=(240,186,20)),[d.polygon([(i*50-30,0),(i*50,0),(i*50-30,34),(i*50-60,34)],fill=(20,20,22)) for i in range(14)],d.text((300,90),'LIQUID NITROGEN',font=F(56),fill=(20,20,22),anchor='mm'),d.text((300,150),'-196°C  CRYO HAZARD',font=F(36),fill=(20,20,22),anchor='mm')));Kn=rot(ay=7);t=np.linspace(-.42,.42,16);P=np.array([[[3.97*np.sin(x-.12),y,-3.97*np.cos(x-.12)] for x in t] for y in(3.0,2.05)]);m.grid(P,_tag(lambda c:(put(np.tile((.9,.7,.1),(len(c['u']),1)),L,np.clip(c['u'],0,.999),np.clip(c['v'],0,.999)),.5,.3),'decal'),N=norm(P*[1,0,1]),imp=2.4)
    for p,a in ring(4,1,0,.5):o=np.array([np.cos(a),0,np.sin(a)]);m.box(.6,6.0,.35,BLK,.1,M=rot(ay=90-np.degrees(a)),t=o*4.15+[0,4.6,0]);[m.cyl(.14,0,.12,GOLD,6,M=outward(a),t=o*4.3+[0,y,0]) for y in(2.0,4.6,7.1)]
    gems(m,0,1,(0,0,0),(RED,))
def x_defib(m):
    for s in(-1,1):
        for sy,y in((1,5.9),(-1,1.3)):m.box(1.3,1.5,1.3,BLK,.3,t=(s*5.5,y,-2.2));[m.cyl(.13,0,.14,GOLD,6,M=Fz,t=(s*5.5+dx,y+dy,-2.83)) for dx,dy in((-.3,.35),(.3,-.35))]
        m.box(.15,3.0,3.2,GOLD,.05,t=(s*5.82,3.6,.2));[m.box(.14,.22,2.6,BLK,.04,t=(s*5.92,2.5+i*.44,.2)) for i in range(6)]
    for i in range(6):m.box(.7,.38,.2,(PLW,PLW,BLUE,PLW,PLW,flat((.9,.1,.1)))[i],.07,t=(-4.5+i*.95,1.3,-2.72));m.box(.4,.05,.05,glow((CYA,LIM,AMB)[i%3]),.01,t=(-4.5+i*.95,1.62,-2.70))
    m.torus(.0+1.45,.07,CHR,44,8,M=Fz,t=(3.7,4.2,-2.5));bolts(m,10,1.45,(3.7,4.2,-2.5),Fz,s=.08,mt=GOLD)
    for s in(-1,1):m.box(6.9,.14,.2,GOLD,.04,t=(-1.8,3.55+s*2.02,-2.66));m.box(.14,4.1,.2,GOLD,.04,t=(-1.8+s*3.4,3.55,-2.66))
    for x in(2.6,3.2,3.8,4.4):m.cyl(.2,0,.25,GOLD,16,M=Fz,t=(x,1.3,-2.6));m.cyl(.11,.2,.27,BLK,12,M=Fz,t=(x,1.3,-2.6))
    m.tube(spline([(-.9,6.4,1.7),(-.85,8.3,1.9),(-.5,8.7,1.9),(.5,8.7,1.9),(.85,8.3,1.9),(.9,6.4,1.7)],7),.2,CHR,10);plate(m,(0,6.1,-2.69),2.0,.5,'PULSE-X','GOLD ED.')
    for s in(-1,1):
        o=np.array([s*2.9,6.75,.1]);M=rot(ay=s*6);P=lambda *p:M@np.array(p,float)+o
        [m.cyl(.12,.9,1.05,GOLD,6,t=P(x,0,z)) for x in(-1.1,1.1) for z in(-1.3,1.3)];[m.box(.12,.1,1.9,GOLD,.03,M=M,t=P(x,1.0,0)) for x in(-.75,.75)];[m.torus(.44,.06,GOLD,20,6,M=M@rot(ax=90),t=P(0,1.75,z)) for z in(-1.3,-.3,.3,1.3)];m.box(.7,.3,.5,PLW,.06,M=M,t=P(0,1.15,0));m.box(.45,.06,.3,glow(CYA),.01,M=M,t=P(0,1.32,0))
def x_brain(m):
    c0=np.array([0,7.1,0]);E=lambda an,ph,k=1.:c0+np.array([2.95*np.cos(an)*np.cos(ph),2.38*np.sin(ph),3.45*np.sin(an)*np.cos(ph)])*k
    for i,(an,ph) in enumerate(((-2.1,.75),(-1.05,.72),(-2.75,.55),(-.40,.55),(.5,.75),(2.6,.75),(-1.75,.38),(-1.30,.36))):
        q=E(an,ph,1.02);M=along(c0,q+[0,.8,0]);m.box(.85,.16,.65,_tag(lambda c:BLK(c),'carbon'),.03,M=M,t=q);m.box(.42,.1,.32,glow((CYA,AMB,VIO)[i%3]),.02,M=M,t=q+M@np.array([0,.11,0]));[m.box(.07,.06,.22,GOLD,.01,M=M,t=q+M@np.array([x,-.05,z])) for x in(-.3,-.1,.1,.3) for z in(-.4,.4)]
        an2=an;e=np.array([3.55*np.cos(an2),6.75,4.05*np.sin(an2)]);cable(m,[q+M@np.array([.35,.1,0]),q*.5+e*.5+np.array([np.cos(an),0,np.sin(an)])*.7,e],.07,(GOLD,BLUE,BLK)[i%3],8,2)
    for z in np.linspace(-2.7,2.7,8):m.sphere(.13,GOLD,10,t=c0+[0,2.28*np.sqrt(max(0,1-(z/3.6)**2))+.02,z])
    m.tube(np.array([c0+[0,2.26*np.sqrt(max(0,1-(z/3.6)**2)),z] for z in np.linspace(-3.1,3.1,30)]),.06,GOLD,8)
    for p,a in ring(40,1,0):m.box(.07,.42,.12,BLK,.02,M=rot(ay=90-np.degrees(a)),t=(3.78*np.cos(a),6.5,4.28*np.sin(a)),imp=.6)
    for i,(p,a) in enumerate(ring(12,1,0,.3)):cable(m,[(.45*np.cos(a),3.6+.12*(i%3),.6+.4*np.sin(a)),(1.3*np.cos(a),2.9,1.2*np.sin(a)+.2),(1.8*np.cos(a),1.9,1.8*np.sin(a)),(1.9*np.cos(a),1.35,1.9*np.sin(a))],.08,(GOLD,BLUE,flat((.88,.08,.1)))[i%3],7,1);m.cyl(.17,1.3,1.6,CHR,10,t=(1.9*np.cos(a),0,1.9*np.sin(a)))
    S=art(520,190,lambda im,d,F:(d.rectangle([0,0,520,190],fill=(6,14,20)),d.line([(x,95+40*np.sin(x*.09)*np.sin(x*.021)+18*np.sin(x*.31)) for x in range(20,330,3)],fill=(80,235,255),width=5),d.text((430,62),'9.0 s',font=F(54,True),fill=(255,190,70),anchor='mm'),d.text((430,132),'OFFLINE',font=F(34),fill=(255,80,80),anchor='mm')));m.box(2.9,1.05,.3,dec(BLK,S,2,-.15,2.65,.85,1),.06,M=rot(ax=18),t=(0,1.95,-2.55),imp=2.2)
    foot(m,3.3,1.4,'CORTEX-9','SYNTHETIC')
def x_arm(m):
    A=np.array([0,4.5,.6]);B_=np.array([0,10.6,3.3]);C_=np.array([0,12.0,-3.2]);D_=np.array([0,8.9,-5.0]);X=rot(az=90)
    for p,r,w in((A,1.55,1.35),(B_,1.3,1.15),(C_,1.,.9)):
        for s in(-1,1):bolts(m,8,r*.86,np.array(p)+[s*w,0,0],rot(az=-90*s),s=.10,mt=GOLD);m.cyl(r*.22,0,.16,CHR,6,M=rot(az=-90*s),t=np.array(p)+[s*(w+.1),0,0])
        m.torus(r*1.01,.07,GOLD,44,8,M=X,t=p)
    for s in(-1,1):piston(m,A+[s*1.05,1.2,1.5],A*.25+B_*.75+[s*.9,-.1,.75],.22);piston(m,B_+[s*.8,.95,-1.1],B_*.3+C_*.7+[s*.62,.85,0],.17)
    cable(m,[A+[-1.5,.3,.9],A+[-2.0,2.6,2.6],B_+[-1.8,-1.0,1.4],B_+[-1.5,1.0,.3],(B_+C_)/2+[-1.25,1.0,0],C_+[-1.0,.7,.3]],.14,BLUE,12,6);cable(m,[A+[-1.5,-.1,1.1],A+[-2.3,2.3,3.0],B_+[-2.1,-1.1,1.7],B_+[-1.6,1.3,.5],(B_+C_)/2+[-1.1,1.3,0],C_+[-.8,1.0,.2]],.10,flat((.88,.08,.1)),12,6)
    q=D_+[1.0,-.1,-.6];m.cyl(.48,0,1.3,BLK,24,M=Fz,t=q);m.lathe([[(.38,1.3),(0,1.36)]],glow(CYA),24,M=Fz,t=q,imp=1.5);m.torus(.48,.08,GOLD,24,8,M=Fz,t=q+[0,0,-1.25]);[m.sphere(.09,glow((.95,.95,.85)),8,t=q+np.array([.40*np.cos(a),.40*np.sin(a),-1.28])) for a in np.arange(6)*np.pi/3];m.tube(np.array([D_+[.4,0,0],q]),.2,CHR,10)
    for i,an in enumerate((-50,-25,25,50)):M=rot(ay=an);m.cyl(.3,0,.16,(flat((.9,.1,.1)),glow(LIM),glow(AMB),BLUE)[i],18,M=M@Fz,t=M@np.array([0,1.62,-2.68]));m.torus(.33,.06,GOLD,20,6,M=M@Fz,t=M@np.array([0,1.62,-2.7]))
    bolts(m,20,2.35,(0,2.2,0),s=.10,mt=GOLD);bolts(m,24,2.86,(0,.92,0),s=.07,mt=CHR,hx=False);m.torus(1.75,.1,GOLD,44,8,t=(0,2.5,0));m.torus(1.75,.1,GOLD,44,8,t=(0,2.95,0));gauge(m,(1.1,3.7,-1.05-.0),.42,Fz);gauge(m,(-.0,3.7,-.9),.42,Fz,2.2)
    m.hull([(x,y,z) for x in(-.95,.95) for y,z in((6.2,-.25),(8.9,.95),(6.3,-.02),(8.9,1.2))],BLUE);plate(m,(0,7.55,.24),1.5,.5,'MEDEX-1',M=rot(ax=-24.)@rot())
def x_pan(m):
    c0=np.array([0,5.3,0]);r=2.56
    S=lambda a,ph,k=1.:c0+r*k*np.array([np.cos(a)*np.cos(ph),np.sin(ph),np.sin(a)*np.cos(ph)])
    for i in range(3):
        a0=(i+.58+.5)*2*np.pi/3
        for s in(-1,1):
            t=np.linspace(0,1,40);ph=-.95+1.95*t;a=a0+s*(.10+.34*np.sin(t*np.pi*2)*(1-.35*t));q=np.array([S(x,y) for x,y in zip(a,ph)]);m.tube(q,.065,GOLD,8);[leaf(m,q[j],q[j+1]-q[j-1]+np.cross(q[j]-c0,[0,1,0])*s*.14,q[j]-c0,.55,.15) for j in range(4,37,5)]
        m.cut(.24,.26,(RED,PUR,GRN)[i],n=6,M=along(c0,S(a0,.62)),t=S(a0,.62,1.02));m.torus(.27,.06,GOLD,18,6,M=along(c0,S(a0,.62)),t=S(a0,.62,1.01));m.cut(.2,.22,WHT,n=6,M=along(c0,S(a0,-.55)),t=S(a0,-.55,1.02));m.torus(.23,.05,GOLD,18,6,M=along(c0,S(a0,-.55)),t=S(a0,-.55,1.01))
    for p,a in ring(36,2.56,-.3):m.sphere(.10,GOLD,8,t=c0+np.array(p)*[1.03,1,1.03])
    m.torus(2.5,.05,CHR,56,6,t=c0+[0,-.12,0]);m.torus(2.5,.05,CHR,56,6,t=c0+[0,-.48,0])
    for y in(2.95,3.5,4.0):m.torus(.80 if y<3.2 else .76,.06,GOLD,30,8,t=c0+[0,y,0])
    for p,a in ring(10,.86,4.1):leaf(m,c0+p,[np.cos(a)*.7,-.9,np.sin(a)*.7],[np.cos(a),.6,np.sin(a)],.75,.18)
    gems(m,8,1.04,c0+[0,4.58,0],(RED,BLU,GRN,WHT),s=.13);crown(m,.95,4.85,8,.7,c0);crown(m,2.0,1.2,18,.62)
    s=spline([(1.1*np.cos(a),1.25+.16*a,1.1*np.sin(a)) for a in np.linspace(0,3.2*np.pi,20)],5);m.tube(s,np.interp(np.linspace(0,1,len(s)),[0,.3,.85,1],[.05,.17,.15,.19]),_tag(lambda c:(lerp((.02,.28,.12),(.10,.78,.36),(np.abs((c['v']*60)%1-.5)*2)*np.abs((c['u']*8)%1-.5)*2),.9,.85),'decal'),12)
    foot(m,2.9,1.2,'PANACEA','SANAT OMNIA')
EX=dict(golden_capsule=x_capsule,crystal_syringe=x_syringe,silver_otoscope=x_otoscope,bionic_eye=x_eye,pacemaker=x_pace,spine_implant=x_spine,diamond_molar=x_molar,asclepius_rod=x_rod,nano_surgeon=x_bot,bioprinted_kidney=x_kidney,cryo_cell_tank=x_cryo,pulse_defibrillator=x_defib,neural_brain=x_brain,surgical_arm=x_arm,panacea=x_pan)
def _up(it):
    f0=it['f'];x=EX[it['key']]
    def f(m):f0(m);x(m);rich(m)
    it['f']=f
for _i in I[55:]:_up(_i)

# ================= Mythical: one of a kind =================
@item('lost_ai_drive','Lost AI Thumb Drive','Lost AI',"An ordinary thumb drive with a strip of tape on it. TerraGroup lost an AI the same week Tushonka was sealed off, and a courier was shot trying to carry this out of the city. It has been changing pockets ever since. Who knows who owns it now.",25000000,1,1,.02,-26,46)
def _(m):
    D=rot(ay=20);o=np.array([0,.56,0]);P=lambda x,y,z:D@np.array((x,y,z),float)+o;K=dict(M=D)
    SH=metal((.115,.12,.125),.75,1.,.42,.35,.07);PL=flat((.05,.052,.056),.35,.25);ST=metal((.50,.51,.52),.7,1.1,.55,.6,.08)
    def sec(x,h,w,r=.3):a=np.linspace(0,np.pi/2,5);return [(x,sy*(h-r+r*np.sin(t)),sz*(w-r+r*np.cos(t))) for sy in(-1,1) for sz in(-1,1) for t in a]
    m.hull(sec(-2.55,.34,.90,.2)+sec(-2.35,.44,1.04)+sec(1.95,.44,1.04)+sec(2.1,.38,.98,.24),SH,t=o,imp=1.5,**K)
    for i in range(6):m.box(.10,.05,1.5,PL,.02,t=P(-2.02+i*.19,.435,0),**K)                # thumb grip
    m.hull(sec(2.05,.34,.90,.2)+sec(2.3,.32,.86,.2),PL,t=o,**K)
    for s in(-1,1):m.box(1.35,.045,1.20,ST,.012,t=P(2.93,s*.205,0),imp=1.3,**K);m.box(1.35,.455,.045,ST,.012,t=P(2.93,0,s*.578),**K);m.box(.24,.02,.22,flat((.02,.02,.022)),.004,t=P(3.10,.222,s*.27),**K)
    m.box(1.26,.14,1.04,PL,.015,t=P(2.90,.09,0),**K)
    for i in range(4):m.box(1.0,.02,.13,BRASS,.004,t=P(2.96,.012,-.36+i*.24),**K)
    # tape with the last guess at what is on it
    def T(im,d,F):
        g=np.random.default_rng(4);e=lambda x,s:[(x+s*int(g.integers(0,13)),y) for y in range(0,301,15)];d.polygon(e(8,1)+e(611,-1)[::-1],fill=(196,182,138))
        for y in range(0,300,7):d.line([20,y,600,y],fill=(186,171,128))
        t=Image.new('L',(620,300));q=ImageDraw.Draw(t);q.text((306,98),'LOST AI',font=F(112),fill=235,anchor='mm');q.text((306,214),'whose?',font=F(84,False,False),fill=215,anchor='mm');t=t.rotate(3.5,resample=Image.BICUBIC);im.paste((28,30,44,255),(0,0),t)
    m.box(2.35,.03,1.42,_dec0(card((.56,.50,.36),(.68,.61,.45)),art(620,300,T),1,.015,2.34,1.40,2,1),.006,M=D@rot(ay=-2.5),t=P(.55,.452,.0),imp=2.8)
    m.cyl(.055,-.01,.03,_glow0((.95,.16,.08)),12,t=P(-.80,.44,.72),imp=1.5,**K);m.torus(.085,.02,PL,16,6,t=P(-.80,.445,.72),**K)
    # short cord through the end loop
    m.tube(np.array([P(-2.45,0,-.42),P(-2.78,0,-.34),P(-2.90,0,0),P(-2.78,0,.34),P(-2.45,0,.42)]),.11,ST,10)
    CO=lambda c:(np.array((.17,.18,.13))*(.7+.6*np.abs(np.sin(c['v']*150+c['u']*6.28)))[:,None],.12,.08)
    q=spline([P(-2.70,-.02,.05),P(-3.05,.10,-.05),P(-3.55,-.25,-.55),P(-3.45,-.44,-1.35),P(-2.6,-.45,-1.75),P(-1.9,-.45,-1.55)],10);r_=spline([P(-2.80,-.10,.0),P(-3.15,-.10,-.35),P(-3.25,-.42,-1.05),P(-2.6,-.45,-1.45),P(-1.9,-.45,-1.50)],10)
    m.tube(q,.075,CO,8);m.tube(r_,.075,CO,8);m.sphere(.17,CO,12,t=P(-1.84,-.40,-1.52));m.tube(np.array([P(-1.8,-.43,-1.5),P(-1.35,-.47,-1.42)]),np.array([[.07,.07],[.12,.05]]),CO,8)
    worn(m,amt=.45)
I[-1]['rarity']='Mythical';I[-1]['extra']=dict(sandbox=.42,sandbox_high=.35,tarkovstreets=.127);TECH=set(TECH)|{'lost_ai_drive'}
assert len(I)==71
