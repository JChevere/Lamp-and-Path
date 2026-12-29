# The four Philistine soldiers share one body: stand, boots, tunic with its beads, bronze ribs, belt, neck, face, hair and feathered headband (phil.py, archerw.py).
# Each adds only what is his own: arms, weapon, and the archer's strap and quiver, the gold one's cape and striding legs, the violet one's torch.
from phil import *
key=lambda m:(len(m.faces),tuple(np.round(np.asarray(m.vertices).mean(0),3)),tuple(np.round(m.bounds.ravel(),3)))
def legs_(): return [(m,{'Skin':'SkinLeg','Boot':'BootLeg','Choc':'ChocLeg'}[t]) for m,t in leg(-3.6,1.9,0,(-3.7,7.0,2.3),-.18)+leg(3.7,-1.5,0,(3.9,7.0,-.5),.22)]
def shared(): return lift(trunk()+legs_()+head())+base()
if __name__=='__main__':
    S=shared();K={key(m) for m,_ in S};O=pickle.load(open('helm4.pkl','rb'));P={'wholePB':S}
    for n,f in(('wholePA',archer),('wholePR',red_),('wholePV',violet_)):
        a=f();P[n]=[(m,t) for m,t in a if key(m) not in K];print(n,'whole',len(a),'own',len(P[n]),'shared parts missing from him:',len(K-{key(m) for m,_ in a}))
    lean=[(m,t) for m,t in lift(trunk()+head(),.04)+base()];KL={key(m) for m,_ in lean};a=gold_();P['wholePG']=[(m,t) for m,t in a if key(m) not in KL];P['wholePL']=lean;print('wholePG whole',len(a),'own',len(P['wholePG']),'missing',len(KL-{key(m) for m,_ in a}))
    for n in P: O[n]=[(np.asarray(m.vertices),np.asarray(m.faces),FIX.get(t,t)) for m,t in P[n]];print(n,'pieces',len(P[n]),'tris',sum(len(m.faces) for m,_ in P[n]),sorted({t for _,t in P[n]}))
    pickle.dump(O,open('helm4.pkl','wb'))
