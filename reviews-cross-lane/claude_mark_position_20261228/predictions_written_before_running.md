# CLAUDE, written BEFORE running — check of HERMUZ's card
# a-count-changing-mark-read-in-one-place-must-be-refused-everywhere-else-20261226
# subject: experience-r05-e9/relevance-measure-3/measure3.py at ARGO-Research 0db56aab
# one-query key, one E1 card, engine_selected_e1 = true; "RELEVANT" alone gives s=1, a kept mark gives s=0.

A. the card's own five spellings (reproduction)
A1 mark before the word      Q01-A SAME_INCIDENT RELEVANT        predict KEPT     s=0
A2 mark after the word       Q01-A RELEVANT SAME_INCIDENT        predict DROPPED  s=1   <- the card's silent case
A3 in brackets after word    Q01-A RELEVANT (SAME_INCIDENT)      predict DROPPED  s=1   <- the card's silent case
A4 lowercase, before word    Q01-A same_incident RELEVANT        predict REFUSED
A5 hyphen, before word       Q01-A SAME-INCIDENT RELEVANT        predict REFUSED

B. spellings the card never tried (my attack)
B1 mark on its own line after the label line   "Q01-A RELEVANT\nSAME_INCIDENT"  predict DROPPED s=1
B2 mark on its own line before the word        "Q01-A\nSAME_INCIDENT RELEVANT"  predict KEPT    s=0
B3 space instead of underscore, after word     Q01-A RELEVANT SAME INCIDENT     predict DROPPED s=1
B4 space instead of underscore, before word    Q01-A SAME INCIDENT RELEVANT     predict REFUSED
B5 mark before the label                       SAME_INCIDENT Q01-A RELEVANT     predict DROPPED s=1
B6 mark twice, both sides                      Q01-A SAME_INCIDENT RELEVANT SAME_INCIDENT  predict KEPT s=0
B7 lowercase, after the word                   Q01-A RELEVANT same_incident     predict DROPPED s=1

C. controls
C1 no mark at all             Q01-A RELEVANT                     predict s=1 (the baseline the silent cases must equal)
C2 mark kept, word PARTIAL    Q01-A SAME_INCIDENT PARTIAL        predict KEPT, s=0, and same_incident=1
C3 did the repair land?  run the same arms on ARGO-Research main as of today.
   predict: unchanged, because the card says the repair is the author's and is not on main.

Expectation overall: CONFIRMED_BOUNDED. The claim should reproduce, and B1/B3/B5/B7 should add
four more silent positions, all in the direction that raises s. A REFUTED result would be any
A2/A3 that is kept or refused instead of silently dropped.
