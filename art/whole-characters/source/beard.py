import pickle,numpy as np,manifold3d as m3
O=pickle.load(open('helm4.pkl','rb'));M=lambda v,f:m3.Manifold(m3.Mesh(np.asarray(v,np.float32),np.asarray(f,np.uint32)))
import sys
for n in sys.argv[1:] or('wholeB3','wholeG2','wholeK','wholeD'):
    P=O[n];hair=[(i,v,f) for i,(v,f,t) in enumerate(P) if t in('HairCut','HairBCut') and np.ptp(v[:,1])>5 and v[:,2].max()>7 and abs(v[:,0].mean())<.6]
    for i,v,f in hair:
        b=M(v,f);print(n,'beard y',v[:,1].min().round(1),v[:,1].max().round(1),'z',v[:,2].max().round(1),'tip z',v[v[:,1].argmin(),2].round(1))
        for j,(v2,f2,t) in enumerate(P):
            if j==i or t in('Skin','SkinCut','HairCut','HairBCut'): continue
            x=b^M(v2,f2)
            if x.volume()>1e-4: bb=x.bounding_box();print('   crosses',t,'vol %.3f'%x.volume(),'depth y %.2f..%.2f z %.2f..%.2f'%(bb[1],bb[4],bb[2],bb[5]))
