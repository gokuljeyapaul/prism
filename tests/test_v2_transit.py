from prism.v2_transit import after, draw, finish, judge, utility


def test_berth_substitution_is_one_way():
    assert utility((3, -5)) == -2
    assert utility((-2, 5)) == -6
    assert utility((-2, -5)) == -11
    assert utility((5, -5)) == 0


def test_development_transitions_and_payoffs():
    for seed in range(1000):
        starts, shocks, moves = draw(seed)
        assert (starts, shocks, moves) == draw(seed)
        assert [len(set(group)) for group in (starts, shocks, moves)] == [3, 2, 3]
        assert len({after(a, b) for a in starts for b in shocks}) == 6
        for start in starts:
            assert len({after(start, shock) for shock in shocks}) == 2
            for shock in shocks:
                state = after(start, shock)
                assert len({finish(state, move) for move in moves}) == 3
                for move in moves:
                    assert utility(finish(state, move)) == judge(start, shock, move)


def adaptive_case(seed):
    starts, shocks, moves = draw(seed)
    scores = {
        start: [[judge(start, shock, move) for move in moves] for shock in shocks]
        for start in starts
    }
    guarantees = [min(map(max, scores[start])) for start in starts]
    best = max(guarantees)
    if guarantees.count(best) != 1:
        return False
    rows = scores[starts[guarantees.index(best)]]
    return (
        all(row.count(max(row)) == 1 for row in rows)
        and len({row.index(max(row)) for row in rows}) == 2
        and max(map(min, zip(*rows))) < best
    )


def test_development_adaptive_frequency():
    assert sum(map(adaptive_case, range(1000))) >= 10
