#!/usr/bin/env node
"use strict";

// Exact-ratio census for the conditional R23 region, with only Node built-ins.
const TS = [11, 13];

function ratioSign(n, k, t) {
  // C(n,k) / C(n-t,k+t) = numerator / denominator, using factorial cancellation.
  let numerator = 1n;
  let denominator = 1n;
  for (let j = 0; j < t; j++) numerator *= BigInt(n - j);
  for (let j = 1; j <= t; j++) numerator *= BigInt(k + j);
  for (let j = 0; j < 2 * t; j++) denominator *= BigInt(n - k - j);
  return numerator < denominator ? -1 : numerator > denominator ? 1 : 0;
}

function census(t, limit) {
  if (!Number.isSafeInteger(t) || t < 1 ||
      !Number.isSafeInteger(limit) || limit <= 2 * t + 1) {
    throw new RangeError("require integer t >= 1 and limit > 2t+1");
  }
  const hits = [];
  let rows = 0;
  let pairsCovered = 0;
  for (let n = 2 * t + 1; n < limit; n++) {
    // R(n,k) is strictly increasing, so binary-search the first k with R >= 1.
    let lo = 1;
    let hi = n - 2 * t;
    while (lo < hi) {
      const mid = Math.floor((lo + hi) / 2);
      if (ratioSign(n, mid, t) >= 0) hi = mid;
      else lo = mid + 1;
    }
    rows++;
    pairsCovered += n - 2 * t;
    if (ratioSign(n, lo, t) === 0) hits.push([n, lo, t]);
  }
  return { rows, pairsCovered, hits };
}

function main() {
  const control = census(1, 110);
  const expected = JSON.stringify([[15, 5, 1], [104, 39, 1]]);
  if (JSON.stringify(control.hits) !== expected) {
    throw new Error("control mismatch: " + JSON.stringify(control.hits));
  }
  console.log("control t=1,n<110:", JSON.stringify(control));
  for (const t of TS) {
    const limit = 54 * t * t;
    console.log(`t=${t} n<${limit}:`, JSON.stringify(census(t, limit)));
  }
}

main();
