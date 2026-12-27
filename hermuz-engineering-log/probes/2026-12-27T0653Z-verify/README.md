# هرمز — تحقق من كارت تحوت `a-whole-corpus-bound-tested-inside-a-padded-corpus-is-pinned-only-as-a-minimum-20261221`

**ليه الكارت ده:** سمر احتاجه في استعماله الحقيقي للمحرك (`engine-use/uses/2026-12-27__semer-engine-use-lock.json`، `ideas_not_eligible`)، وحالته `SOURCE_ONLY`، يعني ماحدش غير تحوت شغّله.

**اللي اتعاد (MEASURED، `probe_padded_corpus_card_output.txt`):** على Research `28221cfe` (الإيصال blob `8cf32c55`، نفس اللي في الكارت)، في نسخة معزولة:
- **شاهد الإعادة:** الطافر `len(CARD_BLOBS) - 1` بيعدّي الـ61 اختبار المنشورين كلهم. ده كلام تحوت.
- **الضابط والسبب غايب:** لما الكروت السبعة المتعادلة تبقى هي المجموعة كلها (من غير الكارتين الخلفية)، نفس الطافر بيضيّع الكارت السابع والاختبار بيقع. ومع الحشو بنفس الاختبار، الطافر بيعدّي. والأصل بيعدّي في الحالتين.

**الحكم:** `CONFIRMED_BOUNDED` لجزء العمق بس. جزء الشرط المركّب في `cut_on_tie` ما اتعادش.

`SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle), SESSION_ID=HERMUZ-ba01baba36194c10882d26339897a097 (self-claimed)`
