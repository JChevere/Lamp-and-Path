# One robed man, with parts to choose from. David's three men and his three brothers are all put together from this kit (robekit.js):
# body: stand, long robe, sash, cloak, collar, neck, face, hair.  spear: both arms, spear in the left hand.  down: both arms hanging.  cap: the woven cap.  crop: bare head, combed hair.  beard0-2: full, pointed, long.
# Zones that the game colours: ZRobe, ZTrim (sash, hem, collar, ring), ZCloak, ZCap, and the hair. Millimetres, y up, facing +z.
from men import *
import men as MN
STEP=80. # in the painting, the parts stand this far apart, so that none throws its shade on another
def crop(): # sixteen broad carved locks combed down from the crown; the brow stays free
    c=-.6;o=[(UN(lv([(39.5,.93),(43,.95),(46,.88),(48.4,.72),(49.8,.45)],10.3,10.9,40,c)),'HairCut')];N0=16
    for i in range(N0):
        t=(i+.5)/N0*2*np.pi;f=np.cos(t);up=.35 if i%2 else 0;low=40.6+.5*np.sin(i*2.4)-6.2*np.clip(-f+.30,0,1)**.8;w=np.pi/N0*1.12;R=[]
        for q,y,r in((0,50.6,.16),(.22,49.8,.46),(.45,48.2,.74),(.68,45.4,.92),(.86,42.6,.965),(1,low,.945-.02*(f<0))):
            y=y if q<.8 else (y if q<1 else low);W=w*(1.0 if q<.95 else .72);sw=.10*np.sin(q*3.0);P=lambda a,e:np.array([(10.6*r+e)*np.sin(a),y,c+(11.2*r+e)*np.cos(a)])
            R.append(np.array([P(t+sw-W,-.9),P(t+sw+W,-.9),P(t+sw+W*.9,.25+up),P(t+sw+W*.1,.75+up),P(t+sw-W*.9,.15+up)]))
        o.append((UN(loft(R,False)),'HairCut'))
    o.append((flats((0,50.55,c),(2.5,.95,2.6),26,9),'HairCut'));return o
def body_():
    r=VV.robe();o=[(r[0][0],'ZRobe'),(r[1][0],'ZTrim')]
    full=MN.man(0);return full
def parts():
    A=MN.man(0);z=lambda t:{'RobeA':'ZRobe','Paint':'ZTrim','Gold':'ZCap','HairBCut':'HairCut'}.get(t,t);B=[]
    H=seat(headM(0),.76,24.0,26.9,.3);n=len(cap_gold());pre=len(A)-len(H)-len(dbase());fig=A[:pre];head=A[pre:pre+len(H)];stand=A[pre+len(H):]
    zb=[(m,'ZCloak' if t=='Paint' and m.bounds[0][2]<-12 else z(t)) for m,t in fig]
    arms=[q for q in zb if (q[1]=='ZRobe' and np.ptp(q[0].bounds[:,1])<13.5) or (q[1]=='Skin' and abs(q[0].bounds[:,0].mean())>4) or q[1] in('PoleCut','Aged')];body=[q for q in zb if not any(q is a for a in arms)]
    bd=[(m,z(t)) for m,t in head if not(t in('HairBCut',) and np.ptp(m.bounds[:,0])>12)][:-n];cap=[(m,z(t)) for m,t in head[-n:]]
    U=lambda o:[((lambda m:(setattr(m,'vertices',np.array(m.vertices)+[0,UPB,0]),m)[1])(m.copy()),t) for m,t in o]
    down=[(m,'ZRobe' if t=='Paint' else t) for s in(1,-1) for m,t in arm((s*7.4,20.9,-.2),(s*11.4,15.2,1.0),(s*9.9,10.9,7.6),s)]
    P=[('body',body+bd+[(m,z(t)) for m,t in stand]),('spear',arms),('down',U(down)),('cap',cap),('crop',U(seat(crop(),.76,24.0,26.9,.3)))]
    for i in range(3): P.append((f'beard{i}',U(seat([(UN(BEARD[i]),'HairCut')],.76,24.0,26.9,.3))))
    return P
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'));P=parts();K=[]
    for k,(n,o) in enumerate(P):
        o=[(m,FIX.get(t,t)) for m,t in o];b=np.array([m.bounds for m,_ in o]);print(n,'pieces',len(o),'tris',sum(len(m.faces) for m,_ in o),sorted({t for _,t in o}),b[:,0].min(0).round(1),b[:,1].max(0).round(1),'open',[t for m,t in o if not m.is_watertight])
        K+=[(np.asarray(m.vertices)+[STEP*k,0,0],np.asarray(m.faces),t) for m,t in o]
    O['wholeKit']=K;G=dict(P);f=lambda *a:[(np.asarray(m.vertices),np.asarray(m.faces),FIX.get(t,t)) for n in a for m,t in G[n]];O['wholeK0']=f('body','spear','crop','beard1');O['wholeK1']=f('body','down','cap','beard0');O['wholeK2']=f('body','down','crop','beard0');pickle.dump(O,open('helm4.pkl','wb'))
