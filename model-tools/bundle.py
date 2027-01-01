import sys,struct,hashlib,pickle,json,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import u6,UnityPy,numpy as np,etcpak
from UnityPy.helpers.TypeTreeHelper import write_typetree
from UnityPy.streams import EndianBinaryWriter,EndianBinaryReader
from scipy.spatial.transform import Rotation
from scipy.spatial import ConvexHull
import trimesh,items
SRC=sys.argv[1] if len(sys.argv)>1 else sys.exit('Usage: python bundle.py <path to item_barter_valuable_egg.bundle>')
OLD='item_barter_valuable_egg';OUT=os.path.join(HERE,'bundles')+'/';BASE='assets/content/items/barter/blackmarketreds/'
vec=lambda v:dict(x=float(v[0]),y=float(v[1]),z=float(v[2]))
def dxt5(img):
    im=np.clip(img,0,1).astype(float);data=b'';n=0
    while True:
        s=im.shape[0];q=im if s>=4 else np.tile(im,(4//s,4//s,1));data+=etcpak.compress_bc3((q*255).round().astype('u1').tobytes(),*q.shape[1::-1]);n+=1
        if s==1:return data,img.shape[0],n
        im=im.reshape(s//2,2,s//2,2,4).mean((1,3))
def vb(P,N,uv,smooth=False):
    if smooth:
        from kit import frame
        return np.hstack([P,N,frame(N)[0],-np.ones((len(P),1)),uv]).astype('<f4')
    r=np.where(np.abs(N[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]);T=np.cross(r,N);T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9);return np.hstack([P,N,T,-np.ones((len(P),1)),uv]).astype('<f4')
def build(it):
    key=it['key'];NEW='item_red_'+key;KEY=BASE+NEW+'.bundle';CAB='CAB-'+hashlib.md5(KEY.encode()).hexdigest();b=pickle.load(open(os.path.join(HERE,key+'.pkl'),'rb'))
    P=b['P']/100;nt=b.get('NT');hv=lambda x:x.reshape(len(x)//2,2,len(x)//2,2,-1).mean((1,3))
    if nt is not None and len(nt)>1024:nt=hv(nt);b['G']=hv(b['G'])[...,0]
    if nt is None and len(b['D'])>1024:b['G']=hv(b['G'])[...,0]
    V=vb(P,b['N'],b['uv'],nt is not None);I=b['tri'].astype('<u2').ravel();assert len(P)<65000 and np.isfinite(V).all()
    d=np.array(trimesh.creation.icosphere(1,1.).vertices);hp=np.unique(P[(P@d.T).argmax(0)],axis=0);h=ConvexHull(hp);hp=hp[h.vertices];h=ConvexHull(hp);c=hp.mean(0);tr=h.simplices.copy();n=np.cross(hp[tr[:,1]]-hp[tr[:,0]],hp[tr[:,2]]-hp[tr[:,0]]);f=(n*(hp[tr].mean(1)-c)).sum(1)<0;tr[f]=tr[f][:,::-1];hn=(hp-c)/np.linalg.norm(hp-c,axis=1,keepdims=True)
    HV=vb(hp,hn,np.full((len(hp),2),.5));HI=tr.astype('<u2').ravel();assert len(tr)<250
    q=Rotation.from_matrix(b['R']).as_quat();cen=(P.min(0)+P.max(0))/2;big=float(np.ptp(P,axis=0).max())
    TEX={'_D':dxt5(b['D']),'_G':dxt5(np.dstack([b['G']]*3+[np.ones_like(b['G'])]).reshape(len(b['G'])//2,2,len(b['G'])//2,2,4).mean((1,3))),'_N':dxt5(np.broadcast_to(np.array([1,.5,.5,.5]),(16,16,4)) if nt is None else np.stack([1+0*nt[...,0],.5+.5*nt[...,1],.5+0*nt[...,0],.5+.5*nt[...,0]],-1))}
    e=UnityPy.load(SRC);bf=e.file;name,sf=[(k,v) for k,v in bf.files.items() if type(v).__name__=='SerializedFile'][0];raw=bytes(sf.reader.bytes);O=list(sf.objects.values());T={o.path_id:o.read_typetree() for o in O}
    mid={t['m_Name'][len(OLD)+1:]:p for p,t in T.items() if 'm_SubMeshes' in t};lay=T[mid['LOD1']]['m_VertexData'];go={p:t['m_Name'] for p,t in T.items() if 'm_Component' in t}
    def ren(o):
        if isinstance(o,str):return o.replace(f'assets/content/items/barter/{OLD}/{OLD}.bundle',KEY).replace(f'Assets/Content/Items/barter/{OLD}/{OLD}.prefab',f'Assets/Content/Items/barter/blackmarketreds/{NEW}.prefab').replace(OLD,NEW)
        if isinstance(o,dict):return {k:ren(v) for k,v in o.items()}
        if isinstance(o,(list,tuple)) and o and not isinstance(o[0],int):return type(o)(ren(x) for x in o)
        return o
    def edit(p,k,t):
        if k=='Texture2D':
            data,sz,mips=TEX[t['m_Name'][-2:]];t.update(m_Width=sz,m_Height=sz,m_CompleteImageSize=len(data),m_TextureFormat=12,m_MipCount=mips,m_StreamingMipmaps=False,m_StreamData=dict(offset=0,size=0,path=''));t['image data']=data
        if k=='Mesh':
            v,i=(V,I) if p==mid['LOD0'] else (HV,HI);lo,hi=v[:,:3].min(0),v[:,:3].max(0);bx=dict(m_Center=vec((lo+hi)/2),m_Extent=vec((hi-lo)/2));vd=dict(lay);vd.update(m_VertexCount=len(v),m_DataSize=v.tobytes());keep=p!=mid['LOD0']
            t.update(m_VertexData=vd,m_LocalAABB=bx,m_KeepVertices=keep,m_KeepIndices=keep,m_MeshUsageFlags=8 if keep else 0,m_IndexFormat=0,m_StreamData=dict(offset=0,size=0,path=''));t['m_SubMeshes'][0].update(indexCount=len(i),vertexCount=len(v),localAABB=bx);t['m_IndexBuffer']=list(i.tobytes())
        if k=='MeshFilter':t['m_Mesh']['m_PathID']=mid['LOD0']
        if k=='MeshCollider':t['m_Mesh']['m_PathID']=mid['COLLIDER']
        if k=='LODGroup':t['m_LocalReferencePoint']=vec(cen);t['m_Size']=max(1.,big/.055)
        if k=='MonoBehaviour':t['pivotPosition']=vec(cen);t['Icon']['rotation']=dict(zip('xyzw',map(float,q)))
        if k=='Material':
            cs={'_Color':(1,1,1,1),'_SpecColor':(.62,.62,.62,1),'_ReflectColor':(.28,.28,.28,.5),'_DefVals':(1,.6,0,0)};t['m_SavedProperties']['m_Colors']=[(a,dict(zip('rgba',map(float,cs[a]))) if a in cs else v) for a,v in t['m_SavedProperties']['m_Colors']]
        return t
    def ser(o,t):w=EndianBinaryWriter(endian='<');write_typetree(t,o.serialized_type.node,w,o.assets_file);return bytes(w.bytes)
    base=sf.header.data_offset;head=bytearray(raw[:base]);body=bytearray()
    for o in O:
        old=bytes(o.get_raw_data());t=T[o.path_id];assert ser(o,t)==old;new=ser(o,ren(edit(o.path_id,o.type.name,t)));body+=b'\0'*(-len(body)%16);pat=struct.pack('<qqI',o.path_id,o.byte_start-base,len(old));i=head.find(pat);assert i>0 and head.find(pat,i+1)<0;head[i:i+20]=struct.pack('<qqI',o.path_id,len(body),len(new));body+=new
    head[24:32]=struct.pack('>q',base+len(body));fl=bf.files[name].flags;bf.files.clear();r=EndianBinaryReader(bytes(head+body));r.flags=fl;bf.files[CAB]=r;os.makedirs(OUT+BASE,exist_ok=True);open(OUT+KEY,'wb').write(bf.save(packer='lz4'));return KEY
def check(KEY,it):
    e=UnityPy.load(OUT+KEY);t={}
    for o in e.objects:
        x=o.read_typetree();assert OLD not in str(x)[:200000] or o.type.name=='x',(KEY,o.type.name);n=x.get('m_Name','')
        if o.type.name=='Texture2D':t[n[-2:]]=np.asarray(o.read().image.convert('RGBA')).astype(float)[::-1]/255
        if o.type.name=='Mesh' and n.endswith('LOD0'):
            a=np.frombuffer(bytes(x['m_VertexData']['m_DataSize']),'<f4').reshape(-1,12);i=np.array(x['m_IndexBuffer'],'u1').view('<u2').reshape(-1,3)
        if o.type.name=='MonoBehaviour':q=x['Icon']['rotation'];R=Rotation.from_quat([q[k] for k in'xyzw']).as_matrix()
    assert len(e.assets)==1;r_=len(t['_D'])//len(t['_G']);G=t['_G'][...,0].repeat(r_,0).repeat(r_,1);t['_N']=t['_N'].repeat(len(t['_D'])//len(t['_N']),0).repeat(len(t['_D'])//len(t['_N']),1) if t['_N'].shape[0]>=64 else t['_N'];from kit import render
    nt={} if t['_N'].shape[0]<64 else dict(NT=np.stack([t['_N'][...,3]*2-1,t['_N'][...,1]*2-1],-1))
    return render(dict(**nt,P=a[:,:3].astype(float),N=a[:,3:6].astype(float),uv=a[:,10:].astype(float),tri=i,D=t['_D'],G=G),R)
if __name__=='__main__':
    from PIL import Image;W=360;out=np.zeros((W*14,W*5,3));tot=0
    for k,it in enumerate(items.I):
        K=build(it);im=check(K,it);out[k//5*W:k//5*W+W,k%5*W:k%5*W+W]=im;s=os.path.getsize(OUT+K);tot+=s;print(K.split('/')[-1],s,flush=True)
    print('total MB',tot/1e6);Image.fromarray((out*255).astype('u1')).save(os.path.join(HERE,'bundle_sheet.png'))
