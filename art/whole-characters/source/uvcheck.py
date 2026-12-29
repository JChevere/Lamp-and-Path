import numpy as np,sys,cv2
d=np.load(sys.argv[1]);W=2048;o=np.zeros((W,W),np.uint8);u=d['u'][d['t']]*W;P=d['p'][d['t']]
A=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2;bad=0
# shrink every triangle a little so that shared borders do not count
for t in u:
    c=t.mean(0);q=c+(t-c)*.9;m=np.zeros((1,1));x0,y0=np.floor(q.min(0)).astype(int);x1,y1=np.ceil(q.max(0)).astype(int)+1
    if x1-x0<3 or y1-y0<3: continue
    m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillConvexPoly(m,np.rint((q-[x0,y0])*16).astype(np.int32),1,shift=4);o[y0:y1,x0:x1]+=m[:min(W,y1)-y0,:min(W,x1)-x0]
print('texture used',round((o>0).mean(),3),'painted twice',int((o>1).sum()),'pixels of',int((o>0).sum()))
