package com.thoth.mosallas;

import java.math.BigInteger;

/** How many times a number appears in the WHOLE triangle, not only the rows on screen. */
final class Multiplicity {
    private Multiplicity() {}

    static BigInteger comb(long n, int k) {
        BigInteger c = BigInteger.ONE;
        for (int i = 0; i < k; i++)
            c = c.multiply(BigInteger.valueOf(n - i)).divide(BigInteger.valueOf(i + 1));
        return c;
    }

    /** Count of (n,k) with C(n,k) = v; -1 for v = 1 (infinitely many). */
    static long count(long v) {
        if (v == 1) return -1;
        BigInteger V = BigInteger.valueOf(v);
        long total = 0;
        for (int k = 1; ; k++) {
            if (comb(2L * k, k).compareTo(V) > 0) break;   // middle of row 2k is the smallest C(n,k) with n>=2k
            long lo = 2L * k, hi = v;                        // C(n,k) grows with n: binary search
            while (lo < hi) {
                long mid = lo + (hi - lo) / 2;
                if (comb(mid, k).compareTo(V) < 0) lo = mid + 1; else hi = mid;
            }
            if (comb(lo, k).equals(V)) total += (lo == 2L * k) ? 1 : 2;  // mirror copy unless in the middle
        }
        return total;
    }

    static String times(long c) {
        if (c == 1) return "مرة واحدة";
        if (c == 2) return "مرتين";
        if (c <= 10) return c + " مرات";
        return c + " مرة";
    }

    static String describe(long v) {
        long c = count(v);
        if (c < 0) return "وفي المثلث كله عدد لا نهائي من المرات";
        return "وفي المثلث كله " + times(c);
    }

    static String note(long v) {
        if (v == 3003) return "⭐ لقيته! لحد مليون مليون مليون، ده الرقم الوحيد اللي بيظهر 8 مرات.";
        if (v == 120 || v == 210 || v == 1540 || v == 7140 || v == 11628 || v == 24310)
            return "من الستة اللي بيظهروا 6 مرات لحد مليون مليون مليون.";
        if (v == 2) return "الرقم الوحيد اللي بيظهر مرة واحدة بس.";
        return null;
    }
}
