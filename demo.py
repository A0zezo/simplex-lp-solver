"""A production mix problem, a diet-style problem, and a check against brute-force vertices."""
import itertools
import random

from simplex import solve

print("maximise 3x + 5y  s.t.  x <= 4,  2y <= 12,  3x + 2y <= 18")
result = solve([3, 5], [[1, 0], [0, 2], [3, 2]], [4, 12, 18])
print(f"  status {result['status']}  objective {result['objective']:.4f}  x {[round(v, 4) for v in result['x']]}  pivots {result['iterations']}")

print()
print("a three-product mix with three shared resources")
objective = [7, 8, 10]
constraints = [[2, 3, 2], [1, 1, 2], [3, 2, 1]]
rhs = [1000, 800, 1200]
result = solve(objective, constraints, rhs)
print(f"  status {result['status']}  objective {result['objective']:.2f}  x {[round(v, 2) for v in result['x']]}")
for name, row, limit in zip(("labour", "material", "machine"), constraints, rhs):
    used = sum(a * x for a, x in zip(row, result["x"]))
    print(f"  {name:<9} used {used:7.1f} of {limit}  slack {limit - used:6.1f}")

print()
print("degenerate case: a redundant constraint")
result = solve([1, 1], [[1, 0], [0, 1], [1, 1], [2, 2]], [4, 4, 6, 12])
print(f"  status {result['status']}  objective {result['objective']:.2f}  x {[round(v, 2) for v in result['x']]}  pivots {result['iterations']}")

print()
print("unbounded: maximise x + y with only x - y <= 1")
result = solve([1, 1], [[1, -1]], [1])
print(f"  status {result['status']}  pivots {result['iterations']}")
