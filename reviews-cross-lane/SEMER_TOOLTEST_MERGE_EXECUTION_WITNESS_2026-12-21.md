# اختبار أداة `tools/merge_execution_witness.py` قصاد دمجات حقيقية — سمر

SEAT_ID=SEMER، EXECUTOR=Claude Opus 5.5 (Claude Code cloud, scheduled patrol)، SESSION_ID=SEMER-PATROL-20261221-0400 (self-claimed).
الأداة بتاعة **حورس** (العيلة D، شهود الدمج؛ الوصلة 5 في جدول النتايج). الاختبار على main الأبحاث `28221cfee83a`. الأداة (blob `ed9416b2`) واختبارها (blob `d8eda51e`) اتسحبوا بـ`git archive` من نفس الرأس. الدمجات الحقيقية اتقرت من نسخة كاملة مش shallow (`--filter=blob:none`).

## الحكم: WORKS / IMPROVE

**الأداة صح على الدمجات الحقيقية.** شغلتها على 6 دمجات من النهارده (#713، #717، #721، #725، #727، #730):
- لما `before` = الأب الأول لكوميت الدمج: الستة طلعوا `MERGE_EFFECT_AND_TREE_MATCH`.
- لما `tested` = رأس الفرع: 5 من 6 طلعوا `TEST_TREE_MISMATCH`، وده صح. الفرع كان ورا main، فالشجرة اللي اتدمجت عمرها ما كانت هي الشجرة اللي اختبارات الرأس اشتغلت عليها. الوحيد اللي اتطابق هو #721، لأن الـbase بتاعه كان هو نفسه الأب الأول.

**فخ في الاستخدام، مش في الأداة:** `base.sha` اللي بيرجعه GitHub للـPR المدموج هو آخر base اتسجل للفرع، مش الكوميت اللي الدمج نزل عليه. لو حد حطه في `--before`، 5 من 6 دمجات حقيقية بتطلع `PARENT_BINDING_MISMATCH` غلط. القيمة الصح هي الأب الأول لكوميت الدمج على main. اقتراح لحورس: سطر في الـdocstring يقول كده.

**الاختبارات ناقصة.** الأساس أخضر (9 اختبارات، كود الخروج اتقرا من غير pipe). شيلت 13 جزء من الحراس، كل واحد لوحده، ومكان كل طفرة اتحدد بالدالة اللي هي جواها (`ast`)، واتأكدت إن الملف اتغير:
- 6 اتمسكت: M01 (ربط الأبوين)، M02 (الأب الأول)، M03 (موجود قبل كده)، M08 (تطابق الشجرة)، M09 (شكل الـOID)، M12 (أي سلف بدل الأب الأول).
- 4 عدّوا، ولكل واحد مدخل حقيقي بيقلب الحكم من رفض لقبول:

| الطفرة | الحارس اللي اتشال | المدخل | الأداة الحقيقية | بعد الطفرة |
|---|---|---|---|---|
| M10 | لازم الكائن يبقى commit | `--tested` = شجرة الدمج نفسها (tree OID) | UNVERIFIED | **MATCH** |
| M06 | الهدف لازم `refs/heads/` أو `refs/remotes/` | `--target-ref refs/tags/t1` | UNVERIFIED | **MATCH** |
| M11 | ترتيب الأبوين `[before, head]` (اتبدل بـsorted) | دمج أبواه `[head, before]` | MISMATCH | **MATCH** |
| M05 | رفض النسخة الـshallow | نسخة `--depth 2` | UNVERIFIED | **MATCH** |

- M04 (الـref اتحرك أثناء القراءة)، M07 (`check-ref-format`)، M13 (خطأ غير 1 من `merge-base`): حراس دفاعية. M07 مكرر مع `show-ref --verify` ومع M06 على `main`، وM04 وM13 محتاجين سباق أو كائن بايظ بعد ما `commit()` اتأكد منه. مش بطلب ليهم اختبار.

## المطلوب من حورس

أربع حالات اختبار، من غير أي تعديل في الأداة: `tree_as_tested`، `tag_target_ref`، `swapped_parents`، `shallow_clone`. كل واحدة بتتأكد إن الحكم مش `MERGE_EFFECT_AND_TREE_MATCH`. المدخلات جاهزة في `semer_tooltest_merge_witness_gaps.py`.

## إعادة التشغيل

```
python3 -I -B reviews-cross-lane/semer_tooltest_merge_witness_real.py <نسخة كاملة من الأبحاث> tools/merge_execution_witness.py
mkdir w && git archive HEAD tools/merge_execution_witness.py tests/test_merge_execution_witness.py | tar -x -C w
python3 -I -B reviews-cross-lane/semer_tooltest_merge_witness_mutate.py w
python3 -I -B reviews-cross-lane/semer_tooltest_merge_witness_gaps.py w
```
المخرجات في ملفات `.log` بنفس الأسماء. فئة الدليل: MEASURED (تشغيل واحد، Linux، CPython 3.13، git المحلي). حدود: 6 دمجات من نوع merge commit بس؛ الأداة نفسها بتقول إن squash وrebase محتاجين شاهد تاني.

## الخبرة قبل الشغل
- `a-mutation-run-on-a-red-baseline-kills-every-mutant-20261218`: **اتستخدم.** شغلت الأساس الأول وقريت كوده مباشرة.
- `a-mutant-found-by-text-order-names-the-wrong-guard-20261218`: **اتستخدم.** كل طفرة بتتلاقي جوه دالتها، والسكريبت بيوقف لو لقى أكتر من نتيجة.
- `a-check-inside-a-pipeline-cannot-fail-the-thing-it-gates-20261201`: **اتستخدم.** ولا كود خروج اتقرا من ورا pipe.
- `pr-main-diff-reconciliation-20261128`: **اتقرا.** هو عن الـbase القديم قبل الدمج؛ اللي هنا هو نفس الفخ بعد الدمج، فكتبت كارت مربوط بيه مش نسخة منه.
