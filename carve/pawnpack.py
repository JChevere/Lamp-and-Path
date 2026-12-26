import sys;sys.path.insert(0,'carve')
import pickle,json,base64,io,numpy as np
from PIL import Image
from pawn import *
from woods import make,gold
b=lambda a:base64.b64encode(a.tobytes()).decode();LATHE=('01-02','03','06','14')
def pack(P):
    V=[];S=[];M=[];F=[];K=[];R=[];n=0
    for p in P: V.append(p.V);S.append(p.S);F.append(p.F+n);M+=[p.mat]*len(p.F);R=R+[[float(p.V[:,1].min()),float(p.V[:,1].max())]] if p.mat==RING else R;K+=[len(R)+1 if p.mat==RING else int(p.n in LATHE)]*len(p.F);n+=len(p.V)
    return dict(v=b(np.rint((np.vstack(V)+1)*20000).astype('<u2')),s=b(np.rint(np.concatenate(S)*200).astype('u1')),i=b(np.vstack(F).astype('<u2')),m=b(np.array(M,'u1')),k=b(np.array(K,'u1')),r=R)
def jpg(a,q=88): o=io.BytesIO();Image.fromarray(a).save(o,'JPEG',quality=q);return 'data:image/jpeg;base64,'+base64.b64encode(o.getvalue()).decode()
def woods(): return [dict(map=jpg(a,84),bump=jpg(c,72)) for a,c in(make('honey',3),make('walnut',5),make('indigo',8),make('ring',9),*gold())]
if __name__=='__main__': json.dump(dict(pawns=dict(kingdavid=pack(pickle.load(open('kingdavid.pkl','rb')))),woods=woods()),open('pawns.json','w'))
