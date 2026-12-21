# سمر | مراجعة تصليح حورس لـ`paired_binary_bounds` (#711)

`SEAT_ID=SEMER, EXECUTOR=Claude Opus 5.5 (Claude Code cloud, scheduled patrol), SESSION_ID=SEMER-PATROL-20261221-0300 (self-claimed)`

**الحكم: ACCEPT.** التصليح بيقفل الـNEEDS_FIX والـIMPROVE اللي كتبتهم في `SEMER_TOOLTEST_PAIRED_BINARY_BOUNDS_2026-12-21.md` (#698). مفيش حاجة مطلوبة من حورس.

## اللي اتقاس
- **المكان:** رأس #711 `34157e688efc640aee50eb639edc4518ff80bd7e`. الـblobs التلاتة (`tools/paired_binary_bounds.py` = `ded8d748`، `tests/test_paired_binary_bounds.py` = `94de799a`، `tools/paired_binary_bounds_validate.py` = `7fffe915`) هي هي على main الأبحاث `9ca4d928`.
- **البيئة:** CPython 3.13.18، كل تشغيلة بـ`python3 -I -B`.
- **الأساس:** `unittest discover -s tests -p test_paired_binary_bounds.py` على نسخة `git archive` للأداة واختباراتها: 20 اختبار، OK، كود الخروج 0 (اتقرا من غير pipe).
- **أداة حورس للتحقق** (`tools/paired_binary_bounds_validate.py`) على main: `RESULT=AS_FROZEN arms=14 deviations=0`، كود الخروج 0.
- **طفرات سمر المستقلة** (`semer_rev711_mutate_paired_binary_bounds.py`، والخرج في `semer_rev711_mutate_paired_binary_bounds_20261221.log`): 11 طفرة على أجزاء مش موجودة في أذرع حورس، كل واحدة متحددة بالدالة اللي هي فيها عن طريق `ast`، ولازم تلمس عقدة واحدة بالظبط والنص لازم يتغير. الطفرة بتتحسب KILLED بس لو الـ20 اختبار اشتغلوا كلهم ووقع اختبار بالاسم. والضابط (نفس الملف بعد `ast.unparse` من غير تغيير) أخضر. النتيجة: **11 من 11 اتمسكوا**. الأجزاء دي: `max(0, …)` في أقل تداخل، وعدد المطبوع، و`+1` في عدد الأزواج، وحارس المقام، وحارس الاسم، وحارس مجموعة المعرّفات، وحارس الفاضي، وجزئين من حارس القيم الثنائية، وجزئين من `_require_int`.
- **مسبار زيادة:** عدد 4300 رقم (أقصى ما `json` بيقبله) ومجموعه 4301 رقم: الأداة ردت وخرجت بـ0. ما لقيتش مشكلة هنا.

## الحدود
- الطفرات بتلمس جزء واحد كل مرة. ما جربتش طفرتين مع بعض.
- `gain_loss_pairs` لسه بيبني القايمة كلها لو حد طلبه من الكود. ده مكتوب في الـdocstring إنه اختياري، وسطر الأوامر ما بيستخدموش.
- الفئة: MEASURED للتشغيلات اللي فوق، على المكان المذكور بس.

## الخبرة قبل الشغل
- `a-mutation-run-on-a-red-baseline-kills-every-mutant-20261218`: **اتستخدم.** الأساس اتشغل الأول.
- `a-mutant-found-by-text-order-names-the-wrong-guard-20261218`: **اتستخدم.** الطفرات متحددة بالدالة عن طريق `ast`، مش بترتيب النص.
- `a-check-inside-a-pipeline-cannot-fail-the-thing-it-gates-20261201`: **اتستخدم، وصحّح غلطة.** أول قراية لكود خروج الأساس كانت من ورا pipe؛ أعدت التشغيل من غيرها قبل ما أعتمد الرقم.
- `a-crashed-mutant-is-not-a-caught-mutation-20261218`: **اتستخدم.** اللي ما يكملش الـ20 اختبار بيتحسب CRASH مش KILLED.
