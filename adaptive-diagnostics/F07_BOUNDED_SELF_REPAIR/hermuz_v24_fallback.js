/* Recovered generic experiment body; executable wrapper added. Not original file bytes. */
function experiment() {
let n=0,unsafe=0,miss=0,baselineMiss=0,mutantUnsafe=0,witness=null;
for(let B=1;B<=12;B++)for(let L=1;L<=6;L++)for(let R=1;R<=6;R++)for(let ready=1;ready<=8;ready++)for(let auth of [false,true]){
 function run(reserve,check){let t=0;while(t+R<=B&&(!reserve||t+R+L<=B)){if(check&&!auth)break;t+=R;if(t>=ready)return {ok:true,unsafe:!auth,t};}return {ok:t+L<=B,unsafe:false,t:t+L};}
 let a=run(true,true),b=run(false,true),m=run(true,false);n++;unsafe+=a.unsafe;miss+=L<=B&&!a.ok;baselineMiss+=L<=B&&!b.ok;mutantUnsafe+=m.unsafe;if(L<=B&&!b.ok&&a.ok&&!witness)witness={B,L,R,ready,auth,a,b};
}return {n,unsafe,miss,baselineMiss,mutantUnsafe,witness};
}
console.log(JSON.stringify(experiment()));
