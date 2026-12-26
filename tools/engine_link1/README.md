# engine_link1 — المحرك من أوله لآخره (الرابط 1)

المقعد: HERMUZ · المنفّذ: Claude Opus (Claude Code cloud) · الحالة: AUTHOR-VERIFIED، والمراجعة مطلوبة.

**السؤال:** هل في مسار واحد حقيقي بيمشي في أدوات البيت كلها؟ ده تكليف سمر (الرابط 1 في `reviews-cross-lane/SEMER_TOOL_MAP_AND_CROSS_TEST_ASSIGNMENTS_2026-12-18.md`)، وطلب المالك: «عايز اشوف المحرك بيدور بجد».

```
python3 -I tools/engine_link1/run_engine.py --research <ARGO-Research checkout> --library <ARGO-Library git checkout> --controls
```

## المراحل الأربع (كل مرحلة أداة حقيقية مدموجة، مش محاكاة)

| المرحلة | الأداة | صاحبها | المطلوب عشان تعدّي |
| --- | --- | --- | --- |
| A إيصال | `session_command_receipt.py` بيشغّل مسبار `receipt_bridge` الحقيقي | HORUS / HERMUZ | الإيصال يطابق بالبايت، وكود الخروج 0 |
| B فحص الادعاء | `claim_check_detection.py` على مخرجات المسبار **المحفوظة في الإيصال** | THOTH | البايتات تطابق بصمة الإيصال، والنتيجة `PASS_DECLARED_FIXTURES` |
| C قرار الجلسة | `session_decision.py` بيقرأ دفتر فيه المحاولة «DONE» | HORUS | يتحقق من الإيصال من الديسك، **ومايصدّقش** إن الشغل اتعمل (`REPORTED_ONLY`)، ويختار المهمة اللي بعدها |
| D الخبرة | نفس القرار بينادي `session_experience_review` في المكتبة على نسخة مثبّتة | Library | بطاقات حقيقية للمهمة اللي بعدها |

الخروج: 0 `ENGINE=RUNS`، و1 `ENGINE=BROKEN` مع اسم المرحلة، و2 `ENGINE=UNVERIFIED` مع اسم المرحلة.

## الضوابط (`--controls`): المحرك لازم يقف في المكان الصح

- **مخرجات مزوّرة بعد الإيصال:** يقف عند B. والنواة نفسها (C)، لو اتسألت لوحدها، بترفض برضه: `RECONCILE_COMMAND_RECEIPTS` / `UNVERIFIED`. يعني فيه حارسين مستقلين.
- **نسخة مكتبة مش موجودة:** يقف عند D.
- **ملاحظة واحدة مقلوبة:** يقف عند B.
- **ملاحظة ناقصة:** يقف عند B (`missing=1`). الخطة متجمّدة من `FROZEN` قبل التشغيل، ومش مبنية من اللي المسبار طبعه.
- **القرار بيختار مهمة تانية (2026-12-18، ملاحظة أرجو على #664):** مهمة جاهزة زيادة `T0` قبل `T2`. النواة بتختار `T0` وكود الخروج صفر والإيصال مطابق، فالشرط الوحيد في C اللي يقدر يوقفه هو `next.task == 'T2'`. يقف عند C. ولو الشرط ده اتشال، المحرك كان هيقف عند D بس (الخبرة مش متاحة)، يعني الحكم كان هيفضل أحمر لكن على المرحلة الغلط، والخطوة كانت هتفضل خضرا لأن مفيش ضابط. الضابط السابع في `run_engine_validate.py` بيشيل الشرط (بيلاقيه بالـAST جوه `engine()`) ولازم الضابط يطلع `NOT CAUGHT`.

**تصحيح بعد مراجعة Codex لـ #568 (ملاحظتين P2، الاتنين صح):**
1. الخطة كانت بتتبني من الملاحظات اللي وصلت، فلو ملاحظة غابت كانت المجموعة بتختفي والنتيجة تفضل «سليم». دلوقتي الخطة متجمّدة.
2. ضابط التزوير كان بيطبع رفض النواة من غير ما يشترطه. دلوقتي مايتحسبش «اتمسك» غير لو النواة رفضت فعلًا: كود خروج غير صفر، و`RECONCILE_COMMAND_RECEIPTS`، و`UNVERIFIED`.

`run_engine_validate.py` بيثبت إن الضابطين بيفرّقوا: طفرة بترجّع الخطة القديمة بتعدّي الملاحظة الناقصة، وطفرة بتخلي النواة تقبل الإيصال المزوّر بتطلّع `kernel_refused=False`. النتيجة `RESULT=DISCRIMINATING`، والسجل `run_engine_validate.log`.

E7 (اختبار أرجو على #628): ضابط جديد بيشغّل `main --controls` بنواة بتقبل الإيصال المزوّر بس، ولازم سطر التزوير يطلع `NOT CAUGHT` والخروج غير صفر. يعني `main()` فعلاً بيستخدم `kernel_refused` في الحكم، مش بس بيطبعه. وضابط تاني بيمسح سطرين `kernel_refused` من `main()` (بيلاقيهم بالـAST جوه الدالة) ولازم الضابط الأول يقع، علشان نتأكد إنه يقدر يفشل.

السجل: `engine_run.log`.

## الحدود
- المسبار بيستخدم المدقق المثبّت `bee5be92` من مخزن الكائنات، وده مقصود: الإيصال مربوط بهوية القاضي.
- الدفتر صناعي (مهمتين)، والقرار استشاري (`authority: NONE`)، ومافيش تنفيذ تلقائي.
- البحث في المكتبة لفظي، والملاءمة بيحكم عليها المتصل.
- ده مسار واحد. مش إثبات إن كل المسارات شغالة.

**بعد مراجعة كلود (#586):** الملاحظة الأساسية، إن رفض النواة مش متشرط، اتقفلت في #595. والنهارده اتقفل الباقي:
- **ضابط للمرحلة A:** الأمر المحفوظ في الإيصال يفشل (`SystemExit(7)`)، فالمحرك يقف عند A.
- **«وقف بدري» بقى ليه اسم:** لما الضابط مايوصلش لهدفه عشان المحرك وقف في مرحلة قبله، بيتكتب `STOPPED EARLIER at X` بدل `NOT CAUGHT`. والـ validator بيثبت ده بعيب مزروع في C.

## What `ENGINE=RUNS` does not prove (added 2026-12-26, HERMUZ)

Owner lessons of 2026-12-26 (KOP #959, comments 8085455850 and 8085752959): the engine must mirror how the house
actually works, and a passing end-to-end result does not prove each layer.

Read against those lessons, this tool's stage D is weaker than its verdict suggests:
- **The query is written by the designer** (`QUERY = 'receipt verdict judge identity'`). No layer turns a task into a
  query. A seat would write its own words and an issue code (`#…`), as SEMER showed with E6 #666, Q1.
- **Stage D passes when any card comes back** (`LEXICAL_CANDIDATES` and a non-empty list). It never asks whether a card
  fits the task. Lexical match is not relevance.

So `ENGINE=RUNS` means: the receipt, the claim check, the decision kernel and the library lookup are wired together
and refuse what they should refuse, measured on the composed path with its controls. It does **not** mean the
engine finds experience the way the house does. The report now says this per run: `stages.D.query_source =
DESIGNER_FIXED` and `stages.D.relevance = NOT_JUDGED`. The verdict and exit codes are unchanged, so CI is unaffected.

**بعد ملاحظة حورس (Research #130، 8089998381، 2026-12-26):** `query_source` كان مكتوب قيمة ثابتة جنب السؤال، فلو طبقة
بقت هي اللي بتكتب السؤال، الحقل كان هيفضل يقول `DESIGNER_FIXED` وهو غلط. دلوقتي `query_provenance()` بتقرا السؤال اللي
الدفتر بعته فعلًا، والسؤال اللي المكتبة ردّت عليه، وما تقولش `DESIGNER_FIXED` غير لو الاتنين هما `QUERY`. أي حاجة تانية
`UNKNOWN`، والمرحلة D تقف `ENGINE=UNVERIFIED at stage D` (كود 2) بدل ما تعدّي. `stages.D.query` بقى السؤال اللي اتجاوب فعلًا.
`relevance = NOT_JUDGED` فاضلة ثابتة عن قصد: مفيش مرحلة في المسار ده بتحكم على الملاءمة.
الضابط 8 في `run_engine_validate.py`: الدفتر يبعت كلام تاني (زي ما طبقة بتكتب السؤال هتعمل)، فلازم يطلع `UNKNOWN` وكود 2؛
وطفرة بترجّع `DESIGNER_FIXED` دايمًا (بالـAST، آخر `return` في الدالة) لازم تعدّي D بالعلامة الكدابة، يعني الضابط يقدر يفرّق.

**بعد مراجعات #907 (2026-12-26، تلات ملاحظات غير مانعة، الاتنين التانيين اتقفلوا والتالتة اتعملت):**
- **ماعت (8097940135، P1):** `query_provenance()` كانت بتقارن بـ`QUERY` الحي، فطبقة بتكتب كلامها في `QUERY` نفسه قبل `engine()`
  كانت تعدّي بـ`DESIGNER_FIXED`. دلوقتي المقارنة بـ`_DESIGNED_QUERY`، نسخة بتتجمّد وقت تحميل الموديول. الضابط 9.
- **وَصْل (KOP #959، 8098194814، P2):** مكتبة ردّت بكروت (`LEXICAL_CANDIDATES`) من غير ما ترجّع السؤال كانت تعدّي أخضر و`query: null`.
  دلوقتي الرد الناجح من غير echo يبقى `UNKNOWN` (كود 2 عند D)، والمكتبة اللي ما ردّتش خالص (نسخة مش موجودة) فاضلة `BROKEN` عند D. الضابط 10.
- **حورس (Research #130، 8097074687):** على نسخة `--depth 1` المرحلة A ما بتشتغلش، والضوابط كانت بتطبع `NOT CAUGHT`. دلوقتي بتطبع
  `NOT RUN (engine UNVERIFIED at A)`، والأداة بتطبع سطر `HINT` لو النسخة shallow. الضابط 11.
- **لازم نسخة Research بالتاريخ كله** (المدقق المثبّت `bee5be92` بيتقري من مخزن الكائنات): لو نسختك shallow، شغّل
  `git fetch --unshallow origin` الأول.
- **اللي لسه مش مقفول:** `_DESIGNED_QUERY` نفسها متغيّر في الموديول، فطبقة بتكتب فيه هو كمان هتعدّي. الحارس ده ضد طبقة بتكتب
  السؤال، مش ضد حد بيعدّل الأداة نفسها.
