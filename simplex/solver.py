"""Primal simplex for maximise c.x subject to A x <= b, x >= 0.

Slack variables give an immediate starting basis, so no phase one is needed as long as every b is
non-negative. Bland's rule picks the lowest-indexed improving column and breaks ratio ties by the
lowest-indexed basic variable, which is slower than Dantzig's rule in practice but cannot cycle.
"""
from __future__ import annotations

TOLERANCE = 1e-9


def solve(objective, constraints, rhs, max_iterations: int = 500):
    """Return a dict with status, objective, x and iterations."""
    c = [float(value) for value in objective]
    A = [[float(value) for value in row] for row in constraints]
    b = [float(value) for value in rhs]
    variables = len(c)
    if variables == 0:
        raise ValueError("objective must have at least one coefficient")
    if len(A) != len(b):
        raise ValueError("one right-hand side value per constraint")
    if any(len(row) != variables for row in A):
        raise ValueError("each constraint needs one coefficient per variable")
    if any(value < 0 for value in b):
        raise ValueError("negative right-hand sides need two-phase simplex, which this does not implement")

    rows = len(A)
    tableau = [row[:] + [1.0 if i == j else 0.0 for j in range(rows)] + [b[i]] for i, row in enumerate(A)]
    objective_row = [-value for value in c] + [0.0] * rows + [0.0]
    basis = [variables + i for i in range(rows)]
    width = variables + rows
    iterations = 0

    while True:
        entering = -1
        for column in range(width):
            if objective_row[column] < -TOLERANCE:
                entering = column
                break
        if entering == -1:
            break
        leaving = -1
        best_ratio = float("inf")
        for row in range(rows):
            coefficient = tableau[row][entering]
            if coefficient > TOLERANCE:
                ratio = tableau[row][-1] / coefficient
                if ratio < best_ratio - TOLERANCE or (
                    abs(ratio - best_ratio) <= TOLERANCE and (leaving == -1 or basis[row] < basis[leaving])
                ):
                    best_ratio = ratio
                    leaving = row
        if leaving == -1:
            return {"status": "unbounded", "objective": float("inf"), "x": None, "iterations": iterations}

        pivot = tableau[leaving][entering]
        tableau[leaving] = [value / pivot for value in tableau[leaving]]
        for row in range(rows):
            if row == leaving:
                continue
            factor = tableau[row][entering]
            if abs(factor) > TOLERANCE:
                tableau[row] = [a - factor * bb for a, bb in zip(tableau[row], tableau[leaving])]
        factor = objective_row[entering]
        if abs(factor) > TOLERANCE:
            objective_row = [a - factor * bb for a, bb in zip(objective_row, tableau[leaving])]
        basis[leaving] = entering
        iterations += 1
        if iterations > max_iterations:
            return {"status": "iteration_limit", "objective": None, "x": None, "iterations": iterations}

    x = [0.0] * variables
    for row in range(rows):
        if basis[row] < variables:
            x[basis[row]] = tableau[row][-1]
    total = sum(coefficient * value for coefficient, value in zip(c, x))
    return {"status": "optimal", "objective": total, "x": [0.0 if abs(v) < TOLERANCE else v for v in x], "iterations": iterations}
