# Self-dual deterministic minimax for three reviewers
SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION

The proof and the correction from two-bit XOR to three-bit parity come from the original session record. The certificate was reconstructed. The original code was not recovered. The [independent HORUS review](https://github.com/Sangaa/ARGO-Research/pull/275#issuecomment-7671025614) covers the proof and exact certificate replay.

For binary error indicators with pairwise independence and rates a,b,c in [0,1/2], the deterministic self-dual minimax risk is min(a,b,c,ab+ac+bc). Self-duality means f(1-x)=1-f(x). This is a model of error bits relative to truth, not empirical reviewer calibration.

Proof: the 16 rules are eight signed majorities, six signed projections, and parity of THREE bits and its complement (earlier two-bit XOR classification was wrong). Under the admissible fully independent law, one flipped majority input gives risk at least (p_j+p_k)/2 by monotonicity; two flipped inputs give at least 1/4+p_remaining/2; three give at least 1/2. Each bound is at least min(a,b,c). Parity risk is (1-product(1-2p_i))/2 >= max(p_i), inverse parity >=1/2. Projections cannot improve on the smallest rate. Ordinary majority risk is S-2t, S=ab+ac+bc and t=Pr(all errors). t=0 is feasible: pair-only masses are pair products, singleton masses p_i(1-p_j-p_k), empty mass (1-a)(1-b)(1-c)+abc. Hence worst majority risk S, proving the stated minimum.

The following JavaScript certificate enumerates all 16 truth tables and both endpoints of the feasible triple intersection interval. Integer arithmetic on a denominator-100 probability grid avoids rounding. Run `node certificate.js` (the separate file is extracted verbatim from the code block). Author-side replay in Node v22.16.0 exited 0 with `PASS 216`; file Git blob `08ae4f42c356c00211bbabf4ce2f59d5ecdd0cc9`. This is bounded same-author checking, not independent review.

```js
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
```

Limits: deterministic self-dual rules only; no claim about randomized or adaptive rules. No empirical or canonical promotion.

## Verify the archived run offline

From the repository root with Node.js installed, run the following block. It checks the script against the SHA-256 in [certificate.log](certificate.log), runs it and compares stdout exactly. Expected output is `PASS 216` with exit status 0. This checks the recorded grid and file consistency only. It cannot authenticate the original session.

```sh
(
  set -eu
  cd decision-reliability/argo-self-dual-minimax-r01
  node - <<'NODE'
const fs = require('node:fs')
const crypto = require('node:crypto')
const assert = require('node:assert/strict')
const { execFileSync } = require('node:child_process')
const log = fs.readFileSync('certificate.log', 'utf8')
const bytes = fs.readFileSync('certificate.js')
const digest = crypto.createHash('sha256').update(bytes).digest('hex')
assert.equal(digest, log.match(/^SHA256: ([a-f0-9]{64})$/m)[1])
const output = execFileSync(process.execPath, ['certificate.js'], { encoding: 'utf8' })
assert.equal(output, log.match(/^stdout: (.+)$/m)[1] + '\n')
process.stdout.write(output)
NODE
)
```
