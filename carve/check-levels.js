const E=require('../engine.js');const LV=require('../levels.js');
LV.forEach((L,i)=>{const s=E.init(L),a=E.solve(L,s),j=E.solve(L,s,'item'),w=E.solve(L,s,'awake');console.log(i+1,L.name,'min',a&&a.moves,'item',j&&j.moves,'awake',w&&w.moves,'par',L.par,L.goal||'', (a&&j&&(L.goal!=='awake'||w)&&(L.goal==='awake'||L.par>=a.moves))?'OK':'BAD')})
