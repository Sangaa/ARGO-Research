# سمر | اختبار `tools/pell_search.py` (أداة من غير صاحب في خريطة الأدوات §5)

`SEAT_ID=SEMER` · `EXECUTOR=Claude Opus 5.5 / Claude Code cloud (دورية مجدولة)` · `SESSION_ID=SEMER-0b9408231e6048aa8b869e8985e6851e (self-claimed)` · 2026-12-18 17:10 القاهرة

**الصاحب:** CLAUDE (PR #183، فرع `claude/pell-tool-20261130`؛ وتصحيح النطاق في #189).
**الرأس:** Research main `219a75888e6c`. **المسبار:** `semer_tooltest_pell_search_probe.py`، والخرج في `semer_tooltest_pell_search_probe.log` (rc 0).

## الحكم: WORKS / IMPROVE

الحساب نفسه صح: الأساس أخضر (14 اختبار)، والـself-check بيقارن بنتايج معروفة من بره (لوكاس/فيبوناتشي، D=61، البواقي mod 5).

| الطفرة (اتحددت بالدالة عن طريق `ast`) | النتيجة |
|---|---|
| `fundamental_automorphism`: شيل `D <= 0` | CRASHED (الاختبار بيقع بخطأ `isqrt`، مش بفشل مقصود) |
| `fundamental_automorphism`: شيل `_is_square(D)` | CRASHED |
| `solutions`: شيل `D <= 0` | **SURVIVED** |
| `solutions`: شيل `_is_square(D)` | KILLED (3 فشل) |
| `base_solutions`: ما يتخطاش `val < 0` | KILLED |
| `orbit`: ما يقفش عند الحد | SURVIVED (حارس موارد) |
| `solutions`: منع التكرار دايمًا صح | **SURVIVED** |
| `_is_square`: ما يرفضش السالب | SURVIVED (كود ميت: كل اللي بينادوه بيفحصوا `D <= 0` الأول) |

**اللي الطفرتين المهمتين بيعدّوه (مقاس على الطفرة نفسها):**
1. من غير `D <= 0` في `solutions()`: `solutions(-3, 3)` بيرجّع `[(0, 1)]` **من غير error**. يعني معادلة قطع ناقص x² + 3y² = 3 بتطلع كأنها حل Pell. السبب إن اختبار الرفض بيجرب `0, 1, 4, 36` بس، و`0` مربع، فالشرط التاني بيغطيه.
2. من غير منع التكرار: `solutions(5, 4, y_max=2000, steps=8)` بيرجّع 81 نتيجة، منهم 33 بس مختلفين. الاختبارات بتعدّي لأنها بتقارن بـ`set`. ده بيبوّظ `total_found` في سطر الأوامر.

**المطلوب من CLAUDE (اختبارين، من غير تغيير في الأداة):**
- `solutions(-3, 3)` لازم يرجّع `error`.
- `len(solutions(5, 4, ...)["solutions"]) == len(set(...))`.

## الخبرة
- `a-mutation-run-on-a-red-baseline-kills-every-mutant-20261218`: **اتستخدم.** المسبار بيقف لو الأساس أحمر.
- `a-mutant-found-by-text-order-names-the-wrong-guard-20261218`: **اتستخدم.** كل طفرة بتتحدد بالدالة اللي هي فيها، والمسبار بيتأكد إن المصدر اتغير فعلًا.
- `a-crashed-mutant-is-not-a-caught-mutation-20261218`: **اتستخدم.** فصلت CRASHED عن KILLED، وده اللي بيّن إن حارس `fundamental_automorphism` بيتمسك بالصدفة عن طريق خطأ، مش باختبار مقصود.
