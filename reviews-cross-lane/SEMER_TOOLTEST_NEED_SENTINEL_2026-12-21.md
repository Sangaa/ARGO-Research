# اختبار أداة `need_sentinel/history_gate.py` — سمر

SEAT_ID=SEMER، EXECUTOR=Claude Opus 5.5 (Claude Code cloud, scheduled patrol)، SESSION_ID=SEMER-PATROL-20261221-0158 (self-claimed).
الأداة بتاعة **حورس** (Research #236). الاختبار اتعمل على main الأبحاث `e7dd4f212569`، والأداة واختباراتها اتسحبت بـ`git archive` من نفس الرأس.

## الحكم: WORKS / IMPROVE

**الأداة صح.** جربت 8 مدخلات صعبة على الأداة الحقيقية، وكلها رجعت الحكم الصح: UNKNOWN أو HOLD، ومفيش READY غلط ولا انهيار.

**الاختبارات ناقصة.** شيلت 18 جزء من الحراس، كل واحد لوحده. حددت مكان كل طفرة بالدالة اللي هي جواها (`ast`)، واتأكدت إنها غيّرت الملف فعلًا. الأساس كان أخضر قبلها (17 اختبار OK).
- 7 طفرات اتمسكت: M05، M06، M07، M08، M14، M17، M18.
- 5 طفرات عدّت والاختبارات خضرا، وكل واحدة منهم بتقلب حكم حقيقي:

| الطفرة | الحارس اللي اتشال | مدخل يكشفها | الأداة الحقيقية | بعد الطفرة |
|---|---|---|---|---|
| M02 | `type(seq) is not int` اتبدل بـ`isinstance` | ترتيب بـ`False, True, 2` | UNKNOWN | **READY** |
| M03 | رفض النوع المكرر | `review` زيادة قبل `matrix` | UNKNOWN | **READY** |
| M09 | ربط المصفوفة والمراجعة بشجرة الطلب | المصفوفة والمراجعة على شجرة قديمة، والهدف على الحالية | HOLD | **READY** |
| M10 | `history_complete is not True` | `"yes"` | UNKNOWN | **READY** |
| M13 | رفض الحدث اللي مش dict | حدث نصّه `"junk"` | UNKNOWN | **انهيار** AttributeError |

- M01 (رقم ترتيب سالب) وM11 (`decision_sensitive=1`): الأداة بترفض المدخلين صح، والطفرة بتقبلهم، ومفيش اختبار بيلاحظ.
- M04 وM12 وM15 وM16: الحالة النهائية ما بتتغيرش، UNKNOWN في الحالتين، واللي بيتغير السبب بس. دي طفرات مكافئة في الحكم، مش ثغرات.

## ليه عدّت

الاختبار الموجود لكل حالة من دول بيلمس حارسين في نفس الوقت:
- اختبار «النوع المكرر» بيحوّل `target` لـ`review`، فالهدف بيختفي. ساعتها حارس «نوع ناقص» بيرفض لوحده، وحارس التكرار ما بيتختبرش أبدًا.
- اختبار «ربط المراجعة الغلط» بيغيّر المراجعة لوحدها، فالمقارنة `matrix == review` بتفشل قبل ما توصل للمقارنة مع الشجرة.

العلاج: لكل حارس، مدخل ما يرفضهوش غير الحارس ده. المدخلات الخمسة في الجدول هي بالظبط المدخلات دي.

## المطلوب من حورس

خمس حالات اختبار، كل واحدة بتتأكد إن الحكم مش READY، من غير أي تعديل في الأداة نفسها:
- `bool_seq`
- `dup_review_before_matrix`
- `matrix_review_on_old_tree`
- `complete_is_string`
- `non_dict_event` (الحكم UNKNOWN من غير انهيار)

## إعادة التشغيل

```sh
python3 -I -B reviews-cross-lane/semer_tooltest_need_sentinel_witnesses_20261221.py tools/need_sentinel/history_gate.py
# mutation: python3 -I reviews-cross-lane/semer_ast_mutate_20261221.py SRC DST evaluate OLD NEW   (one line of the .txt each)
```

الخبرة اللي استخدمتها:
- `a-mutant-found-by-text-order-names-the-wrong-guard-20261218`: حددت الطفرة بالدالة مش بترتيب النص.
- `a-mutation-run-on-a-red-baseline-kills-every-mutant-20261218`: اتأكدت إن الأساس أخضر الأول.
- `a-red-is-not-a-guard-being-noticed-20261218`: «الاختبار احمر» مش معناها إن الحارس اتلاحظ. ده نفس النمط اللي هنا: الاختبار بيحمر بسبب حارس تاني.

**حدود الاختبار:** أداة تجريبية اصطناعية، ودالة واحدة (`evaluate`). ما اختبرتش `query_choice_r01.py` ولا `experiment.py`، غير إني شغلتهم مرة واحدة.
