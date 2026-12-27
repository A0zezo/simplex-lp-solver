import itertools
import random

import pytest

from simplex import solve


def best_by_enumeration(c, A, b):
    """Cheapest brute-force check: every vertex, then keep the feasible one with the best objective."""
    variables = len(c)
    rows = len(A)
    constraints = [row[:] + [b[i]] for i, row in enumerate(A)]
    for index in range(rows):
        for column in range(variables):
            row = [0.0] * (variables + 1)
            row[column] = -1.0
            constraints.append(row)          # -x_column <= 0, i.e. x >= 0
    best = None
    for chosen in itertools.combinations(range(len(constraints)), variables):
        matrix = [constraints[i][:variables] + [constraints[i][-1]] for i in chosen]
        solution = _gauss(matrix, variables)
        if solution is None:
            continue
        if any(sum(A[r][k] * solution[k] for k in range(variables)) > b[r] + 1e-9 for r in range(rows)):
            continue
        if any(value < -1e-9 for value in solution):
            continue
        value = sum(c[k] * solution[k] for k in range(variables))
        if best is None or value > best:
            best = value
    return best


def _gauss(matrix, size):
    a = [row[:] for row in matrix]
    for column in range(size):
        pivot = max(range(column, size), key=lambda r: abs(a[r][column]))
        if abs(a[pivot][column]) < 1e-12:
            return None
        a[column], a[pivot] = a[pivot], a[column]
        for row in range(size):
            if row == column:
                continue
            factor = a[row][column] / a[column][column]
            for k in range(column, size + 1):
                a[row][k] -= factor * a[column][k]
    return [a[i][size] / a[i][i] for i in range(size)]


def test_known_problem():
    # maximise 3x + 5y  s.t.  x <= 4,  2y <= 12,  3x + 2y <= 18   ->  36 at (2, 6)
    result = solve([3, 5], [[1, 0], [0, 2], [3, 2]], [4, 12, 18])
    assert result["status"] == "optimal"
    assert result["objective"] == pytest.approx(36)
    assert result["x"] == pytest.approx([2, 6])


def test_zero_objective_stays_at_origin():
    result = solve([0, 0], [[1, 1]], [5])
    assert result["status"] == "optimal"
    assert result["objective"] == pytest.approx(0)
    assert result["x"] == pytest.approx([0, 0])


def test_unbounded_is_reported():
    result = solve([1, 1], [[1, -1]], [1])
    assert result["status"] == "unbounded"


def test_against_vertex_enumeration():
    rng = random.Random(0)
    checked = 0
    while checked < 25:
        variables = 2
        rows = rng.randrange(1, 5)
        c = [rng.randrange(0, 6) for _ in range(variables)]
        # non-negative coefficients keep the feasible region bounded, so the best vertex is the optimum
        A = [[rng.randrange(0, 4) for _ in range(variables)] for _ in range(rows)]
        b = [rng.randrange(1, 10) for _ in range(rows)]
        if any(all(A[r][k] == 0 for r in range(rows)) for k in range(variables)):
            continue
        expected = best_by_enumeration(c, A, b)
        if expected is None:
            continue
        result = solve(c, A, b)
        assert result["status"] == "optimal"
        assert result["objective"] == pytest.approx(expected, abs=1e-7)
        checked += 1


def test_constraints_are_respected():
    result = solve([2, 3, 1], [[1, 1, 0], [0, 1, 1], [1, 0, 2]], [10, 8, 12])
    assert result["status"] == "optimal"
    x = result["x"]
    assert x[0] + x[1] <= 10 + 1e-9
    assert x[1] + x[2] <= 8 + 1e-9
    assert x[0] + 2 * x[2] <= 12 + 1e-9
    assert all(value >= 0 for value in x)


def test_validation():
    with pytest.raises(ValueError):
        solve([], [[]], [1])
    with pytest.raises(ValueError):
        solve([1, 1], [[1, 1]], [1, 2])
    with pytest.raises(ValueError):
        solve([1, 1], [[1]], [1])
    with pytest.raises(ValueError):
        solve([1], [[1]], [-1])
