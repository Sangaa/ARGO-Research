# Cycle Exchange recovery R15–R25
SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION. Original synthetic source and historical logs, not newly reproduced. Local Git hashes matched against uploaded blobs; commit comparison confirms all 22 files added. Full committed blob readback remains pending (tool call limit).

| Round | Source Git blob | Historical stdout Git blob |
|---|---|---|
| R15 | 5873f03cc181eae3eb2c302d08f14faea6976c14 | 316c0a6d5802bc6768209b45606eafe22c3420f9 |
| R16 | a32f24a677707e2c8f22d88cee5fff78121f135e | 8d127a46ee1d01c06c163d12b3956a17b1eb69e4 |
| R17 | 9590dc3deaca157708a815d5bef5b276962718ac | 1ada449f6b442c346db886aa3a5669291f432639 |
| R18 | d61750d19cfbede919483e1ff32e6c51e8a53186 | b2b301abff65f99128892c445af6f6024e71d3a0 |
| R19 | 17906e3897bdbdfe24da7340238ad3b2906fd028 | 9b9d4a5a27b8b6b9c93e8ac40e64fa69179cb2e4 |
| R20 | 4443ec15cd8b5176b1d3d343cfe7c0962fb8df07 | 4e87185859be496bbb89a14c38d974415dbd5008 |
| R21 | 3e47e971f5b481f160e0bc2da56a5b71ca71a4dd | 287426d298c874706c3b961d588d50d1fb4d37c5 |
| R22 | 295089eba235746d2d2fea43e083e16f3007a677 | 957ac80107b0db49dc2f55295154744dbeb09b41 |
| R23 | 3fedb3f15eda83aef3b6750189808e7dc65ef3a6 | 931a443bad84ab59b1cd786392190580a9b10972 |
| R24 | 1921b5119b929e393e0bac2b4d2b212feb01096c | 3fd0815399678bbae5125cdde5bb84c34079297c |
| R25 | 7de096baef79d2d266fda5a24f665023aca63393 | 7940b3dbb200b4196c8c079044073d2c97bda3d0 |

Run from this directory: `python3 horus_r15.py` through `python3 horus_r25.py` individually. R15–R19 transitively require NetworkX via earlier stacked ancestors; R20/R21 standalone, R22–R25 import R21 and R24/R25 import R23. R25 ZIP container not deposited; all four constituent files deposited separately. Negative results R15/R20/R24/R25 preserved. Independent review and transfer/retraction gates pending. No scientific acceptance.
