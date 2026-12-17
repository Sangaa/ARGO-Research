"""R14 candidate metrics only. Does not infer relevance or intent."""
from fractions import Fraction

def ratio(n, d):
    return str(Fraction(n, d)) if d else None

def score(labels, runs, k=3):
    if type(k) is not int or k < 1:
        raise ValueError('invalid k')
    if not labels or set(labels) != set(runs):
        raise ValueError('missing or extra case')
    positives = negatives = hits = tp = returned = correct_empty = 0
    recall = Fraction(0)
    for key, relevant in labels.items():
        got = runs[key]
        if not isinstance(relevant, list) or not isinstance(got, list):
            raise ValueError('expected lists')
        if any(not isinstance(x, str) or not x for x in relevant + got):
            raise ValueError('invalid card id')
        if len(set(relevant)) != len(relevant) or len(set(got)) != len(got) or len(got) > k:
            raise ValueError('duplicate or too many candidates')
        common = len(set(relevant) & set(got))
        tp += common
        returned += len(got)
        if relevant:
            positives += 1
            hits += bool(common)
            recall += Fraction(common, len(relevant))
        else:
            negatives += 1
            correct_empty += not got
    return dict(cases=len(labels), positives=positives, negatives=negatives,
                hit_rate=ratio(hits, positives), mean_recall=str(recall/positives) if positives else None,
                precision_returned=ratio(tp, returned), precision_fixed_k=ratio(tp, k*len(labels)),
                irrelevant=returned-tp, returned=returned, missed_positive=positives-hits,
                negative_abstention=ratio(correct_empty, negatives))
