from itertools import product

from prism.v2_festival import after, draw, finish, judge, utility


def test_clip_loss_precedes_new_recordings():
    start, shock, move = (8, 3), (2, -5), (2, 5)
    state = after(start, shock)
    assert state == (10, 0)
    assert finish(state, move) == (12, 5)
    assert judge(start, shock, move) == 47
    assert utility((5, 3)) == 20


def test_development_payoffs_and_branch_frequency():
    accepted = 0
    for seed in range(1000):
        starts, shocks, moves = draw(seed)
        assert (starts, shocks, moves) == draw(seed)
        assert tuple(len(set(group)) for group in (starts, shocks, moves)) == (3, 2, 3)
        for start, shock, move in product(starts, shocks, moves):
            assert judge(start, shock, move) == utility(finish(after(start, shock), move))

        if len({after(s, p) for s, p in product(starts, shocks)}) != 6:
            continue
        tables = [
            [[judge(s, p, m) for m in moves] for p in shocks]
            for s in starts
        ]
        guarantees = [min(map(max, rows)) for rows in tables]
        best = max(guarantees)
        if guarantees.count(best) != 1:
            continue
        rows = tables[guarantees.index(best)]
        if any(row.count(max(row)) != 1 for row in rows):
            continue
        if max(map(min, zip(*rows))) < best:
            assert len({row.index(max(row)) for row in rows}) == 2
            accepted += 1
    assert accepted >= 10, accepted
