"""UnityPy fixes for Unity 6000.5 serialized files (format 23 without ref hash list)."""
import sys; sys.modules["UnityPy.UnityPyBoost"]=None
import UnityPy.helpers.TypeTreeNode as T
from UnityPy.streams import EndianBinaryReader, EndianBinaryWriter
def from_reader(cls, reader):
    h=reader.read_bytes(16); n=reader.read_u_int()
    if n<8: return cls(h,None)
    end=reader.Position+n
    assert reader.read_bytes(4)==b"mhtt"; v=reader.read_int(); node=T.TypeTreeNode.parse_blob(reader,v)
    refs=[]
    if reader.Position<end: refs=[reader.read_bytes(16) for _ in range(reader.read_u_int())]
    assert reader.Position==end,(reader.Position,end)
    return cls(h,T.TypeTreeNodeInfo(v,node,refs))
T.TypeTreeNodeInfoHandler.from_reader=classmethod(from_reader)
def to_bytes(self,endian):
    w=EndianBinaryWriter(endian=endian); w.write_bytes(b"mhtt"); w.write_int(self.version); self.node.dump_blob(w,self.version)
    if self.ref_hashes or self.version>=26:
        w.write_u_int(len(self.ref_hashes)); [w.write_bytes(x) for x in self.ref_hashes]
    return w.bytes
T.TypeTreeNodeInfo.to_bytes=to_bytes
import UnityPy
