"""Rank metric supplement for the pre-adjudicated retrieval-only subset."""
from fractions import Fraction
from r14_score import score

def rank_score(labels, runs, corpus, k=3):
    totals = score(labels, runs, k)
    if not isinstance(corpus, list) or not corpus or any(not isinstance(x, str) or not x for x in corpus) or len(set(corpus)) != len(corpus):
        raise ValueError('invalid corpus IDs')
    allowed = set(corpus)
    if any(not set(ids) <= allowed for rows in (labels, runs) for ids in rows.values()):
        raise ValueError('unknown corpus ID')
    ranks = {}
    rr = Fraction(0)
    for key, relevant in labels.items():
        if not relevant:
            continue
        rank = next((i for i, card in enumerate(runs[key], 1) if card in relevant), None)
        ranks[key] = rank
        if rank is not None:
            rr += Fraction(1, rank)
    return dict(first_relevant_rank=ranks,
                mrr_positive=str(rr / totals['positives']) if totals['positives'] else None)
