import david as D,gold as GG,numpy as np
def test(n,v,c):
    sl=[m for m,t in v if t==c and abs(m.vertices[:,0].mean())>6 and m.bounds[1][1]>20];cl=[m for m,t in v if t=='Paint' and m.bounds[1][1]>15];cl.sort(key=lambda m:m.bounds[0][1]);back,sh=cl[0],[m for m in cl if 18<m.bounds[0][1]<24][0]
    for s in sl:
        P=s.vertices;hi=P[P[:,1]>23.6];print(n,'sleeve inside back cape',int(back.contains(P).sum()),'| shoulder showing',int((~sh.contains(hi)).sum()),'of',len(hi))
    B=back.vertices;h=B[B[:,1]>23.4];print('   back cape above the edge',int((~sh.contains(h)).sum()),'of',len(h))
    for m,t in v:
        if t=='PoleCut': q=m.vertices;print('   pole in shoulder cape',int(sh.contains(q).sum()),'of',len(q))
test('king',D.figure(True),'Cream');test('grown',D.figure(False,True),'Wool');test('gold',GG.gold(),'Rust')
