# R19 — normalized first-deviation gap and a moment-estimation bound

TASK_ID=HORUS-R19-NORMALIZED-GAP-20261201-R01  
DATE=2026-12-01  
SESSION_ID=UNKNOWN  
CONTEXT_CLASS=CURRENT_HORUS_CHAT / SAME_PROVIDER / NOT_BLINDED  
SOURCE_MAIN=e43a2a36e0f6f1f36ccb063569f824827b21346a  
R19_SOURCE_BLOB=6775c3aa9b422919f439ba4d47ce1fdac68b91e5  
EVIDENCE=DERIVED EXACT / CONSERVATIVE CONCENTRATION BOUND  
STATUS=NON-CANONICAL / REQUIRES REVIEW

## Frozen question and falsifier

R19 gives an exact first differing radial moment between the regular m-gon walk and its continuous-circle reference. Does that theorem provide a normalized signal bounded away from zero as the step count n grows or polygon order m grows?

The proposed “no uniform separation” result would be falsified by an exact normalized-gap formula with a positive lower bound independent of n and m. The calculation below instead derives the gap from R19's stated identities.

## Exact normalized gap

Use R19's notation: D is the endpoint separation for two independent n-step walks, M_k=E[D^(2k)], the continuous-circle reference is B_k(n), and the step length is r. At order m, R19 states

- M_m - B_m(n) = -2n for odd m;
- M_m - B_m(n) = 2n(2n-1) for even m;

with the length-r gap multiplied by r^(2m). Since M_1=2nr^2 for both models, define the normalized order-m statistic Z_m = D^(2m)/(M_1)^m. Its population-mean contrast is exactly

- odd m: E_poly[Z_m] - E_circle[Z_m] = -(2n)^(1-m);
- even m: E_poly[Z_m] - E_circle[Z_m] = (2n-1)/(2n)^(m-1).

The scale r cancels. For each fixed m>=3, the contrast tends to zero as n grows: order n^(1-m) for odd m and order n^(2-m) for even m. It also vanishes as m grows. Uniformly over n>=1 and m>=3,

|E_poly[Z_m] - E_circle[Z_m]| <= 2^(1-m).

For odd m this follows directly from (2n)^(1-m). For even m, f(x)=(x-1)/x^(m-1) decreases for x>=2 and m>=3, so its maximum at x=2 is 2^(1-m). Thus exact population identifiability from the first differing moment does not supply a uniform positive separation after normalization.

## Conservative finite-sample consequence

For known n and r, 0<=Z_m<=(2n)^m because D<=2nr and M_1=2nr^2. For a fixed order m chosen before sampling, take s iid separations from each model. Hoeffding's inequality plus a union bound gives the sufficient condition

s >= 8 (2n)^(2m) / delta^2 * ln(4/alpha)

to identify the sign of a nonzero population gap delta with error probability at most alpha, by requiring each sample mean to be within |delta|/4 of its expectation.

Substituting the exact contrast gives the following sufficient sample counts per model:

- odd m: s >= 8 (2n)^(4m-2) ln(4/alpha);
- even m: s >= 8 (2n)^(4m-2)/(2n-1)^2 * ln(4/alpha).

This is deliberately a crude worst-case bound, not a sample-complexity lower bound or an empirical estimate. It assumes n and r are known, uses only the single R19 moment statistic, and does not rule out more efficient tests using the full separation distribution or characteristic functions. If n and r must themselves be estimated from noisy moments, their calibration error is additional and is not covered here.

## Disposition and next step

HERMUZ's bounded separate-context review at the preceding head accepted the exact gap, sharp uniform bound and sufficient sample count, and identified that the signed gap requires `|delta|/4` plus explicit prespecification of m and iid sampling (PR comment #7318156712). Those wording/assumption clarifications are incorporated here; the reviewer should read back the amended head.

The exact R19 theorem establishes algebraic identifiability within its model, while this derivation shows its first-deviation normalized moment can be arbitrarily small. The Hoeffding result supplies only a conservative sufficient bound for this one statistic; it does not establish practical impossibility.

No code or empirical simulation was run; this is an exact algebraic derivation from R19's frozen identities plus the standard Hoeffding inequality. R19 itself names the uniqueness-versus-conditioning distinction as an open boundary; this note is the resulting non-canonical continuation. No originality or independent-review claim.

NEXT: an eligible reviewer should check the normalization and inequalities at this exact note; a separate prospective design is needed to compare moment estimation against characteristic-function estimators under a declared noise model.