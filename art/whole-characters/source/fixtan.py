import json,struct,sys,numpy as np
for f in sys.argv[1:]:
    b=bytearray(open(f,'rb').read());m=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+m]);o=28+m;c=0
    for p in j['meshes'][0]['primitives']:
        A=lambda k:(lambda a:(o+j['bufferViews'][a['bufferView']].get('byteOffset',0)+a.get('byteOffset',0),a['count']))(j['accessors'][p['attributes'][k]])
        t,N=A('TANGENT');q,_=A('NORMAL');T=np.frombuffer(b,np.float32,N*4,t).reshape(-1,4).copy();Q=np.frombuffer(b,np.float32,N*3,q).reshape(-1,3)
        for i in np.where(np.linalg.norm(T[:,:3],axis=1)<.5)[0]:
            v=np.cross(Q[i],np.eye(3)[np.argmin(abs(Q[i]))]);T[i]=[*(v/np.linalg.norm(v)),1];c+=1
        b[t:t+N*16]=T.astype(np.float32).tobytes()
    open(f,'wb').write(b);print('patched',c)
