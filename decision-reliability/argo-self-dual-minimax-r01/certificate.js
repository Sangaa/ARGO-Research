let n=0;
for(let a=0;a<=5;a++)for(let b=0;b<=5;b++)for(let c=0;c<=5;c++){
 const S=a*b+a*c+b*c,L=Math.max(0,a*b+a*c-10*a,a*b+b*c-10*b,a*c+b*c-10*c),U=Math.min(a*b,a*c,b*c,100-10*(a+b+c)+S);
 let best=Infinity;
 for(let m=0;m<16;m++){
  let worst=0;
  for(const t of [L,U]){
   const p=[100-10*(a+b+c)+S-t,10*a-a*b-a*c+t,10*b-a*b-b*c+t,a*b-t,10*c-a*c-b*c+t,a*c-t,b*c-t,t];
   if(p.some(v=>v<0)||p.reduce((s,v)=>s+v,0)!==100)throw Error('law');
   const risk=p.reduce((s,v,i)=>s+v*(i<4?((m>>i)&1):1-((m>>(7-i))&1)),0);
   worst=Math.max(worst,risk);
  }
  best=Math.min(best,worst);
 }
 if(best!==Math.min(10*a,10*b,10*c,S))throw Error('minimax');
 n++;
}
console.log('PASS',n);
