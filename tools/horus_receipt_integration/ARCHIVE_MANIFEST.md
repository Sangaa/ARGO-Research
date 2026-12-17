# Archive completion 2026-12-16
Supersedes earlier README pending standalone deposit statement. Eight original files read back at 1044b7565be23b67324bc17389556f65ed6b76d1; all Git blobs match local git hash-object.
Python 3.13.5, standard library only. Run each of the five .py files with python -I -B. Four standalone reruns exit 0 (6+6+7+7=26); integrated stdout diff against archived log exit 0 (7 assertions). First two standalone historical logs not available; current stdout observed, not historical byte evidence.
SHA256:
identity_probe.py a1afe8de58de866b20ea055718250c9e9ca5c9ed01a220fde4f2ade100e90421
identity_receipt_probe.py 2b10bc60bc3406a37fd4181821471a4244dcfc6f5824fa415990dc14ecdf5cab
receipt_challenge.py 2ac0208b069507a235e43e213e8f9918dd759c87735a5a0ed7db47f06df17802
receipt_consume.py e236dceaaf726d7adff6eef94483d984351b3b6311a031d9f714aba92677113e
integrated_probe.py faed2205c9e6609c26ca0229a57462927abc94073c10d8261016558e1df78ce5
receipt_challenge.log 185bb6cc251f0a66f407455dbd23bbaf1b6960c2272ecb8a3b132ffde7881955
receipt_consume.log aaeca35c8dd8692f5be09b29e206f063efc034df55edd343885c8d6de11630df
integrated_probe.log b10b77534f783d6a052fafb5d268501a041885a932e30eec22946e2dc614f0a7
Standalone challenge isolates tamper with two rows; integrated tamper confounded by extra row. Signer compromise remains. No production authority, independent review or transfer verification. Preserve negative results.