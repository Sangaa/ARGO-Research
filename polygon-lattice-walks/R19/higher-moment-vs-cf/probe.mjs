#!/usr/bin/env node
"use strict";
// R19 high-moment versus radial-CF efficiency probe.
// n=1,m=5,r=1, noiseless; equal independent sample sizes; deterministic population variances.
const M=5, NQ=262144, TMAX=20, DT=0.1;
function j0(x){
  const ax=Math.abs(x);
  if(ax<8){const y=x*x/4;let term=1,sum=1;for(let k=1;k<100;k++){term*=-y/(k*k);sum+=term;if(Math.abs(term)<1e-16*Math.max(1,Math.abs(sum)))break;}return sum;}
  const z=8/ax,y=z*z,xx=ax-.785398164;
  const p=1+y*(-.001098628627+y*(.00002734510407+y*(-.000002073370639+y*.000000209388721)));
  const q=-.01562499995+y*(.0001430488765+y*(-.000006911147651+y*(.0000007621095161-y*.0000000934945152)));
  return Math.sqrt(.636619772/ax)*(Math.cos(xx)*p-z*Math.sin(xx)*q);
}
function choose(n,k){let x=1;for(let i=1;i<=k;i++)x=x*(n-k+i)/i;return x;}
function j0Integral(x,N=32768){let s=0;for(let i=0;i<N;i++){const th=2*Math.PI*(i+.5)/N;s+=Math.cos(x*Math.cos(th));}return s/N;}
function momentPoly(k){let s=0;for(let j=0;j<M;j++){const d2=2-2*Math.cos(2*Math.PI*j/M);s+=Math.pow(d2,k);}return s/M;}
const mp=momentPoly(M), mc=choose(2*M,M);
const mp2=momentPoly(2*M), mc2=choose(4*M,2*M);
const varp=mp2-mp*mp,varc=mc2-mc*mc;
const dMoment=Math.abs(mp-mc)/Math.sqrt(varp+varc);
let best={d:-1};
for(let step=1;step<=TMAX/DT;step++){
 const t=step*DT;let pm=0,ps=0;
 for(let j=0;j<M;j++){const d=Math.sqrt(Math.max(0,2-2*Math.cos(2*Math.PI*j/M)));const z=j0(t*d);pm+=z/M;ps+=z*z/M;}
 let cs=0,cmQuad=0;
 for(let i=0;i<NQ;i++){const th=2*Math.PI*(i+.5)/NQ;const d=2*Math.sin(th/2);const z=j0(t*d);cmQuad+=z/NQ;cs+=z*z/NQ;}
 const cmExact=j0(t)**2,varPoly=ps-pm*pm,varCircle=cs-cmQuad*cmQuad;
 const d=Math.abs(pm-cmExact)/Math.sqrt(varPoly+varCircle);
 if(d>best.d)best={t,d,meanPolygon:pm,meanCircleExact:cmExact,varPolygon:varPoly,varCircle:varCircle,meanCircleQuadrature:cmQuad,meanQuadratureError:cmQuad-cmExact};
}
const result={case:"n=1,m=5,r=1,no noise; equal independent sample sizes",moment:{M5_polygon:mp,M5_circle:mc,gap:mp-mc,varPolygon:varp,varCircle:varc,d:dMoment},cf:{grid:"0.1..20 step 0.1",quadrature_points:NQ,best},asymptotic_equal_se_sample_ratio_CF_over_moment:(dMoment/best.d)**2,scope:"population effect-size comparison only; not simulated type-I error, finite-sample power, or unknown-parameter estimation"};
const j0Controls=[0,1,5,10,20].map(x=>({x,approx:j0(x),independent_integral:j0Integral(x),abs_error:Math.abs(j0(x)-j0Integral(x))}));
const j0MaxError=Math.max(...j0Controls.map(x=>x.abs_error));
result.j0_control={method:"independent midpoint quadrature of (2pi)^-1 integral cos(x cos(theta)) dtheta",points:j0Controls,max_abs_error:j0MaxError,tolerance:1e-8};
console.log(JSON.stringify(result,null,2));
const ok=mp<mc && Math.abs((mp-mc)+2)<1e-6 && best.d>dMoment && Math.abs(best.meanQuadratureError)<1e-7 && j0MaxError<1e-8;
console.log("FALSIFIER: max CF standardized gap <= moment standardized gap");
console.log("ASSERTION="+(ok?"PASS":"FAIL"));
if(!ok) process.exitCode=1;
