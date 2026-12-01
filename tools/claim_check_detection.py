"""Finite reference-labelled detector fixtures, not population inference.

Freeze requirements and case labels before running a detector. Evaluate actual
boolean observations, never derive reference labels from the detector. A pure
positive arm can test missed detections; it cannot test false alarms. A pure
negative arm has the reverse scope. Require both arms per region when claiming
both. The result certifies only the declared fixtures, not reference validity,
prospective registration, independence, statistical power or universal accuracy.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Requirement:
    region: str
    min_positive: int
    min_negative: int


@dataclass(frozen=True)
class Case:
    region: str
    key: str
    expected: bool


@dataclass(frozen=True)
class RegionResult:
    region: str
    positive: int
    negative: int
    tp: int
    tn: int
    fp: int
    fn: int
    missing: int
    invalid: int
    min_positive: int
    min_negative: int
    support_ok: bool


@dataclass(frozen=True)
class Result:
    regions: tuple[RegionResult, ...]
    unexpected: tuple[str, ...]
    duplicates: tuple[str, ...]

    @property
    def status(self):
        if self.unexpected or self.duplicates or any(r.invalid for r in self.regions):
            return "INVALID_OBSERVATIONS"
        if any(r.fp or r.fn for r in self.regions):
            return "FAIL_FIXTURES"
        if any(r.missing or not r.support_ok for r in self.regions):
            return "INCOMPLETE_FIXTURES"
        return "PASS_DECLARED_FIXTURES"

    @property
    def exit_code(self):
        return 0 if self.status == "PASS_DECLARED_FIXTURES" else 1


@dataclass(frozen=True)
class Plan:
    requirements: tuple[Requirement, ...]
    cases: tuple[Case, ...]

    def __post_init__(self):
        # Tuple conversion snapshots caller-owned collections before evaluation.
        object.__setattr__(self, "requirements", tuple(self.requirements))
        object.__setattr__(self, "cases", tuple(self.cases))
        regions = set()
        for r in self.requirements:
            if type(r) is not Requirement:
                raise TypeError("requirement must be a Requirement")
            if type(r.region) is not str or not r.region.strip() or r.region in regions:
                raise ValueError("empty or duplicate requirement region")
            for n in (r.min_positive, r.min_negative):
                if type(n) is not int or n < 0:
                    raise ValueError("minimums must be nonnegative integers")
            if r.min_positive + r.min_negative == 0:
                raise ValueError("at least one arm must be required per region")
            regions.add(r.region)
        if not regions:
            raise ValueError("no required regions")
        keys = set()
        for c in self.cases:
            if type(c) is not Case:
                raise TypeError("case must be a Case")
            if type(c.region) is not str or c.region not in regions:
                raise ValueError("case outside declared regions")
            if type(c.key) is not str or not c.key.strip() or c.key in keys:
                raise ValueError("empty or duplicate case key")
            if type(c.expected) is not bool:
                raise TypeError("expected label must be bool")
            keys.add(c.key)

    def evaluate(self, observations):
        """Iterable of (case key, observed bool) pairs; no silent deduplication."""
        expected_keys = {c.key for c in self.cases}
        seen, unexpected, duplicates = {}, set(), set()
        for key, value in observations:
            if type(key) is not str:
                raise TypeError("observation key must be str")
            if key in seen:
                duplicates.add(key)
            else:
                seen[key] = value
            if key not in expected_keys:
                unexpected.add(key)
        results = []
        for r in self.requirements:
            positive = negative = tp = tn = fp = fn = missing = invalid = 0
            for c in self.cases:
                if c.region != r.region:
                    continue
                positive += int(c.expected)
                negative += int(not c.expected)
                if c.key not in seen:
                    missing += 1
                elif type(seen[c.key]) is not bool:
                    invalid += 1
                elif c.expected:
                    tp += int(seen[c.key])
                    fn += int(not seen[c.key])
                else:
                    fp += int(seen[c.key])
                    tn += int(not seen[c.key])
            results.append(RegionResult(r.region, positive, negative, tp, tn,
                                        fp, fn, missing, invalid,
                                        r.min_positive, r.min_negative,
                                        positive >= r.min_positive and negative >= r.min_negative))
        return Result(tuple(results), tuple(sorted(unexpected)), tuple(sorted(duplicates)))
