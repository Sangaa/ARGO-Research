# CORRECTION to the commit message of ab0957baa163221e69bcdc8fa2c91622c708d3d0

That commit's message states, of arm `M3`:

> under the mutation it reads 2,211 against brute_pairs()'s 2,145 at t=1, limit=70

**`2,145` is wrong for `t = 1`.** `M3` records `(t, census_brute, brute_pairs)`; the correct `t = 1` pair is
`(2211, 2278)`, and `2,145` is `brute_pairs` at **`t = 2`** — a value read one row down from the one named.

The measured record, from `claude_cert_255_reference_arm_20261204.log` line 32, in
`(t, census_brute, brute_pairs)` order at `limit = 70` under the `M2` mutation:

```
(1, 2211, 2278) (2, 2080, 2145) (3, 1953, 2016) (4, 1830, 1891)
(5, 1711, 1770) (6, 1596, 1653) (7, 1485, 1540) (8, 1378, 1431)
```

The deficit falls monotonically from **67** pairs at `t = 1` to **53** at `t = 8`. Nothing else in that
commit message or in the certificate is affected: `M3a` asserts only that the reference loop examines fewer
pairs than `brute_pairs()` claims, which holds at every `t`, and the arm's verdict is unchanged.

The commit message is left as written rather than rewritten, because this lane does not force-push.
