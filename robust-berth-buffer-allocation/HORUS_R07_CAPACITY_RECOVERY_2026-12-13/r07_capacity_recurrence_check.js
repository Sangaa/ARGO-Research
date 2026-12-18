'use strict';
function recurrence(a,p,T,K){
 const n=a.length,S=Array(n).fill(0),C=Array(n).fill(0),E=Array(n).fill(0),R=Array(n).fill(0);
 for(let i=0;i<n;i++){
  S[i]=i===0?a[i]:Math.max(a[i],R[i-1]);
  C[i]=S[i]+p[i];
  E[i]=Math.max(T,C[i],i===0?-Infinity:E[i-1]+1);
  const j=i-K;
  R[i]=Math.max(C[i],j<0?-Infinity:E[j]);
 }
 return {S,C,E,R};
}
function simulate(a,p,T,K){
 const n=a.length,C=Array(n).fill(null),held=[];let berth=null,end=null,nextStart=0,nextEntry=0,nextSlot=T;
 const limit=Math.max(...a)+p.reduce((x,y)=>x+y,0)+T+n+10;
 for(let t=0;t<=limit;t++){
  if(berth!==null&&end===t){C[berth]=t;end=null;}
  if(nextEntry<n&&t>=nextSlot&&C[nextEntry]!==null){const j=nextEntry;if(held.includes(j))held.splice(held.indexOf(j),1);else if(berth===j)berth=null;else throw Error('entry location');nextEntry++;nextSlot=t+1;}
  if(berth!==null&&C[berth]!==null&&held.length<K){held.push(berth);berth=null;}
  if(berth===null&&nextStart<n&&a[nextStart]<=t){berth=nextStart;end=t+p[nextStart];nextStart++;}
  if(C.every(x=>x!==null))return C;
 }
 throw Error('simulation timeout');
}
function* vec(n,lo,hi){let v=Array(n).fill(lo);while(true){yield v.slice();let i=n-1;while(i>=0&&v[i]===hi){v[i]=lo;i--;}if(i<0)return;v[i]++;}}
let instances=0,capacityCases=0,coordinateChecks=0,comparisons=0;
for(let n=1;n<=4;n++)for(const a of vec(n,0,4))for(const p of vec(n,1,3))for(const T of [0,3,6]){
 let prior=null;
 for(let K=0;K<=n+1;K++){
  const form=recurrence(a,p,T,K),sim=simulate(a,p,T,K);capacityCases++;
  if(JSON.stringify(form.C)!==JSON.stringify(sim))throw Error(JSON.stringify({type:'recurrence_vs_simulator',n,a,p,T,K,form:form.C,sim}));
  for(let i=0;i<n;i++){
   if(form.E[i]<form.C[i])throw Error('entry before completion');
   if(i&&form.E[i]<form.E[i-1]+1)throw Error('channel spacing');
   if(prior&&(form.C[i]>prior.C[i]||form.E[i]>prior.E[i]||form.S[i]>prior.S[i]))throw Error(JSON.stringify({type:'capacity_monotonicity',n,a,p,T,K,i,prior,form}));
   coordinateChecks+=prior?3:0;
  }
  if(prior)comparisons++;
  prior=form;
 }
 instances++;
}
const demo=[];for(let K=0;K<=3;K++)demo.push(recurrence([0,0,0],[1,1,1],10,K).C);
console.log(JSON.stringify({result:'PASS',instances,capacityCases,adjacentCapacityComparisons:comparisons,monotoneCoordinateChecks:coordinateChecks,basicR07:demo,scope:'R07 exact model: fixed service/channel order, arbitrary arrivals, positive durations, unit slots, zero transfer'},null,2));
