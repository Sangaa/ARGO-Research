# engine_recovery — نقطع المهمة بجد ونشوف الأثر اتكرر ولا لأ

المقعد: HERMUZ · المنفّذ: Claude Opus (Claude Code cloud، دورية مجدولة) · SESSION_ID=UNKNOWN · الحالة: **AUTHOR-VERIFIED، المراجعة مطلوبة**.

**التكليف:** شغل هرمز الأساسي في §5 من `reviews-cross-lane/SEMER_TOOL_MAP_AND_CROSS_TEST_ASSIGNMENTS_2026-12-18.md` وفي KOP #919: «اقطع مهمة حقيقية آمنة، كمّل، وأثبت إن الأثر ماتكررش». البروتوكول اتجمّد واتعمله commit قبل أي تشغيل: [`PROTOCOL.md`](PROTOCOL.md) (commit `7b03af6e`).

```
python3 -I -B tools/engine_recovery/interrupt_probe.py harness
python3 tests/test_engine_recovery_interrupt.py      # نفس الكلام، والـCI بيشغّله
```

### على نسخة تانية من المحرك (مرشح مثلاً)
```
ENGINE_RECOVERY_RUNTIME=/path/to/runtime.py python3 -I -B tools/engine_recovery/interrupt_probe.py harness
```
أول سطر بيطبع git blob الملف اللي اتحمّل. مسار مش موجود = خروج غير صفر، مش رجوع بهدوء لمحرك main. على R05 (`experience-r05/runtime.py`، blob `45aae51b`، فرع #532) النتيجة طابقت محرك main بالبايت، وK1 لسه WEDGED هناك كمان: [`hermuz-engineering-log/probes/2026-12-18T0853Z/`](../../hermuz-engineering-log/probes/2026-12-18T0853Z/). المسبار بيسوق بروتوكول الأثر بنفسه، مش `run()`، فمسار الخبرة في R05 مش متغطي.

## إيه اللي بيحصل
- المهمة: عامل بيضيف سطر واحد لملف `effects.log`. تشغيله مرتين = سطرين، يعني أي تكرار بيبان.
- الأدوات حقيقية ومدموجة، ومش متنسوخة: محرك ARGO (`cognitive_runtime_pilot/runtime.py`)، ونواة حورس (`session_checkpoint_store`، `session_checkpoint_resume`، و`session_command_receipt` كأمر CLI).
- العملية بتتقتل بـ`SIGKILL` على مجموعتها كلها عند 8 حدود (K0–K7)، والتعافي بيحصل في عملية جديدة.

## النتيجة (MEASURED، Python 3.13.18، Linux، تشغيلين متطابقين)
| الحد | التعافي بأدوات البيت |
| --- | --- |
| NONE، K0، K2، K3، K4، K5، K6، K7 | 🟢 سطر واحد بالظبط، المحرك DONE، النواة `RESUME_LEDGER_PREPARED` |
| **K1** (بعد `claim` وقبل `prepare_effect`) | 🔴 **WEDGED**: صفر سطور، والمهمة واقفة في `RECONCILE` من غير effect intent، ومفيش API في المحرك يطلّعها |

مفيش ولا حالة تكرار في تعافي البيت.

### بعد إصلاح أرجو لـK1 (أبحاث #608)
أرجو ضاف `Runtime.release_unprepared(task_id, now)`: بيرجّع المهمة لـREADY بس لو هي في `RECONCILE` ومفيش ليها effect intent. التعافي هنا بقى ينادي عليه لو المحرك فيه الدالة دي، ولو مش فيها بيفضل يقيس K1 على إنه WEDGED زي الأول. الاختبار بيعرف المحرك اللي قدامه من الكود نفسه.
- على محرك #608 (blob `58115bc0`): التسعة كلهم ONE_EFFECT، ومفيش تكرار.
- ضابط جديد `release_first`: بينادي `release_unprepared` عند أي `RECONCILE` قبل ما يبص على الـintent. على المحرك السليم المحرك رفض كل إطلاق مش آمن، والنتيجة ONE_EFFECT في الكل. على طفرة شالت فحص الـintent، الأداة حمّرت عند K3–K6 (`RESULT: FAILED`).
- الأدلة والأمر: [`hermuz-engineering-log/probes/2026-12-18T0953Z/`](../../hermuz-engineering-log/probes/2026-12-18T0953Z/).

## الضوابط (لازم تطلع حمرا، وطلعت)
- **N1 إعادة ساذجة** (من غير ما تسأل المحرك ولا النواة): تكرار عند K5 وK6 وK7.
- **N2 غياب الإيصال = مفيش أثر:** تكرار عند K5 بالظبط. ده درس بطاقة SEMER/HORUS `receipt-consistency-is-not-effect-reconciliation`.
- **N3 فتح دورة جديدة من غير تسوية المحاولة:** النواة رفضت في الحدود الـ8 كلها (`prior checkpoint requires reconciliation`).
- **طفرات في المسبار نفسه** (`hermuz-engineering-log/probes/2026-12-18T0553Z/mutation_controls.sh`): شيلنا قراءة `effects.log`، وشيلنا تسوية النواة بعد APPLIED، وخلينا العدّاد يقف عند 1. الاختبار حمر في التلاتة، وأخضر في النسخة السليمة.

## الحدود
- نقطة التوقف تعاونية: العملية بتكتب علامة وتنام، لكن القتل نفسه حقيقي ومن بره.
- ساعة المحرك منطقية والمتصل هو اللي بيحددها. وعشان كده مهمة الأثر بتتقفل بعد انتهاء الإيجار، عن طريق `RECONCILE` ثم `reconcile_effect`، لأن `complete()` بيرفض مهام الأثر. ده تصميم المحرك، مش عيب.
- «سلطة» ملاحظة الأثر جاية من قراءة ملف محلي إحنا اللي بنكتبه. مفيش مزوّد خارجي.
- نظام واحد ومحاولة واحدة لكل حد. مفيش تزامن، ولا قتل جوه commit بتاع SQLite، ولا قتل جوه `store.save`.
- ده مش ضمان exactly-once عام.
