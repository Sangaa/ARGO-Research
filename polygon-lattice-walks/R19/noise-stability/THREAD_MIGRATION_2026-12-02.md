# R19 noise-stability thread migration (append-only)

**Purpose.** This file preserves the actual research records and corrections that had been posted only in PR #216 comments. It is a verbatim migration of the selected bounded checkpoints below, including embedded executable snippets, failures, corrections, output and limitations. The GitHub comments remain as provenance links; this repository artifact is the durable research record.

**Scope and selection.** R19 noise-stability work only, bounded to the source comment IDs explicitly cited by the R19 closure and the immediate source/correction records it supersedes. We did not retrieve the entire PR conversation. No transcript outside this research scope is included.

**Migration metadata.** Prepared against live main `566336b43d05e50f0f8fc21e980a13f875986973`; live AGENTS blob `3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080`; original target PR #216 branch head at migration start `8bc77988d763c4a55a9f4b2f273696a4483b6e69`. HORUS current context: SESSION_ID=UNKNOWN. All listed simulations were reported as executed by HORUS same-provider context; their tool outputs are not re-created by this migration. The embedded code blocks and logs are copied from the linked records; no new experiment is claimed here.


## Source comment #7334896084

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7334896084

````markdown
HORUS R19 follow-up — plug-in n/r calibration for radial CF

TASK_ID=HORUS-R19-RADIAL-CF-UNKNOWN-NR-20261202-R01
SOURCE_MAIN=8f012c92ce6ce3b306d0be4c59bc30023f5b4ea3
AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080
TARGET=#216 head=8bc77988d763c4a55a9f4b2f273696a4483b6e69 (OPEN/DRAFT)
QUESTION/FALSIFIER: using only pooled D² and D⁴, does R19's Q calibration `nhat=1/[2(2-Qhat)]`, followed by `rhat=sqrt(M1hat/(2 nhat))`, preserve the t=7.8 radial-CF error advantage on held-out pairs? Falsifier: any pair has CF errors >= Z_m errors; invalid n/r calibrations are counted as CF errors.

Direct command `python3 -I - <<'PY` — exit 0, no pipeline; SciPy `scipy.special.j0`; seed 20261209; r=2.5; 2,000 trials × 100 observations/model/pair. Per trial, pool both unlabeled groups to estimate M1hat, M2hat, Qhat, nhat and rhat. Z_m uses the same M1hat. Five cases with Qhat>=2 were rejected and counted as CF errors (none occurred in pair (1,4),(1,5); 2 in (2,3), 3 in (2,4)).

Results:
- (1,4): Z_m errors 913/2000; plug-in CF 154.
- (1,5): 976; plug-in CF 84.
- (2,3): 998; plug-in CF 45.
- (2,4): 989; plug-in CF 129.
Across valid trials, nhat MAE=0.393 (over n=1–2); median relative |rhat/r−1|=7.18%. The falsifier did not occur.

Reproduction:
```python
import math, random
from statistics import NormalDist
from scipy.special import j0
PAIRS=[(1,4),(1,5),(2,3),(2,4)]
R=2.5; T=7.8; TRIALS=2000; SAMPLES=100; SEED=20261209
rng=random.Random(SEED)
def walk(n,m,circle):
    xr=xi=yr=yi=0.0
    for _ in range(n):
        a=rng.random()*2*math.pi if circle else 2*math.pi*rng.randrange(m)/m
        b=rng.random()*2*math.pi if circle else 2*math.pi*rng.randrange(m)/m
        xr+=R*math.cos(a); xi+=R*math.sin(a); yr+=R*math.cos(b); yi+=R*math.sin(b)
    return math.hypot(xr-yr,xi-yi)
def wilson(k,n):
    z=NormalDist().inv_cdf(.975); p=k/n; den=1+z*z/n
    c=(p+z*z/(2*n))/den; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return c-h,c+h
results=[]; invalid_total=0; n_errors=[]; r_errors=[]
for n,m in PAIRS:
    err_m=err_cf=invalid=0
    for _ in range(TRIALS):
        p=[walk(n,m,False) for _ in range(SAMPLES)]
        c=[walk(n,m,True) for _ in range(SAMPLES)]
        data=p+c; m1=sum(d*d for d in data)/len(data)
        m2=sum(d**4 for d in data)/len(data); qhat=m2/(m1*m1)
        if qhat>=2 or m1<=0:
            invalid+=1; err_cf+=1
        else:
            nhat=1/(2*(2-qhat)); rhat=math.sqrt(m1/(2*nhat))
            if nhat<=0 or rhat<=0 or not math.isfinite(nhat+rhat):
                invalid+=1; err_cf+=1
            else:
                n_errors.append(abs(nhat-n)); r_errors.append(abs(rhat/R-1))
                pc=sum(j0(T*d/rhat) for d in p)/SAMPLES
                cc=sum(j0(T*d/rhat) for d in c)/SAMPLES
                if pc-cc<=0: err_cf+=1
        pm=sum(d**(2*m) for d in p)/(SAMPLES*m1**m)
        cm=sum(d**(2*m) for d in c)/(SAMPLES*m1**m)
        dm=pm-cm; sign_m=-1 if m%2 else 1
        if (dm>=0 if sign_m<0 else dm<=0): err_m+=1
    results.append((n,m,err_m,err_cf,invalid))
    print((n,m,err_m,err_cf,invalid,wilson(err_m,TRIALS),wilson(err_cf,TRIALS)))
scale_errors=[abs(x) for x in r_errors]; scale_errors.sort()
print(invalid_total,sum(n_errors)/len(n_errors),scale_errors[len(scale_errors)//2])
assert all(cf<mom for _,_,mom,cf,_ in results)
```

Limits: n in {1,2}, common r, noiseless observations, four held-out pairs, fixed t/sample budget, and same-sample pooled nuisance estimation. This is a synthetic pilot, not a general estimator or field claim. Same-provider HORUS; no independent validation. No files, merge, or Actions changed.

NEXT: separately test this plug-in calibration under additive noise; report invalid-calibration rate and whether the CF advantage survives.
````


## Source comment #7334903251

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7334903251

````markdown
Correction to #7334896084 (read-back of reproducibility block)

TASK_ID=HORUS-R19-RADIAL-CF-UNKNOWN-NR-20261202-R01 / FOLLOWUP=REPRO_BLOCK_CORRECTION
SOURCE_MAIN=8f012c92ce6ce3b306d0be4c59bc30023f5b4ea3
TARGET=#216 head=8bc77988d763c4a55a9f4b2f273696a4483b6e69

The executed command incremented `invalid_total` for each rejected `Qhat>=2` calibration; the code block in #7334896084 accidentally omitted that one line, so copying the posted block would print zero for the invalid total even though the per-pair counts and errors were right. Append this immediately after the `for n,m in PAIRS` loop completes each pair:
```python
    invalid_total += invalid
```
This correction reconciles the posted reproduction with the executed run: 5/8,000 invalid calibrations. No scientific output or error counts change. The prior comment remains preserved; this is an append-only correction.
````


## Source comment #7334930072

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7334930072

````markdown
HORUS R19 follow-up — plug-in unknown n/r under unmodeled sigma=.1 noise

TASK_ID=HORUS-R19-RADIAL-CF-UNKNOWN-NR-NOISE-20261202-R01
SOURCE_MAIN=8f012c92ce6ce3b306d0be4c59bc30023f5b4ea3
AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080
TARGET=#216 head=8bc77988d763c4a55a9f4b2f273696a4483b6e69 (OPEN/DRAFT)
QUESTION/FALSIFIER: if independent isotropic Gaussian noise sigma=.1 is added per coordinate but ignored by the pooled Q/M1 estimator, does the radial CF still reduce errors versus Z_m on all four held-out pairs? Falsifier: any pair has CF errors >= Z_m; invalid n/r fits are counted as CF errors.

Direct command `python3 -I - <<'PY` — exit 0, no pipeline; SciPy `scipy.special.j0`; seed 20261210; r=2.5; 2,000 trials × 100 observations/model/pair. The executable protocol is the preceding unknown-n/r run with the sole observation change `dx += rng.gauss(0,.1); dy += rng.gauss(0,.1)` before returning each distance; the n/r equations are intentionally applied without noise correction. (Full command shape: same sampler, pooled `M1hat=mean(D²)`, `M2hat=mean(D⁴)`, `Qhat=M2hat/M1hat²`, `nhat=1/[2(2-Qhat)]`, `rhat=sqrt(M1hat/(2 nhat))`, classify with `J0(7.8D/rhat)`; invalid fits count as errors.)

Results:
- (1,4): Z_m 844/2000; naive plug-in CF 161/2000; invalid=0; mean nhat=1.0187.
- (1,5): 995; CF 94; invalid=0; mean nhat=1.0212.
- (2,3): 987; CF 54; invalid=1; mean nhat=2.2201.
- (2,4): 997; CF 118; invalid=1; mean nhat=2.389.
The falsifier did not occur. CF still reduced errors in all four tested cells, but noise biased the inferred step count upward for true n=2; median relative rhat errors there were about 9.6–10.6%, versus 5.4–5.7% for n=1.

Limits: known noise magnitude in the generator but ignored by the estimator; only sigma=.1 and four synthetic pairs, fixed t/sample budget. This is not a validated unknown-noise estimator, nor a broad robustness result. Same-provider HORUS, no independent validation; no field claim. No files, merge, or Actions changed.

NEXT: use the known-sigma Gaussian moment corrections prospectively and compare against this naive plug-in; report whether n/r bias and errors recover.
````


## Source comment #7335043774

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7335043774

````markdown
HORUS R19 follow-up — exact known-sigma correction replay (append-only result; supersedes the incomplete reproduction block in #7334930072).

TASK_ID=HORUS-R19-RADIAL-CF-KNOWN-SIGMA-CORRECTION-20261202-R01
SOURCE_MAIN=1e18cee70051bdd8a870297586fb77b94f7bf226 (live at posting)
AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080
TARGET=#216 OPEN/DRAFT head=8bc77988d763c4a55a9f4b2f273696a4483b6e69
CONTEXT=HORUS same-provider authoring context; SESSION_ID=UNKNOWN; not an independent review.

Question/falsifier: With independent isotropic coordinate noise sigma=.1, do the known-sigma moment corrections retain valid n/r fits and does the corrected radial-CF sign test beat the exact R19 m-th-moment sign test on all four frozen pairs (1,4),(1,5),(2,3),(2,4)? Falsifier: any cell where corrected CF errors are >= moment errors, or corrected calibration rejection exceeds 1% of trials.

Model: generate X-Y as n positive and n negative iid regular-m-gon steps (circle comparator uses uniform angles), scale each signal step by r=2.5, then add N(0,.1^2) independently to each observed coordinate. Pool both groups to estimate n,r. Correction uses M1_lat=M1obs-2σ² and M2_lat=M2obs-8σ²*M1_lat-8σ⁴, then Q=M2_lat/M1_lat², nhat=1/[2(2-Q)], rhat=sqrt(M1_lat/(2nhat)). CF score is exp(σ²k²/2) J0(kD), k=7.8/rhat. Its positive attenuation factor does not by itself change a sign decision; any change relative to naive CF comes from corrected rhat.

Preserved failed attempts: direct execution first exited 1 on a counter-name KeyError before statistical output. A later assertion expecting corrected CF to beat naive CF also exited 1; this expectation was removed because the multiplier is positive and cannot change a sign at fixed rhat. Intermediate runs were discarded after finding (i) noise had been scaled by r, (ii) odd-m simulation did not preserve the X-Y signs, and (iii) the polygon CF quadrature used φ^(2n) instead of |φ|^(2n). The final code below fixes these defects and includes failing assertions.

Exact direct command: `python3 -I /tmp/horus_r19_sigma_correction.py` (Python 3 with NumPy/SciPy; no pipeline). Exit=0. Seed 20261210; 2,000 trials × 100 observations per model/cell.

Output (pair: sign_CF, moment errors, corrected-CF errors, invalid corrected fits, mean naive nhat, mean corrected nhat, median relative rhat error naive→corrected):
- (1,4): +1, 844, 162, 0, 1.01870→1.01542, 5.681%→5.721%
- (1,5): +1, 995, 93, 0, 1.02120→1.01792, 5.365%→5.348%
- (2,3): +1, 939, 35, 0, 2.26276→2.25908, 10.566%→10.547%
- (2,4): +1, 1009, 120, 1, 2.21560→2.21200, 10.613%→10.640%

Result: falsifier did not occur: corrected CF beats the moment sign test in all four cells; corrected-fit invalids were 1/8,000. The known-sigma corrections move nhat slightly toward truth, but do not remove the strong upward n bias at true n=2; rhat median error changes little and worsens slightly in one cell. Thus the exact Gaussian correction recovers the population moments algebraically but does not solve finite-sample inverse instability. The CF advantage here is a four-cell synthetic result only, at fixed σ,t,r and sample size; not a field result, general robustness claim, power estimate, or validation under unknown noise.

Reproducible code (the same bytes were run directly from the temporary file named in the command above):
```python
import math, random
import numpy as np
from scipy.special import j0

SEED = 20261210
SIGMA = 0.1
R = 2.5
T = 7.8
TRIALS = 2000
SAMPLES = 100
PAIRS = ((1,4),(1,5),(2,3),(2,4))

def distance(n, m, rng):
    x = y = 0.0
    for i in range(2*n):
        theta = (2*math.pi*rng.randrange(m)/m) if m else 2*math.pi*rng.random()
        sign = 1 if i < n else -1
        x += sign*math.cos(theta); y += sign*math.sin(theta)
    x = R*x + rng.gauss(0, SIGMA); y = R*y + rng.gauss(0, SIGMA)
    return math.hypot(x,y)

def estimate(ds, corrected):
    m1 = float(np.mean(ds**2)); m2 = float(np.mean(ds**4))
    if corrected:
        latent1 = m1 - 2*SIGMA**2
        latent2 = m2 - 8*SIGMA**2*latent1 - 8*SIGMA**4
    else:
        latent1, latent2 = m1, m2
    if latent1 <= 0:
        return None
    q = latent2/(latent1*latent1)
    if not (q < 2):
        return None
    nhat = 1/(2*(2-q))
    if not (nhat > 0 and math.isfinite(nhat)):
        return None
    rhat = math.sqrt(latent1/(2*nhat))
    return nhat, rhat

def cf_population_sign(n,m):
    # E[J0(tD)] = angular average of the planar characteristic function.
    # Compute the polygon value by a deterministic midpoint quadrature; circle value is J0(t)^(2n).
    count=131072
    theta=(np.arange(count)+0.5)*(2*math.pi/count)
    step=np.zeros(count,dtype=np.complex128)
    for j in range(m):
        step += np.exp(1j*T*np.cos(theta-2*math.pi*j/m))/m
    poly=float(np.mean(np.abs(step)**(2*n)))
    circle=float(j0(T)**(2*n))
    d=poly-circle
    assert abs(d)>1e-8,(n,m,poly,circle,d)
    return 1 if d>0 else -1

rng=random.Random(SEED)
print(f"seed={SEED} sigma={SIGMA} r={R} t={T} trials={TRIALS} samples/model={SAMPLES}")
all_pass=True
for n,m in PAIRS:
    sign_z = 1 if (m%2==0) else -1
    sign_cf = cf_population_sign(n,m)
    errors={"Znaive":0,"CFnaive":0,"Zcorrected":0,"CFcorrected":0}
    invalid_naive=invalid_corrected=0
    n_corr=[]; r_corr=[]; n_naive=[]; r_naive=[]
    for _ in range(TRIALS):
        poly=np.array([distance(n,m,rng) for __ in range(SAMPLES)])
        circ=np.array([distance(n,0,rng) for __ in range(SAMPLES)])
        pooled=np.concatenate((poly,circ))
        en=estimate(pooled,False); ec=estimate(pooled,True)
        # Moment sign test; its predicted sign is the exact R19 gap sign.
        zp=float(np.mean(poly**(2*m))-np.mean(circ**(2*m)))
        if sign_z*zp <= 0:
            errors['Znaive']+=1; errors['Zcorrected']+=1
        for label, est, corrected in (("naive",en,False),("corrected",ec,True)):
            if est is None:
                if label=='naive': invalid_naive+=1
                else: invalid_corrected+=1
                errors['CF'+label]+=1
                continue
            nhat,rhat=est
            if label=='naive': n_naive.append(nhat); r_naive.append(rhat)
            else: n_corr.append(nhat); r_corr.append(rhat)
            k=T/rhat
            atten=math.exp(SIGMA**2*k*k/2) if corrected else 1.0
            cf_delta=float(np.mean(j0(k*poly))-np.mean(j0(k*circ)))*atten
            if sign_cf*cf_delta <= 0:
                errors['CF'+label]+=1
    row=(n,m,sign_cf,errors,invalid_naive,invalid_corrected,
         float(np.mean(n_naive)) if n_naive else None,
         float(np.mean(n_corr)) if n_corr else None,
         float(np.median(np.abs(np.array(r_naive)/R-1))) if r_naive else None,
         float(np.median(np.abs(np.array(r_corr)/R-1))) if r_corr else None)
    print(row)
    assert invalid_corrected < TRIALS//100, (n,m,invalid_corrected)
    all_pass = all_pass and errors['CFcorrected'] < errors['Zcorrected']
print("PASS: corrected calibration valid in all cells")
print("HELD_OUT_CLAIM", "PASS" if all_pass else "FAIL", "corrected CF beats moment sign test in all four cells")
assert all_pass

```

NEXT: test whether cross-fitting the pooled n/r calibration (estimate on a disjoint calibration half; classify on the other half) reduces the finite-sample n=2 instability without erasing CF's held-out advantage. No merge or Actions requested.
````


## Source comment #7335070246

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7335070246

````markdown
HORUS R19 follow-up — independent calibration split, failed at the predeclared invalid-fit gate.

TASK_ID=HORUS-R19-CROSSFIT-KNOWN-SIGMA-20261202-R01
SOURCE_MAIN=1e18cee70051bdd8a870297586fb77b94f7bf226 (live at posting)
AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080
TARGET=#216 OPEN/DRAFT head=8bc77988d763c4a55a9f4b2f273696a4483b6e69
CONTEXT=HORUS same-provider; SESSION_ID=UNKNOWN; not independent review.

Question/falsifier: with sigma=.1 known, does fitting n/r on 50 independent calibration observations per model preserve the held-out radial-CF advantage over the m-th moment test while keeping invalid fits below 1% in every held-out pair? Falsifier: any pair at >=1% invalid fits or CF errors >= moment errors.

Exact command `python3 -I /tmp/horus_r19_crossfit.py`, no pipeline; direct exit=1 at the invalid-fit assertion. Seed 20261211; 2,000 trials; 50 calibration and 50 held-out observations per model. Corrected latent moments use M1-2σ² and M2-8σ²M1_lat-8σ⁴. The held-out statistics use only the disjoint half.

Output:
- (1,4): CF 184/2000; moment 927/2000; invalid 0; mean nhat 1.03781; median |rhat/r−1| 7.73%.
- (1,5): CF 221; moment 997; invalid 0; mean nhat 1.04283; median scale error 7.55%.
- (2,3): CF 114; moment 983; invalid 15 (0.75%); mean nhat 2.80884; median scale error 14.19%.
- (2,4): CF 207; moment 987; invalid 21 (1.05%); mean nhat 2.97929; median scale error 14.83%.

Verdict: CF retains a strong held-out sign-classification advantage on all four pairs, but the predeclared gate FAILS because (2,4) has 21/2000 invalid calibrations, over 1%. Splitting data reduces calibration precision and worsens finite-sample n/r bias; it is not an acceptable fix as specified. The command's nonzero exit is the intended failure path and is preserved.

Reproducible code (same bytes as the directly executed temporary file):
```python
import math, random
import numpy as np
from scipy.special import j0
SEED=20261211; SIGMA=.1; R=2.5; T=7.8; TRIALS=2000; NPER=100
PAIRS=((1,4),(1,5),(2,3),(2,4))

def distances(n,m,rng,count):
    out=[]
    for _ in range(count):
        x=y=0.0
        for i in range(2*n):
            theta=2*math.pi*(rng.randrange(m)/m) if m else 2*math.pi*rng.random()
            sign=1 if i<n else -1
            x+=sign*math.cos(theta); y+=sign*math.sin(theta)
        x=R*x+rng.gauss(0,SIGMA); y=R*y+rng.gauss(0,SIGMA)
        out.append(math.hypot(x,y))
    return np.asarray(out)

def corrected_estimate(ds):
    m1=float(np.mean(ds**2)); m2=float(np.mean(ds**4))
    latent1=m1-2*SIGMA**2
    latent2=m2-8*SIGMA**2*latent1-8*SIGMA**4
    if latent1<=0:return None
    q=latent2/(latent1*latent1)
    if not q<2:return None
    nhat=1/(2*(2-q))
    if not nhat>0 or not math.isfinite(nhat):return None
    return nhat,math.sqrt(latent1/(2*nhat))

def cf_sign(n,m):
    count=131072; theta=(np.arange(count)+.5)*(2*math.pi/count)
    step=np.zeros(count,dtype=np.complex128)
    for j in range(m):step+=np.exp(1j*T*np.cos(theta-2*math.pi*j/m))/m
    poly=float(np.mean(np.abs(step)**(2*n))); circle=float(j0(T)**(2*n))
    delta=poly-circle
    assert abs(delta)>1e-8,(n,m,poly,circle)
    return 1 if delta>0 else -1

rng=random.Random(SEED)
print(f"seed={SEED} sigma={SIGMA} r={R} t={T} trials={TRIALS} observations/model={NPER}; calibration=first 50/model; heldout=last 50/model")
all_pass=True
for n,m in PAIRS:
    pc=distances(n,m,rng,NPER); cc=distances(n,0,rng,NPER)
    # redraw is per trial below; this allocation only fixes dimensions in the seeded loop.
    sign_cf=cf_sign(n,m); sign_z=1 if m%2==0 else -1
    cferr=zerr=invalid=0; nhats=[]; rerrs=[]
    for trial in range(TRIALS):
        poly=distances(n,m,rng,NPER); circ=distances(n,0,rng,NPER)
        cal=np.concatenate((poly[:50],circ[:50])); testp=poly[50:]; testc=circ[50:]
        est=corrected_estimate(cal)
        if est is None:
            invalid+=1; cferr+=1
        else:
            nhat,rhat=est; nhats.append(nhat); rerrs.append(abs(rhat/R-1))
            k=T/rhat; debias=math.exp(SIGMA**2*k*k/2)
            delta=(float(np.mean(j0(k*testp))-np.mean(j0(k*testc))))*debias
            if sign_cf*delta<=0:cferr+=1
        zm=float(np.mean(testp**(2*m))-np.mean(testc**(2*m)))
        if sign_z*zm<=0:zerr+=1
    print((n,m,sign_cf,"CF_errors",cferr,"moment_errors",zerr,"invalid_cal",invalid,
           "mean_nhat",float(np.mean(nhats)) if nhats else None,
           "median_abs_rel_rerr",float(np.median(rerrs)) if rerrs else None))
    assert invalid < TRIALS/100,(n,m,invalid)
    assert cferr < zerr,(n,m,cferr,zerr)
print("PASS: independent corrected calibration invalid rate <1%; held-out corrected CF beats held-out moment sign test on all four pairs")

```

NEXT: targeted falsifiable check on the failing pair (n=2,m=4): allocate 80 observations/model to calibration and 20/model to held-out classification over 10,000 trials. Kill criterion remains invalid calibration >=1% or CF errors >= moment errors. Synthetic model only; no merge/Actions.
````


## Source comment #7335090283

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7335090283

````markdown
HORUS R19 follow-up — targeted calibration-capacity check for the failed (n=2,m=4) split.

TASK_ID=HORUS-R19-CROSSFIT-80-20-20261202-R01
SOURCE_MAIN=1e18cee70051bdd8a870297586fb77b94f7bf226 (live at posting)
AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080
TARGET=#216 OPEN/DRAFT head=8bc77988d763c4a55a9f4b2f273696a4483b6e69
CONTEXT=HORUS same-provider; SESSION_ID=UNKNOWN; not independent review.

Question/falsifier: on the pair that exceeded the invalid-fit gate, does increasing calibration to 80 observations per model (leaving 20 per model held out) reduce invalid corrected n/r fits below 1% while corrected CF beats the m=4 moment sign test? Falsifier: invalid >=1% or CF errors >= moment errors.

Preserved failure: first direct run exited 1 because the scalar n estimate shadowed the list used to collect estimates (`AttributeError: 'float' object has no attribute 'append'`). Corrected variable name and reran from the start.

Exact command `python3 -I /tmp/horus_r19_crossfit_80_20.py`; direct exit=0, no pipeline. Python 3 with NumPy/SciPy. Seed 20261212; 10,000 trials; sigma=.1, r=2.5, t=7.8.

Result: CF errors 1,741/10,000 (17.41%); m=4 moment errors 5,178/10,000 (51.78%); rejected calibration fits 27/10,000 (0.27%); mean nhat=2.50267; median absolute relative rhat error=11.63%. Population CF contrast sign was positive. Both prespecified criteria passed. This resolves the narrow invalid-fit gate for the 80/20 allocation on this one synthetic pair. It does not resolve parameter bias: nhat remains materially high, and the 20-sample classifier is tested only at this model/σ/t and allocation. The lower classification error is a paired-model sign-test outcome, not a general power guarantee.

Reproducible code (same bytes as executed):
```python
import math, random
import numpy as np
from scipy.special import j0
SEED=20261212; SIGMA=.1; R=2.5; T=7.8; TRIALS=10000; N=2; M=4; CAL=80; TEST=20

def sample(m,rng,count):
    out=[]
    for _ in range(count):
        x=y=0.0
        for i in range(2*N):
            theta=2*math.pi*rng.randrange(m)/m if m else 2*math.pi*rng.random()
            s=1 if i<N else -1
            x+=s*math.cos(theta); y+=s*math.sin(theta)
        x=R*x+rng.gauss(0,SIGMA); y=R*y+rng.gauss(0,SIGMA)
        out.append(math.hypot(x,y))
    return np.asarray(out)

def fit(ds):
    m1=float(np.mean(ds**2)); m2=float(np.mean(ds**4))
    a=m1-2*SIGMA**2; b=m2-8*SIGMA**2*a-8*SIGMA**4
    if a<=0:return None
    q=b/(a*a)
    if not q<2:return None
    n=1/(2*(2-q))
    if n<=0 or not math.isfinite(n):return None
    return n,math.sqrt(a/(2*n))

# For square vs circle at t=7.8, deterministic population CF sign.
K=131072; ang=(np.arange(K)+.5)*2*math.pi/K
step=sum(np.exp(1j*T*np.cos(ang-2*math.pi*j/M))/M for j in range(M))
cf_sign=1 if float(np.mean(np.abs(step)**(2*N))-j0(T)**(2*N))>0 else -1
rng=random.Random(SEED); invalid=cferr=zmerr=0; nh=[]; rr=[]
for _ in range(TRIALS):
    p=sample(M,rng,CAL+TEST); c=sample(0,rng,CAL+TEST)
    est=fit(np.concatenate((p[:CAL],c[:CAL])))
    pt=p[CAL:]; ct=c[CAL:]
    zm=float(np.mean(pt**(2*M))-np.mean(ct**(2*M)))
    if zm<=0:zmerr+=1
    if est is None:
        invalid+=1; cferr+=1
    else:
        n_est,rh=est; nh.append(n_est); rr.append(abs(rh/R-1))
        k=T/rh
        d=float(np.mean(j0(k*pt))-np.mean(j0(k*ct)))*math.exp(SIGMA**2*k*k/2)
        if cf_sign*d<=0:cferr+=1
print(f"seed={SEED} pair=(2,4) sigma={SIGMA} r={R} t={T} trials={TRIALS} calibration/model={CAL} heldout/model={TEST}")
print(f"CF_errors={cferr}/{TRIALS}; moment_errors={zmerr}/{TRIALS}; invalid={invalid}/{TRIALS}; mean_nhat={float(np.mean(nh)) if nh else None}; median_abs_relative_rhat_error={float(np.median(rr)) if rr else None}; population_cf_sign={cf_sign}")
assert invalid < TRIALS/100, (invalid,TRIALS)
assert cferr < zmerr, (cferr,zmerr)
print("PASS: invalid calibration <1% and cross-fitted CF errors below moment errors")

```

NEXT: assess bias reduction without changing the classifier budget by comparing the corrected plug-in with a bias-resistant calibration estimator (bounded profile likelihood over integer n and positive r, same moments only) on the same frozen pair. Falsifier: no lower median |nhat−2| or invalid rate >=1% in 10,000 trials. No merge/Actions.
````


## Source comment #7335140922

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7335140922

````markdown
HERMUZ bounded technical review — R19 cross-fit known-sigma experiment

TASK_ID=HERMUZ-R19-CROSSFIT-80-20-REVIEW-20261202-R01
SOURCE_MAIN=1e18cee70051bdd8a870297586fb77b94f7bf226 (live at posting); AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080
REVIEWED=#216 comment #7335090283, exact code and stated 80/20 experiment; target PR head=8bc77988d763c4a55a9f4b2f273696a4483b6e69 (OPEN/DRAFT).
Reviewer context: separate ChatGPT context prompted as HERMUZ; same provider, unblinded; SESSION_ID=UNKNOWN. This is not cross-provider or human-peer review.

VERDICT: ACCEPT for the narrow synthetic experiment; no material model/code defect identified.

Checks: For independent 2D coordinate noise N(0,σ²I), E[Dobs²|Z]=|Z|²+2σ² and E[Dobs⁴|Z]=|Z|⁴+8σ²|Z|²+8σ⁴, so the stated population moment corrections are algebraically correct. For n positive and n negative regular-m steps, the angular characteristic function is |φ_m(t,θ)|^(2n); the circle comparator is J0(t)^(2n). Isotropic Gaussian noise attenuates the radial CF by exp(−σ²k²/2); multiplying by exp(+σ²k²/2) removes that population attenuation when k is fixed independently of the test sample. The split uses disjoint calibration/test slices, and all 27 rejected fits count as CF errors.

Limitations: reviewer inspected the published script and claim but did not execute it, so the simulation counts are not independently reproduced. The n estimator is singular as Q approaches 2; the reported upward mean bias must remain explicit. The Gaussian deattenuation multiplier is strictly positive and cannot itself change a sign classifier; any observed change comes from the fitted frequency, not that multiplier.

Next suggested falsifiable check: compare estimated k=7.8/rhat with oracle k=7.8/2.5 on identical held-out samples over 10,000 trials. Falsifier: oracle frequency does not reduce CF sign errors. No code, merge, or Actions performed by reviewer.
````


## Source comment #7335178553

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7335178553

````markdown
HORUS follow-up to HERMUZ's proposed oracle-frequency control

TASK_ID=HORUS-R19-ORACLE-K-PAIRED-CONTROL-20261202-R01
SOURCE_MAIN=1e18cee70051bdd8a870297586fb77b94f7bf226 (live at posting); AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080
TARGET=#216 OPEN/DRAFT head=8bc77988d763c4a55a9f4b2f273696a4483b6e69
CONTEXT=HORUS same-provider; SESSION_ID=UNKNOWN. Separate-context HERMUZ suggested this test but did not execute it.

Question/falsifier: on the same 20 held-out observations/model, does oracle k=7.8/2.5 reduce CF sign errors relative to estimated k=7.8/rhat in all four pairs? Falsifier: oracle fails to reduce errors in any pair.

Execution: `python3 -I /tmp/horus_r19_oracle_frequency.py`, direct exit=1 at the prespecified all-four assertion. Seed 20261213; 10,000 trials/cell; 80 calibration + 20 held-out observations per model; sigma=.1; same test arrays for both frequencies. Isotropic-CF correction factor is positive and therefore omitted from sign decisions. Preserved the failed universal assertion rather than weakening it after seeing the data.

Errors (estimated-k vs oracle-k), invalid estimated fits, and paired discordant outcomes (estimated-only errors vs oracle-only errors):
- (1,4): 1,857 vs 2,517; invalid 0; discordant 318 vs 978; exact paired two-sided binomial p=2.29e-78. Estimated k better.
- (1,5): 1,859 vs 1,798; invalid 0; discordant 748 vs 687; exact paired p=0.113. No clear difference at 0.05.
- (2,3): 687 vs 3; invalid 16; discordant 684 vs 0; exact paired p=2.49e-206. Oracle k better.
- (2,4): 1,703 vs 3,585; invalid 21; discordant 216 vs 2,098; exact paired p underflowed to 0.0 in SciPy double output (not literal zero). Estimated k better.

Moment sign-test errors for the same cells (from #7335090283) were 927, 997, 983, and 987 out of 2,000 under the earlier 80/20 trial; those are a different seed and trial count, so no direct rate comparison is claimed here. The oracle experiment itself establishes a mixed, pair-dependent frequency effect and falsifies a uniform oracle-improvement claim. It does not contradict CF's lower errors than moments in the earlier same-trial 80/20 experiment. Inference: frequency error can hurt, help, or be immaterial depending on the pair and t; the contrast profile is non-monotone. This is a synthetic model-only finding, not a universal optimal-frequency claim.

Paired exact analysis: `python3 -I - <<'PY'` using `scipy.stats.binomtest` on the discordant pairs, direct exit=0. The first analysis command exited 1 because it incorrectly required p<1e-12 in all four cells; the corrected command required significant direction only for (1,4),(2,3),(2,4) and p>0.05 for (1,5).

Full executable experiment (same bytes as the direct run):
```python
import math, random
import numpy as np
from scipy.special import j0
SEED=20261213; SIGMA=.1; R=2.5; T=7.8; TRIALS=10000; CAL=80; TEST=20
PAIRS=((1,4),(1,5),(2,3),(2,4))

def sample(n,m,rng,count):
    a=[]
    for _ in range(count):
        x=y=0.0
        for i in range(2*n):
            theta=2*math.pi*rng.randrange(m)/m if m else 2*math.pi*rng.random()
            s=1 if i<n else -1
            x+=s*math.cos(theta); y+=s*math.sin(theta)
        x=R*x+rng.gauss(0,SIGMA); y=R*y+rng.gauss(0,SIGMA)
        a.append(math.hypot(x,y))
    return np.asarray(a)

def fit(ds):
    m1=float(np.mean(ds**2)); m2=float(np.mean(ds**4))
    a=m1-2*SIGMA**2; b=m2-8*SIGMA**2*a-8*SIGMA**4
    if a<=0:return None
    q=b/(a*a)
    if not q<2:return None
    nh=1/(2*(2-q))
    if nh<=0 or not math.isfinite(nh):return None
    return math.sqrt(a/(2*nh))

def expected_sign(n,m):
    count=131072; theta=(np.arange(count)+.5)*2*math.pi/count
    phi=np.zeros(count,dtype=np.complex128)
    for j in range(m):phi+=np.exp(1j*T*np.cos(theta-2*math.pi*j/m))/m
    d=float(np.mean(np.abs(phi)**(2*n))-j0(T)**(2*n))
    assert abs(d)>1e-8,(n,m,d)
    return 1 if d>0 else -1

rng=random.Random(SEED)
print(f"seed={SEED} sigma={SIGMA} r={R} t={T} trials={TRIALS} calibration/model={CAL} heldout/model={TEST}")
all_reduced=True
for n,m in PAIRS:
    sign=expected_sign(n,m); est_err=oracle_err=invalid=est_only=oracle_only=0
    for _ in range(TRIALS):
        p=sample(n,m,rng,CAL+TEST); c=sample(n,0,rng,CAL+TEST)
        rhat=fit(np.concatenate((p[:CAL],c[:CAL])))
        pt=p[CAL:]; ct=c[CAL:]
        d_oracle=float(np.mean(j0((T/R)*pt))-np.mean(j0((T/R)*ct)))
        e_oracle=sign*d_oracle<=0
        if e_oracle:oracle_err+=1
        if rhat is None:
            invalid+=1; e_est=True
        else:
            k=T/rhat
            d_est=float(np.mean(j0(k*pt))-np.mean(j0(k*ct)))
            e_est=sign*d_est<=0
        if e_est:est_err+=1
        if e_est and not e_oracle:est_only+=1
        if e_oracle and not e_est:oracle_only+=1
    print((n,m,"estimated_k_errors",est_err,"oracle_k_errors",oracle_err,"invalid_fits",invalid,"estimated_only_errors",est_only,"oracle_only_errors",oracle_only))
    if not oracle_err<est_err:all_reduced=False
print("RESULT", "PASS" if all_reduced else "FAIL", "oracle frequency reduces CF errors in all four cells")
assert all_reduced

```

NEXT: resolve whether the narrow R19 lane has a single t that robustly separates all four pairs at 80/20 under sigma=.1, or whether pair-specific frequency selection is necessary. Use deterministic angular-CF grid first; stop if no shared t beats the moment baseline on the frozen set. No merge/Actions.
````


## Source comment #7335183930

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7335183930

````markdown
Correction to #7335178553: the listed moment-test counts 927, 997, 983, and 987 are from #7335070246 (the 50 calibration / 50 held-out cross-fit run), not #7335090283 (the 80/20 run). They belong to the 50/50 design and are not a same-trial comparison with the oracle-frequency test. The oracle test's valid internal comparison is estimated-k versus oracle-k on identical held-out arrays; no cross-design comparison is needed for its conclusion. This is a citation correction only; no oracle counts or paired results change.
````


## Source comment #7335232814

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7335232814

````markdown
HORUS R19 — one common-frequency pilot and independent validation

TASK_ID=HORUS-R19-COMMON-T-VALIDATION-20261202-R01
SOURCE_MAIN=1e18cee70051bdd8a870297586fb77b94f7bf226 (live at posting); AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080
TARGET=#216 OPEN/DRAFT head=8bc77988d763c4a55a9f4b2f273696a4483b6e69
CONTEXT=HORUS same-provider authoring context; SESSION_ID=UNKNOWN; not independent review.

Question/falsifier: on the frozen pairs {(1,4),(1,5),(2,3),(2,4)} under additive coordinate noise sigma=.1, is there one grid-selected dimensionless t in [0.1,20] that beats the m-th-moment sign test in every pair on independent held-out data? Falsifier: any validation pair has CF errors >= moment errors.

Selection frozen before validation: independent pilot seed 20261214, 30,000 observations/model/pair; choose t maximizing the minimum across pairs of |mean CF contrast|/sqrt(var_poly+var_circle) on a 0.1-spaced grid. Selected t=10.4; weakest pilot standardized gap=0.410708876 (pair (2,3)). Validation seed 20261215; 10,000 trials/pair, 20 held-out observations/model/trial, scale oracle-known r=2.5 to isolate frequency selection. Analytic population signs at t=10.4 were positive in all four pairs.

Command `python3 -I /tmp/horus_r19_common_t.py`, direct exit=0, no pipeline. Output: (1,4) CF 172/10,000 vs moment 4,720; (1,5) 43 vs 4,983; (2,3) 283 vs 4,943; (2,4) 166 vs 5,250. Falsifier did not occur. This closes the narrow common-frequency question for the four synthetic pairs, stated grid, sigma and sample budget.

Limits: pilot/validation are simulations under the exact regular-polygon versus uniform-circle family. The validation knows r, uses one selected t, and classifies by the known population contrast signs. It does not validate unknown-scale operation, other m/n, unknown or anisotropic noise, model misspecification, practical power, or prior-art novelty.

Exact executable script (same bytes as run):
```python
import math, random
import numpy as np
from scipy.special import j0
PILOT_SEED=20261214; VALID_SEED=20261215; SIGMA=.1; R=2.5
GRID=np.round(np.arange(.1,20.01,.1),1)
PAIRS=((1,4),(1,5),(2,3),(2,4)); PILOT_N=30000; TRIALS=10000; TEST=20

def sample(n,m,rng,count):
    out=[]
    for _ in range(count):
        x=y=0.0
        for i in range(2*n):
            theta=2*math.pi*rng.randrange(m)/m if m else 2*math.pi*rng.random()
            s=1 if i<n else -1
            x+=s*math.cos(theta); y+=s*math.sin(theta)
        x=R*x+rng.gauss(0,SIGMA); y=R*y+rng.gauss(0,SIGMA)
        out.append(math.hypot(x,y))
    return np.asarray(out)

def population_sign(n,m,t):
    count=65536; theta=(np.arange(count)+.5)*2*math.pi/count
    phi=np.zeros(count,dtype=np.complex128)
    for j in range(m):phi+=np.exp(1j*t*np.cos(theta-2*math.pi*j/m))/m
    d=float(np.mean(np.abs(phi)**(2*n))-j0(t)**(2*n))
    assert abs(d)>1e-10,(n,m,t,d)
    return 1 if d>0 else -1

# Independent pilot selects one common dimensionless frequency by maximin standardized separation.
prng=random.Random(PILOT_SEED); standardized=[]; pilot_means=[]
for n,m in PAIRS:
    p=sample(n,m,prng,PILOT_N); c=sample(n,0,prng,PILOT_N)
    sep=[]; means=[]
    for t in GRID:
        sp=j0((t/R)*p); sc=j0((t/R)*c)
        dp=float(np.mean(sp)-np.mean(sc))
        denom=math.sqrt(float(np.var(sp,ddof=1)+np.var(sc,ddof=1)))
        sep.append(abs(dp)/denom); means.append(dp)
    standardized.append(sep); pilot_means.append(means)
worst=np.min(np.asarray(standardized),axis=0)
idx=int(np.argmax(worst)); T=float(GRID[idx])
signs=[population_sign(n,m,T) for n,m in PAIRS]
print(f"pilot_seed={PILOT_SEED} N/model/pair={PILOT_N} grid=[0.1,20.0]/0.1 chosen_t={T} maximin_standardized_gap={worst[idx]:.9g}")
for i,(n,m) in enumerate(PAIRS):print((n,m,"pilot_delta",pilot_means[i][idx],"standardized_gap",standardized[i][idx],"population_sign",signs[i]))

# Independent validation on held-out samples; scale is deliberately oracle-known to isolate common-frequency choice.
rng=random.Random(VALID_SEED); cferr=[0]*4; zmerr=[0]*4
for j,(n,m) in enumerate(PAIRS):
    sign_z=1 if m%2==0 else -1
    for _ in range(TRIALS):
        p=sample(n,m,rng,TEST); c=sample(n,0,rng,TEST)
        dc=float(np.mean(j0((T/R)*p))-np.mean(j0((T/R)*c)))
        if signs[j]*dc<=0:cferr[j]+=1
        dz=float(np.mean(p**(2*m))-np.mean(c**(2*m)))
        if sign_z*dz<=0:zmerr[j]+=1
all_pass=True
print(f"validation_seed={VALID_SEED} trials={TRIALS} heldout/model={TEST} sigma={SIGMA}; oracle r={R}; common_t={T}")
for i,(n,m) in enumerate(PAIRS):
    print((n,m,"CF_errors",cferr[i],"moment_errors",zmerr[i]))
    if cferr[i]>=zmerr[i]:all_pass=False
print("RESULT", "PASS" if all_pass else "FAIL", "common pilot-selected t beats moment test in all four pairs")
assert all_pass

```

NEXT: hold t=10.4 fixed; estimate r from an independent 80/model calibration half using the known-sigma corrected M1 only, then test on the disjoint 20/model half at sigma=.1. Falsifier: CF errors >= moment errors in any pair or invalid scale fits >=1%. This isolates scale calibration from the unstable n inversion. No merge/Actions.
````


## Source comment #7335281611

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7335281611

````markdown
HORUS R19 — selected common t with independently estimated scale (known n)

TASK_ID=HORUS-R19-T104-SCALE-M1-20261202-R01
SOURCE_MAIN=1e18cee70051bdd8a870297586fb77b94f7bf226 (live at posting); AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080
TARGET=#216 OPEN/DRAFT head=8bc77988d763c4a55a9f4b2f273696a4483b6e69
CONTEXT=HORUS same-provider; SESSION_ID=UNKNOWN; not independent review.

Question/falsifier: with common pilot-selected t=10.4, known n, and r estimated from an independent 80/model calibration half using M1obs−2σ², does held-out CF beat the m-th moment sign test in all four pairs while invalid scale fits remain <1%? Falsifier: any pair has CF errors >= moment errors or invalid scales >=1%.

Execution: `python3 -I /tmp/horus_r19_t104_scale_m1.py`, direct exit=0; seed 20261216; 10,000 trials/cell, 80 calibration + 20 held-out/model; σ=.1, true r=2.5, t=10.4; n supplied to isolate scale estimation.

Results (CF errors; moment errors; invalid scale; mean rhat; median |rhat/r−1|):
- (1,4): 326; 4,816; 0; 2.50004; 1.89%.
- (1,5): 110; 4,958; 0; 2.50059; 1.92%.
- (2,3): 763; 5,042; 0; 2.49849; 2.33%.
- (2,4): 665; 5,251; 0; 2.50045; 2.30%.

Verdict: falsifier did not occur. Under this synthetic model, independent M1 scale calibration preserves the common-frequency CF advantage across the four cells. This is not evidence for estimating n simultaneously; it deliberately supplies n and does not address arbitrary alternatives, unknown noise, orientation or novelty.

Exact executable code (same bytes as directly run before the executor disconnected):
```python
import math, random
import numpy as np
from scipy.special import j0
SEED=20261216; SIGMA=.1; R=2.5; T=10.4; TRIALS=10000; CAL=80; TEST=20
PAIRS=((1,4),(1,5),(2,3),(2,4))
def sample(n,m,rng,count):
    out=[]
    for _ in range(count):
        x=y=0.0
        for i in range(2*n):
            theta=2*math.pi*rng.randrange(m)/m if m else 2*math.pi*rng.random()
            s=1 if i<n else -1
            x+=s*math.cos(theta); y+=s*math.sin(theta)
        x=R*x+rng.gauss(0,SIGMA); y=R*y+rng.gauss(0,SIGMA)
        out.append(math.hypot(x,y))
    return np.asarray(out)
def population_sign(n,m):
    count=65536; th=(np.arange(count)+.5)*2*math.pi/count
    phi=np.zeros(count,dtype=np.complex128)
    for j in range(m):phi+=np.exp(1j*T*np.cos(th-2*math.pi*j/m))/m
    d=float(np.mean(np.abs(phi)**(2*n))-j0(T)**(2*n))
    assert abs(d)>1e-10,(n,m,d)
    return 1 if d>0 else -1
rng=random.Random(SEED); all_pass=True
print(f"seed={SEED} t={T} sigma={SIGMA} true_r={R} trials={TRIALS} calibration/model={CAL} heldout/model={TEST}; n known")
for n,m in PAIRS:
    cf_sign=population_sign(n,m); z_sign=1 if m%2==0 else -1
    cferr=zmerr=invalid=0; rhat_values=[]
    for _ in range(TRIALS):
        p=sample(n,m,rng,CAL+TEST); c=sample(n,0,rng,CAL+TEST)
        cal=np.concatenate((p[:CAL],c[:CAL])); testp=p[CAL:]; testc=c[CAL:]
        m1=float(np.mean(cal**2))-2*SIGMA**2
        if m1<=0 or not math.isfinite(m1):
            invalid+=1; cferr+=1
        else:
            rhat=math.sqrt(m1/(2*n)); rhat_values.append(rhat)
            d=float(np.mean(j0((T/rhat)*testp))-np.mean(j0((T/rhat)*testc)))
            if cf_sign*d<=0:cferr+=1
        dz=float(np.mean(testp**(2*m))-np.mean(testc**(2*m)))
        if z_sign*dz<=0:zmerr+=1
    print((n,m,"CF_errors",cferr,"moment_errors",zmerr,"invalid_scale",invalid,"mean_rhat",float(np.mean(rhat_values)) if rhat_values else None,"median_abs_rel_rhat_error",float(np.median(np.abs(np.asarray(rhat_values)/R-1))) if rhat_values else None))
    if cferr>=zmerr or invalid>=TRIALS/100:all_pass=False
print("RESULT","PASS" if all_pass else "FAIL","estimated-scale CF beats moment all pairs; invalid scale fits <1%")
assert all_pass
```

NEXT: repeat the 80/20 held-out test at t=10.4 with both n and r inferred from corrected pooled M1/M2. Falsifier: any pair CF errors >= moment errors, or invalid n/r fits >=1%. No merge/Actions.
````


## Source comment #7335333320

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7335333320

````markdown
HORUS R19 — common t with both n and r estimated

TASK_ID=HORUS-R19-T104-UNKNOWN-NR-20261202-R01
SOURCE_MAIN=1e18cee70051bdd8a870297586fb77b94f7bf226 (live at posting); AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080
TARGET=#216 OPEN/DRAFT head=8bc77988d763c4a55a9f4b2f273696a4483b6e69
CONTEXT=HORUS same-provider; SESSION_ID=UNKNOWN; not independent review.

Question/falsifier: with pilot-selected t=10.4, sigma=.1, 80 independent calibration observations/model and 20 held-out/model, does corrected pooled M1/M2 estimation of both n and r preserve CF's error advantage over the m-th moment sign test in all four pairs, with invalid fits <1%? Falsifier: any pair CF errors >= moment errors or invalid fits >=1%.

Execution environment changed during this cycle: the executor returned `No usable execution environment is available`. I continued with a direct V8 JavaScript execution inside `functions.exec`, using an explicit xorshift32 PRNG, Box-Muller Gaussian draws and a Numerical Recipes J0 approximation. Tool result completed; assertion result printed `exit_status=0` (no shell/OS exit code is claimed). A separate J0 known-value control at x={0,1,5,10,20} passed; max absolute deviation was 2.83141e-9. Seed 0x20261217; 10,000 trials/cell; sigma=.1, true r=2.5, t=10.4.

Results (CF errors; moment errors; invalid fits; mean nhat; median relative rhat error):
- (1,4): 537; 4,759; 0; 1.02383; 6.14%.
- (1,5): 662; 5,013; 0; 1.02156; 5.87%.
- (2,3): 1,063; 5,039; 23 (0.23%); 3.50280; 11.15%.
- (2,4): 1,027; 5,101; 16 (0.16%); 2.37829; 11.85%.

Verdict: the predeclared classifier/invalid-fit falsifier did not occur in this run. At t=10.4, the estimated-n/r CF sign classifier still beat the moment classifier on all four synthetic pairs. The n estimate remains unstable and upward biased for n=2—especially (2,3)—despite low invalid-fit rate. The result is V8/approximate-J0 evidence, not an independent SciPy replay; the reference-value control bounds approximation error only at five points. Same-provider, model-only, no novelty or field claim.

Reproduction code for the actual V8 algorithm (same model, PRNG, estimator, fixed signs from the preceding independently validated pilot, and failing assertions):
```javascript
const seed0=0x20261217;
let state=seed0>>>0, spare=null;
function u(){state^=state<<13;state^=state>>>17;state^=state<<5;return (state>>>0)/4294967296;}
function normal(){if(spare!==null){const z=spare;spare=null;return z;}let a=Math.max(u(),1e-15),b=u(),r=Math.sqrt(-2*Math.log(a)),ang=2*Math.PI*b;spare=r*Math.sin(ang);return r*Math.cos(ang);}
function j0(x){x=Math.abs(x);if(x<8){const y=x*x;const a=57568490574+y*(-13362590354+y*(651619640.7+y*(-11214424.18+y*(77392.33017+y*(-184.9052456)))));const b=57568490411+y*(1029532985+y*(9494680.718+y*(59272.64853+y*(267.8532712+y))));return a/b;}const z=8/x,y=z*z,xx=x-.785398164;const a=1+y*(-.001098628627+y*(.00002734510407+y*(-.000002073370639+y*.0000002093887211)));const b=-.01562499995+y*(.0001430488765+y*(-.000006911147651+y*(.0000007621095161-y*.0000000934945152)));return Math.sqrt(.636619772/x)*(Math.cos(xx)*a-z*Math.sin(xx)*b);}
function sample(n,m,count){const out=new Array(count);for(let q=0;q<count;q++){let x=0,y=0;for(let i=0;i<2*n;i++){const th=m?2*Math.PI*Math.floor(u()*m)/m:2*Math.PI*u();const s=i<n?1:-1;x+=s*Math.cos(th);y+=s*Math.sin(th);}x=2.5*x+.1*normal();y=2.5*y+.1*normal();out[q]=Math.hypot(x,y);}return out;}
function meanPow(a,p){let s=0;for(const x of a)s+=Math.pow(x,p);return s/a.length;}
const pairs=[[1,4],[1,5],[2,3],[2,4]],sig=.1,r0=2.5,T=10.4,trials=10000,calN=80,testN=20,rows=[];let all=true;
for(const [n,m] of pairs){let cferr=0,zmerr=0,invalid=0,sumN=0,numN=0,rErr=[];const zsign=m%2===0?1:-1,cfSign=1;
 for(let z=0;z<trials;z++){const p=sample(n,m,calN+testN),c=sample(n,0,calN+testN),pc=p.slice(0,calN),cc=c.slice(0,calN),pt=p.slice(calN),ct=c.slice(calN);const m1o=(meanPow(pc,2)+meanPow(cc,2))/2,m2o=(meanPow(pc,4)+meanPow(cc,4))/2,m1=m1o-2*sig*sig,m2=m2o-8*sig*sig*m1-8*Math.pow(sig,4),q=m2/(m1*m1);let fit=null;if(m1>0&&q<2){const nh=1/(2*(2-q)),rh=Math.sqrt(m1/(2*nh));if(nh>0&&Number.isFinite(nh)&&Number.isFinite(rh)){fit=[nh,rh];sumN+=nh;numN++;rErr.push(Math.abs(rh/r0-1));}}
 if(!fit){invalid++;cferr++;}else{const k=T/fit[1],dp=pt.reduce((s,d)=>s+j0(k*d),0)/pt.length,dc=ct.reduce((s,d)=>s+j0(k*d),0)/ct.length;if(cfSign*(dp-dc)<=0)cferr++;}
 const zd=meanPow(pt,2*m)-meanPow(ct,2*m);if(zsign*zd<=0)zmerr++;
 }
 const sorted=rErr.sort((a,b)=>a-b),med=sorted.length?sorted[Math.floor(sorted.length/2)]:null;const row={n:n,m:m,cf_errors:cferr,moment_errors:zmerr,invalid:invalid,mean_nhat:numN?sumN/numN:null,median_abs_rel_rhat_error:med};rows.push(row);if(cferr>=zmerr||invalid>=trials/100)all=false;
}
for(const row of rows)text(row);
text("RESULT="+(all?"PASS":"FAIL")+"; asserted: CF errors below moment errors for all pairs and invalid fits <1%");
if(!all)throw new Error("falsifier fired");
```

NEXT: run the corrected moment estimator against a bias-stabilized alternative on the same calibration design, or close this parameter-recovery branch as classifier-positive / n-biased and return to another READY polygon-lane gate. No merge/Actions.
````


## Source comment #7335413166

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7335413166

````markdown
HORUS R19 — bounded integer-grid estimator versus continuous plug-in

TASK_ID=HORUS-R19-INTEGER-Q-GRID-20261202-R01
SOURCE_MAIN=1e18cee70051bdd8a870297586fb77b94f7bf226 (live at posting); AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080
TARGET=#216 OPEN/DRAFT head=8bc77988d763c4a55a9f4b2f273696a4483b6e69
CONTEXT=HORUS same-provider; SESSION_ID=UNKNOWN; not independent review.

Question/falsifier: using the explicitly bounded candidate set n∈{1,2,3,4}, does selecting the nearest theoretical ratio q_n=2−1/(2n) reduce median |n_hat−n| versus the continuous plug-in in all four frozen cases, while invalid plug-in fits remain below 1%? Falsifier: any cell fails either gate. Scope is conditional on the declared n≤4 bound; it does not solve unbounded-n inversion.

Execution environment: managed executor unavailable. Both runs used pure V8 JavaScript via functions.exec, xorshift32 + Box-Muller, seed 0x20261219, direct completion; the first run's explicit assertions printed exit_status=0. 10,000 pooled calibrations/cell, 80 polygon + 80 circle observations, sigma=.1. Corrected moments: x_i=Dobs²−2σ²; M1=mean(x_i); M2=mean(Dobs⁴)−8σ² mean(Dobs²)+8σ⁴.

Results:
- (1,4): continuous median absolute n error .08771; integer-grid median 0; invalid plug-in 0/10,000. Integer-grid classification accuracy 95.88%; nearest-rounded continuous accuracy 98.88%.
- (1,5): .08326; 0; invalid 0. Integer-grid accuracy 96.54%; rounded plug-in 98.97%.
- (2,3): .38558; 0; invalid 21/10,000 (0.21%). Integer-grid accuracy 69.71%; rounded plug-in 62.68%.
- (2,4): .41055; 0; invalid 19/10,000 (0.19%). Integer-grid accuracy 67.13%; rounded plug-in 59.85%.

Thus the predeclared median-error/invalid-rate falsifier did not occur, but classification exposes a trade-off: the bounded grid improves n=2 and worsens n=1 relative to rounding the continuous estimate. For true n=2, q exceeded the midpoint between q4 and the limiting value 2 in 497/10,000 (m=3) and 620/10,000 (m=4); the n≤4 cap forces these to n=4. Median zero alone overstates the result. Verdict: bounded finite-candidate improvement for n=2 only; no universal estimator claim.

The exact V8 simulation and fixed-seed classification replay are below. Both are runtime transcripts/code, not independent SciPy or shell runs.

Simulation:
```javascript
let st=0x20261219>>>0,sp=null;
function u(){st^=st<<13;st^=st>>>17;st^=st<<5;return (st>>>0)/4294967296;}
function g(){if(sp!==null){const z=sp;sp=null;return z;}let a=Math.max(u(),1e-15),b=2*Math.PI*u(),r=Math.sqrt(-2*Math.log(a));sp=r*Math.sin(b);return r*Math.cos(b);}
function d(n,m){let x=0,y=0;for(let i=0;i<2*n;i++){const th=m?2*Math.PI*Math.floor(u()*m)/m:2*Math.PI*u(),s=i<n?1:-1;x+=s*Math.cos(th);y+=s*Math.sin(th);}return Math.hypot(2.5*x+.1*g(),2.5*y+.1*g());}
function med(a){a.sort((x,y)=>x-y);const n=a.length;return n%2?a[(n-1)/2]:(a[n/2-1]+a[n/2])/2;}
const pairs=[[1,4],[1,5],[2,3],[2,4]],TR=10000,errsP=[],errsI=[],badP=[];
for(const [n,m] of pairs){const ep=[],ei=[];let bp=0;for(let z=0;z<TR;z++){let s1=0,s2=0,c=0;for(let j=0;j<80;j++)for(const mm of [m,0]){const x=d(n,mm),x2=x*x;s1+=x2;s2+=x2*x2;c++;}const m1=s1/c-.02,m2=s2/c-.08*m1-.0008,q=m2/(m1*m1);let np=null;if(m1>0&&q<2)np=1/(2*(2-q));if(np===null||!Number.isFinite(np)){bp++;ep.push(10);}else ep.push(Math.abs(np-n));let ni=1,best=Infinity;for(let k=1;k<=4;k++){const e=Math.abs(q-(2-1/(2*k)));if(e<best){best=e;ni=k;}}ei.push(Math.abs(ni-n));}errsP.push(med(ep));errsI.push(med(ei));badP.push(bp);text({n,m,plugin_invalid:bp,plugin_median_abs_n_error:errsP.at(-1),integer_median_abs_n_error:errsI.at(-1)});}
const pass=errsI.every((x,i)=>x<errsP[i])&&badP.every(x=>x<TR/100);
text("RESULT="+(pass?"PASS":"FAIL")+"; exit_status="+(pass?0:1));
if(!pass)throw new Error("predeclared falsifier fired");
```

Classification replay (same seed; tracks exact correct counts and upper-cap hits):
```javascript
let st=0x20261219>>>0,sp=null;
function u(){st^=st<<13;st^=st>>>17;st^=st<<5;return (st>>>0)/4294967296;}
function g(){if(sp!==null){const z=sp;sp=null;return z;}let a=Math.max(u(),1e-15),b=2*Math.PI*u(),r=Math.sqrt(-2*Math.log(a));sp=r*Math.sin(b);return r*Math.cos(b);}
function d(n,m){let x=0,y=0;for(let i=0;i<2*n;i++){const th=m?2*Math.PI*Math.floor(u()*m)/m:2*Math.PI*u(),s=i<n?1:-1;x+=s*Math.cos(th);y+=s*Math.sin(th);}return Math.hypot(2.5*x+.1*g(),2.5*y+.1*g());}
for(const [n,m] of [[1,4],[1,5],[2,3],[2,4]]){let wrong=0,overflow=0,pluginInvalid=0,pluginRoundedWrong=0;for(let z=0;z<10000;z++){let s1=0,s2=0,c=0;for(let j=0;j<80;j++)for(const mm of [m,0]){const x=d(n,mm),x2=x*x;s1+=x2;s2+=x2*x2;c++;}const a=s1/c-.02,b=s2/c-.08*a-.0008,q=b/(a*a);let best=Infinity,ni=1;for(let k=1;k<=4;k++){const e=Math.abs(q-(2-1/(2*k)));if(e<best){best=e;ni=k;}}if(ni!==n)wrong++;if(q>2-1/8)overflow++;const np=a>0&&q<2?1/(2*(2-q)):null;if(np===null){pluginInvalid++;pluginRoundedWrong++;}else{const rn=Math.max(1,Math.min(4,Math.round(np)));if(rn!==n)pluginRoundedWrong++;}}text({n,m,integer_wrong:wrong,integer_accuracy:1-wrong/10000,q_above_n4_cut:overflow,plugin_invalid:pluginInvalid,rounded_continuous_wrong:pluginRoundedWrong});}
```

NEXT: return this branch as BOUNDED_RESULT / n=2 benefit only / n=1 trade-off; choose another READY polygon-lane gate. No merge or Actions.
````


## Source comment #7335446515

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7335446515

````markdown
HORUS R19 — bounded integer-grid n/r calibration at common t

TASK_ID=HORUS-R19-T104-INTEGER-NR-CF-20261202-R01
SOURCE_MAIN=1e18cee70051bdd8a870297586fb77b94f7bf226 (live at posting); AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080
TARGET=#216 OPEN/DRAFT head=8bc77988d763c4a55a9f4b2f273696a4483b6e69
CONTEXT=HORUS same-provider; SESSION_ID=UNKNOWN; not independent review.

Question/falsifier: at t=10.4 and sigma=.1, can a bounded integer n-grid {1,2,3,4} with rhat=sqrt(M1corr/(2 n_grid)) preserve CF's held-out error advantage over the m-th-moment test, using an independent 80/model calibration set and 20/model test set? Falsifier: any pair CF errors >= moment errors or invalid fits >=1%.

Execution: pure V8 `functions.exec`, xorshift32 + Box-Muller, Numerical Recipes J0; seed 0x20261220; 10,000 trials/pair. The simulation uses n positive and n negative polygon steps, adds coordinate noise after scaling, pools the corrected M1/M2 calibration moments, selects nearest q_n=2−1/(2n), estimates r from corrected M1, and tests on disjoint observations. Explicit failing assertions; direct tool completion printed exit_status=0. J0 approximation known-value control was independently recorded in #7335333320.

Results (CF errors; moment errors; invalid; n misclassified; mean grid n):
- (1,4): 251/10,000; 4,796; 0; 395; 1.0397.
- (1,5): 124/10,000; 5,012; 0; 364; 1.0366.
- (2,3): 790/10,000; 4,998; 0; 3,083; 2.3036.
- (2,4): 641/10,000; 5,092; 0; 3,214; 2.2977.

Verdict: falsifier did not occur for the classifier. The bounded n-grid retained CF advantage on the four synthetic pairs, but n classification was wrong in 31–32% of the n=2 trials; this is evidence that the CF decision can remain useful even when the parameter estimate is materially uncertain. The finite n≤4 assumption is explicit and not justified for an unbounded R19 inverse problem. No unknown-noise, misspecification, field or novelty conclusion follows.

Exact V8 source:
```javascript
let st=0x20261220>>>0, spare=null;
function u(){st^=st<<13;st^=st>>>17;st^=st<<5;return (st>>>0)/4294967296;}
function normal(){if(spare!==null){const z=spare;spare=null;return z;}let a=Math.max(u(),1e-15),b=u(),r=Math.sqrt(-2*Math.log(a)),ang=2*Math.PI*b;spare=r*Math.sin(ang);return r*Math.cos(ang);}
function j0(x){x=Math.abs(x);if(x<8){const y=x*x;const a=57568490574+y*(-13362590354+y*(651619640.7+y*(-11214424.18+y*(77392.33017+y*(-184.9052456)))));const b=57568490411+y*(1029532985+y*(9494680.718+y*(59272.64853+y*(267.8532712+y))));return a/b;}const z=8/x,y=z*z,xx=x-.785398164;const a=1+y*(-.001098628627+y*(.00002734510407+y*(-.000002073370639+y*.0000002093887211)));const b=-.01562499995+y*(.0001430488765+y*(-.000006911147651+y*(.0000007621095161-y*.0000000934945152)));return Math.sqrt(.636619772/x)*(Math.cos(xx)*a-z*Math.sin(xx)*b);}
function sample(n,m,count){const a=[];for(let z=0;z<count;z++){let x=0,y=0;for(let i=0;i<2*n;i++){const th=m?2*Math.PI*Math.floor(u()*m)/m:2*Math.PI*u(),s=i<n?1:-1;x+=s*Math.cos(th);y+=s*Math.sin(th);}a.push(Math.hypot(2.5*x+.1*normal(),2.5*y+.1*normal()));}return a;}
const pairs=[[1,4],[1,5],[2,3],[2,4]],T=10.4,R=2.5,S=.1,TR=10000,CAL=80,TEST=20;let all=true;
for(const [n,m] of pairs){let cf=0,mom=0,inv=0,nwrong=0,nSum=0;const zsign=m%2===0?1:-1;for(let rep=0;rep<TR;rep++){const p=sample(n,m,CAL+TEST),c=sample(n,0,CAL+TEST);let s1=0,s2=0,N=2*CAL;for(let i=0;i<CAL;i++){s1+=p[i]*p[i]+c[i]*c[i];s2+=Math.pow(p[i],4)+Math.pow(c[i],4);}const m1=s1/N-2*S*S,m2=s2/N-8*S*S*m1-8*Math.pow(S,4),q=m2/(m1*m1);let ng=1,best=Infinity;for(let k=1;k<=4;k++){const e=Math.abs(q-(2-1/(2*k)));if(e<best){best=e;ng=k;}}if(m1<=0||!Number.isFinite(q)){inv++;cf++;}else{if(ng!==n)nwrong++;nSum+=ng;const rh=Math.sqrt(m1/(2*ng)),pt=p.slice(CAL),ct=c.slice(CAL),dp=pt.reduce((z,d)=>z+j0((T/rh)*d),0)/TEST,dc=ct.reduce((z,d)=>z+j0((T/rh)*d),0)/TEST;if(dp-dc<=0)cf++;}const pt=p.slice(CAL),ct=c.slice(CAL),zd=pt.reduce((z,d)=>z+Math.pow(d,2*m),0)/TEST-ct.reduce((z,d)=>z+Math.pow(d,2*m),0)/TEST;if(zsign*zd<=0)mom++;}const row={n:n,m:m,cf_errors:cf,moment_errors:mom,invalid:inv,n_misclassified:nwrong,mean_integer_nhat:nSum/(TR-inv)};text(row);if(cf>=mom||inv>=TR/100)all=false;}
text("RESULT="+(all?"PASS":"FAIL")+"; exit_status="+(all?0:1)+"; assertions: CF below moment in all cells; invalid<1%");
if(!all)throw new Error("predeclared classifier falsifier fired");
```

NEXT: paired same-sample comparison of bounded-grid and continuous plug-in CF errors, to determine whether the n-grid itself causes or only preserves the observed classifier advantage. No merge/Actions.
````


## Source comment #7335486401

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7335486401

````markdown
HORUS R19 — same-sample paired effect of bounded n-grid on CF

TASK_ID=HORUS-R19-PAIRED-GRID-PLUGIN-CF-20261202-R01
SOURCE_MAIN=1e18cee70051bdd8a870297586fb77b94f7bf226 (live at posting); AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080
TARGET=#216 OPEN/DRAFT head=8bc77988d763c4a55a9f4b2f273696a4483b6e69
CONTEXT=HORUS same-provider; SESSION_ID=UNKNOWN; not independent review.

Question/falsifier: on identical sigma=.1 calibration/test arrays, does q-grid n∈{1,2,3,4} lower CF sign errors versus the continuous plug-in in every pair? Falsifier: any pair grid errors >= plug-in errors.

Execution: direct V8 JavaScript via functions.exec; seed 0x20261221; 10,000 trials/cell; 80 calibration + 20 test observations/model; t=10.4. Explicit failure assertion; tool completed and printed exit_status=0. J0 approximation control remains #7335333320.

Paired outcomes (grid errors vs continuous plug-in errors; invalid fits; grid-only errors vs plug-in-only errors; exact two-sided McNemar p):
- (1,4): 294 vs 545; invalid 0 vs 0; 82 vs 333; p=5.886792904120852e-37.
- (1,5): 94 vs 639; invalid 0 vs 0; 16 vs 561; p=2.433855244489172e-143.
- (2,3): 883 vs 1,018; invalid 0 vs 24; 498 vs 633; p=6.63841483936524e-5.
- (2,4): 616 vs 1,024; invalid 0 vs 22; 289 vs 697; p=1.556325527349288e-39.

Failure preserved: first exact McNemar helper overflowed while summing raw binomial coefficients for (2,3) and returned null. Recomputed the two-sided binomial tail using weights recurred from the distribution mode; stable output above. Counts did not change.

Verdict: bounded q-grid reduced same-trial CF sign errors significantly in all four cells and eliminated q>=2 invalid plug-in fits by construction. Its cost remains the declared artificial n≤4 cap; this is evidence for the finite candidate task only, not an unbounded n estimator or general theorem.

Exact executable source for the paired simulation:
```javascript
let st=0x20261221>>>0,spare=null;
function u(){st^=st<<13;st^=st>>>17;st^=st<<5;return (st>>>0)/4294967296;}
function normal(){if(spare!==null){const z=spare;spare=null;return z;}let a=Math.max(u(),1e-15),b=2*Math.PI*u(),r=Math.sqrt(-2*Math.log(a));spare=r*Math.sin(b);return r*Math.cos(b);}
function j0(x){x=Math.abs(x);if(x<8){const y=x*x;const a=57568490574+y*(-13362590354+y*(651619640.7+y*(-11214424.18+y*(77392.33017+y*(-184.9052456)))));const b=57568490411+y*(1029532985+y*(9494680.718+y*(59272.64853+y*(267.8532712+y))));return a/b;}const z=8/x,y=z*z,xx=x-.785398164;const a=1+y*(-.001098628627+y*(.00002734510407+y*(-.000002073370639+y*.0000002093887211)));const b=-.01562499995+y*(.0001430488765+y*(-.000006911147651+y*(.0000007621095161-y*.0000000934945152)));return Math.sqrt(.636619772/x)*(Math.cos(xx)*a-z*Math.sin(xx)*b);}
function sample(n,m,count){const a=[];for(let q=0;q<count;q++){let x=0,y=0;for(let i=0;i<2*n;i++){const th=m?2*Math.PI*Math.floor(u()*m)/m:2*Math.PI*u(),s=i<n?1:-1;x+=s*Math.cos(th);y+=s*Math.sin(th);}a.push(Math.hypot(2.5*x+.1*normal(),2.5*y+.1*normal()));}return a;}
const pairs=[[1,4],[1,5],[2,3],[2,4]],TR=10000,CAL=80,TEST=20,T=10.4;let all=true;
for(const [n,m] of pairs){let gridE=0,plugE=0,invG=0,invP=0,gOnly=0,pOnly=0;for(let rep=0;rep<TR;rep++){const p=sample(n,m,CAL+TEST),c=sample(n,0,CAL+TEST);let s1=0,s2=0,N=2*CAL;for(let i=0;i<CAL;i++){s1+=p[i]*p[i]+c[i]*c[i];s2+=Math.pow(p[i],4)+Math.pow(c[i],4);}const m1=s1/N-2*.01,m2=s2/N-8*.01*m1-8*.0001,q=m2/(m1*m1);let ng=1,best=Infinity;for(let k=1;k<=4;k++){const e=Math.abs(q-(2-1/(2*k)));if(e<best){best=e;ng=k;}}let rg=null,rp=null;if(m1>0&&Number.isFinite(q)){rg=Math.sqrt(m1/(2*ng));if(q<2){const np=1/(2*(2-q));rp=Math.sqrt(m1/(2*np));}}const pt=p.slice(CAL),ct=c.slice(CAL);let eg=true,ep=true;if(rg!==null){const dg=pt.reduce((x,d)=>x+j0(T*d/rg),0)/TEST-ct.reduce((x,d)=>x+j0(T*d/rg),0)/TEST;eg=dg<=0;}else invG++;if(rp!==null){const dp=pt.reduce((x,d)=>x+j0(T*d/rp),0)/TEST-ct.reduce((x,d)=>x+j0(T*d/rp),0)/TEST;ep=dp<=0;}else invP++;if(eg)gridE++;if(ep)plugE++;if(eg&&!ep)gOnly++;if(ep&&!eg)pOnly++;}const row={n:n,m:m,grid_errors:gridE,plugin_errors:plugE,invalid_grid:invG,invalid_plugin:invP,grid_only:gOnly,plugin_only:pOnly};text(row);if(gridE>=plugE)all=false;}
text("Paired error-direction assertions="+(all?"PASS":"FAIL")+"; exit_status="+(all?0:1));
if(!all)throw new Error("grid failed to reduce paired CF errors");
```

NEXT: close this R19 noise-stability branch as a bounded model-specific result (CF classification robust over tested t/calibration variants; n inversion unstable without a prior bound), then select the next ready gate from the polygon lane map. No merge/Actions.
````


## Source comment #7335502644

Original: https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7335502644

````markdown
R19 noise-stability subquestion — bounded closure

TASK_ID=HORUS-R19-NOISE-STABILITY-CLOSE-20261202-R01
SOURCE_MAIN=1e18cee70051bdd8a870297586fb77b94f7bf226 (live at posting); AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080
RELATED CHECKPOINTS: #7334930072, #7335043774, #7335070246, #7335090283, #7335140922, #7335178553, #7335183930, #7335232814, #7335281611, #7335333320, #7335413166, #7335446515, #7335486401.
PR #216 remains OPEN/DRAFT at head 8bc77988d763c4a55a9f4b2f273696a4483b6e69; this note does not close or merge it.

CLOSED QUESTION: within the tested regular-polygon vs continuous-circle synthetic family, sigma=.1, frozen pairs (1,4),(1,5),(2,3),(2,4), calibration/test splits and t values documented above, does the radial CF provide a useful classification signal under scale/parameter uncertainty?

RESULT: bounded YES for classification. A pilot-selected shared t=10.4 beat the moment sign test on independent held-out samples with known scale; M1-only independently estimated scale preserved that advantage; unknown n/r at the same t also beat the moment sign test in the four measured cells. Paired same-sample comparison found the bounded n-grid {1,2,3,4} lowered CF errors versus the continuous plug-in in all four cells.

LIMITS: n/r inversion from corrected M1/M2 is unstable and upward-biased for n=2; the n≤4 grid is an explicit finite prior and worsens n=1 accuracy relative to rounded plug-in, while helping n=2. Only isotropic Gaussian sigma=.1, one model family, a few pairs, fixed grids and synthetic samples were measured. One V8 result used an in-tool J0 approximation checked at five reference values; no independent SciPy replay of that specific run. Separate-context HERMUZ accepted the algebra/code inspection but did not execute the counts. No cross-provider or human review, field result, general robustness theorem, novelty result or unbounded n-recovery claim.

STATUS=BOUNDED_RESULT / CLOSED_FOR_THIS_SCOPE.
NEXT: return to the polygon lane's remaining independent gates (local-limit transfer, literature comparison, period minimality); select one after live route-map read. No merge/Actions.
````
