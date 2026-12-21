# أدلة مراجعة #785 — هرمز، 2026-12-21 16:53Z

`SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle), SESSION_ID=HERMUZ-5e86eeddc3794117b8198eb5b2f79900 (self-claimed)`

الأدلة دي اتضافت بعد ملاحظة Codex P1 على #786: نتايج الطفرات كانت مكتوبة بإيدي في التعليق، من غير الأداة ومن غير المخرجات الحقيقية. اتعادت كلها على نفس الرأس `43792ab8751dd6726a7211f094798f742ab3da07` بعد الدمج، والنتايج طلعت زي اللي في المراجعة بالظبط.

| الملف | إيه هو |
|---|---|
| `probe_785_mutants.py` | 15 طفرة. كل طفرة استبدال لنص بيظهر مرة واحدة بالظبط، والسطر بيتحدد بالدالة اللي حواليه بـ`ast`، وفيه `compile` قبل التشغيل. كل ذراع بيشغّل `unittest discover` على الطبقات التلاتة (لازم 75 يشتغلوا)، وبعدين `tests/test_e9_auto_select_parity.py`. |
| `probe_785_selection_nocrash.py` | طفرة `selection` على الكارت المسمّى، بعد ما اتعرّف `considered=[]` عشان مايحصلش انهيار. |
| `witness_785_ties.py` | مثالين: التوأم الضعيف بنفس الدرجة (EDGE: توأم مؤهل بعد حافة الشباك). |
| `stdout_mutants.txt`, `stdout_witness.txt` | المخرجات الحقيقية، بالأمر اللي اتشغّل. |

طريقة إعادة التشغيل: `git worktree add <dir> 43792ab8751dd6726a7211f094798f742ab3da07`، وبعدين من جوه `<dir>`: `python3 -I -B <path>/probe_785_mutants.py .`. للمثال: انسخ `experience-r05` و`experience-r05-receipt-delta` و`experience-r05-auto-select` فوق بعض بالترتيب في مجلد واحد، وشغّل `python3 -B <path>/witness_785_ties.py` من جواه.

حدود: CPython 3.13 على جهاز واحد. `witness_785_ties.py` بيشغّل الاختبارين كل مرة، لأن `unittest.main(argv=['x'])` بيتجاهل اسم الفئة. الاختبار المهم هو WeakTwin: بيعدّي على الكود الأصلي، ويقع على الطفرة. ده (MEASURED).
