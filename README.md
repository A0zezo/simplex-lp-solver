# simplex-lp-solver

A primal simplex solver for linear programs in the form maximise `c.x` subject to `A x <= b` and `x >= 0`.
Slack variables give a starting basis immediately, so no phase one is needed as long as every right-hand
side is non-negative. Bland's rule picks the lowest-indexed improving column and breaks ratio ties by the
lowest-indexed basic variable: slower than Dantzig's rule in practice, but it cannot cycle.

## Layout

```
simplex/solver.py      solve: tableau, pivots, unbounded and iteration-limit detection
tests/test_solver.py   a known problem, vertex enumeration cross-check, constraint checks, error cases
demo.py                a two-variable problem, a three-product mix, a degenerate case, an unbounded one
```

## Run it

```
python3 -m pytest -q
python3 demo.py
```

## Real output

```
maximise 3x + 5y  s.t.  x <= 4,  2y <= 12,  3x + 2y <= 18
  status optimal  objective 36.0000  x [2.0, 6.0]  pivots 3

a three-product mix with three shared resources
  status optimal  objective 4400.00  x [200.0, 0.0, 300.0]
  labour    used  1000.0 of 1000  slack    0.0
  material  used   800.0 of 800  slack    0.0
  machine   used   900.0 of 1200  slack  300.0

degenerate case: a redundant constraint
  status optimal  objective 6.00  x [4.0, 2.0]  pivots 2

unbounded: maximise x + y with only x - y <= 1
  status unbounded  pivots 1
```

Tests:

```
......                                                                   [100%]
6 passed in 0.01s
```

## What the numbers say

- The textbook problem (maximise `3x + 5y` with `x <= 4`, `2y <= 12`, `3x + 2y <= 18`) lands on 36 at
  (2, 6) in three pivots, which is the known answer.
- The three-product mix comes out at 4400 with labour and material fully used and 300 units of machine time
  spare. That the slack pattern makes sense is a better check than the objective alone.
- Twenty-five random bounded problems are checked against a brute-force vertex enumeration that solves every
  subset of constraints and keeps the best feasible vertex. They agree to 1e-7.
- Unboundedness is detected in one pivot on `max x + y` with only `x - y <= 1`.

## Limits

- Negative right-hand sides are rejected rather than solved: that needs two-phase simplex with artificial
  variables, which is not implemented.
- Only `<=` constraints. Equalities and `>=` need the same phase one work.
- Continuous variables only. No integer or binary programming.
- The tableau is dense and the solver is pure Python, so this is for problems with tens of variables, not
  thousands.
- Degenerate problems can make Bland's rule slow; the iteration cap returns `iteration_limit` rather than
  spinning forever.
- The vertex-enumeration test only generates non-negative constraint coefficients. That is deliberate: my
  first version allowed negative coefficients, and on those the enumeration returns the best *vertex* of an
  unbounded region, so it looked like a disagreement with a correct "unbounded" answer. The generator now
  keeps the feasible region bounded.
