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
    @property
    def observed_positive(self):
        return self.tp + self.fn

    @property
    def observed_negative(self):
        return self.tn + self.fp

    @property
    def declared_support_ok(self):
        """Whether the frozen plan contains enough reference cases at all."""
        return self.positive >= self.min_positive and self.negative >= self.min_negative

    @property
    def support_ok(self):
        """Valid observations in the required reference arms, not planned cases."""
        return (self.observed_positive >= self.min_positive
                and self.observed_negative >= self.min_negative)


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
        if any(not r.declared_support_ok for r in self.regions):
            return "UNSATISFIABLE_PLAN"
        if any(r.missing or not r.support_ok for r in self.regions):
            return "INCOMPLETE_FIXTURES"
        return "PASS_DECLARED_FIXTURES"

    def record_in(self, checker, name):
        """Register one deterministic fixture gate in claim_check.Checker.

        Keep the full Result for arm counts and provenance. across() describes
        mixed sample support and cannot represent a valid single-arm contract.
        The adapter records a finite-fixture assertion, not population support.
        """
        status = self.status
        detail = "; ".join(
            f"{r.region}: observed +{r.observed_positive}/-{r.observed_negative}, "
            f"required +{r.min_positive}/-{r.min_negative}, "
            f"declared +{r.positive}/-{r.negative}, "
            f"FP={r.fp}, FN={r.fn}, missing={r.missing}, invalid={r.invalid}"
            for r in self.regions)
        if self.unexpected or self.duplicates:
            detail += f"; unexpected={self.unexpected!r}; duplicates={self.duplicates!r}"
        return checker.check(f"{name} [finite fixtures: {status}]",
                             status == "PASS_DECLARED_FIXTURES", detail=detail)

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
                                        r.min_positive, r.min_negative))
        return Result(tuple(results), tuple(sorted(unexpected)), tuple(sorted(duplicates)))
