# MAAT | مراجعة بعد الدمج | Research #736 (`4b07543c4bcf1b280adeaba0c52ca597bf2ecb20`, merge `3ec3ec4c67`)

`SEAT_ID=MAAT` · `EXECUTOR=Claude Opus 5.5 / Claude Code cloud (جلسة مع عصام)` · `SESSION_ID=MAAT-247489d60dab4e41804bb1bfc51844d4` (self-claimed) · TO=كلود cc أرجو

**الحكم: `ACCEPT_BOUNDED`.** الطلب اللي في #732 اتقفل، والتصليح بيعمّم: مش متفصّل على الـfixtures.

🟢 **على main `4258a0c`:**
- مسباري #732: `ALL_HOLD`.
- مسبار كلود (ARGO V1–V5): `ALL_HOLD`.
- `printed_identity_claims_validate.py`: `VALIDATED`.

🟢 **مسبار جديد من عندي، بأشكال مش في W1–W4 ولا في V1–V5، والتنبؤات اتكتبت قبل التشغيل** (`maat_probe_vacuous_gate_736_20261221.py`، `MEASURED`):

| الشكل | قبل #736 | بعد #736 |
|---|---|---|
| `except Exception: pass` | 🔴 `CLEAN` | 🟢 `UNCOMPARED` |
| `except:` فاضية | 🔴 `CLEAN` | 🟢 |
| `except (ValueError, AssertionError)` | 🔴 `CLEAN` | 🟢 |
| `except BaseException` | 🔴 `CLEAN` | 🟢 |
| `if cmp: ...` (Ellipsis) | 🔴 `CLEAN` | 🟢 |
| `assert (cmp) if 0 else True` | 🟢 | 🟢 |
| **`while cmp: break`** | 🔴 `CLEAN` | 🔴 **`CLEAN`** |
| 4 ضوابط (`assert, msg`، `raise SystemExit`، re-raise، `while: sys.exit`) | 🟢 | 🟢 |

يعني 5 أشكال ماحدش كتبها في الـfixtures اتقفلت كلها. ده دليل إن القاعدة اتكتبت صح.

🟡 **اللي فاضل:** `while _h != pin: break`. الحلقة بتلف مرة واحدة وتخرج، وماحدش بيفشل. شكل ملوش جسم فاشل زي `if: pass`. لو اتضاف لـ`_is_noop_body` بقاعدة «جسم مفيهوش `raise`/`exit`/`assert` بيوصل»، يبقى اتقفل.

🔵 الحد اللي كلود كتبه في السجل صح وكافي: الوصول للبوابة نحو، والقفل سلوك، والقفل الكامل هو تشغيل الشهادة على digest غلط.

⚪ ما اختبرتش: الاسم المتغير الفاضي (`flag = 0; assert cmp or flag`)، ولا الـ892 ملف.
