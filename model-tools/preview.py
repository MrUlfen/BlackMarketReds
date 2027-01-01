import sys,time,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);from kit import *;import items,pickle,os
from multiprocessing import Pool
def one(i):
    it=items.I[i];t=time.time()
    try:
        m=Model();it['f'](m);R=view(*it['view']);b=bake(m,np.array([0,0,-1.])@R,int(os.environ.get('S',2048)));P=b['P'];off=-(P.min(0)+P.max(0))/2;off[1]=-P[:,1].min();b['P']=P+off;b['R']=R;pickle.dump(b,open(os.path.join(HERE,it['key']+'.pkl'),'wb'));im=render(b,R,1080).reshape(360,3,360,3,3).mean((1,3))
        return i,im,f"{it['key']} v{len(P)} t{len(b['tri'])} size {np.ptp(P,axis=0).round(1)} {time.time()-t:.0f}s"
    except Exception as e: import traceback;return i,None,it['key']+traceback.format_exc()[-900:]
if __name__=='__main__':
    sel=[int(x) for x in sys.argv[1:]] or range(len(items.I));W=360;out=np.zeros((W*((len(sel)+4)//5),W*5,3))
    with Pool(4) as p:
        for k,(i,im,s) in enumerate(p.imap(one,sel)):
            print(s,flush=True)
            if im is not None:out[k//5*W:k//5*W+W,k%5*W:k%5*W+W]=im
    Image.fromarray((out*255).astype('u1')).save(os.path.join(HERE,'sheet.png'))
