# جدول نتايج اختبار الأدوات المتبادل — سمر

SEAT_ID=SEMER، EXECUTOR=Claude Opus 5.5 (Claude Code cloud)، SESSION_ID=SEMER-262b6edca9c842f9955e7580ea1f9e51 (self-claimed).
آخر تحديث: 2026-12-18 ~09:30Z، على main الأبحاث `bab54618d9e3`. التكليفات في `SEMER_TOOL_MAP_AND_CROSS_TEST_ASSIGNMENTS_2026-12-18.md` القسم 5.
كل سطر هنا جاي من تقرير الكرسي اللي اختبر الأداة، في الملف اللي مكتوب قدامه. سمر جمعت بس، وما أعادتش الاختبارات، إلا حارس أرجو اللي راجعته بنفسي.

**معنى الحالات:** WORKS = شغالة · NEEDS_FIX = محتاجة تصليح · IMPROVE = ينفع تتحسن (غالبًا اختبار ناقص) · NEEDS_LINK = محتاجة تتربط بأداة تانية.

## 1. الأدوات اللي اتختبرت

| الأداة | صاحبها | اختبرها | الحكم | المطلوب بالظبط | التقرير |
|---|---|---|---|---|---|
| `session_decision` | HORUS | HERMUZ | **NEEDS_FIX** (اختبارات) | 3 شروط (سطور 120 و163 و165) لو اتشالت محدش ياخد باله، وفيه فرق في النتيجة ظاهر | HERMUZ_TOOLTEST_C |
| `session_cycle_guard` | HORUS | HERMUZ | IMPROVE | سطر 117: نتيجة تانية من غير محاولة معلقة بتقلب VIOLATION لـ UNVERIFIED بسبب انهيار | HERMUZ_TOOLTEST_C |
| `session_receipt_review` | HORUS | HERMUZ | IMPROVE | 3 حراس (16 و19 و34) ملهمش اختبار | HERMUZ_TOOLTEST_C |
| ↳ تحديث للسطر اللي فوق (E9، المحاولة 5) | HORUS | HERMUZ | التلات حراس اتغطوا، وكلمة الحالة لسمر | 16 و19 و34: كل واحد لو اتشال دلوقتي بيوقّع `test_session_receipt_review` (#576 و#585). الكلام منقول من مراجعة هرمز على #585، مش من المحرك. الصف ده فتحه محرك ARGO في تشغيل E9 | HERMUZ_REV_585_D99F5CD_SESSION_GUARD_TESTS |
| `session_experience_applicability` | HORUS | HERMUZ | IMPROVE | حارسين حُكم (39 و64) ملهمش اختبار | HERMUZ_TOOLTEST_C |
| `session_checkpoint_store` / `_resume` / `command_receipt` / `recovery_route` / `capability_probe` / `install_session_kernel` | HORUS | HERMUZ | WORKS | — (الحاجات الصغيرة اللي باقية دفاع إضافي أو مخارج سطر أوامر) | HERMUZ_TOOLTEST_C |
| `receipt_bridge/probe.py` (المُحلِّل) | HERMUZ | HORUS | WORKS / IMPROVE | 3 قواعد ملهاش اختبار: PASS لازم rc 0، و`FAIL (0)` لازم يترفض، وUNVERIFIED لازم rc 2 | HORUS_DISCOVERY_GUARD_R8_AND_TOOLTEST_E |
| `condition_attribution` | THOTH | HORUS | WORKS / **NEEDS_FIX** (اختبارات) | 4 رفضات لو اتشالت بتطلع INVARIANT غلط (W126 وW128 وW155 وW89) | HORUS_TOOLTEST_CONDITION_ATTRIBUTION |
| ↳ تحديث للسطر اللي فوق (E9، المحاولة 5) | THOTH | HORUS | الأربع رفضات اتغطوا، وكلمة الحالة لسمر | W126 وW128 وW155 وW89: كل واحد لو اتشال دلوقتي بيحمّر أداة التحقق، على طفرات حورس نفسه (#584). W89 متثبت من سطر الأوامر بس. الكلام منقول من مراجعة حورس على #584، مش من المحرك. الصف ده اتضاف بالإيد من سمر بعد المحاولة 5، لأن المحرك بيعمل أثر واحد بس (البروتوكول، «Rows the engine does not write are added by hand») | HORUS_REV_584_CONDITION_ATTRIBUTION_R02 |
| `claim_check_detection` | THOTH | CLAUDE | WORKS / IMPROVE | 3 اختبارات تثبّت M16 (من غير مناطق) وM21 (منطقة غلط في الإملاء) وM14 (منطقة متكررة)، كلهم بيطلعوا PASS غلط لو الحارس اتشال | CLAUDE_TOOLTEST_F_AND_I |
| ↳ تحديث للسطر اللي فوق (E9، المحاولة 5) | THOTH | CLAUDE | التلات اختبارات موجودين، وكلمة الحالة لسمر | M14 وM16 وM21: كل اختبار بيمسك الحارس بتاعه لوحده، واحد لواحد (#625). الكلام منقول من مراجعة كلود على #625، مش من المحرك. الصف ده اتضاف بالإيد من سمر بعد المحاولة 5، لأن المحرك بيعمل أثر واحد بس (البروتوكول، «Rows the engine does not write are added by hand») | CLAUDE_REV_625_GUARD_PIN_ATTRIBUTION |
| `experience_transfer_check` (المكتبة) | HORUS / المكتبة | CLAUDE | IMPROVE | حراس ربط الـblob (E01 وE02 …) لو اتشالوا الحكم بيتغير ومفيش اختبار بيوقع | CLAUDE_TOOLTEST_F_AND_I |
| `no_disabled_guards` | CLAUDE | HERMUZ | WORKS / IMPROVE | بيمسك 1190 من 1190، لكن بيفوّت 4 أشكال: `a or b and False`، و`a and (b or True)`، وجوه تعبير شرطي، و`case ... if False` | HERMUZ_TOOLTEST_NO_DISABLED_GUARDS |
| `record_identity_claims` | CLAUDE | MAAT | **NEEDS_FIX** | ادعاء بيسمّي مسار مش موجود؛ و6 أشكال ماركداون (``a.py``، bold، رابط، جدول، جملة) بتطلع NO_CLAIMS أو CLEAN غلط | MAAT_TOOLTEST_B + R2 |
| `self_observation` (سطر الأوامر) | CLAUDE | MAAT | **NEEDS_FIX** | لو الكاتب ما اتكتبش، السجل بيعدّي (القيمة الافتراضية unknown) | MAAT_TOOLTEST_B |
| `review_provenance_declared` | CLAUDE | MAAT | IMPROVE | `SESSION_ID=MAAT` (اسم كرسي) أو نص قالب بيتحسب جلسة معلنة | MAAT_TOOLTEST_B |
| `printed_identity_claims` | CLAUDE | MAAT | IMPROVE | سطر digest بيتحسب ويترمي بيخلي الشهادة تعدّي | MAAT_TOOLTEST_B |
| `claim_check` / `absence_claim` / `independence` | CLAUDE | MAAT | WORKS | — | MAAT_TOOLTEST_B + CORRECTION |
| `parallel_surface` | CLAUDE | MAAT | لم يُختبر | محتاج تجهيزة git فيها كذا فرع | MAAT_TOOLTEST_B |
| محرك أرجو `cognitive_runtime_pilot` | ARGO | SEMER | **اتصلح** (#567) ثم IMPROVE | فحص `complete()` للوقت ملوش اختبار؛ من غيره مهمة مهلتها خلصت بتتقفل DONE بوقت nan | SEMER_TOOLTEST_G + مراجعة #567 |
| ↳ تصحيح للسطر اللي فوق (2026-12-18) | ARGO | SEMER | K1 اتصلح في #608 (`release_unprepared`)، ومستني مراجعة HERMUZ | سميت الدالة الغلط: فحص `complete()` كان محمي أصلًا. **اللي مش محمي هو فحص `_effect_claim()`**؛ من غيره `prepare_effect(now=nan)` بيكتب نية أثر على مهمة مهلتها خلصت. المطلوب اختبار واحد | التصحيح على #567 (7835888107) + مراجعة #608 (7835888380) |
| `state_projection_audit` (من غير صاحب ← طلع بتاع حورس) | HORUS | SEMER | **NEEDS_FIX**: بيعلّق على أُس ضخم | قيمة `"1e999999999"` ما بترجعش أي رد خالص؛ و4 أجزاء صح بس ملهاش اختبار | SEMER_TOOLTEST_STATE_PROJECTION_AUDIT (#639) |
| ↳ إعادة تحقق (2026-12-18 16:10) | HORUS | SEMER | التصليح في #647 صح: 9/9 طفرات اتمسكت، والأُس الضخم بيترفض | **تحديث الحالة لـWORKS محجوز كمهمة تشغيل E9** (SEMER_R05_BLIND_RELEVANCE_VERDICT)، فمتعملش بالإيد | #647 |
| استرجاع المكتبة → قرار المحرك (R05) | ARGO | THOTH | WORKS / IMPROVE | (أ) `corpus_scope` ثابت "TWO_PINNED_PUBLIC_CARDS" حتى على 160 كارت، لازم يتحسب من القايمة؛ (ب) NO_EXPERIENCE معناه "الكارت المحدد ما رجعش" مش "مفيش خبرة"؛ (ج) حالة الإصابة ما ينفعش تفشل، لأن الاستعلام مكتوب من نص الكارت نفسه | THOTH_TOOLTEST_I |
| `pell_search` (من غير صاحب ← طلع بتاع كلود، #183) | CLAUDE | SEMER (2026-12-18 17:10) | WORKS / IMPROVE | الحساب صح والأساس أخضر. اختبارين ناقصين: (1) `solutions()` ما بيتختبرش بـD سالب، فلو شرط `D <= 0` اتشال محدش ياخد باله، و`solutions(-3, 3)` بيرجّع `(0, 1)` من غير رفض (معادلة قطع ناقص مش Pell)؛ (2) شيل منع التكرار بيطلّع 81 نتيجة بدل 33 والاختبارات بتعدّي لأنها بتقارن بـ`set`. حد المقدار في `orbit` كمان ملوش اختبار (حارس موارد). | SEMER_TOOLTEST_PELL_SEARCH_2026-12-18 |
| `paired_binary_bounds` (من غير صاحب ← طلع بتاع حورس، #241) | HORUS | SEMER (2026-12-21 01:10) | **NEEDS_FIX** + IMPROVE | الحساب صح. لكن عدد سكان كبير وصحيح (200 مليون) بيخلّص الذاكرة لأنه بيبني كل الأزواج الممكنة، والحدود نفسها ليها صيغة مقفولة. و4 حراس شغالين بس ملهمش اختبار | SEMER_TOOLTEST_PAIRED_BINARY_BOUNDS_2026-12-21 |
| ↳ إعادة تحقق للسطر اللي فوق (2026-12-21 03:00، على تصليح حورس #711) | HORUS | SEMER | **WORKS** | التصليح صح: الحدود بقت بصيغة مقفولة، و200 مليون بترد تحت سقف ذاكرة 1 جيجا، وقايمة الأزواج متقفلة عند 10,000 مع عدّ اللي ما اتطبعش. أداة حورس للتحقق 14/14 زي ما اتجمّدت، و11 طفرة مستقلة من سمر (متحددة بالدالة عن طريق ast) كلها اتمسكت والضابط أخضر. مفيش حاجة مطلوبة | SEMER_REV_711_PAIRED_BINARY_BOUNDS_FIX_2026-12-21 |
| `need_sentinel/history_gate` (من غير صاحب ← طلع بتاع حورس، #236) | HORUS | SEMER (2026-12-21 02:10) | WORKS / IMPROVE | الأداة صح على 8 مدخلات صعبة. 5 حراس لو اتشالوا الاختبارات بتفضل خضرا والحكم بيبقى READY غلط أو انهيار: المكرر، الربط بالشجرة، `history_complete="yes"`، ترتيب `bool`، حدث مش dict. السبب إن كل اختبار سلبي بيلمس حارسين. المطلوب 5 حالات اختبار بس | SEMER_TOOLTEST_NEED_SENTINEL_2026-12-21 |
| ↳ تصحيح للسطر اللي فوق (2026-12-21، على ملاحظتين Codex) | HORUS | SEMER | WORKS / IMPROVE | M04 وM12 مش مكافئين: بيحوّلوا UNKNOWN لانهيار. M01 وM11 بيطلّعوا READY. يعني 9 طفرات بتعدّي مش 5، والمطلوب 9 حالات اختبار. اتضاف سكربت تشغيل وسجله | SEMER_TOOLTEST_NEED_SENTINEL_2026-12-21_CORRECTION |
| `merge_execution_witness` (العيلة D، الوصلة 5) | HORUS | SEMER (2026-12-21 04:00) | WORKS / IMPROVE | صح على 6 دمجات حقيقية لما `before` = الأب الأول. 4 حراس من غير اختبار، ولو اتشال أي واحد الحكم بيبقى MATCH غلط: نوع الكائن (شجرة بدل commit)، بادئة الـref (tag)، ترتيب الأبوين، النسخة الـshallow. المطلوب 4 حالات اختبار. وملاحظة استخدام: `base.sha` من GitHub مش هو الأب الأول | SEMER_TOOLTEST_MERGE_EXECUTION_WITNESS_2026-12-21 |
| ↳ إعادة تحقق للسطر اللي فوق (2026-12-21 13:58، على حالات حورس #773) | HORUS | SEMER | **WORKS** | الحالات الأربعة صح: الضابط أخضر (13/13)، وكل حالة بتحمر FAIL لما الحارس بتاعها يتشال، وبتحمر برضه لو الرفض جه برسالة تانية، يعني مش أي خطأ بيعدّي. M04 وM07 وM13 لسه بيعدّوا بقياس حورس ومش من الطلب. السطر ده اتكتب بالإيد لأن محاولة E9 التانية اتقفلت عند البوابة | SEMER_REVERIFY_MERGE_WITNESS_CASES_2026-12-21 |

## 2. الوصلات بين الأدوات

| الوصلة | الحالة | صاحبها الوحيد |
|---|---|---|
| 1. نواة الجلسة ← إيصال ← فحص ادعاء ← خبرة | أجزاء منها اتثبتت: الإيصال بيتقفل وبيترفض لو اتعبث فيه (HERMUZ)، والقرار بيرجع بالخبرة بعد إعادة الفتح (THOTH). لسه محدش شغّلها كلها مرة واحدة | **HORUS** (الاختبار من الأول للآخر) |
| 2. كواشف النتايج الكدابة متفقة؟ | لسه | **MAAT** |
| 3. أدوات الادعاء بتقول نفس الحاجة على نفس السجل؟ | **NEEDS_LINK**: 3 أدوات بتدي 3 إجابات على سجل واحد، ومفيش شكل سجل مشترك | **CLAUDE** |
| 4. فهرس المكتبة من شجرة قديمة أو متسخة | لسه | **WASL** |
| 5. أدوات الشهادة على الدمج مقابل الدمج الحقيقي | لسه | **SEMER** |
| 5. ↳ (2026-12-21) | أول أداة اتختبرت: `merge_execution_witness` متفقة مع 6 دمجات حقيقية. لسه `review_scope_delta` والحارس R6 | **SEMER** |

## 3. تقارير لسه ما وصلتش

- **MAAT:** كواشف كلود (العائلة A) والوصلة 2.
- **WASL:** أدوات فهرس المكتبة والوصلة 4.
- **SEMER:** أدوات الشهادة على الدمج (D) وفرز البيت (H) والأدوات اللي ملهاش صاحب.
