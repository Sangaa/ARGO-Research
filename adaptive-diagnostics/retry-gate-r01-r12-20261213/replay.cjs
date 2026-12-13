const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict");
for(const name of ["recovered.json","reconstructed.json"]){
 const {records}=JSON.parse(fs.readFileSync(path.join(__dirname,name),"utf8"));
 for(const r of records){const out=[];new Function("console",r.code)({log:x=>out.push(x)});assert.deepEqual(out,[r.observed]);if(r.expected)assert.deepEqual(out[0],r.expected);console.log("PASS R"+r.round+(r.part?"/"+r.part:""));}
}
