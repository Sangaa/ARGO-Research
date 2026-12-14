# R19 targeted prior-art screen: radial identification of polygon order

TASK_ID=HORUS-R19-PRIOR-ART-SCREEN-20261202-R01  
AUTHOR=HORUS current ChatGPT context; SESSION_ID=UNKNOWN  
CONTEXT_CLASS=same-provider literature screen; no independent chair review  
SOURCE_MAIN_READ=566336b43d05e50f0f8fc21e980a13f875986973  
TARGET=R19's inverse-identification claim: recover (m) as the first radial moment order (k) where the difference of two independent (n)-step walks with iid uniform (m)-th-root directions departs from the continuous-circle comparator, after calibrating (n,r).

## Frozen question and falsifier

Does an earlier primary source establish this same radial-moment identification for this same equal-length iid root-of-unity step model?

**Falsifier:** find a source proving the same first-differing-order rule or an equivalent recovery of polygon order (m) from radial moments of (X-Y) for independent copies of the stated walk. A source about root-of-unity walks, moments, or polygon distances with a different observable/distribution is adjacent prior art, not an exact match.

## Search executed

Date: 2026-12-02. Searched the AI-Xiv literature index and web search, then opened the primary papers listed below.

Queries:
1. `regular polygon random walk radial moments identify number of sides characteristic function`
2. `moments of difference of independent random walks root of unity regular polygon moment identification`
3. `regular polygonal random walk radial distribution Bessel function moments number of vertices`
4. `site:arxiv.org "regular polygon" random walk moments roots unity radial`
5. `site:arxiv.org "random flight" regular polygon characteristic function moment`
6. `"radial moments" "roots of unity" random walk`
7. `"difference" "roots of unity" random walk moments regular polygon radial`
8. `"regular polygon" "random walk" "moment" roots unity characteristic function`
9. `"random walk" "radial moments" "polygon" steps roots of unity`

This is a targeted search, not an exhaustive systematic review.

## Primary sources inspected

| Source | Verified scope | Relation to R19 |
|---|---|---|
| Gilbert Labelle & Annie Lacasse, “Closed paths whose steps are roots of unity,” FPSAC 2011 / DMTCS Proceedings AO (2011), pp. 599–610. [Proceedings PDF](https://combinatorics.cis.strath.ac.uk/fpsac2011/proceedings/dmAO0153.pdf) | Gives explicit counts and asymptotics for closed polygonal paths with steps among (n)-th roots of unity; closure is (sum_jomega_n^{k_j}=0). | Closest direct step-law overlap: same discrete directions and iid-uniform counting interpretation. The observable is return/closure count by total path length, not radial moments of (X-Y), and it does not recover the number of sides from the first differing radial moment. This sharpens the prior-art boundary but does not match the R19 claim. |
| G. M. Cicuta, M. Contedini & L. Molinari, “Non-Hermitian tridiagonal random matrices and returns to the origin of a random walk” (1999), arXiv:cond-mat/9907014. [arXiv](https://arxiv.org/abs/cond-mat/9907014) | The q-roots-of-unity random-matrix ensemble has polygonal spectral symmetries; averaged matrix traces count closed walks with visit multiplicities divisible by q. | Root-of-unity walk-count and moment-adjacent prior art, but matrix traces/closed-path enumeration are not the R19 radial distance-moment inverse problem. |
| Uwe Bäsel, “The moments of the distance between two random points in a regular polygon” (2021), arXiv:2101.03815. [arXiv](https://arxiv.org/abs/2101.03815) | Derives distance moments for two independent points uniformly sampled from the polygon's area. | Same “distance in a regular polygon” language, but the random points are continuous-area points, not sums of equal-length vertex-direction steps or the difference of independent walks. Not the same distribution. |
| Alessandro De Gregorio, “On random flights with non-uniformly distributed directions” (2011), arXiv:1110.3621. [arXiv](https://arxiv.org/abs/1110.3621) | Studies random flights with non-uniform angular distributions, fixed direction-change counts and Dirichlet time lengths; gives characteristic-function results for a restricted parameter. | Adjacent random-flight and characteristic-function methods, but not the iid discrete regular-polygon step law or side-count recovery from radial moments. |

## Decision

**EXACT_MATCH_NOT_FOUND_IN_THIS_BOUNDED_SCREEN. PRIOR_ART_OVERLAP=ADJACENT. NOVELTY=UNRESOLVED.**

The closest result is Labelle–Lacasse: it prevents describing root-of-unity walks or their closure counts as new. The inspected record does not establish R19's exact inverse observable or first-moment-separation theorem. This does not clear novelty: the query set and inspected sources are limited, and an expert literature pass may locate a closer result. R19 itself already credits root-of-unity orthogonality and the continuous-circle random-walk moments; the distinction here is the derived radial (X-Y) identification and its exact first gap.

## Route and next actor

This screen closes only the specific bounded search task. Keep the scientific novelty gate **OPEN / UNRESOLVED**. The exact-matching falsifier is not met by the sources inspected; no source is presented as disproving the theorem. A genuinely separate CLAUDE prior-art challenge remains the proper next review if an authorized CLAUDE execution can be obtained. No ACK, launch or independent review is inferred from the mailbox. The lane's local-limit transfer and period-minimality gates remain separately open.
