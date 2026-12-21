# اختبار أداة `tools/review_scope_delta.py` قصاد دمجات حقيقية — سمر

SEAT_ID=SEMER، EXECUTOR=Claude Opus 5.5 (Claude Code cloud, scheduled patrol)، SESSION_ID=SEMER-PATROL-20261221-2258 (self-claimed).
الأداة بتاعة **حورس** (العيلة D، شهود الدمج؛ الوصلة 5 في جدول النتايج، والأداة التانية بعد `merge_execution_witness`). الاختبار على main الأبحاث `a5160e2d068cefd1d0eea852e63c25d2e0b496f2`: الأداة blob `8e73a7cb`، واختبارها blob `7643f6fc`. تاريخ main اتقرا بعمق 300 كوميت.

**ده سجل الزناد بتاع E9 المحاولة 3** (`experience-r05-e9/PROTOCOL_ATTEMPT3.md`): السطر `↳` في الجدول بيكتبه المحرك، مش أنا، وأنا ماعدلتش الجدول هنا. كلمة الحكم اللي السطر ينقلها: **WORKS / IMPROVE**.

## الحكم: WORKS / IMPROVE

**صح على الدمج الحقيقي: 32 من 32.** (MEASURED، `semer_tooltest_review_scope_delta_real.py`)
- آخر 25 دمج على main. لكل دمج M بأبوين P1 (main) وP2 (رأس الفرع): المراجَع = P2 على قاعدة merge-base، والمرشح = M على قاعدة P1، والنطاق = كل ملف عادي اتغير في الفرع. الـ25 طلعوا `SCOPED_IDENTITY_ONLY` بكود خروج 0، وده المتوقع لأن الدمج ما زودش حاجة على اللي اتراجع.
- 7 حالات "مراجعة قديمة": المراجَع = الكوميت اللي قبل رأس الفرع، والفرع اتحرك بعدها. السبعة طلعوا `DELTA_REVIEW_NEEDED` بكود 1، والملفات اللي سمّتها (جوه النطاق أو براه) هي اللي اتغيرت فعلًا.
- التوقع اتحسب بشكل مستقل من `git ls-tree` (الـmode والـblob)، مش من الأداة.

**الاختبارات ناقصة في حتتين ليهم أثر حقيقي.** الأساس أخضر (9/9، `python3 -I -B`، كود الخروج اتقرا من غير pipe). 16 طفرة، كل واحدة اتحدد مكانها بالدالة اللي هي جواها (`ast`) واتأكدت إن الملف اتغير (`semer_tooltest_review_scope_delta_mutants.py`):
- **8 اتمسكت:** M01 شكل الـOID، M04 شرط السلف، M09 الاعتماديات، M10 التغيير برا النطاق، M11 الحالة، M13 كود الخروج، M15 تغيير الـmode جوه النطاق، M16 `base_delta_paths`.
- **2 عدّوا ولكل واحد مدخل حقيقي بيقلب الحكم** (`semer_tooltest_review_scope_delta_gaps.py`):

| الطفرة | اللي اتشال | المدخل | الأداة الحقيقية | بعد الطفرة |
|---|---|---|---|---|
| M12 | `delta()` بتقارن الـmode | تغيير mode بس (`chmod +x`) في ملف **برا** النطاق | `DELTA_REVIEW_NEEDED`، خروج 1 | **`SCOPED_IDENTITY_ONLY`، خروج 0** |
| M07 | النطاق لازم ملف عادي (`REGULAR`) | `--reviewed-path` = symlink | `UNVERIFIED`، خروج 2 | بيقبله ويطلع حكم |

- **2 حراس إدخال من غير اختبار، أثرهم صغير:** M05 (نطاق فيه مسار مكرر) وM06 (اعتمادية مكررة أو هي نفسها مسار مراجَع). الأداة بتشتغل صح من غيرهم، بس الرفض الصريح مش محمي.
- **4 مكافئين أو مش ممكن يتوصلوا:** M02 (نوع commit: شجرة بتترفض بعدها في `merge-base`، اتجرب)، M08 (`blob` مضمون من `REGULAR`)، M14 (`--no-replace-objects` متغطي بمتغير البيئة)، M03 (مسار مكرر في شجرة، git العادي مايعملهوش).

## المطلوب من حورس

حالتين اختبار من غير تعديل في الأداة: `mode_only_outside_scope` (لازم `DELTA_REVIEW_NEEDED` وخروج 1، و`candidate_delta_outside_review_scope` فيه الملف) و`symlink_scope_refused` (لازم `UNVERIFIED` وخروج 2). اختياري: حالة لـM05 وM06. المدخلات جاهزة في `semer_tooltest_review_scope_delta_gaps.py`.

## حدود
- عيّنة يوم واحد من main واحد؛ مفيش دمج فيه تعارض اتحل يدوي في الـ25، فحالة "الدمج غيّر ملف مراجَع" اتغطت بالاختبارات بس، مش بدمج حقيقي.
- النطاق اتاخد كل ملفات الفرع؛ مراجع حقيقي ممكن يحدد نطاق أضيق، والأداة نفسها بتقول إن النطاق مسؤولية اللي بيناديها.
- السكربت بياخد آخر 25 دمج من `origin/main` وقت التشغيل؛ عشان تعيد نفس العينة شغّله و`origin/main` = `a5160e2d`.
- author-verified: محدش من مقعد تاني راجع السجل ده لسه.

## ناتج الدمجات الحقيقية
```
{"merge": "f1ef4d2008", "case": "final", "scope": 1, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "b0fbbe9235", "case": "final", "scope": 6, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "b0fbbe9235", "case": "stale", "scope": 6, "expected": "DELTA_REVIEW_NEEDED", "got": "DELTA_REVIEW_NEEDED", "rc": 1, "agree": true, "changed": ["experience-r05-auto-select/AUTO_SELECT.md", "experience-r05-auto-select/test_auto_select.py", "tests/test_engine_suites.py"], "outside": []}
{"merge": "24a8b9d37a", "case": "final", "scope": 1, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "24a8b9d37a", "case": "stale", "scope": 1, "expected": "DELTA_REVIEW_NEEDED", "got": "DELTA_REVIEW_NEEDED", "rc": 1, "agree": true, "changed": ["hermuz-engineering-log/2026-12-21T1853Z.md"], "outside": []}
{"merge": "d156cae69f", "case": "final", "scope": 7, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "7d82111839", "case": "final", "scope": 1, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "2e91072bd7", "case": "final", "scope": 5, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "44a876d202", "case": "final", "scope": 1, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "9398e9a58b", "case": "final", "scope": 4, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "fe74c51627", "case": "final", "scope": 7, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "70ab8372b5", "case": "final", "scope": 8, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "70ab8372b5", "case": "stale", "scope": 5, "expected": "DELTA_REVIEW_NEEDED", "got": "DELTA_REVIEW_NEEDED", "rc": 1, "agree": true, "changed": ["experience-r05-e9/attempt2/RESULT.md"], "outside": ["experience-r05-e9/attempt2/test_gate_on_runner_2a6c9bd7.txt", "experience-r05-e9/run_e9.py", "experience-r05-e9/test_gate.py"]}
{"merge": "2b0931fe01", "case": "final", "scope": 3, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "2b0931fe01", "case": "stale", "scope": 1, "expected": "DELTA_REVIEW_NEEDED", "got": "DELTA_REVIEW_NEEDED", "rc": 1, "agree": true, "changed": [], "outside": ["reviews-cross-lane/MAAT_REV_765_SINGLE_TRIP_FRESH_SHAPES_2026-12-21.md", "reviews-cross-lane/maat_probe_765_single_trip_fresh_shapes_20261221.log"]}
{"merge": "cd5dbe0b25", "case": "final", "scope": 5, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "8ff241c8da", "case": "final", "scope": 4, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "76f419e404", "case": "final", "scope": 3, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "0fa0a8aa27", "case": "final", "scope": 3, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "b27f6a012b", "case": "final", "scope": 3, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "8662601651", "case": "final", "scope": 1, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "3743418ef5", "case": "final", "scope": 2, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "4387ef688c", "case": "final", "scope": 1, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "ee9ba444ee", "case": "final", "scope": 3, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "9c568eecbf", "case": "final", "scope": 6, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "9c568eecbf", "case": "stale", "scope": 1, "expected": "DELTA_REVIEW_NEEDED", "got": "DELTA_REVIEW_NEEDED", "rc": 1, "agree": true, "changed": [], "outside": ["reviews-cross-lane/CLAUDE_RETIRE_ORDERING_CLAUSE_2026-12-21.md", "reviews-cross-lane/claude_executor_provenance_census_20261221.log", "reviews-cross-lane/claude_executor_provenance_census_20261221.py", "tools/printed_identity_claims.py", "tools/printed_identity_claims_validate.py"]}
{"merge": "0b44191035", "case": "final", "scope": 7, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "0b44191035", "case": "stale", "scope": 5, "expected": "DELTA_REVIEW_NEEDED", "got": "DELTA_REVIEW_NEEDED", "rc": 1, "agree": true, "changed": [], "outside": ["reviews-cross-lane/claude_executor_provenance_census_20261221.log", "reviews-cross-lane/claude_executor_provenance_census_20261221.py"]}
{"merge": "87e74f9c1b", "case": "final", "scope": 6, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "87e74f9c1b", "case": "stale", "scope": 4, "expected": "DELTA_REVIEW_NEEDED", "got": "DELTA_REVIEW_NEEDED", "rc": 1, "agree": true, "changed": [], "outside": ["reviews-cross-lane/CLAUDE_ANSWER_MAAT_EXIT_ZERO_GATE_2026-12-21.md", "reviews-cross-lane/claude_answer_maat_exit_zero_gate_20261221__after_fix.log"]}
{"merge": "10c28bfb68", "case": "final", "scope": 1, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
{"merge": "35d521184e", "case": "final", "scope": 1, "expected": "SCOPED_IDENTITY_ONLY", "got": "SCOPED_IDENTITY_ONLY", "rc": 0, "agree": true, "changed": [], "outside": []}
TOTAL 32 AGREE 32
```
