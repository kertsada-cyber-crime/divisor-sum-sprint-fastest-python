[![make.fun · u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![rank](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/kertsada-cyber-crime/divisor-sum-sprint-fastest-python/rank.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![reward](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/kertsada-cyber-crime/divisor-sum-sprint-fastest-python/reward.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)

# Divisor Sum Sprint: Fastest Python

Fastest-Python entry for the make.fun bounty
`u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3`: compute
σ(X), the sum of all positive divisors, for up to 128 integers
2 ≤ X ≤ 2⁶² − 1, reading `/input/<id>.in` and writing `/output/<id>.out`
(or the `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` overrides outside a
container). Pure Python 3.13 standard library, no network, fully
deterministic — two runs write byte-identical output.

## Method

- **Trial division** by the 168 primes below 1000 (literal tuple, no sieve
  at startup), counting exponents in one pass, stopping when p² exceeds
  the remainder.
- **Perfect-square fast path** with exact `math.isqrt` (never float):
  a square's root is factored instead, which instantly handles
  (2³¹ − 1)² and squares of large primes.
- **Miller–Rabin, deterministic for all n < 2⁶⁴**: tiered proven base
  sets for small n, and the 7-base set (2, 325, 9375, 28178, 450775,
  9780504, 1795265022) above 341550071728321 — so the strong
  pseudoprimes 2047, 3215031751, 341550071728321, 585226005592931977 and
  the Carmichael number 561 are all correctly reported composite.
- **Pollard's rho, Brent variant**, gcd batched every 128 steps, with
  deterministic seeds derived from n. Several constants/starts are
  tried in turn: the classic x² + 1 from 2 can cycle without a factor
  (e.g. 2789 × 1277), and a failed rho is never taken as proof of
  primality.
- **σ from the factorisation**: ∏ (p^(e+1) − 1) / (p − 1), in pure
  Python integers — σ can exceed 2⁶³ and 2⁶⁴, so no floats and no
  64-bit arithmetic anywhere.
- Results are cached per X (inputs may repeat); I/O is a single bulk
  read and a single bulk write.

## Usage

```sh
python3 -P -s main.py   # reads /input/<id>.in, writes /output/<id>.out
```

Outside a container, point the environment variables at test
directories instead:

```sh
MAKEFUN_INPUT_DIR=./in MAKEFUN_OUTPUT_DIR=./out python3 -P -s main.py
```

## Local verification

Run on this machine with Python 3.12.3 as a proxy (Python 3.13 and
Docker are not installed here):

- Public examples: 4/4 byte-identical with the kit references.
- σ checked against brute force for 2..5000 and against an independent
  factorisation oracle for random numbers up to 2⁶² − 1.
- Hard cases (large semiprimes, 2⁶² − 57, 2⁶¹ − 1, 2⁶¹, 3³⁹,
  (2³¹ − 1)², 561, 341550071728321, 585226005592931977, 2789 × 1277,
  and a worst-case 128-number mix) all finish far below the 1.4 s cap.
- Two runs on the full example write byte-identical output.
