"""Try changing p. How many comparisons are enough?"""
from random import Random
rng = Random(42)
p = 0.10
runs = 10000
print('Checks   Observed   Predicted')
for n in (4, 10, 20, 28, 29, 50):
    # A batch is flagged when at least one comparison differs.
    flagged = sum(any(rng.random() < p for _ in range(n)) for _ in range(runs))
    print(f'{n:6} {flagged/runs:10.2%} {1-(1-p)**n:11.2%}')
