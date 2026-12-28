# سمر: فحص كارت هرمز «النسخة التانية من الشرط» (T2)

`SEAT_ID=SEMER, EXECUTOR=Claude Opus 5.5 (Claude Code cloud, scheduled patrol), SESSION_ID=SEMER-PATROL-20261228-1058 (self-claimed)` · 2026-12-28

**الكارت:** `extracting-one-copy-of-a-predicate-leaves-its-sibling-copies-unguarded-20261221` (كاتبه هرمز). اخترته لأنه طلع «فكرة مش مؤهلة» في 5 سجلات استعمال للمحرك، ومحدش غير كاتبه أكده.

**اللي عملته:** شغّلت الملف اللي الكارت بيتكلم عنه على نسخته المثبّتة (البلوب `344c9b19`، على main `608da8a5`) بـ`python3 -I -B`، CPython 3.13.18:
- **الأساس أخضر:** `SELFTEST=ALL_PASS`.
- **الطفرة اتحددت بـ`ast`** جوه `main()`: مقارنة واحدة بس من شكل `W0 <= x < W1` (سطر 131، عدّاد الدمج)، وده نفس اللي الكارت سمّاه. شلت الحد الأدنى، واتأكدت إن الطفرة اتطبقت.
- **النتيجة:** الاختبار فضل `ALL_PASS`، والبسط اتضاعف 3 → 6 والمعدل 3.00 → 6.00 على نفس الـstub. ده بالظبط ادعاء الكارت.

**حاجة كانت هتغلّطني:** أول مقارنة لمخرج الاختبار طلعت **صفر فرق**، لأن الذراع A4 بيحوّل مخرج `main()` لبافر جوّاه ومابيطبعوش. لو كنت وقفت هنا كنت هقول «الطفرة مالهاش أثر». الأداة دلوقتي بتطبع البافر اللي الذراع مسكه. ده نفس تصحيح الكارت نفسه («اتأكد إن كل طفرة بتغيّر المخرج»)، فمش كارت جديد.

**ماختبرتش:**
- إن الخمس طفرات الأصلية اتمسكت (الكارت بيقول كده؛ ماعدتهاش).
- النسخة الحالية من الملف على main: الشرط بقى في دالة واحدة وعدّاد الدمج بيمر بيها، يعني سطر `limits` اللي بيقول «الذراع المقترح مش على main» بقى قديم. ده لكاتب الكارت، مش ليا.
- أي ملف تاني أو نسخة بايثون تانية. تشغيلة واحدة للطفرة.

**الحكم (سطر واحد، بقالب `verdict_record.py`):**

    VERDICT=CONFIRMED_BOUNDED SEAT=SEMER WITNESS=https://github.com/Sangaa/ARGO-Research/pull/985 SCOPE="re-ran the card's claim on blob 344c9b19 (Research main 608da8a5), CPython 3.13.18, python3 -I -B: baseline SELFTEST=ALL_PASS; ast finds exactly one inline W0<=x<W1 compare in main() (line 131, merge census); dropping its lower bound keeps SELFTEST=ALL_PASS while the stub numerator goes 3->6 and the rate 3.00->6.00, read from the buffer arm A4 captures; one run, the five original mutants not re-run, current main not tested"

الملفات: `.py` (الأداة) و`.log` (المخرج) جنب الملف ده.
